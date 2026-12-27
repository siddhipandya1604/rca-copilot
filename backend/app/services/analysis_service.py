# analysis_service.py
"""
Analysis Service Module

Runs the RCA LangGraph workflow and converts its step updates into a stream
of AnalysisEvents (progress, then result or error) for the API layer.
"""

from typing import Any, Iterator, Optional

from app.ai.graph.builder import NODE_LABELS, build_rca_graph
from app.ai.llm.base import LLMClient
from app.exceptions import AppError
from app.schemas.analysis import AnalysisEvent, AnalysisResult
from app.utils.logger import get_logger

logger = get_logger(__name__)


class AnalysisService:
    """Executes the AI workflow for one document."""

    def __init__(self, llm: LLMClient) -> None:
        self._graph: Any = build_rca_graph(llm)

    def stream(self, text: str, filename: Optional[str] = None) -> Iterator[AnalysisEvent]:
        """
        Streams progress events followed by the final result.

        Args:
            text: Incident text to analyse.
            filename: Original filename, stored with the source document.

        Yields:
            ``progress`` as each graph node finishes, then ``result`` with the
            AnalysisResult, or a single ``error`` event if the run fails.
        """
        try:
            for update in self._graph.stream(
                {"raw_text": text, "filename": filename}, stream_mode="updates"
            ):
                for node, payload in update.items():
                    if node == "validate_output":
                        result: AnalysisResult = payload["result"]
                        yield AnalysisEvent(event="result", data=result.model_dump(mode="json"))
                    else:
                        yield AnalysisEvent(
                            event="progress", node=node, label=NODE_LABELS.get(node, node)
                        )
        except AppError as exc:
            logger.warning("Analysis failed: %s", exc)
            yield AnalysisEvent(event="error", message=str(exc))
        except Exception:
            logger.exception("Unexpected analysis failure")
            yield AnalysisEvent(event="error", message="The analysis failed unexpectedly.")
