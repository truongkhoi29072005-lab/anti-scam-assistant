# Trợ lý Chống lừa đảo (Anti-Scam Assistant)

Ứng dụng web Flask hỗ trợ phát hiện tin nhắn lừa đảo tiếng Việt (kết hợp bộ luật heuristic và mô hình học máy `model/v1/model_v1.joblib`, ngưỡng CV `0.35`), lưu trữ ẩn danh trên PostgreSQL (không lưu văn bản gốc hay số điện thoại gốc), kèm cổng quản trị duyệt báo cáo và tra cứu số điện thoại đã được xác nhận bằng `HMAC-SHA256`.

---

## 1. Tính năng chính
1. **Kiểm tra tin nhắn lừa đảo (`POST /analyze-content`)**:
   - Phân tích tin nhắn tiếng Việt theo quy tắc kết hợp (OR): bộ luật trong `scanner/message_scanner.py` hoặc xác suất lớp lừa đảo từ `model_v1.joblib` >= `0.35` (đọc từ `reports/threshold_cv_v1_final.json`).
   - Trả về mức rủi ro (`risk_level`), điểm rủi ro (`risk_score`), nhóm lừa đảo (`category`), khuyến nghị tiếng Việt (`recommendation`), và ghi ẩn danh `SHA-256(norm(message))` vào bảng `checks`.
2. **Gửi báo cáo tin nhắn lừa đảo (`GET /categories`, `POST /report`)**:
   - Tự động che số điện thoại Việt Nam (`0xxxxxxxxx`, `+84xxxxxxxxx`, `84xxxxxxxxx`) thành `<PHONE>` trong `masked_text`, băm SĐT bằng `HMAC-SHA256` (`phone_hmac`) và chống gửi trùng theo `text_hash` (`HTTP 409`).
   - Lưu báo cáo với trạng thái `pending` chờ quản trị viên duyệt.
3. **Tra cứu số điện thoại đã duyệt (`POST /lookup-phone`)**:
   - Chuẩn hóa và băm `HMAC-SHA256`, chỉ đếm các báo cáo có `status = 'approved'` (không tính `pending`/`rejected`) kèm danh sách nhóm lừa đảo và cảnh báo tiếng Việt.
4. **Trang quản trị (`/admin`)**:
   - Đăng nhập bằng mật khẩu băm (`werkzeug.security`), cookie phiên `HttpOnly` + `SameSite=Lax`.
   - Thanh thống kê nhanh (`GET /api/admin/stats`: tổng lượt `checks` và số báo cáo theo trạng thái), lọc danh sách báo cáo (`GET /api/admin/reports?status=all|pending|approved|rejected`), duyệt/từ chối (`POST /api/admin/reports/<id>/review`), và quản lý nhóm lừa đảo (`POST /api/admin/categories`, `PUT /api/admin/categories/<id>`).
5. **Bảo vệ & giới hạn tần suất**:
   - Rate Limiting theo IP trong bộ nhớ (`30 yêu cầu/phút` cho `/analyze-content`, `10 yêu cầu/phút` cho `/report`, vượt ngưỡng trả `HTTP 429`).
   - HTTP Security Headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`).
   - Hai route chưa triển khai (`POST /scan-url`, `POST /scan-file`) trả rõ `HTTP 501 Not Implemented`.

---

## 2. Cấu trúc thư mục chính
```text
D:\scam-project
├── app.py                              # Ứng dụng Flask (Web UI + APIs + Admin)
├── requirements.txt                    # Thư viện Python (phiên bản cố định)
├── .env.example                        # Mẫu biến môi trường (không commit .env thật)
├── db/
│   ├── schema.sql                      # Lược đồ 4 bảng PostgreSQL + 5 nhóm mặc định
│   ├── migrate_v2_phone_hmac.sql       # Migration bổ sung cột phone_hmac & index
│   └── db.py                           # Kết nối DB, che SĐT, HMAC-SHA256, truy vấn %s
├── scanner/
│   └── message_scanner.py              # Bộ luật heuristic + tích hợp model_v1 (ngưỡng 0.35)
├── model/v1/
│   ├── model_v1.joblib                 # Mô hình phân loại v1 (đã cố định)
│   └── model_v1_info.json              # Metadata mô hình v1
├── scripts/
│   ├── text_normalize.py               # Hàm chuẩn hóa văn bản norm() và norm_for_comp()
│   ├── create_admin.py                 # CLI tạo/cập nhật tài khoản admin (getpass + hash)
│   └── export_approved_reports.py      # CLI xuất báo cáo đã duyệt ra CSV UTF-8-SIG
├── templates/
│   ├── index.html                      # Giao diện 3 tab: Kiểm tra, Báo cáo, Tra cứu SĐT
│   └── admin.html                      # Giao diện quản trị /admin
├── static/
│   ├── main.js                         # Xử lý gọi API phía client + escapeHtml
│   └── style.css                       # Giao diện CSS
├── tests/
│   ├── test_full_system.py             # Bộ kiểm thử tự động toàn hệ thống (TC-01..TC-16)
│   └── test_cases_functional.md        # Bảng kết quả kiểm thử chức năng & bảo mật
└── reports/                            # Các báo cáo đánh giá mô hình, độ trễ & bảo mật
```

---

## 3. Cài đặt môi trường & Cơ sở dữ liệu

### Bước 1: Cài Python và thư viện
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Bước 2: Tạo cơ sở dữ liệu PostgreSQL và chạy Schema
```powershell
psql -U postgres -c "CREATE DATABASE anti_scam;"
psql -U postgres -d anti_scam -f db/schema.sql
```
*(Nếu database đã tạo từ phiên bản cũ chưa có cột `phone_hmac`, chạy thêm: `psql -U postgres -d anti_scam -f db/migrate_v2_phone_hmac.sql`.)*

### Bước 3: Cấu hình `.env` từ `.env.example`
```powershell
Copy-Item .env.example .env
```
Mở `.env` và điền các giá trị thực tế (tuyệt đối không commit `.env` lên Git):
```env
DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/anti_scam
FLASK_SECRET_KEY=<chuoi-bi-mat-ngau-nhien-dai>
PHONE_HMAC_SECRET=<chuoi-bi-mat-hmac-ngau-nhien-dai>

# Cấu hình chạy server an toàn (mặc định)
FLASK_DEBUG=false
FLASK_HOST=127.0.0.1
FLASK_PORT=5000
```

### Bước 4: Tạo tài khoản quản trị viên
```powershell
python scripts/create_admin.py --email admin@example.com
```
*(Script sẽ yêu cầu nhập mật khẩu ẩn bằng `getpass` và lưu dạng băm `werkzeug.security` vào bảng `admins`.)*

---

## 4. Chạy ứng dụng & Tiện ích dòng lệnh

### Chạy server an toàn (mặc định `127.0.0.1:5000`, `debug=False`)
```powershell
python app.py
```
- Giao diện người dùng: `http://127.0.0.1:5000/`
- Trang quản trị: `http://127.0.0.1:5000/admin`

### Kiểm thử nhanh bằng `curl`
```powershell
curl.exe -X POST http://127.0.0.1:5000/analyze-content -H "Content-Type: application/json" -d "{\"message\":\"MB Bank tai khoan cua ban bi khoa nhap OTP de mo lai\"}"
```

### Xuất danh sách báo cáo đã duyệt ra CSV (UTF-8-SIG cho Excel Windows)
```powershell
python scripts/export_approved_reports.py --out exports/approved_reports.csv
```
*(Thư mục `exports/` đã được loại trừ trong `.gitignore`.)*

---

## 5. Chạy bộ kiểm thử tự động toàn hệ thống (`TC-01` .. `TC-16`)
```powershell
python -X utf8 tests/test_full_system.py
```
Bộ kiểm thử tự động chạy qua `app.test_client()` cho đủ 16 ca (Tính năng 1, 2, 3, bảo mật, chống trùng 409, rate limit 429, và 501 cho route chưa triển khai) và tự động xóa toàn bộ bản ghi test khỏi DB sau khi hoàn tất.
