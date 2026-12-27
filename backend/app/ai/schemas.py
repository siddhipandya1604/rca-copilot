# schemas.py
"""Pydantic schemas describing what the LLM must return at each graph step."""

from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field

from app.models.enums import CapaType, CauseType, FishboneCategory, Severity


class ExtractedFields(BaseModel):
    """Header fields pulled from the incident document; null when not stated."""

    title: Optional[str] = Field(None, description="Short title of the incident.")
    deviation_ref: Optional[str] = Field(None, description="Deviation / OOS number if stated.")
    product: Optional[str] = None
    batch_no: Optional[str] = None
    equipment: Optional[str] = None
    area: Optional[str] = Field(None, description="Site, plant, block or department.")
    detected_on: Optional[date] = Field(None, description="ISO date the event was detected.")
    severity: Optional[Severity] = Field(None, description="Only if stated or clearly implied.")
    problem_statement: Optional[str] = Field(None, description="Factual 2-4 sentence summary.")
    immediate_action: Optional[str] = Field(None, description="Containment already taken.")


class WhyStepDraft(BaseModel):
    """One level of the 5 Whys chain."""

    level: int = Field(ge=1, le=10)
    question: str
    answer: str
    evidence_ref: Optional[str] = Field(None, description="Short quote or fact supporting it.")


class WhyChain(BaseModel):
    """The 5 Whys chain, from the problem down to the deepest cause."""

    steps: List[WhyStepDraft]


class FishboneCauseDraft(BaseModel):
    """A candidate cause in one Ishikawa 6M category."""

    category: FishboneCategory
    cause: str


class FishboneDraft(BaseModel):
    """Candidate causes across the 6M categories."""

    causes: List[FishboneCauseDraft]


class CauseDraft(BaseModel):
    """A probable root cause or contributing factor."""

    cause_type: CauseType
    description: str
    confidence: float = Field(ge=0, le=1, description="0-1 strength of support in the evidence.")
    source_snippet: Optional[str] = Field(
        None, description="Exact verbatim quote from the document supporting this cause."
    )


class CauseAnalysis(BaseModel):
    """Probable root causes and contributing factors."""

    causes: List[CauseDraft]


class EvidenceGapDraft(BaseModel):
    """Evidence still needed before the cause can be confirmed."""

    item: str
    reason: str


class EvidenceGaps(BaseModel):
    """Missing evidence or information."""

    items: List[EvidenceGapDraft]


class CapaDraft(BaseModel):
    """A recommended corrective or preventive action."""

    capa_type: CapaType
    description: str
    rationale: str = Field(description="Short explanation linking it to a cause.")
    owner_role: Optional[str] = Field(None, description="Role, not a person's name.")
    due_in_days: Optional[int] = Field(None, ge=0)
    effectiveness_check: Optional[str] = None


class CapaPlan(BaseModel):
    """Recommended CAPA actions."""

    actions: List[CapaDraft]
