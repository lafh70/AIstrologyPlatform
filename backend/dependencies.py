"""FastAPI dependencies for authentication and database."""
from typing import Optional, Generator
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from config import get_settings
from models import User


settings = get_settings()
security = HTTPBearer()
optional_security = HTTPBearer(auto_error=False)

# Engine and session factory created once at module level (connection pool shared)
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DB_ECHO,
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# =============================================================================
# DATABASE DEPENDENCY
# =============================================================================

def get_db() -> Generator[Session, None, None]:
    """Yield a database session and ensure it is closed after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =============================================================================
# AUTHENTICATION DEPENDENCY
# =============================================================================

_DEV_CLERK_ID = "dev_user_local"
_DEV_TOKEN = "dev-token"


def _get_or_create_dev_user(db: Session) -> User:
    """Auto-create a local dev user when running in development mode."""
    user = db.query(User).filter(User.clerk_id == _DEV_CLERK_ID).first()
    if not user:
        from datetime import datetime
        user = User(
            clerk_id=_DEV_CLERK_ID,
            email="dev@localhost",
            first_name="Dev",
            last_name="User",
            subscription_tier="free",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """
    Get current authenticated user from Clerk JWT token.

    In development mode (ENVIRONMENT=development), the token "dev-token" bypasses
    Clerk and returns/creates a local dev user automatically.

    Clerk tokens are RS256-signed JWTs. The 'sub' claim holds the Clerk user ID.
    TODO: Add full RS256 signature verification using Clerk's JWKS endpoint:
          https://<your-clerk-domain>/.well-known/jwks.json
    """
    token = credentials.credentials

    # Development bypass — never active in production
    if settings.ENVIRONMENT == "development" and token == _DEV_TOKEN:
        return _get_or_create_dev_user(db)

    # Clerk not configured yet
    if not settings.CLERK_SECRET_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication not configured. Set CLERK_SECRET_KEY to enable login.",
        )

    try:
        from jose import jwt, JWTError

        # Decode claims without signature verification (MVP).
        # Replace with RS256 JWKS verification before going to production.
        claims = jwt.get_unverified_claims(token)
        clerk_id: str = claims.get("sub")
        if not clerk_id:
            raise ValueError("Missing 'sub' claim in token")
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    # Find user in database
    user = db.query(User).filter(
        User.clerk_id == clerk_id,
        User.deleted_at.is_(None),
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(optional_security),
    db: Session = Depends(get_db),
) -> Optional[User]:
    """Return the current user, or None when no valid token is supplied."""
    if not credentials:
        return None
    try:
        return await get_current_user(credentials, db)
    except HTTPException:
        return None


# =============================================================================
# AUTHORIZATION HELPERS
# =============================================================================

def require_subscription_tier(tier: str):
    """
    Dependency to check if user has required subscription tier.

    Usage:
        @router.get("/pro-feature", dependencies=[Depends(require_subscription_tier("pro"))])
        def pro_endpoint(user: User = Depends(get_current_user)):
            ...
    """
    async def check_tier(user: User = Depends(get_current_user)) -> User:
        tier_hierarchy = {
            "free": 0,
            "pro": 1,
            "pro_plus": 2,
            "professional": 3,
        }

        user_level = tier_hierarchy.get(user.subscription_tier.value, 0)
        required_level = tier_hierarchy.get(tier, 0)

        if user_level < required_level:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Subscription tier '{tier}' required for this feature",
            )
        return user

    return check_tier


# =============================================================================
# RESOURCE OWNERSHIP CHECK
# =============================================================================

async def check_resource_ownership(
    resource_user_id: UUID,
    current_user: User = Depends(get_current_user),
) -> None:
    """Verify user owns the requested resource."""
    if current_user.id != resource_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this resource",
        )


# =============================================================================
# PAGINATION DEPENDENCY
# =============================================================================

class PaginationParams:
    """Pagination query parameters."""

    def __init__(
        self,
        page: int = 1,
        limit: int = 20,
        sort: str = "-created_at",
    ):
        self.page = max(1, page)  # Ensure page >= 1
        self.limit = min(max(1, limit), 100)  # Clamp limit between 1-100
        self.sort = sort or "-created_at"
        self.offset = (self.page - 1) * self.limit

    def get_order_by(self, model):
        """Get SQLAlchemy order_by clause."""
        from sqlalchemy import desc

        field_name = self.sort.lstrip("-")
        is_desc = self.sort.startswith("-")

        if not hasattr(model, field_name):
            field_name = "created_at"

        field = getattr(model, field_name)
        return desc(field) if is_desc else field


def get_pagination(
    page: int = 1,
    limit: int = 20,
    sort: str = "-created_at",
) -> PaginationParams:
    """Get pagination parameters from query string."""
    return PaginationParams(page=page, limit=limit, sort=sort)


# =============================================================================
# RATE LIMITING HELPER (placeholder)
# =============================================================================

async def check_rate_limit(
    user: Optional[User] = Depends(get_optional_user),
) -> None:
    """
    Check if request exceeds rate limit.

    TODO: Implement with Redis
    - Anonymous: 100 req/hour
    - Authenticated: 1000 req/hour
    - Pro: 10000 req/hour
    """
    # Placeholder: implement with redis.incr()
    pass
