"""Application configuration."""
from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    # Pydantic v2 config — searches .env in backend/ first, then project root
    model_config = SettingsConfigDict(
        env_file=[".env", "../.env"],
        case_sensitive=True,
        extra="ignore",
    )

    # Environment
    ENVIRONMENT: str = "development"
    LOG_LEVEL: str = "INFO"
    DEBUG: bool = False

    # API
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "AI Astrology Intelligence Platform"
    PROJECT_DESCRIPTION: str = (
        "Advanced AI-powered astrology platform for professionals and enthusiasts"
    )

    # Database
    DATABASE_URL: str
    DB_ECHO: bool = False

    # Redis
    REDIS_URL: str = "redis://localhost:6379"

    # Authentication - Clerk
    CLERK_SECRET_KEY: str
    CLERK_PUBLISHABLE_KEY: str
    # JWKS endpoint: https://<your-clerk-domain>/.well-known/jwks.json
    # Found in Clerk Dashboard → API Keys → Advanced → Clerk Frontend API URL
    CLERK_JWKS_URL: Optional[str] = None

    # AI Providers
    OPENAI_API_KEY: str
    ANTHROPIC_API_KEY: str = ""          # optional — falls back to OpenAI

    # Storage - Supabase (optional — PDF upload skipped if not configured)
    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""
    SUPABASE_BUCKET_NAME: str = "astrology-pdfs"

    # Celery
    CELERY_BROKER_URL: Optional[str] = None
    CELERY_RESULT_BACKEND: Optional[str] = None

    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
    ]

    # Payments - Stripe (optional — checkout returns 503 if not configured)
    STRIPE_SECRET_KEY: str = ""
    STRIPE_WEBHOOK_SECRET: str = ""

    # Frontend URL (for Stripe redirects and share links)
    FRONTEND_URL: str = "http://localhost:3000"

    # Features
    ENABLE_METRICS: bool = True
    ENABLE_DOCS: bool = True


@lru_cache()
def get_settings() -> Settings:
    """Get application settings."""
    return Settings()
