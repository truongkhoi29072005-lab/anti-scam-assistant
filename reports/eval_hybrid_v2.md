# Báo cáo đánh giá hệ kết hợp sau nâng cấp: `Hybrid v2` (`Luật + model_v2 @ 0.45`)

- **Thời điểm đánh giá:** `2026-12-11 11:17:58`
- **Cấu hình sản phẩm hiện tại (`scanner/message_scanner.py`):** `51` từ khóa (`5` nhóm) + `20` `suspicious_patterns` **HOẶC** `model/v2/model_v2.joblib` (`AI_THRESHOLD = 0.35`).
- **Mốc đối chứng cũ (không ghi đè):** `Hybrid v1` (`Luật + model/v1/model_v1.joblib` @ `0.35`, lưu nguyên tại `reports/eval_test_c.md`).

---

## 1. So sánh trên `dataset_v1/test_real.csv` (`TEST_C`, `n = 50`: 35 scam / 15 normal)

| Hệ thống | Accuracy | Precision | Recall | **F1-score** | TP | TN | FP | FN | Độ trễ TB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Hybrid v1 (Luật + v1 @ 0.35)** | 44.00% | 59.46% | 62.86% | **61.11%** | 22 | 0 | 15 | 13 | `0.77 ms` |
| **ML v2 đơn lẻ (@ 0.35)** | 86.00% | 100.00% | 80.00% | **88.89%** | 28 | 15 | 0 | 7 | `1.46 ms` |
| **Hybrid v2 (Luật + v2 @ 0.35)** | 84.00% | 86.49% | 91.43% | **88.89%** | 32 | 10 | 5 | 3 | `0.84 ms` |

- **Cải thiện `Hybrid v2` so với `Hybrid v1` trên `TEST_C`:** Accuracy **`+40.00` điểm %**, Precision **`+27.03` điểm %**, Recall **`+28.57` điểm %**, F1 **`+27.78` điểm %** (FP giảm từ `15` → `5`, FN giảm từ `13` → `3`).

---

## 2. So sánh trên `dataset_v2/test_v2.csv` (`n = 384`: 103 scam / 281 normal)

| Hệ thống | Accuracy | Precision | Recall | **F1-score** | TP | TN | FP | FN | Độ trễ TB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Hybrid v1 (Luật + v1 @ 0.35)** | 36.20% | 24.28% | 65.05% | **35.36%** | 67 | 72 | 209 | 36 | `0.99 ms` |
| **ML v2 đơn lẻ (@ 0.35)** | 96.88% | 93.33% | 95.15% | **94.23%** | 98 | 274 | 7 | 5 | `1.50 ms` |
| **Hybrid v2 (Luật + v2 @ 0.35)** | 71.09% | 48.06% | 96.12% | **64.08%** | 99 | 174 | 107 | 4 | `0.98 ms` |

- **Cải thiện `Hybrid v2` so với `Hybrid v1` trên `test_v2.csv`:** Accuracy **`+34.90` điểm %**, F1 **`+28.72` điểm %** (FP giảm từ `209` → `107`, FN giảm từ `36` → `4`).

---

## 3. Phân tích các ca lỗi còn lại của `Hybrid v2` trên `TEST_C`

Tổng số ca dự đoán sai của `Hybrid v2` trên `TEST_C`: **8** (FP = 5, FN = 3).

| ID | Loại lỗi | Nhãn thật | Nhóm dự đoán (`scan_message`) | Risk Score | Nội dung rút gọn |
| --- | :---: | :---: | --- | ---: | --- |
| `REAL_005` | **FP** | `normal` | `Job Scam` | 85 | [TB] ĐÓN NĂM MỚI - KHUYẾN MẠI MỚI! Tặng 20% giá trị tất cả thẻ nạp vào tài khoản viễn t... |
| `REAL_015` | **FP** | `normal` | `Banking Scam` | 85 | Ma OTP xac thuc GD la <NUMBER>, hieu luc <TIME>. Chi tiet GD: Chuyen khoan nhanh qua so... |
| `REAL_016` | **FN** | `scam` | `Normal Message` | 10 | Em Yeu Quach Duc Giang Thoi Gian Dang Ky Nhan <MONEY> Cua Quy Khach Sap Het Han, Truy C... |
| `REAL_023` | **FN** | `scam` | `Normal Message` | 10 | TẮT VĨNH VIỄN. Xác thực WhatsApp <TIME>, không làm là MẤT whastxpp.vip |
| `REAL_028` | **FP** | `normal` | `Banking Scam` | 85 | Doi thanh cong <POINT> tieu dung Viettel++ thanh 20 MB Data de Quy khach trai nghiem di... |
| `REAL_030` | **FP** | `normal` | `Banking Scam` | 85 | Doi thanh cong <POINT> tieu dung Viettel++ thanh 30 MB Data de Quy khach trai nghiem di... |
| `REAL_040` | **FP** | `normal` | `Banking Scam` | 85 | Doi thanh cong <POINT> tieu dung Viettel++ thanh 20 MB Data de Quy khach trai nghiem di... |
| `REAL_042` | **FN** | `scam` | `Normal Message` | 10 | VNPT: Quy khach co 6.<POINT> thuong sap het han hom nay. Hay doi diem tai vnptdiem.com ... |

### Nhận xét chuyên sâu (`ML v2` vs `Hybrid v2`)
- Khi ghép thêm tầng Luật cũ (`51` từ khóa không dấu) bằng phép `OR`, **Recall tăng rõ rệt** (trên `TEST_C`: `ML v2` bắt `28/35` = `80.00%` → `Hybrid v2` bắt tới **`32/35` = `91.43%`**) nhờ tầng Luật bắt thêm các mẫu chứa link `.icu`/`.vip` hoặc từ khóa lừa đảo mà `ML v2` dưới ngưỡng `0.45`.
- Ngược lại, các ca **FP** còn lại trong `Hybrid v2` (`5` ca trên `TEST_C`, `107` ca trên `test_v2`) chủ yếu xuất phát từ **tầng Luật tĩnh** (từ khóa `otp`, `tai khoan` khớp trên tin OTP giao dịch thật hoặc tin nhà mạng Viettel++), trong khi riêng `ML v2` đã giảm FP về `0` trên `TEST_C` và chỉ `9` trên `test_v2`. Đây là căn cứ định lượng rõ ràng để bước tiếp theo tinh gọn lại bộ từ khóa tĩnh hoặc chuyển từ phép `OR` cứng sang kết hợp trọng số.
