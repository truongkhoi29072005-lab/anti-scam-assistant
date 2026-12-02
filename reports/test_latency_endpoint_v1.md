# Báo cáo đo độ trễ và kiểm thử qua Flask endpoint (`POST /analyze-content`)

## 1. Môi trường và thiết lập đo
- **CPU**: `11th Gen Intel(R) Core(TM) i7-11800H @ 2.30GHz` (8 nhân, 16 luồng)
- **Hệ điều hành**: `Windows-11-10.0.26300-SP0`
- **Python**: `3.14.3` (64-bit)
- **Endpoint kiểm thử**: `POST /analyze-content` qua `app.test_client()` ([`app.py`](file:///D:/scam-project/app.py)), gọi [`scan_message`](file:///D:/scam-project/scanner/message_scanner.py#L48-L330) với `model/v1/model_v1.joblib` và `AI_THRESHOLD = 0.35` (từ `reports/threshold_cv_v1_final.json`).
- **Tập mẫu**: 50 tin lấy ngẫu nhiên từ `TEST_A` trong [`dataset_v1/splits.csv`](file:///D:/scam-project/dataset_v1/splits.csv) (`seed=42`, `np.random.RandomState(42)`).
- **Script kiểm thử**: [`tests/run_step4_checks.py`](file:///D:/scam-project/tests/run_step4_checks.py).

## 2. Kết quả độ trễ `POST /analyze-content` (ms)
Trước khi đo có 1 request làm nóng (warm-up, HTTP 200). Thực hiện 1 vòng đơn (50 lần gọi) và 10 vòng lặp (10 × 50 = 500 lần gọi):

| Chế độ đo | Số lần gọi | Trung bình (ms) | Trung vị (ms) | p95 (ms) | Nhỏ nhất (ms) | Lớn nhất (ms) |
|---|---:|---:|---:|---:|---:|---:|
| **Flask `POST /analyze-content` (1 vòng)** | **50** | **1.5273** | **1.5023** | **1.6806** | 1.3860 | 1.7795 |
| **Flask `POST /analyze-content` (10 vòng)** | **500** | **1.5841** | **1.5165** | **2.1678** | 1.3677 | 2.7270 |

## 3. Kết quả chạy lại 5 ca kiểm thử chức năng qua `POST /analyze-content`
Chi tiết được cập nhật tại [`tests/test_cases_functional.md`](file:///D:/scam-project/tests/test_cases_functional.md) (giữ nguyên toàn bộ `Kết quả mong đợi`):

| ID | HTTP | Trạng thái (`status`, `safe`, `risk_score`) | `category` / `matched_category` | Thời gian (ms) | Đạt/Không đạt |
|---|---|---|---|---:|---|
| `TC-01` | 200 | `SAFE`, `safe=True`, `risk_score=10` | `Normal Message` / `None` | 2.037 | **Đạt** |
| `TC-02` | 200 | `SAFE`, `safe=True`, `risk_score=10` | `Normal Message` / `None` | 1.574 | **Đạt** |
| `TC-03` | 200 | `DANGER`, `safe=False`, `risk_score=85` | `Prize Scam` / `Prize Scam` | 0.261 | **Đạt** |
| `TC-04` | 200 | `DANGER`, `safe=False`, `risk_score=85` | `Banking Scam` / `Banking Scam` | 0.349 | **Đạt** |
| `TC-05` | 200 | `DANGER`, `safe=False`, `risk_score=85` | `Fake Delivery Scam` / `Fake Delivery Scam` | 0.226 | **Đạt** |

- **Tổng hợp**: **5 / 5 Đạt**, **0 / 5 Không đạt**.
- Ghi chú quan sát thời gian: ở `TC-03`, `TC-04`, `TC-05`, nhánh luật khớp trước nên trả về ngay (`0.226–0.349 ms`) mà không chạy tới `model_v1.predict_proba`.
