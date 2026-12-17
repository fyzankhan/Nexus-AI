from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.core.config import get_settings
from app.core.security import UserContext, get_current_user
from .models import Document
from .schemas import DocumentRead
from .service import create_document, process_document, remove_document

router = APIRouter(prefix="/documents", tags=["documents"])
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


@router.post("", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db), user: UserContext = Depends(get_current_user)) -> Document:
    safe_filename = Path(file.filename or "").name
    extension = Path(safe_filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only PDF, DOCX, and TXT files are supported")
    data = await file.read(get_settings().max_upload_size_bytes + 1)
    if len(data) > get_settings().max_upload_size_bytes:
        raise HTTPException(status_code=413, detail=f"Files must be {get_settings().max_upload_size_bytes} bytes or smaller")
    if not data:
        raise HTTPException(status_code=400, detail="The uploaded file is empty")
    content_type = file.content_type or "application/octet-stream"
    if extension == ".pdf" and not data.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="The file does not match its PDF extension")
    if extension == ".docx" and not data.startswith(b"PK"):
        raise HTTPException(status_code=400, detail="The file does not match its DOCX extension")
    return create_document(db, safe_filename or f"document{extension}", content_type, data, user)


@router.get("", response_model=list[DocumentRead])
def list_documents(db: Session = Depends(get_db), user: UserContext = Depends(get_current_user)) -> list[Document]:
    query = select(Document).order_by(Document.uploaded_at.desc())
    if not user.is_admin:
        query = query.where(Document.owner_oid == user.oid)
    return list(db.scalars(query).all())


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: str, db: Session = Depends(get_db), user: UserContext = Depends(get_current_user)) -> None:
    document = db.get(Document, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    if not user.is_admin and document.owner_oid != user.oid:
        raise HTTPException(status_code=403, detail="You do not have access to this document")
    try:
        remove_document(db, document)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Unable to remove document from Azure resources: {exc}") from exc


@router.post("/{document_id}/retry", response_model=DocumentRead)
def retry_document(document_id: str, db: Session = Depends(get_db), user: UserContext = Depends(get_current_user)) -> Document:
    document = db.get(Document, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    if not user.is_admin and document.owner_oid != user.oid:
        raise HTTPException(status_code=403, detail="You do not have access to this document")
    return process_document(db, document)
