# parser_factory.py
"""Parser Factory — selects a DocumentParser from a filename extension."""

from pathlib import PurePath
from typing import Dict, Type

from app.exceptions import UnsupportedDocumentError
from app.ingestion.base import DocumentParser
from app.ingestion.email_parser import EmailParser
from app.ingestion.pdf_parser import PdfParser
from app.ingestion.text_parser import TextParser


class ParserFactory:
    """Registry mapping file extensions to parser classes."""

    _registry: Dict[str, Type[DocumentParser]] = {}

    @classmethod
    def register(cls, extension: str, parser_cls: Type[DocumentParser]) -> None:
        """Registers a parser for a lowercase extension such as ``.pdf``."""
        cls._registry[extension] = parser_cls

    @classmethod
    def create(cls, filename: str) -> DocumentParser:
        """
        Builds the parser for a filename.

        Raises:
            UnsupportedDocumentError: If no parser is registered for the extension.
        """
        extension = PurePath(filename).suffix.lower()
        if extension not in cls._registry:
            raise UnsupportedDocumentError(filename)
        return cls._registry[extension]()


ParserFactory.register(".pdf", PdfParser)
ParserFactory.register(".eml", EmailParser)
ParserFactory.register(".txt", TextParser)
ParserFactory.register(".md", TextParser)
