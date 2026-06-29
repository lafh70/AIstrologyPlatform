"""Pydantic schemas for request/response validation."""
from datetime import datetime, date, time
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


# =============================================================================
# ENUMS
# =============================================================================

class SubscriptionTier(str, Enum):
    FREE = "free"
    PRO = "pro"
    PRO_PLUS = "pro_plus"
    PROFESSIONAL = "professional"


class ChartType(str, Enum):
    NATAL = "natal"
    TRANSIT = "transit"
    SOLAR_RETURN = "solar_return"
    LUNAR_RETURN = "lunar_return"
    PROGRESSION = "progression"


class SessionStatus(str, Enum):
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"
    RESCHEDULED = "rescheduled"


class PaymentStatus(str, Enum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    REFUNDED = "refunded"
    DISPUTED = "disputed"


# =============================================================================
# BASE SCHEMAS
# =============================================================================

class BaseResponse(BaseModel):
    """Base response wrapper."""
    success: bool = True
    data: Optional[Dict[str, Any]] = None
    error: Optional[Dict[str, Any]] = None
    meta: Optional[Dict[str, Any]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {"id": "123"},
                "meta": {"timestamp": "2026-06-28T22:30:00Z"}
            }
        }


class PaginationMeta(BaseModel):
    """Pagination metadata."""
    page: int = Field(..., ge=1)
    limit: int = Field(..., ge=1, le=100)
    total: int = Field(..., ge=0)
    pages: int = Field(..., ge=0)


# =============================================================================
# USER SCHEMAS
# =============================================================================

class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=255)


class UserCreate(UserBase):
    """Create user request."""
    password: str = Field(..., min_length=8, max_length=255)


class UserUpdate(BaseModel):
    """Update user request."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    birth_date: Optional[date] = None
    birth_time: Optional[time] = None
    birth_city: Optional[str] = Field(None, max_length=255)
    birth_lat: Optional[float] = Field(None, ge=-90, le=90)
    birth_lon: Optional[float] = Field(None, ge=-180, le=180)
    birth_timezone: Optional[str] = Field(None, max_length=50)


class UserResponse(UserBase):
    """User response."""
    id: UUID
    subscription_tier: SubscriptionTier = SubscriptionTier.FREE
    trial_ends_at: Optional[datetime] = None
    birth_date: Optional[date] = None
    birth_time: Optional[time] = None
    birth_city: Optional[str] = None
    birth_lat: Optional[float] = None
    birth_lon: Optional[float] = None
    birth_timezone: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# =============================================================================
# CHART SCHEMAS
# =============================================================================

class ChartCreate(BaseModel):
    """Create natal chart request."""
    birth_date: date
    birth_time: time
    birth_city: str = Field(..., max_length=255)
    birth_lat: float = Field(..., ge=-90, le=90)
    birth_lon: float = Field(..., ge=-180, le=180)
    chart_type: ChartType = ChartType.NATAL
    chart_title: Optional[str] = Field(None, max_length=255)

    @field_validator("birth_date")
    @classmethod
    def validate_birth_date(cls, v):
        if v > date.today():
            raise ValueError("Birth date cannot be in the future")
        return v


class ChartUpdate(BaseModel):
    """Update chart request."""
    chart_title: Optional[str] = Field(None, max_length=255)
    is_public: Optional[bool] = None


class ChartResponse(BaseModel):
    """Chart response."""
    id: UUID
    user_id: UUID
    chart_type: ChartType
    calculated_at: datetime
    planet_data: Dict[str, Any]
    houses: Optional[Dict[str, Any]] = None
    aspects: Optional[Dict[str, Any]] = None
    is_public: bool = False
    chart_title: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChartListResponse(BaseModel):
    """Chart list response."""
    data: List[ChartResponse]
    pagination: PaginationMeta


# =============================================================================
# INTERPRETATION SCHEMAS
# =============================================================================

class InterpretationCreate(BaseModel):
    """Create interpretation request."""
    model_config = ConfigDict(protected_namespaces=())

    ai_provider: str = Field(default="openai", max_length=50)
    model_version: Optional[str] = Field(None, max_length=50)


class InterpretationResponse(BaseModel):
    """Interpretation response."""
    model_config = ConfigDict(from_attributes=True, protected_namespaces=())

    id: UUID
    chart_id: UUID
    interpretation_text: str
    ai_provider: str
    model_version: Optional[str] = None
    tokens_used: int = 0
    created_at: datetime


class InterpretationListResponse(BaseModel):
    """Interpretation list response."""
    data: List[InterpretationResponse]


# =============================================================================
# PDF REPORT SCHEMAS
# =============================================================================

class PDFExportRequest(BaseModel):
    """PDF export request."""
    include_aspects: bool = True
    include_interpretation: bool = True
    format: str = Field(default="a4")


class PDFReportResponse(BaseModel):
    """PDF report response."""
    id: UUID
    chart_id: UUID
    file_path: str
    file_size: int = 0
    download_count: int = 0
    is_public: bool = False
    expires_at: Optional[datetime] = None
    download_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class PDFListResponse(BaseModel):
    """PDF list response."""
    data: List[PDFReportResponse]
    pagination: PaginationMeta


# =============================================================================
# SESSION SCHEMAS
# =============================================================================

class SessionCreate(BaseModel):
    """Create session request."""
    client_email: EmailStr
    client_name: str = Field(..., min_length=1, max_length=255)
    scheduled_at: datetime
    duration_minutes: int = Field(default=60, ge=15, le=480)
    notes: Optional[str] = None


class SessionUpdate(BaseModel):
    """Update session request."""
    status: Optional[SessionStatus] = None
    notes: Optional[str] = None
    follow_up_date: Optional[date] = None


class SessionResponse(BaseModel):
    """Session response."""
    id: UUID
    astrologer_id: UUID
    client_email: str
    client_name: str
    scheduled_at: datetime
    duration_minutes: int
    status: SessionStatus
    notes: Optional[str] = None
    follow_up_date: Optional[date] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SessionListResponse(BaseModel):
    """Session list response."""
    data: List[SessionResponse]
    pagination: PaginationMeta


# =============================================================================
# PAYMENT SCHEMAS
# =============================================================================

class CheckoutRequest(BaseModel):
    """Stripe checkout request."""
    tier: SubscriptionTier
    billing_period: str = Field(default="monthly")  # monthly, annual


class PaymentResponse(BaseModel):
    """Payment response."""
    id: UUID
    user_id: UUID
    stripe_payment_id: Optional[str] = None
    amount_cents: int
    currency: str
    status: PaymentStatus
    description: Optional[str] = None
    subscription_period_start: Optional[date] = None
    subscription_period_end: Optional[date] = None
    created_at: datetime

    class Config:
        from_attributes = True


class PaymentListResponse(BaseModel):
    """Payment list response."""
    data: List[PaymentResponse]
    pagination: PaginationMeta


# =============================================================================
# ERROR SCHEMAS
# =============================================================================

class ErrorDetail(BaseModel):
    """Error detail."""
    field: Optional[str] = None
    message: str


class ErrorResponse(BaseModel):
    """Error response."""
    code: str
    message: str
    details: Optional[List[ErrorDetail]] = None


class FailureResponse(BaseModel):
    """Failure response."""
    success: bool = False
    error: ErrorResponse
    meta: Optional[Dict[str, Any]] = None


# =============================================================================
# AUTH SCHEMAS
# =============================================================================

class AuthRegisterRequest(BaseModel):
    """Registration request."""
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=255)
    password: str = Field(..., min_length=8, max_length=255)


class AuthLoginRequest(BaseModel):
    """Login request."""
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    """Auth response."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenPayload(BaseModel):
    """JWT token payload."""
    sub: str  # user ID
    exp: int  # expiration
    iat: int  # issued at
    email: str
    clerk_id: str


# =============================================================================
# PAGINATION SCHEMAS
# =============================================================================

class PaginationParams(BaseModel):
    """Pagination query parameters."""
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=20, ge=1, le=100)
    sort: str = Field(default="-created_at")

    @field_validator("sort")
    @classmethod
    def validate_sort(cls, v):
        """Validate sort field."""
        if not v or len(v) == 0:
            return "-created_at"
        # Allow leading - for descending
        field = v.lstrip("-")
        valid_fields = ["created_at", "updated_at", "name", "email", "status"]
        if field not in valid_fields:
            raise ValueError(f"Invalid sort field: {field}")
        return v


# =============================================================================
# HEALTH CHECK SCHEMAS
# =============================================================================

class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    environment: str
    app: str
    timestamp: datetime
    uptime_seconds: Optional[float] = None
