# Báo cáo đo độ trễ và kiểm thử chức năng (`model_v1` + luật)

## 1. Môi trường thực thi
- **CPU**: `11th Gen Intel(R) Core(TM) i7-11800H @ 2.30GHz` (8 nhân, 16 luồng; `Intel64 Family 6 Model 141 Stepping 1, GenuineIntel`)
- **Hệ điều hành**: `Windows-11-10.0.26300-SP0`
- **Python**: `3.14.3` (64-bit, `[MSC v.1944 64 bit (AMD64)]`)
- **Mô hình & ngưỡng**: [`model/v1/model_v1.joblib`](file:///D:/scam-project/model/v1/model_v1.joblib), ngưỡng `0.35`
- **Hàm kiểm thử**: [`analyze_message`](file:///D:/scam-project/tests/benchmark_and_functional.py#L22-L37) (gọi [`scan_message`](file:///D:/scam-project/scanner/message_scanner.py#L48-L311) ở chế độ luật thuần `model=None` và `model_v1.predict_proba` trên văn bản chuẩn hóa bằng [`norm`](file:///D:/scam-project/scripts/text_normalize.py#L7-L10))
- **Tập mẫu đo độ trễ**: 50 tin nhắn lấy ngẫu nhiên từ `TEST_A` trong [`dataset_v1/splits.csv`](file:///D:/scam-project/dataset_v1/splits.csv) (`seed=42`, `np.random.RandomState(42)`)

## 2. Kết quả đo độ trễ (ms)
Trước khi đo chính thức có 1 lần gọi làm nóng (warm-up, không tính giờ). Đo đồng thời 1 vòng đơn (50 lần gọi) và 10 vòng lặp (10 × 50 = 500 lần gọi):

| Chế độ đo | Số lần chạy | Trung bình (ms) | Trung vị (ms) | p95 (ms) | Nhỏ nhất (ms) | Lớn nhất (ms) |
|---|---:|---:|---:|---:|---:|---:|
| **Kết hợp (luật + ML v1), 1 vòng** | **50** | **1.3447** | **1.3167** | **1.5527** | 1.2130 | 1.7291 |
| **Kết hợp (luật + ML v1), 10 vòng** | **500** | **1.3366** | **1.3224** | **1.5200** | 1.1195 | 1.8441 |
| *— Thành phần luật (`scan_message`, `model=None`)* | *500* | *0.0253* | *0.0248* | *0.0350* | *0.0150* | *0.0516* |
| *— Thành phần học máy (`model_v1.predict_proba`)* | *500* | *1.3109* | *1.2980* | *1.4838* | *1.0988* | *1.8160* |

## 3. Báo cáo tổng hợp kiểm thử chức năng
Chi tiết 5 ca kiểm thử lấy từ `dataset_v1/splits.csv` được lưu tại [`tests/test_cases_functional.md`](file:///D:/scam-project/tests/test_cases_functional.md):

- **Số ca Đạt**: **5 / 5** (`TC-01`, `TC-02`, `TC-03`, `TC-04`, `TC-05`)
- **Số ca Không đạt**: **0 / 5**

### Các lỗi và vấn đề tích hợp ghi nhận được (không sửa mã nguồn gốc)
1. **Lỗi không tương thích khi gán trực tiếp `model_v1.joblib` vào [`scanner/message_scanner.py`](file:///D:/scam-project/scanner/message_scanner.py)**:
   - Tại dòng 248 của `scanner/message_scanner.py`, nhánh AI kiểm tra `prediction == "scam"` (kiểu chuỗi), `probability > 0.90`, và `len(message_lower.split()) > 5`, trong khi `model_v1.joblib` trả nhãn số nguyên (`0`/`1`) và dùng ngưỡng `0.35`. Ngoài ra `scan_message` truyền văn bản đã thay leetspeak (`clean_text`) vào mô hình thay vì `norm(text)`.
   - Khi kiểm tra thử bằng cách đặt `ms.model = model_v1` và gọi trực tiếp `ms.scan_message` trên một tin lừa đảo `TEST_A` bị luật bỏ sót (`ml_prob = 0.7128`), hàm trả về `safe=True`, `status=SAFE` (bỏ sót ca dương tính).
2. **Đường dẫn mô hình trong [`scanner/message_scanner.py`](file:///D:/scam-project/scanner/message_scanner.py) và [`app.py`](file:///D:/scam-project/app.py) vẫn là mô hình cũ**:
   - `scanner/message_scanner.py` (dòng 6) và `app.py` (dòng 26) đều nạp `"model/model.pkl"` (bản cũ) thay vì `"model/v1/model_v1.joblib"`; `app.py` (dòng 196) cũng kiểm tra `prediction == "scam"` và chưa gọi `scanner/message_scanner.py`.
3. **Khả năng phát hiện riêng của `model_v1` ở ca ngân hàng giả & giao hàng giả**:
   - Ở `TC-04` (`ml_prob=0.2314`) và `TC-05` (`ml_prob=0.2496`), riêng học máy dưới ngưỡng `0.35` cho kết quả âm tính; kết quả tổng hợp chỉ đạt nhờ nhánh luật bắt được các từ khóa `Banking Scam` và `Fake Delivery Scam`.
