from io import BytesIO

from docx import Document as DocxDocument
from pypdf import PdfReader


SUPPORTED_TYPES = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain",
}


def extract_text(filename: str, data: bytes) -> str:
    extension = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if extension == "pdf":
        text = "\n".join(page.extract_text() or "" for page in PdfReader(BytesIO(data)).pages)
    elif extension == "docx":
        text = "\n".join(paragraph.text for paragraph in DocxDocument(BytesIO(data)).paragraphs)
    elif extension == "txt":
        text = data.decode("utf-8-sig", errors="replace")
    else:
        raise ValueError("Unsupported file type. Upload a PDF, DOCX, or TXT file.")
    text = "\n".join(line.strip() for line in text.splitlines()).strip()
    if not text:
        raise ValueError("No readable text was found in the document.")
    return text


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Document chunk size must be positive and overlap must be smaller than chunk size.")
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = end - overlap
    return chunks
