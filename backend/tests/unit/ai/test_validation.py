# test_validation.py
"""Unit tests for result assembly and evidence guardrails."""

from typing import Any, Dict

import pytest

from app.ai.graph.validation import MAX_EVIDENCE_GAPS, UNTITLED, build_result
from app.ai.schemas import (
    CapaPlan,
    CauseAnalysis,
    CauseDraft,
    EvidenceGapDraft,
    EvidenceGaps,
    ExtractedFields,
    FishboneDraft,
    WhyChain,
)
from app.models.enums import CauseStatus, CauseType, Origin
from tests.conftest import FakeLLM


def _state(fake_llm: FakeLLM, source: str, **overrides: Any) -> Dict[str, Any]:
    r = fake_llm.responses
    state: Dict[str, Any] = {
        "raw_text": source,
        "filename": "oos.txt",
        "extracted": r[ExtractedFields],
        "why_chain": r[WhyChain],
        "fishbone": r[FishboneDraft],
        "causes": r[CauseAnalysis],
        "gaps": r[EvidenceGaps],
        "capa": r[CapaPlan],
    }
    state.update(overrides)
    return state


class TestBuildResult:
    def test_build_result_marks_every_child_as_ai_origin(
        self, fake_llm: FakeLLM, source_text: str
    ) -> None:
        result = build_result(_state(fake_llm, source_text))  # type: ignore[arg-type]

        children = (
            result.why_steps
            + result.fishbone_causes
            + result.root_causes
            + result.missing_evidence
            + result.capa_actions
        )
        assert children
        assert all(child.origin == Origin.AI for child in children)

    def test_build_result_orders_why_steps_by_level(
        self, fake_llm: FakeLLM, source_text: str
    ) -> None:
        result = build_result(_state(fake_llm, source_text))  # type: ignore[arg-type]

        assert [s.level for s in result.why_steps] == [1, 2]

    def test_build_result_verified_quote_is_evidence_supported(
        self, fake_llm: FakeLLM, source_text: str
    ) -> None:
        cause = build_result(_state(fake_llm, source_text)).root_causes[0]  # type: ignore[arg-type]

        assert cause.status == CauseStatus.EVIDENCE_SUPPORTED
        assert cause.source_snippet == "shows 1,150 injections"
        assert cause.confidence == pytest.approx(0.85)

    def test_build_result_fabricated_quote_is_dropped_and_confidence_capped(
        self, fake_llm: FakeLLM, source_text: str
    ) -> None:
        result = build_result(_state(fake_llm, source_text))  # type: ignore[arg-type]
        invented = result.root_causes[1]

        assert invented.source_snippet is None
        assert invented.confidence == pytest.approx(0.4)
        assert invented.status == CauseStatus.SUGGESTED
        assert any("not found verbatim" in w for w in result.warnings)

    def test_build_result_quote_match_ignores_case_and_whitespace(
        self, fake_llm: FakeLLM, source_text: str
    ) -> None:
        causes = CauseAnalysis(
            causes=[
                CauseDraft(
                    cause_type=CauseType.ROOT,
                    description="x",
                    confidence=0.9,
                    source_snippet="THE SOP   recommends\nreview",
                )
            ]
        )

        result = build_result(_state(fake_llm, source_text, causes=causes))  # type: ignore[arg-type]

        assert result.root_causes[0].status == CauseStatus.EVIDENCE_SUPPORTED

    def test_build_result_never_marks_ai_cause_confirmed(
        self, fake_llm: FakeLLM, source_text: str
    ) -> None:
        result = build_result(_state(fake_llm, source_text))  # type: ignore[arg-type]

        assert all(c.status != CauseStatus.CONFIRMED for c in result.root_causes)

    def test_build_result_missing_fields_produce_warnings_not_values(
        self, fake_llm: FakeLLM, source_text: str
    ) -> None:
        extracted = ExtractedFields(title=None, product="API")

        result = build_result(_state(fake_llm, source_text, extracted=extracted))  # type: ignore[arg-type]

        assert result.title == UNTITLED
        assert result.batch_no is None
        assert "Batch number was not found in the document." in result.warnings

    def test_build_result_without_root_cause_warns(
        self, fake_llm: FakeLLM, source_text: str
    ) -> None:
        state = _state(fake_llm, source_text, causes=CauseAnalysis(causes=[]))

        result = build_result(state)  # type: ignore[arg-type]

        assert any("No root cause" in w for w in result.warnings)

    def test_build_result_keeps_source_document(self, fake_llm: FakeLLM, source_text: str) -> None:
        result = build_result(_state(fake_llm, source_text))  # type: ignore[arg-type]

        assert result.documents[0].extracted_text == source_text
        assert result.documents[0].filename == "oos.txt"


class TestEvidenceGapCap:
    def test_build_result_caps_evidence_gaps_and_warns(
        self, fake_llm: FakeLLM, source_text: str
    ) -> None:
        many = EvidenceGaps(
            items=[EvidenceGapDraft(item=f"Record {n}", reason="needed") for n in range(15)]
        )

        result = build_result(_state(fake_llm, source_text, gaps=many))  # type: ignore[arg-type]

        assert len(result.missing_evidence) == MAX_EVIDENCE_GAPS
        assert result.missing_evidence[0].item == "Record 0"
        assert any("5 lower-priority" in w for w in result.warnings)
