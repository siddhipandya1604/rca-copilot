# analysis.py
"""Schemas for the AI analysis endpoint (request, result and stream events)."""

from typing import Any, List, Literal, Optional

from pydantic import BaseModel, Field

from app.schemas.investigation import InvestigationIn


class AnalyzeRequest(BaseModel):
    """Text to analyse — usually the output of /ingest."""

    text: str = Field(min_length=1)
    filename: Optional[str] = None


class AnalysisResult(InvestigationIn):
    """
    AI-populated investigation, shaped exactly like the form payload.

    Every child row has origin=ai. The client shows it for review and sends the
    (possibly edited) result to POST /investigations to save.
    """

    warnings: List[str] = []


class AnalysisEvent(BaseModel):
    """One server-sent event emitted while the analysis runs."""

    event: Literal["progress", "result", "error"]
    node: Optional[str] = None
    label: Optional[str] = None
    data: Optional[Any] = None
    message: Optional[str] = None
