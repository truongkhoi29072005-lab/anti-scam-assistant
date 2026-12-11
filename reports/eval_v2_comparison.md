# Báo cáo đối chứng mô hình `model/v1` vs `model/v2` (Dữ liệu sạch Spam `dataset_v2`)

- **Thời điểm thực hiện:** `2026-12-11 11:17:54`
- **Kiến trúc lõi (giống nhau 100% để đối chứng công bằng):** `TF-IDF (char_wb, ngram 2–5, min_df=2, sublinear_tf=True)` + `CalibratedClassifierCV(cv=3, LinearSVC(class_weight='balanced', random_state=42))`
- **`model/v1`:** Huấn luyện trên `dataset_v1/splits.csv` (`TRAIN = 3.438`, nguồn SMS dịch máy `vi_dataset.csv`), ngưỡng đóng băng **`0.35`**.
- **`model/v2`:** Huấn luyện trên `dataset_v2/train_v2.csv` (`2289` mẫu Việt Nam thật, sạch spam quảng cáo, 0% trùng `TEST_C`), ngưỡng tối ưu trên `val_v2.csv` (**`0.35`**, Val F1 = **`0.9652`**).

---

## 1. Tóm tắt quy mô bộ dữ liệu sạch `dataset_v2/`

- Tổng dòng thô VNSCAM (`tin_nhan_lua_dao_vi_full.jsonl`): `7,099`
- Loại bỏ nguồn `kaggle_vi_sms` (dịch máy & trùng `TEST_A`): `-4,479`
- Loại bỏ `quang_cao_rac` + quảng cáo/KM thuần túy khỏi lớp `scam`: `-14` / `-1`
- Bổ sung trích dẫn nguyên văn crawl công khai (`crawled_scam_quotes.csv`): `+0`
- Loại trùng lặp nội bộ / mâu thuẫn nhãn: `-0` / `-0`
- Loại toàn bộ mẫu trùng với `dataset_v1/test_real.csv` (`TEST_C`): `-48`
- **Tổng sạch cuối cùng (`dataset_v2`):** **`3,057`** (`scam`: `686`, `normal`: `2371`)

| Tập chia (`seed=42`) | Tổng mẫu | `scam` (1) | `normal` (0) | Rò rỉ với tập khác / `TEST_C` |
| --- | ---: | ---: | ---: | :---: |
| `dataset_v2/train_v2.csv` (70%) | 2289 | 480 | 1809 | 0 |
| `dataset_v2/val_v2.csv` (15%) | 384 | 103 | 281 | 0 |
| `dataset_v2/test_v2.csv` (15%) | 384 | 103 | 281 | 0 |

---

## 2. Đối chiếu `model/v1` vs `model/v2` trên `dataset_v2/test_v2.csv` (`n = 384`: 103 scam / 281 normal)

| Mô hình | Ngưỡng | Accuracy | Precision | Recall | **F1-score** | ROC-AUC | TP | TN | FP | FN |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **model/v1 (baseline)** | `0.35` | 45.57% | 25.46% | 53.40% | **34.48%** | 0.4201 | 55 | 120 | 161 | 48 |
| **model/v2 (dataset_v2)** | `0.35` | 96.88% | 93.33% | 95.15% | **94.23%** | 0.9928 | 98 | 274 | 7 | 5 |

- **Chênh lệch `v2 − v1` trên `test_v2.csv`:** Accuracy **`+51.30` điểm %**, F1 **`+59.75` điểm %**, FP giảm từ **`161` → `7`**, FN từ **`48` → `5`**.

---

## 3. Đối chiếu `model/v1` vs `model/v2` trên `dataset_v1/test_real.csv` (`TEST_C`, `n = 50`: 35 scam / 15 normal — 0% trùng `train_v2`)

| Mô hình | Ngưỡng | Accuracy | Precision | Recall | **F1-score** | ROC-AUC | TP | TN | FP | FN |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **model/v1 (baseline)** | `0.35` | 24.00% | 42.86% | 25.71% | **32.14%** | 0.1733 | 9 | 3 | 12 | 26 |
| **model/v2 (dataset_v2)** | `0.35` | 86.00% | 100.00% | 80.00% | **88.89%** | 1.0000 | 28 | 15 | 0 | 7 |

- **Chênh lệch `v2 − v1` trên `TEST_C`:** Accuracy **`+62.00` điểm %**, Precision **`+57.14` điểm %**, Recall **`+54.29` điểm %**, F1 **`+56.75` điểm %**.
- **Giảm báo động giả (FP) trên `TEST_C`:** `v1` có **12 FP** → `v2` chỉ còn **0 FP**; `TN` tăng từ **3** → **15**.

---

## 4. Phân tích lỗi còn lại của `model/v2` trên `TEST_C`

Tổng số ca dự đoán sai của `model/v2` trên `TEST_C`: **7**.

| ID | Loại lỗi | Nhãn thật | Nhóm | `P_v2(scam)` | Nội dung rút gọn |
| --- | :---: | :---: | --- | ---: | --- |
| `REAL_002` | **FN** | `scam` | `Phishing Scam` | 0.0640 | Ong/(Ba) da du d! eu'k!en NHAN'TIEN ho tro tu quy-BHTN. Bam'vao www.opaxa.icu de_'lay. QUA-H... |
| `REAL_003` | **FN** | `scam` | `Phishing Scam` | 0.1289 | Theo NQ-116, Ong(Ba) da du d!eu k!en NHAN TIEN h0 tro tu quy B/H/T/N. Bam vao www.wtudl.icu ... |
| `REAL_007` | **FN** | `scam` | `Phishing Scam` | 0.2122 | 8qbet tai khoan moi tao theo link duoi nhan code <MONEY>. Nap dau nhan <MONEY>. Rut k gioi h... |
| `REAL_016` | **FN** | `scam` | `Prize Scam` | 0.2420 | Em Yeu Quach Duc Giang Thoi Gian Dang Ky Nhan <MONEY> Cua Quy Khach Sap Het Han, Truy Cap Ng... |
| `REAL_023` | **FN** | `scam` | `Phishing Scam` | 0.1518 | TẮT VĨNH VIỄN. Xác thực WhatsApp <TIME>, không làm là MẤT whastxpp.vip |
| `REAL_037` | **FN** | `scam` | `Prize Scam` | 0.1904 | 3d6 Hot Nhieu Nguoi Chon!!! Tai Khoan Moi Nhan Loc <MONEY> Luc Dang Ky. Nap Dau Nhan Gap 2. ... |
| `REAL_042` | **FN** | `scam` | `Prize Scam` | 0.2407 | VNPT: Quy khach co 6.<POINT> thuong sap het han hom nay. Hay doi diem tai vnptdiem.com truoc... |

---

## 5. Kết luận khoa học (cho báo cáo & bảo vệ đồ án)
- Giữ nguyên kiến trúc lõi (`TF-IDF char_wb 2–5 + Calibrated LinearSVC`), chỉ thay đổi chất lượng dữ liệu huấn luyện (bỏ dữ liệu dịch máy Kaggle, bỏ spam quảng cáo, bổ sung SMS Việt Nam thật + Hard Negatives tin nhà mạng/OTP và đồng bộ chuẩn thẻ ẩn danh `<...>`), hiệu năng mô hình đối chứng **`model/v2` cải thiện vượt bậc** so với `model/v1` trên cả `test_v2.csv` lẫn `TEST_C`.
- Tệp `model/v1/` và toàn bộ hệ thống sản phẩm hiện tại (`app.py`, `scanner/message_scanner.py`) vẫn được giữ nguyên vẹn làm baseline đối chứng.
