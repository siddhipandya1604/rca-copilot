# investigation_repository.py
"""Investigation Repository — abstracts all investigation persistence operations."""

from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.base import utcnow
from app.models.investigation import Investigation


class InvestigationRepository(ABC):
    """Persistence contract for investigations."""

    @abstractmethod
    def find_by_id(self, investigation_id: UUID) -> Optional[Investigation]:
        """Returns the non-deleted investigation, or None."""

    @abstractmethod
    def list_all(self, limit: int, offset: int) -> List[Investigation]:
        """Returns non-deleted investigations, most recently updated first."""

    @abstractmethod
    def save(self, investigation: Investigation) -> Investigation:
        """Inserts or updates an investigation and its children."""

    @abstractmethod
    def soft_delete(self, investigation: Investigation) -> None:
        """Marks an investigation as deleted without removing the row."""


class PostgresInvestigationRepository(InvestigationRepository):
    """SQLAlchemy-backed repository (PostgreSQL in production, SQLite in tests)."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def find_by_id(self, investigation_id: UUID) -> Optional[Investigation]:
        stmt = select(Investigation).where(
            Investigation.id == investigation_id, Investigation.deleted_at.is_(None)
        )
        return self._session.execute(stmt).scalar_one_or_none()

    def list_all(self, limit: int, offset: int) -> List[Investigation]:
        stmt = (
            select(Investigation)
            .where(Investigation.deleted_at.is_(None))
            .order_by(Investigation.updated_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self._session.execute(stmt).scalars())

    def save(self, investigation: Investigation) -> Investigation:
        try:
            self._session.add(investigation)
            self._session.commit()
            self._session.refresh(investigation)
            return investigation
        except Exception:
            self._session.rollback()
            raise

    def soft_delete(self, investigation: Investigation) -> None:
        try:
            investigation.deleted_at = utcnow()
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise
