from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    session
)

from collections import defaultdict, deque
import hmac
import joblib
import logging
import os
import re
import secrets
import threading
import time

from dotenv import load_dotenv
from werkzeug.security import check_password_hash

from db.db import (
    category_exists,
    create_category,
    create_report,
    extract_first_vn_phone,
    find_active_report_by_hash,
    get_admin_by_email,
    get_admin_stats,
    get_categories,
    hash_phone_hmac,
    hash_text_hmac,
    list_reports_for_admin,
    log_check,
    lookup_approved_phone,
    mask_vietnamese_phones,
    normalize_vn_phone,
    review_report,
    update_category_name,
)
from scanner.message_scanner import scan_message
from scripts.text_normalize import norm

load_dotenv()


# ======================================
# INIT APP
# ======================================

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY")
app.debug = os.environ.get("FLASK_DEBUG", "false").strip().lower() in ("1", "true", "yes")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


# ======================================
# IN-MEMORY IP RATE LIMITER
# ======================================

_RATE_LIMIT_LOCK = threading.Lock()
_RATE_LIMIT_BUCKETS = defaultdict(deque)
RATE_LIMIT_WINDOW_SEC = 60.0
RATE_LIMIT_ANALYZE_PER_MIN = 30
RATE_LIMIT_REPORT_PER_MIN = 10


def reset_rate_limits() -> None:
    """Clear in-memory rate limit buckets (used in automated tests)."""
    with _RATE_LIMIT_LOCK:
        _RATE_LIMIT_BUCKETS.clear()


def _get_client_ip() -> str:
    forwarded = request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
    return forwarded or request.remote_addr or "unknown"


def _is_rate_limited(bucket_name: str, limit: int) -> bool:
    if app.config.get("TESTING") and not app.config.get("FORCE_RATE_LIMIT"):
        return False
    if app.config.get("RATE_LIMIT_ENABLED") is False:
        return False
    now = time.monotonic()
    key = (bucket_name, _get_client_ip())
    with _RATE_LIMIT_LOCK:
        q = _RATE_LIMIT_BUCKETS[key]
        cutoff = now - RATE_LIMIT_WINDOW_SEC
        while q and q[0] <= cutoff:
            q.popleft()
        if len(q) >= limit:
            return True
        q.append(now)
        return False


# ======================================
# LOAD MODEL
# ======================================

try:

    model = joblib.load(
        "model/model.pkl"
    )

    print(
        "✅ AI model loaded"
    )

except Exception as e:

    print(
        "❌ Model load failed:",
        e
    )

    model = None


# ======================================
# CLEAN TEXT
# ======================================

def clean_text(text):

    text = str(text).lower()

    text = re.sub(
        r"http\S+|www\S+",
        " URL ",
        text
    )

    text = re.sub(
        r"\d+",
        " NUMBER ",
        text
    )

    text = re.sub(
        r"[^\w\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ======================================
# HOME PAGE
# ======================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# ======================================
# WEB UI ANALYSIS
# ======================================

@app.route(
    "/analyze-content",
    methods=["POST"]
)
def analyze_content():

    if _is_rate_limited("analyze_content", RATE_LIMIT_ANALYZE_PER_MIN):
        return jsonify({
            "error": "Bạn gửi yêu cầu phân tích quá nhanh (tối đa 30 lượt/phút). Vui lòng thử lại sau ít phút."
        }), 429

    try:

        data = request.get_json()

        message = data.get(
            "message",
            ""
        )

        if not message.strip():

            return jsonify({

                "status":
                "SAFE",

                "safe":
                True,

                "risk_score":
                0,

                "category":
                "Empty Content",

                "confidence":
                "LOW",

                "recommendation":
                "Không có nội dung để phân tích.",

                "risk_level":
                "LOW",

                "risks": []
            })

        t0 = time.perf_counter()
        result = scan_message(message)
        latency_ms = (time.perf_counter() - t0) * 1000.0
        if "risks" not in result:
            result["risks"] = (
                []
                if result.get("safe")
                else [f"Phát hiện dấu hiệu đáng ngờ ({result.get('category', 'Unknown')})"]
            )

        try:
            text_hash = hash_text_hmac(norm(message))
            log_check(
                text_hash=text_hash,
                risk_level=result.get("risk_level"),
                category_code=result.get("matched_category") or result.get("category"),
                risk_score=result.get("risk_score"),
                latency_ms=latency_ms,
            )
        except Exception as db_err:
            app.logger.warning("DB logging failed in /analyze-content: %s", db_err)

        return jsonify(result)

    except Exception as e:

        print(
            "AI error:",
            e
        )

        return jsonify({

            "status":
            "ERROR",

            "safe":
            False,

            "risk_score":
            0,

            "category":
            "System Error",

            "confidence":
            "LOW",

            "recommendation":
            str(e),

            "risk_level":
            "LOW",

            "risks":
            [str(e)]
        })


# ======================================
# REPORT SCAM APIs (FEATURE 2)
# ======================================

@app.route("/categories", methods=["GET"])
def list_categories():
    try:
        categories = get_categories()
        return jsonify({"categories": categories}), 200
    except Exception as e:
        app.logger.error("Failed to fetch scam categories: %s", e)
        return jsonify({"error": "Không thể tải danh sách nhóm lừa đảo từ cơ sở dữ liệu."}), 500


@app.route("/report", methods=["POST"])
def submit_report():
    if _is_rate_limited("report", RATE_LIMIT_REPORT_PER_MIN):
        return jsonify({
            "error": "Bạn gửi báo cáo quá nhanh (tối đa 10 lượt/phút). Vui lòng thử lại sau ít phút."
        }), 429

    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Dữ liệu gửi lên phải ở định dạng JSON hợp lệ."}), 400

        raw_message = data.get("message")
        if not isinstance(raw_message, str) or not raw_message.strip():
            return jsonify({"error": "Vui lòng nhập nội dung tin nhắn cần báo cáo."}), 400

        stripped_message = raw_message.strip()
        if len(stripped_message) < 5:
            return jsonify({"error": "Nội dung tin nhắn phải có ít nhất 5 ký tự."}), 400
        if len(stripped_message) > 2000:
            return jsonify({"error": "Nội dung tin nhắn không được vượt quá 2000 ký tự."}), 400

        raw_category_id = data.get("category_id")
        if raw_category_id is None or isinstance(raw_category_id, bool):
            return jsonify({"error": "Vui lòng chọn nhóm lừa đảo hợp lệ."}), 400
        try:
            category_id = int(raw_category_id)
        except (ValueError, TypeError):
            return jsonify({"error": "Mã nhóm lừa đảo (category_id) phải là số nguyên."}), 400

        raw_comment = data.get("comment")
        if raw_comment is None:
            comment = None
        elif isinstance(raw_comment, str):
            comment = raw_comment.strip()
            if len(comment) > 500:
                return jsonify({"error": "Ghi chú không được vượt quá 500 ký tự."}), 400
            if not comment:
                comment = None
        else:
            return jsonify({"error": "Ghi chú (comment) phải là chuỗi văn bản."}), 400

        raw_phone = data.get("phone")
        normalized_phone = None
        if raw_phone is not None and str(raw_phone).strip():
            if not isinstance(raw_phone, str):
                return jsonify({"error": "Số điện thoại phải là chuỗi văn bản."}), 400
            normalized_phone = normalize_vn_phone(raw_phone)
            if not normalized_phone:
                return jsonify({
                    "error": "Số điện thoại Việt Nam không hợp lệ. Vui lòng nhập dạng 0xxxxxxxxx hoặc +84xxxxxxxxx."
                }), 400

        if not category_exists(category_id):
            return jsonify({"error": "Nhóm lừa đảo đã chọn không tồn tại."}), 400

        normalized_text = norm(stripped_message)
        text_hash = hash_text_hmac(normalized_text)

        existing = find_active_report_by_hash(text_hash)
        if existing is not None:
            return jsonify({
                "error": "Nội dung tin nhắn này đã được báo cáo trước đó và đang chờ duyệt/đã được xác nhận.",
                "existing_report_id": existing["id"],
                "existing_status": existing["status"],
            }), 409

        masked_text = mask_vietnamese_phones(normalized_text)

        if normalized_phone is None:
            normalized_phone = extract_first_vn_phone(normalized_text)

        phone_hmac = hash_phone_hmac(normalized_phone) if normalized_phone else None

        created = create_report(
            text_hash=text_hash,
            masked_text=masked_text,
            category_id=category_id,
            comment=comment,
            phone_hmac=phone_hmac,
        )

        return jsonify({
            "report_id": created["report_id"],
            "masked_text": created["masked_text"],
            "status": created["status"],
            "has_phone_hash": phone_hmac is not None,
            "message": "Đã gửi báo cáo thành công. Báo cáo đang ở trạng thái chờ duyệt (pending).",
        }), 201

    except Exception as e:
        app.logger.error("Report submission error: %s", e)
        return jsonify({"error": "Lỗi máy chủ khi lưu báo cáo. Vui lòng thử lại sau."}), 500


# ======================================
# PHONE LOOKUP API (FEATURE 3)
# ======================================

@app.route("/lookup-phone", methods=["POST"])
def lookup_phone():
    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Dữ liệu gửi lên phải ở định dạng JSON hợp lệ."}), 400

        raw_phone = data.get("phone")
        if not isinstance(raw_phone, str) or not raw_phone.strip():
            return jsonify({"error": "Vui lòng nhập số điện thoại cần tra cứu."}), 400

        normalized_phone = normalize_vn_phone(raw_phone)
        if not normalized_phone:
            return jsonify({
                "error": "Số điện thoại Việt Nam không hợp lệ. Vui lòng nhập dạng 0xxxxxxxxx hoặc +84xxxxxxxxx."
            }), 400

        phone_hmac = hash_phone_hmac(normalized_phone)
        result = lookup_approved_phone(phone_hmac)
        approved_count = result["approved_count"]
        categories = result["categories"]

        if approved_count > 0:
            cat_names = ", ".join(c["name_vi"] for c in categories) if categories else "Lừa đảo"
            warning = (
                f"Cảnh báo: Số điện thoại này đã có {approved_count} báo cáo lừa đảo được quản trị viên xác nhận "
                f"({cat_names}). Không chuyển tiền, không cung cấp OTP hoặc thông tin cá nhân."
            )
        else:
            warning = (
                "Chưa có báo cáo lừa đảo nào được duyệt cho số điện thoại này. "
                "Tuy nhiên bạn vẫn nên cảnh giác nếu nhận được yêu cầu chuyển tiền hoặc cung cấp mã OTP."
            )

        return jsonify({
            "approved_count": approved_count,
            "categories": categories,
            "warning": warning,
        }), 200

    except Exception as e:
        app.logger.error("Phone lookup error: %s", e)
        return jsonify({"error": "Lỗi máy chủ khi tra cứu số điện thoại."}), 500


# ======================================
# ADMIN AUTH & REVIEW APIs (FEATURE 3)
# ======================================

def _is_admin_logged_in() -> bool:
    return session.get("admin_id") is not None


def _get_or_create_csrf_token() -> str:
    token = session.get("csrf_token")
    if not isinstance(token, str) or not token:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


def _verify_csrf_token() -> bool:
    expected = session.get("csrf_token")
    provided = request.headers.get("X-CSRF-Token", "")
    if (
        not isinstance(expected, str)
        or not expected
        or not isinstance(provided, str)
        or not provided
    ):
        return False
    return hmac.compare_digest(expected, provided)


@app.route("/admin", methods=["GET"])
def admin_page():
    csrf_token = _get_or_create_csrf_token() if _is_admin_logged_in() else ""
    return render_template(
        "admin.html",
        admin_email=session.get("admin_email"),
        csrf_token=csrf_token,
    )


@app.route("/api/admin/csrf", methods=["GET"])
def admin_csrf():
    if not _is_admin_logged_in():
        return jsonify({"error": "Chưa đăng nhập quản trị viên."}), 401
    return jsonify({"csrf_token": _get_or_create_csrf_token()}), 200


@app.route("/admin/login", methods=["POST"])
def admin_login():
    try:
        if not app.secret_key:
            return jsonify({"error": "FLASK_SECRET_KEY chưa được cấu hình trên máy chủ."}), 500

        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Dữ liệu đăng nhập phải ở định dạng JSON hợp lệ."}), 400

        email = str(data.get("email") or "").strip().lower()
        password = data.get("password")
        if not email or not isinstance(password, str) or not password:
            return jsonify({"error": "Vui lòng nhập đầy đủ email và mật khẩu."}), 400

        admin = get_admin_by_email(email)
        if not admin or not check_password_hash(admin["password_hash"], password):
            return jsonify({"error": "Email hoặc mật khẩu không chính xác."}), 401

        session.clear()
        session["admin_id"] = admin["id"]
        session["admin_email"] = admin["email"]
        session["admin_role"] = admin["role"]
        csrf_token = secrets.token_urlsafe(32)
        session["csrf_token"] = csrf_token

        return jsonify({
            "message": "Đăng nhập quản trị thành công.",
            "admin": {"id": admin["id"], "email": admin["email"], "role": admin["role"]},
            "csrf_token": csrf_token,
        }), 200

    except Exception as e:
        app.logger.error("Admin login error: %s", e)
        return jsonify({"error": "Lỗi máy chủ khi đăng nhập."}), 500


@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    if _is_admin_logged_in() and not _verify_csrf_token():
        return jsonify({"error": "Thiếu hoặc sai mã bảo mật CSRF token."}), 403
    session.clear()
    return jsonify({"message": "Đã đăng xuất."}), 200


@app.route("/api/admin/stats", methods=["GET"])
def admin_stats():
    if not _is_admin_logged_in():
        return jsonify({"error": "Chưa đăng nhập quản trị viên."}), 401
    try:
        return jsonify(get_admin_stats()), 200
    except Exception as e:
        app.logger.error("Admin stats error: %s", e)
        return jsonify({"error": "Không thể tải số liệu thống kê."}), 500


@app.route("/api/admin/reports", methods=["GET"])
def admin_list_reports():
    if not _is_admin_logged_in():
        return jsonify({"error": "Chưa đăng nhập quản trị viên."}), 401
    try:
        status_param = (request.args.get("status") or "all").strip().lower()
        if status_param not in ("all", "pending", "approved", "rejected"):
            return jsonify({
                "error": "Tham số status không hợp lệ. Chỉ chấp nhận: all, pending, approved, rejected."
            }), 400
        status_filter = None if status_param == "all" else status_param
        reports = list_reports_for_admin(status_filter=status_filter)
        return jsonify({"reports": reports, "status_filter": status_param}), 200
    except Exception as e:
        app.logger.error("Admin list reports error: %s", e)
        return jsonify({"error": "Không thể tải danh sách báo cáo."}), 500


@app.route("/api/admin/categories", methods=["POST"])
def admin_create_category():
    if not _is_admin_logged_in():
        return jsonify({"error": "Chưa đăng nhập quản trị viên."}), 401
    if not _verify_csrf_token():
        return jsonify({"error": "Thiếu hoặc sai mã bảo mật CSRF token."}), 403
    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Dữ liệu gửi lên phải ở định dạng JSON hợp lệ."}), 400

        code = str(data.get("code") or "").strip()
        name_vi = str(data.get("name_vi") or "").strip()
        if len(code) < 2 or len(code) > 40:
            return jsonify({"error": "Mã nhóm (code) phải từ 2 đến 40 ký tự."}), 400
        if len(name_vi) < 2 or len(name_vi) > 100:
            return jsonify({"error": "Tên tiếng Việt (name_vi) phải từ 2 đến 100 ký tự."}), 400

        created = create_category(code=code, name_vi=name_vi)
        if created is None:
            return jsonify({"error": "Mã nhóm (code) này đã tồn tại."}), 409

        return jsonify({
            "category": created,
            "message": "Đã thêm nhóm lừa đảo mới thành công.",
        }), 201
    except Exception as e:
        app.logger.error("Admin create category error: %s", e)
        return jsonify({"error": "Lỗi máy chủ khi thêm nhóm lừa đảo."}), 500


@app.route("/api/admin/categories/<int:cat_id>", methods=["PUT"])
def admin_update_category(cat_id: int):
    if not _is_admin_logged_in():
        return jsonify({"error": "Chưa đăng nhập quản trị viên."}), 401
    if not _verify_csrf_token():
        return jsonify({"error": "Thiếu hoặc sai mã bảo mật CSRF token."}), 403
    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Dữ liệu gửi lên phải ở định dạng JSON hợp lệ."}), 400

        name_vi = str(data.get("name_vi") or "").strip()
        if len(name_vi) < 2 or len(name_vi) > 100:
            return jsonify({"error": "Tên tiếng Việt (name_vi) phải từ 2 đến 100 ký tự."}), 400

        updated = update_category_name(cat_id=cat_id, name_vi=name_vi)
        if updated is None:
            return jsonify({"error": "Không tìm thấy nhóm lừa đảo cần cập nhật."}), 404

        return jsonify({
            "category": updated,
            "message": "Đã cập nhật tên nhóm lừa đảo thành công.",
        }), 200
    except Exception as e:
        app.logger.error("Admin update category error: %s", e)
        return jsonify({"error": "Lỗi máy chủ khi cập nhật nhóm lừa đảo."}), 500


@app.route("/api/admin/reports/<int:report_id>/review", methods=["POST"])
def admin_review_report(report_id: int):
    if not _is_admin_logged_in():
        return jsonify({"error": "Chưa đăng nhập quản trị viên."}), 401
    if not _verify_csrf_token():
        return jsonify({"error": "Thiếu hoặc sai mã bảo mật CSRF token."}), 403
    try:
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Dữ liệu gửi lên phải ở định dạng JSON hợp lệ."}), 400

        action = data.get("action")
        action_map = {"approve": "approved", "reject": "rejected"}
        if action not in action_map:
            return jsonify({"error": "Hành động không hợp lệ. Chỉ chấp nhận 'approve' hoặc 'reject'."}), 400

        updated = review_report(report_id, action_map[action])
        if updated is None:
            return jsonify({"error": "Không tìm thấy báo cáo cần duyệt."}), 404

        return jsonify({
            "report_id": updated["report_id"],
            "status": updated["status"],
            "reviewed_at": updated["reviewed_at"],
            "message": "Đã cập nhật trạng thái báo cáo thành công.",
        }), 200

    except Exception as e:
        app.logger.error("Admin review report error: %s", e)
        return jsonify({"error": "Lỗi máy chủ khi cập nhật báo cáo."}), 500


# ======================================
# CHROME EXTENSION API
# ======================================

@app.route(
    "/predict",
    methods=["POST"]
)
def predict():

    try:

        data = request.get_json()

        text = data.get(
            "text",
            ""
        )

        if not text.strip():

            return jsonify({

                "prediction":
                "safe",

                "confidence":
                0,

                "risk_score":
                0,

                "safe":
                True
            })

        cleaned_text = clean_text(
            text
        )

        prediction = model.predict(
            [cleaned_text]
        )[0]

        probabilities = (
            model.predict_proba(
                [cleaned_text]
            )[0]
        )

        confidence = int(
            max(probabilities)
            * 100
        )

        return jsonify({

            "prediction":
            prediction,

            "confidence":
            confidence,

            "risk_score":
            confidence,

            "safe":
            prediction == "safe"
        })

    except Exception as e:

        print(
            "Predict API Error:",
            e
        )

        return jsonify({

            "prediction":
            "error",

            "confidence":
            0,

            "risk_score":
            0
        })


# ======================================
# PLACEHOLDER APIs
# ======================================

@app.route(
    "/scan-url",
    methods=["POST"]
)
def scan_url():
    return jsonify({
        "error": "Tính năng đang phát triển, chưa hỗ trợ trong phiên bản hiện tại.",
        "status": "NOT_IMPLEMENTED",
    }), 501


@app.route(
    "/scan-file",
    methods=["POST"]
)
def scan_file():
    return jsonify({
        "error": "Tính năng đang phát triển, chưa hỗ trợ trong phiên bản hiện tại.",
        "status": "NOT_IMPLEMENTED",
    }), 501


# ======================================
# RUN APP
# ======================================

if __name__ == "__main__":
    flask_debug = os.environ.get("FLASK_DEBUG", "false").strip().lower() in ("1", "true", "yes")
    flask_host = os.environ.get("FLASK_HOST", "127.0.0.1").strip() or "127.0.0.1"
    flask_port = int(os.environ.get("FLASK_PORT", "5000"))

    app.run(
        debug=flask_debug,
        host=flask_host,
        port=flask_port,
    )