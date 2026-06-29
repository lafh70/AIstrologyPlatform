"""SQLAlchemy models for AI Astrology Platform."""
from datetime import datetime
from enum import Enum

from sqlalchemy import (
    Column, String, Integer, DateTime, Boolean, DECIMAL, Text,
    ForeignKey, Index, CheckConstraint, Enum as SQLEnum,
    Numeric, BigInteger, func, text, desc,
)
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID, JSONB, INET
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


# =============================================================================
# ENUMS
# =============================================================================

class SubscriptionTierEnum(str, Enum):
    """User subscription tiers."""
    FREE = "free"
    PRO = "pro"
    PRO_PLUS = "pro_plus"
    PROFESSIONAL = "professional"


class ChartTypeEnum(str, Enum):
    """Types of astrological charts."""
    NATAL = "natal"
    TRANSIT = "transit"
    SOLAR_RETURN = "solar_return"
    LUNAR_RETURN = "lunar_return"
    PROGRESSION = "progression"


class SessionStatusEnum(str, Enum):
    """Session status."""
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"
    RESCHEDULED = "rescheduled"


class AuditActionEnum(str, Enum):
    """Audit log actions."""
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"
    EXPORT = "export"
    DOWNLOAD = "download"


class PaymentStatusEnum(str, Enum):
    """Payment status."""
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    REFUNDED = "refunded"
    DISPUTED = "disputed"


# =============================================================================
# BASE MODEL MIXIN
# =============================================================================

class BaseModel:
    """Mixin for common fields."""
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True, default=None)


# =============================================================================
# USERS TABLE
# =============================================================================

class User(Base, BaseModel):
    """User account and authentication."""
    __tablename__ = "users"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=func.uuid_generate_v4())
    clerk_id = Column(String(255), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)

    # Birth data for chart calculations
    birth_date = Column(String(10), nullable=True)  # YYYY-MM-DD
    birth_time = Column(String(8), nullable=True)   # HH:MM:SS
    birth_city = Column(String(255), nullable=True)
    birth_lat = Column(DECIMAL(9, 6), nullable=True)
    birth_lon = Column(DECIMAL(9, 6), nullable=True)
    birth_timezone = Column(String(50), nullable=True)

    # Subscription
    subscription_tier = Column(SQLEnum(SubscriptionTierEnum), default=SubscriptionTierEnum.FREE)
    trial_ends_at = Column(DateTime, nullable=True)

    # Relationships
    natal_charts = relationship("NatalChart", back_populates="user", cascade="all, delete-orphan")
    sessions_as_astrologer = relationship("Session", back_populates="astrologer", foreign_keys="Session.astrologer_id")
    payments = relationship("Payment", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user")

    # Constraints
    __table_args__ = (
        CheckConstraint("birth_lat IS NULL OR (birth_lat >= -90 AND birth_lat <= 90)", name="valid_lat"),
        CheckConstraint("birth_lon IS NULL OR (birth_lon >= -180 AND birth_lon <= 180)", name="valid_lon"),
        Index("idx_users_deleted_at", "deleted_at", postgresql_where=text("deleted_at IS NULL")),
        Index("idx_users_subscription", "subscription_tier"),
    )


# =============================================================================
# NATAL CHARTS TABLE
# =============================================================================

class NatalChart(Base, BaseModel):
    """Calculated natal charts."""
    __tablename__ = "natal_charts"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=func.uuid_generate_v4())
    user_id = Column(PostgresUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)

    # Chart metadata
    chart_type = Column(SQLEnum(ChartTypeEnum), default=ChartTypeEnum.NATAL)
    calculated_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Astrological data (JSONB for flexibility)
    planet_data = Column(JSONB, nullable=False)  # {sun: {lon, lat, speed}, moon: {...}}
    houses = Column(JSONB, nullable=True)        # {house_1: {lon, cusp}, ...}
    aspects = Column(JSONB, nullable=True)       # {sun_moon: {angle, orb, type}, ...}

    # Chart properties
    is_public = Column(Boolean, default=False)
    chart_title = Column(String(255), nullable=True)

    # Relationships
    user = relationship("User", back_populates="natal_charts")
    interpretations = relationship("Interpretation", back_populates="chart", cascade="all, delete-orphan")
    pdf_reports = relationship("PDFReport", back_populates="chart", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_charts_user_id", "user_id"),
        Index("idx_charts_created_at", desc(calculated_at)),
        Index("idx_charts_deleted_at", "deleted_at", postgresql_where=text("deleted_at IS NULL")),
        Index("idx_charts_public", "is_public", postgresql_where=text("is_public = TRUE")),
    )


# =============================================================================
# INTERPRETATIONS TABLE
# =============================================================================

class Interpretation(Base):
    """AI-generated interpretations for charts."""
    __tablename__ = "interpretations"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=func.uuid_generate_v4())
    chart_id = Column(PostgresUUID(as_uuid=True), ForeignKey("natal_charts.id"), nullable=False, index=True)

    # Content
    interpretation_text = Column(Text, nullable=False)

    # AI metadata
    ai_provider = Column(String(50), default="openai")  # openai, anthropic
    model_version = Column(String(50), nullable=True)   # gpt-4, claude-3-opus
    prompt_hash = Column(String(64), nullable=True)     # SHA256 for deduplication
    tokens_used = Column(Integer, default=0)

    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True, default=None)

    # Relationships
    chart = relationship("NatalChart", back_populates="interpretations")

    __table_args__ = (
        Index("idx_interp_chart_id", "chart_id"),
        Index("idx_interp_created_at", desc(created_at)),
        Index("idx_interp_provider", "ai_provider"),
    )


# =============================================================================
# PDF REPORTS TABLE
# =============================================================================

class PDFReport(Base):
    """Generated PDF reports."""
    __tablename__ = "pdf_reports"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=func.uuid_generate_v4())
    chart_id = Column(PostgresUUID(as_uuid=True), ForeignKey("natal_charts.id"), nullable=False, index=True)

    # File info
    file_path = Column(String(500), nullable=False)  # Supabase path
    file_size = Column(BigInteger, default=0)
    download_count = Column(Integer, default=0)

    # Access control
    is_public = Column(Boolean, default=False)
    expires_at = Column(DateTime, nullable=True)

    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True, default=None)

    # Relationships
    chart = relationship("NatalChart", back_populates="pdf_reports")

    __table_args__ = (
        Index("idx_pdf_chart_id", "chart_id"),
        Index("idx_pdf_created", desc(created_at)),
    )


# =============================================================================
# SESSIONS TABLE
# =============================================================================

class Session(Base, BaseModel):
    """Professional astrologer sessions."""
    __tablename__ = "sessions"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=func.uuid_generate_v4())
    astrologer_id = Column(PostgresUUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    # Client info
    client_id = Column(PostgresUUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    client_email = Column(String(255), nullable=True)
    client_name = Column(String(255), nullable=True)

    # Session details
    scheduled_at = Column(DateTime, nullable=False)
    duration_minutes = Column(Integer, default=60)
    status = Column(SQLEnum(SessionStatusEnum), default=SessionStatusEnum.SCHEDULED)

    # Notes
    notes = Column(Text, nullable=True)
    follow_up_date = Column(DateTime, nullable=True)

    # Relationships
    astrologer = relationship("User", back_populates="sessions_as_astrologer", foreign_keys=[astrologer_id])

    __table_args__ = (
        Index("idx_sessions_astro_status", "astrologer_id", "status"),
        Index("idx_sessions_scheduled", desc(scheduled_at)),
        Index("idx_sessions_client", "client_email"),
    )


# =============================================================================
# PAYMENTS TABLE
# =============================================================================

class Payment(Base):
    """Payment transactions."""
    __tablename__ = "payments"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=func.uuid_generate_v4())
    user_id = Column(PostgresUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)

    # Payment info
    stripe_payment_id = Column(String(255), unique=True, nullable=True, index=True)
    amount_cents = Column(Integer, nullable=False)
    currency = Column(String(3), default="usd")
    status = Column(SQLEnum(PaymentStatusEnum), nullable=False)

    # Description
    description = Column(String(255), nullable=True)
    subscription_period_start = Column(DateTime, nullable=True)
    subscription_period_end = Column(DateTime, nullable=True)

    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True, default=None)

    # Relationships
    user = relationship("User", back_populates="payments")

    __table_args__ = (
        Index("idx_payments_user", "user_id"),
        Index("idx_payments_status", "status"),
        Index("idx_payments_created", desc(created_at)),
    )


# =============================================================================
# AUDIT LOGS TABLE
# =============================================================================

class AuditLog(Base):
    """Immutable audit trail."""
    __tablename__ = "audit_logs"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(PostgresUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)

    # What happened
    action = Column(SQLEnum(AuditActionEnum), nullable=False)
    resource_type = Column(String(50), nullable=False)
    resource_id = Column(PostgresUUID(as_uuid=True), nullable=True)

    # Before/after state
    old_values = Column(JSONB, nullable=True)
    new_values = Column(JSONB, nullable=True)

    # Request info
    ip_address = Column(INET, nullable=True)
    user_agent = Column(Text, nullable=True)

    # Timestamp (immutable)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)

    # Relationships
    user = relationship("User", back_populates="audit_logs")

    __table_args__ = (
        Index("idx_audit_user", "user_id"),
        Index("idx_audit_action", "action"),
        Index("idx_audit_resource", "resource_type", "resource_id"),
        # BRIN index for time-series (more efficient than B-tree for append-only data)
        Index("idx_audit_created_brin", "created_at", postgresql_using="BRIN"),
    )
