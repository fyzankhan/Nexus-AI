from datetime import datetime, timezone
from uuid import uuid4

from openai import APIConnectionError, APIStatusError, APITimeoutError, RateLimitError
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.features.chat.client import get_embedding_client
from app.core.security import UserContext
from .models import Document
from .search import delete_document_chunks, ensure_index, upload_chunks
from .storage import delete_blob, download_blob, upload_blob
from .text import chunk_text, extract_text


def _embedding_client_error_message(exc: Exception) -> str:
    if isinstance(exc, RateLimitError):
        return "Azure OpenAI embedding rate limit reached."
    if isinstance(exc, APITimeoutError):
        return "Azure OpenAI embedding request timed out."
    if isinstance(exc, APIConnectionError):
        return "Could not connect to Azure OpenAI embeddings."
    if isinstance(exc, APIStatusError):
        return f"Azure OpenAI embeddings returned an error ({exc.status_code})."
    return str(exc)


def process_document(db: Session, document: Document, data: bytes | None = None) -> Document:
    settings = get_settings()
    try:
        document.status = "processing"
        document.error = None
        db.commit()
        contents = data if data is not None else download_blob(document.blob_name)
        text = extract_text(document.filename, contents)
        chunks = chunk_text(text, settings.document_chunk_size, settings.document_chunk_overlap)
        if not settings.azure_openai_embedding_deployment:
            raise RuntimeError("Set AZURE_OPENAI_EMBEDDING_DEPLOYMENT to process documents.")
        vectors: list[list[float]] = []
        for start in range(0, len(chunks), 16):
            response = get_embedding_client().embeddings.create(model=settings.azure_openai_embedding_deployment, input=chunks[start:start + 16])
            vectors.extend(item.embedding for item in response.data)
        ensure_index()
        search_documents = [{"chunk_id": f"{document.id}-{index}", "document_id": document.id, "owner_oid": document.owner_oid or "", "content": chunk, "filename": document.filename, "chunk_index": index, "embedding": vector} for index, (chunk, vector) in enumerate(zip(chunks, vectors, strict=True))]
        upload_chunks(search_documents)
        document.status = "completed"
        document.chunk_count = len(chunks)
        document.processed_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(document)
        return document
    except (RateLimitError, APITimeoutError, APIConnectionError, APIStatusError, RuntimeError, ValueError) as exc:
        db.rollback()
        document = db.get(Document, document.id) or document
        document.status = "failed"
        document.error = _embedding_client_error_message(exc)
        db.commit()
        db.refresh(document)
        return document


def remove_document(db: Session, document: Document) -> None:
    delete_document_chunks(document.id)
    delete_blob(document.blob_name)
    db.delete(document)
    db.commit()


def create_document(db: Session, filename: str, content_type: str, data: bytes, user: UserContext) -> Document:
    document_id = str(uuid4())
    blob_name = f"{document_id}/{filename}"
    document = Document(id=document_id, filename=filename, content_type=content_type, size_bytes=len(data), blob_name=blob_name, status="processing", owner_oid=user.oid, tenant_id=user.tenant_id)
    db.add(document)
    db.commit()
    db.refresh(document)
    try:
        upload_blob(blob_name, data, content_type)
    except Exception as exc:
        document.status = "failed"
        document.error = str(exc)
        db.commit()
        db.refresh(document)
        return document
    return process_document(db, document, data)
