"""Interpretation endpoints — generate and list AI chart interpretations."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from config import get_settings
from dependencies import get_current_user, get_db
from models import Interpretation, NatalChart, User
from schemas import InterpretationCreate, InterpretationListResponse, InterpretationResponse
from services_ai import generate_interpretation

router = APIRouter(prefix="/charts", tags=["interpretations"])


@router.post(
    "/{chart_id}/interpret",
    response_model=InterpretationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_interpretation(
    chart_id: UUID,
    body: InterpretationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> InterpretationResponse:
    """Generate an AI interpretation for the given chart and persist it."""
    settings = get_settings()

    chart = db.query(NatalChart).filter(
        NatalChart.id == chart_id,
        NatalChart.deleted_at.is_(None),
    ).first()

    if not chart or chart.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chart not found")

    # aspects stored as dict; convert values to list for the AI service
    aspects_list = list((chart.aspects or {}).values())
    for key, asp in (chart.aspects or {}).items():
        planets = key.split("_", 1)
        asp["planets"] = planets

    result = generate_interpretation(
        planet_data=chart.planet_data or {},
        houses=chart.houses or {},
        aspects=aspects_list,
        provider=body.ai_provider,
        model_version=body.model_version,
        openai_key=settings.OPENAI_API_KEY,
        anthropic_key=settings.ANTHROPIC_API_KEY,
    )

    interp = Interpretation(
        chart_id=chart.id,
        interpretation_text=result["text"],
        ai_provider=result["provider"],
        model_version=result["model"],
        tokens_used=result["tokens_used"],
    )
    db.add(interp)
    db.commit()
    db.refresh(interp)

    return interp


@router.get("/{chart_id}/interpretations", response_model=InterpretationListResponse)
async def list_interpretations(
    chart_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> InterpretationListResponse:
    """List all interpretations for a chart."""
    chart = db.query(NatalChart).filter(
        NatalChart.id == chart_id,
        NatalChart.deleted_at.is_(None),
    ).first()

    if not chart or chart.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chart not found")

    items = (
        db.query(Interpretation)
        .filter(Interpretation.chart_id == chart_id, Interpretation.deleted_at.is_(None))
        .order_by(Interpretation.created_at.desc())
        .all()
    )
    return InterpretationListResponse(data=items)
