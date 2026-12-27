# enums.py
"""Controlled vocabularies shared by ORM models and API schemas."""

from enum import Enum


class Origin(str, Enum):
    """Who authored a value — drives the AI/Edited badge and audit trail."""

    AI = "ai"
    USER = "user"


class InvestigationStatus(str, Enum):
    """Lifecycle state of an investigation."""

    DRAFT = "draft"
    UNDER_REVIEW = "under_review"
    SAVED = "saved"


class Severity(str, Enum):
    """Deviation classification used in GMP quality systems."""

    MINOR = "minor"
    MAJOR = "major"
    CRITICAL = "critical"


class FishboneCategory(str, Enum):
    """Ishikawa 6M categories."""

    MAN = "man"
    MACHINE = "machine"
    METHOD = "method"
    MATERIAL = "material"
    MEASUREMENT = "measurement"
    ENVIRONMENT = "environment"


class CauseType(str, Enum):
    """Whether a cause is the root or only contributes to the event."""

    ROOT = "root"
    CONTRIBUTING = "contributing"


class CauseStatus(str, Enum):
    """AI causes stay 'suggested' until a qualified person confirms them."""

    SUGGESTED = "suggested"
    EVIDENCE_SUPPORTED = "evidence_supported"
    CONFIRMED = "confirmed"


class CapaType(str, Enum):
    """Corrective fixes this occurrence; preventive stops recurrence."""

    CORRECTIVE = "corrective"
    PREVENTIVE = "preventive"
