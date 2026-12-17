from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.core.security import UserContext, get_current_user
from .models import Conversation
from .schemas import ChatRequest, ConversationCreate, ConversationDetail, ConversationRead
from .service import stream_chat

router = APIRouter(prefix="/conversations", tags=["chat"])


@router.post("", response_model=ConversationRead, status_code=status.HTTP_201_CREATED)
def create_conversation(payload: ConversationCreate, db: Session = Depends(get_db), user: UserContext = Depends(get_current_user)) -> Conversation:
    conversation = Conversation(title=payload.title, owner_oid=user.oid, tenant_id=user.tenant_id)
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


@router.get("", response_model=list[ConversationRead])
def list_conversations(db: Session = Depends(get_db), user: UserContext = Depends(get_current_user)) -> list[Conversation]:
    query = select(Conversation).order_by(Conversation.updated_at.desc(), Conversation.created_at.desc())
    if not user.is_admin:
        query = query.where(Conversation.owner_oid == user.oid)
    return list(db.scalars(query).all())


@router.get("/{conversation_id}", response_model=ConversationDetail)
def get_conversation(conversation_id: str, db: Session = Depends(get_db), user: UserContext = Depends(get_current_user)) -> Conversation:
    conversation = db.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if not user.is_admin and conversation.owner_oid != user.oid:
        raise HTTPException(status_code=403, detail="You do not have access to this conversation")
    return conversation


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(conversation_id: str, db: Session = Depends(get_db), user: UserContext = Depends(get_current_user)) -> None:
    conversation = db.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if not user.is_admin and conversation.owner_oid != user.oid:
        raise HTTPException(status_code=403, detail="You do not have access to this conversation")
    db.delete(conversation)
    db.commit()


@router.post("/{conversation_id}/messages/stream")
def stream_message(conversation_id: str, payload: ChatRequest, db: Session = Depends(get_db), user: UserContext = Depends(get_current_user)) -> StreamingResponse:
    conversation = db.get(Conversation, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if not user.is_admin and conversation.owner_oid != user.oid:
        raise HTTPException(status_code=403, detail="You do not have access to this conversation")
    return StreamingResponse(stream_chat(db, conversation, payload.content, payload.mode, payload.top_k, payload.search_mode, payload.semantic_ranking, user), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"})
