# deps.py
"""FastAPI dependency providers — the single place concrete classes are wired."""

from functools import lru_cache

from fastapi import Depends
from sqlalchemy.orm import Session

from app.ai.llm.base import LLMClient
from app.ai.llm.groq_client import GroqLLMClient
from app.config import get_settings
from app.db.session import get_session
from app.repositories.investigation_repository import PostgresInvestigationRepository
from app.services.analysis_service import AnalysisService
from app.services.ingestion_service import IngestionService
from app.services.investigation_service import InvestigationService


def get_investigation_service(session: Session = Depends(get_session)) -> InvestigationService:
    """Builds an InvestigationService bound to the request's DB session."""
    return InvestigationService(PostgresInvestigationRepository(session))


def get_ingestion_service() -> IngestionService:
    """Builds an IngestionService using the configured upload limit."""
    return IngestionService(max_upload_mb=get_settings().max_upload_mb)


@lru_cache
def get_llm_client() -> LLMClient:
    """Returns the shared Groq client (override in tests with a fake)."""
    settings = get_settings()
    return GroqLLMClient(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        fallback_model=settings.groq_fallback_model,
    )


def get_analysis_service(llm: LLMClient = Depends(get_llm_client)) -> AnalysisService:
    """Builds an AnalysisService (compiles the graph) around the shared LLM client."""
    return AnalysisService(llm)
