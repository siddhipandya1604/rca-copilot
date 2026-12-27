# investigation.py
"""Investigation aggregate root and its attached source documents."""

import uuid
from datetime import date, datetime
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Date, DateTime, ForeignKey, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UuidPrimaryKeyMixin, utcnow
from app.models.enums import InvestigationStatus

if TYPE_CHECKING:
    from app.models.analysis import FishboneCause, MissingEvidence, RootCause, WhyStep
    from app.models.capa import CapaAction

_CHILD_CASCADE = "all, delete-orphan"


class Investigation(UuidPrimaryKeyMixin, Base):
    """A single RCA investigation linked to one deviation."""

    __tablename__ = "investigations"

    rca_number: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(32), default=InvestigationStatus.DRAFT.value)
    deviation_ref: Mapped[Optional[str]] = mapped_column(String(64))
    product: Mapped[Optional[str]] = mapped_column(String(255))
    batch_no: Mapped[Optional[str]] = mapped_column(String(64))
    equipment: Mapped[Optional[str]] = mapped_column(String(255))
    area: Mapped[Optional[str]] = mapped_column(String(255))
    detected_on: Mapped[Optional[date]] = mapped_column(Date)
    severity: Mapped[Optional[str]] = mapped_column(String(16))
    problem_statement: Mapped[Optional[str]] = mapped_column(Text)
    immediate_action: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    documents: Mapped[List["SourceDocument"]] = relationship(
        back_populates="investigation", cascade=_CHILD_CASCADE
    )
    why_steps: Mapped[List["WhyStep"]] = relationship(
        back_populates="investigation", cascade=_CHILD_CASCADE, order_by="WhyStep.level"
    )
    fishbone_causes: Mapped[List["FishboneCause"]] = relationship(
        back_populates="investigation", cascade=_CHILD_CASCADE
    )
    root_causes: Mapped[List["RootCause"]] = relationship(
        back_populates="investigation", cascade=_CHILD_CASCADE
    )
    missing_evidence: Mapped[List["MissingEvidence"]] = relationship(
        back_populates="investigation", cascade=_CHILD_CASCADE
    )
    capa_actions: Mapped[List["CapaAction"]] = relationship(
        back_populates="investigation", cascade=_CHILD_CASCADE
    )


class SourceDocument(UuidPrimaryKeyMixin, Base):
    """Raw input (PDF, email or pasted text) an investigation was built from."""

    __tablename__ = "source_documents"

    investigation_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("investigations.id", ondelete="CASCADE"), index=True
    )
    filename: Mapped[Optional[str]] = mapped_column(String(255))
    mime_type: Mapped[Optional[str]] = mapped_column(String(128))
    extracted_text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    investigation: Mapped[Investigation] = relationship(back_populates="documents")
