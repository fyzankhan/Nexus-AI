from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class ConversationCreate(BaseModel):
    title: str = Field(default="New conversation", min_length=1, max_length=200)


class ConversationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    created_at: datetime
    updated_at: datetime


class MessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    role: str
    content: str
    model: str | None = None
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    latency_ms: int | None = None
    error: str | None = None
    mode: str = "general"
    citations: list[dict[str, object]] = Field(default_factory=list)
    retrieval_latency_ms: int | None = None
    generation_latency_ms: int | None = None
    grounded: bool = False
    created_at: datetime


class ConversationDetail(ConversationRead):
    messages: list[MessageRead] = Field(default_factory=list)


class ChatRequest(BaseModel):
    content: str = Field(min_length=1, max_length=10000)
    mode: str = Field(default="general", pattern="^(general|knowledge)$")
    top_k: int | None = Field(default=None, ge=1, le=20)
    search_mode: str | None = Field(default=None, pattern="^(keyword|vector|hybrid)$")
    semantic_ranking: bool = False
