from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_db
from .schemas import AgentMessageRequest, AgentResponse, AgentSessionRead, ToolApprovalRequest
from .service import approve_tool_call, create_session, run_message
from .models import AgentSession

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("/sessions", response_model=AgentSessionRead, status_code=status.HTTP_201_CREATED)
def start_session(db: Session = Depends(get_db)) -> AgentSession:
    try:
        return create_session(db)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.post("/sessions/{session_id}/messages", response_model=AgentResponse)
def send_message(session_id: str, payload: AgentMessageRequest, db: Session = Depends(get_db)) -> AgentResponse:
    session = db.get(AgentSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Agent session not found")
    return run_message(db, session, payload.message)


@router.post("/tool-calls/{tool_call_id}/approval", response_model=AgentResponse)
def approve_tool(tool_call_id: str, payload: ToolApprovalRequest, db: Session = Depends(get_db)) -> AgentResponse:
    try:
        return approve_tool_call(db, tool_call_id, payload.approved)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
