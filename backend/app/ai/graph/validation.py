# validation.py
"""
Result assembly and guardrails for the RCA workflow.

Pure functions (no LLM, no I/O): turn the raw model drafts into the final
AnalysisResult, verify quoted evidence against the source text, and flag
what is missing. AI causes are never marked as confirmed here.
"""

import re
from typing import List, Optional

from app.ai.graph.state import RCAState
from app.ai.schemas import CauseDraft
from app.models.enums import CauseStatus, Origin
from app.schemas.analysis import AnalysisResult
from app.schemas.investigation import (
    CapaActionIn,
    FishboneCauseIn,
    MissingEvidenceIn,
    RootCauseIn,
    SourceDocumentIn,
    WhyStepIn,
)

UNTITLED = "Untitled investigation"
UNVERIFIED_CONFIDENCE_CAP = 0.4
MAX_EVIDENCE_GAPS = 10
SUPPORTED_MIN_CONFIDENCE = 0.6
_REQUIRED_FIELDS = {
    "product": "Product",
    "batch_no": "Batch number",
    "equipment": "Equipment",
    "detected_on": "Date detected",
    "severity": "Severity classification",
}


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def _is_quoted_in(snippet: str, source: str) -> bool:
    return bool(snippet.strip()) and _normalize(snippet) in _normalize(source)


def _to_root_cause(draft: CauseDraft, source: str) -> RootCauseIn:
    """Grounds a drafted cause: unverifiable quotes are dropped and confidence is capped."""
    confidence = max(0.0, min(1.0, draft.confidence))
    snippet: Optional[str] = draft.source_snippet
    verified = bool(snippet) and _is_quoted_in(snippet or "", source)
    if not verified:
        snippet = None
    if not verified:
        confidence = min(confidence, UNVERIFIED_CONFIDENCE_CAP)
    status = (
        CauseStatus.EVIDENCE_SUPPORTED
        if verified and confidence >= SUPPORTED_MIN_CONFIDENCE
        else CauseStatus.SUGGESTED
    )
    return RootCauseIn(
        cause_type=draft.cause_type,
        description=draft.description,
        confidence=confidence,
        status=status,
        source_snippet=snippet,
        origin=Origin.AI,
    )


def build_result(state: RCAState) -> AnalysisResult:
    """
    Assembles the final AnalysisResult from the workflow state.

    Args:
        state: Workflow state containing the drafts produced by earlier nodes.

    Returns:
        A form-shaped result with every child marked origin=ai and a list of warnings.
    """
    source = state["raw_text"]
    extracted = state["extracted"]
    warnings: List[str] = list(state.get("warnings", []))

    for field, label in _REQUIRED_FIELDS.items():
        if getattr(extracted, field) is None:
            warnings.append(f"{label} was not found in the document.")

    drafts = state["causes"].causes
    causes = [_to_root_cause(d, source) for d in drafts]
    pairs = zip(drafts, causes, strict=True)
    unverified = sum(1 for d, c in pairs if d.source_snippet and not c.source_snippet)
    if unverified:
        warnings.append(
            f"{unverified} suggested cause(s) cited text not found verbatim in the document; "
            "their quotes were removed and confidence reduced."
        )
    if not any(c.cause_type.value == "root" for c in causes):
        warnings.append("No root cause could be proposed from the available information.")

    gaps = state["gaps"].items
    if len(gaps) > MAX_EVIDENCE_GAPS:
        warnings.append(
            f"{len(gaps) - MAX_EVIDENCE_GAPS} lower-priority evidence item(s) were left out "
            "to keep the checklist actionable."
        )
        gaps = gaps[:MAX_EVIDENCE_GAPS]

    steps = sorted(state["why_chain"].steps, key=lambda s: s.level)
    return AnalysisResult(
        title=extracted.title or UNTITLED,
        deviation_ref=extracted.deviation_ref,
        product=extracted.product,
        batch_no=extracted.batch_no,
        equipment=extracted.equipment,
        area=extracted.area,
        detected_on=extracted.detected_on,
        severity=extracted.severity,
        problem_statement=extracted.problem_statement,
        immediate_action=extracted.immediate_action,
        documents=[SourceDocumentIn(filename=state.get("filename"), extracted_text=source)],
        why_steps=[WhyStepIn(**s.model_dump(), origin=Origin.AI) for s in steps],
        fishbone_causes=[
            FishboneCauseIn(**c.model_dump(), origin=Origin.AI) for c in state["fishbone"].causes
        ],
        root_causes=causes,
        missing_evidence=[
            MissingEvidenceIn(**g.model_dump(), origin=Origin.AI) for g in gaps
        ],
        capa_actions=[
            CapaActionIn(**a.model_dump(), origin=Origin.AI) for a in state["capa"].actions
        ],
        warnings=warnings,
    )
