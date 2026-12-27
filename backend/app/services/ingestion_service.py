# ingestion_service.py
"""
Ingestion Service Module

Validates incoming documents (size, type) and converts them to plain text
via the parser factory. Accepts either an uploaded file or pasted text.
"""

from app.exceptions import DocumentTooLargeError
from app.ingestion.base import ParsedDocument
from app.ingestion.parser_factory import ParserFactory
from app.ingestion.text_parser import TextParser

BYTES_PER_MB = 1024 * 1024


class IngestionService:
    """Turns raw uploads or pasted text into a ParsedDocument."""

    def __init__(self, max_upload_mb: int) -> None:
        self._max_upload_mb = max_upload_mb

    def ingest_file(self, filename: str, data: bytes) -> ParsedDocument:
        """
        Parses an uploaded file.

        Args:
            filename: Original filename; its extension selects the parser.
            data: Raw file bytes.

        Returns:
            The extracted text with its source metadata.

        Raises:
            DocumentTooLargeError: If the file exceeds the upload limit.
            UnsupportedDocumentError: If the file type has no parser.
            DocumentParseError: If no text can be extracted.
        """
        self._check_size(data)
        parser = ParserFactory.create(filename)
        text = parser.parse(data)
        return ParsedDocument(text=text, mime_type=parser.mime_type, filename=filename)

    def ingest_text(self, text: str) -> ParsedDocument:
        """
        Wraps pasted text (an incident description or email body).

        Raises:
            DocumentTooLargeError: If the text exceeds the upload limit.
            DocumentParseError: If the text is empty.
        """
        data = text.encode("utf-8")
        self._check_size(data)
        parser = TextParser()
        return ParsedDocument(text=parser.parse(data), mime_type=parser.mime_type)

    def _check_size(self, data: bytes) -> None:
        if len(data) > self._max_upload_mb * BYTES_PER_MB:
            raise DocumentTooLargeError(self._max_upload_mb)
