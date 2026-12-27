# test_investigation_service.py
"""Unit tests for InvestigationService."""

from typing import Any, Dict
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.exceptions import InvestigationNotFoundError
from app.models.investigation import Investigation
from app.schemas.investigation import InvestigationIn
from app.services.investigation_service import InvestigationService


class TestInvestigationService:
    @pytest.fixture(autouse=True)
    def setup(
        self, mock_investigation_repository: MagicMock, investigation_payload: Dict[str, Any]
    ) -> None:
        self.repo = mock_investigation_repository
        self.payload = InvestigationIn(**investigation_payload)
        self.service = InvestigationService(repository=self.repo)

    def test_create_valid_payload_saves_with_generated_rca_number(self) -> None:
        result = self.service.create(self.payload)

        assert result.rca_number.startswith("RCA-")
        assert result.title == "HPLC assay OOS on API batch"
        self.repo.save.assert_called_once()

    def test_create_ai_children_preserves_origin_and_enum_values(self) -> None:
        result = self.service.create(self.payload)

        assert result.root_causes[0].origin == "ai"
        assert result.root_causes[0].status == "suggested"
        assert result.capa_actions[0].capa_type == "preventive"
        assert result.fishbone_causes[0].category == "machine"

    def test_get_unknown_id_raises_not_found(self) -> None:
        missing_id = uuid4()

        with pytest.raises(InvestigationNotFoundError, match=str(missing_id)):
            self.service.get(missing_id)

    def test_get_existing_id_returns_investigation(self) -> None:
        existing = Investigation(rca_number="RCA-2025-AAAAAA", title="x")
        self.repo.find_by_id.return_value = existing

        assert self.service.get(uuid4()) is existing

    def test_replace_existing_overwrites_children(self) -> None:
        existing = Investigation(rca_number="RCA-2025-AAAAAA", title="old")
        self.repo.find_by_id.return_value = existing

        result = self.service.replace(uuid4(), self.payload)

        assert result.title == "HPLC assay OOS on API batch"
        assert len(result.why_steps) == 1

    def test_replace_unknown_id_does_not_save(self) -> None:
        with pytest.raises(InvestigationNotFoundError):
            self.service.replace(uuid4(), self.payload)

        self.repo.save.assert_not_called()

    def test_delete_existing_soft_deletes(self) -> None:
        existing = Investigation(rca_number="RCA-2025-AAAAAA", title="x")
        self.repo.find_by_id.return_value = existing

        self.service.delete(uuid4())

        self.repo.soft_delete.assert_called_once_with(existing)

    def test_list_delegates_pagination_to_repository(self) -> None:
        self.service.list(limit=10, offset=5)

        self.repo.list_all.assert_called_once_with(limit=10, offset=5)
