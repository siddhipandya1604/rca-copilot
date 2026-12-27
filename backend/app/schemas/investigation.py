# investigation.py
"""Pydantic request/response schemas for investigations and their children."""

from datetime import date, datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import (
    CapaType,
    CauseStatus,
    CauseType,
    FishboneCategory,
    InvestigationStatus,
    Origin,
    Severity,
)


class _OrmModel(BaseModel):
    """Base for response models that are built from ORM objects."""

    model_config = ConfigDict(from_attributes=True)


class WhyStepIn(BaseModel):
    """One level of the 5 Whys chain (input)."""

    level: int = Field(ge=1, le=10)
    question: str
    answer: str
    evidence_ref: Optional[str] = None
    origin: Origin = Origin.USER


class FishboneCauseIn(BaseModel):
    """A fishbone cause in one 6M category (input)."""

    category: FishboneCategory
    cause: str
    origin: Origin = Origin.USER


class RootCauseIn(BaseModel):
    """A root or contributing cause (input)."""

    cause_type: CauseType
    description: str
    confidence: Optional[float] = Field(default=None, ge=0, le=1)
    status: CauseStatus = CauseStatus.SUGGESTED
    source_snippet: Optional[str] = None
    origin: Origin = Origin.USER


class MissingEvidenceIn(BaseModel):
    """An outstanding evidence item (input)."""

    item: str
    reason: Optional[str] = None
    resolved: bool = False
    origin: Origin = Origin.USER


class CapaActionIn(BaseModel):
    """A CAPA recommendation (input)."""

    capa_type: CapaType
    description: str
    rationale: Optional[str] = None
    owner_role: Optional[str] = None
    due_in_days: Optional[int] = Field(default=None, ge=0)
    effectiveness_check: Optional[str] = None
    origin: Origin = Origin.USER


class SourceDocumentIn(BaseModel):
    """Raw source text the investigation was derived from (input)."""

    filename: Optional[str] = None
    mime_type: Optional[str] = None
    extracted_text: str


class InvestigationIn(BaseModel):
    """Full investigation payload used for both create (POST) and replace (PUT)."""

    title: str = Field(min_length=1, max_length=255)
    status: InvestigationStatus = InvestigationStatus.DRAFT
    deviation_ref: Optional[str] = None
    product: Optional[str] = None
    batch_no: Optional[str] = None
    equipment: Optional[str] = None
    area: Optional[str] = None
    detected_on: Optional[date] = None
    severity: Optional[Severity] = None
    problem_statement: Optional[str] = None
    immediate_action: Optional[str] = None
    documents: List[SourceDocumentIn] = []
    why_steps: List[WhyStepIn] = []
    fishbone_causes: List[FishboneCauseIn] = []
    root_causes: List[RootCauseIn] = []
    missing_evidence: List[MissingEvidenceIn] = []
    capa_actions: List[CapaActionIn] = []


class WhyStepOut(WhyStepIn, _OrmModel):
    """5 Whys step (output)."""

    id: UUID


class FishboneCauseOut(FishboneCauseIn, _OrmModel):
    """Fishbone cause (output)."""

    id: UUID


class RootCauseOut(RootCauseIn, _OrmModel):
    """Root/contributing cause (output)."""

    id: UUID


class MissingEvidenceOut(MissingEvidenceIn, _OrmModel):
    """Missing evidence item (output)."""

    id: UUID


class CapaActionOut(CapaActionIn, _OrmModel):
    """CAPA action (output)."""

    id: UUID


class SourceDocumentOut(SourceDocumentIn, _OrmModel):
    """Source document (output)."""

    id: UUID


class InvestigationSummary(_OrmModel):
    """Lightweight row for the investigations list."""

    id: UUID
    rca_number: str
    title: str
    status: InvestigationStatus
    product: Optional[str] = None
    batch_no: Optional[str] = None
    severity: Optional[Severity] = None
    updated_at: datetime


class InvestigationOut(InvestigationSummary):
    """Complete investigation (output)."""

    deviation_ref: Optional[str] = None
    equipment: Optional[str] = None
    area: Optional[str] = None
    detected_on: Optional[date] = None
    problem_statement: Optional[str] = None
    immediate_action: Optional[str] = None
    created_at: datetime
    documents: List[SourceDocumentOut] = []
    why_steps: List[WhyStepOut] = []
    fishbone_causes: List[FishboneCauseOut] = []
    root_causes: List[RootCauseOut] = []
    missing_evidence: List[MissingEvidenceOut] = []
    capa_actions: List[CapaActionOut] = []
