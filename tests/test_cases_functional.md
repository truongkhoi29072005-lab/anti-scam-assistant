# Ca kiểm thử chức năng phân tích tin nhắn (Luật + Học máy `model_v1`, ngưỡng `0.35`)

- **Script chạy kiểm thử**: [`tests/benchmark_and_functional.py`](file:///D:/scam-project/tests/benchmark_and_functional.py) (`analyze_message`: kết hợp [`scan_message`](file:///D:/scam-project/scanner/message_scanner.py#L48-L311) với `model=None` cho phần luật và [`model_v1.joblib`](file:///D:/scam-project/model/v1/model_v1.joblib) với ngưỡng `0.35` trên văn bản chuẩn hóa bằng [`norm`](file:///D:/scam-project/scripts/text_normalize.py#L7-L10)).
- **Nguồn đầu vào**: lấy nguyên văn từ [`dataset_v1/splits.csv`](file:///D:/scam-project/dataset_v1/splits.csv) (đã kiểm tra khớp chuỗi và nhãn trong script).

| ID | Mô tả | Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đạt/Không đạt |
|---|---|---|---|---|---|
| `TC-01` | Tin bình thường ngắn (`TEST_A` / `vi_dataset.csv`, `label=0`) | `Bạn sống ở số nào?` | An toàn (`is_scam=False`, `SAFE`) | `status=SAFE`, `is_scam=False`; luật: `safe=True`, `risk_score=10`, `category=Normal Message`; học máy: `ml_prob=0.1496` (< `0.35`, `ml_flag=False`); thời gian: `1.609 ms` | **Đạt** |
| `TC-02` | Tin bình thường giao tiếp hằng ngày (`TEST_B` / `social_media_scam.csv`, `label=0`) | `Mai đi học lúc 7 giờ nhé` | An toàn (`is_scam=False`, `SAFE`) | `status=SAFE`, `is_scam=False`; luật: `safe=True`, `risk_score=10`, `category=Normal Message`; học máy: `ml_prob=0.0081` (< `0.35`, `ml_flag=False`); thời gian: `1.325 ms` | **Đạt** |
| `TC-03` | Tin lừa đảo nhóm trúng thưởng (`TEST_B` / `facebook_scam.csv`, `label=1`) | `Trúng thưởng iPhone click ngay` | Lừa đảo (`is_scam=True`, `DANGER`/`WARNING`) | `status=DANGER`, `is_scam=True`; luật: `safe=False`, `risk_score=85`, `category=Prize Scam`; học máy: `ml_prob=0.6838` (>= `0.35`, `ml_flag=True`); thời gian: `1.297 ms` | **Đạt** |
| `TC-04` | Tin lừa đảo nhóm ngân hàng giả (`TEST_B` / `final_vietnamese_scam_50k.csv`, `label=1`) | `MB Bank tài khoản của bạn bị khóa nhập OTP để mở lại` | Lừa đảo (`is_scam=True`, `DANGER`/`WARNING`) | `status=DANGER`, `is_scam=True`; luật: `safe=False`, `risk_score=85`, `category=Banking Scam`; học máy: `ml_prob=0.2314` (< `0.35`, `ml_flag=False`); thời gian: `1.342 ms` | **Đạt** |
| `TC-05` | Tin lừa đảo nhóm giao hàng giả (`TEST_B` / `final_vietnamese_scam_50k.csv`, `label=1`) | `Đơn hàng của bạn chưa thanh toán phí ship` | Lừa đảo (`is_scam=True`, `DANGER`/`WARNING`) | `status=DANGER`, `is_scam=True`; luật: `safe=False`, `risk_score=85`, `category=Fake Delivery Scam`; học máy: `ml_prob=0.2496` (< `0.35`, `ml_flag=False`); thời gian: `1.361 ms` | **Đạt** |

## Tóm tắt chạy thực tế
- **Tổng số ca kiểm thử**: 5 (`TC-01` đến `TC-05`).
- **Số ca Đạt**: **5** (`TC-01`, `TC-02`, `TC-03`, `TC-04`, `TC-05`).
- **Số ca Không đạt**: **0**.
- **Ghi chú thành phần**: Trên `TC-04` và `TC-05`, riêng `model_v1` cho xác suất dưới ngưỡng `0.35` (`0.2314` và `0.2496`), nhưng hệ thống kết hợp vẫn gắn cờ `DANGER` nhờ bộ luật (`Banking Scam` và `Fake Delivery Scam`).

---

## Chạy lại qua Flask endpoint `POST /analyze-content` (sau khi tích hợp `model_v1` vào `scanner` và `app.py`)
- **Script chạy**: [`tests/run_step4_checks.py`](file:///D:/scam-project/tests/run_step4_checks.py) (`app.test_client().post("/analyze-content", json={"message": ...})`).

| ID | Mô tả | Đầu vào | Kết quả mong đợi | Kết quả thực tế qua endpoint | Đạt/Không đạt |
|---|---|---|---|---|---|
| `TC-01` | Tin bình thường ngắn (`TEST_A` / `vi_dataset.csv`, `label=0`) | `Bạn sống ở số nào?` | An toàn (`is_scam=False`, `SAFE`) | `HTTP 200`, `status=SAFE`, `safe=True`, `risk_score=10`, `category=Normal Message`, `matched_category=None`, `risks=[]`, `dt=2.037 ms` | **Đạt** |
| `TC-02` | Tin bình thường giao tiếp hằng ngày (`TEST_B` / `social_media_scam.csv`, `label=0`) | `Mai đi học lúc 7 giờ nhé` | An toàn (`is_scam=False`, `SAFE`) | `HTTP 200`, `status=SAFE`, `safe=True`, `risk_score=10`, `category=Normal Message`, `matched_category=None`, `risks=[]`, `dt=1.574 ms` | **Đạt** |
| `TC-03` | Tin lừa đảo nhóm trúng thưởng (`TEST_B` / `facebook_scam.csv`, `label=1`) | `Trúng thưởng iPhone click ngay` | Lừa đảo (`is_scam=True`, `DANGER`/`WARNING`) | `HTTP 200`, `status=DANGER`, `safe=False`, `risk_score=85`, `category=Prize Scam`, `matched_category=Prize Scam`, `risks=['Phát hiện dấu hiệu đáng ngờ (Prize Scam)']`, `dt=0.261 ms` | **Đạt** |
| `TC-04` | Tin lừa đảo nhóm ngân hàng giả (`TEST_B` / `final_vietnamese_scam_50k.csv`, `label=1`) | `MB Bank tài khoản của bạn bị khóa nhập OTP để mở lại` | Lừa đảo (`is_scam=True`, `DANGER`/`WARNING`) | `HTTP 200`, `status=DANGER`, `safe=False`, `risk_score=85`, `category=Banking Scam`, `matched_category=Banking Scam`, `risks=['Phát hiện dấu hiệu đáng ngờ (Banking Scam)']`, `dt=0.349 ms` | **Đạt** |
| `TC-05` | Tin lừa đảo nhóm giao hàng giả (`TEST_B` / `final_vietnamese_scam_50k.csv`, `label=1`) | `Đơn hàng của bạn chưa thanh toán phí ship` | Lừa đảo (`is_scam=True`, `DANGER`/`WARNING`) | `HTTP 200`, `status=DANGER`, `safe=False`, `risk_score=85`, `category=Fake Delivery Scam`, `matched_category=Fake Delivery Scam`, `risks=['Phát hiện dấu hiệu đáng ngờ (Fake Delivery Scam)']`, `dt=0.226 ms` | **Đạt** |

- **Tổng hợp qua endpoint**: **5 / 5 Đạt**, **0 / 5 Không đạt**.

