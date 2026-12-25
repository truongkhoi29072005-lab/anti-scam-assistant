# Kịch Bản Bảo Vệ 7 Phút Thực Chiến — Anti-Scam Assistant
> **Khớp 100% với bản `docs/final_defense/html_slides/index.html` bạn vừa tinh chỉnh**  
> **Nguyên tắc sống còn:** Không đọc văn mẫu · Không hát karaoke với slide · Nói như kể chuyện cho người lần đầu nghe (*Tua về Tập 1*) · Bấm đúng nhịp `07:00`

---

## 0. Nghi thức 30 giây TRƯỚC khi bấm Start (`T`)
- Cắm cáp, mở sẵn 2 tab trình duyệt cạnh nhau:
  - **Tab 1:** `docs/final_defense/html_slides/index.html` → bấm **`F`** (toàn màn hình) + **`N`** (bật Presenter Bar kín đáo ở mép dưới).
  - **Tab 2:** `http://127.0.0.1:5000` (đã seed sẵn dữ liệu sạch bằng `prepare_final_demo_data.py --seed`, đăng nhập sẵn hoặc để sẵn tab `/admin` không gõ mật khẩu dò từng ký tự trước Hội đồng).
- Tắt Zalo/Messenger/thông báo Windows (Do Not Disturb). Dọn desktop sạch.
- Hít một hơi, nhìn thẳng Thầy Chủ tịch, **bấm `T`** bắt đầu đếm ngược `07:00`.

---

## 1. Bảng Nhịp Thời Gian Khớp Chính Xác `index.html`

| Mốc giờ | Thời lượng | Slide | Thao tác phím | Trạng thái mục tiêu |
| :---: | :---: | :---: | :--- | :--- |
| `0:00–0:30` | `30s` | **Slide 1** | *(Mở sẵn)* | Cú mở màn gây chú ý + 1 câu định vị |
| `0:30–1:10` | `40s` | **Slide 2** | `→` | Câu chuyện nỗi đau + 3 con số NCA 2024 |
| `1:10–1:45` | `35s` | **Slide 3** | `→` | So sánh công bằng, chỉ ra khoảng trống |
| `1:45–2:30` | `45s` | **Slide 4** | `→` | Giải thích 3 trụ cột kiểu Feynman (dễ hiểu) |
| `2:30–2:50` | `20s` | **Slide 5** | `→` rồi `→` (spotlight 4 ô vàng) | "Bản đồ" 4 luồng sẽ demo |
| `2:50–3:10` | `20s` | **Slide 6** | `→` (xem C1, `→` qua 2 luồng) | Nói thẳng local HTTP, 0 cloud API |
| `3:10–3:30` | `20s` | **Slide 7** | `→` (3 bước sáng tầng C2) | Lý do gọi Python nội bộ (< 2 ms) |
| `3:30–4:00` | `30s` | **Slide 8** | `→` (3 bước sáng tầng C3) | Điểm nhấn kỹ thuật: 4 chuyên gia + ML v2 |
| `4:00–5:45` | **`1:45`** | **Slide 9** | `Alt+Tab` sang App + `Win + '+'` | 4 câu chuyện người thật: Lan · Minh · Admin · Hùng |
| `5:45–6:00` | `15s` | **Slide 10** | `→` | 3 lớp OWASP + tách rõ *"mượn nền vs tự làm"* |
| `6:00–6:25` | `25s` | **Slide 11** | `→` *(giữ Tab 1 `TEST_B`)* | Khoe tập MÙ trước + Wilson 95% CI + `24/24 PASS` |
| `6:25–6:45` | `20s` | **Slide 12** | `→` | 4 giới hạn trung thực → 4 bước nâng cấp |
| `6:45–7:00` | `15s` | **Slide 13** | `→` | Chốt 3 neo giá trị + 1 hạn chế thật, mời Q&A |
| *Q&A* | *3:00* | **ERD** | Bấm **`E`** *(khi bị hỏi DB)* | Bật sơ đồ 4 bảng PostgreSQL, bấm `E` quay về |

---

## 2. Lời Nói Từng Slide (Văn Nói Tự Nhiên — Không Đọc Như Máy)

### Slide 1 · Mở Màn Gây Tò Mò (`0:00 – 0:30` · 30 giây)
> *[Đứng thẳng, nhìn Hội đồng trước khi nhìn màn hình — KHÔNG đọc "Kính chào quý thầy cô, hôm nay em rất vinh dự..."]*
>
> "Thưa quý thầy cô, giả sử 9 giờ tối nay điện thoại người thân của mình rung lên một tin nhắn: *'Công an thông báo VNeID bị kh0a, nhập mã O.T.P tại vneid-xacminh.xyz trong 2 tiếng'*.
>
> **[NGỪNG 1 NHỊP]**
>
> Người bình thường rất dễ hoảng — nhưng lại ngại copy tin nhắn ngân hàng thật dán lên mấy trang web ngoài kia vì sợ lộ dữ liệu.
>
> Em là **Lê Trường Khôi**, lớp 23DTHQA3. Trong đúng 7 phút tới, em trình bày **Anti-Scam Assistant** — công cụ chạy hoàn toàn cục bộ, phát hiện tin lừa đảo tiếng Việt trong **chưa tới 2 mili-giây**, **không lưu một ký tự tin gốc nào**, và chỉ cảnh báo số điện thoại đã được kiểm duyệt."

---

### Slide 2 · Nỗi Đau & Con Số Thật (`0:30 – 1:10` · 40 giây)
> *[Bấm `→` sang Slide 2 — KHÔNG đọc lại từng dòng trên slide]*
>
> "Vì sao bài toán này đáng giải? Theo khảo sát năm 2024 của Hiệp hội An ninh mạng Quốc gia, người Việt mất **18.900 tỷ đồng** vì lừa đảo trực tuyến — cứ **220 người dùng smartphone có 1 người dính bẫy**, và hơn **62%** là giả danh ngân hàng hoặc công an.
>
> Nhìn kỹ vào tin nhắn thật, em thấy 3 nút thắt khiến người dùng vẫn bị lừa:
> - Thứ nhất, kẻ gian không viết từ khóa đàng hoàng nữa — chúng tách chữ `O.T.P`, đổi số `kh0a`, bỏ `http://` để chui qua bộ lọc cũ.
> - Thứ hai, người dùng sợ lộ số dư, lộ SĐT nên không dám gửi tin lên server bên thứ ba.
> - Thứ ba, các danh sách tố cáo SĐT thả nổi trên mạng rất dễ bị lợi dụng để vu khống số vô tội."

---

### Slide 3 · Công Cụ Cũ Tốt Ở Đâu & Hở Ở Đâu (`1:10 – 1:45` · 35 giây)
> *[Bấm `→` sang Slide 3 — giọng khách quan, KHÔNG chê dìm đối thủ]*
>
> "Hiện nay mình đã có những công cụ rất tốt, nhưng mỗi công cụ giải một mảng riêng:
> - Zalo hay Messenger chỉ bảo vệ gói gọn trong app của họ, không soi được SMS ngoài.
> - Chống Lừa Đảo rất mạnh về kiểm tra đường link, nhưng không phân tích ngữ cảnh một đoạn tin nhắn tiếng Việt bị viết lách luật.
> - Còn Truecaller dựa vào gắn nhãn cộng đồng, thiếu lớp kiểm duyệt trước khi cảnh báo.
>
> Khoảng trống còn bỏ ngỏ chính là một công cụ **không phụ thuộc nền tảng**, đọc được tiếng Việt lách luật ngay cục bộ, giải thích rõ chiêu trò bằng tiếng Việt dễ hiểu, và tra cứu SĐT có kiểm duyệt."

---

### Slide 4 · Ba Trụ Cột Của Giải Pháp (`1:45 – 2:30` · 45 giây)
> *[Bấm `→` sang Slide 4 — giải thích đời thường kiểu Feynman]*
>
> "Để lấp đúng 3 lỗ hổng đó, em dựng hệ thống trên 3 trụ cột:
> - **Trụ thứ nhất — Bộ não lai v2.2:** Luật hành vi xử lý những chiêu mạo danh rõ rành rành, còn mô hình Học máy v2 bắt các biến thể câu chữ chưa từng gặp — và luôn trả về lời giải thích dễ hiểu thay vì chỉ báo 'nguy hiểm'.
> - **Trụ thứ hai — Quên sạch dữ liệu nhạy cảm ngay từ cửa vào:** Trước khi chạm vào cơ sở dữ liệu, SĐT tự động bị che thành `<PHONE>`, còn cả nội dung lẫn SĐT đều được băm một chiều có khóa bằng **HMAC-SHA256**. Có lộ DB cũng không lần ngược được tin gốc.
> - **Trụ thứ ba — Kiểm duyệt trước khi cảnh báo:** Báo cáo gửi lên luôn nằm trạng thái chờ (`pending`) và chặn gửi trùng `HTTP 409`; chỉ khi Admin xác minh xong thì tra cứu SĐT mới hiện cảnh báo."

---

### Slide 5 · Bản Đồ Use Case Trước Khi Demo (`2:30 – 2:50` · 20 giây)
> *[Bấm `→` sang Slide 5 → đợi 2 giây rồi bấm `→` bật spotlight 4 ô viền vàng]*
>
> "Trước khi vào kiến trúc và demo, em gửi thầy cô tấm bản đồ gồm **2 tác nhân** và **8 chức năng** đã hoàn thiện.
>
> Hôm nay trong 7 phút, mình chỉ đi đúng **4 ô viền vàng** tạo thành một vòng khép kín: người dùng **kiểm tra tin nhắn** → **gửi báo cáo ẩn danh** → Admin **duyệt trên `/admin`** → và người khác **tra cứu ra cảnh báo đã xác minh**."

---

### Slide 6 · Kiến Trúc C1 — Trung Thực Với Nguyên Mẫu (`2:50 – 3:10` · 20 giây)
> *[Bấm `→` sang Slide 6 — nói ngắn, ăn điểm ở sự trung thực kỹ thuật]*
>
> "Ở mức tổng quan **C1**, em thể hiện trung thực đúng trạng thái triển khai hiện tại: hệ thống là nguyên mẫu chạy cục bộ tại `127.0.0.1:5000` qua HTTP, **0 lời gọi API AI ra bên ngoài** nên dữ liệu không bao giờ rời khỏi máy. Tất nhiên khi đưa lên Internet thật, bắt buộc phải đặt sau Nginx bọc HTTPS."

---

### Slide 7 · Kiến Trúc C2 — Vì Sao Gọi Nội Bộ? (`3:10 – 3:30` · 20 giây)
> *[Bấm `→` sang Slide 7 → bấm `→` qua 3 nhịp sáng: Frontend/Backend → Engine → Database]*
>
> "Phóng to vào **C2**, hệ thống tách phẳng làm 4 container: giao diện Web gọi REST API tới Flask Backend — nơi gác cổng xác thực, kiểm tra CSRF và băm HMAC.
>
> Điểm em cố ý thiết kế là để Flask gọi **Hybrid Engine** trực tiếp nội bộ bằng Python thay vì tách thành dịch vụ HTTP riêng — nhờ vậy giữ độ trễ quét ở mức **dưới 2 mili-giây**, rồi ghi log ẩn danh xuống PostgreSQL qua SQL tham số hóa."

---

### Slide 8 · Kiến Trúc C3 — Trái Tim Hệ Thống (`3:30 – 4:00` · 30 giây · ĐINH KỸ THUẬT)
> *[Bấm `→` sang Slide 8 → bấm `→` qua đúng 3 tầng khi nói — ĐỪNG đọc vội, nhấn rõ từng tầng]*
>
> "Đây là phần cốt lõi nhất em tự xây bên trong **Hybrid Engine**:
> - **[Bấm `→` — Tầng 1]** Tin nhắn thô đi qua **Text Normalizer** để 'ủi phẳng' các mánh lách luật như `O.T.P`, `v_c_b`, `kh0a` nhưng vẫn bảo toàn tên miền.
> - **[Bấm `→` — Tầng 2]** Văn bản sạch chạy song song qua **4 bộ phân tích**: một bộ soi tên miền giả dựa trên whitelist ngân hàng/nhà nước Việt Nam; một bộ **Safe-Context Guard** nhận diện câu phủ định để bảo vệ tin OTP thật; bộ luật 4 cụm hành vi nhận diện 6 nhóm lừa đảo; và mô hình **TF-IDF + LinearSVC v2** đã hiệu chuẩn ở ngưỡng `0.35`.
> - **[Bấm `→` — Tầng 3]** Cuối cùng **Decision Aggregator** gộp điểm, trả về mức rủi ro, tên miền nghi vấn và khuyến nghị tiếng Việt chỉ trong **~1,7 mili-giây**."

---

### Slide 9 · Live Demo Theo 4 Câu Chuyện (`4:00 – 5:45` · ĐÚNG 1 PHÚT 45 GIÂY)
> *[Bấm `→` sang Slide 9 → nói 1 câu dẫn rồi `Alt+Tab` sang Tab App `127.0.0.1:5000` — nhớ bấm `Win + '+'` phóng to khu vực kết quả cho thầy cô cuối phòng đọc rõ, xong bấm `Win + Esc`! Nếu máy trục trặc bất ngờ, bấm ngay nút `Backup Screenshots (6)` hoặc `Backup Video` trên chính Slide 9 — tuyệt đối không đứng chờ!]*
>
> "Để tránh biến demo thành tour bấm nút, em kể nhanh **4 tình huống người thật** khớp đúng 4 ô viền vàng lúc nãy:
>
> - **Tình huống 1 — Bạn Lan nhận 3 tin nhắn (`35s`):**
>   - Đầu tiên là tin OTP ngân hàng thật có câu nhắc *'Không chia sẻ mã cho ai'* → hệ thống nhờ **Safe-Context Guard** giữ nguyên màu xanh **SAFE (10/100)**, không báo động giả.
>   - Tin thứ 2 giả danh Công an dọa khóa VNeID kèm tên miền trần `vneid-xacminh.xyz` → bật ngay **DANGER**, chỉ rõ tên miền nhái và 2 chiêu thao túng tâm lý.
>   - Tin thứ 3 kẻ gian tách chữ `n g a n  h a n g`, `v_c_b`, `kh0a`, `O.T.P`, che dấu chấm `vcb-xacthuc[.]top` → vẫn bắt trúng **DANGER** và giải mã đúng tên miền giả.
>
> - **Tình huống 2 — Anh Minh báo cáo tin giả ngân hàng (`25s`):**
>   - Sang tab Báo cáo, gửi tin có SĐT thật → hệ thống trả `HTTP 201`, tự động che SĐT thành **`<PHONE>`** ngay trước khi lưu và đặt ở trạng thái **`pending`**.
>   - Thử bấm gửi lại y chang tin đó → bị chặn ngay `HTTP 409` nhờ kiểm tra trùng `text_hash` HMAC.
>
> - **Tình huống 3 — Admin duyệt bài trên `/admin` (`25s`):**
>   - Sang cổng `/admin` đã đăng nhập bằng mật khẩu băm muối + kèm `X-CSRF-Token`. Thấy ngay báo cáo giả BIDV đang `pending` kèm thống kê nhanh → bấm **Duyệt**.
>
> - **Tình huống 4 — Anh Hùng tra cứu số lạ trước khi chuyển tiền (`20s`):**
>   - Lúc chưa duyệt, tra số `0974 815 293` trả về **0 cảnh báo** để tránh vu khống. Bây giờ sau khi Admin vừa duyệt xong, tra lại đúng số đó → lập tức hiện **1 cảnh báo Lừa đảo ngân hàng đã xác minh** qua `HMAC-SHA256`."
>
> *[Quay lại `Alt+Tab` về Slide — kiểm tra đồng hồ đang quanh mốc `01:15` còn lại!]*

---

### Slide 10 · Bảo Mật & Ranh Giới "Mượn Nền vs Tự Làm" (`5:45 – 6:00` · 15 giây)
> *[Bấm `→` sang Slide 10 — nói dứt khoát trong 15 giây!]*
>
> "Về kỹ thuật và công sức thực hiện: em sử dụng nền **Flask, Scikit-learn và PostgreSQL**. Còn phần em tự thiết kế và khóa chặt gồm **3 lớp bảo vệ theo chuẩn OWASP**:
> - Băm có khóa **HMAC-SHA256** cho cả `text_hash` lẫn `phone_hmac` cùng che `<PHONE>`;
> - Trang `/admin` khóa bằng Werkzeug + `HttpOnly`/`SameSite=Lax` + **Synchronizer `X-CSRF-Token`** (thiếu hoặc sai là chặn `HTTP 403`);
> - Toàn bộ SQL tham số hóa `%s`, `escapeHtml()` chống XSS, rate limit theo IP `429` và chặn trùng `409`."

---

### Slide 11 · Minh Chứng Bằng Con Số & Tập Mù (`6:00 – 6:25` · 25 giây)
> *[Bấm `→` sang Slide 11 — MẶC ĐỊNH đang hiện Tab 1 `TEST_B Blind`! Khoe tập MÙ trước để ăn trọn điểm trung thực khoa học!]*
>
> "Em không nói hệ thống 'rất chính xác' — em đưa thẳng con số đo được:
> - Toàn bộ **24/24 ca kiểm thử tự động** — kể cả `TC-24` xác nhận chặn CSRF `403` — đều Pass.
> - Quan trọng nhất là tập kiểm thử **mù hoàn toàn `TEST_B`** gồm 178 tin mạng xã hội mà em chưa từng đụng tới khi tinh chỉnh luật: hệ thống đạt **Precision 99,2%** — chỉ báo nhầm đúng **1 trên 32 tin bình thường** — F1 **91,1%** trong **2,18 mili-giây**.
> - Và vì 32 tin bình thường cỡ mẫu còn nhỏ, em gắn luôn **thanh sai số Wilson 95%** lên từng cột để minh bạch độ bất định. Trên hai tập phát triển lặp `TEST_C` và `test_v2`, F1 đạt **97,1%** (0 FP) và **92,9%**."
>
> *(Ghi chú: Nếu Hội đồng hỏi tiến trình cải thiện v1 → v2 → v2.2 thì mới bấm phím **`2`** hoặc **`3`** ngay trên Slide 11!)*

---

### Slide 12 · 4 Giới Hạn Thật → 4 Bước Tiếp Theo (`6:25 – 6:45` · 20 giây)
> *[Bấm `→` sang Slide 12 — ngắn gọn, thẳng thắn]*
>
> "Nhìn thẳng vào 4 giới hạn hiện tại để mở lộ trình tiếp theo:
> 1. Cỡ mẫu tin bình thường trên tập mù còn ít (`n=32`) → cần mở rộng tập mù và thêm Hard Negatives.
> 2. Recall tập mù đạt `84,3%`, bỏ sót các tin lừa đảo dạng trò chuyện không gắn link → bước tới sẽ ghép thêm **PhoBERT hoặc LLM cục bộ làm tầng kiểm tra bậc 2**.
> 3. Đang chạy local HTTP và rate limit trong RAM → lên thực tế cần **Nginx HTTPS/TLS, xoay vòng khóa HMAC và Redis**.
> 4. Hiện mới dán chữ và để `/scan-url`, `/scan-file` trả `HTTP 501` → tương lai bổ sung **OCR ảnh chụp màn hình** và worker sandbox cách ly."

---

### Slide 13 · Kết Bài Đọng Lại Trong Đầu Hội Đồng (`6:45 – 7:00` · 15 giây)
> *[Bấm `→` sang Slide 13 — GIỮ NGUYÊN SLIDE NÀY SUỐT 3 PHÚT Q&A! Nhìn chậm qua từng thầy cô]*
>
> "Nếu chỉ giữ lại 3 điều về **Anti-Scam Assistant**, em mong thầy cô nhớ:
> - **99,2% Precision trên tập mù** trong **2 mili-giây** chạy CPU cục bộ;
> - **Không lưu một ký tự dữ liệu gốc nào** nhờ keyed HMAC-SHA256 và CSRF 403;
> - **24/24 ca kiểm thử tự động đạt chuẩn**, củng cố thêm bởi 100 giờ đào tạo từ 3 chứng chỉ AWS Academy.
>
> **[NGỪNG 1 NHỊP]**
>
> Và hạn chế thật nhất em biết mình cần giải tiếp là **Recall 84,3%** với tin hội thoại không có link trên tập mù còn nhỏ. Em xin cảm ơn quý thầy cô và rất mong nhận câu hỏi phản biện ạ!"

---

## 3. Phản Xạ Q&A 3 Phút — 5 Câu Xoáy Nhất (Trả Lời Kiểu Kỹ Sư Thật)

> **Luật vàng 3 giây trước khi trả lời:** Nghe hết câu hỏi → Gật đầu → Trả lời **thẳng ý chính ở câu đầu tiên** (tuyệt đối không cãi, không *"tại trên mạng dùng nhiều"*, cái gì chưa làm thì nói thẳng chưa làm!).

1. **Hội đồng hỏi về CSDL / bảng dữ liệu / chống lộ SĐT thế nào?**
   - **Thao tác:** Bấm ngay phím **`E`** để bật **Appendix PostgreSQL ERD**!
   - **Trả lời (20s):** *"Dạ thưa thầy/cô, DB gồm đúng 4 bảng chuẩn hóa. Bảng `checks` chỉ lưu `text_hash` băm bằng keyed HMAC-SHA256 (`TEXT_HMAC_SECRET`), không lưu tin gốc. Bảng `reports` lưu `masked_text` đã che `<PHONE>` và `phone_hmac` (`PHONE_HMAC_SECRET`). Vì SĐT VN 10 số có không gian dưới 1 tỷ, nếu băm SHA-256 trần mà lộ DB sẽ bị dò từ điển offline trong vài giây — có thêm khóa bí mật `.env` mới chặn được tấn công đó ạ."* *(Trả lời xong bấm **`E`** quay về Slide 13.)*

2. **Sao không dùng luôn ChatGPT API hay PhoBERT cho mạnh, lại đi làm Luật + LinearSVC?**
   - **Trả lời (20s):** *"Dạ có 3 lý do thực tế ạ: Thứ nhất là **riêng tư** — gửi tin nhắn ngân hàng lên API đám mây đi ngược lại mục tiêu không lộ dữ liệu của em. Thứ hai là **tốc độ** — LinearSVC + luật chạy ~1,7 ms trên CPU thường, không cần GPU. Thứ ba là **giải thích được** — luật chỉ rõ tên miền giả và chiêu trò tâm lý. Em cũng thấy rõ giới hạn của nó với tin hội thoại không link (Recall 84,3% trên tập mù), nên em đặt PhoBERT/LLM cục bộ làm tầng 2 trong lộ trình tiếp theo ạ."*

3. **Sao trên Slide 11 tập `TEST_B` Recall chỉ 84,3%, thấp hơn `test_v2` (95,2%)?**
   - **Trả lời (20s):** *"Dạ đó là khác biệt tự nhiên giữa tập phát triển lặp và tập mù hoàn toàn ạ. `test_v2` là tập em đã dùng trong quá trình tối ưu nên kết quả lạc quan hơn; còn `TEST_B` là 178 tin mạng xã hội em đóng băng mô hình mới chấm một lần duy nhất. Em kiểm tra 23 ca sót (FN) thì chủ yếu là tin dụ dỗ hội thoại ngắn không có link hay từ khóa ngân hàng/công an — đúng điểm yếu của mô hình n-gram mà tầng ngữ nghĩa bậc 2 cần giải quyết ạ."*

4. **Đã đặt `SameSite=Lax` cho cookie Admin rồi, sao còn thêm `X-CSRF-Token`?**
   - **Trả lời (15s):** *"Dạ theo OWASP CSRF Cheat Sheet, `SameSite=Lax` chỉ là lớp giảm thiểu một phần (vẫn có rủi ro ở kịch bản cùng site/subdomain hoặc trình duyệt cũ). Nên khi Admin đăng nhập em sinh token 256-bit trong session, bắt buộc gửi qua header `X-CSRF-Token` và so sánh hằng thời gian bằng `hmac.compare_digest` — thiếu hoặc sai trả `HTTP 403`, đã có ca test tự động `TC-24` chứng minh ạ."*

5. **C1/C2 ghi `[HTTP]` trên `127.0.0.1:5000`, vậy có mất an toàn không? Còn `/scan-url`, `/scan-file` sao để `HTTP 501`?**
   - **Trả lời (20s):** *"Dạ nếu đưa ra Internet mà để HTTP chắc chắn không an toàn — em vẽ `[HTTP]` vì muốn sơ đồ trung thực 100% với bản đang chạy cục bộ trên máy hôm nay, còn ra production bắt buộc đặt sau Nginx TLS/HTTPS và bật `SESSION_COOKIE_SECURE=True`. Tương tự với `/scan-url` và `/scan-file`, em cố ý trả `HTTP 501` thay vì trả `SAFE` giả mạo theo nguyên tắc fail-closed, vì quét URL/file thật cần sandbox cách ly chống SSRF và mã độc ạ."*
