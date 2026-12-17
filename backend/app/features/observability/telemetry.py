import json
import logging
import time
from collections import defaultdict, deque
from threading import Lock
from uuid import uuid4

from fastapi.responses import JSONResponse
from opentelemetry import metrics, trace

from app.core.config import get_settings
from app.db import SessionLocal
from .models import RequestMetric

logger = logging.getLogger("nexus.api")


class StructuredFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {"level": record.levelname, "logger": record.name, "message": record.getMessage()}
        for key in ("request_id", "method", "path", "status_code", "latency_ms"):
            if hasattr(record, key):
                payload[key] = getattr(record, key)
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


if not logging.getLogger().handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(StructuredFormatter())
    logging.getLogger().addHandler(handler)
    logging.getLogger().setLevel(logging.INFO)
meter = metrics.get_meter("nexus-ai")
request_counter = meter.create_counter("nexus.http.requests", unit="{request}")
error_counter = meter.create_counter("nexus.http.errors", unit="{error}")
latency_histogram = meter.create_histogram("nexus.http.latency", unit="ms")
token_counter = meter.create_counter("nexus.ai.tokens", unit="{token}")
tool_counter = meter.create_counter("nexus.agent.tool_executions", unit="{execution}")
_rate_limit_lock = Lock()
_rate_limit_windows: dict[str, deque[float]] = defaultdict(deque)


def _rate_limited(request) -> bool:
    settings = get_settings()
    now = time.monotonic()
    key = f"{request.client.host if request.client else 'unknown'}:{request.url.path}"
    limit = settings.rate_limit_auth_requests_per_minute if request.headers.get("authorization") else settings.rate_limit_requests_per_minute
    with _rate_limit_lock:
        window = _rate_limit_windows[key]
        while window and now - window[0] >= 60:
            window.popleft()
        if len(window) >= limit:
            return True
        window.append(now)
    return False


def configure_azure_monitor() -> None:
    settings = get_settings()
    if not settings.applicationinsights_connection_string:
        return
    try:
        from azure.monitor.opentelemetry import configure_azure_monitor as configure
        configure(connection_string=settings.applicationinsights_connection_string)
        logger.info("azure_monitor_configured")
    except Exception:
        # Telemetry must never prevent the API from starting.
        logger.exception("azure_monitor_configuration_failed")


def start_span(name: str):
    return trace.get_tracer("nexus-ai").start_as_current_span(name)


async def record_request(request, call_next):
    request_id = request.headers.get("x-request-id") or str(uuid4())
    started = time.perf_counter()
    status_code = 500
    error_type = None
    if _rate_limited(request):
        return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded", "request_id": request_id}, headers={"Retry-After": "60", "X-Request-ID": request_id})
    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    except Exception as exc:
        error_type = type(exc).__name__
        raise
    finally:
        latency_ms = round((time.perf_counter() - started) * 1000)
        if 'response' in locals():
            status_code = response.status_code
        attributes = {"http.method": request.method, "http.route": request.url.path, "http.status_code": status_code}
        request_counter.add(1, attributes)
        latency_histogram.record(latency_ms, attributes)
        if status_code >= 400 or error_type:
            error_counter.add(1, attributes)
        span = trace.get_current_span()
        span.set_attribute("nexus.request_id", request_id)
        span.set_attribute("nexus.latency_ms", latency_ms)
        logger.info("http_request", extra={"request_id": request_id, "method": request.method, "path": request.url.path, "status_code": status_code, "latency_ms": latency_ms})
        try:
            with SessionLocal() as db:
                db.add(RequestMetric(request_id=request_id, method=request.method, path=request.url.path, status_code=status_code, latency_ms=latency_ms, error_type=error_type))
                db.commit()
        except Exception:
            logger.exception("request_metric_persist_failed", extra={"request_id": request_id})


def record_tokens(total_tokens: int | None, model: str | None = None) -> None:
    if total_tokens:
        token_counter.add(total_tokens, {"model": model or "unknown"})


def record_tool_execution(name: str, status: str) -> None:
    tool_counter.add(1, {"tool": name, "status": status})
