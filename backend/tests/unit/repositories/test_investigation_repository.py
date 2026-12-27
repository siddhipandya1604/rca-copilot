# test_investigation_repository.py
"""Unit tests for PostgresInvestigationRepository."""

from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.models.investigation import Investigation
from app.repositories.investigation_repository import PostgresInvestigationRepository


class TestPostgresInvestigationRepository:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        self.session = MagicMock()
        self.repo = PostgresInvestigationRepository(session=self.session)
        self.investigation = Investigation(rca_number="RCA-2025-AAAAAA", title="x")

    def test_save_commits_and_returns_investigation(self) -> None:
        result = self.repo.save(self.investigation)

        self.session.add.assert_called_once_with(self.investigation)
        self.session.commit.assert_called_once()
        assert result is self.investigation

    def test_save_on_db_error_rolls_back_and_reraises(self) -> None:
        self.session.commit.side_effect = RuntimeError("DB error")

        with pytest.raises(RuntimeError, match="DB error"):
            self.repo.save(self.investigation)

        self.session.rollback.assert_called_once()

    def test_find_by_id_missing_returns_none(self) -> None:
        self.session.execute.return_value.scalar_one_or_none.return_value = None

        assert self.repo.find_by_id(uuid4()) is None

    def test_soft_delete_sets_deleted_at_and_commits(self) -> None:
        self.repo.soft_delete(self.investigation)

        assert self.investigation.deleted_at is not None
        self.session.commit.assert_called_once()

    def test_soft_delete_on_db_error_rolls_back(self) -> None:
        self.session.commit.side_effect = RuntimeError("DB error")

        with pytest.raises(RuntimeError):
            self.repo.soft_delete(self.investigation)

        self.session.rollback.assert_called_once()

    def test_list_all_returns_scalar_results_as_list(self) -> None:
        self.session.execute.return_value.scalars.return_value = [self.investigation]

        assert self.repo.list_all(limit=10, offset=0) == [self.investigation]
