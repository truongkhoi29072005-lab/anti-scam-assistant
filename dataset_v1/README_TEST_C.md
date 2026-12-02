# Hướng dẫn thu thập & gắn nhãn tập kiểm thử thực tế độc lập `TEST_C`

Tài liệu này mô tả quy trình thu thập, ẩn danh và chuẩn bị tệp dữ liệu thực tế độc lập `dataset_v1/test_real.csv` (tập **TEST_C**) dùng để đánh giá khách quan hệ thống **Anti-Scam Assistant** (`scanner/message_scanner.py` — Luật kết hợp AI v1).

> **Nguyên tắc bắt buộc:**
> - **Không bịa dữ liệu thật**: chỉ nhập các tin nhắn thu thập thực tế từ nguồn công khai, báo chí, cảnh báo cơ quan chức năng hoặc tin nhắn đời thực đã được ẩn danh.
> - **Độc lập hoàn toàn**: tập `TEST_C` chỉ dùng cho bước đánh giá cuối, **không** đưa vào tập huấn luyện (`dataset_v1/splits.csv`) và **không** dùng để tinh chỉnh ngưỡng AI (`AI_THRESHOLD`).

---

## 1. Khởi tạo tệp nhập liệu từ mẫu chuẩn

Tệp mẫu `dataset_v1/test_real_template.csv` được mã hóa chuẩn **`utf-8-sig`** (UTF-8 có BOM) để mở trực tiếp trên **Microsoft Excel (Windows)** không bị lỗi font tiếng Việt.

Sao chép tệp mẫu thành tệp dữ liệu thực tế `dataset_v1/test_real.csv` trước khi nhập liệu:

```powershell
Copy-Item dataset_v1\test_real_template.csv dataset_v1\test_real.csv -Force
```

> Khi lưu lại từ Excel, hãy chọn định dạng **CSV UTF-8 (Comma delimited) (*.csv)** để giữ nguyên dấu tiếng Việt và dấu phân tách phẩy (`,`).

---

## 2. Cấu trúc 7 cột của `test_real.csv`

| Cột | Bắt buộc | Mô tả & định dạng |
| --- | :---: | --- |
| `id` | Có | Mã định danh duy nhất cho mỗi mẫu (VD: `TC_001`, `TC_002`, ...). Không trùng lặp. |
| `text` | Có | Nội dung tin nhắn **đã ẩn danh** (không xuống dòng thừa; nếu có dấu phẩy thì đặt trong dấu ngoặc kép theo chuẩn CSV). |
| `label` | Có | Nhãn nhị phân hợp lệ: `scam` hoặc `normal`. |
| `category` | Có | Một trong **6 nhóm hợp lệ** (xem mục 3). |
| `source_url` | Có | Đường dẫn nguồn công khai (`https://...`) hoặc mô tả nguồn kiểm chứng được (VD: `Cảnh báo Công an TP.HCM`, `Tin SMS đời thực đã ẩn danh`). |
| `collected_date` | Có | Ngày thu thập theo định dạng `YYYY-MM-DD` (VD: `2026-12-03`). |
| `notes` | Tùy chọn | Ghi chú thêm về ngữ cảnh, kênh nhận (SMS, Zalo, Messenger, Facebook...) hoặc dấu hiệu đặc biệt. |

---

## 3. Quy ước nhãn hợp lệ

### 3.1. Nhãn nhị phân (`label`) — 2 giá trị
- `normal`: Tin nhắn bình thường, an toàn, không có mục đích lừa đảo.
- `scam`: Tin nhắn lừa đảo / giả mạo / phishing.

### 3.2. Nhãn nhóm (`category`) — 6 giá trị
Phải ghi **chính xác từng ký tự** (khớp 100% với tên nhóm trong hệ thống):

| `category` | Tương ứng `label` | Mô tả |
| --- | :---: | --- |
| `Normal Message` | `normal` | Tin nhắn giao tiếp hằng ngày, thông báo hợp lệ không lừa đảo. |
| `Banking Scam` | `scam` | Giả mạo ngân hàng, báo khóa tài khoản, yêu cầu nhập OTP / chuyển khoản / cập nhật sinh trắc học qua link lạ. |
| `Job Scam` | `scam` | "Việc nhẹ lương cao", tuyển cộng tác viên online làm nhiệm vụ chốt đơn, nạp tiền nhận hoa hồng. |
| `Fake Delivery Scam` | `scam` | Giả mạo shipper / bưu điện báo thiếu phí ship, đơn hàng bị giữ, thúc giục chuyển khoản hoặc bấm link lạ. |
| `Phishing Scam` | `scam` | Đường link giả mạo dịch vụ công, mạng xã hội, thuế/điện lực yêu cầu đăng nhập, cài APK hoặc cung cấp OTP. |
| `Prize Scam` | `scam` | Thông báo trúng thưởng (iPhone, xe máy, tiền mặt, tri ân khách hàng) yêu cầu đóng phí hồ sơ / thuế để nhận quà. |

> **Quy tắc nhất quán giữa `label` và `category`:**
> - Nếu `label = normal` thì bắt buộc `category = Normal Message`.
> - Nếu `label = scam` thì `category` phải là một trong 5 nhóm lừa đảo còn lại (không được là `Normal Message`).

---

## 4. Quy tắc ẩn danh trước khi nhập liệu

Tuyệt đối **không** lưu dữ liệu cá nhân thật (PII) của nạn nhân hoặc người dân vào tệp CSV. Trước khi dán vào cột `text`, thay thế toàn bộ thông tin nhạy cảm bằng các thẻ chuẩn sau:

- Số điện thoại (VN hoặc quốc tế) → `<PHONE>`
- Họ tên cá nhân thật → `<NAME>`
- Số tài khoản ngân hàng / số thẻ → `<BANK_ACC>`

**Ví dụ minh họa cách ẩn danh (chỉ để tham khảo quy ước, không nhập dòng ví dụ vào tập thật):**
- Trước ẩn danh: *"Chào anh Nguyễn Văn A, tài khoản 1903888999 bị tạm khóa, gọi 0912345678 để mở."*
- Sau ẩn danh: *"Chào anh `<NAME>`, tài khoản `<BANK_ACC>` bị tạm khóa, gọi `<PHONE>` để mở."*

---

## 5. Quy tắc ghi nguồn (`source_url`) & ngày thu thập (`collected_date`)

- **`source_url`**:
  - Ưu tiên dán URL trực tiếp của bài viết cảnh báo từ báo chí chính thống, Cổng thông tin Công an, Cục An toàn thông tin, ngân hàng hoặc bài đăng cộng đồng công khai.
  - Với tin nhắn bình thường (`normal`) tự thu thập từ giao tiếp thực tế, ghi rõ nguồn ngắn gọn như `SMS/Zalo cá nhân (đã ẩn danh)`.
- **`collected_date`**:
  - Ghi theo chuẩn ISO `YYYY-MM-DD` (ví dụ `2026-12-03`) để dễ sắp xếp và đối chiếu thời điểm thu thập.

---

## 6. Chạy đánh giá tự động trên `TEST_C`

Sau khi đã nhập đủ dữ liệu thực tế vào `dataset_v1/test_real.csv`, chạy lệnh sau từ thư mục gốc dự án:

```powershell
py -3.14 -X utf8 scripts/evaluate_test_c.py
```

Hoặc chỉ định đường dẫn tùy chọn:

```powershell
py -3.14 -X utf8 scripts/evaluate_test_c.py --input dataset_v1/test_real.csv --out reports/eval_test_c.md
```

Script sẽ tự động kiểm tra tính hợp lệ của dữ liệu, chạy từng dòng qua `scanner/message_scanner.py`, in tóm tắt chỉ số ra màn hình và xuất báo cáo Markdown chi tiết tại `reports/eval_test_c.md`.
