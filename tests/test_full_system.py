"""Full-system automated functional & security test suite (TC-01 through TC-12).

Runs against Flask app.test_client() and cleans up all temporary DB records
(checks, reports, admins) created during the test run so no dummy rows remain.
"""

import os
import secrets
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(PROJECT_ROOT)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

# Use ephemeral in-memory keys ONLY if not yet configured in environment (never touch .env)
if not os.environ.get("FLASK_SECRET_KEY"):
    os.environ["FLASK_SECRET_KEY"] = secrets.token_hex(32)
if not os.environ.get("PHONE_HMAC_SECRET"):
    os.environ["PHONE_HMAC_SECRET"] = secrets.token_hex(32)

from werkzeug.security import generate_password_hash  # noqa: E402

from app import app  # noqa: E402
from db.db import get_conn, upsert_admin  # noqa: E402


def get_max_check_id() -> int:
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COALESCE(MAX(id), 0) FROM checks")
            return int(cur.fetchone()[0])
    finally:
        conn.close()


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")

    max_check_id_before = get_max_check_id()
    test_phone = "0901234567"
    test_admin_email = "__test_full_system_admin__@example.local"
    test_admin_pw = secrets.token_urlsafe(16)
    created_report_id = None
    created_admin_id = None

    results = []

    def record(tc_id: str, desc: str, passed: bool, detail: str) -> None:
        results.append((tc_id, desc, "Đạt" if passed else "Không đạt", detail))

    try:
        client = app.test_client()

        # TC-01..TC-05: Feature 1 (/analyze-content)
        f1_cases = [
            ("TC-01", "Tin bình thường ngắn (TEST_A)", "Bạn sống ở số nào?", False),
            ("TC-02", "Tin bình thường hằng ngày (TEST_B)", "Mai đi học lúc 7 giờ nhé", False),
            ("TC-03", "Lừa đảo trúng thưởng (TEST_B)", "Trúng thưởng iPhone click ngay", True),
            ("TC-04", "Lừa đảo ngân hàng giả (TEST_B)", "MB Bank tài khoản của bạn bị khóa nhập OTP để mở lại", True),
            ("TC-05", "Lừa đảo giao hàng giả (TEST_B)", "Đơn hàng của bạn chưa thanh toán phí ship", True),
        ]
        for tc_id, desc, msg, expect_scam in f1_cases:
            resp = client.post("/analyze-content", json={"message": msg})
            data = resp.get_json() or {}
            actual_scam = (data.get("safe") is False)
            ok = resp.status_code == 200 and actual_scam == expect_scam
            detail = (
                f"HTTP {resp.status_code}, status={data.get('status')}, safe={data.get('safe')}, "
                f"risk_score={data.get('risk_score')}, category={data.get('category')}"
            )
            record(tc_id, desc, ok, detail)

        # TC-06: POST /report valid with VN phone -> HTTP 201, pending, <PHONE> masked
        rep_msg = f"MB Bank thông báo khóa tài khoản, gọi ngay {test_phone} để xác minh"
        r6 = client.post("/report", json={"message": rep_msg, "category_id": 1, "comment": "auto test tc-06"})
        d6 = r6.get_json() or {}
        if r6.status_code == 201:
            created_report_id = d6.get("report_id")
        ok6 = (
            r6.status_code == 201
            and d6.get("status") == "pending"
            and test_phone not in str(d6.get("masked_text", ""))
            and "<PHONE>" in str(d6.get("masked_text", ""))
        )
        record(
            "TC-06",
            "Gửi báo cáo hợp lệ có SĐT VN (POST /report)",
            ok6,
            f"HTTP {r6.status_code}, status={d6.get('status')}, masked_text={d6.get('masked_text')!r}",
        )

        # TC-07: POST /report empty message or invalid category_id -> HTTP 400
        r7a = client.post("/report", json={"message": "   ", "category_id": 1})
        r7b = client.post("/report", json={"message": "Tin nhắn hợp lệ có đủ 5 ký tự", "category_id": 999})
        ok7 = r7a.status_code == 400 and r7b.status_code == 400
        record(
            "TC-07",
            "Báo cáo rỗng hoặc sai category_id (Input Validation)",
            ok7,
            f"empty->HTTP {r7a.status_code} ({(r7a.get_json() or {}).get('error')}); "
            f"bad_cat->HTTP {r7b.status_code} ({(r7b.get_json() or {}).get('error')})",
        )

        # TC-08: POST /lookup-phone while report is pending -> approved_count == 0
        r8 = client.post("/lookup-phone", json={"phone": "+84 901.234.567"})
        d8 = r8.get_json() or {}
        ok8 = r8.status_code == 200 and d8.get("approved_count") == 0
        record(
            "TC-08",
            "Tra cứu SĐT khi báo cáo còn pending",
            ok8,
            f"HTTP {r8.status_code}, approved_count={d8.get('approved_count')}, categories={d8.get('categories')}",
        )

        # TC-09: GET /api/admin/reports without login -> HTTP 401
        r9 = client.get("/api/admin/reports")
        ok9 = r9.status_code == 401
        record(
            "TC-09",
            "Truy cập /api/admin/reports khi chưa đăng nhập (Auth)",
            ok9,
            f"HTTP {r9.status_code}, error={(r9.get_json() or {}).get('error')}",
        )

        # TC-10: Admin login with hashed password & approve report -> status=approved, reviewed_at set
        adm = upsert_admin(test_admin_email, generate_password_hash(test_admin_pw), "admin")
        created_admin_id = adm["id"]
        r10_login = client.post("/admin/login", json={"email": test_admin_email, "password": test_admin_pw})
        r10_rev = client.post(
            f"/api/admin/reports/{created_report_id}/review",
            json={"action": "approve"},
        )
        d10 = r10_rev.get_json() or {}
        ok10 = (
            r10_login.status_code == 200
            and r10_rev.status_code == 200
            and d10.get("status") == "approved"
            and bool(d10.get("reviewed_at"))
        )
        record(
            "TC-10",
            "Admin đăng nhập (password hash) và duyệt báo cáo",
            ok10,
            f"login=HTTP {r10_login.status_code}, review=HTTP {r10_rev.status_code}, "
            f"status={d10.get('status')}, reviewed_at={d10.get('reviewed_at')}",
        )

        # TC-11: POST /lookup-phone after admin approval -> approved_count >= 1 + category
        r11 = client.post("/lookup-phone", json={"phone": test_phone})
        d11 = r11.get_json() or {}
        ok11 = (
            r11.status_code == 200
            and int(d11.get("approved_count", 0)) >= 1
            and len(d11.get("categories") or []) >= 1
        )
        record(
            "TC-11",
            "Tra cứu lại SĐT sau khi admin duyệt (approved)",
            ok11,
            f"HTTP {r11.status_code}, approved_count={d11.get('approved_count')}, "
            f"categories={[c.get('name_vi') for c in (d11.get('categories') or [])]}",
        )

        # TC-12: HTTP Security Headers & app.debug == False by default
        r12 = client.get("/")
        h_cto = r12.headers.get("X-Content-Type-Options")
        h_xfo = r12.headers.get("X-Frame-Options")
        h_ref = r12.headers.get("Referrer-Policy")
        cookie_httponly = bool(app.config.get("SESSION_COOKIE_HTTPONLY"))
        cookie_samesite = app.config.get("SESSION_COOKIE_SAMESITE")
        ok12 = (
            r12.status_code == 200
            and h_cto == "nosniff"
            and h_xfo == "DENY"
            and h_ref == "strict-origin-when-cross-origin"
            and app.debug is False
            and cookie_httponly is True
            and cookie_samesite == "Lax"
        )
        record(
            "TC-12",
            "HTTP Security Headers, Cookie flags & app.debug=False",
            ok12,
            f"X-Content-Type-Options={h_cto}, X-Frame-Options={h_xfo}, Referrer-Policy={h_ref}, "
            f"app.debug={app.debug}, HttpOnly={cookie_httponly}, SameSite={cookie_samesite}",
        )

    finally:
        # Clean up ALL test records inserted into checks, reports, admins
        conn = get_conn()
        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM checks WHERE id > %s", (max_check_id_before,))
                    deleted_checks = cur.rowcount
                    if created_report_id is not None:
                        cur.execute("DELETE FROM reports WHERE id = %s", (created_report_id,))
                    if created_admin_id is not None:
                        cur.execute("DELETE FROM admins WHERE id = %s", (created_admin_id,))
            print(
                f"[CLEANUP] Deleted {deleted_checks} test check(s), "
                f"report_id={created_report_id}, admin_id={created_admin_id}."
            )
        finally:
            conn.close()

    # Print summary table
    print("\n=== FULL SYSTEM TEST RESULTS (TC-01 .. TC-12) ===")
    passed_cnt = sum(1 for r in results if r[2] == "Đạt")
    for tc_id, desc, status, detail in results:
        print(f"{tc_id} | {status:9s} | {desc} | {detail}")
    print(f"\nSUMMARY: {passed_cnt}/{len(results)} Đạt, {len(results) - passed_cnt}/{len(results)} Không đạt")

    if passed_cnt != len(results):
        sys.exit(1)


if __name__ == "__main__":
    main()
