from fastapi import APIRouter
from sqlalchemy.exc import SQLAlchemyError
from app.db import check_database_connection

router = APIRouter(prefix="/health", tags=["health"])

@router.get("")
def health_check() -> dict[str, object]:
    try:
        check_database_connection()
    except SQLAlchemyError:
        return {"status": "degraded", "database": "unavailable"}
    return {"status": "ok", "database": "ok"}
