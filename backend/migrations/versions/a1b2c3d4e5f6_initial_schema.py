"""Initial schema — 7 tables

Revision ID: a1b2c3d4e5f6
Revises:
Create Date: 2026-06-28

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "a1b2c3d4e5f6"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Extensión necesaria para uuid_generate_v4()
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')

    # -------------------------------------------------------------------------
    # ENUM TYPES
    # -------------------------------------------------------------------------
    subscription_tier_enum = postgresql.ENUM(
        "free", "pro", "pro_plus", "professional",
        name="subscriptiontierenum",
    )
    chart_type_enum = postgresql.ENUM(
        "natal", "transit", "solar_return", "lunar_return", "progression",
        name="charttypeenum",
    )
    session_status_enum = postgresql.ENUM(
        "scheduled", "completed", "cancelled", "no_show", "rescheduled",
        name="sessionstatusenum",
    )
    audit_action_enum = postgresql.ENUM(
        "create", "update", "delete", "login", "export", "download",
        name="auditactionenum",
    )
    payment_status_enum = postgresql.ENUM(
        "pending", "succeeded", "failed", "refunded", "disputed",
        name="paymentstatusenum",
    )

    bind = op.get_bind()
    subscription_tier_enum.create(bind, checkfirst=True)
    chart_type_enum.create(bind, checkfirst=True)
    session_status_enum.create(bind, checkfirst=True)
    audit_action_enum.create(bind, checkfirst=True)
    payment_status_enum.create(bind, checkfirst=True)

    # -------------------------------------------------------------------------
    # USERS
    # -------------------------------------------------------------------------
    op.create_table(
        "users",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column("clerk_id", sa.String(255), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("birth_date", sa.String(10), nullable=True),
        sa.Column("birth_time", sa.String(8), nullable=True),
        sa.Column("birth_city", sa.String(255), nullable=True),
        sa.Column("birth_lat", sa.Numeric(9, 6), nullable=True),
        sa.Column("birth_lon", sa.Numeric(9, 6), nullable=True),
        sa.Column("birth_timezone", sa.String(50), nullable=True),
        sa.Column(
            "subscription_tier",
            sa.Enum("free", "pro", "pro_plus", "professional", name="subscriptiontierenum", create_type=False),
            nullable=True,
        ),
        sa.Column("trial_ends_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
        sa.UniqueConstraint("clerk_id", name="uq_users_clerk_id"),
        sa.UniqueConstraint("email", name="uq_users_email"),
        sa.CheckConstraint(
            "birth_lat IS NULL OR (birth_lat >= -90 AND birth_lat <= 90)",
            name="valid_lat",
        ),
        sa.CheckConstraint(
            "birth_lon IS NULL OR (birth_lon >= -180 AND birth_lon <= 180)",
            name="valid_lon",
        ),
    )
    op.create_index("idx_users_clerk_id", "users", ["clerk_id"])
    op.create_index("idx_users_email", "users", ["email"])
    op.create_index("idx_users_subscription", "users", ["subscription_tier"])
    op.create_index(
        "idx_users_deleted_at",
        "users",
        ["deleted_at"],
        postgresql_where=sa.text("deleted_at IS NULL"),
    )

    # -------------------------------------------------------------------------
    # NATAL CHARTS
    # -------------------------------------------------------------------------
    op.create_table(
        "natal_charts",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=False,
        ),
        sa.Column(
            "chart_type",
            sa.Enum(
                "natal", "transit", "solar_return", "lunar_return", "progression",
                name="charttypeenum", create_type=False,
            ),
            nullable=True,
        ),
        sa.Column("calculated_at", sa.DateTime(), nullable=False),
        sa.Column("planet_data", postgresql.JSONB(), nullable=False),
        sa.Column("houses", postgresql.JSONB(), nullable=True),
        sa.Column("aspects", postgresql.JSONB(), nullable=True),
        sa.Column("is_public", sa.Boolean(), nullable=True, server_default=sa.text("false")),
        sa.Column("chart_title", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
    )
    op.create_index("idx_charts_user_id", "natal_charts", ["user_id"])
    op.create_index("idx_charts_created_at", "natal_charts", ["created_at"])
    op.create_index(
        "idx_charts_deleted_at",
        "natal_charts",
        ["deleted_at"],
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.create_index(
        "idx_charts_public",
        "natal_charts",
        ["is_public"],
        postgresql_where=sa.text("is_public = TRUE"),
    )

    # -------------------------------------------------------------------------
    # INTERPRETATIONS
    # -------------------------------------------------------------------------
    op.create_table(
        "interpretations",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column(
            "chart_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("natal_charts.id"),
            nullable=False,
        ),
        sa.Column("interpretation_text", sa.Text(), nullable=False),
        sa.Column("ai_provider", sa.String(50), nullable=True, server_default=sa.text("'openai'")),
        sa.Column("model_version", sa.String(50), nullable=True),
        sa.Column("prompt_hash", sa.String(64), nullable=True),
        sa.Column("tokens_used", sa.Integer(), nullable=True, server_default=sa.text("0")),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
    )
    op.create_index("idx_interp_chart_id", "interpretations", ["chart_id"])
    op.create_index("idx_interp_created_at", "interpretations", ["created_at"])
    op.create_index("idx_interp_provider", "interpretations", ["ai_provider"])

    # -------------------------------------------------------------------------
    # PDF REPORTS
    # -------------------------------------------------------------------------
    op.create_table(
        "pdf_reports",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column(
            "chart_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("natal_charts.id"),
            nullable=False,
        ),
        sa.Column("file_path", sa.String(500), nullable=False),
        sa.Column("file_size", sa.BigInteger(), nullable=True, server_default=sa.text("0")),
        sa.Column("download_count", sa.Integer(), nullable=True, server_default=sa.text("0")),
        sa.Column("is_public", sa.Boolean(), nullable=True, server_default=sa.text("false")),
        sa.Column("expires_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
    )
    op.create_index("idx_pdf_chart_id", "pdf_reports", ["chart_id"])
    op.create_index("idx_pdf_created", "pdf_reports", ["created_at"])

    # -------------------------------------------------------------------------
    # SESSIONS
    # -------------------------------------------------------------------------
    op.create_table(
        "sessions",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column(
            "astrologer_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=False,
        ),
        sa.Column(
            "client_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=True,
        ),
        sa.Column("client_email", sa.String(255), nullable=True),
        sa.Column("client_name", sa.String(255), nullable=True),
        sa.Column("scheduled_at", sa.DateTime(), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=True, server_default=sa.text("60")),
        sa.Column(
            "status",
            sa.Enum(
                "scheduled", "completed", "cancelled", "no_show", "rescheduled",
                name="sessionstatusenum", create_type=False,
            ),
            nullable=True,
        ),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("follow_up_date", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
    )
    op.create_index("idx_sessions_astro_status", "sessions", ["astrologer_id", "status"])
    op.create_index("idx_sessions_scheduled", "sessions", ["scheduled_at"])
    op.create_index("idx_sessions_client", "sessions", ["client_email"])

    # -------------------------------------------------------------------------
    # PAYMENTS
    # -------------------------------------------------------------------------
    op.create_table(
        "payments",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=False,
        ),
        sa.Column("stripe_payment_id", sa.String(255), unique=True, nullable=True),
        sa.Column("amount_cents", sa.Integer(), nullable=False),
        sa.Column("currency", sa.String(3), nullable=True, server_default=sa.text("'usd'")),
        sa.Column(
            "status",
            sa.Enum(
                "pending", "succeeded", "failed", "refunded", "disputed",
                name="paymentstatusenum", create_type=False,
            ),
            nullable=False,
        ),
        sa.Column("description", sa.String(255), nullable=True),
        sa.Column("subscription_period_start", sa.DateTime(), nullable=True),
        sa.Column("subscription_period_end", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
    )
    op.create_index("idx_payments_user", "payments", ["user_id"])
    op.create_index("idx_payments_status", "payments", ["status"])
    op.create_index("idx_payments_created", "payments", ["created_at"])

    # -------------------------------------------------------------------------
    # AUDIT LOGS
    # -------------------------------------------------------------------------
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.BigInteger(), autoincrement=True, primary_key=True),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id"),
            nullable=False,
        ),
        sa.Column(
            "action",
            sa.Enum(
                "create", "update", "delete", "login", "export", "download",
                name="auditactionenum", create_type=False,
            ),
            nullable=False,
        ),
        sa.Column("resource_type", sa.String(50), nullable=False),
        sa.Column("resource_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("old_values", postgresql.JSONB(), nullable=True),
        sa.Column("new_values", postgresql.JSONB(), nullable=True),
        sa.Column("ip_address", postgresql.INET(), nullable=True),
        sa.Column("user_agent", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("idx_audit_user", "audit_logs", ["user_id"])
    op.create_index("idx_audit_action", "audit_logs", ["action"])
    op.create_index("idx_audit_resource", "audit_logs", ["resource_type", "resource_id"])
    op.create_index(
        "idx_audit_created_brin",
        "audit_logs",
        ["created_at"],
        postgresql_using="brin",
    )


def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("payments")
    op.drop_table("sessions")
    op.drop_table("pdf_reports")
    op.drop_table("interpretations")
    op.drop_table("natal_charts")
    op.drop_table("users")

    op.execute("DROP TYPE IF EXISTS auditactionenum")
    op.execute("DROP TYPE IF EXISTS paymentstatusenum")
    op.execute("DROP TYPE IF EXISTS sessionstatusenum")
    op.execute("DROP TYPE IF EXISTS charttypeenum")
    op.execute("DROP TYPE IF EXISTS subscriptiontierenum")
