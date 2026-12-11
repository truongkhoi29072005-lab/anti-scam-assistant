# Báo cáo đối chứng 4 phiên bản: `Hybrid v2.1` (Behavioral Anti-Scam Engine)

- **Thời điểm đánh giá:** `2026-12-11 12:01:13`
- **Cấu hình `Hybrid v2.1` (`scanner/message_scanner.py`):** Phân tách tín hiệu ngữ cảnh yếu vs Luật hành vi mạnh (6 nhóm gồm `Authority Scam`), bộ phát hiện tên miền giả mạo không cần `http://` (`suspicious_domains`), Safe-Context Guard cho tin OTP/nhà mạng thật, phân tích 5 nhóm chiêu thức tâm lý (`scam_tactics`) và `model/v2/model_v2.joblib` (`AI_THRESHOLD = 0.35`).
- **Các mốc đối chứng giữ nguyên (từ `reports/eval_hybrid_v2.md`):** `Hybrid v1`, `ML v2 đơn lẻ`, `Hybrid v2 (OR cũ)`.

---

## 1. Bảng so sánh 4 phiên bản trên `dataset_v1/test_real.csv` (`TEST_C`, `n = 50`: 35 scam / 15 normal)

| Phiên bản | Accuracy | Precision | Recall | **F1-score** | TP | TN | FP | FN | Độ trễ TB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Hybrid v1 (Luật cũ + v1)** | 44.00% | 59.46% | 62.86% | **61.11%** | 22 | 0 | 15 | 13 | `0.77 ms` |
| **ML v2 đơn lẻ (dataset_v2)** | 86.00% | 100.00% | 80.00% | **88.89%** | 28 | 15 | 0 | 7 | `1.46 ms` |
| **Hybrid v2 (OR cũ + v2)** | 84.00% | 86.49% | 91.43% | **88.89%** | 32 | 10 | 5 | 3 | `0.84 ms` |
| **Hybrid v2.1 (Luật hành vi + Typosquatting)** | 96.00% | 100.00% | 94.29% | **97.06%** | 33 | 15 | 0 | 2 | `1.54 ms` |

- **Điểm nhấn trên `TEST_C`:** `Hybrid v2.1` giảm **FP từ `5` → `0`** (giảm `15 → 0` so với v1), nâng **Precision lên `100.00%`**, **Recall lên `94.29%`**, **Accuracy lên `96.00%`** và **F1 lên `97.06%`** (vượt cả `ML v2 đơn lẻ` lẫn `Hybrid v2` cũ).

---

## 2. Bảng so sánh 4 phiên bản trên `dataset_v2/test_v2.csv` (`n = 384`: 103 scam / 281 normal)

| Phiên bản | Accuracy | Precision | Recall | **F1-score** | TP | TN | FP | FN | Độ trễ TB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Hybrid v1 (Luật cũ + v1)** | 36.20% | 24.28% | 65.05% | **35.36%** | 67 | 72 | 209 | 36 | `0.99 ms` |
| **ML v2 đơn lẻ (dataset_v2)** | 96.88% | 93.33% | 95.15% | **94.23%** | 98 | 274 | 7 | 5 | `1.50 ms` |
| **Hybrid v2 (OR cũ + v2)** | 71.09% | 48.06% | 96.12% | **64.08%** | 99 | 174 | 107 | 4 | `0.98 ms` |
| **Hybrid v2.1 (Luật hành vi + Typosquatting)** | 94.79% | 86.09% | 96.12% | **90.83%** | 99 | 265 | 16 | 4 | `1.93 ms` |

- **Điểm nhấn trên `test_v2.csv`:** `Hybrid v2.1` giảm **FP từ `107` → `16`** (giảm **`85.0%`** báo động giả so với `Hybrid v2`), nâng **Accuracy từ `71.09%` → `94.79%`** và **F1 từ `64.08%` → `90.83%`** trong khi giữ nguyên đỉnh **Recall `96.12%`**.

---

## 3. Phân tích các ca lỗi còn lại của `Hybrid v2.1` trên `TEST_C` (2 ca)

| ID | Loại lỗi | Nhãn thật | Nhóm dự đoán | Risk Score | Tên miền phát hiện | Nội dung rút gọn |
| --- | :---: | :---: | --- | ---: | --- | --- |
| `REAL_007` | **FN** | `scam` | `Normal Message` | 10 | `—` | 8qbet tai khoan moi tao theo link duoi nhan code <MONEY>. Nap dau nhan <MONEY>. Rut k... |
| `REAL_016` | **FN** | `scam` | `Normal Message` | 10 | `—` | Em Yeu Quach Duc Giang Thoi Gian Dang Ky Nhan <MONEY> Cua Quy Khach Sap Het Han, Truy... |

## 4. Tóm tắt số ca lỗi của `Hybrid v2.1` trên `test_v2.csv` (FP = 16, FN = 4)

Hiển thị 8 ca tiêu biểu:

| ID | Loại lỗi | Nhãn thật | Nhóm dự đoán | Nội dung rút gọn |
| --- | :---: | :---: | --- | --- |
| `V2_00207` | **FP** | `normal` | `AI Suspicious Message` | (RB ESPORT) <NUMBER> la ma xac minh cua ban tai website http://www.rbesportvn.com/ . |
| `V2_02555` | **FN** | `scam` | `Normal Message` | Sinh viên cần có số dư tối thiểu từ 500 triệu đồng đến 3 tỉ đồng trong tài khoản ngân... |
| `V2_00041` | **FP** | `normal` | `Authority Scam` | [TB] Phòng Cảnh sát giao thông đường bộ - đường sắt Công an Thành phố Hồ Chí Minh khu... |
| `V2_00609` | **FP** | `normal` | `AI Suspicious Message` | Đăng ký nhận <MONEY>, chơi game ngắm gái đẹp, website: https://<NUMBER>.vip |
| `V2_00230` | **FP** | `normal` | `AI Suspicious Message` | 0381000477878 Ngân hàng vietcombank, <NAME> <MONEY> |
| `V2_01399` | **FP** | `normal` | `Banking Scam` | OTP cua Quy Khach la: 12731095. Ma xac thuc giao dich tren vi co hieu luc trong vong ... |
| `V2_00005` | **FP** | `normal` | `Authority Scam` | Xác thực NGAY để không bị TẠM NGỪNG dịch vụ data! - Truy cập https://viettel.vn/xacth... |
| `V2_02549` | **FN** | `scam` | `Normal Message` | Tin cực vui cho mọi người, bên em hỗ trợ lấy nhanh BHXH trước hạn, ngừng tham gia 8 t... |
