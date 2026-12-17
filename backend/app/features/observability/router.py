from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.core.security import UserContext, require_admin
from app.features.agents.models import AgentToolCall
from app.features.chat.models import Message
from .models import RequestMetric

router = APIRouter(prefix="/observability", tags=["observability"])


@router.get("/overview")
def overview(db: Session = Depends(get_db), _admin: UserContext = Depends(require_admin)) -> dict[str, object]:
    request_count = db.scalar(select(func.count(RequestMetric.id))) or 0
    error_count = db.scalar(select(func.count(RequestMetric.id)).where(RequestMetric.status_code >= 400)) or 0
    avg_latency = db.scalar(select(func.avg(RequestMetric.latency_ms))) or 0
    total_tokens = db.scalar(select(func.coalesce(func.sum(Message.total_tokens), 0))) or 0
    prompt_tokens = db.scalar(select(func.coalesce(func.sum(Message.prompt_tokens), 0))) or 0
    completion_tokens = db.scalar(select(func.coalesce(func.sum(Message.completion_tokens), 0))) or 0
    tool_executions = db.scalar(select(func.count(AgentToolCall.id))) or 0
    tool_errors = db.scalar(select(func.count(AgentToolCall.id)).where(AgentToolCall.status == "failed")) or 0
    avg_retrieval = db.scalar(select(func.avg(Message.retrieval_latency_ms))) or 0
    avg_generation = db.scalar(select(func.avg(Message.generation_latency_ms))) or 0
    from app.core.config import get_settings
    settings = get_settings()
    estimated_cost = (prompt_tokens / 1000 * settings.model_input_cost_per_1k) + (completion_tokens / 1000 * settings.model_output_cost_per_1k)
    return {
        "request_count": request_count,
        "error_count": error_count,
        "error_rate": round(error_count / request_count, 4) if request_count else 0,
        "avg_latency_ms": round(float(avg_latency), 1),
        "avg_retrieval_latency_ms": round(float(avg_retrieval), 1),
        "avg_generation_latency_ms": round(float(avg_generation), 1),
        "total_tokens": total_tokens,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "estimated_cost_usd": round(estimated_cost, 4),
        "cost_is_estimated": True,
        "tool_executions": tool_executions,
        "tool_errors": tool_errors,
    }
