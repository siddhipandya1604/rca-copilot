# conftest.py
"""Shared pytest fixtures available to all test modules."""

from datetime import date
from typing import Any, Dict, Iterator, List, Tuple, Type
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from pydantic import BaseModel
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.ai.llm.base import LLMClient, SchemaT
from app.ai.schemas import (
    CapaDraft,
    CapaPlan,
    CauseAnalysis,
    CauseDraft,
    EvidenceGapDraft,
    EvidenceGaps,
    ExtractedFields,
    FishboneCauseDraft,
    FishboneDraft,
    WhyChain,
    WhyStepDraft,
)
from app.db.session import get_session
from app.main import create_app
from app.models import Base
from app.models.enums import CapaType, CauseType, FishboneCategory, Severity


@pytest.fixture
def investigation_payload() -> Dict[str, Any]:
    """A realistic AI-populated investigation request body."""
    return {
        "title": "HPLC assay OOS on API batch",
        "status": "draft",
        "product": "Atorvastatin Calcium",
        "batch_no": "AT-2025-114",
        "severity": "major",
        "detected_on": "2025-11-03",
        "problem_statement": "Assay result 94.1% against specification 98.0-102.0%.",
        "documents": [{"filename": "oos.txt", "extracted_text": "Assay OOS ..."}],
        "why_steps": [
            {
                "level": 1,
                "question": "Why was assay low?",
                "answer": "Column degraded",
                "origin": "ai",
            }
        ],
        "fishbone_causes": [{"category": "machine", "cause": "Aged HPLC column", "origin": "ai"}],
        "root_causes": [
            {
                "cause_type": "root",
                "description": "Column not replaced per schedule",
                "confidence": 0.7,
                "source_snippet": "Column in use for 14 months",
                "origin": "ai",
            }
        ],
        "missing_evidence": [
            {"item": "Column usage log", "reason": "Not attached", "origin": "ai"}
        ],
        "capa_actions": [
            {
                "capa_type": "preventive",
                "description": "Add column lifetime tracking",
                "rationale": "Prevents use beyond qualified life",
                "origin": "ai",
            }
        ],
    }


@pytest.fixture
def mock_investigation_repository() -> MagicMock:
    """A repository double whose lookups return nothing by default."""
    repo = MagicMock()
    repo.find_by_id.return_value = None
    repo.save.side_effect = lambda investigation: investigation
    return repo


@pytest.fixture
def db_session() -> Iterator[Session]:
    """An isolated in-memory SQLite session with the full schema."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, expire_on_commit=False)()
    yield session
    session.close()


@pytest.fixture
def client(db_session: Session) -> Iterator[TestClient]:
    """A TestClient whose DB dependency points at the in-memory session."""
    app = create_app()
    app.dependency_overrides[get_session] = lambda: db_session
    with TestClient(app) as test_client:
        yield test_client


class FakeLLM(LLMClient):
    """Returns canned schema instances; records every call (no network)."""

    def __init__(self, responses: Dict[Type[BaseModel], BaseModel]) -> None:
        self.responses = responses
        self.calls: List[Tuple[str, str, Type[BaseModel]]] = []

    def generate(self, system: str, user: str, schema: Type[SchemaT]) -> SchemaT:
        self.calls.append((system, user, schema))
        return self.responses[schema]  # type: ignore[return-value]


SOURCE_TEXT = (
    "Batch AT-2025-114 assay was 94.1%. The column usage log shows 1,150 injections; "
    "the SOP recommends review after 800 injections. Calibration record was not attached."
)


@pytest.fixture
def source_text() -> str:
    """Incident text the fake LLM's quotes are taken from."""
    return SOURCE_TEXT


@pytest.fixture
def fake_llm() -> FakeLLM:
    """A FakeLLM with one complete, plausible answer per workflow step."""
    return FakeLLM(
        {
            ExtractedFields: ExtractedFields(
                title="Low assay on AT-2025-114",
                product="Atorvastatin",
                batch_no="AT-2025-114",
                equipment="HPLC-07",
                detected_on=date(2025, 11, 3),
                severity=Severity.MAJOR,
                problem_statement="Assay 94.1%.",
            ),
            WhyChain: WhyChain(
                steps=[
                    WhyStepDraft(level=2, question="Why 2?", answer="Column aged"),
                    WhyStepDraft(level=1, question="Why 1?", answer="Assay low"),
                ]
            ),
            FishboneDraft: FishboneDraft(
                causes=[FishboneCauseDraft(category=FishboneCategory.MACHINE, cause="Aged column")]
            ),
            CauseAnalysis: CauseAnalysis(
                causes=[
                    CauseDraft(
                        cause_type=CauseType.ROOT,
                        description="Column used beyond SOP limit",
                        confidence=0.85,
                        source_snippet="shows 1,150 injections",
                    ),
                    CauseDraft(
                        cause_type=CauseType.CONTRIBUTING,
                        description="Invented cause",
                        confidence=0.9,
                        source_snippet="this text is not in the source",
                    ),
                ]
            ),
            EvidenceGaps: EvidenceGaps(
                items=[EvidenceGapDraft(item="Calibration record", reason="Not attached")]
            ),
            CapaPlan: CapaPlan(
                actions=[
                    CapaDraft(
                        capa_type=CapaType.PREVENTIVE,
                        description="Track column injections",
                        rationale="Prevents overuse",
                    )
                ]
            ),
        }
    )
