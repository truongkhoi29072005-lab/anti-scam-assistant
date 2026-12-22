"""PostgreSQL database connection, privacy masking, keyed HMAC hashing, and parameterized query helpers."""

import hashlib
import hmac
import logging
import os
import re
from dotenv import load_dotenv
import psycopg2

load_dotenv()

logger = logging.getLogger(__name__)
_TEXT_HMAC_FALLBACK_WARNED = False

VN_PHONE_RE = re.compile(r"(?<!\d)(?:\+84|84|0)(?:[\s.\-]?\d){9,10}(?!\d)")
NORMALIZED_VN_PHONE_RE = re.compile(r"^0\d{9,10}$")


def mask_vietnamese_phones(text: str) -> str:
    """Replace Vietnamese phone numbers (0xxx, +84xxx, 84xxx with optional spaces/dots/dashes) with <PHONE>."""
    return VN_PHONE_RE.sub("<PHONE>", str(text))


def normalize_vn_phone(phone: str) -> str | None:
    """Normalize a Vietnamese phone string to 0xxxxxxxxx (10-11 digits), or return None if invalid."""
    if not isinstance(phone, str):
        return None
    cleaned = re.sub(r"[\s.\-()]+", "", phone.strip())
    if cleaned.startswith("+84"):
        cleaned = "0" + cleaned[3:]
    elif cleaned.startswith("84") and len(cleaned) in (11, 12):
        cleaned = "0" + cleaned[2:]
    if NORMALIZED_VN_PHONE_RE.match(cleaned):
        return cleaned
    return None


def extract_first_vn_phone(text: str) -> str | None:
    """Extract and normalize the first Vietnamese phone number found in text, or None."""
    if not isinstance(text, str):
        return None
    match = VN_PHONE_RE.search(text)
    if not match:
        return None
    return normalize_vn_phone(match.group(0))


def hash_phone_hmac(normalized_phone: str) -> str:
    """Compute HMAC-SHA256 hex digest of a normalized Vietnamese phone number using PHONE_HMAC_SECRET."""
    secret = os.environ.get("PHONE_HMAC_SECRET")
    if not secret:
        raise RuntimeError("PHONE_HMAC_SECRET environment variable is not set.")
    return hmac.new(
        secret.encode("utf-8"),
        normalized_phone.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def hash_text_hmac(normalized_text: str) -> str:
    """Compute keyed HMAC-SHA256 hex digest of normalized message text using TEXT_HMAC_SECRET.

    If TEXT_HMAC_SECRET is not separately configured in the local environment, safely falls back to
    PHONE_HMAC_SECRET (or FLASK_SECRET_KEY) and emits a one-time warning. Never uses a hardcoded secret.
    """
    global _TEXT_HMAC_FALLBACK_WARNED
    secret = os.environ.get("TEXT_HMAC_SECRET")
    if not secret:
        fallback_name = None
        for env_name in ("PHONE_HMAC_SECRET", "FLASK_SECRET_KEY"):
            candidate = os.environ.get(env_name)
            if candidate:
                secret = candidate
                fallback_name = env_name
                break
        if not secret:
            raise RuntimeError(
                "TEXT_HMAC_SECRET environment variable is not set "
                "(and no fallback PHONE_HMAC_SECRET/FLASK_SECRET_KEY is configured)."
            )
        if not _TEXT_HMAC_FALLBACK_WARNED:
            warn_msg = (
                f"[SECURITY WARNING] TEXT_HMAC_SECRET is not set; falling back to "
                f"{fallback_name} for keyed HMAC-SHA256 text hashing. "
                f"Set a dedicated TEXT_HMAC_SECRET in .env."
            )
            logger.warning(warn_msg)
            _TEXT_HMAC_FALLBACK_WARNED = True
    return hmac.new(
        secret.encode("utf-8"),
        str(normalized_text).encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def get_conn():
    """Return a new PostgreSQL connection using DATABASE_URL from environment."""
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is not set.")
    return psycopg2.connect(database_url)


def log_check(
    text_hash: str,
    risk_level: str | None,
    category_code: str | None,
    risk_score: int | None,
    latency_ms: float,
) -> None:
    """Insert a check record into checks table using parameterized %s queries only.

    Never stores raw text; only stores keyed HMAC-SHA256 text_hash of normalized message.
    """
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                category_id = None
                if category_code:
                    cur.execute(
                        "SELECT id FROM scam_categories WHERE code = %s",
                        (category_code,),
                    )
                    row = cur.fetchone()
                    if row is not None:
                        category_id = row[0]

                cur.execute(
                    """
                    INSERT INTO checks (
                        text_hash,
                        risk_level,
                        predicted_category_id,
                        risk_score,
                        latency_ms
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        text_hash,
                        risk_level,
                        category_id,
                        risk_score,
                        round(float(latency_ms), 3),
                    ),
                )
    finally:
        conn.close()


def get_categories() -> list[dict]:
    """Return all scam categories ordered by id."""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, code, name_vi FROM scam_categories ORDER BY id ASC"
            )
            rows = cur.fetchall()
            return [
                {"id": row[0], "code": row[1], "name_vi": row[2]}
                for row in rows
            ]
    finally:
        conn.close()


def category_exists(category_id: int) -> bool:
    """Check whether a category_id exists in scam_categories."""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM scam_categories WHERE id = %s",
                (category_id,),
            )
            return cur.fetchone() is not None
    finally:
        conn.close()


def find_active_report_by_hash(text_hash: str) -> dict | None:
    """Return an existing pending or approved report matching text_hash, or None."""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, status
                FROM reports
                WHERE text_hash = %s
                  AND status IN ('pending', 'approved')
                ORDER BY id DESC
                LIMIT 1
                """,
                (text_hash,),
            )
            row = cur.fetchone()
            if row is None:
                return None
            return {"id": row[0], "status": row[1]}
    finally:
        conn.close()


def create_report(
    text_hash: str,
    masked_text: str,
    category_id: int,
    comment: str | None,
    phone_hmac: str | None = None,
) -> dict:
    """Insert a pending user report using parameterized %s queries only."""
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO reports (
                        text_hash,
                        masked_text,
                        phone_hmac,
                        category_id,
                        comment,
                        status
                    )
                    VALUES (%s, %s, %s, %s, %s, 'pending')
                    RETURNING id, masked_text, status
                    """,
                    (text_hash, masked_text, phone_hmac, category_id, comment),
                )
                row = cur.fetchone()
                return {
                    "report_id": row[0],
                    "masked_text": row[1],
                    "status": row[2],
                }
    finally:
        conn.close()


def get_admin_by_email(email: str) -> dict | None:
    """Fetch an admin account by email using parameterized query."""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, email, password_hash, role FROM admins WHERE email = %s",
                (email,),
            )
            row = cur.fetchone()
            if row is None:
                return None
            return {
                "id": row[0],
                "email": row[1],
                "password_hash": row[2],
                "role": row[3],
            }
    finally:
        conn.close()


def upsert_admin(email: str, password_hash: str, role: str = "admin") -> dict:
    """Create or update an admin account in admins table using parameterized query."""
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO admins (email, password_hash, role)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (email)
                    DO UPDATE SET password_hash = EXCLUDED.password_hash, role = EXCLUDED.role
                    RETURNING id, email, role
                    """,
                    (email, password_hash, role),
                )
                row = cur.fetchone()
                return {"id": row[0], "email": row[1], "role": row[2]}
    finally:
        conn.close()


def list_reports_for_admin(status_filter: str | None = None) -> list[dict]:
    """Return reports joined with scam_categories, optionally filtered by status, prioritizing pending first."""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            if status_filter in ("pending", "approved", "rejected"):
                cur.execute(
                    """
                    SELECT
                        r.id,
                        r.masked_text,
                        r.comment,
                        r.status,
                        r.created_at,
                        r.reviewed_at,
                        r.phone_hmac IS NOT NULL AS has_phone,
                        c.id AS category_id,
                        c.code AS category_code,
                        c.name_vi AS category_name_vi
                    FROM reports r
                    LEFT JOIN scam_categories c ON r.category_id = c.id
                    WHERE r.status = %s
                    ORDER BY r.created_at DESC, r.id DESC
                    """,
                    (status_filter,),
                )
            else:
                cur.execute(
                    """
                    SELECT
                        r.id,
                        r.masked_text,
                        r.comment,
                        r.status,
                        r.created_at,
                        r.reviewed_at,
                        r.phone_hmac IS NOT NULL AS has_phone,
                        c.id AS category_id,
                        c.code AS category_code,
                        c.name_vi AS category_name_vi
                    FROM reports r
                    LEFT JOIN scam_categories c ON r.category_id = c.id
                    ORDER BY
                        CASE WHEN r.status = 'pending' THEN 0 ELSE 1 END ASC,
                        r.created_at DESC,
                        r.id DESC
                    """
                )
            rows = cur.fetchall()
            return [
                {
                    "id": row[0],
                    "masked_text": row[1],
                    "comment": row[2],
                    "status": row[3],
                    "created_at": row[4].isoformat() if row[4] else None,
                    "reviewed_at": row[5].isoformat() if row[5] else None,
                    "has_phone": bool(row[6]),
                    "category_id": row[7],
                    "category_code": row[8],
                    "category_name_vi": row[9],
                }
                for row in rows
            ]
    finally:
        conn.close()


def get_admin_stats() -> dict:
    """Return total checks count and report counts grouped by status."""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM checks")
            total_checks = int(cur.fetchone()[0])

            cur.execute("SELECT status, COUNT(*) FROM reports GROUP BY status")
            counts = {"pending": 0, "approved": 0, "rejected": 0}
            for status_val, cnt in cur.fetchall():
                if status_val in counts:
                    counts[status_val] = int(cnt)
            counts["total"] = counts["pending"] + counts["approved"] + counts["rejected"]
            return {
                "total_checks": total_checks,
                "reports": counts,
            }
    finally:
        conn.close()


def create_category(code: str, name_vi: str) -> dict | None:
    """Insert a new scam category with next SMALLINT id; return None if code already exists."""
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT 1 FROM scam_categories WHERE LOWER(code) = LOWER(%s)",
                    (code,),
                )
                if cur.fetchone() is not None:
                    return None
                cur.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM scam_categories")
                next_id = int(cur.fetchone()[0])
                cur.execute(
                    """
                    INSERT INTO scam_categories (id, code, name_vi)
                    VALUES (%s, %s, %s)
                    RETURNING id, code, name_vi
                    """,
                    (next_id, code, name_vi),
                )
                row = cur.fetchone()
                return {"id": row[0], "code": row[1], "name_vi": row[2]}
    finally:
        conn.close()


def update_category_name(cat_id: int, name_vi: str) -> dict | None:
    """Update Vietnamese display name (name_vi) of an existing scam category."""
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE scam_categories
                    SET name_vi = %s
                    WHERE id = %s
                    RETURNING id, code, name_vi
                    """,
                    (name_vi, cat_id),
                )
                row = cur.fetchone()
                if row is None:
                    return None
                return {"id": row[0], "code": row[1], "name_vi": row[2]}
    finally:
        conn.close()


def review_report(report_id: int, new_status: str) -> dict | None:
    """Update a report's status ('approved' or 'rejected') and set reviewed_at = NOW()."""
    if new_status not in ("approved", "rejected"):
        raise ValueError("new_status must be 'approved' or 'rejected'")
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE reports
                    SET status = %s, reviewed_at = NOW()
                    WHERE id = %s
                    RETURNING id, status, reviewed_at
                    """,
                    (new_status, report_id),
                )
                row = cur.fetchone()
                if row is None:
                    return None
                return {
                    "report_id": row[0],
                    "status": row[1],
                    "reviewed_at": row[2].isoformat() if row[2] else None,
                }
    finally:
        conn.close()


def lookup_approved_phone(phone_hmac: str) -> dict:
    """Count approved reports matching phone_hmac and list their scam categories."""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    c.id,
                    c.code,
                    c.name_vi,
                    COUNT(r.id) AS cnt
                FROM reports r
                LEFT JOIN scam_categories c ON r.category_id = c.id
                WHERE r.phone_hmac = %s
                  AND r.status = 'approved'
                GROUP BY c.id, c.code, c.name_vi
                ORDER BY cnt DESC, c.id ASC
                """,
                (phone_hmac,),
            )
            rows = cur.fetchall()
            total = sum(int(row[3]) for row in rows)
            categories = [
                {
                    "id": row[0],
                    "code": row[1],
                    "name_vi": row[2],
                    "count": int(row[3]),
                }
                for row in rows
                if row[0] is not None
            ]
            return {
                "approved_count": total,
                "categories": categories,
            }
    finally:
        conn.close()
