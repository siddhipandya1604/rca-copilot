# test_parsers.py
"""Unit tests for the document parsers and ParserFactory."""

import pymupdf
import pytest

from app.exceptions import DocumentParseError, UnsupportedDocumentError
from app.ingestion.email_parser import EmailParser
from app.ingestion.parser_factory import ParserFactory
from app.ingestion.pdf_parser import PdfParser
from app.ingestion.text_parser import TextParser

EML = (
    b"From: qa@plant.com\r\nTo: qc@plant.com\r\nSubject: OOS batch AT-114\r\n"
    b"Date: Mon, 03 Nov 2025 09:00:00 +0000\r\nContent-Type: text/plain\r\n\r\n"
    b"Assay was 94.1% against 98-102%.\r\n"
)
HTML_EML = (
    b"Subject: Excursion\r\nContent-Type: text/html\r\n\r\n"
    b"<html><body><p>Reactor <b>temp</b> excursion</p></body></html>\r\n"
)


def _pdf_bytes(text: str) -> bytes:
    doc = pymupdf.open()
    if text:
        doc.new_page().insert_text((72, 72), text)
    else:
        doc.new_page()
    return bytes(doc.tobytes())


class TestTextParser:
    def test_parse_utf8_text_returns_stripped_text(self) -> None:
        assert TextParser().parse("  hello\n".encode()) == "hello"

    def test_parse_blank_text_raises_parse_error(self) -> None:
        with pytest.raises(DocumentParseError, match="empty"):
            TextParser().parse(b"   \n")


class TestPdfParser:
    def test_parse_pdf_with_text_returns_text(self) -> None:
        assert "Assay OOS" in PdfParser().parse(_pdf_bytes("Assay OOS"))

    def test_parse_pdf_without_text_layer_raises_parse_error(self) -> None:
        with pytest.raises(DocumentParseError, match="no extractable text"):
            PdfParser().parse(_pdf_bytes(""))

    def test_parse_corrupt_pdf_raises_parse_error(self) -> None:
        with pytest.raises(DocumentParseError, match="could not be read"):
            PdfParser().parse(b"not a pdf")


class TestEmailParser:
    def test_parse_plain_email_keeps_headers_and_body(self) -> None:
        text = EmailParser().parse(EML)

        assert "Subject: OOS batch AT-114" in text
        assert "Assay was 94.1%" in text

    def test_parse_html_email_strips_tags(self) -> None:
        text = EmailParser().parse(HTML_EML)

        assert "<b>" not in text
        assert "temp" in text

    def test_parse_email_without_body_raises_parse_error(self) -> None:
        with pytest.raises(DocumentParseError):
            EmailParser().parse(b"Subject: empty\r\n\r\n")


class TestParserFactory:
    @pytest.mark.parametrize(
        ("filename", "parser_cls"),
        [
            ("report.pdf", PdfParser),
            ("REPORT.PDF", PdfParser),
            ("mail.eml", EmailParser),
            ("notes.txt", TextParser),
            ("notes.md", TextParser),
        ],
    )
    def test_create_known_extension_returns_matching_parser(
        self, filename: str, parser_cls: type
    ) -> None:
        assert isinstance(ParserFactory.create(filename), parser_cls)

    @pytest.mark.parametrize("filename", ["a.docx", "noextension", "x.exe"])
    def test_create_unknown_extension_raises_unsupported(self, filename: str) -> None:
        with pytest.raises(UnsupportedDocumentError):
            ParserFactory.create(filename)
