# capa.py
"""CAPA (corrective and preventive action) entity."""

import uuid
from typing import Optional

from sqlalchemy import ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UuidPrimaryKeyMixin
from app.models.enums import Origin
from app.models.investigation import Investigation


class CapaAction(UuidPrimaryKeyMixin, Base):
    """A corrective or preventive action recommended for an investigation."""

    __tablename__ = "capa_actions"

    investigation_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("investigations.id", ondelete="CASCADE"), index=True
    )
    capa_type: Mapped[str] = mapped_column(String(16))
    description: Mapped[str] = mapped_column(Text)
    rationale: Mapped[Optional[str]] = mapped_column(Text)
    owner_role: Mapped[Optional[str]] = mapped_column(String(128))
    due_in_days: Mapped[Optional[int]] = mapped_column(Integer)
    effectiveness_check: Mapped[Optional[str]] = mapped_column(Text)
    origin: Mapped[str] = mapped_column(String(8), default=Origin.USER.value)

    investigation: Mapped[Investigation] = relationship(back_populates="capa_actions")
