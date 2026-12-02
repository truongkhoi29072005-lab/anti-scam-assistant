# Báo cáo bằng chứng triển khai biện pháp bảo mật (Tuần 6)

Báo cáo này tổng hợp các biện pháp bảo mật đã được triển khai trực tiếp trong mã nguồn dự án **Anti-Scam Assistant** và kết quả kiểm chứng tự động bằng [`tests/test_full_system.py`](file:///D:/scam-project/tests/test_full_system.py) (`12/12 Đạt`, tự động dọn sạch dữ liệu test).

---

## 1. Chống SQL Injection bằng Parameterized Queries (`%s`)
- **Vị trí mã nguồn**:
  - [`db/db.py`](file:///D:/scam-project/db/db.py): toàn bộ truy vấn SQL trong các hàm `log_check`, `get_categories`, `category_exists`, `create_report`, `get_admin_by_email`, `upsert_admin`, `list_reports_for_admin`, `review_report`, và `lookup_approved_phone` đều truyền tham số tách biệt qua placeholder `%s` của `psycopg2`, **không ghép chuỗi SQL** với dữ liệu người dùng.
- **Bằng chứng kiểm chứng**:
  - `TC-01`..`TC-05` (`log_check`), `TC-06` (`create_report`), `TC-08` & `TC-11` (`lookup_approved_phone`), `TC-10` (`get_admin_by_email`, `review_report`) đều thực thi thành công qua `app.test_client()` trên PostgreSQL thật (`12/12 Đạt`).

---

## 2. Bảo vệ quyền riêng tư: Che SĐT `<PHONE>`, HMAC-SHA256 & SHA-256 (không lưu dữ liệu gốc)
- **Vị trí mã nguồn**:
  - [`db/schema.sql`](file:///D:/scam-project/db/schema.sql) và [`db/migrate_v2_phone_hmac.sql`](file:///D:/scam-project/db/migrate_v2_phone_hmac.sql): không có bảng nào lưu văn bản gốc hoặc số điện thoại gốc của người dùng. Bảng `checks` chỉ lưu `text_hash CHAR(64)`; bảng `reports` chỉ lưu `text_hash CHAR(64)`, `masked_text TEXT` (đã che SĐT) và `phone_hmac CHAR(64)` (có chỉ mục `idx_reports_phone_hmac`).
  - [`db/db.py`](file:///D:/scam-project/db/db.py): [`mask_vietnamese_phones`](file:///D:/scam-project/db/db.py#L14-L16) thay thế SĐT Việt Nam (`0xxx`, `+84xxx`, `84xxx`) thành `<PHONE>`; [`normalize_vn_phone`](file:///D:/scam-project/db/db.py#L19-L30), [`extract_first_vn_phone`](file:///D:/scam-project/db/db.py#L33-L40) và [`hash_phone_hmac`](file:///D:/scam-project/db/db.py#L43-L52) tính `HMAC-SHA256` dùng khóa bí mật `PHONE_HMAC_SECRET` từ biến môi trường (không hardcode).
  - [`app.py`](file:///D:/scam-project/app.py): `/analyze-content` chỉ ghi `SHA-256(norm(message))` vào `checks`; `/report` lưu `masked_text` + `phone_hmac`; `/lookup-phone` chỉ tra cứu trên `phone_hmac` có `status = 'approved'`.
- **Bằng chứng kiểm chứng**:
  - `TC-06`: gửi tin chứa `0901234567` → `masked_text` trả về `'MB Bank thông báo khóa tài khoản, gọi ngay <PHONE> để xác minh'` (không còn SĐT gốc).
  - `TC-08` & `TC-11`: tra cứu `+84 901.234.567` khi báo cáo còn `pending` trả `approved_count = 0`; sau khi duyệt `approved`, tra cứu `0901234567` trả `approved_count = 1` (chứng tỏ chuẩn hóa + đối chiếu `HMAC-SHA256` hoạt động chính xác mà không lưu SĐT gốc).

---

## 3. Xác thực Admin bằng mật khẩu băm (`werkzeug.security`), Session `HttpOnly`/`SameSite` & Quản lý bí mật
- **Vị trí mã nguồn**:
  - [`scripts/create_admin.py`](file:///D:/scam-project/scripts/create_admin.py): tạo/cập nhật tài khoản admin bằng `werkzeug.security.generate_password_hash` và nhập mật khẩu ẩn qua `getpass` (không hardcode mật khẩu trong repo).
  - [`app.py`](file:///D:/scam-project/app.py):
    - Đọc `FLASK_SECRET_KEY` từ biến môi trường `.env` (không đặt chuỗi mặc định hardcode).
    - Cấu hình cookie session an toàn: `SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = "Lax"`.
    - `POST /admin/login` xác thực bằng `werkzeug.security.check_password_hash` và gọi `session.clear()` trước khi gán phiên mới.
    - Bảo vệ API quản trị (`GET /api/admin/reports`, `POST /api/admin/reports/<id>/review`) bằng `_is_admin_logged_in()`, từ chối `HTTP 401` nếu chưa đăng nhập.
  - [`.gitignore`](file:///D:/scam-project/.gitignore) và [`.env.example`](file:///D:/scam-project/.env.example): loại trừ `.env` và `.env.*` khỏi Git; `.env.example` chỉ chứa tên biến trống mẫu.
- **Bằng chứng kiểm chứng**:
  - `TC-09`: gọi `GET /api/admin/reports` khi chưa đăng nhập → `HTTP 401` (`Chưa đăng nhập quản trị viên.`).
  - `TC-10`: đăng nhập bằng mật khẩu băm → `HTTP 200`, duyệt báo cáo thành công (`status = approved`, có `reviewed_at`).
  - `TC-12`: xác nhận `SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = "Lax"`.

---

## 4. Kiểm tra đầu vào (Input Validation) & Chống XSS trên giao diện web
- **Vị trí mã nguồn**:
  - [`app.py`](file:///D:/scam-project/app.py):
    - `POST /report`: kiểm tra JSON hợp lệ, `message` bắt buộc (5–2000 ký tự), `category_id` là số nguyên tồn tại trong `scam_categories`, `comment` tối đa 500 ký tự, `phone` (nếu có) đúng định dạng SĐT Việt Nam; sai trả `HTTP 400` tiếng Việt.
    - `POST /lookup-phone`: kiểm tra định dạng SĐT Việt Nam trước khi băm HMAC; sai trả `HTTP 400`.
    - `POST /api/admin/reports/<id>/review`: chỉ chấp nhận `action` thuộc `{"approve", "reject"}`; sai trả `HTTP 400`.
  - [`static/main.js`](file:///D:/scam-project/static/main.js) và [`templates/admin.html`](file:///D:/scam-project/templates/admin.html): dùng hàm `escapeHtml(...)` thoát các ký tự `&`, `<`, `>`, `"`, `'` trước khi đưa dữ liệu động (`masked_text`, `comment`, `category`, `recommendation`, `warning`, lỗi API) vào DOM, ngăn chặn Stored/Reflected XSS.
- **Bằng chứng kiểm chứng**:
  - `TC-07`: gửi tin rỗng trả `HTTP 400` (`Vui lòng nhập nội dung tin nhắn cần báo cáo.`); gửi `category_id = 999` trả `HTTP 400` (`Nhóm lừa đảo đã chọn không tồn tại.`).

---

## 5. Siết cấu hình chạy máy chủ & HTTP Security Headers
- **Vị trí mã nguồn**:
  - [`app.py`](file:///D:/scam-project/app.py):
    - Tắt `debug` mặc định: `app.debug` và `flask_debug` đọc từ biến môi trường `FLASK_DEBUG` (mặc định `False`).
    - Không bind `0.0.0.0` mặc định: `FLASK_HOST` mặc định `127.0.0.1`, `FLASK_PORT` mặc định `5000`.
    - Hook `@app.after_request` (`add_security_headers`) tự động gắn 3 HTTP Security Headers cho mọi response:
      - `X-Content-Type-Options: nosniff`
      - `X-Frame-Options: DENY`
      - `Referrer-Policy: strict-origin-when-cross-origin`
  - [`.env.example`](file:///D:/scam-project/.env.example): ghi chú rõ 3 biến tùy chọn `FLASK_DEBUG=false`, `FLASK_HOST=127.0.0.1`, `FLASK_PORT=5000`.
- **Bằng chứng kiểm chứng**:
  - `TC-12`: gọi `GET /` xác nhận đủ 3 header (`X-Content-Type-Options=nosniff`, `X-Frame-Options=DENY`, `Referrer-Policy=strict-origin-when-cross-origin`) và `app.debug == False`.
