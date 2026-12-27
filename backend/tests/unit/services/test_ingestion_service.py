# test_ingestion_service.py
"""Unit tests for IngestionService."""

import pytest

from app.exceptions import DocumentParseError, DocumentTooLargeError, UnsupportedDocumentError
from app.services.ingestion_service import IngestionService


class TestIngestionService:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.service = IngestionService(max_upload_mb=1)

    def test_ingest_file_txt_returns_text_and_metadata(self) -> None:
        result = self.service.ingest_file("incident.txt", b"Reactor R-101 temperature excursion")

        assert result.text == "Reactor R-101 temperature excursion"
        assert result.filename == "incident.txt"
        assert result.mime_type == "text/plain"

    def test_ingest_file_over_limit_raises_too_large(self) -> None:
        with pytest.raises(DocumentTooLargeError, match="1 MB"):
            self.service.ingest_file("big.txt", b"x" * (1024 * 1024 + 1))

    def test_ingest_file_unsupported_type_raises_unsupported(self) -> None:
        with pytest.raises(UnsupportedDocumentError):
            self.service.ingest_file("data.xlsx", b"123")

    def test_ingest_text_returns_document_without_filename(self) -> None:
        result = self.service.ingest_text("  pasted incident  ")

        assert result.text == "pasted incident"
        assert result.filename is None

    def test_ingest_text_blank_raises_parse_error(self) -> None:
        with pytest.raises(DocumentParseError):
            self.service.ingest_text("   ")
