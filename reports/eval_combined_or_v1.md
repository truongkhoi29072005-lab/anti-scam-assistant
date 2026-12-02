# Báo cáo đánh giá quy tắc kết hợp (OR): Luật + `model_v1` (ngưỡng `0.35`)

> **Lưu ý phương pháp**: Đây là kết quả của **quy tắc kết hợp (OR) đã định trước** (gắn cờ nếu luật khớp `matched_category` / `risk_score >= 60` **HOẶC** xác suất lớp lừa đảo từ `model/v1/model_v1.joblib` >= `0.35` đọc từ [`reports/threshold_cv_v1_final.json`](file:///D:/scam-project/reports/threshold_cv_v1_final.json)), **không tối ưu hay chọn lại ngưỡng trên các tập kiểm thử**. Quy tắc OR này là quy tắc mới chưa được đánh giá trước thời điểm tích hợp vào [`scanner/message_scanner.py`](file:///D:/scam-project/scanner/message_scanner.py).

## 1. Cấu hình thực thi
- **Hàm đánh giá**: [`scan_message`](file:///D:/scam-project/scanner/message_scanner.py#L48-L330) trong `scanner/message_scanner.py`.
- **Mô hình**: [`model/v1/model_v1.joblib`](file:///D:/scam-project/model/v1/model_v1.joblib) với chuẩn hóa đầu vào [`norm`](file:///D:/scam-project/scripts/text_normalize.py#L7-L10).
- **Ngưỡng AI**: `0.35` (`chosen_threshold` đọc từ `reports/threshold_cv_v1_final.json`).
- **Quyết định nhị phân**: `1` nếu `not res["safe"]`, `0` nếu `res["safe"]`.

## 2. Kết quả đánh giá trên `TEST_A`, `TEST_B` và `reports/test_d_dedup.csv`

| Tập dữ liệu | Tổng mẫu (n) | Số mẫu `0` / `1` | Precision | Recall | F1 | TP | FP | FN | TN |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| **`TEST_A`** (`dataset_v1/splits.csv`) | 860 | 764 / 96 | **0.8681** | **0.8229** | **0.8449** | 79 | 12 | 17 | 752 |
| **`TEST_B`** (`dataset_v1/splits.csv`) | 178 | 32 / 146 | **0.9625** | **0.5274** | **0.6814** | 77 | 3 | 69 | 29 |
| **`TEST_D dedup`** (`reports/test_d_dedup.csv`) | 2,296 | 1,612 / 684 | **0.2629** | **0.6345** | **0.3717** | 434 | 1,217 | 250 | 395 |

## 3. Phân bố nhãn phân loại (`category`) do `scan_message` trả về
- **`TEST_A`**: `Normal Message`: 769, `AI Suspicious Message`: 90, `Prize Scam`: 1.
- **`TEST_B`**: `Normal Message`: 98, `AI Suspicious Message`: 23, `Job Scam`: 23, `Banking Scam`: 16, `Prize Scam`: 7, `Fake Delivery Scam`: 6, `Phishing Scam`: 5.
- **`TEST_D dedup`**: `AI Suspicious Message`: 922, `Normal Message`: 645, `Banking Scam`: 249, `Job Scam`: 149, `Prize Scam`: 135, `Suspicious Message`: 97, `Fake Delivery Scam`: 70, `Phishing Scam`: 29.
