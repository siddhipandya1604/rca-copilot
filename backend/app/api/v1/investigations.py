# investigations.py
"""Investigation CRUD endpoints (HTTP concerns only; logic lives in the service)."""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.deps import get_investigation_service
from app.schemas.investigation import InvestigationIn, InvestigationOut, InvestigationSummary
from app.services.investigation_service import InvestigationService

router = APIRouter(prefix="/investigations", tags=["investigations"])


@router.post("", response_model=InvestigationOut, status_code=status.HTTP_201_CREATED)
def create_investigation(
    payload: InvestigationIn, service: InvestigationService = Depends(get_investigation_service)
) -> InvestigationOut:
    """Saves a reviewed investigation."""
    return InvestigationOut.model_validate(service.create(payload))


@router.get("", response_model=List[InvestigationSummary])
def list_investigations(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    service: InvestigationService = Depends(get_investigation_service),
) -> List[InvestigationSummary]:
    """Lists investigations, most recently updated first."""
    return [InvestigationSummary.model_validate(i) for i in service.list(limit, offset)]


@router.get("/{investigation_id}", response_model=InvestigationOut)
def get_investigation(
    investigation_id: UUID, service: InvestigationService = Depends(get_investigation_service)
) -> InvestigationOut:
    """Fetches one investigation with all children."""
    return InvestigationOut.model_validate(service.get(investigation_id))


@router.put("/{investigation_id}", response_model=InvestigationOut)
def replace_investigation(
    investigation_id: UUID,
    payload: InvestigationIn,
    service: InvestigationService = Depends(get_investigation_service),
) -> InvestigationOut:
    """Replaces an investigation with the reviewed form data."""
    return InvestigationOut.model_validate(service.replace(investigation_id, payload))


@router.delete("/{investigation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_investigation(
    investigation_id: UUID, service: InvestigationService = Depends(get_investigation_service)
) -> Response:
    """Soft-deletes an investigation."""
    service.delete(investigation_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
