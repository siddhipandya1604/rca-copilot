# test_graph.py
"""Unit tests for the RCA workflow using a fake LLM."""

from app.ai.graph.builder import NODE_LABELS, build_rca_graph
from app.ai.schemas import CapaPlan, ExtractedFields
from tests.conftest import FakeLLM


class TestRcaGraph:
    def test_invoke_runs_every_llm_step_once_and_returns_result(
        self, fake_llm: FakeLLM, source_text: str
    ) -> None:
        graph = build_rca_graph(fake_llm)

        state = graph.invoke({"raw_text": source_text})

        assert len(fake_llm.calls) == 6
        assert state["result"].batch_no == "AT-2025-114"
        assert state["result"].capa_actions[0].description == "Track column injections"

    def test_invoke_passes_source_and_prior_context_to_later_steps(
        self, fake_llm: FakeLLM, source_text: str
    ) -> None:
        build_rca_graph(fake_llm).invoke({"raw_text": source_text})

        capa_user_prompt = next(u for _, u, schema in fake_llm.calls if schema is CapaPlan)
        assert source_text in capa_user_prompt
        assert "CONTEXT - causes" in capa_user_prompt
        assert "Column used beyond SOP limit" in capa_user_prompt

    def test_invoke_includes_guardrail_system_prompt(
        self, fake_llm: FakeLLM, source_text: str
    ) -> None:
        build_rca_graph(fake_llm).invoke({"raw_text": source_text})

        system = next(s for s, _, schema in fake_llm.calls if schema is ExtractedFields)
        assert "Never state that a cause is confirmed" in system

    def test_stream_updates_cover_every_labelled_node(
        self, fake_llm: FakeLLM, source_text: str
    ) -> None:
        graph = build_rca_graph(fake_llm)

        updates = graph.stream({"raw_text": source_text}, stream_mode="updates")
        nodes = {name for update in updates for name in update}

        assert nodes == set(NODE_LABELS)
