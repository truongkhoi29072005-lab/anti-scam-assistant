# Bộ 5 Câu Hỏi Khảo Sát Người Dùng Mục Tiêu — Week 5 (`Anti-Scam Assistant`)

- **Môn học:** Đồ án chuyên ngành (`CMP436`) — HUTECH
- **Sinh viên thực hiện:** Lê Trường Khôi (`2380614604` — Lớp `23DTHQA3`)
- **Mục đích:** Gửi nhanh qua Zalo / Messenger hoặc hỏi trực tiếp **5 người quen đại diện 5 nhóm người dùng (`U1`–`U5`)** để đối chiếu, xác thực hoặc cập nhật thông tin thực tế vào **Table 1.1** trong tệp `Week5_Survey_and_Chapter1_LeTruongKhoi.docx` trước khi nộp chính thức.

---

## 1. Danh sách 5 nhóm người được khảo sát gợi ý

| Mã | Nhóm đối tượng đại diện | Gợi ý người hỏi thực tế |
| :-: | --- | --- |
| **U1** | Sinh viên năm 1–2 (19–20 tuổi) | Bạn sinh viên năm 2 HUTECH hay tìm việc làm thêm / gia sư |
| **U2** | Sinh viên năm 3–4 (21–22 tuổi) | Bạn cùng lớp CNTT hoặc Kinh tế hay mua hàng online / tìm việc CTV |
| **U3** | Nhân viên văn phòng (25–30 tuổi) | Anh/chị làm hành chính, kế toán, tài chính thường nhận nhiều SMS OTP |
| **U4** | Phụ huynh / Người trung niên (45–55 tuổi) | Bố/mẹ, cô/chú dùng Zalo & SMS hằng ngày |
| **U5** | Người mua sắm online / Freelancer (23–26 tuổi) | Bạn bè hay giao dịch với người lạ qua Messenger/Zalo và tra cứu SĐT lạ |

---

## 2. Mẫu tin nhắn mở đầu (Copy-Paste gửi Zalo / Messenger)

> *"Chào anh/chị/bạn, mình đang làm đồ án chuyên ngành về công cụ web hỗ trợ phát hiện tin nhắn lừa đảo tiếng Việt (Anti-Scam Assistant) tại HUTECH. Nhờ anh/chị/bạn dành khoảng 2 phút trả lời giúp mình 5 câu hỏi ngắn dưới đây (hoàn toàn ẩn danh, không lưu thông tin cá nhân) nhé! Cảm ơn nhiều ạ."*

---

## 3. 5 Câu Hỏi Phỏng Vấn Trọng Tâm

1. **Kênh nhận tin & trải nghiệm lừa đảo:**
   > *Anh/chị/bạn thường nhận các tin nhắn nghi lừa đảo (giả ngân hàng, công an/VNeID, giao hàng thu phí, việc làm gia sư/CTV, trúng thưởng...) qua kênh nào nhiều nhất (`SMS`, `Zalo`, `Facebook Messenger`, hay gọi điện)? Có tình huống nào từng làm mình suýt tin không?*

2. **Cách tự kiểm chứng hiện tại & khó khăn gặp phải:**
   > *Khi nhận một tin nhắn đáng ngờ kèm đường link lạ hoặc yêu cầu gấp, anh/chị/bạn thường kiểm tra bằng cách nào (tìm Google, hỏi người thân, xem cảnh báo của Zalo/Messenger, hay tra SĐT trên Facebook)? Cách đó có bất tiện hay khiến mình thấy chưa yên tâm ở điểm nào?*

3. **Nhận thức về rủi ro tài khoản "0 đồng" & thao túng tâm lý:**
   > *Anh/chị/bạn có từng nghĩ rằng "tài khoản ngân hàng không có tiền hoặc chỉ có vài trăm nghìn thì thao tác theo hướng dẫn người lạ cũng không sợ mất tiền" không? Nếu bị đối tượng thúc ép liên tục theo kiểu "bên anh/chị đã trừ tiền rồi, làm gấp đi", mình có dễ bị rối không?*

4. **Lo ngại về quyền riêng tư khi dùng công cụ kiểm tra:**
   > *Nếu cần dán một tin nhắn ngân hàng (có mã OTP, tên ngân hàng hoặc số điện thoại cá nhân) lên một trang web bên ngoài để kiểm tra thật/giả, anh/chị/bạn có lo ngại bị lộ thông tin cá nhân hay bị lưu trữ nội dung tin nhắn không?*

5. **Tính năng & cách hiển thị mong muốn nhất:**
   > *Nếu có một trang web miễn phí hỗ trợ kiểm tra tin nhắn và tra cứu SĐT lừa đảo, anh/chị/bạn mong muốn điều gì nhất?*
   > *(Gợi ý: thang màu Xanh/Vàng/Đỏ dễ nhìn; chỉ rõ tên miền giả và giải thích thủ đoạn tâm lý bằng tiếng Việt dễ hiểu; không báo nhầm tin OTP thật; không lưu tin nhắn gốc; chỉ hiển thị cảnh báo SĐT đã được quản trị viên duyệt để tránh tố cáo ảo.)*

---

## 4. Ghi chú nhanh khi cập nhật vào `Table 1.1`

- Sau khi nhận câu trả lời của 5 người quen, chỉ cần đối chiếu lại độ tuổi, nghề nghiệp và ý chính từng dòng `U1`–`U5` trong `scripts/build_week5_submission.py` rồi chạy lại `python -X utf8 scripts/build_week5_submission.py` (hoặc chỉnh trực tiếp trong Word) để đồng bộ 100% dữ liệu khảo sát thực tế.
