# error_handlers.py
"""Maps domain exceptions to a consistent JSON error envelope."""

from typing import Dict, Tuple, Type

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.exceptions import (
    AIProviderError,
    AppError,
    DocumentParseError,
    DocumentTooLargeError,
    InvestigationNotFoundError,
    UnsupportedDocumentError,
)
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Most specific first is irrelevant: FastAPI resolves by exception MRO.
_ERROR_MAP: Dict[Type[AppError], Tuple[int, str]] = {
    InvestigationNotFoundError: (status.HTTP_404_NOT_FOUND, "not_found"),
    UnsupportedDocumentError: (status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "unsupported_document"),
    DocumentTooLargeError: (status.HTTP_413_CONTENT_TOO_LARGE, "document_too_large"),
    AIProviderError: (status.HTTP_502_BAD_GATEWAY, "ai_provider_error"),
    DocumentParseError: (status.HTTP_422_UNPROCESSABLE_CONTENT, "document_unreadable"),
}


def _envelope(code: str, message: str) -> Dict[str, Dict[str, str]]:
    return {"error": {"code": code, "message": message}}


def register_error_handlers(app: FastAPI) -> None:
    """Registers exception handlers on the application."""

    def _make_handler(status_code: int, code: str):  # type: ignore[no-untyped-def]
        async def handler(_: Request, exc: AppError) -> JSONResponse:
            return JSONResponse(status_code=status_code, content=_envelope(code, str(exc)))

        return handler

    for exc_type, (status_code, code) in _ERROR_MAP.items():
        app.add_exception_handler(exc_type, _make_handler(status_code, code))

    @app.exception_handler(AppError)
    async def _app_error(_: Request, exc: AppError) -> JSONResponse:
        logger.exception("Unhandled application error")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=_envelope("internal_error", str(exc)),
        )
