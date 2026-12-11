-- Anti-Scam Assistant PostgreSQL Schema
-- Privacy policy: No table stores raw original user messages.

CREATE TABLE IF NOT EXISTS scam_categories (
    id SMALLINT PRIMARY KEY,
    code VARCHAR(40) UNIQUE NOT NULL,
    name_vi VARCHAR(100) NOT NULL
);

INSERT INTO scam_categories (id, code, name_vi) VALUES
    (1, 'Banking Scam', 'Lừa đảo ngân hàng'),
    (2, 'Job Scam', 'Lừa đảo việc làm'),
    (3, 'Fake Delivery Scam', 'Lừa đảo giao hàng giả'),
    (4, 'Phishing Scam', 'Lừa đảo giả mạo / phishing'),
    (5, 'Prize Scam', 'Lừa đảo trúng thưởng'),
    (6, 'Authority Scam', 'Giả danh cơ quan nhà nước / Công an')
ON CONFLICT (code) DO NOTHING;

CREATE TABLE IF NOT EXISTS checks (
    id BIGSERIAL PRIMARY KEY,
    text_hash CHAR(64) NOT NULL,
    risk_level VARCHAR(10),
    predicted_category_id SMALLINT REFERENCES scam_categories(id) NULL,
    risk_score INT,
    latency_ms NUMERIC(8,3),
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS reports (
    id BIGSERIAL PRIMARY KEY,
    text_hash CHAR(64) NOT NULL,
    masked_text TEXT NOT NULL,
    phone_hmac CHAR(64) NULL,
    category_id SMALLINT REFERENCES scam_categories(id),
    comment TEXT,
    status VARCHAR(10) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected')),
    created_at TIMESTAMPTZ DEFAULT now(),
    reviewed_at TIMESTAMPTZ NULL
);

CREATE INDEX IF NOT EXISTS idx_reports_phone_hmac
    ON reports (phone_hmac);

CREATE TABLE IF NOT EXISTS admins (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'admin'
);
