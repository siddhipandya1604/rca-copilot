# __init__.py
"""ORM models package; importing it registers every table on Base.metadata."""

from app.models.analysis import FishboneCause, MissingEvidence, RootCause, WhyStep
from app.models.base import Base
from app.models.capa import CapaAction
from app.models.investigation import Investigation, SourceDocument

__all__ = [
    "Base",
    "CapaAction",
    "FishboneCause",
    "Investigation",
    "MissingEvidence",
    "RootCause",
    "SourceDocument",
    "WhyStep",
]
