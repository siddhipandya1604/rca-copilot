# base.py
"""Parser contract and the value object every parser returns."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ParsedDocument:
    """Plain text extracted from an uploaded or pasted document."""

    text: str
    mime_type: str
    filename: Optional[str] = None


class DocumentParser(ABC):
    """Turns raw document bytes into plain text."""

    mime_type: str

    @abstractmethod
    def parse(self, data: bytes) -> str:
        """
        Extracts readable text from the document.

        Args:
            data: Raw file contents.

        Returns:
            The extracted text.

        Raises:
            DocumentParseError: If the file is unreadable or has no text.
        """
