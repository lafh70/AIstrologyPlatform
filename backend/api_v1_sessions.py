"""Session endpoints for professional astrologers (CRM)."""
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session as DbSession

from dependencies import get_current_user, get_db, get_pagination, PaginationParams
from models import Session as SessionModel, User
from schemas import SessionCreate, SessionListResponse, SessionResponse, SessionUpdate, PaginationMeta

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    body: SessionCreate,
    current_user: User = Depends(get_current_user),
    db: DbSession = Depends(get_db),
) -> SessionResponse:
    """Schedule a new client session."""
    session = SessionModel(
        astrologer_id=current_user.id,
        client_email=str(body.client_email),
        client_name=body.client_name,
        scheduled_at=body.scheduled_at,
        duration_minutes=body.duration_minutes,
        notes=body.notes,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("", response_model=SessionListResponse)
async def list_sessions(
    session_status: str = Query(None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: DbSession = Depends(get_db),
    pagination: PaginationParams = Depends(get_pagination),
) -> SessionListResponse:
    """List astrologer's sessions, optionally filtered by status."""
    query = db.query(SessionModel).filter(
        SessionModel.astrologer_id == current_user.id,
        SessionModel.deleted_at.is_(None),
    )
    if session_status:
        query = query.filter(SessionModel.status == session_status)

    total = query.count()
    items = (
        query.order_by(SessionModel.scheduled_at.desc())
        .offset(pagination.offset)
        .limit(pagination.limit)
        .all()
    )
    return SessionListResponse(
        data=items,
        pagination=PaginationMeta(page=pagination.page, limit=pagination.limit, total=total, pages=max(1, (total + pagination.limit - 1) // pagination.limit)),
    )


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: DbSession = Depends(get_db),
) -> SessionResponse:
    """Get a single session."""
    session = db.query(SessionModel).filter(
        SessionModel.id == session_id,
        SessionModel.astrologer_id == current_user.id,
        SessionModel.deleted_at.is_(None),
    ).first()

    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    return session


@router.put("/{session_id}", response_model=SessionResponse)
async def update_session(
    session_id: UUID,
    body: SessionUpdate,
    current_user: User = Depends(get_current_user),
    db: DbSession = Depends(get_db),
) -> SessionResponse:
    """Update session status, notes or follow-up date."""
    session = db.query(SessionModel).filter(
        SessionModel.id == session_id,
        SessionModel.astrologer_id == current_user.id,
        SessionModel.deleted_at.is_(None),
    ).first()

    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    if body.status is not None:
        session.status = body.status
    if body.notes is not None:
        session.notes = body.notes
    if body.follow_up_date is not None:
        session.follow_up_date = body.follow_up_date

    db.commit()
    db.refresh(session)
    return session


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: DbSession = Depends(get_db),
) -> None:
    """Soft-delete (cancel) a session."""
    session = db.query(SessionModel).filter(
        SessionModel.id == session_id,
        SessionModel.astrologer_id == current_user.id,
        SessionModel.deleted_at.is_(None),
    ).first()

    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    session.deleted_at = datetime.utcnow()
    db.commit()
