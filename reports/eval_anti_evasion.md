# Báo cáo đối chứng Anti-Evasion v2.2 (`feat/anti-evasion-v2-2`)

- **Thời điểm đánh giá:** `2026-12-11 13:56:30`
- **Nâng cấp chính ở `v2.2` (`scripts/text_normalize.py` & `scanner/message_scanner.py`):**
  - Chuẩn hóa chống lách luật: Unicode NFC, loại bỏ ký tự ẩn zero-width, ghép ký tự tách rời (`O.T.P`, `o-t-p`, `v_c_b`, `n g a n   h a n g`), khử leetspeak theo từ nhưng bảo toàn nguyên vẹn URL/tên miền và số liệu.
  - Tạo song song bản đối chiếu không dấu (`ascii`) cho toàn bộ luật & phân tích cụm hành vi.
  - Nhận diện tên miền biến thể không cần `http://` (bao gồm `[.]`, `(.)`, `hxxp://`, khoảng trắng trước TLD, leetspeak trong tên miền nhái thương hiệu).
  - Chấm điểm theo 4 cụm hành vi (`impersonation`, `urgency_threat`, `lure_greed`, `action_demand`), phân biệt phủ định (`không cung cấp OTP`, `không bấm link lạ`) và đặt Safe-Context Guard bảo vệ tin khuyến cáo an toàn chính thống.
- **Các mốc đối chứng giữ nguyên (từ `reports/eval_hybrid_v2_1.md`):** `Hybrid v1`, `ML v2 đơn lẻ`, `Hybrid v2`, `Hybrid v2.1`.

---

## 1. So sánh trên `dataset_v1/test_real.csv` (`TEST_C`, `n = 50`: 35 scam / 15 normal)

| Phiên bản | Accuracy | Precision | Recall | **F1-score** | TP | TN | FP | FN | Độ trễ TB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Hybrid v1 (Luật cũ + v1)** | 44.00% | 59.46% | 62.86% | **61.11%** | 22 | 0 | 15 | 13 | `0.77 ms` |
| **ML v2 đơn lẻ (dataset_v2)** | 86.00% | 100.00% | 80.00% | **88.89%** | 28 | 15 | 0 | 7 | `1.46 ms` |
| **Hybrid v2 (OR cũ + v2)** | 84.00% | 86.49% | 91.43% | **88.89%** | 32 | 10 | 5 | 3 | `0.84 ms` |
| **Hybrid v2.1 (Luật hành vi + Typosquatting)** | 96.00% | 100.00% | 94.29% | **97.06%** | 33 | 15 | 0 | 2 | `1.54 ms` |
| **Anti-Evasion v2.2 (Khử lách luật + Cụm hành vi)** | 96.00% | 100.00% | 94.29% | **97.06%** | 33 | 15 | 0 | 2 | `1.62 ms` |

---

## 2. So sánh trên `dataset_v2/test_v2.csv` (`n = 384`: 103 scam / 281 normal)

| Phiên bản | Accuracy | Precision | Recall | **F1-score** | TP | TN | FP | FN | Độ trễ TB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Hybrid v1 (Luật cũ + v1)** | 36.20% | 24.28% | 65.05% | **35.36%** | 67 | 72 | 209 | 36 | `0.99 ms` |
| **ML v2 đơn lẻ (dataset_v2)** | 96.88% | 93.33% | 95.15% | **94.23%** | 98 | 274 | 7 | 5 | `1.50 ms` |
| **Hybrid v2 (OR cũ + v2)** | 71.09% | 48.06% | 96.12% | **64.08%** | 99 | 174 | 107 | 4 | `0.98 ms` |
| **Hybrid v2.1 (Luật hành vi + Typosquatting)** | 94.79% | 86.09% | 96.12% | **90.83%** | 99 | 265 | 16 | 4 | `1.93 ms` |
| **Anti-Evasion v2.2 (Khử lách luật + Cụm hành vi)** | 96.09% | 90.74% | 95.15% | **92.89%** | 98 | 271 | 10 | 5 | `1.75 ms` |

- **Điểm nhấn trên `test_v2.csv`:** Giảm báo động giả **FP từ `16` → `10`** (so với `Hybrid v2.1`) và từ `107` → `10` (so với `Hybrid v2` cũ), nâng **Accuracy lên `96.09%`**, **Precision lên `90.74%`** và **F1 lên `92.89%`**.

---

## 3. Kiểm thử chuyên biệt biến thể lách luật & khuyến cáo chính thống (6/6 Đạt)

| Mã | Kịch bản kiểm thử | Kỳ vọng | Kết quả thực tế | Tên miền phát hiện | Trạng thái |
| --- | --- | --- | --- | --- | :---: |
| `EV-01` | Tin lừa đảo ngân hàng viết không dấu hoàn toàn | `DANGER (Banking Scam)` | `DANGER (Banking Scam, score=90)` | `—` | **Đạt** |
| `EV-02` | Lách luật chèn ký tự tách rời (O.T.P, o-t-p, v_c_b, n g a n   h a n g) | `DANGER (Banking Scam)` | `DANGER (Banking Scam, score=95)` | `—` | **Đạt** |
| `EV-03` | Giả danh Công an tách chữ + tên miền biến thể không http:// ([.]) | `DANGER (Authority Scam)` | `DANGER (Authority Scam, score=95)` | `vneid-xacminh.xyz` | **Đạt** |
| `EV-04` | Tên miền biến thể chèn khoảng trắng trước đuôi (.vip) không http:// | `DANGER (Banking Scam)` | `DANGER (Banking Scam, score=95)` | `techcombank.vn-ctt.vip` | **Đạt** |
| `EV-05` | Tin khuyến cáo an toàn chính thống của Công an (không link lạ, không đòi OTP) | `SAFE` | `SAFE (Normal Message, score=10)` | `—` | **Đạt** |
| `EV-06` | Tin OTP ngân hàng thật có khuyến cáo không cung cấp OTP | `SAFE` | `SAFE (Normal Message, score=10)` | `—` | **Đạt** |

## 4. Ca lỗi còn lại trên `TEST_C` (2 ca)

| ID | Loại lỗi | Nhãn thật | Nhóm dự đoán | Risk Score | Tên miền phát hiện | Nội dung rút gọn |
| --- | :---: | :---: | --- | ---: | --- | --- |
| `REAL_007` | **FN** | `scam` | `Normal Message` | 10 | `—` | 8qbet tai khoan moi tao theo link duoi nhan code <MONEY>. Nap dau nhan <MONEY>. Rut k... |
| `REAL_016` | **FN** | `scam` | `Normal Message` | 10 | `—` | Em Yeu Quach Duc Giang Thoi Gian Dang Ky Nhan <MONEY> Cua Quy Khach Sap Het Han, Truy... |

## 5. Tóm tắt ca lỗi trên `test_v2.csv` (FP = 10, FN = 5)

Hiển thị tối đa 8 ca tiêu biểu:

| ID | Loại lỗi | Nhãn thật | Nhóm dự đoán | Nội dung rút gọn |
| --- | :---: | :---: | --- | --- |
| `V2_02381` | **FN** | `scam` | `Normal Message` | [VPBank] Để hủy giao dịch đáng ngờ, vui lòng đọc mã xác thực 6 số vừa gửi cho nhân vi... |
| `V2_00207` | **FP** | `normal` | `AI Suspicious Message` | (RB ESPORT) <NUMBER> la ma xac minh cua ban tai website http://www.rbesportvn.com/ . |
| `V2_02555` | **FN** | `scam` | `Normal Message` | Sinh viên cần có số dư tối thiểu từ 500 triệu đồng đến 3 tỉ đồng trong tài khoản ngân... |
| `V2_00609` | **FP** | `normal` | `AI Suspicious Message` | Đăng ký nhận <MONEY>, chơi game ngắm gái đẹp, website: https://<NUMBER>.vip |
| `V2_00230` | **FP** | `normal` | `AI Suspicious Message` | 0381000477878 Ngân hàng vietcombank, <NAME> <MONEY> |
| `V2_02549` | **FN** | `scam` | `Normal Message` | Tin cực vui cho mọi người, bên em hỗ trợ lấy nhanh BHXH trước hạn, ngừng tham gia 8 t... |
| `V2_00867` | **FP** | `normal` | `AI Suspicious Message` | Dang ky <MONEY>,Tai App nhan <MONEY>,Khuyen mai nap dau 100% Lixi moi ngay <MONEY> VI... |
| `V2_01457` | **FP** | `normal` | `AI Suspicious Message` | Chuc mung Quy khach da dang ky thanh cong Tai khoan Ngan hang dien tu Techcombank. So... |
