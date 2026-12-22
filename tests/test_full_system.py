"""Full-system automated functional & security test suite (TC-01 through TC-24).

Runs against Flask app.test_client() and cleans up all temporary DB records
(checks, reports, admins, test categories) created during the test run so no dummy rows remain.
"""

import hashlib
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

from app import app, reset_rate_limits  # noqa: E402
from db.db import get_conn, hash_text_hmac, upsert_admin  # noqa: E402
from scripts.text_normalize import norm  # noqa: E402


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

    app.config["TESTING"] = True
    app.config["FORCE_RATE_LIMIT"] = False
    reset_rate_limits()

    max_check_id_before = get_max_check_id()
    test_phone = "0901234567"
    test_admin_email = "__test_full_system_admin__@example.local"
    test_admin_pw = secrets.token_urlsafe(16)
    created_report_id = None
    created_admin_id = None
    created_category_id = None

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

        # TC-06: POST /report valid with VN phone -> HTTP 201, pending, <PHONE> masked, keyed HMAC-SHA256 text_hash
        rep_msg = f"MB Bank thông báo khóa tài khoản, gọi ngay {test_phone} để xác minh"
        r6 = client.post("/report", json={"message": rep_msg, "category_id": 1, "comment": "auto test tc-06"})
        d6 = r6.get_json() or {}
        stored_text_hash = None
        if r6.status_code == 201:
            created_report_id = d6.get("report_id")
            conn_chk = get_conn()
            try:
                with conn_chk.cursor() as cur_chk:
                    cur_chk.execute("SELECT text_hash FROM reports WHERE id = %s", (created_report_id,))
                    row_chk = cur_chk.fetchone()
                    stored_text_hash = row_chk[0] if row_chk else None
            finally:
                conn_chk.close()
        expected_hmac_hash = hash_text_hmac(norm(rep_msg))
        unkeyed_sha256_hash = hashlib.sha256(norm(rep_msg).encode("utf-8")).hexdigest()
        ok6 = (
            r6.status_code == 201
            and d6.get("status") == "pending"
            and test_phone not in str(d6.get("masked_text", ""))
            and "<PHONE>" in str(d6.get("masked_text", ""))
            and stored_text_hash == expected_hmac_hash
            and stored_text_hash != unkeyed_sha256_hash
        )
        record(
            "TC-06",
            "Gửi báo cáo hợp lệ có SĐT VN & text_hash HMAC-SHA256 (POST /report)",
            ok6,
            f"HTTP {r6.status_code}, status={d6.get('status')}, masked_text={d6.get('masked_text')!r}, "
            f"keyed_hmac_ok={stored_text_hash == expected_hmac_hash and stored_text_hash != unkeyed_sha256_hash}",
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

        # TC-10: Admin login with hashed password & approve report (with X-CSRF-Token) -> status=approved, reviewed_at set
        adm = upsert_admin(test_admin_email, generate_password_hash(test_admin_pw), "admin")
        created_admin_id = adm["id"]
        r10_login = client.post("/admin/login", json={"email": test_admin_email, "password": test_admin_pw})
        d10_login = r10_login.get_json() or {}
        admin_csrf_token = d10_login.get("csrf_token") or ""
        csrf_headers = {"X-CSRF-Token": admin_csrf_token}
        r10_rev = client.post(
            f"/api/admin/reports/{created_report_id}/review",
            json={"action": "approve"},
            headers=csrf_headers,
        )
        d10 = r10_rev.get_json() or {}
        ok10 = (
            r10_login.status_code == 200
            and bool(admin_csrf_token)
            and r10_rev.status_code == 200
            and d10.get("status") == "approved"
            and bool(d10.get("reviewed_at"))
        )
        record(
            "TC-10",
            "Admin đăng nhập (password hash + CSRF token) và duyệt báo cáo",
            ok10,
            f"login=HTTP {r10_login.status_code} (csrf_issued={bool(admin_csrf_token)}), "
            f"review=HTTP {r10_rev.status_code}, status={d10.get('status')}, reviewed_at={d10.get('reviewed_at')}",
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

        # TC-13: Duplicate report (same normalized text_hash, already approved/pending) -> HTTP 409
        r13 = client.post("/report", json={"message": f"  {rep_msg}  ", "category_id": 1})
        d13 = r13.get_json() or {}
        ok13 = r13.status_code == 409 and "đã được báo cáo" in str(d13.get("error", "")).lower()
        record(
            "TC-13",
            "Chống báo cáo trùng text_hash (HTTP 409)",
            ok13,
            f"HTTP {r13.status_code}, error={d13.get('error')!r}, existing_status={d13.get('existing_status')}",
        )

        # TC-14: Admin stats + status filter + create/update category (authenticated)
        r14_stats = client.get("/api/admin/stats")
        d14_stats = r14_stats.get_json() or {}
        r14_flt = client.get("/api/admin/reports?status=approved")
        d14_flt = r14_flt.get_json() or {}
        flt_reports = d14_flt.get("reports") or []
        all_approved = all(x.get("status") == "approved" for x in flt_reports) and any(
            x.get("id") == created_report_id for x in flt_reports
        )

        r14_add = client.post(
            "/api/admin/categories",
            json={"code": "__Temp Test Cat__", "name_vi": "Nhóm thử nghiệm tạm"},
            headers=csrf_headers,
        )
        d14_add = r14_add.get_json() or {}
        if r14_add.status_code == 201 and d14_add.get("category"):
            created_category_id = d14_add["category"]["id"]

        r14_dup = client.post(
            "/api/admin/categories",
            json={"code": "__Temp Test Cat__", "name_vi": "Trùng mã"},
            headers=csrf_headers,
        )

        r14_upd = None
        d14_upd = {}
        if created_category_id is not None:
            r14_upd = client.put(
                f"/api/admin/categories/{created_category_id}",
                json={"name_vi": "Nhóm thử nghiệm đã sửa"},
                headers=csrf_headers,
            )
            d14_upd = r14_upd.get_json() or {}

        ok14 = (
            r14_stats.status_code == 200
            and "total_checks" in d14_stats
            and "reports" in d14_stats
            and r14_flt.status_code == 200
            and all_approved
            and r14_add.status_code == 201
            and r14_dup.status_code == 409
            and r14_upd is not None
            and r14_upd.status_code == 200
            and (d14_upd.get("category") or {}).get("name_vi") == "Nhóm thử nghiệm đã sửa"
        )
        record(
            "TC-14",
            "Admin stats, lọc trạng thái & thêm/sửa nhóm lừa đảo",
            ok14,
            f"stats=HTTP {r14_stats.status_code} (checks={d14_stats.get('total_checks')}, "
            f"approved={((d14_stats.get('reports') or {}).get('approved'))}), "
            f"filter_approved=HTTP {r14_flt.status_code} (all_approved={all_approved}), "
            f"cat_add=HTTP {r14_add.status_code}, cat_dup=HTTP {r14_dup.status_code}, "
            f"cat_upd=HTTP {r14_upd.status_code if r14_upd else None}",
        )

        # TC-15: Rate limiting exceeded on POST /report (>10 req/min) -> HTTP 429
        reset_rate_limits()
        app.config["FORCE_RATE_LIMIT"] = True
        try:
            statuses_rl = []
            # Send 11 lightweight invalid-payload requests (each still counted by rate limiter; 0 DB writes!)
            for _ in range(11):
                rr = client.post("/report", json={"message": "   ", "category_id": 1})
                statuses_rl.append(rr.status_code)
            r15_last = rr
            d15_last = r15_last.get_json() or {}
            ok15 = statuses_rl[:10] == [400] * 10 and statuses_rl[10] == 429
            record(
                "TC-15",
                "Rate limiting theo IP vượt ngưỡng 10 req/phút (HTTP 429)",
                ok15,
                f"first_10={statuses_rl[:10][0]}x10, 11th=HTTP {statuses_rl[10]} ({d15_last.get('error')!r})",
            )
        finally:
            app.config["FORCE_RATE_LIMIT"] = False
            reset_rate_limits()

        # TC-16: Unimplemented routes POST /scan-url and POST /scan-file -> HTTP 501
        r16_url = client.post("/scan-url", json={"url": "https://example.com"})
        r16_file = client.post("/scan-file", json={})
        d16_url = r16_url.get_json() or {}
        d16_file = r16_file.get_json() or {}
        ok16 = (
            r16_url.status_code == 501
            and d16_url.get("status") == "NOT_IMPLEMENTED"
            and r16_file.status_code == 501
            and d16_file.get("status") == "NOT_IMPLEMENTED"
        )
        record(
            "TC-16",
            "Route chưa triển khai /scan-url và /scan-file trả HTTP 501",
            ok16,
            f"scan-url=HTTP {r16_url.status_code} ({d16_url.get('status')}); "
            f"scan-file=HTTP {r16_file.status_code} ({d16_file.get('status')})",
        )

        # TC-17: Tin giả danh Bộ Công an / VNeID -> DANGER, category=Authority Scam, có scam_tactics
        r17 = client.post(
            "/analyze-content",
            json={
                "message": (
                    "Thông báo từ Bộ Công an: thuê bao của bạn liên quan đến vụ án rửa tiền, "
                    "yêu cầu cập nhật định danh VNeID ngay nếu không sẽ bị khởi tố."
                )
            },
        )
        d17 = r17.get_json() or {}
        tactics17 = d17.get("scam_tactics")
        ok17 = (
            r17.status_code == 200
            and d17.get("status") == "DANGER"
            and d17.get("safe") is False
            and d17.get("category") == "Authority Scam"
            and isinstance(tactics17, list)
            and len(tactics17) > 0
        )
        record(
            "TC-17",
            "Tin giả danh Bộ Công an / VNeID (Authority Scam + scam_tactics)",
            ok17,
            f"HTTP {r17.status_code}, status={d17.get('status')}, category={d17.get('category')}, "
            f"risk_score={d17.get('risk_score')}, scam_tactics={tactics17}",
        )

        # TC-18: Tin chứa tên miền giả mạo không kèm http:// (vietcombank.vn-ms.top) -> DANGER, suspicious_domains
        r18 = client.post(
            "/analyze-content",
            json={
                "message": (
                    "Tài khoản của bạn đăng nhập trên thiết bị lạ, vui lòng vào "
                    "vietcombank.vn-ms.top để đổi mật khẩu tránh mất tài sản."
                )
            },
        )
        d18 = r18.get_json() or {}
        domains18 = d18.get("suspicious_domains")
        ok18 = (
            r18.status_code == 200
            and d18.get("status") == "DANGER"
            and d18.get("safe") is False
            and isinstance(domains18, list)
            and "vietcombank.vn-ms.top" in domains18
        )
        record(
            "TC-18",
            "Tên miền giả mạo không có http:// (vietcombank.vn-ms.top)",
            ok18,
            f"HTTP {r18.status_code}, status={d18.get('status')}, category={d18.get('category')}, "
            f"suspicious_domains={domains18}",
        )

        # TC-19: Tin OTP ngân hàng thật có khuyến cáo 'Không gửi OTP cho ai' (không link lạ) -> SAFE
        r19 = client.post(
            "/analyze-content",
            json={
                "message": (
                    "QK dang GD tren ApplePay. Ma xac thuc OTP la 482910 hieu luc 2 phut. "
                    "Khong gui OTP cho ai ke ca Ngan hang."
                )
            },
        )
        d19 = r19.get_json() or {}
        ok19 = (
            r19.status_code == 200
            and d19.get("status") == "SAFE"
            and d19.get("safe") is True
            and d19.get("category") == "Normal Message"
            and d19.get("suspicious_domains") == []
        )
        record(
            "TC-19",
            "Tin OTP ngân hàng thật có khuyến cáo 'Không gửi OTP cho ai' -> SAFE",
            ok19,
            f"HTTP {r19.status_code}, status={d19.get('status')}, safe={d19.get('safe')}, "
            f"risk_score={d19.get('risk_score')}, category={d19.get('category')}",
        )

        # TC-20: Biến thể lách luật — tin lừa đảo viết không dấu hoàn toàn -> DANGER (Banking Scam)
        r20 = client.post(
            "/analyze-content",
            json={
                "message": (
                    "Thong bao ngan hang tai khoan cua ban bi khoa tam thoi, "
                    "vui long nhap ma OTP de mo lai ngay trong 2 gio."
                )
            },
        )
        d20 = r20.get_json() or {}
        ok20 = (
            r20.status_code == 200
            and d20.get("status") == "DANGER"
            and d20.get("safe") is False
            and d20.get("category") == "Banking Scam"
        )
        record(
            "TC-20",
            "Lách luật viết không dấu hoàn toàn (Banking Scam)",
            ok20,
            f"HTTP {r20.status_code}, status={d20.get('status')}, category={d20.get('category')}, "
            f"risk_score={d20.get('risk_score')}",
        )

        # TC-21: Biến thể lách luật — chèn ký tự tách rời (O.T.P, o-t-p, v_c_b, n g a n   h a n g)
        r21 = client.post(
            "/analyze-content",
            json={
                "message": (
                    "Thong bao tu n g a n   h a n g v_c_b: tai khoan bi kh0a, "
                    "nhap O.T.P hoac o-t-p ngay de tranh mat tai san."
                )
            },
        )
        d21 = r21.get_json() or {}
        ok21 = (
            r21.status_code == 200
            and d21.get("status") == "DANGER"
            and d21.get("safe") is False
            and d21.get("category") == "Banking Scam"
        )
        record(
            "TC-21",
            "Lách luật chèn ký tự tách rời (O.T.P, v_c_b, n g a n   h a n g)",
            ok21,
            f"HTTP {r21.status_code}, status={d21.get('status')}, category={d21.get('category')}, "
            f"risk_score={d21.get('risk_score')}",
        )

        # TC-22: Biến thể tên miền không http:// ([.]) + giả danh tách chữ -> DANGER (Authority Scam)
        r22 = client.post(
            "/analyze-content",
            json={
                "message": (
                    "Thong bao tu b o   c o n g   a n: cap nhat v.n.e.i.d tai "
                    "vneid-xacminh[.]xyz neu khong se bi khoi to."
                )
            },
        )
        d22 = r22.get_json() or {}
        domains22 = d22.get("suspicious_domains")
        ok22 = (
            r22.status_code == 200
            and d22.get("status") == "DANGER"
            and d22.get("safe") is False
            and d22.get("category") == "Authority Scam"
            and isinstance(domains22, list)
            and "vneid-xacminh.xyz" in domains22
        )
        record(
            "TC-22",
            "Tên miền biến thể không http:// (vneid-xacminh[.]xyz) + tách chữ",
            ok22,
            f"HTTP {r22.status_code}, status={d22.get('status')}, category={d22.get('category')}, "
            f"suspicious_domains={domains22}",
        )

        # TC-23: Tin cảnh báo an toàn chính thống (không link lừa đảo, không yêu cầu chuyển tiền/OTP) -> SAFE
        r23 = client.post(
            "/analyze-content",
            json={
                "message": (
                    "[TB] Cong an TP.HCM khuyen cao nguoi dan canh giac phong chong lua dao, "
                    "tuyet doi khong bam link la, khong cung cap OTP hay chuyen tien cho nguoi la."
                )
            },
        )
        d23 = r23.get_json() or {}
        ok23 = (
            r23.status_code == 200
            and d23.get("status") == "SAFE"
            and d23.get("safe") is True
            and d23.get("category") == "Normal Message"
            and d23.get("suspicious_domains") == []
        )
        record(
            "TC-23",
            "Tin khuyến cáo an toàn chính thống (không link lạ/không đòi OTP) -> SAFE",
            ok23,
            f"HTTP {r23.status_code}, status={d23.get('status')}, safe={d23.get('safe')}, "
            f"risk_score={d23.get('risk_score')}, category={d23.get('category')}",
        )

        # TC-24: CSRF protection on state-changing admin routes (missing/invalid X-CSRF-Token -> HTTP 403)
        r24_csrf_get = client.get("/api/admin/csrf")
        d24_csrf_get = r24_csrf_get.get_json() or {}
        r24_missing = client.post(
            f"/api/admin/reports/{created_report_id}/review",
            json={"action": "approve"},
        )
        r24_invalid = client.post(
            f"/api/admin/reports/{created_report_id}/review",
            json={"action": "approve"},
            headers={"X-CSRF-Token": "invalid-csrf-token-value"},
        )
        r24_logout_missing = client.post("/admin/logout")
        r24_logout_ok = client.post("/admin/logout", headers=csrf_headers)
        ok24 = (
            r24_csrf_get.status_code == 200
            and d24_csrf_get.get("csrf_token") == admin_csrf_token
            and r24_missing.status_code == 403
            and r24_invalid.status_code == 403
            and r24_logout_missing.status_code == 403
            and r24_logout_ok.status_code == 200
        )
        record(
            "TC-24",
            "Bảo vệ CSRF trên route quản trị (thiếu/sai X-CSRF-Token -> HTTP 403)",
            ok24,
            f"csrf_ep=HTTP {r24_csrf_get.status_code}, missing=HTTP {r24_missing.status_code}, "
            f"invalid=HTTP {r24_invalid.status_code}, logout_no_csrf=HTTP {r24_logout_missing.status_code}, "
            f"logout_ok=HTTP {r24_logout_ok.status_code}",
        )

    finally:
        # Clean up ALL test records inserted into checks, reports, admins, scam_categories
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
                    if created_category_id is not None:
                        cur.execute("DELETE FROM scam_categories WHERE id = %s", (created_category_id,))
            print(
                f"[CLEANUP] Deleted {deleted_checks} test check(s), "
                f"report_id={created_report_id}, admin_id={created_admin_id}, category_id={created_category_id}."
            )
        finally:
            conn.close()

    # Print summary table
    print("\n=== FULL SYSTEM TEST RESULTS (TC-01 .. TC-24) ===")
    passed_cnt = sum(1 for r in results if r[2] == "Đạt")
    for tc_id, desc, status, detail in results:
        print(f"{tc_id} | {status:9s} | {desc} | {detail}")
    print(f"\nSUMMARY: {passed_cnt}/{len(results)} Đạt, {len(results) - passed_cnt}/{len(results)} Không đạt")

    if passed_cnt != len(results):
        sys.exit(1)


if __name__ == "__main__":
    main()
