-- AI Astrology Platform - PostgreSQL Database Schema
-- Version: 1.0
-- Created: 2026-06-28

-- =============================================================================
-- EXTENSIONS
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- =============================================================================
-- ENUM TYPES
-- =============================================================================

CREATE TYPE subscription_tier AS ENUM ('free', 'pro', 'pro_plus', 'professional');
CREATE TYPE chart_type AS ENUM ('natal', 'transit', 'solar_return', 'lunar_return', 'progression');
CREATE TYPE session_status AS ENUM ('scheduled', 'completed', 'cancelled', 'no_show', 'rescheduled');
CREATE TYPE audit_action AS ENUM ('create', 'update', 'delete', 'login', 'export', 'download');
CREATE TYPE payment_status AS ENUM ('pending', 'succeeded', 'failed', 'refunded', 'disputed');

-- =============================================================================
-- USERS TABLE
-- =============================================================================

CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  clerk_id VARCHAR(255) UNIQUE NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  name VARCHAR(255) NOT NULL,

  -- Birth data for chart calculations
  birth_date DATE,
  birth_time TIME,
  birth_city VARCHAR(255),
  birth_lat DECIMAL(9,6),
  birth_lon DECIMAL(9,6),
  birth_timezone VARCHAR(50),

  -- Subscription
  subscription_tier subscription_tier DEFAULT 'free',
  trial_ends_at TIMESTAMP,

  -- Timestamps
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
  deleted_at TIMESTAMP,

  -- Constraints
  CONSTRAINT valid_lat CHECK (birth_lat IS NULL OR (birth_lat >= -90 AND birth_lat <= 90)),
  CONSTRAINT valid_lon CHECK (birth_lon IS NULL OR (birth_lon >= -180 AND birth_lon <= 180))
);

CREATE INDEX idx_users_clerk_id ON users(clerk_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_deleted_at ON users(deleted_at) WHERE deleted_at IS NULL;
CREATE INDEX idx_users_subscription ON users(subscription_tier);

-- =============================================================================
-- NATAL CHARTS TABLE
-- =============================================================================

CREATE TABLE natal_charts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID NOT NULL REFERENCES users(id),

  -- Chart metadata
  chart_type chart_type DEFAULT 'natal',
  calculated_at TIMESTAMP NOT NULL DEFAULT NOW(),

  -- Astrological data (stored as JSONB for flexibility)
  planet_data JSONB NOT NULL,  -- {sun: {lon: x, lat: y, speed: z}, moon: {...}, ...}
  houses JSONB,                -- {house_1: {lon: x, cusp: y}, ...}
  aspects JSONB,               -- {sun_moon: {angle: 180, orb: 2.5, type: 'opposition'}, ...}

  -- Chart properties
  is_public BOOLEAN DEFAULT FALSE,
  chart_title VARCHAR(255),

  -- Timestamps
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
  deleted_at TIMESTAMP
);

CREATE INDEX idx_charts_user_id ON natal_charts(user_id);
CREATE INDEX idx_charts_created_at ON natal_charts(created_at DESC);
CREATE INDEX idx_charts_deleted_at ON natal_charts(deleted_at) WHERE deleted_at IS NULL;
CREATE INDEX idx_charts_public ON natal_charts(is_public) WHERE is_public = TRUE;

-- =============================================================================
-- INTERPRETATIONS TABLE
-- =============================================================================

CREATE TABLE interpretations (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  chart_id UUID NOT NULL REFERENCES natal_charts(id) ON DELETE CASCADE,

  -- Interpretation content
  interpretation_text TEXT NOT NULL,

  -- AI metadata
  ai_provider VARCHAR(50) DEFAULT 'openai',  -- openai, anthropic, etc.
  model_version VARCHAR(50),                  -- gpt-4, claude-3-opus, etc.
  prompt_hash VARCHAR(64),                    -- SHA256 of prompt for deduplication
  tokens_used INTEGER DEFAULT 0,

  -- Timestamps
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  deleted_at TIMESTAMP
);

CREATE INDEX idx_interp_chart_id ON interpretations(chart_id);
CREATE INDEX idx_interp_created_at ON interpretations(created_at DESC);
CREATE INDEX idx_interp_provider ON interpretations(ai_provider);

-- =============================================================================
-- PDF REPORTS TABLE
-- =============================================================================

CREATE TABLE pdf_reports (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  chart_id UUID NOT NULL REFERENCES natal_charts(id) ON DELETE CASCADE,

  -- File info
  file_path VARCHAR(500) NOT NULL,  -- Supabase path
  file_size BIGINT DEFAULT 0,       -- Size in bytes
  download_count INTEGER DEFAULT 0, -- Usage tracking

  -- Access control
  is_public BOOLEAN DEFAULT FALSE,
  expires_at TIMESTAMP,

  -- Timestamps
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  deleted_at TIMESTAMP
);

CREATE INDEX idx_pdf_chart_id ON pdf_reports(chart_id);
CREATE INDEX idx_pdf_created ON pdf_reports(created_at DESC);

-- =============================================================================
-- SESSIONS TABLE (for professional astrologers)
-- =============================================================================

CREATE TABLE sessions (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  astrologer_id UUID NOT NULL REFERENCES users(id),

  -- Client info
  client_id UUID REFERENCES users(id),
  client_email VARCHAR(255),
  client_name VARCHAR(255),

  -- Session details
  scheduled_at TIMESTAMP NOT NULL,
  duration_minutes INTEGER DEFAULT 60,
  status session_status DEFAULT 'scheduled',

  -- Notes
  notes TEXT,
  follow_up_date DATE,

  -- Timestamps
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
  deleted_at TIMESTAMP
);

CREATE INDEX idx_sessions_astro_status ON sessions(astrologer_id, status);
CREATE INDEX idx_sessions_scheduled ON sessions(scheduled_at DESC);
CREATE INDEX idx_sessions_client ON sessions(client_email);

-- =============================================================================
-- PAYMENTS TABLE
-- =============================================================================

CREATE TABLE payments (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID NOT NULL REFERENCES users(id),

  -- Payment info
  stripe_payment_id VARCHAR(255) UNIQUE,
  amount_cents INTEGER NOT NULL,
  currency VARCHAR(3) DEFAULT 'usd',
  status payment_status NOT NULL,

  -- Description
  description VARCHAR(255),
  subscription_period_start DATE,
  subscription_period_end DATE,

  -- Timestamps
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  deleted_at TIMESTAMP
);

CREATE INDEX idx_payments_user ON payments(user_id);
CREATE INDEX idx_payments_status ON payments(status);
CREATE INDEX idx_payments_stripe ON payments(stripe_payment_id);
CREATE INDEX idx_payments_created ON payments(created_at DESC);

-- =============================================================================
-- AUDIT LOGS TABLE (immutable)
-- =============================================================================

CREATE TABLE audit_logs (
  id BIGSERIAL PRIMARY KEY,

  -- Who acted
  user_id UUID NOT NULL REFERENCES users(id),

  -- What happened
  action audit_action NOT NULL,
  resource_type VARCHAR(50) NOT NULL,
  resource_id UUID,

  -- Before/after state
  old_values JSONB,
  new_values JSONB,

  -- Request info
  ip_address INET,
  user_agent TEXT,

  -- Timestamp (immutable)
  created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_audit_user ON audit_logs(user_id);
CREATE INDEX idx_audit_action ON audit_logs(action);
CREATE INDEX idx_audit_resource ON audit_logs(resource_type, resource_id);
-- BRIN index for time-series (more efficient than B-tree for append-only logs)
CREATE INDEX idx_audit_created_brin ON audit_logs USING BRIN (created_at);

-- =============================================================================
-- VIEWS (for common queries)
-- =============================================================================

-- Active users (not deleted)
CREATE OR REPLACE VIEW active_users AS
SELECT * FROM users
WHERE deleted_at IS NULL;

-- User charts with latest interpretation
CREATE OR REPLACE VIEW user_charts_with_interpretation AS
SELECT
  c.id as chart_id,
  c.user_id,
  c.chart_type,
  c.calculated_at,
  i.interpretation_text,
  i.created_at as interpretation_created_at
FROM natal_charts c
LEFT JOIN interpretations i ON c.id = i.chart_id
WHERE c.deleted_at IS NULL
  AND (i.deleted_at IS NULL OR i.id IS NULL)
ORDER BY c.created_at DESC;

-- =============================================================================
-- FUNCTIONS (helpers)
-- =============================================================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger for users
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Trigger for natal_charts
CREATE TRIGGER update_charts_updated_at BEFORE UPDATE ON natal_charts
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Trigger for sessions
CREATE TRIGGER update_sessions_updated_at BEFORE UPDATE ON sessions
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =============================================================================
-- SEED DATA (optional - for development)
-- =============================================================================

-- Insert a test user
-- INSERT INTO users (clerk_id, email, name, birth_date, birth_time, birth_city)
-- VALUES (
--   'user_test_123',
--   'test@example.com',
--   'Test User',
--   '1990-05-15'::DATE,
--   '14:30:00'::TIME,
--   'New York'
-- );
