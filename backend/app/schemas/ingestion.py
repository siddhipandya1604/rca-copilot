# ingestion.py
"""Response schema for the document ingestion endpoint."""

from typing import Optional

from pydantic import BaseModel


class IngestResponse(BaseModel):
    """Extracted text returned to the client, ready for AI analysis."""

    filename: Optional[str] = None
    mime_type: str
    text: str
    char_count: int
