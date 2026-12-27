# text_parser.py
"""Plain-text parser for pasted text and .txt/.md files."""

from app.exceptions import DocumentParseError
from app.ingestion.base import DocumentParser


class TextParser(DocumentParser):
    """Decodes UTF-8 text, replacing undecodable bytes."""

    mime_type = "text/plain"

    def parse(self, data: bytes) -> str:
        text = data.decode("utf-8", errors="replace").strip()
        if not text:
            raise DocumentParseError("The text document is empty.")
        return text
