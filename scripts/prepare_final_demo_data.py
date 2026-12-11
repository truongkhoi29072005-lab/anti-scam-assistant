"""CLI utility to seed, inspect, and clean up realistic final-defense demo data
in PostgreSQL for Anti-Scam Assistant (Week 13).

Usage:
    python -X utf8 scripts/prepare_final_demo_data.py --seed
    python -X utf8 scripts/prepare_final_demo_data.py --status
    python -X utf8 scripts/prepare_final_demo_data.py --cleanup

All seeded records are tagged with `[FINAL_DEMO]` at the end of the `comment`
column so `--cleanup` removes them cleanly without touching any other data.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from db.db import (  # noqa: E402
    create_report,
    find_active_report_by_hash,
    get_categories,
    get_conn,
    hash_phone_hmac,
    mask_vietnamese_phones,
    normalize_vn_phone,
    review_report,
)
from scripts.text_normalize import norm  # noqa: E402

DEMO_TAG = "[FINAL_DEMO]"

DEMO_RECORDS = [
    {
        "phone": "0938 412 679",
        "category_code": "Banking Scam",
        "target_status": "approved",
        "raw_message": (
            "[Vietcombank] Tai khoan cua Quy khach phat sinh giao dich "
            "14.850.000 VND luc 20:15. Lien he khan cap 0938 412 679 hoac "
            "truy cap vcb-hotro-baomat.top de huy giao dich."
        ),
        "comment": (
            "Tin nhan gia mao ngan hang Vietcombank yeu cau goi so di dong "
            f"ca nhan va bam link la de huy giao dich. {DEMO_TAG}"
        ),
    },
    {
        "phone": "0869 524 318",
        "category_code": "Authority Scam",
        "target_status": "approved",
        "raw_message": (
            "Thong bao tu Cong an phuong: Ho so dinh danh VNeID muc 2 cua "
            "cong dan chua dong bo, de nghi goi can bo tiep nhan 0869 524 318 "
            "trong ngay hom nay."
        ),
        "comment": (
            "Tin nhan gia danh Cong an phuong yeu cau goi so dien thoai ca "
            f"nhan de dong bo VNeID muc 2. {DEMO_TAG}"
        ),
    },
    {
        "phone": "0974 815 293",
        "category_code": "Banking Scam",
        "target_status": "pending",
        "raw_message": (
            "[BIDV] Tai khoan tam ngung giao dich do chua cap nhat sinh trac "
            "hoc. Lien he tong dai vien 0974 815 293 hoac truy cap "
            "bidv-xacthuc-online.top."
        ),
        "comment": (
            "Tin nhan gia mao ngan hang BIDV yeu cau cap nhat sinh trac hoc "
            f"qua link la va so di dong ca nhan. {DEMO_TAG}"
        ),
    },
    {
        "phone": "0916 703 482",
        "category_code": "Job Scam",
        "target_status": "pending",
        "raw_message": (
            "Tuyen cong tac vien xu ly don hang online tai nha, hoa hong "
            "20-30% moi don, thanh toan trong ngay. Lien he Zalo quan ly "
            "0916 703 482 de nhan viec."
        ),
        "comment": (
            "Tin nhan tuyen dung cong tac vien xu ly don hang online hua hen "
            f"hoa hong cao bat thuong. {DEMO_TAG}"
        ),
    },
]


def _category_code_to_id() -> dict[str, int]:
    return {c["code"]: int(c["id"]) for c in get_categories()}


def cmd_seed() -> int:
    cat_map = _category_code_to_id()
    inserted = 0
    skipped = 0

    print("=== Seeding Final Defense Demo Data ===")
    for idx, item in enumerate(DEMO_RECORDS, start=1):
        code = item["category_code"]
        if code not in cat_map:
            print(f"[ERROR] Category '{code}' not found in scam_categories.", file=sys.stderr)
            return 1

        normalized_text = norm(item["raw_message"])
        text_hash = hashlib.sha256(normalized_text.encode("utf-8")).hexdigest()
        masked_text = mask_vietnamese_phones(normalized_text)
        normalized_phone = normalize_vn_phone(item["phone"])
        if not normalized_phone:
            print(f"[ERROR] Invalid phone format in demo item #{idx}.", file=sys.stderr)
            return 1
        phone_hmac = hash_phone_hmac(normalized_phone)

        existing = find_active_report_by_hash(text_hash)
        if existing is not None:
            skipped += 1
            print(
                f"  [{idx}] SKIP (already exists) -> report_id={existing['id']}, "
                f"status={existing['status']}, category={code}"
            )
            continue

        created = create_report(
            text_hash=text_hash,
            masked_text=masked_text,
            category_id=cat_map[code],
            comment=item["comment"],
            phone_hmac=phone_hmac,
        )
        report_id = created["report_id"]
        final_status = created["status"]

        if item["target_status"] == "approved":
            reviewed = review_report(report_id, "approved")
            if reviewed:
                final_status = reviewed["status"]

        inserted += 1
        print(
            f"  [{idx}] INSERTED -> report_id={report_id}, status={final_status}, "
            f"category={code}, masked_has_token={'<PHONE>' in masked_text}"
        )

    print(f"Done: inserted={inserted}, skipped={skipped}.")
    return 0


def cmd_status() -> int:
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    r.id,
                    r.status,
                    c.code,
                    LEFT(r.masked_text, 78) AS preview,
                    r.phone_hmac IS NOT NULL AS has_phone_hmac,
                    r.reviewed_at IS NOT NULL AS has_reviewed_at
                FROM reports r
                LEFT JOIN scam_categories c ON r.category_id = c.id
                WHERE r.comment LIKE %s
                ORDER BY r.id ASC
                """,
                (f"%{DEMO_TAG}",),
            )
            rows = cur.fetchall()
    finally:
        conn.close()

    approved_cnt = sum(1 for r in rows if r[1] == "approved")
    pending_cnt = sum(1 for r in rows if r[1] == "pending")
    other_cnt = len(rows) - approved_cnt - pending_cnt

    print("=== Final Defense Demo Data Status ===")
    print(f"Total [FINAL_DEMO] records: {len(rows)} (approved={approved_cnt}, pending={pending_cnt}, other={other_cnt})")
    if not rows:
        print("  (No [FINAL_DEMO] records currently in reports table.)")
        return 0

    for rid, status, code, preview, has_hmac, has_rev in rows:
        print(
            f"  - id={rid} | status={status:<8} | category={code:<14} | "
            f"phone_hmac={has_hmac} | reviewed={has_rev} | text='{preview}...'"
        )
    return 0


def cmd_cleanup() -> int:
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM reports WHERE comment LIKE %s RETURNING id, status",
                    (f"%{DEMO_TAG}",),
                )
                deleted = cur.fetchall()
    finally:
        conn.close()

    print("=== Cleaning Up Final Defense Demo Data ===")
    print(f"Deleted {len(deleted)} [FINAL_DEMO] record(s) from reports table.")
    for rid, status in deleted:
        print(f"  - Removed report_id={rid} (was status={status})")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Seed, inspect, or clean up [FINAL_DEMO] records in Anti-Scam Assistant PostgreSQL DB."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--seed", action="store_true", help="Insert 4 realistic [FINAL_DEMO] reports (2 approved, 2 pending).")
    group.add_argument("--status", action="store_true", help="Show current [FINAL_DEMO] records in reports table.")
    group.add_argument("--cleanup", action="store_true", help="Delete all [FINAL_DEMO] records from reports table.")
    args = parser.parse_args()

    if args.seed:
        return cmd_seed()
    if args.status:
        return cmd_status()
    return cmd_cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
