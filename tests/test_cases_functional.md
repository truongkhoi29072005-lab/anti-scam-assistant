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

---

## Bộ kiểm thử mở rộng Toàn hệ thống & Bảo mật (`TC-06` đến `TC-19`)
- **Script chạy tự động**: [`tests/test_full_system.py`](file:///D:/scam-project/tests/test_full_system.py) (chạy toàn bộ `TC-01` đến `TC-19` qua `app.test_client()`, tự động dọn sạch bản ghi test trong `checks`, `reports`, `admins`, `scam_categories`).

| ID | Mô tả | Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đạt/Không đạt |
|---|---|---|---|---|---|
| `TC-06` | Gửi báo cáo hợp lệ có SĐT Việt Nam (`POST /report`) | `{"message": "MB Bank thông báo khóa tài khoản, gọi ngay 0901234567 để xác minh", "category_id": 1, "comment": "auto test tc-06"}` | `HTTP 201`, `status = pending`, SĐT bị che thành `<PHONE>` trong `masked_text` | `HTTP 201`, `status=pending`, `masked_text='MB Bank thông báo khóa tài khoản, gọi ngay <PHONE> để xác minh'` (không còn `0901234567`) | **Đạt** |
| `TC-07` | Gửi báo cáo rỗng hoặc sai `category_id` (Input Validation) | (a) `{"message": "   ", "category_id": 1}`; (b) `{"message": "Tin nhắn hợp lệ có đủ 5 ký tự", "category_id": 999}` | `HTTP 400` kèm thông báo lỗi tiếng Việt cho cả 2 ca | (a) `HTTP 400` (`Vui lòng nhập nội dung tin nhắn cần báo cáo.`); (b) `HTTP 400` (`Nhóm lừa đảo đã chọn không tồn tại.`) | **Đạt** |
| `TC-08` | Tra cứu SĐT khi báo cáo còn `pending` (`POST /lookup-phone`) | `{"phone": "+84 901.234.567"}` (cùng SĐT của `TC-06` khi chưa duyệt) | `HTTP 200`, `approved_count = 0` | `HTTP 200`, `approved_count=0`, `categories=[]` | **Đạt** |
| `TC-09` | Truy cập API quản trị khi chưa đăng nhập (`GET /api/admin/reports`) | Request `GET /api/admin/reports` không có session admin | `HTTP 401` (Auth Protection) | `HTTP 401`, `error='Chưa đăng nhập quản trị viên.'` | **Đạt** |
| `TC-10` | Admin đăng nhập bằng mật khẩu băm và duyệt báo cáo | `POST /admin/login` (email + mật khẩu đúng) → `POST /api/admin/reports/<id>/review` với `{"action": "approve"}` | `HTTP 200`, `status = approved`, có `reviewed_at` | `login=HTTP 200`, `review=HTTP 200`, `status=approved`, `reviewed_at='2026-12-03T00:43:50.978308+07:00'` | **Đạt** |
| `TC-11` | Tra cứu lại SĐT sau khi admin duyệt (`POST /lookup-phone`) | `{"phone": "0901234567"}` (sau `TC-10`) | `HTTP 200`, `approved_count >= 1` kèm nhóm lừa đảo đã duyệt | `HTTP 200`, `approved_count=1`, `categories=['Lừa đảo ngân hàng']` | **Đạt** |
| `TC-12` | Kiểm tra HTTP Security Headers, Cookie flags & `app.debug` mặc định | `GET /` và kiểm tra cấu hình `app` | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `app.debug = False`, `HttpOnly = True`, `SameSite = Lax` | `X-Content-Type-Options=nosniff`, `X-Frame-Options=DENY`, `Referrer-Policy=strict-origin-when-cross-origin`, `app.debug=False`, `HttpOnly=True`, `SameSite=Lax` | **Đạt** |
| `TC-13` | Chống báo cáo trùng `text_hash` (`POST /report`) | Gửi lại tin nhắn giống `TC-06` (thêm khoảng trắng đầu/cuối) khi đã có bản ghi `pending`/`approved` | `HTTP 409` kèm thông báo tiếng Việt | `HTTP 409`, `error='Nội dung tin nhắn này đã được báo cáo trước đó và đang chờ duyệt/đã được xác nhận.'`, `existing_status=approved` | **Đạt** |
| `TC-14` | Thống kê admin, lọc trạng thái & thêm/sửa nhóm lừa đảo | `GET /api/admin/stats`, `GET /api/admin/reports?status=approved`, `POST /api/admin/categories` (mới & trùng `code`), `PUT /api/admin/categories/<id>` | Stats `200`, lọc đúng `approved`, thêm mới `201`, trùng `code` `409`, sửa `name_vi` `200` | `stats=HTTP 200 (checks=9, approved=2)`, `filter_approved=HTTP 200 (all_approved=True)`, `cat_add=HTTP 201`, `cat_dup=HTTP 409`, `cat_upd=HTTP 200` | **Đạt** |
| `TC-15` | Rate limiting theo IP vượt ngưỡng 10 yêu cầu/phút (`POST /report`) | Gửi liên tiếp 11 request `POST /report` trong 1 phút (bật `FORCE_RATE_LIMIT=True`) | 10 request đầu qua limiter, request thứ 11 trả `HTTP 429` tiếng Việt | 10 request đầu `HTTP 400`, request thứ 11 `HTTP 429` (`'Bạn gửi báo cáo quá nhanh (tối đa 10 lượt/phút). Vui lòng thử lại sau ít phút.'`) | **Đạt** |
| `TC-16` | Route chưa triển khai (`POST /scan-url` và `POST /scan-file`) | `POST /scan-url` và `POST /scan-file` | Cả 2 trả `HTTP 501` với `status = NOT_IMPLEMENTED` | `scan-url=HTTP 501 (NOT_IMPLEMENTED)`; `scan-file=HTTP 501 (NOT_IMPLEMENTED)` | **Đạt** |
| `TC-17` | Tin giả danh Bộ Công an / VNeID (`POST /analyze-content`) | `Thông báo từ Bộ Công an: thuê bao của bạn liên quan đến vụ án rửa tiền, yêu cầu cập nhật định danh VNeID ngay nếu không sẽ bị khởi tố.` | `HTTP 200`, `status=DANGER`, `category=Authority Scam`, có danh sách `scam_tactics` | `HTTP 200`, `status=DANGER`, `category=Authority Scam`, `risk_score=85`, `scam_tactics=['Giả danh cơ quan nhà nước / lực lượng chức năng', 'Đe dọa pháp lý hoặc dọa khóa tài khoản để gây hoảng loạn']` | **Đạt** |
| `TC-18` | Tin chứa tên miền giả mạo không kèm `http://` (`POST /analyze-content`) | `Tài khoản của bạn đăng nhập trên thiết bị lạ, vui lòng vào vietcombank.vn-ms.top để đổi mật khẩu tránh mất tài sản.` | `HTTP 200`, `status=DANGER`, phát hiện `vietcombank.vn-ms.top` trong `suspicious_domains` | `HTTP 200`, `status=DANGER`, `category=Banking Scam`, `suspicious_domains=['vietcombank.vn-ms.top']` | **Đạt** |
| `TC-19` | Tin OTP ngân hàng thật có khuyến cáo `"Không gửi OTP cho ai"` (không link lạ) | `QK dang GD tren ApplePay. Ma xac thuc OTP la 482910 hieu luc 2 phut. Khong gui OTP cho ai ke ca Ngan hang.` | `HTTP 200`, `status=SAFE`, `safe=True`, `category=Normal Message` | `HTTP 200`, `status=SAFE`, `safe=True`, `risk_score=10`, `category=Normal Message`, `suspicious_domains=[]` | **Đạt** |

- **Tổng hợp toàn hệ thống (`TC-01` đến `TC-19`)**: **19 / 19 Đạt**, **0 / 19 Không đạt** (đã dọn sạch 8 dòng `checks`, 1 dòng `reports`, 1 dòng `admins`, 1 dòng `scam_categories` test sau khi chạy).

