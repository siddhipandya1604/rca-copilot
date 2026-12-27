# test_investigation_flow.py
"""Integration tests: HTTP -> service -> repository -> database (in-memory SQLite)."""

from typing import Any, Dict
from uuid import uuid4

from fastapi.testclient import TestClient

BASE = "/api/v1/investigations"


class TestInvestigationFlow:
    def test_create_then_fetch_returns_all_children(
        self, client: TestClient, investigation_payload: Dict[str, Any]
    ) -> None:
        created = client.post(BASE, json=investigation_payload)
        fetched = client.get(f"{BASE}/{created.json()['id']}")

        assert created.status_code == 201
        body = fetched.json()
        assert body["rca_number"].startswith("RCA-")
        assert body["root_causes"][0]["origin"] == "ai"
        assert body["root_causes"][0]["status"] == "suggested"
        assert body["capa_actions"][0]["capa_type"] == "preventive"
        assert body["detected_on"] == "2025-11-03"

    def test_replace_user_edit_marks_origin_user_and_drops_removed_rows(
        self, client: TestClient, investigation_payload: Dict[str, Any]
    ) -> None:
        investigation_id = client.post(BASE, json=investigation_payload).json()["id"]
        investigation_payload["capa_actions"] = []
        investigation_payload["root_causes"][0]["origin"] = "user"
        investigation_payload["root_causes"][0]["status"] = "confirmed"

        updated = client.put(f"{BASE}/{investigation_id}", json=investigation_payload).json()

        assert updated["capa_actions"] == []
        assert updated["root_causes"][0]["origin"] == "user"
        assert updated["root_causes"][0]["status"] == "confirmed"

    def test_list_returns_created_investigation(
        self, client: TestClient, investigation_payload: Dict[str, Any]
    ) -> None:
        client.post(BASE, json=investigation_payload)

        rows = client.get(BASE).json()

        assert len(rows) == 1
        assert rows[0]["title"] == "HPLC assay OOS on API batch"

    def test_delete_then_get_returns_404_envelope(
        self, client: TestClient, investigation_payload: Dict[str, Any]
    ) -> None:
        investigation_id = client.post(BASE, json=investigation_payload).json()["id"]

        deleted = client.delete(f"{BASE}/{investigation_id}")
        after = client.get(f"{BASE}/{investigation_id}")

        assert deleted.status_code == 204
        assert after.status_code == 404
        assert after.json()["error"]["code"] == "not_found"
        assert client.get(BASE).json() == []

    def test_get_unknown_id_returns_404(self, client: TestClient) -> None:
        assert client.get(f"{BASE}/{uuid4()}").status_code == 404

    def test_create_invalid_enum_returns_422(
        self, client: TestClient, investigation_payload: Dict[str, Any]
    ) -> None:
        investigation_payload["severity"] = "catastrophic"

        assert client.post(BASE, json=investigation_payload).status_code == 422

    def test_health_returns_ok(self, client: TestClient) -> None:
        assert client.get("/health").json() == {"status": "ok"}
