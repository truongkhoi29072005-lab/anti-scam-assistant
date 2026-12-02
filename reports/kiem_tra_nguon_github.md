# Kiểm tra đối chiếu nguồn GitHub (`full_dataset.csv` vs `full_dataset_github.csv`)

## 1. Thông tin SHA-256 và số dòng từng file

| File | SHA-256 | Dung lượng (bytes) | Số dòng dữ liệu | Phân bố nhãn (`0` / `1`) |
|---|---|---:|---:|---|
| [`dataset_v1/external/full_dataset.csv`](file:///D:/scam-project/dataset_v1/external/full_dataset.csv) | `8a29d50a6335c8938b8beef0a3daf57d276e880244394da453bc656f5a4c7847` | 777,582 | 2,991 | `0`: 2,193 / `1`: 798 |
| [`dataset_v1/external/kiem_tra_github/full_dataset_github.csv`](file:///D:/scam-project/dataset_v1/external/kiem_tra_github/full_dataset_github.csv) | `710cd7b56ef1b4aa82e72c1be0f46a5c89a5fdce8382b30874b3cea494d16e3e` | 774,590 | 2,991 | `0`: 2,193 / `1`: 798 |

- **Kết quả so sánh SHA-256**: **KHÁC NHAU** (nên không ghi `"CÙNG FILE"` ở mức byte).

## 2. Đối chiếu văn bản chuẩn hóa bằng `norm_for_comp`

Áp dụng [`norm_for_comp`](file:///D:/scam-project/scripts/text_normalize.py#L12-L14) trên cột `message` của cả hai file:
- **Số dòng văn bản của `full_dataset.csv` có mặt trong `full_dataset_github.csv`**: **2,991 / 2,991** dòng (100%).
- **Số dòng văn bản của `full_dataset_github.csv` có mặt trong `full_dataset.csv`**: **2,991 / 2,991** dòng (100%).
- **Số văn bản duy nhất (`norm_for_comp`) trùng khớp giữa hai file**: **2,598 / 2,598** văn bản duy nhất (100%).

## 3. Kiểm tra nguyên nhân khác biệt SHA-256 (chỉ đọc)
- Khi đọc dưới dạng CSV UTF-8-SIG, toàn bộ **2,991 / 2,991** dòng của hai file trùng khớp hoàn toàn trên cả 4 cột (`message_id`, `date`, `message`, `label`).
- Khác biệt dung lượng (`777,582 - 774,590 = 2,992` bytes, đúng bằng 1 header + 2,991 dòng) đến từ ký tự xuống dòng: `full_dataset.csv` dùng `CRLF` (`\r\n`, 2,992 lần) còn `full_dataset_github.csv` dùng `LF` (`\n`, 0 lần `CRLF`). Sau khi đổi `\r\n` thành `\n` trên chuỗi byte của `full_dataset.csv`, hai file giống hệt nhau từng byte (`b1.replace(b"\r\n", b"\n") == b2` là `True`).
