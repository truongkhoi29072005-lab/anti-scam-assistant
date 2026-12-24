# Final Defense Expert Speaking Script & Q&A Playbook (7 Minutes — Executive Minimalist Edition)

- **Project:** Anti-Scam Assistant — A Hybrid Vietnamese Scam Message Detection, Anonymized Reporting, and Verified Phone Lookup System
- **Student:** Le Truong Khoi — Student ID `2380614604` (Class `23DTHQA3`, Major: Information Technology)
- **Supervisor:** **PhD. Nguyen Quang Trung** — Ho Chi Minh City University of Technology (HUTECH)
- **Final Report Reference:** `docs/week15_submission/CMP436_LeTruongKhoi_NguyenQuangTrung.pdf` (62 pages, 45-page main body, December 2026)
- **Slide Deck:** `docs/final_defense/AntiScam_Final_Defense_LeTruongKhoi.pptx` *(Backup PDF: `AntiScam_Final_Defense_LeTruongKhoi.pdf`)* — **13 Main Slides + Slide 14 Appendix Q&A (PostgreSQL ERD)**

---

## 1. Exact 7:00 Time Budget (HUTECH Defense Handbook — Part B & C)

| Block | Time Window | Duration | Slides | Engineering Focus |
| --- | :---: | :---: | :---: | --- |
| **1. Opening, NCA 2024 Context & Gap** | `0:00 – 1:10` | `1:10` | Slides 1 – 3 | NCA 2024 losses & VND 58.385M case study; platform & literature gap |
| **2. Three Pillars & Use Cases** | `1:10 – 2:10` | `1:00` | Slides 4 – 5 | Hybrid v2.2 + Keyed HMAC + CSRF Moderation; 4 gold demo flows |
| **3. C4 Architecture (C1 → C2 → C3)** | `2:10 – 3:35` | `1:25` | Slides 6 – 8 | Local HTTP honesty (`127.0.0.1:5000`), auth/CSRF & C3 Rule+ML fusion |
| **4. Live Demo (5 Scenarios / 4 Flows)** | `3:35 – 5:35` | `2:00` | Slide 9 (Browser) | Safe OTP, VNeID spoof, `O.T.P` evasion, `<PHONE>` + 409, `/admin` CSRF + lookup |
| **5. Security, Wilson CI Results & Roadmap** | `5:35 – 7:00` | `1:25` | Slides 10 – 13 | Keyed HMAC + CSRF (403), `24/24` PASS, `TEST_B` Wilson 95% CIs, 4 roadmap steps |
| **On-Demand Appendix** | *Q&A only* | — | Slide 14 | PostgreSQL 4-table ERD (`Keyed HMAC-SHA256` text & phone, `<PHONE>`) |

---

## 2. Slide-by-Slide Bilingual Expert Script (`0:00 → 7:00`)

> **Delivery Guidance:** Maintain a calm, evidence-driven engineering tone (~135–145 words/min in English). Lead with **trade-offs and verified measurements** (why Rule + ML outperforms standalone pipelines, why `TEST_B` blind holdout reports 95% Wilson Confidence Intervals for its 32 normal samples, why keyed `HMAC-SHA256` protects both `text_hash` and `phone_hmac`, and why `X-CSRF-Token` supplements `SameSite=Lax`). Never read slide cards verbatim; narrate the engineering reasoning behind each slide.

---

### Slide 1 — Title Slide (`0:00 – 0:15` · 15s)

- **English (Expert Defense):**
  > "Good morning, Committee members and PhD. Nguyen Quang Trung. I am Le Truong Khoi from Class 23DTHQA3, Major in Information Technology at HUTECH. Today I present **Anti-Scam Assistant**—a standalone local web prototype for Vietnamese scam message detection, anonymized reporting, and moderated phone lookup engineered with explainable hybrid NLP and keyed `HMAC-SHA256` privacy-by-design."
- **Tiếng Việt (Tương đương):**
  > "Kính chào quý thầy cô trong Hội đồng và thầy hướng dẫn TS. Nguyễn Quang Trung. Em là Lê Trường Khôi, lớp 23DTHQA3, ngành Công nghệ Thông tin, HUTECH. Hôm nay em xin trình bày đồ án chuyên ngành **Anti-Scam Assistant** — nguyên mẫu web chạy cục bộ phát hiện tin nhắn lừa đảo tiếng Việt theo kiến trúc lai có giải thích, báo cáo ẩn danh và tra cứu số điện thoại đã kiểm duyệt bằng `HMAC-SHA256` có khóa."

---

### Slide 2 — Problem & Core Pain Points (`0:15 – 0:45` · 30s)

- **English (Expert Defense):**
  > "According to Vietnam's primary 2024 NCA Cybersecurity Research and Survey Report, online scams caused **VND 18,900 billion** (~USD 744 million) in losses, hitting **1 in 220** smartphone users. **62.08%** faced bank or police impersonation and **66.24%** experienced personal data misuse, yet only **45.69%** formally reported. In our Chapter 2.1.2 case study, a university student seeking online tutoring on Facebook/Messenger was manipulated via a fake overseas transfer into an unauthorized credit loan of **VND 58.385 million**. Meanwhile, scammers evade basic filters using split tokens (`O.T.P`), leetspeak (`kh0a`), and bare domains, while users fear pasting bank SMS into clouds or trusting unmoderated phone lists."
- **Tiếng Việt (Tương đương):**
  > "Theo Báo cáo nghiên cứu, khảo sát an ninh mạng 2024 của Hiệp hội An ninh mạng Quốc gia (NCA), lừa đảo trực tuyến gây thiệt hại **18.900 tỷ đồng** (~744 triệu USD), cứ **220 người dùng smartphone có 1 nạn nhân**. **62,08%** gặp giả mạo ngân hàng/công an và **66,24%** bị lộ lọt thông tin cá nhân, nhưng chỉ **45,69%** trình báo. Trong nghiên cứu tình huống Mục 2.1.2, một sinh viên tìm việc gia sư qua Facebook/Messenger đã bị thao túng qua biên lai chuyển tiền giả dẫn đến khoản vay tín dụng **58,385 triệu đồng**. Kẻ gian liên tục né bộ lọc bằng tách chữ (`O.T.P`), leetspeak (`kh0a`) và tên miền trần, còn người dân e ngại gửi tin nhắn lên đám mây hoặc tin danh sách đen chưa kiểm duyệt."

---

### Slide 3 — Existing Solutions vs. Our Gap (`0:45 – 1:10` · 25s)

- **English (Expert Defense):**
  > "Comparing deployed tools (Table 2.1), Zalo and Messenger stay ecosystem-locked with generic banners; ChongLuaDao focuses on URLs; and Truecaller indexes cloud contacts without Vietnamese anti-evasion text NLP. In published literature (Section 2.4.5, Table 2.2)—spanning Almeida (2011), Pham & Le-Hong (2016), Vu et al. (2023) LSTM/PhoBERT, and Hoang et al. (2024) Federated PhoBERT—prior studies focused on offline spam models without bare-domain whitelisting, tactic XAI, or moderated lookup. Built on Tran et al.'s (2026) CC BY 4.0 Vietnamese SMS dataset, Anti-Scam Assistant bridges this gap locally."
- **Tiếng Việt (Tương đương):**
  > "Đối chiếu các nền tảng hiện có (Bảng 2.1), Zalo và Messenger bị khóa kín trong hệ sinh thái; ChongLuaDao thiên về URL; Truecaller tập trung danh bạ cuộc gọi mà thiếu NLP tiếng Việt chống lách từ khóa. Về học thuật (Mục 2.4.5, Bảng 2.2) — từ Almeida (2011), Pham & Le-Hong (2016) đến Vu và cộng sự (2023) hay Hoang và cộng sự (2024) dùng PhoBERT — các nghiên cứu tập trung mô hình phân loại spam ngoại tuyến, chưa tích hợp whitelist tên miền Việt Nam, giải thích thủ đoạn hay tra cứu kiểm duyệt. Dựa trên bộ dữ liệu SMS tiếng Việt CC BY 4.0 của Tran và cộng sự (2026), hệ thống lấp đầy khoảng trống thực tiễn này."

---

### Slide 4 — Proposed Solution: 3 Core Pillars (`1:10 – 1:45` · 35s)

- **English (Expert Defense):**
  > "Anti-Scam Assistant stands on three core pillars. First, **Hybrid Engine v2.2** combines an anti-evasion normalizer, 4 behavioral threat clusters plus Safe-Context Guard, and Calibrated ML v2 (`TF-IDF char_wb + LinearSVC @ 0.35`) for explainable domain and tactic warnings. Second, **Privacy-by-Design** persists zero raw PII—masking phones to `<PHONE>` and hashing **both** message text and phone numbers with **keyed `HMAC-SHA256`**. Third, **Admin Moderation** enforces `HTTP 409` HMAC duplicate blocking, `/admin` CSRF-protected review, and verified-only phone alerts."
- **Tiếng Việt (Tương đương):**
  > "Giải pháp dựa trên 3 trụ cột cốt lõi. Thứ nhất, **Hybrid Engine v2.2** kết hợp chuẩn hóa chống lách luật, 4 cụm luật hành vi kèm Safe-Context Guard và ML v2 (`TF-IDF char_wb + LinearSVC @ 0,35`), trả về bằng chứng tên miền và thủ đoạn dễ hiểu. Thứ hai, **Privacy-by-Design** tuyệt đối không lưu dữ liệu cá nhân thô — che `<PHONE>` và băm **cả nội dung tin nhắn lẫn số điện thoại bằng keyed `HMAC-SHA256`**. Thứ ba, **Admin Moderation** chặn trùng `HTTP 409` theo HMAC, bảo vệ `/admin` bằng CSRF token và chỉ cảnh báo số điện thoại đã được duyệt."

---

### Slide 5 (⭐) — System Use Cases (`1:45 – 2:10` · 25s)

- **English (Expert Defense):**
  > "Before the live demo, Figure 3.1 maps our eight implemented use cases across **End User** and **Administrator**. The four gold-bordered ovals mark our exact end-to-end Live Demo scope: **Analyze Scam Message**, **Submit Anonymized Report**, **Review / Approve Reports**, and **Look Up Verified Phone**."
- **Tiếng Việt (Tương đương):**
  > "Trước phần demo, Hình 3.1 tổng hợp 8 ca sử dụng của **Người dùng cuối** và **Quản trị viên**. Bốn hình oval viền vàng là 4 luồng khép kín sẽ trình diễn trực tiếp: **Kiểm tra tin nhắn**, **Gửi báo cáo ẩn danh**, **Duyệt báo cáo**, và **Tra cứu SĐT đã xác minh**."

---

### Slide 6 (⭐) — Architecture C1: System Context (`2:10 – 2:30` · 20s)

- **English (Expert Defense):**
  > "At the C1 System Context level (Figure 3.2), Anti-Scam Assistant is documented honestly as a standalone **local HTTP prototype** on `http://127.0.0.1:5000` with zero outbound calls to external AI APIs. Public Internet deployment explicitly requires TLS/HTTPS termination via a reverse proxy in Future Work."
- **Tiếng Việt (Tương đương):**
  > "Ở mức C1 (Hình 3.2), hệ thống được thể hiện trung thực là **nguyên mẫu chạy cục bộ qua HTTP** tại `http://127.0.0.1:5000`, hoàn toàn không gọi API AI bên ngoài. Khi triển khai thực tế trên Internet, việc bọc lớp TLS/HTTPS qua reverse proxy nằm trong lộ trình Future Work."

---

### Slide 7 (⭐) — Architecture C2: Container Diagram (`2:30 – 2:55` · 25s)

- **English (Expert Defense):**
  > "Zooming into C2 (Figure 3.3), four flat containers separate concerns cleanly: the HTML/CSS/JS **Web Frontend** communicates over local `JSON / HTTP` with the **Python Flask Backend**, which enforces session auth, **CSRF verification**, and **keyed HMAC hashing**, invokes the **Hybrid Engine** in-process for sub-2 ms speed, and persists records to **PostgreSQL** via parameterized `psycopg2` SQL."
- **Tiếng Việt (Tương đương):**
  > "Ở mức C2 (Hình 3.3), 4 container phẳng tách biệt rõ trách nhiệm: **Web Frontend** (HTML/CSS/JS) gọi REST JSON qua HTTP tới **Backend Python/Flask**, nơi thực thi xác thực phiên, **kiểm tra CSRF** và **băm keyed HMAC**, gọi nội bộ **Hybrid Engine** để đạt độ trễ dưới 2 ms, và lưu trữ trong **PostgreSQL** bằng truy vấn tham số hóa `psycopg2`."

---

### Slide 8 (⭐) — Architecture C3: Hybrid Anti-Scam Engine (`2:55 – 3:35` · 40s — Technical Highlight)

- **English (Expert Defense):**
  > "Figure 3.4 zooms inside our core **Hybrid Anti-Scam Engine**. Raw text first passes through the **Anti-Evasion Text Normalizer**—applying Unicode NFC, stripping zero-width characters, merging split letters while preserving URL spans, applying token-level leetspeak recovery, and building an ASCII mirror. Next, **four specialized components run in parallel**: the **Domain Spoofing Detector** against an official Vietnamese whitelist; a negation-aware **Safe-Context Guard** shielding real bank OTPs; a 4-cluster **Behavioral Rule Scorer** across 6 scam classes; and our **Calibrated ML v2 Classifier** (`TF-IDF char_wb 2–5 + LinearSVC` with Platt sigmoid scaling at `0.35`). The **Decision Aggregator** fuses all signals into explainable JSON while the backend logs a keyed **`HMAC-SHA256`** check in **~1.7 ms on CPU**."
- **Tiếng Việt (Tương đương):**
  > "Hình 3.4 phóng to bên trong **Hybrid Anti-Scam Engine** — điểm nhấn kỹ thuật chính. Văn bản đi qua **Anti-Evasion Text Normalizer** (NFC, xóa ký tự zero-width, ghép ký tự tách nhưng bảo toàn URL, khôi phục leetspeak theo token, tạo bản sao ASCII). Kế tiếp **4 bộ phân tích chạy song song**: **Domain Spoofing Detector** đối chiếu whitelist Việt Nam; **Safe-Context Guard** hiểu phủ định bảo vệ tin OTP thật; **Behavioral Rule Scorer** 4 cụm hành vi cho 6 nhóm lừa đảo; và **Calibrated ML v2** (`TF-IDF char_wb 2–5 + LinearSVC` hiệu chuẩn Platt ở ngưỡng `0,35`). **Decision Aggregator** tổng hợp JSON giải thích trong khi backend ghi log ẩn danh bằng **`HMAC-SHA256`** ở tốc độ **~1,7 ms trên CPU**."

---

### Slide 9 — Live Demo Walkthrough (`3:35 – 5:35` · 2:00 Live Browser)

*(Switch to browser tabs `http://127.0.0.1:5000` and `http://127.0.0.1:5000/admin`; follow `docs/week13_submission/Final_Demo_Data_Guide.md`.)*

- **01 · Message Check (`0:40` · 3 Cases):**
  - **EN:** "First, a genuine bank OTP reminder (*'Khong chia se ma nay cho bat ky ai'*) triggers Safe-Context Guard → **SAFE (10/100)**. Second, a fake Police/VNeID message with bare domain `vneid-xacminh.xyz` → **DANGER (95/100)** with spoofed domain & tactics. Third, split-character evasion (`n g a n  h a n g`, `v_c_b`, `kh0a`, `O.T.P`, `vcb-xacthuc[.]top`) → cleanly caught as **DANGER (95/100)**."
  - **VI:** "Thứ nhất, tin OTP ngân hàng thật có câu nhắc không chia sẻ mã → Safe-Context Guard trả **SAFE (10/100)**. Thứ hai, tin giả Công an/VNeID có tên miền trần `vneid-xacminh.xyz` → **DANGER (95/100)** kèm tên miền giả & thủ đoạn. Thứ ba, tin lách luật (`n g a n h a n g`, `v_c_b`, `kh0a`, `O.T.P`, `vcb-xacthuc[.]top`) → vẫn bắt chuẩn **DANGER (95/100)**."
- **02 · Anonymized Report (`0:30`):**
  - **EN:** "In Report, submitting a VNPost scam with phone `0905 718 264` returns `HTTP 201`, masks the phone to `<PHONE>`, sets `pending`, and hashes the text via keyed `HMAC-SHA256`. Resubmitting immediately returns **`HTTP 409 Conflict`**."
  - **VI:** "Sang tab Báo cáo, gửi tin giả bưu điện có SĐT `0905 718 264` trả về `HTTP 201`, che `<PHONE>`, trạng thái `pending` và băm keyed `HMAC-SHA256`. Gửi trùng lần hai bị chặn ngay bằng **`HTTP 409 Conflict`**."
- **03 · Admin Moderation (`0:25`):**
  - **EN:** "At `/admin`, signing in with salted Werkzeug auth issues an `HttpOnly`/`SameSite=Lax` cookie plus a **256-bit `X-CSRF-Token`** automatically sent on every state-changing request; approving the pending BIDV report (`0974 815 293`) transitions it to `approved`."
  - **VI:** "Tại `/admin`, đăng nhập bằng mật khẩu băm muối Werkzeug cấp cookie `HttpOnly`/`SameSite=Lax` kèm **mã `X-CSRF-Token` 256-bit** gắn tự động vào mọi thao tác cập nhật; nhấn **Approve** duyệt báo cáo BIDV (`0974 815 293`)."
- **04 · Verified Lookup (`0:25`):**
  - **EN:** "Back in Phone Lookup, `0974 815 293`—which showed **0 alerts** while pending to prevent defamation—now immediately returns **1 verified Banking Scam warning** via keyed `HMAC-SHA256`."
  - **VI:** "Quay lại tab Tra cứu SĐT, số `0974 815 293` vốn hiện **0 cảnh báo** khi còn `pending` để chống vu khống, nay lập tức hiển thị **1 cảnh báo Lừa đảo ngân hàng đã xác minh** qua `HMAC-SHA256`."

---

### Slide 10 — Security & Privacy-by-Design (`5:35 – 6:00` · 25s)

- **English (Expert Defense):**
  > "Five verified OWASP layers harden our Python 3.14 Flask and PostgreSQL 16 stack. First, **keyed `HMAC-SHA256`** (RFC 2104) protects **both** `text_hash` (`TEXT_HMAC_SECRET`) and `phone_hmac` (`PHONE_HMAC_SECRET`) alongside `<PHONE>` masking, neutralizing offline dictionary attacks on short SMS texts. Second, because `SameSite=Lax` only partially mitigates CSRF, every mutating `/admin` route enforces a **Synchronizer `X-CSRF-Token`** checked via `hmac.compare_digest` (returning **`HTTP 403`** when missing or invalid). Third, parameterized `%s` SQL and `escapeHtml()` block SQLi/XSS; sliding-window IP rate limits (`429`) and HMAC duplicate checks (`409`) deter abuse; and secrets reside strictly in `.env` with `debug=False` and HTTP security headers. These practices were directly reinforced by completing three **AWS Academy Graduate** courses—*Cloud Security Foundations* (20h), *Cloud Foundations* (20h), and *Cloud Architecting* (60h, **100 hours total**, Appendix B)."
- **Tiếng Việt (Tương đương):**
  > "Năm lớp phòng thủ OWASP bảo vệ toàn diện hệ thống Flask và PostgreSQL. Thứ nhất, **keyed `HMAC-SHA256`** (RFC 2104) bảo vệ **cả `text_hash` (`TEXT_HMAC_SECRET`) lẫn `phone_hmac` (`PHONE_HMAC_SECRET`)** cùng che `<PHONE>`, loại bỏ rủi ro tấn công từ điển trên tin nhắn ngắn. Thứ hai, vì `SameSite=Lax` chỉ giảm thiểu một phần CSRF, mọi route `/admin` thay đổi dữ liệu đều bắt buộc **Synchronizer `X-CSRF-Token`** kiểm tra bằng `hmac.compare_digest` (trả **`HTTP 403`** nếu thiếu/sai). Thứ ba, SQL tham số hóa `%s` và `escapeHtml()` chống SQLi/XSS; giới hạn tốc độ theo IP (`429`) và chặn trùng HMAC (`409`) chống spam; khóa bí mật giữ trong `.env`, `debug=False` và HTTP Security Headers. Các nguyên lý này được củng cố qua 3 chứng chỉ **AWS Academy Graduate** (*Cloud Security Foundations* 20h, *Cloud Foundations* 20h & *Cloud Architecting* 60h — **tổng 100 giờ**, Phụ lục B)."

---

### Slide 11 — Experimental Results & Blind Holdout (`6:00 – 6:30` · 30s)

- **English (Expert Defense):**
  > "Automated testing achieved **24/24 PASS**—including **`TC-24`** confirming `HTTP 403` CSRF rejection—plus **6/6** anti-evasion unit tests. On iterative benchmarks (Table 3.5), Anti-Evasion v2.2 reached **97.1% F1** on `TEST_C` (`n=50`, `0 FP`, `1.62 ms`) and **92.9% F1** on `test_v2` (`n=384`, `1.75 ms`). Crucially, on the strictly untouched social-media blind holdout **`TEST_B` (`n=178`: 146 scam, 32 normal)**, we report exact **95% Wilson Score Confidence Intervals**: **Precision `99.19% [95.57%–99.86%]`** (`1 FP / 32 normal`), **Specificity `96.88% [84.26%–99.45%]`**, **Recall `84.25% [77.47%–89.27%]`**, **Accuracy `86.52% [80.72%–90.77%]`**, and **F1 `91.11%`** at `2.18 ms`. Publishing Wilson intervals makes the small 32-normal subgroup uncertainty completely transparent."
- **Tiếng Việt (Tương đương):**
  > "Kiểm thử tự động đạt **24/24 PASS** — bao gồm **`TC-24`** xác nhận chặn CSRF `HTTP 403` — cộng **6/6** kiểm thử chống lách luật. Trên các tập phát triển lặp (Bảng 3.5), v2.2 đạt **97,1% F1** trên `TEST_C` (`0 FP`, `1,62 ms`) và **92,9% F1** trên `test_v2` (`1,75 ms`). Trên tập kiểm thử mù hoàn toàn chưa từng chạm tới **`TEST_B` (`n=178`: 146 lừa đảo, 32 bình thường)**, em báo cáo đầy đủ **khoảng tin cậy Wilson 95%**: **Precision `99,19% [95,57%–99,86%]`** (`1 FP / 32 tin bình thường`), **Specificity `96,88% [84,26%–99,45%]`**, **Recall `84,25% [77,47%–89,27%]`**, **Accuracy `86,52% [80,72%–90,77%]`** và **F1 `91,11%`** trong `2,18 ms`, thể hiện minh bạch độ bất định thống kê khi cỡ mẫu bình thường là 32."

---

### Slide 12 — Honest Limitations → Prioritized Roadmap (`6:30 – 6:52` · 22s)

- **English (Expert Defense):**
  > "With keyed `HMAC-SHA256` text hashing and CSRF tokens already implemented, four concrete limitations guide our prioritized roadmap (Chapter 4.2–4.3): (1) `TEST_B`'s small 32-normal subgroup motivates expanding a larger blind corpus with Hard Negatives; (2) `84.3%` blind recall on link-free conversational scams motivates a fine-tuned **PhoBERT or local LLM 2nd-stage verifier**; (3) local HTTP and in-memory throttling transition to **Nginx HTTPS/TLS, HMAC key rotation, and Redis**; and (4) manual paste and `HTTP 501` stubs advance toward **Vietnamese screenshot OCR and sandboxed `/scan-url`, `/scan-file` workers**. We also note community-lookup cold start as a fifth operational constraint."
- **Tiếng Việt (Tương đương):**
  > "Sau khi đã hoàn thiện keyed `HMAC-SHA256` cho `text_hash` và CSRF token, 4 cặp hạn chế – lộ trình ưu tiên (Mục 4.2–4.3) gồm: (1) mở rộng tập đánh giá mù và Hard Negatives vượt xa cỡ mẫu 32 tin bình thường của `TEST_B`; (2) bổ sung tầng xác minh ngữ nghĩa bậc 2 bằng **PhoBERT hoặc LLM cục bộ** để nâng Recall (`84,3%`) với tin hội thoại không có link; (3) triển khai thực tế sau **Nginx HTTPS/TLS, xoay vòng khóa HMAC và Redis**; và (4) tích hợp **OCR ảnh chụp màn hình cùng worker cách ly cho `/scan-url`, `/scan-file`**. Ngoài ra, độ phủ ban đầu của tra cứu cộng đồng cũng phụ thuộc tốc độ báo cáo đã duyệt (cold start)."

---

### Slide 13 — Thank You & Q&A (`6:52 – 7:00` · 8s)

- **English (Expert Defense):**
  > "That concludes my presentation right on seven minutes. Thank you very much, Committee members and PhD. Nguyen Quang Trung, and I welcome your questions and technical feedback."
- **Tiếng Việt (Tương đương):**
  > "Phần trình bày của em xin kết thúc đúng 7 phút. Em chân thành cảm ơn quý thầy cô Hội đồng và TS. Nguyễn Quang Trung đã lắng nghe, em rất mong nhận được câu hỏi phản biện từ quý thầy cô."

---

### Slide 14 (Appendix Q&A Only) — PostgreSQL Database Schema (ERD)

*(Do NOT present during the 7-minute talk; press `14` + `Enter` if asked about PostgreSQL normalization, indexing, or privacy storage.)*

- **Key Facts (Figure 3.5):** 4 normalized tables in PostgreSQL `anti_scam`:
  1. `scam_categories` (`id`, unique `code`, `name_vi`) — 6 seeded Vietnamese scam classes.
  2. `checks` (`id`, keyed `HMAC-SHA256 text_hash CHAR(64)`, `risk_level`, `risk_score`, `predicted_category_id FK`, `latency_ms`, `created_at`) — zero raw message text stored.
  3. `reports` (`id`, keyed `HMAC-SHA256 text_hash CHAR(64)`, `<PHONE>`-masked `masked_text`, indexed keyed `HMAC-SHA256 phone_hmac CHAR(64)`, `category_id FK`, `status CHECK`, `created_at`, `reviewed_at`) — `HTTP 409` duplicate guard + mandatory admin moderation.
  4. `admins` (`id`, unique `email`, salted Werkzeug `password_hash`, `role`) — isolated moderator authentication.

---

## 3. Top 9 Hardest Committee Q&A Playbook (Bilingual Expert Defense)

| # | Hard Committee Question | Concise Expert English Answer (~20–30s) | Trọng tâm trả lời tiếng Việt |
| :-: | --- | --- | --- |
| **1** | **Why Hybrid (Rules + LinearSVC) instead of calling an LLM API or deploying PhoBERT directly—and how do you compare with prior Vietnamese SMS studies?** | Prior Vietnamese studies (Pham & Le-Hong 2016; Vu et al. 2023 LSTM/PhoBERT; Hoang et al. 2024 Federated PhoBERT) showed strong offline classification but require heavier compute and omit bare-domain whitelists and tactic XAI. Our hybrid satisfies three engineering constraints: **(1) Privacy** (zero off-premise API transmission), **(2) Sub-3 ms CPU latency** (`1.62–2.18 ms`, `< 15 MB` model v2), and **(3) Determinism & XAI** (instant zero-day domain/rule blocking + plain-Vietnamese tactics). Fine-tuned PhoBERT/local LLM is scoped as a **2nd-stage semantic verifier** for link-free conversational scams. | Các nghiên cứu trước (Pham & Le-Hong 2016; Vu et al. 2023; Hoang et al. 2024) thiên về mô hình phân loại ngoại tuyến, chưa có whitelist tên miền VN và XAI. Mô hình lai của em giải quyết 3 ràng buộc: **(1) Quyền riêng tư cục bộ**, **(2) Tốc độ `1,62–2,18 ms` trên CPU**, và **(3) Tất định + giải thích rõ ràng**; đồng thời định vị PhoBERT/LLM cục bộ làm **tầng kiểm tra bậc 2**. |
| **2** | **How do Anti-Evasion v2.2 and Safe-Context Guard defeat `O.T.P`, `kh0a`, and `vneid-xacminh[.]xyz` without false alarms on real bank OTPs?** | `scripts/text_normalize.py` enforces strict order: NFC → zero-width strip → **URL span protection** → collapsing split tokens (`O.T.P`, `v_c_b`, `n g a n  h a n g`) → leetspeak recovery **only on alpha-bearing tokens** (leaving numeric amounts/OTPs intact) → ASCII mirror. `Safe-Context Guard` uses a 22-char negation lookbehind (`"khong "`, `"tuyet doi khong "`) and activates **only** when zero suspicious domains and zero coercive demands exist—automatically disarming if an attacker appends a fake link. This cut `test_v2` FP from `107` to `10` (`0 FP` on `TEST_C`, `1 FP / 32` on `TEST_B`). | Pipeline chuẩn hóa theo thứ tự chặt: NFC → xóa zero-width → **bảo vệ URL** → ghép ký tự tách → giải leetspeak **chỉ trên token có chữ cái** → tạo bản ASCII. `Safe-Context Guard` kiểm tra tiền tố phủ định 22 ký tự và **chỉ kích hoạt** khi không có link lạ hay yêu cầu đòi OTP/chuyển tiền; kẻ gian chèn link giả là guard tự tắt. Nhờ đó `test_v2` giảm FP từ `107` xuống `10`, `TEST_C` `0 FP`, `TEST_B` chỉ `1 FP / 32`. |
| **3** | **Why is `TEST_B` recall (`84.25%`) lower than `test_v2` (`95.15%`), and why report Wilson 95% CIs?** | `TEST_C` (`n=50`) and `test_v2` (`n=384`) were iterative development splits, so we evaluated frozen v2.2 on strictly untouched social-media blind holdout **`TEST_B` (`n=178`: 146 scam, 32 normal)**. Because `TEST_B` has only **32 normal samples** (`1 FP`), raw point percentages can hide uncertainty; Wilson 95% CIs transparently bound **Precision `99.19% [95.57%–99.86%]`**, **Specificity `96.88% [84.26%–99.45%]`**, **Recall `84.25% [77.47%–89.27%]`**, and **Accuracy `86.52% [80.72%–90.77%]`**. The 23 FN expose link-free conversational persuasion scripts, motivating Roadmap #1 & #2. | `TEST_C` và `test_v2` là tập phát triển lặp, nên em đóng băng v2.2 đo trên tập mù **`TEST_B` (`n=178`)**. Vì `TEST_B` chỉ có **32 tin bình thường** (`1 FP`), báo cáo đầy đủ **Wilson 95% CI** giúp minh bạch độ bất định (Specificity `96,88% [84,26%–99,45%]`, Precision `99,19% [95,57%–99,86%]`, Recall `84,25% [77,47%–89,27%]`). 23 FN là tin hội thoại không có link — cơ sở trực tiếp cho Roadmap #1 và #2. |
| **4** | **How does keyed `HMAC-SHA256` protect both `text_hash` and `phone_hmac` against offline dictionary attacks?** | Both 10-digit Vietnamese phone numbers (`< 10^9` space) and short templated SMS messages have low entropy, making plain keyless hashing reversible if a DB dump leaks. Following **RFC 2104**, `db/db.py` computes **keyed `HMAC-SHA256`** for **both** `checks.text_hash`/`reports.text_hash` (`hash_text_hmac` using `TEXT_HMAC_SECRET`) and `reports.phone_hmac` (`hash_phone_hmac` using `PHONE_HMAC_SECRET`), with zero hardcoded secrets and exact `CHAR(64)` schema compatibility—preserving `HTTP 409` duplicate blocking and verified lookup without storing raw PII (`TC-06` & `TC-13`). | Cả SĐT 10 số lẫn tin nhắn mẫu ngắn đều có entropy thấp nên dễ bị dò từ điển offline nếu dùng hash không khóa. Theo **RFC 2104**, `db/db.py` áp dụng **keyed `HMAC-SHA256`** cho **cả `text_hash` (`TEXT_HMAC_SECRET`) lẫn `phone_hmac` (`PHONE_HMAC_SECRET`)**, giữ nguyên chuẩn `CHAR(64)`, không hardcode bí mật, vừa chặn trùng `HTTP 409` vừa tra cứu SĐT chính xác (`TC-06`, `TC-13`). |
| **5** | **You already set `SameSite=Lax` on admin session cookies—why add `X-CSRF-Token` (`HTTP 403`)?** | Per the **OWASP CSRF Prevention Cheat Sheet**, `SameSite=Lax` alone provides only partial defense-in-depth (vulnerable to same-site subdomain scenarios or legacy browser quirks). Therefore, `POST /admin/login` generates a 256-bit `session["csrf_token"] = secrets.token_urlsafe(32)` (exposed via login JSON, `GET /api/admin/csrf`, and `<meta name="csrf-token">`), and every state-changing admin route (`review`, `categories POST/PUT`, authenticated `logout`) validates `X-CSRF-Token` in constant time via `hmac.compare_digest`, returning **`HTTP 403 Forbidden`** when missing or mismatched (verified by **`TC-24`**). | Theo **OWASP CSRF Cheat Sheet**, chỉ dùng `SameSite=Lax` mới giảm thiểu một phần rủi ro (vẫn hở ở kịch bản cùng site/subdomain hoặc trình duyệt cũ). Do đó khi đăng nhập `/admin`, máy chủ cấp token 256-bit và bắt buộc kiểm tra header `X-CSRF-Token` bằng `hmac.compare_digest` trên mọi route quản trị thay đổi dữ liệu, trả **`HTTP 403`** nếu thiếu/sai (đã kiểm thử tự động ở **`TC-24`**). |
| **6** | **Your C1 & C2 diagrams show `[HTTP]` on `127.0.0.1:5000`—isn't plain HTTP insecure in production?** | **Correct—HTTPS/TLS is mandatory for any public deployment.** We intentionally matched C1 and C2 to the **actual local loopback prototype** (`http://127.0.0.1:5000`) rather than overclaiming HTTPS we did not deploy. In production (Roadmap #3), Flask runs behind **Nginx TLS/HTTPS + Gunicorn** with `SESSION_COOKIE_SECURE = True`, HMAC key rotation, and **Redis** shared rate limiting replacing the single-process in-memory limiter. | **Đúng — ra Internet bắt buộc dùng HTTPS/TLS.** Sơ đồ C1/C2 phản ánh trung thực nguyên mẫu chạy nội bộ `127.0.0.1:5000`. Khi triển khai sản xuất (Roadmap #3), hệ thống chạy sau **Nginx HTTPS/TLS + Gunicorn**, bật `SESSION_COOKIE_SECURE = True`, hỗ trợ xoay vòng khóa HMAC và chuyển rate limiter sang **Redis**. |
| **7** | **How do you prevent fake report spam from defaming innocent phone numbers, and how do you handle lookup cold start?** | Three anti-abuse layers protect accuracy: **(1) Mandatory Moderation** (`reports` default to `pending`; `/lookup-phone` queries strictly `status = 'approved'`, verified in `TC-08`/`TC-11`); **(2) Keyed HMAC Duplicate Guard** (`HTTP 409`, `TC-13`); and **(3) Per-IP Sliding-Window Rate Limit** (`10 req/min` on `/report` → `HTTP 429`, `TC-15`). We candidly document **Cold Start** in Section 4.2: early lookup coverage grows incrementally as moderated reports accumulate, while Feature #1 protects users immediately on any message text. | Ba lớp bảo vệ chống vu khống: **(1) Kiểm duyệt bắt buộc** (chỉ đếm `approved`, `TC-08`/`TC-11`); **(2) Chặn trùng keyed HMAC** (`HTTP 409`, `TC-13`); **(3) Rate limit `10 req/phút/IP`** (`HTTP 429`, `TC-15`). Hạn chế **Cold Start** được thừa nhận thẳng thắn ở Mục 4.2: độ phủ tra cứu tăng dần theo báo cáo được duyệt, còn Tính năng #1 bảo vệ tức thì trên mọi tin nhắn. |
| **8** | **Why keep `/scan-url` and `/scan-file` returning `HTTP 501`, and how does the VND 58.385M tutoring case study connect to your design?** | Returning `HTTP 501 Not Implemented` (`TC-16`) follows **fail-closed engineering**: never return a misleading `SAFE` verdict on unbuilt scanners; real URL/APK inspection requires sandboxed workers against SSRF and malware execution (Roadmap #4). The **VND 58.385M** student tutoring-loan case study (Section 2.1.2) demonstrates why static single-keyword rules fail—scammers pivot from Job Scam into Banking OTP/credit-loan coercion—validating our **4-cluster behavioral fusion** and plain-Vietnamese tactic advice. | Trả tường minh **`HTTP 501`** (`TC-16`) tuân thủ nguyên tắc **fail-closed**, không báo `SAFE` giả mạo khi chưa có worker cách ly chống SSRF/mã độc. Còn tình huống sinh viên gia sư vay tín dụng **58,385 triệu đồng** (Mục 2.1.2) cho thấy lừa đảo chuyển pha từ Job Scam sang Banking/OTP — chứng minh sự cần thiết của **phân tích 4 cụm hành vi** và lời khuyên tâm lý rõ ràng. |
| **9** | **How did your AWS Academy certificates (Appendix B) contribute to this local prototype?** | Completing **AWS Academy Cloud Security Foundations** (20 hrs), **Cloud Foundations** (20 hrs), and **Cloud Architecting** (60 hrs — **100 hrs total**) directly shaped three architectural decisions documented in the report: **(1) Data Protection at Rest** (zero plaintext PII, RFC 2104 keyed HMAC-SHA256 with `.env` secret isolation), **(2) Least-Privilege Access Control** (isolated CLI-provisioned `/admin` accounts, salted password hashes, `HttpOnly/Lax` + `X-CSRF-Token`), and **(3) Production Cloud Blueprint** (decoupled C2 containers ready for reverse-proxy TLS termination, KMS key rotation, and stateless Redis scaling in Section 4.3). | Ba chứng chỉ **AWS Academy Cloud Security Foundations** (20 giờ), **Cloud Foundations** (20 giờ) và **Cloud Architecting** (60 giờ — **tổng 100 giờ**) định hướng trực tiếp 3 quyết định kiến trúc: **(1) Bảo vệ dữ liệu lưu trữ** (không lưu PII thô, keyed `HMAC-SHA256`, tách khóa `.env`), **(2) Kiểm soát truy cập đặc quyền tối thiểu** (tách tài khoản `/admin`, băm muối, `HttpOnly` + `X-CSRF-Token`), và **(3) Bản thiết kế mở rộng đám mây** (kiến trúc C2 tách tầng sẵn sàng gắn TLS reverse proxy, xoay vòng khóa và Redis). |
