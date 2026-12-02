# Trợ lý chống lừa đảo (Anti-Scam Assistant)

Ứng dụng web Flask phân tích tin nhắn tiếng Việt có dấu hiệu lừa đảo (kết hợp bộ luật trong `scanner/message_scanner.py` và mô hình `model/v1/model_v1.joblib`, ngưỡng CV `0.35`) kèm nền tảng lưu trữ nhật ký kiểm tra ẩn danh trên PostgreSQL (không lưu văn bản gốc của người dùng).

## 1. Cài đặt Python và thư viện
- Yêu cầu Python 3.10+ (dự án đang chạy và kiểm thử trên Python 3.14).
- Tạo môi trường ảo (khuyến nghị) và cài thư viện từ `requirements.txt`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 2. Cài đặt PostgreSQL và tạo cơ sở dữ liệu
1. Cài đặt PostgreSQL (khuyến nghị PostgreSQL 16/17) và đảm bảo dịch vụ PostgreSQL đang chạy.
2. Tạo database `anti_scam` bằng `psql` (thay `postgres` bằng tài khoản quản trị của bạn):

```powershell
psql -U postgres -c "CREATE DATABASE anti_scam;"
```

## 3. Chạy schema khởi tạo bảng (`db/schema.sql`)
Chạy file schema để tạo 4 bảng (`scam_categories`, `checks`, `reports`, `admins`) và dữ liệu mặc định cho 5 nhóm lừa đảo:

```powershell
psql -U postgres -d anti_scam -f db/schema.sql
```

## 4. Tạo file `.env` từ `.env.example`
Sao chép `.env.example` thành `.env` và điền thông tin kết nối PostgreSQL thực tế (không commit file `.env` lên Git):

```powershell
Copy-Item .env.example .env
```

Ví dụ nội dung `.env`:
```env
DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/anti_scam
```

## 5. Chạy ứng dụng Flask

```powershell
python app.py
```

Ứng dụng chạy mặc định tại `http://127.0.0.1:5000`.

## 6. Kiểm thử nhanh với `curl`

```bash
curl -X POST http://127.0.0.1:5000/analyze-content \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"MB Bank tài khoản của bạn bị khóa nhập OTP để mở lại\"}"
```

Hoặc trên PowerShell:
```powershell
curl.exe -X POST http://127.0.0.1:5000/analyze-content -H "Content-Type: application/json" -d "{\"message\":\"MB Bank tai khoan cua ban bi khoa nhap OTP de mo lai\"}"
```
