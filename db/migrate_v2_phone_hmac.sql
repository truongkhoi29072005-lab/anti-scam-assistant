-- Migration v2: Add HMAC-SHA256 phone lookup column and index to reports table
-- Privacy policy: Only stores keyed HMAC-SHA256 hash of normalized phone number, never raw phone numbers.

ALTER TABLE reports
    ADD COLUMN IF NOT EXISTS phone_hmac CHAR(64) NULL;

CREATE INDEX IF NOT EXISTS idx_reports_phone_hmac
    ON reports (phone_hmac);
