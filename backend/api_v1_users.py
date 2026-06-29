"""User management endpoints."""
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from models import User
from schemas import UserResponse, UserUpdate
from dependencies import get_db, get_current_user


router = APIRouter(prefix="/users", tags=["users"])


# =============================================================================
# GET CURRENT USER
# =============================================================================

@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """
    Get current authenticated user's profile.

    Returns the authenticated user's full profile including birth data.
    """
    return current_user


# =============================================================================
# UPDATE CURRENT USER
# =============================================================================

@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    """
    Update current user's profile.

    Can update name, birth data, and timezone.
    Email cannot be changed via API (use Clerk dashboard).
    """
    # Update fields
    if user_update.name is not None:
        current_user.name = user_update.name
    if user_update.birth_date is not None:
        current_user.birth_date = user_update.birth_date
    if user_update.birth_time is not None:
        current_user.birth_time = user_update.birth_time
    if user_update.birth_city is not None:
        current_user.birth_city = user_update.birth_city
    if user_update.birth_lat is not None:
        current_user.birth_lat = user_update.birth_lat
    if user_update.birth_lon is not None:
        current_user.birth_lon = user_update.birth_lon
    if user_update.birth_timezone is not None:
        current_user.birth_timezone = user_update.birth_timezone

    db.commit()
    db.refresh(current_user)
    return current_user


# =============================================================================
# GET USER BY ID (admin only)
# =============================================================================

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    """
    Get user by ID.

    Currently requires being the same user (can extend for admin access).
    """
    # For MVP: can only access own profile
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own profile",
        )

    user = db.query(User).filter(
        User.id == user_id,
        User.deleted_at.is_(None),
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return user


# =============================================================================
# DELETE USER (SOFT DELETE)
# =============================================================================

@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_current_user(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """
    Delete current user account (soft delete).

    Marks user as deleted but preserves data for compliance.
    Related charts, sessions, and payments are also soft-deleted.
    """
    # Soft delete user
    current_user.deleted_at = datetime.utcnow()

    # Soft delete related records
    for chart in current_user.natal_charts:
        chart.deleted_at = datetime.utcnow()

    for session in current_user.sessions_as_astrologer:
        session.deleted_at = datetime.utcnow()

    for payment in current_user.payments:
        payment.deleted_at = datetime.utcnow()

    db.commit()


# =============================================================================
# BIRTH DATA VALIDATION
# =============================================================================

@router.post("/validate-birth-data")
async def validate_birth_data(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
) -> dict:
    """
    Validate birth data before saving.

    Checks coordinates are valid for ephemeris calculations.
    """
    issues = []

    if user_update.birth_date and user_update.birth_date > datetime.now().date():
        issues.append("Birth date cannot be in the future")

    if user_update.birth_lat is not None:
        if not (-90 <= user_update.birth_lat <= 90):
            issues.append("Latitude must be between -90 and 90")

    if user_update.birth_lon is not None:
        if not (-180 <= user_update.birth_lon <= 180):
            issues.append("Longitude must be between -180 and 180")

    if not user_update.birth_city and (user_update.birth_lat or user_update.birth_lon):
        issues.append("Birth city is required when providing coordinates")

    return {
        "valid": len(issues) == 0,
        "issues": issues,
    }


# =============================================================================
# STATS ENDPOINT
# =============================================================================

@router.get("/me/stats")
async def get_user_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """
    Get user's account statistics.

    Returns counts of charts, interpretations, sessions, etc.
    """
    from models import NatalChart, Interpretation, Session as AstroSession, Payment

    chart_count = db.query(NatalChart).filter(
        NatalChart.user_id == current_user.id,
        NatalChart.deleted_at.is_(None),
    ).count()

    interpretation_count = db.query(Interpretation).filter(
        Interpretation.deleted_at.is_(None),
    ).count()  # Would need join to user

    session_count = db.query(AstroSession).filter(
        AstroSession.astrologer_id == current_user.id,
        AstroSession.deleted_at.is_(None),
    ).count()

    payment_count = db.query(Payment).filter(
        Payment.user_id == current_user.id,
        Payment.deleted_at.is_(None),
    ).count()

    return {
        "charts": chart_count,
        "interpretations": interpretation_count,
        "sessions": session_count,
        "payments": payment_count,
        "subscription_tier": current_user.subscription_tier.value,
        "trial_ends_at": current_user.trial_ends_at,
    }
