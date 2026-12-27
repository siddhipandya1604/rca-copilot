# test_analysis_service.py
"""Unit tests for AnalysisService event streaming."""

from typing import Type

from app.ai.llm.base import LLMClient, SchemaT
from app.exceptions import AIProviderError
from app.services.analysis_service import AnalysisService
from tests.conftest import FakeLLM


class _FailingLLM(LLMClient):
    def __init__(self, error: Exception) -> None:
        self._error = error

    def generate(self, system: str, user: str, schema: Type[SchemaT]) -> SchemaT:
        raise self._error


class TestAnalysisService:
    def test_stream_emits_progress_then_single_result_last(
        self, fake_llm: FakeLLM, source_text: str
    ) -> None:
        events = list(AnalysisService(fake_llm).stream(source_text, "oos.txt"))

        assert [e.event for e in events[:-1]] == ["progress"] * 6
        assert events[-1].event == "result"
        assert events[-1].data["documents"][0]["filename"] == "oos.txt"

    def test_stream_progress_events_carry_labels(self, fake_llm: FakeLLM, source_text: str) -> None:
        events = list(AnalysisService(fake_llm).stream(source_text))

        assert all(e.label for e in events if e.event == "progress")

    def test_stream_provider_failure_yields_error_event_with_message(self) -> None:
        service = AnalysisService(_FailingLLM(AIProviderError("rate limited")))

        events = list(service.stream("text"))

        assert [e.event for e in events] == ["error"]
        assert "rate limited" in (events[0].message or "")

    def test_stream_unexpected_failure_yields_generic_error(self) -> None:
        events = list(AnalysisService(_FailingLLM(RuntimeError("boom"))).stream("text"))

        assert events[0].event == "error"
        assert "boom" not in (events[0].message or "")
