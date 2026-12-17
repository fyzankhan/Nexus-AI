from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.core.security import UserContext, get_current_user
from .schemas import AgentMessageRequest, AgentResponse, AgentSessionRead, ToolApprovalRequest
from .service import approve_tool_call, create_session, run_message
from .models import AgentSession

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("/sessions", response_model=AgentSessionRead, status_code=status.HTTP_201_CREATED)
def start_session(db: Session = Depends(get_db), user: UserContext = Depends(get_current_user)) -> AgentSession:
    try:
        return create_session(db, user)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.post("/sessions/{session_id}/messages", response_model=AgentResponse)
def send_message(session_id: str, payload: AgentMessageRequest, db: Session = Depends(get_db), user: UserContext = Depends(get_current_user)) -> AgentResponse:
    session = db.get(AgentSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Agent session not found")
    if not user.is_admin and session.owner_oid != user.oid:
        raise HTTPException(status_code=403, detail="You do not have access to this agent session")
    return run_message(db, session, payload.message, user)


@router.post("/tool-calls/{tool_call_id}/approval", response_model=AgentResponse)
def approve_tool(tool_call_id: str, payload: ToolApprovalRequest, db: Session = Depends(get_db), user: UserContext = Depends(get_current_user)) -> AgentResponse:
    try:
        return approve_tool_call(db, tool_call_id, payload.approved, user)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
