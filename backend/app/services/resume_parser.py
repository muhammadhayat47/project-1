"""Resume parsing: turn an uploaded PDF/DOCX/TXT into plain text.

Hardening: files are size-limited (a huge upload cannot exhaust memory), PDFs are limited to the
first pages, a corrupt file gives a clear 422 instead of a server error, and DOCX tables are read
(many resume templates put the whole resume inside a table).
"""
from __future__ import annotations

import io

import pdfplumber
from docx import Document
from fastapi import HTTPException, UploadFile

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB: far larger than any real resume
MAX_PDF_PAGES = 30
MAX_TEXT_CHARS = 200_000


async def extract_text(file: UploadFile) -> str:
    filename = (file.filename or "").lower()
    if not filename.endswith((".pdf", ".docx", ".txt")):
        raise HTTPException(status_code=400, detail="Please upload a .pdf, .docx, or .txt resume.")

    # read one byte past the limit so an oversized file is detected without loading all of it
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail=f"That file is too large. The limit is {MAX_UPLOAD_BYTES // (1024 * 1024)} MB.")
    if not content:
        raise HTTPException(status_code=422, detail="That file is empty.")

    if filename.endswith(".pdf"):
        text = _extract_pdf(content)
    elif filename.endswith(".docx"):
        text = _extract_docx(content)
    else:
        text = content.decode("utf-8-sig", errors="replace").strip()
        if not text:
            raise HTTPException(status_code=422, detail="Couldn't find any text in that file.")
    return text[:MAX_TEXT_CHARS]


def _extract_pdf(content: bytes) -> str:
    try:
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            text_parts = [(page.extract_text() or "") for page in pdf.pages[:MAX_PDF_PAGES]]
    except Exception:  # noqa: BLE001 - pdfplumber raises many kinds of errors for broken files
        raise HTTPException(status_code=422, detail="Couldn't open that PDF. It may be damaged or password-protected.") from None
    text = "\n".join(text_parts).strip()
    if not text:
        raise HTTPException(
            status_code=422,
            detail="Couldn't read any text from that PDF — it may be a scanned image. Try a text-based PDF or DOCX.",
        )
    return text


def _extract_docx(content: bytes) -> str:
    try:
        doc = Document(io.BytesIO(content))
    except Exception:  # noqa: BLE001 - python-docx raises several error types for broken files
        raise HTTPException(status_code=422, detail="Couldn't open that document. It may be damaged or not a real .docx file.") from None
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:  # resumes built from a table layout keep their text here
        for row in table.rows:
            seen = set()  # merged cells repeat the same cell object; read each once
            for cell in row.cells:
                if id(cell._tc) in seen:
                    continue
                seen.add(id(cell._tc))
                if cell.text.strip():
                    parts.append(cell.text)
    text = "\n".join(parts).strip()
    if not text:
        raise HTTPException(status_code=422, detail="Couldn't find any text in that document.")
    return text
