# Báo cáo đánh giá bổ sung trên tập TEST_E

> **Cảnh báo cỡ mẫu**: **mẫu quá nhỏ, không kết luận được** (sau khi loại trùng còn **49** dòng < 100 dòng).
>
> **Cảnh báo nguồn dữ liệu không độc lập**: `TEST_E` lấy từ cùng kho GitHub với `dataset_v1/external/full_dataset.csv` (`TEST_D`), đã kiểm tra bằng nội dung chuẩn hóa (kết quả đối chiếu trong [`reports/kiem_tra_nguon_github.md`](file:///D:/scam-project/reports/kiem_tra_nguon_github.md)). Do đó `TEST_E` **không phải nguồn độc lập** và **không thể dùng làm bằng chứng tách biệt với `TEST_D`**.

## 1. Mục đích và Nguồn dữ liệu
- **Mục đích**: Đây là đánh giá bổ sung trên một tập dữ liệu công khai chưa xác minh (`TEST_E`), **không phải tập kiểm thử độc lập** và **không thay thế `TEST_C`** (`dataset_v1/test_real.csv` trước đó bị thiếu).
- **Nguồn**: Kho GitHub [`https://github.com/trannguyenthaituan251209/vietnamese_sms_dataset`](https://github.com/trannguyenthaituan251209/vietnamese_sms_dataset).
- **Giấy phép**: Creative Commons Attribution 4.0 International (`CC BY 4.0`).
- **Ghi chú nguồn**: *"dữ liệu đã chuẩn hóa, ẩn danh, một số nội dung đã biên tập, chưa xác minh từng tin"*.
- **File đầu vào**: `dataset_v1/external/test_e.xlsx` (sheet `test_real`).
- **SHA-256 đầu vào**: `46cb810377983e461d2028133cd1b40fa938850ebbc13982fd225b3dd1e17ead` (đã ghi tại `reports/test_e_hashes.txt`).

## 2. Kiểm tra tiền xử lý và cấu hình mô hình
- **Hàm chuẩn hóa**: Sử dụng [`scripts/text_normalize.py`](file:///D:/scam-project/scripts/text_normalize.py):
  - `norm(text)`: `unicodedata.normalize("NFC", text)`, thay mọi chuỗi khoảng trắng bằng một dấu cách, `.strip()` (dùng khi xuất `test_e_dedup.csv` và đưa vào mô hình/luật, giống `TEST_D`).
  - `norm_for_comp(text)`: `norm(text).lower()` (chỉ dùng để kiểm tra trùng lặp và chồng lấn).
- **Kiểm tra tái lập trên `TEST_D`**: Áp dụng `norm_for_comp` để loại trùng trên `dataset_v1/external/test_d.csv` thu được đúng **2.296** dòng duy nhất (khớp kiểm tra).
- **Kiểm tra `lowercase` của mô hình `model/v1/model_v1.joblib`**:
  - Trong `model/v1/model_v1_info.json`, bước `tfidf` dùng mặc định của `TfidfVectorizer` (không liệt kê `lowercase=False`).
  - Kiểm tra trực tiếp trên đối tượng `TfidfVectorizer` đã nạp từ `model/v1/model_v1.joblib`: **`lowercase=True`** (các tham số khác: `analyzer='char_wb'`, `ngram_range=(2, 5)`, `min_df=2`, `sublinear_tf=True`).
  - Không chọn lại ngưỡng trên `TEST_E`; giữ nguyên ngưỡng CV từ `reports/threshold_cv_v1_final.json` (`0.35`) và ngưỡng tham khảo `0.50`.

## 3. Số dòng đầu vào, loại trùng theo nguồn và tập đánh giá
- **Đầu vào (`test_e.xlsx`, sheet `test_real`)**: **60** dòng hợp lệ (`binh thuong` -> `0`: **30**, `lua dao` -> `1`: **30**); số dòng trống: **0**; số dòng nhãn sai quy định: **0**.
- **Bảng loại trùng lặp** (theo `norm_for_comp`, chi tiết tại `reports/test_e_overlap.csv`):

| Nguồn kiểm tra trùng | Tổng số dòng bị loại | Lớp 0 (`binh thuong`) | Lớp 1 (`lua dao`) |
|---|---:|---:|---:|
| `TRAIN` (`dataset_v1/splits.csv`) | 0 | 0 | 0 |
| `TEST_A` (`dataset_v1/splits.csv`) | 0 | 0 | 0 |
| `TEST_B` (`dataset_v1/splits.csv`) | 0 | 0 | 0 |
| `TEST_D` (`dataset_v1/external/test_d.csv`) | 10 | 2 | 8 |
| Trùng nội bộ trong `TEST_E` (giữ bản đầu tiên) | 1 | 1 | 0 |
| **Tổng bị loại** | **11** | **3** | **8** |

- **Số dòng dùng để đánh giá (`reports/test_e_dedup.csv`)**: **49** dòng.
  - Lớp `0` (`binh thuong`): **27** dòng (55.10%).
  - Lớp `1` (`lua dao`): **22** dòng (44.90%).

## 4. Kết quả đánh giá trên tập đã loại trùng (`n = 49`)
- Lưu ý: mẫu có `n = 49 < 100` (**mẫu quá nhỏ, không kết luận được**; **49 mẫu, không dùng để so sánh luật và học máy**).
- Phương pháp luật ("rules-only") dùng `scanner/message_scanner.py` với `os.path.exists` giả lập `False` khi import và `model = None`.
- Khoảng tin cậy 95% (CI 95%) tính bằng bootstrap 1.000 lần với `random_state=42`.

| Phương pháp | Ngưỡng | Precision | Recall | F1 | CI 95% F1 | TP | FP | FN | TN | ROC-AUC |
|---|---|---|---|---|---|---:|---:|---:|---:|---|
| **Học máy v1 (chính)** | `0.35` | 0.7097 | 1.0000 | 0.8302 | [0.7059, 0.9259] | 22 | 9 | 0 | 18 | 0.8653 |
| **Học máy v1 (tham khảo)** | `0.50` | 0.7500 | 0.8182 | 0.7826 | [0.6341, 0.8980] | 18 | 6 | 4 | 21 | 0.8653 |
| **Luật (rules-only)** | mặc định | 0.7273 | 0.7273 | 0.7273 | [0.5499, 0.8636] | 16 | 6 | 6 | 21 | 0.7525 (nhãn 0/1) / 0.7121 (`risk_score`) |

- **ROC-AUC của luật**:
  - **ROC-AUC theo nhãn nhị phân (quyết định thực tế `0`/`1`)**: **`0.7525`** (`(TPR + TNR) / 2`).
  - **ROC-AUC theo `risk_score` (3 mức `10`/`65`/`85`)**: **`0.7121`** (lưu ý: `risk_score` không phải xác suất liên tục mà là các mức điểm rời rạc gán theo nhóm từ khóa/nhánh quyết định trong `scanner/message_scanner.py`, chi tiết kiểm tra tại `reports/eval_test_e_auc_check.md`).
- **Ghi chú**: **49 mẫu, không dùng để so sánh luật và học máy.**

### Hiệu số F1 (Luật − Học máy)
- **Luật − Học máy (`0.35`)**: **-0.1029**, CI 95%: **[-0.2737, 0.0655]** (chứa `0`: **Có**).
- **Luật − Học máy (`0.50`)**: **-0.0553**, CI 95%: **[-0.2588, 0.1379]** (chứa `0`: **Có**).

## 5. Tỷ lệ token placeholder và khác biệt biểu diễn
Đếm số tin và tỷ lệ tin chứa ít nhất một trong 8 token placeholder (`<OTP>`, `<MONEY>`, `<TIME>`, `<NUMBER>`, `<DATE>`, `<NAME>`, `<PHONE>`, `<ACCOUNT>`) theo từng nhãn trên `TEST_E dedup`, so sánh với `TRAIN` và `TEST_D dedup`:

| Tập dữ liệu | Lớp 0 (an toàn / bình thường) | Lớp 1 (lừa đảo) | Tổng cộng |
|---|---:|---:|---:|
| **`TEST_E dedup` (`n = 49`)** | **15/27 (55.56%)** | **6/22 (27.27%)** | **21/49 (42.86%)** |
| **`TRAIN` (`n = 3438`)** | 0/3054 (0.00%) | 0/384 (0.00%) | 0/3438 (0.00%) |
| **`TEST_D dedup` (`n = 2296`)** | 1259/1612 (78.10%) | 244/684 (35.67%) | 1503/2296 (65.46%) |

Chi tiết từng token trong danh sách 8 token:

| Token | TEST_E (Lớp 0) | TEST_E (Lớp 1) | TRAIN (Lớp 0) | TRAIN (Lớp 1) | TEST_D dedup (Lớp 0) | TEST_D dedup (Lớp 1) |
|---|---:|---:|---:|---:|---:|---:|
| `<OTP>` | 6/27 (22.2%) | 0/22 (0.0%) | 0/3054 (0.0%) | 0/384 (0.0%) | 0/1612 (0.0%) | 0/684 (0.0%) |
| `<MONEY>` | 9/27 (33.3%) | 4/22 (18.2%) | 0/3054 (0.0%) | 0/384 (0.0%) | 0/1612 (0.0%) | 0/684 (0.0%) |
| `<TIME>` | 11/27 (40.7%) | 1/22 (4.5%) | 0/3054 (0.0%) | 0/384 (0.0%) | 386/1612 (23.9%) | 49/684 (7.2%) |
| `<NUMBER>` | 1/27 (3.7%) | 1/22 (4.5%) | 0/3054 (0.0%) | 0/384 (0.0%) | 1072/1612 (66.5%) | 219/684 (32.0%) |
| `<DATE>` | 3/27 (11.1%) | 0/22 (0.0%) | 0/3054 (0.0%) | 0/384 (0.0%) | 313/1612 (19.4%) | 7/684 (1.0%) |
| `<NAME>` | 2/27 (7.4%) | 0/22 (0.0%) | 0/3054 (0.0%) | 0/384 (0.0%) | 31/1612 (1.9%) | 19/684 (2.8%) |
| `<PHONE>` | 3/27 (11.1%) | 0/22 (0.0%) | 0/3054 (0.0%) | 0/384 (0.0%) | 0/1612 (0.0%) | 0/684 (0.0%) |
| `<ACCOUNT>` | 0/27 (0.0%) | 0/22 (0.0%) | 0/3054 (0.0%) | 0/384 (0.0%) | 0/1612 (0.0%) | 0/684 (0.0%) |

**Cảnh báo về khác biệt biểu diễn**:
1. Tập `TRAIN` hoàn toàn **không có bất kỳ token placeholder dạng `<...>` nào** (`0/3438` = `0,00%`), trong khi `TEST_E dedup` có **42.86%** tin chứa các token trong bộ 8 token trên (đặc biệt lớp 0 có tỷ lệ **55.56%** so với **27.27%** ở lớp 1). Sự phân bố chênh lệch này tạo khác biệt biểu diễn giữa `TRAIN` và `TEST_E`, cũng như giữa hai nhãn trong `TEST_E`.
2. Hệ thống ký hiệu placeholder giữa `TEST_E` và `TEST_D` cũng khác nhau: `TEST_E` dùng `<MONEY>`, `<OTP>`, `<PHONE>`, trong khi `TEST_D` đã ánh xạ tiền thành `<AMOUNT>` (xuất hiện ở 1121/1612 tin lớp 0 và 229/684 tin lớp 1 trong `TEST_D dedup`) và không còn `<OTP>` hay `<PHONE>`. Do `model/v1/model_v1.joblib` học theo `char_wb` (2–5) trên `TRAIN`, các chuỗi `<OTP>`, `<MONEY>`, `<PHONE>`, `<TIME>` là mẫu ký tự chưa xuất hiện trong `TRAIN`.

## 6. Hạn chế
1. **Cỡ mẫu quá nhỏ**: Sau khi loại 11 dòng trùng/chồng lấn, `TEST_E dedup` chỉ còn **49** dòng (27 bình thường, 22 lừa đảo), dưới ngưỡng 100 dòng nên khoảng tin cậy bootstrap rất rộng (ví dụ hiệu số F1 từ `-0.2737` đến `0.0655`), **mẫu quá nhỏ, không kết luận được** về ưu thế giữa học máy và luật.
2. **Nguồn công khai chưa xác minh và không độc lập**: Dữ liệu lấy từ nguồn công khai trên GitHub, đã có 10/60 dòng trùng với `TEST_D`; nội dung đã chuẩn hóa, ẩn danh và biên tập một phần, chưa xác minh từng tin; không thể thay thế cho `TEST_C`.
3. **Không chọn ngưỡng trên `TEST_E`**: Toàn bộ chỉ số học máy chỉ áp dụng ngưỡng `0.35` (từ CV trên `TRAIN`) và `0.50` (tham khảo), không hiệu chỉnh ngưỡng hay luật trên tập này.
4. **Khác biệt biểu diễn token**: Tập `TRAIN` không chứa token `<...>`, còn `TEST_E` sử dụng bộ placeholder khác cả `TRAIN` lẫn `TEST_D`.
