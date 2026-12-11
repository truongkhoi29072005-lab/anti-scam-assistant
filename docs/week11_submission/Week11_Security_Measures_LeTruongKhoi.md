# Báo Cáo Triển Khai Biện Pháp Bảo Mật & Bằng Chứng Kiểm Chứng — Week 11 (`Anti-Scam Assistant`)

- **Sinh viên thực hiện:** Lê Trương Khôi — MSSV `2380614604` (Lớp `23DTHQA3`)
- **Đề tài:** Anti-Scam Assistant — Hệ thống phát hiện tin nhắn lừa đảo tiếng Việt, báo cáo ẩn danh và tra cứu số điện thoại đã xác minh
- **Cơ sở học thuật & tiêu chuẩn đối chiếu:** Cisco Ethical Hacker (Access Control, Web Application Security, Availability/Anti-DoS), AWS Cloud & Security Foundations (IAM, Data Protection, Shared Responsibility), OWASP Cheat Sheet Series
- **Ảnh minh chứng thực thi:** Thư mục `docs/week11_submission/screenshots/` (`01` đến `05`)

---

## Tổng quan 5 biện pháp bảo mật đã triển khai

| # | Biện pháp bảo mật | Nguyên lý nền tảng | Tệp mã nguồn / Cấu hình chính | Ca kiểm thử xác minh |
| :-: | --- | --- | --- | :---: |
| 1 | Xác thực quản trị & Bảo vệ phiên | Cisco Access Control · AWS IAM | `scripts/create_admin.py`, `app.py` | `TC-09`, `TC-10`, `TC-12` |
| 2 | Ẩn danh dữ liệu & Mã hóa một chiều | AWS Data Protection · Privacy by Design | `db/db.py`, `db/schema.sql`, `app.py` | `TC-06`, `TC-08`, `TC-11` |
| 3 | Kiểm tra đầu vào, SQL tham số hóa & Chống XSS | Cisco Web Application Security · OWASP | `app.py`, `db/db.py`, `static/main.js` | `TC-07`, `TC-06`..`TC-14` |
| 4 | Giới hạn tần suất & Chống gửi trùng lặp | Cisco Availability / Anti-DoS | `app.py`, `db/db.py` | `TC-13`, `TC-15` |
| 5 | Cấu hình mặc định an toàn & Security Headers | AWS Shared Responsibility · CIS Hardening | `app.py`, `.env.example`, `.gitignore` | `TC-12`, `TC-16` |

---

## Biện pháp 1: Xác thực quản trị & Bảo vệ phiên
*(Cisco Access Control / AWS IAM Principles — Least Privilege & Credential Protection)*

### Cơ chế triển khai
- Tài khoản quản trị viên được tạo/cập nhật qua công cụ CLI `scripts/create_admin.py` (nhập mật khẩu ẩn bằng `getpass`, tối thiểu 8 ký tự, **không hardcode mật khẩu trong repo**) và lưu mật khẩu dưới dạng chuỗi băm có salt bằng `werkzeug.security.generate_password_hash`.
- Khi đăng nhập tại `POST /admin/login`, hệ thống xác thực bằng `check_password_hash`, gọi `session.clear()` chống Session Fixation trước khi gán phiên mới.
- Cookie phiên được siết bằng `SESSION_COOKIE_HTTPONLY = True` (ngăn JavaScript đọc cookie nếu phát sinh XSS) và `SESSION_COOKIE_SAMESITE = "Lax"` (giảm thiểu tấn công CSRF).
- Mọi API quản trị (`/api/admin/stats`, `/api/admin/reports`, `/api/admin/reports/<id>/review`, `/api/admin/categories`) đều kiểm tra `_is_admin_logged_in()`, trả ngay `HTTP 401` nếu chưa đăng nhập.

### Bằng chứng mã nguồn thực tế
- **`scripts/create_admin.py` (dòng 43–48):**
```python
if len(password) < 8:
    print("Lỗi: Mật khẩu phải có ít nhất 8 ký tự.", file=sys.stderr)
    sys.exit(1)

password_hash = generate_password_hash(password)
admin = upsert_admin(email=email, password_hash=password_hash, role=args.role.strip() or "admin")
```
- **`app.py` (dòng 50–53, 448–480, 508–511):**
```python
app.secret_key = os.environ.get("FLASK_SECRET_KEY")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

def _is_admin_logged_in() -> bool:
    return session.get("admin_id") is not None

# Trong POST /admin/login:
admin = get_admin_by_email(email)
if not admin or not check_password_hash(admin["password_hash"], password):
    return jsonify({"error": "Email hoặc mật khẩu không chính xác."}), 401
session.clear()
session["admin_id"] = admin["id"]

# Trong GET /api/admin/reports:
if not _is_admin_logged_in():
    return jsonify({"error": "Chưa đăng nhập quản trị viên."}), 401
```

---

## Biện pháp 2: Ẩn danh dữ liệu & Mã hóa một chiều
*(AWS Data Protection / Privacy by Design — Data Minimization)*

### Cơ chế triển khai
- **Không lưu nội dung tin nhắn gốc hay số điện thoại gốc trong bất kỳ bảng PostgreSQL nào:**
  - Lịch sử kiểm tra (`checks`) chỉ lưu mã băm một chiều `SHA-256` (`text_hash CHAR(64)`) của tin nhắn đã chuẩn hóa `norm(message)`.
  - Khi người dùng gửi báo cáo (`POST /report`), toàn bộ số điện thoại Việt Nam (dạng `0xxxxxxxxx`, `+84xxxxxxxxx`, `84xxxxxxxxx`, kể cả có dấu cách/chấm/gạch ngang) được thay thế tự động thành `<PHONE>` trong cột `masked_text`.
  - Để hỗ trợ tra cứu SĐT ẩn danh (`POST /lookup-phone`) mà không lưu số điện thoại thô và chống dò ngược bằng bảng cầu vồng (rainbow table), số điện thoại chuẩn hóa được băm bằng **`HMAC-SHA256`** với khóa bí mật `PHONE_HMAC_SECRET` nạp từ `.env` và lưu ở cột `phone_hmac` (có chỉ mục `idx_reports_phone_hmac`).
  - Endpoint `POST /lookup-phone` chỉ thống kê bản ghi có `status = 'approved'` để chống vu khống.

### Bằng chứng mã nguồn thực tế
- **`db/db.py` (dòng 12–18, 45–54):**
```python
VN_PHONE_RE = re.compile(r"(?<!\d)(?:\+84|84|0)(?:[\s.\-]?\d){9,10}(?!\d)")

def mask_vietnamese_phones(text: str) -> str:
    """Replace Vietnamese phone numbers (0xxx, +84xxx, 84xxx with optional spaces/dots/dashes) with <PHONE>."""
    return VN_PHONE_RE.sub("<PHONE>", str(text))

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
```
- **`app.py` (dòng 356–373):**
```python
normalized_text = norm(stripped_message)
text_hash = hashlib.sha256(normalized_text.encode("utf-8")).hexdigest()
masked_text = mask_vietnamese_phones(normalized_text)
if normalized_phone is None:
    normalized_phone = extract_first_vn_phone(normalized_text)
phone_hmac = hash_phone_hmac(normalized_phone) if normalized_phone else None
```

---

## Biện pháp 3: Kiểm tra đầu vào, Truy vấn tham số hóa & Chống XSS
*(Cisco Web Application Security / OWASP Top 10 — Injection & XSS Defense)*

### Cơ chế triển khai
- **Input Validation chặt chẽ phía server (`app.py`):** Kiểm tra định dạng JSON, độ dài tin nhắn báo cáo (`5–2000` ký tự), ghi chú (`<= 500` ký tự), sự tồn tại của `category_id` trong bảng `scam_categories` (`category_exists`), và định dạng SĐT Việt Nam (`normalize_vn_phone`). Mọi đầu vào sai chuẩn đều bị từ chối bằng `HTTP 400` kèm thông báo tiếng Việt rõ ràng.
- **Chống SQL Injection 100% (`db/db.py`):** Toàn bộ truy vấn SQL (`INSERT`, `SELECT`, `UPDATE`) sử dụng placeholder `%s` tham số hóa của `psycopg2`, tuyệt đối không nối chuỗi đầu vào người dùng vào câu lệnh SQL.
- **Chống XSS phía client (`static/main.js` & `templates/admin.html`):** Mọi dữ liệu động từ API (`masked_text`, `comment`, `category`, `recommendation`, `suspicious_domains`, `scam_tactics`, lỗi trả về) đều đi qua hàm `escapeHtml()` trước khi chèn vào DOM.

### Bằng chứng mã nguồn thực tế
- **`app.py` (dòng 316–328, 353–354):**
```python
if len(stripped_message) < 5:
    return jsonify({"error": "Nội dung tin nhắn phải có ít nhất 5 ký tự."}), 400
if len(stripped_message) > 2000:
    return jsonify({"error": "Nội dung tin nhắn không được vượt quá 2000 ký tự."}), 400
...
if not category_exists(category_id):
    return jsonify({"error": "Nhóm lừa đảo đã chọn không tồn tại."}), 400
```
- **`db/db.py` (dòng 180–194):**
```python
cur.execute(
    """
    INSERT INTO reports (text_hash, masked_text, phone_hmac, category_id, comment, status)
    VALUES (%s, %s, %s, %s, %s, 'pending')
    RETURNING id, masked_text, status
    """,
    (text_hash, masked_text, phone_hmac, category_id, comment),
)
```
- **`static/main.js` (dòng 287–294):**
```javascript
function escapeHtml(str) {
    return String(str ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}
```

---

## Biện pháp 4: Giới hạn tần suất & Chống gửi trùng lặp
*(Cisco Availability / Anti-DoS & Database Abuse Prevention)*

### Cơ chế triển khai
- **Rate Limiting theo địa chỉ IP (`app.py`):** Bộ giới hạn cửa sổ trượt 60 giây an toàn đa luồng (`threading.Lock` + `deque`):
  - `POST /analyze-content`: tối đa **30 yêu cầu/phút/IP**.
  - `POST /report`: tối đa **10 yêu cầu/phút/IP**.
  - Vượt ngưỡng trả về `HTTP 429 Too Many Requests` kèm thông báo tiếng Việt, hạn chế lạm dụng spam tài nguyên CPU/DB.
- **Chống báo cáo trùng lặp (`HTTP 409`):** Trước khi ghi vào `reports`, hệ thống truy vấn `find_active_report_by_hash(text_hash)` kiểm tra xem nội dung đã có ở trạng thái `pending` hoặc `approved` chưa; nếu trùng sẽ trả `HTTP 409 Conflict` mà không tạo bản ghi rác.

### Bằng chứng mã nguồn thực tế
- **`app.py` (dòng 68–72, 86–101, 302–305, 359–365):**
```python
RATE_LIMIT_WINDOW_SEC = 60.0
RATE_LIMIT_ANALYZE_PER_MIN = 30
RATE_LIMIT_REPORT_PER_MIN = 10

def _is_rate_limited(bucket_name: str, limit: int) -> bool:
    ...
    with _RATE_LIMIT_LOCK:
        q = _RATE_LIMIT_BUCKETS[key]
        cutoff = now - RATE_LIMIT_WINDOW_SEC
        while q and q[0] <= cutoff:
            q.popleft()
        if len(q) >= limit:
            return True
        q.append(now)
        return False

# Chống trùng lặp theo text_hash trong POST /report:
existing = find_active_report_by_hash(text_hash)
if existing is not None:
    return jsonify({
        "error": "Nội dung tin nhắn này đã được báo cáo trước đó và đang chờ duyệt/đã được xác nhận.",
        "existing_report_id": existing["id"],
        "existing_status": existing["status"],
    }), 409
```

---

## Biện pháp 5: Cấu hình mặc định an toàn & HTTP Security Headers
*(AWS Shared Responsibility / CIS Hardening)*

### Cơ chế triển khai
- **Quản lý bí mật tách biệt:** Toàn bộ thông tin nhạy cảm (`DATABASE_URL`, `FLASK_SECRET_KEY`, `PHONE_HMAC_SECRET`) được đọc từ biến môi trường (`.env`, đã loại trừ tuyệt đối trong `.gitignore`); repository chỉ cung cấp tệp mẫu không chứa giá trị thật `.env.example`.
- **Tắt Debug & giới hạn phạm vi lắng nghe mặc định:** `FLASK_DEBUG` mặc định `false` (tránh lộ Werkzeug interactive debugger/stack trace) và `FLASK_HOST` mặc định `127.0.0.1` (không tự ý mở `0.0.0.0` ra mạng ngoài).
- **HTTP Security Headers tự động cho mọi phản hồi (`@app.after_request`):**
  - `X-Content-Type-Options: nosniff` (chống MIME-type sniffing).
  - `X-Frame-Options: DENY` (chống Clickjacking nhúng iframe).
  - `Referrer-Policy: strict-origin-when-cross-origin` (hạn chế rò rỉ đường dẫn truy cập).

### Bằng chứng mã nguồn & cấu hình thực tế
- **`app.py` (dòng 51, 56–61, 731–740):**
```python
app.debug = os.environ.get("FLASK_DEBUG", "false").strip().lower() in ("1", "true", "yes")

@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response

if __name__ == "__main__":
    flask_debug = os.environ.get("FLASK_DEBUG", "false").strip().lower() in ("1", "true", "yes")
    flask_host = os.environ.get("FLASK_HOST", "127.0.0.1").strip() or "127.0.0.1"
    flask_port = int(os.environ.get("FLASK_PORT", "5000"))
    app.run(debug=flask_debug, host=flask_host, port=flask_port)
```
- **`.env.example` (dòng 1–8 — không chứa giá trị bí mật thật):**
```env
DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/anti_scam
FLASK_SECRET_KEY=
PHONE_HMAC_SECRET=

# Optional server runtime settings (safe defaults shown)
FLASK_DEBUG=false
FLASK_HOST=127.0.0.1
FLASK_PORT=5000
```

---

## Bảng tổng hợp kết quả kiểm chứng bảo mật (`tests/test_full_system.py`)

| Mã ca | Biện pháp kiểm chứng | Kết quả thực tế ghi nhận | Trạng thái |
| :---: | --- | --- | :---: |
| `TC-06` | Che SĐT `<PHONE>` & băm `SHA-256` / `HMAC-SHA256` | `HTTP 201`, `status=pending`, `0901234567` đổi thành `<PHONE>` trong `masked_text` | **PASS** |
| `TC-07` | Input Validation đầu vào `POST /report` | Tin rỗng → `HTTP 400`; `category_id=999` → `HTTP 400` tiếng Việt | **PASS** |
| `TC-09` | Bảo vệ phân quyền API quản trị `/api/admin/reports` | Chưa đăng nhập → bị chặn `HTTP 401` (`Chưa đăng nhập quản trị viên.`) | **PASS** |
| `TC-10` | Xác thực Admin bằng mật khẩu băm `werkzeug.security` | `login=HTTP 200`, `review=HTTP 200`, cập nhật `status=approved` + `reviewed_at` | **PASS** |
| `TC-12` | Security Headers, Cookie flags & `app.debug=False` | Đủ 3 headers (`nosniff`, `DENY`, `strict-origin-when-cross-origin`), `HttpOnly=True`, `SameSite=Lax`, `app.debug=False` | **PASS** |
| `TC-13` | Chống gửi báo cáo trùng `text_hash` | Gửi lặp nội dung đã có → `HTTP 409` tiếng Việt, không tạo bản ghi trùng | **PASS** |
| `TC-15` | Rate Limiting theo IP (`10 req/phút` cho `/report`) | 10 yêu cầu đầu qua limiter (`HTTP 400`), yêu cầu thứ 11 bị chặn `HTTP 429` | **PASS** |

- **Minh chứng thực thi runtime & giao diện hoàn thiện:** Xem thêm 5 ảnh chụp sắc nét trong `docs/week11_submission/screenshots/` (`01_security_headers_and_auth_proof.png` đến `05_ui_polished_admin_dashboard.png`).
