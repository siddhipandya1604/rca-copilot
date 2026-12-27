# pdf_parser.py
"""PDF parser built on PyMuPDF."""

import pymupdf

from app.exceptions import DocumentParseError
from app.ingestion.base import DocumentParser


class PdfParser(DocumentParser):
    """Extracts the text layer of a PDF, page by page."""

    mime_type = "application/pdf"

    def parse(self, data: bytes) -> str:
        try:
            with pymupdf.open(stream=data, filetype="pdf") as pdf:  # type: ignore[no-untyped-call]
                pages = [page.get_text() for page in pdf]
        except Exception as exc:  # PyMuPDF raises several unrelated error types
            raise DocumentParseError("The PDF could not be read.") from exc
        text = "\n\n".join(p.strip() for p in pages if p.strip())
        if not text:
            raise DocumentParseError(
                "The PDF has no extractable text (it may be a scan). Paste the text instead."
            )
        return text
