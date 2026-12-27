# ingest.py
"""Document ingestion endpoint: file upload or pasted text to plain text."""

from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from app.api.deps import get_ingestion_service
from app.ingestion.base import ParsedDocument
from app.schemas.ingestion import IngestResponse
from app.services.ingestion_service import IngestionService

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("", response_model=IngestResponse)
async def ingest_document(
    file: Optional[UploadFile] = File(None),
    text: Optional[str] = Form(None),
    service: IngestionService = Depends(get_ingestion_service),
) -> IngestResponse:
    """Extracts text from an uploaded PDF/EML/TXT file, or accepts pasted text."""
    if file is not None and file.filename:
        parsed: ParsedDocument = service.ingest_file(file.filename, await file.read())
    elif text is not None:
        parsed = service.ingest_text(text)
    else:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, "Provide either a 'file' or 'text'."
        )
    return IngestResponse(
        filename=parsed.filename,
        mime_type=parsed.mime_type,
        text=parsed.text,
        char_count=len(parsed.text),
    )
