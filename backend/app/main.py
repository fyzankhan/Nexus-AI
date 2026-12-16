from app.features.observability.telemetry import configure_azure_monitor, record_request

configure_azure_monitor()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.features.health.router import router as health_router
from app.features.chat.router import router as chat_router
from app.features.documents.router import router as documents_router
from app.features.agents.router import router as agents_router
from app.features.observability.router import router as observability_router
from app.features.evaluation.router import router as evaluation_router

settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_url], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.middleware("http")(record_request)
app.include_router(health_router, prefix="/api/v1")
app.include_router(chat_router, prefix="/api/v1")
app.include_router(documents_router, prefix="/api/v1")
app.include_router(agents_router, prefix="/api/v1")
app.include_router(observability_router, prefix="/api/v1")
app.include_router(evaluation_router, prefix="/api/v1")

@app.get("/")
def root() -> dict[str, str]:
    return {"name": settings.app_name, "docs": "/docs"}
