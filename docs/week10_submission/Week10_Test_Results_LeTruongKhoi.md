# Báo Cáo Kết Quả Kiểm Thử Hệ Thống — Week 10 (`Anti-Scam Assistant`)

- **Sinh viên thực hiện:** Lê Trương Khôi — MSSV `2380614604` (Lớp `23DTHQA3`)
- **Đề tài:** Anti-Scam Assistant — Hệ thống phát hiện tin nhắn lừa đảo tiếng Việt, báo cáo ẩn danh và tra cứu số điện thoại đã xác minh
- **Môi trường kiểm thử:** Python 3.14, Flask (`app.test_client()`, `debug=False`), PostgreSQL (`anti_scam`), Engine phân tích lai (`scanner/message_scanner.py` + `scripts/text_normalize.py` + `model/v2/model_v2.joblib`, ngưỡng `0.35`)
- **Minh chứng thực thi trực quan:** Thư mục `docs/week10_submission/demo_feature3/` (`01` đến `04`)

---

## 1. Kết quả kiểm thử tự động toàn hệ thống (`tests/test_full_system.py`)

- **Lệnh chạy:** `python -X utf8 tests/test_full_system.py`
- **Tổng hợp:** **23 / 23 PASS** (`0 FAIL`) — Toàn bộ dữ liệu sinh ra trong quá trình chạy kiểm thử (`12` bản ghi `checks`, `1` bản ghi `reports`, `1` tài khoản `admins`, `1` nhóm tạm trong `scam_categories`) đã được dọn sạch tự động khỏi PostgreSQL sau khi hoàn tất.

| Mã ca | Nhóm chức năng | Kịch bản kiểm thử | Kết quả kỳ vọng | Kết quả thực tế | Trạng thái |
| :---: | --- | --- | --- | --- | :---: |
| `TC-01` | Tính năng #1 (Phân tích tin) | Tin nhắn bình thường ngắn (`Bạn sống ở số nào?`) | `HTTP 200`, `SAFE`, `safe=True`, `Normal Message` | `HTTP 200`, `status=SAFE`, `safe=True`, `risk_score=10`, `category=Normal Message` | **PASS** |
| `TC-02` | Tính năng #1 (Phân tích tin) | Tin nhắn giao tiếp hằng ngày (`Mai đi học lúc 7 giờ nhé`) | `HTTP 200`, `SAFE`, `safe=True`, `Normal Message` | `HTTP 200`, `status=SAFE`, `safe=True`, `risk_score=10`, `category=Normal Message` | **PASS** |
| `TC-03` | Tính năng #1 (Phân tích tin) | Tin lừa đảo trúng thưởng (`Trúng thưởng iPhone click ngay`) | `HTTP 200`, `DANGER`, `safe=False`, `Prize Scam` | `HTTP 200`, `status=DANGER`, `safe=False`, `risk_score=90`, `category=Prize Scam` | **PASS** |
| `TC-04` | Tính năng #1 (Phân tích tin) | Tin lừa đảo ngân hàng giả (`MB Bank tài khoản của bạn bị khóa nhập OTP...`) | `HTTP 200`, `DANGER`, `safe=False`, `Banking Scam` | `HTTP 200`, `status=DANGER`, `safe=False`, `risk_score=95`, `category=Banking Scam` | **PASS** |
| `TC-05` | Tính năng #1 (Phân tích tin) | Tin lừa đảo giao hàng giả (`Đơn hàng của bạn chưa thanh toán phí ship`) | `HTTP 200`, `DANGER`, `safe=False`, `Fake Delivery Scam` | `HTTP 200`, `status=DANGER`, `safe=False`, `risk_score=90`, `category=Fake Delivery Scam` | **PASS** |
| `TC-06` | Tính năng #2 (Báo cáo ẩn danh) | Gửi báo cáo hợp lệ có SĐT Việt Nam `0901234567` (`POST /report`) | `HTTP 201`, `status=pending`, che SĐT thành `<PHONE>` | `HTTP 201`, `status=pending`, `masked_text` thay `0901234567` bằng `<PHONE>` | **PASS** |
| `TC-07` | Kiểm tra đầu vào (Validation) | Gửi báo cáo nội dung rỗng hoặc `category_id=999` không tồn tại | `HTTP 400` kèm thông báo lỗi tiếng Việt cho cả 2 ca | Rỗng → `HTTP 400`; sai nhóm → `HTTP 400` (`Nhóm lừa đảo đã chọn không tồn tại.`) | **PASS** |
| `TC-08` | Tính năng #3 (Tra cứu SĐT) | Tra cứu SĐT `+84 901.234.567` khi báo cáo vẫn đang `pending` | `HTTP 200`, `approved_count=0` (không cảnh báo sai) | `HTTP 200`, `approved_count=0`, `categories=[]` | **PASS** |
| `TC-09` | Bảo mật phân quyền (Auth) | Gọi `GET /api/admin/reports` khi chưa đăng nhập quản trị viên | `HTTP 401` (từ chối truy cập trái phép) | `HTTP 401`, `error='Chưa đăng nhập quản trị viên.'` | **PASS** |
| `TC-10` | Tính năng #3 (Admin duyệt) | Admin đăng nhập bằng mật khẩu băm (`werkzeug.security`) và duyệt báo cáo | `HTTP 200`, chuyển `status=approved`, gán `reviewed_at` | `login=HTTP 200`, `review=HTTP 200`, `status=approved`, có `reviewed_at` | **PASS** |
| `TC-11` | Tính năng #3 (Tra cứu SĐT) | Tra cứu lại `0901234567` sau khi quản trị viên đã duyệt `approved` | `HTTP 200`, `approved_count >= 1` kèm nhóm đã duyệt | `HTTP 200`, `approved_count=1`, `categories=['Lừa đảo ngân hàng']` | **PASS** |
| `TC-12` | Bảo mật HTTP & Cấu hình | Kiểm tra Security Headers, cờ Cookie phiên và `app.debug` mặc định | `nosniff`, `DENY`, `strict-origin-when-cross-origin`, `HttpOnly`, `SameSite=Lax`, `debug=False` | Khớp đầy đủ 6/6 tiêu chí bảo mật trên `GET /` và cấu hình `app` | **PASS** |
| `TC-13` | Chống báo cáo trùng (409) | Gửi lại cùng nội dung báo cáo (có thêm khoảng trắng) khi đã tồn tại | `HTTP 409` tiếng Việt, không chèn bản ghi trùng | `HTTP 409`, `existing_status=approved`, thông báo báo cáo đã tồn tại | **PASS** |
| `TC-14` | Quản trị mở rộng (`/admin`) | Xem `GET /api/admin/stats`, lọc `?status=approved`, thêm (`201` / trùng `409`) & sửa (`200`) nhóm | Các API quản trị trả đúng mã HTTP và dữ liệu lọc | `stats=200`, `filter_approved=200 (all_approved=True)`, `add=201`, `dup=409`, `upd=200` | **PASS** |
| `TC-15` | Giới hạn tần suất (Rate Limit) | Gửi liên tiếp 11 yêu cầu `POST /report` trong 1 phút từ cùng IP | 10 yêu cầu đầu qua bộ lọc, yêu cầu thứ 11 trả `HTTP 429` | 10 lượt đầu `HTTP 400`, lượt thứ 11 bị chặn `HTTP 429` tiếng Việt | **PASS** |
| `TC-16` | Route mở rộng tương lai | Gọi `POST /scan-url` và `POST /scan-file` chưa triển khai | Cả 2 trả rõ `HTTP 501` (`NOT_IMPLEMENTED`) | `scan-url=HTTP 501 (NOT_IMPLEMENTED)`; `scan-file=HTTP 501 (NOT_IMPLEMENTED)` | **PASS** |
| `TC-17` | Chuyên sâu Scam (Authority) | Tin giả danh Bộ Công an / VNeID đe dọa khởi tố vụ án rửa tiền | `HTTP 200`, `DANGER`, `Authority Scam`, có `scam_tactics` | `HTTP 200`, `status=DANGER`, `category=Authority Scam`, `risk_score=90`, có 2 `scam_tactics` | **PASS** |
| `TC-18` | Chuyên sâu Scam (Domain trần) | Tin chứa tên miền giả mạo không kèm `http://` (`vietcombank.vn-ms.top`) | `HTTP 200`, `DANGER`, phát hiện đúng trong `suspicious_domains` | `HTTP 200`, `status=DANGER`, `category=Banking Scam`, `suspicious_domains=['vietcombank.vn-ms.top']` | **PASS** |
| `TC-19` | Chống báo động giả (OTP thật) | Tin OTP ngân hàng thật có khuyến cáo `"Khong gui OTP cho ai ke ca Ngan hang"` | `HTTP 200`, `SAFE`, `safe=True`, `Normal Message` | `HTTP 200`, `status=SAFE`, `safe=True`, `risk_score=10`, `category=Normal Message` | **PASS** |
| `TC-20` | Chống lách luật (Không dấu) | Tin lừa đảo ngân hàng viết không dấu hoàn toàn đòi mã OTP | `HTTP 200`, `DANGER`, `Banking Scam` | `HTTP 200`, `status=DANGER`, `category=Banking Scam`, `risk_score=90` | **PASS** |
| `TC-21` | Chống lách luật (Tách ký tự) | Tin chèn khoảng trắng/ký tự tách rời (`n g a n   h a n g`, `v_c_b`, `kh0a`, `O.T.P`, `o-t-p`) | `HTTP 200`, `DANGER`, `Banking Scam` | `HTTP 200`, `status=DANGER`, `category=Banking Scam`, `risk_score=95` | **PASS** |
| `TC-22` | Chống lách luật (Tên miền `[.]`) | Tin giả danh Công an tách chữ kèm tên miền biến thể `vneid-xacminh[.]xyz` | `HTTP 200`, `DANGER`, `Authority Scam`, trích xuất `vneid-xacminh.xyz` | `HTTP 200`, `status=DANGER`, `category=Authority Scam`, `suspicious_domains=['vneid-xacminh.xyz']` | **PASS** |
| `TC-23` | Chống báo động giả (Khuyến cáo) | Tin `[TB]` của Công an TP.HCM khuyến cáo cảnh giác, không bấm link lạ, không gửi OTP | `HTTP 200`, `SAFE`, `safe=True`, `Normal Message` | `HTTP 200`, `status=SAFE`, `safe=True`, `risk_score=10`, `category=Normal Message` | **PASS** |

---

## 2. Đánh giá trung thực các ca hạn chế & ngoài phạm vi (Honest Quality Assessment & Known Limitations)

Bên cạnh 23/23 ca kiểm thử chức năng và bảo mật đạt yêu cầu, nhóm thực hiện đánh giá khách quan mô hình và engine lai trên 2 tập dữ liệu độc lập ngoài tập huấn luyện (trích trực tiếp từ `reports/eval_anti_evasion.md`):

### 2.1 Kết quả kiểm thử ngoài mẫu (Out-of-Sample Evaluation)
| Tập dữ liệu đánh giá | Quy mô mẫu | Đúng / Tổng | Accuracy | Precision | Recall | **F1-score** | TP | TN | **FP** | **FN** | Độ trễ TB |
| --- | --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `dataset_v2/test_v2.csv` | 384 (103 scam / 281 normal) | `369 / 384` | 96,09% | 90,74% | 95,15% | **92,89%** | 98 | 271 | **10** | **5** | `1,75 ms` |
| `dataset_v1/test_real.csv` (`TEST_C`) | 50 (35 scam / 15 normal) | `48 / 50` | 96,00% | 100,00% | 94,29% | **97,06%** | 33 | 15 | **0** | **2** | `1,62 ms` |

### 2.2 Phân tích trung thực các trường hợp còn sai sót trên `test_v2.csv`
1. **10 ca báo nhầm (False Positive — `FP = 10 / 281` tin bình thường):**
   - Xuất hiện chủ yếu ở các tin thông báo dịch vụ, xác minh tài khoản game/ví điện tử hoặc tin quảng bá chương trình có chứa nhiều từ khóa nhạy cảm trùng với kịch bản lừa đảo (ví dụ: `"ma xac minh"`, `"tai khoan ngan hang"`, `"thanh toan"`, `"nhan thuong"`, hoặc đường link ngoài whitelist hiện có), khiến bộ phân loại ML v2 (`P >= 0.35`) gắn nhãn cảnh báo thận trọng (`AI Suspicious Message`).
2. **5 ca bỏ sót (False Negative — `FN = 5 / 103` tin lừa đảo):**
   - Xuất hiện ở các kịch bản lừa đảo **gián tiếp hoặc hội thoại dài không chứa đường link/tên miền giả mạo rõ ràng** (ví dụ: mời hỗ trợ rút BHXH trước hạn, tin yêu cầu chứng minh số dư tài khoản sinh viên, hoặc tin giả nhân viên ngân hàng đọc mã xác thực theo cách diễn đạt mềm không dùng cụm đe dọa trực tiếp). Các kịch bản này khó bắt bằng đặc trưng n-gram ngắn và cần ngữ cảnh sâu hơn.
3. **2 ca bỏ sót trên `TEST_C` (`FN = 2 / 35` tin lừa đảo):**
   - Cả 2 ca (`REAL_007`, `REAL_016`) đều đã bị ẩn phần đường dẫn gốc thành chuỗi mô tả chung trong tập dữ liệu mở mà không có tên miền giả cụ thể và không có từ khóa cưỡng ép ngân hàng/công an.

### 2.3 Các kịch bản ngoài phạm vi & định hướng cải tiến giai đoạn tiếp theo
- **Chưa hỗ trợ OCR ảnh chụp màn hình:** Người dùng hiện cần sao chép/dán nội dung văn bản; chưa có module trích xuất chữ từ ảnh chụp tin nhắn Zalo/SMS.
- **Chưa phân tích sâu trang web đích & tệp đính kèm:** Hai endpoint `POST /scan-url` (quét nội dung HTML/SSL/chuyển hướng của URL) và `POST /scan-file` (quét tệp/APK đính kèm) hiện được đặt ở trạng thái placeholder trả rõ `HTTP 501 Not Implemented` để không gây hiểu nhầm.
- **Bài toán khởi tạo dữ liệu cộng đồng (Cold Start):** Kho tra cứu SĐT qua `HMAC-SHA256` chỉ đếm các báo cáo đã qua quản trị viên phê duyệt (`approved`), do đó hiệu quả tra cứu phụ thuộc vào quy mô đóng góp và kiểm duyệt liên tục theo thời gian.
- **Hướng nâng cấp đề xuất:** (1) Tinh chỉnh mô hình ngôn ngữ tiếng Việt sâu hơn (PhoBERT hoặc mô hình nhẹ cục bộ) cho các kịch bản lừa đảo gián tiếp không link; (2) bổ sung dữ liệu Hard Negatives từ tin thông báo dịch vụ hợp lệ; (3) hoàn thiện module `/scan-url`, `/scan-file` và OCR ảnh chụp màn hình ở các phiên bản sau.
