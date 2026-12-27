# state.py
"""Shared state flowing through the RCA LangGraph workflow."""

from typing import List, Optional, TypedDict

from app.ai.schemas import (
    CapaPlan,
    CauseAnalysis,
    EvidenceGaps,
    ExtractedFields,
    FishboneDraft,
    WhyChain,
)
from app.schemas.analysis import AnalysisResult


class RCAState(TypedDict, total=False):
    """Each node returns a partial update to these keys."""

    raw_text: str
    filename: Optional[str]
    extracted: ExtractedFields
    why_chain: WhyChain
    fishbone: FishboneDraft
    causes: CauseAnalysis
    gaps: EvidenceGaps
    capa: CapaPlan
    warnings: List[str]
    result: AnalysisResult
