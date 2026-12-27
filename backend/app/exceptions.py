# exceptions.py
"""Domain-specific exceptions for the application."""

from uuid import UUID


class AppError(Exception):
    """Base exception for all application errors."""


class InvestigationNotFoundError(AppError):
    """Raised when an investigation does not exist or has been deleted."""

    def __init__(self, investigation_id: UUID) -> None:
        super().__init__(f"Investigation {investigation_id} not found.")


class UnsupportedDocumentError(AppError):
    """Raised when an uploaded file type has no registered parser."""

    def __init__(self, filename: str) -> None:
        super().__init__(f"Unsupported document type: '{filename}'. Use PDF, EML or TXT.")


class DocumentTooLargeError(AppError):
    """Raised when an upload exceeds the configured size limit."""

    def __init__(self, max_mb: int) -> None:
        super().__init__(f"Document exceeds the {max_mb} MB upload limit.")


class DocumentParseError(AppError):
    """Raised when a document cannot be read or contains no extractable text."""


class AIProviderError(AppError):
    """Raised when the LLM provider fails after retries and fallback."""
