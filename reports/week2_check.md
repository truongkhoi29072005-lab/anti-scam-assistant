# Báo cáo kiểm tra thiết lập nền tảng PostgreSQL và Repo (Tuần 2)

## 1. Trạng thái thiết lập các thành phần
- **`.gitignore`**: Đã có sẵn `.env`, `.env.*`, `!.env.example`, `__pycache__/`, `*.py[cod]`, `.venv/`, `venv/`. Không tạo file `.env` thật.
- **Git repo**: `D:\scam-project` đã được khởi tạo Git từ trước (`d246265`, `a35839d`) và đã có remote `origin`; không re-init và không push tự động.
- **`.env.example`**: Đã tạo với `DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/anti_scam`.
- **`db/schema.sql`**: Đã tạo đủ 4 bảng (`scam_categories` + 5 dòng mặc định, `checks`, `reports`, `admins`); không có bảng nào lưu văn bản gốc.
- **`db/db.py`**: Đã tạo `get_conn()` (đọc `DATABASE_URL` từ biến môi trường, có `load_dotenv()`) và `log_check(...)` dùng 100% truy vấn tham số `%s`.
- **`requirements.txt`**: Đã cài `psycopg2-binary` và `python-dotenv`, ghi đúng phiên bản từ `pip freeze`:
  - `Flask==3.1.3`
  - `psycopg2-binary==2.9.13`
  - `python-dotenv==1.2.4`
  - `joblib==1.5.3`
  - `scikit-learn==1.8.0`
- **`app.py`**: Cập nhật `/analyze-content` tính `text_hash = SHA-256(norm(message))` và `latency_ms`, gọi `log_check(...)` trong khối `try/except`; nếu DB lỗi sẽ ghi cảnh báo vào `app.logger.warning` và vẫn trả về kết quả JSON bình thường.
- **`README.md`**: Đã tạo hướng dẫn cài Python, PostgreSQL, tạo DB, chạy `db/schema.sql`, tạo `.env` từ `.env.example`, chạy `app.py`, và lệnh `curl` mẫu.

## 2. Kết quả kiểm tra thật (Bước 9)

### a) Kiểm tra dịch vụ PostgreSQL và chạy `db/schema.sql`
- Dịch vụ `postgresql-x64-17`: **Running**.
- Lệnh `pg_isready.exe -h localhost -p 5432`:
  ```text
  localhost:5432 - accepting connections
  ```
- Lệnh `psql.exe -w -h localhost -p 5432 -U postgres -d anti_scam -f D:\scam-project\db\schema.sql`:
  - **Kết quả**: **Lỗi xác thực (`exit code: 2`)**:
    ```text
    psql: error: connection to server at "localhost" (::1), port 5432 failed: fe_sendauth: no password supplied
    ```
  - **Nguyên nhân**: PostgreSQL yêu cầu mật khẩu cho tài khoản `postgres`, trong khi biến môi trường `DATABASE_URL` chưa được thiết lập và không tạo file `.env` thật theo ràng buộc.

### b) Khởi động app và gọi `POST /analyze-content`
- Khởi động Flask trên `127.0.0.1:5000` và gửi 1 request HTTP `POST /analyze-content` với nội dung:
  `"MB Bank tài khoản của bạn bị khóa nhập OTP để mở lại"`.
- **HTTP Status**: **`200`**
- **Response JSON**:
  ```json
  {
    "category": "Banking Scam",
    "confidence": "HIGH",
    "matched_category": "Banking Scam",
    "recommendation": "Không click link, không cung cấp OTP hoặc chuyển tiền.",
    "risk_level": "CRITICAL",
    "risk_score": 85,
    "risks": ["Phát hiện dấu hiệu đáng ngờ (Banking Scam)"],
    "safe": false,
    "status": "DANGER"
  }
  ```
- **Cảnh báo ghi vào log khi chưa cấu hình DB**:
  ```text
  [2026-12-02 21:17:00,744] WARNING in app: DB logging failed in /analyze-content: DATABASE_URL environment variable is not set.
  ```
- **Nhận xét**: Endpoint vẫn hoạt động và trả đúng kết quả phân loại (`HTTP 200`) kèm cảnh báo log khi DB chưa sẵn sàng.

### c) Truy vấn `SELECT count(*) FROM checks;`
- **Trạng thái**: **Chưa thực thi được** (cùng lỗi xác thực PostgreSQL `fe_sendauth: no password supplied` vì chưa có thông tin đăng nhập / file `.env`).
- **Hành động cần người dùng thực hiện trên máy**:
  1. Tạo file `.env` từ `.env.example` với đúng `USER:PASSWORD` của PostgreSQL.
  2. Chạy `psql -U postgres -c "CREATE DATABASE anti_scam;"` và `psql -U postgres -d anti_scam -f db/schema.sql`.
  3. Gọi lại `POST /analyze-content` rồi kiểm tra `psql -U postgres -d anti_scam -c "SELECT count(*) FROM checks;"`.
