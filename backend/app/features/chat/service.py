import json
import time
from collections.abc import Generator
from datetime import datetime, timezone

from openai import APIConnectionError, APIStatusError, APITimeoutError, RateLimitError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from .client import get_azure_client
from .models import Conversation, Message


def sse(event: str, payload: dict[str, object]) -> str:
    return f"event: {event}\ndata: {json.dumps(payload)}\n\n"


def stream_chat(db: Session, conversation: Conversation, content: str) -> Generator[str, None, None]:
    user_message = Message(conversation_id=conversation.id, role="user", content=content)
    db.add(user_message)
    db.commit()
    db.refresh(user_message)

    history = db.scalars(select(Message).where(Message.conversation_id == conversation.id).order_by(Message.created_at, Message.id)).all()
    messages = [{"role": message.role, "content": message.content} for message in history if message.role in {"user", "assistant"} and not message.error]
    started = time.perf_counter()
    answer_parts: list[str] = []
    usage = None
    try:
        settings = get_settings()
        stream = get_azure_client().chat.completions.create(
            model=settings.azure_openai_deployment,
            messages=messages,
            stream=True,
            stream_options={"include_usage": True},
        )
        for chunk in stream:
            if chunk.usage:
                usage = chunk.usage
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta.content
            if delta:
                answer_parts.append(delta)
                yield sse("delta", {"content": delta})

        latency_ms = round((time.perf_counter() - started) * 1000)
        assistant = Message(
            conversation_id=conversation.id,
            role="assistant",
            content="".join(answer_parts),
            model=settings.azure_openai_deployment,
            prompt_tokens=usage.prompt_tokens if usage else None,
            completion_tokens=usage.completion_tokens if usage else None,
            total_tokens=usage.total_tokens if usage else None,
            latency_ms=latency_ms,
        )
        db.add(assistant)
        conversation.updated_at = datetime.now(timezone.utc)
        db.commit()
        yield sse("done", {"message_id": assistant.id, "latency_ms": latency_ms, "total_tokens": assistant.total_tokens})
    except (RateLimitError, APITimeoutError, APIConnectionError, APIStatusError, RuntimeError) as exc:
        db.rollback()
        latency_ms = round((time.perf_counter() - started) * 1000)
        message = str(exc)
        if isinstance(exc, RateLimitError):
            message = "Azure OpenAI rate limit reached. Please try again shortly."
        elif isinstance(exc, APITimeoutError):
            message = "Azure OpenAI timed out. Please try again."
        elif isinstance(exc, APIConnectionError):
            message = "Could not connect to Azure OpenAI. Check the endpoint and network."
        elif isinstance(exc, APIStatusError):
            message = f"Azure OpenAI returned an error ({exc.status_code})."
        yield sse("error", {"message": message, "latency_ms": latency_ms})
