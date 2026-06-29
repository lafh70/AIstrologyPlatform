"""Natal chart endpoints."""
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from models import User, NatalChart
from schemas import ChartCreate, ChartUpdate, ChartResponse, ChartListResponse, PaginationMeta
from dependencies import get_db, get_current_user, get_pagination, PaginationParams
from services_ephemeris import calculate_natal_chart


router = APIRouter(prefix="/charts", tags=["charts"])


# =============================================================================
# CREATE CHART
# =============================================================================

@router.post("", response_model=ChartResponse, status_code=status.HTTP_201_CREATED)
async def create_chart(
    chart_create: ChartCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChartResponse:
    """
    Create new natal chart using Swiss Ephemeris.

    Calculates real planetary positions and house cusps for the given birth data.
    Requires:
    - birth_date (YYYY-MM-DD)
    - birth_time (HH:MM:SS)
    - birth_city
    - birth_lat, birth_lon (valid coordinates)
    """
    birth_date_str = chart_create.birth_date.strftime("%Y-%m-%d")
    birth_time_str = chart_create.birth_time.strftime("%H:%M:%S")

    try:
        result = calculate_natal_chart(
            birth_date=birth_date_str,
            birth_time=birth_time_str,
            birth_city=chart_create.birth_city,
            latitude=float(chart_create.birth_lat),
            longitude=float(chart_create.birth_lon),
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ephemeris calculation failed: {exc}",
        )

    # aspects viene como lista → convertir a dict keyed por par de planetas
    aspects: dict = {}
    for asp in result.get("aspects") or []:
        planets = asp.get("planets") or []
        if len(planets) == 2:
            key = f"{planets[0]}_{planets[1]}"
            aspects[key] = {
                "angle": asp["angle"],
                "orb": round(abs(asp["orb"]), 3),
                "type": asp["name"],
                "is_applying": asp.get("is_applying", False),
            }

    # Combinar casas + ángulos en un solo dict
    houses = dict(result.get("houses") or {})
    if result.get("angles"):
        houses["angles"] = result["angles"]

    chart = NatalChart(
        user_id=current_user.id,
        chart_type=chart_create.chart_type,
        calculated_at=datetime.utcnow(),
        planet_data=result["planet_data"],
        houses=houses or None,
        aspects=aspects or None,
        is_public=False,
        chart_title=chart_create.chart_title or f"{chart_create.chart_type.value.replace('_', ' ').title()} Chart",
    )

    db.add(chart)
    db.commit()
    db.refresh(chart)

    return chart


# =============================================================================
# LIST CHARTS
# =============================================================================

@router.get("", response_model=ChartListResponse)
async def list_charts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    pagination: PaginationParams = Depends(get_pagination),
    chart_type: str = Query(None),
) -> ChartListResponse:
    """
    List user's natal charts (paginated).

    Query parameters:
    - page: 1 (default: 1)
    - limit: 20 (default: 20, max: 100)
    - sort: -created_at (default: newest first)
    - chart_type: natal (filter by type)
    """
    query = db.query(NatalChart).filter(
        NatalChart.user_id == current_user.id,
        NatalChart.deleted_at.is_(None),
    )

    if chart_type:
        query = query.filter(NatalChart.chart_type == chart_type)

    # Count total before pagination
    total = query.count()

    # Apply pagination
    order_by = pagination.get_order_by(NatalChart)
    charts = query.order_by(order_by).offset(pagination.offset).limit(pagination.limit).all()

    pages = (total + pagination.limit - 1) // pagination.limit

    return ChartListResponse(
        data=charts,
        pagination=PaginationMeta(
            page=pagination.page,
            limit=pagination.limit,
            total=total,
            pages=pages,
        ),
    )


# =============================================================================
# GET CHART DETAIL
# =============================================================================

@router.get("/{chart_id}", response_model=ChartResponse)
async def get_chart(
    chart_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChartResponse:
    """
    Get natal chart detail.

    Returns full chart with all ephemeris data, houses, and aspects.
    """
    chart = db.query(NatalChart).filter(
        NatalChart.id == chart_id,
        NatalChart.deleted_at.is_(None),
    ).first()

    if not chart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chart not found",
        )

    # Check ownership (unless public)
    if not chart.is_public and chart.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this chart",
        )

    return chart


# =============================================================================
# UPDATE CHART
# =============================================================================

@router.put("/{chart_id}", response_model=ChartResponse)
async def update_chart(
    chart_id: UUID,
    chart_update: ChartUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChartResponse:
    """
    Update chart metadata.

    Can change title and sharing status.
    Cannot change ephemeris data (recalculate if needed).
    """
    chart = db.query(NatalChart).filter(
        NatalChart.id == chart_id,
        NatalChart.deleted_at.is_(None),
    ).first()

    if not chart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chart not found",
        )

    if chart.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this chart",
        )

    if chart_update.chart_title is not None:
        chart.chart_title = chart_update.chart_title

    if chart_update.is_public is not None:
        chart.is_public = chart_update.is_public

    db.commit()
    db.refresh(chart)

    return chart


# =============================================================================
# DELETE CHART
# =============================================================================

@router.delete("/{chart_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chart(
    chart_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """
    Delete chart (soft delete).

    Also soft-deletes related interpretations and PDF reports.
    """
    chart = db.query(NatalChart).filter(
        NatalChart.id == chart_id,
        NatalChart.deleted_at.is_(None),
    ).first()

    if not chart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chart not found",
        )

    if chart.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this chart",
        )

    # Soft delete chart
    chart.deleted_at = datetime.utcnow()

    # Cascade soft-delete to related records
    for interpretation in chart.interpretations:
        interpretation.deleted_at = datetime.utcnow()

    for report in chart.pdf_reports:
        report.deleted_at = datetime.utcnow()

    db.commit()


# =============================================================================
# SHARE CHART
# =============================================================================

@router.get("/{chart_id}/share")
async def get_share_link(
    chart_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """
    Generate shareable link for chart.

    Makes chart public and returns a short share link.
    Link contains encoded chart ID.
    """
    chart = db.query(NatalChart).filter(
        NatalChart.id == chart_id,
        NatalChart.deleted_at.is_(None),
    ).first()

    if not chart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chart not found",
        )

    if chart.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this chart",
        )

    # Make public
    chart.is_public = True
    db.commit()

    from config import get_settings
    frontend_url = get_settings().FRONTEND_URL
    share_url = f"{frontend_url}/charts/{chart_id}"

    return {
        "share_url": share_url,
        "is_public": True,
        "can_copy": True,
    }
