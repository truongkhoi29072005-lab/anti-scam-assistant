"""PostgreSQL database connection, privacy masking, and parameterized query helpers."""

import os
import re
from dotenv import load_dotenv
import psycopg2

load_dotenv()

VN_PHONE_RE = re.compile(r"(?<!\d)(?:\+84|84|0)(?:[\s.\-]?\d){9,10}(?!\d)")


def mask_vietnamese_phones(text: str) -> str:
    """Replace Vietnamese phone numbers (0xxx, +84xxx, 84xxx with optional spaces/dots/dashes) with <PHONE>."""
    return VN_PHONE_RE.sub("<PHONE>", str(text))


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

    Never stores raw text; only stores SHA-256 text_hash of normalized message.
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


def create_report(
    text_hash: str,
    masked_text: str,
    category_id: int,
    comment: str | None,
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
                        category_id,
                        comment,
                        status
                    )
                    VALUES (%s, %s, %s, %s, 'pending')
                    RETURNING id, masked_text, status
                    """,
                    (text_hash, masked_text, category_id, comment),
                )
                row = cur.fetchone()
                return {
                    "report_id": row[0],
                    "masked_text": row[1],
                    "status": row[2],
                }
    finally:
        conn.close()
