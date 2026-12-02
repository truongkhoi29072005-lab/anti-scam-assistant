# Kiểm tra mẫu giả mạo người thân trong `scanner/message_scanner.py`

## 1. Kết luận kiểm tra
- **Kết quả**: **không có**
- Trong toàn bộ file [`scanner/message_scanner.py`](file:///D:/scam-project/scanner/message_scanner.py) (311 dòng), **không có** nhóm từ khóa, từ khóa đơn lẻ, hoặc biểu thức chính quy (regex) nào liên quan đến giả mạo người thân/bạn bè (ví dụ: `"mẹ"`, `"bố"`, `"con"`, `"cháu"`, `"anh"`, `"chị"`, `"bạn bè"`, `"đổi số"`, `"số mới"`, `"chuyển tiền gấp"`, `"cần tiền"` hoặc dạng không dấu tương ứng).

## 2. Danh sách các nhóm và mẫu hiện có trong `scanner/message_scanner.py` (đối chứng)
- Regex duy nhất trong file nằm ở hàm [`clean_text`](file:///D:/scam-project/scanner/message_scanner.py#L37-L41) (`r"[^a-zA-ZÀ-ỹ0-9\s.:/]"`, dòng 38), chỉ dùng để lọc ký tự đặc biệt.
- Từ điển `scam_keywords` (dòng 59–126) gồm 5 nhóm (tổng 51 từ khóa, đều không thuộc nhóm giả mạo người thân):
  1. `Banking Scam` (dòng 61–73): `"otp"`, `"ngan hang"`, `"tai khoan"`, `"mb bank"`, `"vietcombank"`, `"xac minh tai khoan"`, `"khoa tai khoan"`, `"chuyen khoan"`, `"internet banking"`, `"so du"`, `"mat khau"`
  2. `Job Scam` (dòng 75–85): `"viec lam"`, `"luong cao"`, `"tuyen dung"`, `"kiem tien"`, `"online"`, `"part time"`, `"thu nhap"`, `"khong can kinh nghiem"`, `"lam tai nha"`
  3. `Fake Delivery Scam` (dòng 87–95): `"don hang"`, `"ship"`, `"giao hang"`, `"phi ship"`, `"van chuyen"`, `"buu dien"`, `"cod"`
  4. `Phishing Scam` (dòng 97–109): `"click link"`, `"dang nhap"`, `"verify"`, `"reset password"`, `"xac minh"`, `"facebook bi khoa"`, `"link xac minh"`, `"bam vao"`, `"nhap otp"`, `"dang ky thong tin"`, `"cap nhat thong tin"`
  5. `Prize Scam` (dòng 111–125): `"chuc mung"`, `"trung thuong"`, `"trung giai"`, `"tri an khach hang"`, `"facebook thong bao"`, `"nhan qua"`, `"phieu qua tang"`, `"voucher"`, `"xe may"`, `"iphone"`, `"150 trieu"`, `"giai dac biet"`, `"may man"`
- Từ điển `suspicious_patterns` (dòng 142–167) gồm 20 mẫu trọng số tổng quát (không có mẫu giả mạo người thân): `"http"`, `"https"`, `"www"`, `".icu"`, `".xyz"`, `".vip"`, `".top"`, `"otp"`, `"xac minh"`, `"click"`, `"bam vao"`, `"trung thuong"`, `"chuc mung"`, `"nhan tien"`, `"ho tro"`, `"bhtn"`, `"tro cap"`, `"khan cap"`, `"ngay lap tuc"`, `"tai khoan"`.
  - Ghi chú đối chứng: các cụm giao dịch/khẩn cấp tổng quát như `"chuyen khoan"` (dòng 69), `"nhan tien"` (dòng 159), `"khan cap"` (dòng 164), `"ngay lap tuc"` (dòng 165) có mặt nhưng không gắn với ngữ cảnh người thân/đổi số.
