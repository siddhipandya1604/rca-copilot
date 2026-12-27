# test_ingest_flow.py
"""Integration tests for POST /api/v1/ingest."""

from fastapi.testclient import TestClient

URL = "/api/v1/ingest"


class TestIngestFlow:
    def test_upload_txt_file_returns_extracted_text(self, client: TestClient) -> None:
        response = client.post(URL, files={"file": ("oos.txt", b"Assay OOS 94.1%", "text/plain")})

        assert response.status_code == 200
        assert response.json()["text"] == "Assay OOS 94.1%"
        assert response.json()["char_count"] == 15

    def test_pasted_text_returns_text(self, client: TestClient) -> None:
        response = client.post(URL, data={"text": "Cleaning verification failed"})

        assert response.json()["text"] == "Cleaning verification failed"
        assert response.json()["filename"] is None

    def test_no_input_returns_422(self, client: TestClient) -> None:
        assert client.post(URL).status_code == 422

    def test_unsupported_file_returns_415_envelope(self, client: TestClient) -> None:
        response = client.post(URL, files={"file": ("x.docx", b"abc")})

        assert response.status_code == 415
        assert response.json()["error"]["code"] == "unsupported_document"

    def test_empty_text_returns_422_envelope(self, client: TestClient) -> None:
        response = client.post(URL, data={"text": "  "})

        assert response.status_code == 422
        assert response.json()["error"]["code"] == "document_unreadable"
