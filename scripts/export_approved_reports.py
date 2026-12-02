"""Export approved scam reports from PostgreSQL to a UTF-8-SIG CSV file.

Only exports sanitized/approved columns (id, masked_text, code, name_vi, note, created_at, reviewed_at).
Never exports raw phone numbers, phone_hmac, or any secret keys.
"""

import argparse
import csv
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from db.db import get_conn  # noqa: E402


def export_approved_reports(out_path: str) -> int:
    """Query approved reports joined with scam_categories and write to UTF-8-SIG CSV."""
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    r.id,
                    r.masked_text,
                    c.code,
                    c.name_vi,
                    r.comment AS note,
                    r.created_at,
                    r.reviewed_at
                FROM reports r
                LEFT JOIN scam_categories c ON r.category_id = c.id
                WHERE r.status = 'approved'
                ORDER BY r.reviewed_at DESC NULLS LAST, r.id DESC
                """
            )
            rows = cur.fetchall()
    finally:
        conn.close()

    parent_dir = os.path.dirname(os.path.abspath(out_path))
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)

    fieldnames = [
        "id",
        "masked_text",
        "code",
        "name_vi",
        "note",
        "created_at",
        "reviewed_at",
    ]
    with open(out_path, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                "id": row[0],
                "masked_text": row[1] or "",
                "code": row[2] or "",
                "name_vi": row[3] or "",
                "note": row[4] or "",
                "created_at": row[5].isoformat() if row[5] else "",
                "reviewed_at": row[6].isoformat() if row[6] else "",
            })

    return len(rows)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="Xuất các báo cáo lừa đảo đã duyệt (status='approved') ra file CSV UTF-8-SIG."
    )
    parser.add_argument(
        "--out",
        default=os.path.join("exports", "approved_reports.csv"),
        help="Đường dẫn file CSV đầu ra (mặc định: exports/approved_reports.csv)",
    )
    args = parser.parse_args()

    out_path = args.out
    if not os.path.isabs(out_path):
        out_path = os.path.join(BASE_DIR, out_path)

    count = export_approved_reports(out_path)
    print(f"Đã xuất {count} báo cáo đã duyệt ra: {out_path}")


if __name__ == "__main__":
    main()
