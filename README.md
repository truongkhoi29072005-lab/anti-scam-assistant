# Anti-Scam Assistant — Trợ lý Chống Lừa Đảo Tiếng Việt

Ứng dụng web **Python Flask + PostgreSQL** hỗ trợ phát hiện tin nhắn lừa đảo tiếng Việt theo cơ chế **Lai (Luật hành vi + Chống lách luật + Học máy)**, tự động bảo vệ quyền riêng tư người dùng (không lưu tin nhắn gốc hay số điện thoại gốc), đi kèm quy trình gửi báo cáo ẩn danh, tra cứu số điện thoại đã xác minh và cổng quản trị kiểm duyệt.

---

## 1. Tính năng chính

- **Kiểm tra tin nhắn lừa đảo (`POST /analyze-content`):**
  - Chuẩn hóa chống lách luật (Unicode NFC, khử ký tự ẩn/tách rời như `O.T.P`, `v_c_b`, `n g a n   h a n g`, đối chiếu song song bản không dấu).
  - Phát hiện tên miền giả mạo kể cả khi không kèm `http(s)://` (`suspicious_domains`), phân tích 4 cụm hành vi cho **6 nhóm lừa đảo** (Ngân hàng, Việc làm, Giao hàng giả, Giả mạo/Phishing, Trúng thưởng, Giả danh Cơ quan nhà nước/Công an/VNeID), giải thích chiêu thức thao túng tâm lý (`scam_tactics`) và bảo vệ tin OTP/khuyến cáo an toàn chính thống.
  - Kết hợp mô hình học máy `model/v2/model_v2.joblib` (`TF-IDF + Calibrated LinearSVC`); ghi ẩn danh `SHA-256` vào bảng `checks`.
- **Gửi báo cáo lừa đảo ẩn danh (`GET /categories`, `POST /report`):**
  - Tự động che mọi số điện thoại Việt Nam thành `<PHONE>` trong `masked_text`, băm SĐT bằng `HMAC-SHA256` (`phone_hmac`) và chống báo cáo trùng theo `text_hash` (`HTTP 409`).
- **Tra cứu số điện thoại đã xác minh (`POST /lookup-phone`):**
  - Chuẩn hóa và băm `HMAC-SHA256`; chỉ thống kê các báo cáo đã được quản trị viên duyệt (`status = 'approved'`).
- **Cổng quản trị (`/admin`):**
  - Xác thực bằng mật khẩu băm (`werkzeug.security`), phiên `HttpOnly` + `SameSite=Lax`.
  - Xem thống kê tổng quan, lọc & duyệt/từ chối báo cáo, thêm/cập nhật danh mục nhóm lừa đảo.
- **Bảo mật vận hành:**
  - Truy vấn SQL tham số hóa (`%s`), chống XSS phía client (`escapeHtml`), Rate Limiting theo IP (`30` lượt/phút cho `/analyze-content`, `10` lượt/phút cho `/report`), HTTP Security Headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), mặc định `debug=False` trên `127.0.0.1:5000`.
  - Hai route mở rộng tương lai (`POST /scan-url`, `POST /scan-file`) trả rõ `HTTP 501 Not Implemented`.

---

## 2. Cấu trúc thư mục chính

```text
scam-project/
├── app.py                              # Ứng dụng Flask (Web UI, Public APIs, Admin APIs, Security)
├── requirements.txt                    # Danh sách thư viện Python
├── .env.example                        # Mẫu biến môi trường (không commit .env thật)
├── db/
│   ├── schema.sql                      # Lược đồ 4 bảng PostgreSQL + 6 nhóm lừa đảo mặc định
│   ├── migrate_v2_phone_hmac.sql       # Migration cột phone_hmac & chỉ mục tra cứu
│   └── db.py                           # Kết nối PostgreSQL, che <PHONE>, băm HMAC-SHA256
├── scanner/
│   └── message_scanner.py              # Engine phân tích lai (Luật hành vi, tên miền giả, ML v2)
├── model/
│   ├── v2/                             # Mô hình học máy hiện hành (model_v2.joblib + metadata)
│   └── v1/                             # Mô hình v1 lưu đối chứng
├── scripts/
│   ├── text_normalize.py               # Chuẩn hóa NFC & khử biến thể lách luật
│   ├── create_admin.py                 # CLI tạo/cập nhật tài khoản admin (mật khẩu băm)
│   ├── export_approved_reports.py      # CLI xuất báo cáo đã duyệt ra CSV (UTF-8-SIG)
│   └── generate_week6_diagrams.py      # Script sinh sơ đồ kiến trúc C4 & ERD
├── templates/
│   ├── index.html                      # Giao diện người dùng (3 tab + bài viết cảnh báo)
│   └── admin.html                      # Giao diện quản trị /admin
├── static/
│   ├── main.js                         # Xử lý tương tác phía client + escapeHtml
│   └── style.css                       # Giao diện CSS (3 chủ đề Ocean / Cyber / Circuit)
├── tests/
│   ├── test_full_system.py             # Bộ kiểm thử tự động toàn hệ thống (TC-01..TC-23)
│   └── test_cases_functional.md        # Bảng ghi nhận kết quả kiểm thử
├── docs/
│   ├── week6_diagrams/                 # Sơ đồ C1, C2 và ERD nộp bài Week 6
│   └── week7_proof/                    # Ảnh bằng chứng chạy thực tế & kiểm thử Week 7
└── reports/                            # Báo cáo đánh giá mô hình, độ trễ & bảo mật
```

---

## 3. Yêu cầu môi trường

- **Python:** 3.10 trở lên (khuyến nghị Python 3.11 – 3.14)
- **PostgreSQL:** 14 trở lên (cơ sở dữ liệu tên `anti_scam`)
- **Hệ điều hành:** Windows / Linux / macOS

---

## 4. Hướng dẫn cài đặt & chạy từ đầu (How to Run)

### Bước 1: Clone repository & cài đặt thư viện
```powershell
git clone <URL_REPOSITORY_CUA_BAN>
cd scam-project
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Bước 2: Tạo cơ sở dữ liệu PostgreSQL & khởi tạo bảng
```powershell
psql -U postgres -c "CREATE DATABASE anti_scam;"
psql -U postgres -d anti_scam -f db/schema.sql
psql -U postgres -d anti_scam -f db/migrate_v2_phone_hmac.sql
```

### Bước 3: Tạo tệp `.env` từ `.env.example`
```powershell
Copy-Item .env.example .env
```
Mở `.env` và điền đầy đủ giá trị tương ứng (tuyệt đối **không commit `.env`** lên Git):

```env
DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/anti_scam
FLASK_SECRET_KEY=<chuoi-bi-mat-ngau-nhien-cho-session>
PHONE_HMAC_SECRET=<chuoi-bi-mat-ngau-nhien-cho-hmac-sdt>

# Optional server runtime settings (safe defaults shown)
FLASK_DEBUG=false
FLASK_HOST=127.0.0.1
FLASK_PORT=5000
```

### Bước 4: Tạo tài khoản quản trị viên
```powershell
python scripts/create_admin.py --email admin@antiscam.local
```
*(Nhập mật khẩu ẩn qua dòng lệnh; mật khẩu được băm an toàn bằng `werkzeug.security` trước khi lưu vào bảng `admins`.)*

### Bước 5: Chạy ứng dụng web
```powershell
python app.py
```
Sau khi máy chủ khởi động (`Debug mode: off`), mở trình duyệt truy cập:
- **Giao diện người dùng:** `http://127.0.0.1:5000`
- **Cổng quản trị viên:** `http://127.0.0.1:5000/admin`

---

## 5. Chạy bộ kiểm thử tự động

```powershell
python -X utf8 tests/test_full_system.py
```

- Kết quả hiện tại: **23/23 Đạt, 0/23 Không đạt** (`TC-01` đến `TC-23`, bao phủ phân tích tin nhắn, biến thể lách luật, tên miền giả không `http://`, tin OTP/khuyến cáo chính thống, gửi báo cáo che `<PHONE>`, chống trùng `409`, tra cứu SĐT `HMAC-SHA256`, xác thực & quản trị `/admin`, Security Headers, Rate Limit `429`, và `501` cho route chưa triển khai).
- Script tự động dọn sạch toàn bộ bản ghi kiểm thử khỏi PostgreSQL sau khi chạy xong.
