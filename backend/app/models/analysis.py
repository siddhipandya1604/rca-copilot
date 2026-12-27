# analysis.py
"""RCA analysis entities: 5 Whys, fishbone, causes and evidence gaps."""

import uuid
from typing import Optional

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UuidPrimaryKeyMixin
from app.models.enums import CauseStatus, Origin
from app.models.investigation import Investigation


def _investigation_fk() -> Mapped[uuid.UUID]:
    return mapped_column(Uuid, ForeignKey("investigations.id", ondelete="CASCADE"), index=True)


class WhyStep(UuidPrimaryKeyMixin, Base):
    """One level of the 5 Whys chain."""

    __tablename__ = "why_steps"

    investigation_id: Mapped[uuid.UUID] = _investigation_fk()
    level: Mapped[int] = mapped_column(Integer)
    question: Mapped[str] = mapped_column(Text)
    answer: Mapped[str] = mapped_column(Text)
    evidence_ref: Mapped[Optional[str]] = mapped_column(Text)
    origin: Mapped[str] = mapped_column(String(8), default=Origin.USER.value)

    investigation: Mapped[Investigation] = relationship(back_populates="why_steps")


class FishboneCause(UuidPrimaryKeyMixin, Base):
    """A candidate cause placed in one Ishikawa 6M category."""

    __tablename__ = "fishbone_causes"

    investigation_id: Mapped[uuid.UUID] = _investigation_fk()
    category: Mapped[str] = mapped_column(String(16))
    cause: Mapped[str] = mapped_column(Text)
    origin: Mapped[str] = mapped_column(String(8), default=Origin.USER.value)

    investigation: Mapped[Investigation] = relationship(back_populates="fishbone_causes")


class RootCause(UuidPrimaryKeyMixin, Base):
    """A root or contributing cause with its evidence status."""

    __tablename__ = "root_causes"

    investigation_id: Mapped[uuid.UUID] = _investigation_fk()
    cause_type: Mapped[str] = mapped_column(String(16))
    description: Mapped[str] = mapped_column(Text)
    confidence: Mapped[Optional[float]] = mapped_column()
    status: Mapped[str] = mapped_column(String(24), default=CauseStatus.SUGGESTED.value)
    source_snippet: Mapped[Optional[str]] = mapped_column(Text)
    origin: Mapped[str] = mapped_column(String(8), default=Origin.USER.value)

    investigation: Mapped[Investigation] = relationship(back_populates="root_causes")


class MissingEvidence(UuidPrimaryKeyMixin, Base):
    """Evidence or information still needed to close the investigation."""

    __tablename__ = "missing_evidence"

    investigation_id: Mapped[uuid.UUID] = _investigation_fk()
    item: Mapped[str] = mapped_column(Text)
    reason: Mapped[Optional[str]] = mapped_column(Text)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    origin: Mapped[str] = mapped_column(String(8), default=Origin.USER.value)

    investigation: Mapped[Investigation] = relationship(back_populates="missing_evidence")
