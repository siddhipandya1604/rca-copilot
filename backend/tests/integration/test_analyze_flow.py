# test_analyze_flow.py
"""Integration tests for POST /api/v1/analyze (SSE) and saving its result."""

import json
from typing import Any, Dict, List, Tuple

from fastapi.testclient import TestClient

from app.api.deps import get_llm_client
from tests.conftest import FakeLLM


def _parse_sse(body: str) -> List[Tuple[str, Dict[str, Any]]]:
    frames = []
    for block in filter(None, body.split("\n\n")):
        event, data = block.split("\n", 1)
        frames.append((event.removeprefix("event: "), json.loads(data.removeprefix("data: "))))
    return frames


def _use_fake(client: TestClient, fake_llm: FakeLLM) -> None:
    client.app.dependency_overrides[get_llm_client] = lambda: fake_llm  # type: ignore[attr-defined]


class TestAnalyzeFlow:
    def test_analyze_streams_progress_then_form_shaped_result(
        self, client: TestClient, fake_llm: FakeLLM, source_text: str
    ) -> None:
        _use_fake(client, fake_llm)

        response = client.post("/api/v1/analyze", json={"text": source_text})

        frames = _parse_sse(response.text)
        assert response.headers["content-type"].startswith("text/event-stream")
        assert [name for name, _ in frames] == ["progress"] * 6 + ["result"]
        assert frames[-1][1]["data"]["batch_no"] == "AT-2025-114"

    def test_analyze_result_can_be_saved_unchanged_as_investigation(
        self, client: TestClient, fake_llm: FakeLLM, source_text: str
    ) -> None:
        _use_fake(client, fake_llm)
        frames = _parse_sse(client.post("/api/v1/analyze", json={"text": source_text}).text)

        saved = client.post("/api/v1/investigations", json=frames[-1][1]["data"])

        assert saved.status_code == 201
        assert saved.json()["root_causes"][0]["origin"] == "ai"
        assert saved.json()["root_causes"][0]["status"] == "evidence_supported"

    def test_analyze_empty_text_returns_422(self, client: TestClient) -> None:
        assert client.post("/api/v1/analyze", json={"text": ""}).status_code == 422
