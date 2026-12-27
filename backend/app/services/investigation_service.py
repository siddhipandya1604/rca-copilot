# investigation_service.py
"""
Investigation Service Module

Business logic for creating, reading, replacing and deleting RCA
investigations. Maps API schemas to ORM entities; persistence is delegated
to an injected InvestigationRepository.
"""

import uuid
from datetime import datetime
from typing import List, Sequence, Type, TypeVar
from uuid import UUID

from pydantic import BaseModel

from app.exceptions import InvestigationNotFoundError
from app.models.analysis import FishboneCause, MissingEvidence, RootCause, WhyStep
from app.models.base import Base
from app.models.capa import CapaAction
from app.models.investigation import Investigation, SourceDocument
from app.repositories.investigation_repository import InvestigationRepository
from app.schemas.investigation import InvestigationIn

_ChildT = TypeVar("_ChildT", bound=Base)

DEFAULT_PAGE_SIZE = 50


def _build_children(model: Type[_ChildT], items: Sequence[BaseModel]) -> List[_ChildT]:
    """Builds ORM child rows from schema items, storing enums by value."""
    return [model(**item.model_dump(mode="json")) for item in items]


class InvestigationService:
    """
    Orchestrates the investigation lifecycle.

    Depends on an InvestigationRepository injected at construction time so
    persistence can be swapped or mocked in tests.
    """

    def __init__(self, repository: InvestigationRepository) -> None:
        self._repository = repository

    def create(self, payload: InvestigationIn) -> Investigation:
        """
        Creates a new investigation with a generated RCA number.

        Args:
            payload: Validated investigation data, including AI-populated children.

        Returns:
            The persisted Investigation.
        """
        investigation = Investigation(rca_number=self._generate_rca_number())
        self._apply(investigation, payload)
        return self._repository.save(investigation)

    def get(self, investigation_id: UUID) -> Investigation:
        """
        Fetches one investigation.

        Args:
            investigation_id: Primary key of the investigation.

        Returns:
            The matching Investigation.

        Raises:
            InvestigationNotFoundError: If it does not exist or was deleted.
        """
        investigation = self._repository.find_by_id(investigation_id)
        if investigation is None:
            raise InvestigationNotFoundError(investigation_id)
        return investigation

    def list(self, limit: int = DEFAULT_PAGE_SIZE, offset: int = 0) -> List[Investigation]:
        """Returns a page of investigations, most recently updated first."""
        return self._repository.list_all(limit=limit, offset=offset)

    def replace(self, investigation_id: UUID, payload: InvestigationIn) -> Investigation:
        """
        Replaces an investigation's content with the reviewed form data.

        Args:
            investigation_id: Primary key of the investigation.
            payload: Full reviewed investigation data.

        Returns:
            The updated Investigation.

        Raises:
            InvestigationNotFoundError: If it does not exist or was deleted.
        """
        investigation = self.get(investigation_id)
        self._apply(investigation, payload)
        return self._repository.save(investigation)

    def delete(self, investigation_id: UUID) -> None:
        """
        Soft-deletes an investigation.

        Raises:
            InvestigationNotFoundError: If it does not exist or was already deleted.
        """
        self._repository.soft_delete(self.get(investigation_id))

    @staticmethod
    def _generate_rca_number() -> str:
        return f"RCA-{datetime.now().year}-{uuid.uuid4().hex[:6].upper()}"

    @staticmethod
    def _apply(investigation: Investigation, payload: InvestigationIn) -> None:
        scalars = payload.model_dump(
            mode="json",
            exclude={
                "documents",
                "why_steps",
                "fishbone_causes",
                "root_causes",
                "missing_evidence",
                "capa_actions",
            },
        )
        for field, value in scalars.items():
            setattr(investigation, field, value)
        # detected_on is a date column; mode="json" turned it into a string
        investigation.detected_on = payload.detected_on
        investigation.documents = _build_children(SourceDocument, payload.documents)
        investigation.why_steps = _build_children(WhyStep, payload.why_steps)
        investigation.fishbone_causes = _build_children(FishboneCause, payload.fishbone_causes)
        investigation.root_causes = _build_children(RootCause, payload.root_causes)
        investigation.missing_evidence = _build_children(MissingEvidence, payload.missing_evidence)
        investigation.capa_actions = _build_children(CapaAction, payload.capa_actions)
