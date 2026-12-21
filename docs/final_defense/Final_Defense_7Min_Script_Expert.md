# Final Defense Expert Speaking Script & Q&A Playbook (7 Minutes — CMP436)

- **Project:** Anti-Scam Assistant — A Hybrid Vietnamese Scam Message Detection, Anonymized Reporting, and Verified Phone Lookup System
- **Student:** Le Truong Khoi — Student ID `2380614604` (Class `23DTHQA3`)
- **Supervisor:** **Dr. Nguyen Quang Trung** — Faculty of Information Technology, HUTECH
- **Final Report Reference:** `CMP436_LeTruongKhoi_NguyenQuangTrung.pdf` (52 pages, December 2026)
- **Slide Deck:** `docs/final_defense/AntiScam_Final_Defense_LeTruongKhoi.pptx` *(Backup PDF: `AntiScam_Final_Defense_LeTruongKhoi.pdf`)* — 14 Main Slides + Slide 15 Appendix Q&A (PostgreSQL ERD)

---

## 1. Exact 7:00 Time Budget (HUTECH Defense Handbook — Part B & C)

| Block | Time Window | Duration | Slides | Engineering Focus |
| --- | :---: | :---: | :---: | --- |
| **1. Opening, NCA 2024 Context & Gap** | `0:00 – 1:30` | `1:30` | Slides 1 – 4 | Quantified problem (NCA 2024), evasion risk, Table 2.1 gap |
| **2. Three Pillars & Use Cases** | `1:30 – 2:25` | `0:55` | Slides 5 – 6 | Hybrid + Privacy + Moderation pillars; 4 gold live-demo flows |
| **3. C4 Architecture (C1 → C2 → C3)** | `2:25 – 3:45` | `1:20` | Slides 7 – 9 | Local HTTP honesty (`127.0.0.1:5000`) & C3 Rule+ML fusion |
| **4. Live Demo (5 Scenarios / 4 Flows)** | `3:45 – 5:45` | `2:00` | Slide 10 (Browser) | Safe OTP, VNeID spoof, split evasion, `<PHONE>` + 409, `/admin` + lookup |
| **5. Security, Blind Holdout & Roadmap** | `5:45 – 7:00` | `1:15` | Slides 11 – 14 | 5 OWASP layers, `TEST_B` blind holdout, honest crypto trade-offs, 5 steps |
| **On-Demand Appendix** | *Q&A only* | — | Slide 15 | PostgreSQL 4-table ERD (`scam_categories`, `checks`, `reports`, `admins`) |

---

## 2. Slide-by-Slide Bilingual Expert Script (`0:00 → 7:00`)

> **Delivery Guidance:** Maintain a calm, evidence-driven engineering tone (~135–145 words/min in English). Lead with **trade-offs and verified measurements** (why Rule + ML, why blind holdout `TEST_B` matters, why unkeyed `SHA-256` vs keyed `HMAC-SHA256` is documented honestly). Never read bullet text verbatim; narrate the engineering decision behind each slide.

---

### Slide 1 — Title Slide (`0:00 – 0:15` · 15s)

- **English (Expert Defense):**
  > "Good morning, Committee members and Dr. Nguyen Quang Trung. I am Le Truong Khoi from Class 23DTHQA3. Today I present **Anti-Scam Assistant**—a standalone Vietnamese scam detection, anonymized reporting, and moderated phone lookup prototype engineered with explainable hybrid NLP and strict privacy-by-design."
- **Tiếng Việt (Tương đương):**
  > "Kính chào quý thầy cô trong Hội đồng và thầy hướng dẫn TS. Nguyễn Quang Trung. Em là Lê Trường Khôi, lớp 23DTHQA3. Hôm nay em xin trình bày đồ án chuyên ngành **Anti-Scam Assistant** — hệ thống web chạy cục bộ phát hiện tin nhắn lừa đảo tiếng Việt theo kiến trúc lai có giải thích, hỗ trợ báo cáo ẩn danh và tra cứu số điện thoại đã kiểm duyệt theo nguyên tắc bảo mật từ thiết kế."

---

### Slide 2 — Problem Statement & Value Proposition (`0:15 – 0:45` · 30s)

- **English (Expert Defense):**
  > "Vietnam's 2024 NCA survey quantified **VND 18,900 billion**—around **USD 744 million**—in online scam losses, hitting **1 in 220** smartphone users. Over **62%** faced bank or police impersonation, yet only **45.69%** formally reported. Technically, attackers bypass basic filters using accentless Vietnamese, split tokens like `O.T.P` or `v_c_b`, leetspeak `kh0a`, and defanged domains like `vneid-xacminh[.]xyz`—while genuine bank OTPs share the same vocabulary and trigger false alarms. Our value proposition delivers **real-time Vietnamese scam detection and moderated phone lookup with explainable warnings and strict privacy-by-design.**"
- **Tiếng Việt (Tương đương):**
  > "Theo khảo sát năm 2024 của Hiệp hội An ninh mạng Quốc gia (NCA), lừa đảo trực tuyến tại Việt Nam gây thiệt hại ước tính **18.900 tỷ đồng (~744 triệu USD)**, cứ **220 người dùng smartphone có 1 nạn nhân**; **62,08%** gặp kịch bản giả mạo ngân hàng hoặc cơ quan chức năng nhưng chỉ **45,69%** trình báo chính thức. Về kỹ thuật, kẻ gian né bộ lọc bằng tiếng Việt không dấu, tách ký tự (`O.T.P`, `v_c_b`), leetspeak (`kh0a`) và tên miền trần/ngắt dấu (`vneid-xacminh[.]xyz`), trong khi tin nhắn OTP thật lại dùng chung từ khóa dễ gây báo động giả. Giá trị cốt lõi của dự án là **phát hiện lừa đảo tiếng Việt thời gian thực và tra cứu số điện thoại có kiểm duyệt, đi kèm giải thích rõ ràng và bảo vệ quyền riêng tư từ thiết kế.**"

---

### Slide 3 — Target Users & Core Pain Points (`0:45 – 1:05` · 20s)

- **English (Expert Defense):**
  > "Our target users are everyday Vietnamese citizens confronting suspicious SMS, Zalo, and Messenger texts. They face three concrete risks: spotting disguised social engineering under urgent panic, leaking private banking content when pasting into third-party cloud tools, and trusting unmoderated crowdsourced phone lists that risk false defamation."
- **Tiếng Việt (Tương đương):**
  > "Đối tượng sử dụng là người dân Việt Nam hàng ngày nhận tin nhắn đáng ngờ qua SMS, Zalo và Messenger. Họ đối mặt ba nỗi đau chính: khó nhận diện kịch bản giả mạo tinh vi dưới áp lực khẩn cấp; lo ngại lộ dữ liệu cá nhân khi dán tin nhắn ngân hàng lên công cụ đám mây bên thứ ba; và rủi ro vu khống sai từ các danh sách đen cộng đồng không qua kiểm duyệt."

---

### Slide 4 — Existing Solutions & Research Gap (`1:05 – 1:30` · 25s)

- **English (Expert Defense):**
  > "Comparing existing solutions in Table 2.1 reveals a clear gap. Zalo and Facebook Messenger stay ecosystem-locked with brief warning banners and cannot inspect SMS. ChongLuaDao and Truecaller focus on malicious URLs or caller IDs rather than obfuscated Vietnamese free text. Meanwhile, external cloud AI APIs transmit raw PII off-premise. Anti-Scam Assistant bridges this gap with a channel-agnostic, local privacy-first design."
- **Tiếng Việt (Tương đương):**
  > "Đối chiếu các giải pháp hiện có ở Bảng 2.1 cho thấy một khoảng trống rõ rệt. Zalo và Messenger chỉ bảo vệ khép kín trong ứng dụng với cảnh báo ngắn gọn, không kiểm tra được SMS. ChongLuaDao và Truecaller mạnh về URL hoặc định danh cuộc gọi nhưng thiếu NLP tiếng Việt chống lách từ khóa. Còn các API AI đám mây lại buộc gửi văn bản nhạy cảm ra ngoài. Anti-Scam Assistant lấp đầy đúng khoảng trống này bằng giải pháp độc lập kênh và chạy cục bộ."

---

### Slide 5 — Proposed Solution: Three Engineering Pillars (`1:30 – 2:00` · 30s)

- **English (Expert Defense):**
  > "Our architecture rests on three pillars. First, **Hybrid Anti-Evasion v2.2** fuses deobfuscation, spoofed-domain detection, four behavioral rule clusters, and `TF-IDF char_wb (2–5)` with `Calibrated LinearSVC` at threshold `0.35`, producing plain-Vietnamese XAI warnings. Second, **Privacy-by-Design** runs locally on `127.0.0.1:5000` with `SHA-256` text digests, automatic `<PHONE>` masking, and keyed `HMAC-SHA256` phone lookup. Third, mandatory `/admin` moderation with `HTTP 409` duplicate blocking ensures only verified reports raise community alerts."
- **Tiếng Việt (Tương đương):**
  > "Giải pháp đứng trên ba trụ cột kỹ thuật. Thứ nhất, **động cơ lai Anti-Evasion v2.2** kết hợp khử nhiễu, dò tên miền giả mạo, 4 cụm luật hành vi và mô hình `TF-IDF char_wb (2–5)` + `Calibrated LinearSVC` ở ngưỡng `0.35`, trả về giải thích dễ hiểu cho người dùng. Thứ hai, **Privacy-by-Design** chạy cục bộ tại `127.0.0.1:5000`, dùng băm `SHA-256`, che số điện thoại `<PHONE>` và chỉ mục `HMAC-SHA256` có khóa bí mật. Thứ ba, quy trình kiểm duyệt bắt buộc tại `/admin` cùng cơ chế chặn trùng lặp `HTTP 409`."

---

### Slide 6 (⭐) — System Use Cases (`2:00 – 2:25` · 25s)

- **English (Expert Defense):**
  > "Before the live demo, Figure 3.1 maps our eight use cases across two actors: **End User** and **Administrator**. The four gold-bordered ovals represent the exact end-to-end scope I will demonstrate live: **Analyze Scam Message**, **Submit Anonymized Report**, **Review / Approve Reports**, and **Look Up Verified Phone**."
- **Tiếng Việt (Tương đương):**
  > "Trước phần demo trực tiếp, Hình 3.1 mô tả 8 ca sử dụng của hai tác nhân **Người dùng cuối** và **Quản trị viên**. Bốn hình oval viền vàng chính là phạm vi trình diễn trực tiếp khép kín ngay sau phần kiến trúc: **Phân tích tin nhắn**, **Gửi báo cáo ẩn danh**, **Duyệt báo cáo**, và **Tra cứu số điện thoại đã xác minh**."

---

### Slide 7 (⭐) — Architecture C1: System Context (Local HTTP) (`2:25 – 2:45` · 20s)

- **English (Expert Defense):**
  > "At the C1 System Context level—matching Figure 3.2—Anti-Scam Assistant is documented transparently as a standalone **local HTTP prototype** on `127.0.0.1:5000` with zero outbound calls to third-party AI APIs. Both actors connect over local HTTP during evaluation, while public production deployment explicitly requires TLS/HTTPS termination behind a reverse proxy."
- **Tiếng Việt (Tương đương):**
  > "Ở mức ngữ cảnh hệ thống C1 (Hình 3.2), dự án được mô tả trung thực đúng hiện trạng triển khai là **nguyên mẫu web chạy cục bộ qua HTTP** tại `127.0.0.1:5000`, hoàn toàn không gọi API AI bên ngoài. Việc bọc lớp mã hóa TLS/HTTPS qua reverse proxy khi đưa ra Internet được đặt rõ trong lộ trình nâng cấp sản phẩm."

---

### Slide 8 (⭐) — Architecture C2: Container Diagram (Local HTTP) (`2:45 – 3:10` · 25s)

- **English (Expert Defense):**
  > "Zooming into C2 (Figure 3.3), the system decomposes into four clean containers: an HTML/CSS/JS **Web Frontend** calling REST APIs via `JSON / HTTP` on the **Python Flask Backend**, which invokes the **Hybrid Anti-Scam Engine** in-process via direct Python calls to keep latency under 2 milliseconds, and persists anonymized records in **PostgreSQL** via parameterized `psycopg2` queries."
- **Tiếng Việt (Tương đương):**
  > "Phóng to sang mức C2 (Hình 3.3), hệ thống gồm 4 container phẳng: **Web Frontend** (HTML/CSS/JS) gọi REST API qua `JSON / HTTP` tới **Backend Python/Flask** (`127.0.0.1:5000`). Backend gọi trực tiếp nội bộ **Hybrid Anti-Scam Engine** qua Python để đạt độ trễ dưới 2 mili-giây, đồng thời lưu dữ liệu ẩn danh vào **PostgreSQL** qua truy vấn tham số hóa `psycopg2`."

---

### Slide 9 (⭐) — Architecture C3: Hybrid Anti-Scam Engine (`3:10 – 3:45` · 35s — Technical Highlight)

- **English (Expert Defense):**
  > "Figure 3.4 zooms inside the **Hybrid Anti-Scam Engine**—the core technical contribution of this work. Raw input first passes through our **Anti-Evasion Text Normalizer**, which applies Unicode NFC, strips zero-width characters, merges split letters while preserving URL spans, and builds an accent-stripped ASCII mirror. Next, **four specialized components run in parallel**: the **Domain Spoofing Detector** checking bare/defanged domains against an official Vietnamese whitelist; a negation-aware **Safe-Context Guard** shielding real bank OTPs; a 4-cluster **Behavioral Rule Scorer** across 6 scam classes; and our **Calibrated ML v2 Classifier** (`TF-IDF char_wb 2–5 + LinearSVC`) at threshold `0.35`. Finally, the **Hybrid Decision Aggregator** fuses all signals into one explainable JSON verdict—combining deterministic control on zero-day templates with ML generalization at **~1.7 ms on CPU**."
- **Tiếng Việt (Tương đương):**
  > "Hình 3.4 phóng to bên trong **Hybrid Anti-Scam Engine** — điểm nhấn kỹ thuật trọng tâm của đồ án. Văn bản thô đi qua **Anti-Evasion Text Normalizer** để chuẩn hóa NFC, xóa ký tự ẩn zero-width, ghép ký tự bị tách mà vẫn bảo toàn URL, và tạo bản sao ASCII không dấu. Tiếp đó, **4 bộ phân tích chạy song song**: **Domain Spoofing Detector** đối chiếu tên miền trần/ngắt dấu với whitelist Việt Nam; **Safe-Context Guard** nhận diện phủ định để bảo vệ tin nhắn OTP thật; **Behavioral Rule Scorer** chấm điểm 4 cụm hành vi cho 6 nhóm lừa đảo; và **Calibrated ML v2 Classifier** tại ngưỡng `0.35`. Cuối cùng, **Hybrid Decision Aggregator** tổng hợp thành kết quả JSON có giải thích — vừa giữ độ chính xác tất định trước mẫu mới, vừa tổng quát hóa câu diễn đạt khác trong khoảng **1,7 ms trên CPU**."

---

### Slide 10 — Live Demo Walkthrough (`3:45 – 5:45` · 2:00 Live Browser)

*(Switch to browser tabs `http://127.0.0.1:5000` and `http://127.0.0.1:5000/admin`; follow `docs/week13_submission/Final_Demo_Data_Guide.md`.)*

- **Step 1 — Analyze Message (`0:40` · 3 Cases):**
  - **EN:** "First, I paste a genuine bank OTP warning *'Khong chia se ma nay cho bat ky ai'*. Our Safe-Context Guard prevents false alarms and returns **SAFE (10/100)**. Second, I paste a fake Police/VNeID message containing bare domain `vneid-xacminh.xyz`—flagged **DANGER (95/100)** with spoofed-domain evidence and manipulation tactics. Third, I paste a heavily obfuscated banking scam (`n g a n  h a n g`, `v_c_b`, `kh0a`, `O.T.P`, `vcb-xacthuc[.]top`)—normalized and caught cleanly as **DANGER (95/100)**."
  - **VI:** "Đầu tiên, em thử tin nhắn OTP ngân hàng thật có câu nhắc không chia sẻ mã — Safe-Context Guard bảo vệ an toàn, trả về **SAFE (10/100)**. Thứ hai, tin nhắn giả Công an/VNeID kèm tên miền trần `vneid-xacminh.xyz` bị cảnh báo **DANGER (95/100)** kèm bằng chứng tên miền giả và thủ đoạn tâm lý. Thứ ba, tin nhắn lách bộ lọc (`n g a n h a n g`, `v_c_b`, `kh0a`, `O.T.P`, `vcb-xacthuc[.]top`) vẫn bị chuẩn hóa và bắt chính xác **DANGER (95/100)**."
- **Step 2 — Submit Anonymized Report (`0:30`):**
  - **EN:** "In the Report tab, I submit a realistic VNPost delivery scam containing phone `0905 718 264`. The API returns `HTTP 201` with `status = pending` and automatically masks the phone to `<PHONE>`. Submitting the exact same text again is immediately rejected with **`HTTP 409 Conflict`**."
  - **VI:** "Sang tab Báo cáo, em gửi tin nhắn giả mạo bưu điện chứa số `0905 718 264`. Hệ thống trả về `HTTP 201`, trạng thái `pending` và tự động che số thành `<PHONE>`. Gửi lại y hệt lần hai sẽ bị chặn ngay bằng **`HTTP 409 Conflict`**."
- **Step 3 — Admin Moderation (`/admin`, `0:25`):**
  - **EN:** "Switching to `/admin` with salted Werkzeug authentication and an `HttpOnly` session cookie, the administrator inspects live KPI counters, filters Pending reports, and clicks **Approve** on the pending BIDV scam report (`0974 815 293`)."
  - **VI:** "Chuyển sang cổng `/admin` đăng nhập bằng mật khẩu băm có muối và cookie `HttpOnly`, quản trị viên xem thống kê trực tiếp, lọc báo cáo chờ duyệt và nhấn **Approve** cho báo cáo giả mạo BIDV (`0974 815 293`)."
- **Step 4 — Verified Phone Lookup (`0:25`):**
  - **EN:** "Finally, in Phone Lookup, `0974 815 293`—which returned **0 approved reports** while pending to prevent false defamation—now immediately returns **1 verified Banking Scam alert** matched securely via keyed **`HMAC-SHA256`**."
  - **VI:** "Cuối cùng tại tab Tra cứu số điện thoại, số `0974 815 293` vốn trả về **0 báo cáo** khi còn `pending` để chống vu khống, nay lập tức hiển thị **1 cảnh báo Lừa đảo ngân hàng đã xác minh**, đối khớp an toàn qua **`HMAC-SHA256`**."

---

### Slide 11 — Technology Stack & OWASP Security Hardening (`5:45 – 6:10` · 25s)

- **English (Expert Defense):**
  > "Our stack runs Python 3.14 Flask (`127.0.0.1:5000`, `debug=False`), Scikit-learn 1.8, PostgreSQL 16 with 100% parameterized `psycopg2` queries, and `escapeHtml()` XSS defense on the frontend. Five verified OWASP layers harden the runtime: salted Werkzeug admin auth with `HttpOnly`/`SameSite=Lax` cookies, `<PHONE>` masking with keyed `HMAC-SHA256`, per-IP sliding-window rate limits (`30/min` and `10/min` returning `HTTP 429`), security headers (`nosniff`, `DENY`), and explicit **`HTTP 501`** signaling on unimplemented URL/file endpoints."
- **Tiếng Việt (Tương đương):**
  > "Hệ thống sử dụng Python 3.14 Flask (`127.0.0.1:5000`, `debug=False`), Scikit-learn 1.8, PostgreSQL 16 với toàn bộ truy vấn tham số hóa `%s`, và `escapeHtml()` chống XSS ở giao diện. Năm lớp phòng thủ OWASP đã được kiểm chứng thực thi: xác thực quản trị băm muối Werkzeug cùng cookie `HttpOnly`/`SameSite=Lax`, ẩn danh `<PHONE>` + `HMAC-SHA256`, giới hạn tốc độ theo IP (`30/phút` và `10/phút` trả về `HTTP 429`), HTTP Security Headers (`nosniff`, `DENY`), và trả về tường minh **`HTTP 501`** cho hai endpoint chưa triển khai."

---

### Slide 12 — Experimental Results, Blind Holdout & Honest Limitations (`6:10 – 6:40` · 30s)

- **English (Expert Defense):**
  > "Verification achieved **23/23 passing automated system tests** plus **6/6 anti-evasion unit tests**. On iterative benchmarks (Table 3.5), Anti-Evasion v2.2 reached **97.06% F1** on `TEST_C` (`0 FP`, `1.62 ms`) and **92.89% F1** on `test_v2` (`10 FP / 5 FN`, `1.75 ms`). Crucially, to audit against iterative refinement bias and data leakage, we froze v2.2 and ran it on a strictly untouched social-media blind holdout, **`TEST_B` (`n = 178`)**: it maintained **99.19% Precision** (only **1 FP out of 32 normal** messages) and **91.11% F1** at `2.18 ms`. Candidly, four engineering limitations remain: unkeyed `SHA-256` dictionary risk on short `text_hash` values, local HTTP deployment, recall dropping to **84.25%** on link-free conversational scams, and no OCR yet with `HTTP 501` on URL/file scanning."
- **Tiếng Việt (Tương đương):**
  > "Hệ thống vượt qua **23/23 ca kiểm thử tự động** cùng **6/6 kiểm thử chống né bộ lọc**. Trên các tập phát triển lặp (Bảng 3.5), Anti-Evasion v2.2 đạt **97,06% F1** trên `TEST_C` (`0 FP`, `1,62 ms`) và **92,89% F1** trên `test_v2` (`10 FP / 5 FN`, `1,75 ms`). Quan trọng nhất, để chống thiên lệch tinh chỉnh lặp và rò rỉ dữ liệu, em đóng băng phiên bản v2.2 và đo trên tập **blind holdout hoàn toàn chưa từng chạm tới `TEST_B` (`n = 178`)**: hệ thống giữ vững **Precision 99,19%** (chỉ **1 FP trên 32 tin bình thường**) và **F1 91,11%** với độ trễ `2,18 ms`. Nhìn nhận thẳng thắn bốn hạn chế kỹ thuật: rủi ro tấn công từ điển trên `SHA-256` không khóa đối với tin nhắn ngắn, triển khai cục bộ HTTP, Recall giảm còn **84,25%** ở kịch bản hội thoại không chứa link, và chưa hỗ trợ OCR cũng như trả `HTTP 501` ở quét URL/tệp."

---

### Slide 13 — Prioritized Future Work (`6:40 – 6:52` · 12s)

- **English (Expert Defense):**
  > "Matching Section 4.3, five prioritized upgrades prepare this prototype for production: (1) migrating `text_hash` to keyed `HMAC-SHA256`, (2) expanding blind corpora and Hard Negatives, (3) adding a fine-tuned PhoBERT or local LLM second-stage semantic verifier, (4) hardening behind Nginx HTTPS/TLS with CSRF protection and Redis rate limiting, and (5) integrating Vietnamese OCR plus sandboxed `/scan-url` and `/scan-file` workers."
- **Tiếng Việt (Tương đương):**
  > "Khớp Mục 4.3 trong báo cáo, năm bước nâng cấp ưu tiên gồm: (1) chuyển `text_hash` sang `HMAC-SHA256` có khóa bí mật, (2) mở rộng tập đánh giá mù và mẫu Hard Negatives, (3) bổ sung tầng xác minh ngữ nghĩa bậc hai dùng PhoBERT tinh chỉnh hoặc LLM cục bộ, (4) gia cố môi trường triển khai thật với Nginx HTTPS/TLS, CSRF và Redis, và (5) tích hợp OCR ảnh chụp màn hình cùng worker cách ly cho `/scan-url`, `/scan-file`."

---

### Slide 14 — Thank You & Q&A (`6:52 – 7:00` · 8s)

- **English (Expert Defense):**
  > "That concludes my presentation right on seven minutes. Thank you very much for your attention, and I welcome your questions and technical feedback."
- **Tiếng Việt (Tương đương):**
  > "Phần trình bày của em xin kết thúc đúng trong 7 phút. Em chân thành cảm ơn quý thầy cô trong Hội đồng đã lắng nghe và rất mong nhận được câu hỏi, góp ý chuyên môn từ quý thầy cô."

---

### Slide 15 (Appendix Q&A Only) — PostgreSQL Database Design (ERD)

*(Do NOT present during the 7-minute talk; press `15` + `Enter` if the Committee asks about database normalization, indexing, or privacy storage.)*

- **Key Facts (Figure 3.5):** 4 normalized tables in PostgreSQL `anti_scam`:
  1. `scam_categories` (`id`, unique `code`, `name_vi`) — 6 seeded Vietnamese scam classes.
  2. `checks` (`id`, `text_hash CHAR(64)`, `risk_level`, `risk_score`, `predicted_category_id FK`, `latency_ms`, `created_at`) — zero raw message text stored.
  3. `reports` (`id`, `text_hash CHAR(64)`, `masked_text` with `<PHONE>`, indexed `phone_hmac CHAR(64)`, `category_id FK`, `status CHECK`, `created_at`, `reviewed_at`) — duplicate guard + moderation workflow.
  4. `admins` (`id`, unique `email`, salted Werkzeug `password_hash`, `role`) — isolated moderator authentication.

---

## 3. Top 8 Hardest Committee Q&A Playbook (Bilingual Expert Defense)

| # | Hard Committee Question | Concise Expert English Answer (~20–30s) | Trọng tâm trả lời tiếng Việt |
| :-: | --- | --- | --- |
| **1** | **Why Hybrid (Rules + LinearSVC) instead of calling an LLM API or deploying PhoBERT directly?** | Three engineering trade-offs: **(1) Privacy** — external LLM APIs force sending raw banking/personal texts off-premise; **(2) CPU Latency** — `TF-IDF char_wb (2–5) + Calibrated LinearSVC` plus rules runs locally in **`1.62–2.18 ms`** without GPU; **(3) Determinism & XAI** — rules catch zero-day brand templates immediately and surface exact spoofed domains and manipulation tactics. We explicitly position fine-tuned PhoBERT or a quantized local LLM as a **second-stage semantic verifier** for borderline link-free scams (Future Work #3). | 3 đánh đổi kỹ thuật: **(1) Quyền riêng tư** (không gửi tin nhắn thô ra API ngoài); **(2) Tốc độ CPU** (`1,62–2,18 ms`, không cần GPU); **(3) Tính tất định & giải thích** (bắt ngay mẫu giả mạo mới, chỉ rõ tên miền giả & thủ đoạn). PhoBERT/LLM cục bộ được định vị làm **tầng kiểm tra bậc 2** cho các ca hội thoại mờ. |
| **2** | **How does Anti-Evasion v2.2 defeat `O.T.P`, `v_c_b`, `kh0a`, accentless text, and `vneid-xacminh[.]xyz` without corrupting valid URLs or amounts?** | `scripts/text_normalize.py` executes an order-sensitive pipeline: Unicode NFC → zero-width strip → **URL/domain span protection** → collapsing separated letters (`O.T.P`, `v_c_b`, `n g a n  h a n g`) → token-level leetspeak restoration **strictly on letter-bearing tokens** (so numeric money/OTP amounts remain untouched) → parallel ASCII mirror for accentless rules. Meanwhile `extract_suspicious_domains()` normalizes `[.]`, `(.)`, and spaced TLDs against an official Vietnamese whitelist (verified by `TC-20`–`TC-22` and `EV-01`–`EV-06`). | Pipeline theo thứ tự nghiêm ngặt: NFC → xóa zero-width → **bảo vệ đoạn URL/domain trước** → ghép ký tự tách (`O.T.P`, `v_c_b`) → giải mã leetspeak **chỉ trên token có chữ cái** (không làm hỏng số tiền/mã OTP) → tạo bản ASCII song song. `extract_suspicious_domains()` chuẩn hóa `[.]`, `(.)` rồi đối chiếu whitelist chính thức Việt Nam (`TC-20..22`, `6/6` unit test). |
| **3** | **Real bank OTPs contain "OTP" and bank names—how does Safe-Context Guard avoid false positives without letting scammers abuse it?** | `is_safe_official_context()` is **negation-aware and strictly gated**: it only suppresses alerts when **(a)** zero suspicious or non-whitelisted domains exist, **(b)** no coercive transfer/click/OTP-supply demand is present, and **(c)** genuine anti-sharing advisories (*"Khong chia se OTP cho ai"*) or official police public-awareness headers (`[TB]`) match. If an attacker appends a fake link or asks for the OTP, the guard **automatically disarms**. This cut `test_v2` FP from `107` (Hybrid v2 OR) to **`10`** and achieved **`0 FP`** on `TEST_C` and **`1 FP / 32`** on blind `TEST_B`. | Safe-Context Guard **có điều kiện chặt và hiểu phủ định**: chỉ kích hoạt khi **(a)** không có domain lạ, **(b)** không có yêu cầu chuyển tiền/cung cấp OTP/bấm link, và **(c)** có câu khuyến cáo chính thống (*"Không chia sẻ OTP"*, `[TB]`). Kẻ gian chỉ cần chèn link giả hoặc đòi OTP là guard tự hủy. Nhờ đó giảm FP `test_v2` từ `107` xuống `10`, `TEST_C` còn `0 FP`, `TEST_B` chỉ `1 FP / 32`. |
| **4** | **Why is `TEST_B` recall (`84.25%`) lower than `TEST_C` (`94.29%`) and `test_v2` (`95.15%`), and did you avoid data leakage?** | We report this transparently as a strength of methodological rigor. `TEST_C` (`n=50`) and `test_v2` (`n=384`) were consulted iteratively across five engine iterations, creating potential adaptive optimism. Therefore, we evaluated the **frozen** v2.2 engine on a strictly untouched, zero-overlap social-media blind holdout **`TEST_B` (`n=178`: 146 scam / 32 normal)**. Precision stayed **`99.19%`** (`1 FP`), while the `23 FN` (`84.25%` recall) realistically exposed our surface lexical/rule boundary on indirect, link-free social-media persuasion scripts—directly motivating PhoBERT/local LLM Stage 2. | Chính sự trung thực này chứng minh quy trình không che giấu điểm yếu: `TEST_C` và `test_v2` là tập phát triển lặp có thể có độ lạc quan thích nghi, nên em đóng băng v2.2 và đánh giá trên tập **blind holdout `TEST_B` (`n=178`)** không trùng lặp. Precision giữ vững **`99,19%`** (1 FP), còn 23 FN (Recall `84,25%`) phản ánh đúng giới hạn của n-gram/luật trước kịch bản hội thoại mạng xã hội không có link — cơ sở trực tiếp cho Future Work #3. |
| **5** | **Why use keyed `HMAC-SHA256` for `phone_hmac` but unkeyed `SHA-256` for `text_hash`? Isn't unkeyed `SHA-256` vulnerable to dictionary attacks?** | **Yes—and we explicitly document this cryptographic trade-off in Sections 2.5.2 and 4.2.** Phone numbers have only ~10⁸ Vietnamese combinations, making unkeyed SHA-256 trivially reversible via rainbow tables; hence `phone_hmac` uses **keyed `HMAC-SHA256`** (`PHONE_HMAC_SECRET` in `.env`, RFC 2104) to enable deterministic indexed lookup without storing raw digits. For `text_hash`, unkeyed SHA-256 avoided plaintext storage during prototyping, but short/templated SMS texts still have low entropy if the DB leaks. Migrating `checks.text_hash` and `reports.text_hash` to keyed `HMAC-SHA256` (`TEXT_HMAC_SECRET`) is **Priority #1 in Future Work**. | **Đúng — và em đã phân tích thẳng thắn đánh đổi mật mã này ở Mục 2.5.2 và 4.2.** Số điện thoại VN chỉ khoảng 10⁸ tổ hợp nên bắt buộc dùng **`HMAC-SHA256` có khóa** (`PHONE_HMAC_SECRET`, RFC 2104) để chống rainbow table mà vẫn tra cứu chính xác. Với `text_hash`, `SHA-256` không khóa tránh lưu bản rõ nhưng tin nhắn ngắn/mẫu sẵn có entropy thấp vẫn có rủi ro dò từ điển offline nếu lộ DB — vì vậy chuyển `text_hash` sang `HMAC-SHA256` là **ưu tiên số 1 trong Future Work**. |
| **6** | **Your C1 & C2 diagrams show `[HTTP]` on `127.0.0.1:5000`—isn't plain HTTP insecure for admin login and sensitive texts?** | **Correct—for any public network deployment, HTTPS/TLS is mandatory.** Following Dr. Nguyen Quang Trung's review feedback, we intentionally aligned C1 and C2 with the **actual local academic prototype** (`http://127.0.0.1:5000`, loopback-only) rather than falsely claiming HTTPS we did not deploy. On loopback, traffic does not traverse the network; for production, Future Work #4 explicitly specifies **Nginx TLS/HTTPS reverse proxy + Gunicorn + `SESSION_COOKIE_SECURE=True` + CSRF tokens + Redis rate limiting** (replacing our single-process in-memory limiter). | **Đúng — nếu triển khai Internet thì bắt buộc dùng HTTPS/TLS.** Tiếp thu góp ý của TS. Nguyễn Quang Trung, sơ đồ C1/C2 phản ánh trung thực **nguyên mẫu chạy cục bộ `127.0.0.1:5000`**, không ghi khống HTTPS. Khi đưa lên sản xuất (Future Work #4), hệ thống sẽ chạy sau **Nginx HTTPS/TLS + Gunicorn + `SESSION_COOKIE_SECURE=True` + CSRF token + Redis rate limiting**. |
| **7** | **How do you prevent malicious users from spamming fake reports to defame an innocent person's phone number?** | Three defense-in-depth controls protect integrity: **(1) Mandatory Moderation Gate** — every submitted report enters `status = 'pending'`, and `POST /lookup-phone` queries **strictly `status = 'approved'`** (verified in `TC-08` & `TC-11`); **(2) Duplicate Blocking** — normalized `text_hash` prevents repeat submissions with **`HTTP 409 Conflict`** (`TC-13`); and **(3) Anti-Flood Throttling** — per-IP sliding-window rate limiting caps `/report` at `10 req/min` (**`HTTP 429`**, `TC-15`). | Ba lớp bảo vệ: **(1) Kiểm duyệt bắt buộc** — báo cáo mới luôn ở `pending`, API tra cứu chỉ đếm `approved` (`TC-08`, `TC-11`); **(2) Chặn gửi trùng** — băm `text_hash` sau chuẩn hóa trả **`HTTP 409`** (`TC-13`); **(3) Chống spam tự động** — giới hạn `10 báo cáo/phút/IP`, vượt ngưỡng trả **`HTTP 429`** (`TC-15`). |
| **8** | **Why keep `/scan-url` and `/scan-file` routes in `app.py` if they are not implemented?** | **Fail-closed security engineering.** Returning a mock `SAFE` verdict on an unimplemented scanner would create dangerous false assurance for end users. Instead, both endpoints remain explicitly defined as Phase 2 placeholders returning standard **`HTTP 501 Not Implemented`** (`status = NOT_IMPLEMENTED`, verified by `TC-16`). Safe URL/APK inspection requires isolated sandboxing, redirect-chain resolution, and WHOIS/SSL verification (Future Work #5) to avoid SSRF and malware-execution risks on the web host. | **Nguyên tắc an toàn fail-closed.** Nếu trả về giả định `SAFE` cho tính năng chưa hoàn thiện sẽ gây nguy hiểm cho người dùng. Hai route giữ vai trò giao diện giai đoạn 2 và trả tường minh chuẩn **`HTTP 501 Not Implemented`** (`TC-16`). Quét URL/file an toàn đòi hỏi worker cách ly (sandbox) để tránh rủi ro SSRF hoặc thực thi mã độc trực tiếp trên máy chủ web (Future Work #5). |
