# analyze.py
"""AI analysis endpoint — streams workflow progress and the result as server-sent events."""

from typing import Iterator

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.api.deps import get_analysis_service
from app.schemas.analysis import AnalyzeRequest
from app.services.analysis_service import AnalysisService

router = APIRouter(prefix="/analyze", tags=["analyze"])


@router.post("")
def analyze(
    request: AnalyzeRequest, service: AnalysisService = Depends(get_analysis_service)
) -> StreamingResponse:
    """Runs the RCA workflow; emits `progress`, then `result` (or `error`) events."""

    def frames() -> Iterator[str]:
        for event in service.stream(request.text, request.filename):
            yield f"event: {event.event}\ndata: {event.model_dump_json(exclude_none=True)}\n\n"

    return StreamingResponse(
        frames(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
