# Final Defense Expert Speaking Script & Q&A Playbook (7 Minutes — CMP436)

- **Project:** Anti-Scam Assistant — Hybrid Vietnamese Scam Detection, Anonymized Reporting & Verified Phone Lookup
- **Student:** Le Truong Khoi — Student ID `2380614604` (Class `23DTHQA3`)
- **Supervisor:** **Dr. Nguyen Quang Trung** — Faculty of Information Technology, HUTECH
- **Final Report Reference:** `CMP436_LeTruongKhoi_NguyenQuangTrung.pdf` (52 pages, December 2026)
- **Slide Deck (Executive Minimalist):** `docs/final_defense/AntiScam_Final_Defense_LeTruongKhoi.pptx` *(Backup PDF: `AntiScam_Final_Defense_LeTruongKhoi.pdf`)* — **13 Main Slides + Slide 14 Appendix Q&A (PostgreSQL ERD)**

---

## 1. Exact 7:00 Time Budget (14-Slide Executive Minimalist Structure)

| Block | Time Window | Duration | Slides | Engineering Focus |
| --- | :---: | :---: | :---: | --- |
| **1. Opening, NCA 2024 Context & Gap** | `0:00 – 1:20` | `1:20` | Slides 1 – 3 | Quantified NCA 2024 impact, 3 pain points, Table 2.1 ✓/✗ gap matrix |
| **2. Three Core Pillars & Use Cases** | `1:20 – 2:20` | `1:00` | Slides 4 – 5 | Hybrid + Privacy + Moderation pillars; 4 gold live-demo use cases |
| **3. C4 Architecture (C1 → C2 → C3)** | `2:20 – 3:45` | `1:25` | Slides 6 – 8 | Local HTTP honesty (`127.0.0.1:5000`) & C3 Rule+ML parallel fusion |
| **4. Live Demo (5 Scenarios / 4 Flows)** | `3:45 – 5:45` | `2:00` | Slide 9 (Browser) | Real OTP (SAFE), VNeID & `O.T.P` (DANGER), `<PHONE>`+409, `/admin`+lookup |
| **5. Security, Blind Holdout & Roadmap** | `5:45 – 7:00` | `1:15` | Slides 10 – 13 | 5 OWASP layers, `TEST_B` blind holdout, 1-to-1 Limitations→Roadmap |
| **On-Demand Appendix** | *Q&A only* | — | Slide 14 | PostgreSQL 4-table ERD (`scam_categories`, `checks`, `reports`, `admins`) |

---

## 2. Slide-by-Slide Bilingual Expert Script (`0:00 → 7:00`)

> **Delivery Guidance:** Because the Executive Minimalist slides show crisp KPIs, matrices, and diagrams (30–45 words/slide), **you** provide the engineering narrative. Speak smoothly at ~135–145 words/min, emphasizing **design trade-offs and empirical evidence** (Rule+ML fusion, preventing data leakage via blind `TEST_B`, and candid `SHA-256` vs `HMAC-SHA256` trade-offs).

---

### Slide 1 — Title Slide (`0:00 – 0:15` · 15s)

- **English (Expert Defense):**
  > "Good morning, Committee members and Dr. Nguyen Quang Trung. I am Le Truong Khoi from Class 23DTHQA3. Today I present **Anti-Scam Assistant**—a standalone Vietnamese scam detection, anonymized reporting, and verified phone lookup prototype engineered with explainable hybrid NLP and strict privacy-by-design."
- **Tiếng Việt (Tương đương):**
  > "Kính chào quý thầy cô trong Hội đồng và thầy hướng dẫn TS. Nguyễn Quang Trung. Em là Lê Trường Khôi, lớp 23DTHQA3. Hôm nay em xin trình bày đồ án chuyên ngành **Anti-Scam Assistant** — hệ thống web chạy cục bộ phát hiện tin nhắn lừa đảo tiếng Việt theo kiến trúc lai có giải thích, hỗ trợ báo cáo ẩn danh và tra cứu số điện thoại đã kiểm duyệt theo nguyên tắc bảo mật từ thiết kế."

---

### Slide 2 — Problem & Core Pain Points (`0:15 – 0:50` · 35s)

- **English (Expert Defense):**
  > "Vietnam's 2024 NCA nationwide survey quantified **VND 18,900 billion**—around **USD 744 million**—in online scam losses, hitting **1 in 220** smartphone users. Over **62.08%** encountered authority or bank impersonation, yet only **45.69%** formally reported. Everyday citizens face three concrete failures: attackers evade basic keyword filters using accentless text, split tokens like `O.T.P` or `v_c_b`, leetspeak `kh0a`, and bare/defanged domains (`vneid-xacminh[.]xyz`); users fear exposing raw banking SMS to external cloud APIs; and unmoderated crowdsourced phone lists spread noise and false defamation."
- **Tiếng Việt (Tương đương):**
  > "Theo khảo sát toàn quốc năm 2024 của Hiệp hội An ninh mạng Quốc gia (NCA), lừa đảo trực tuyến tại Việt Nam gây thiệt hại **18.900 tỷ đồng (~744 triệu USD)**, cứ **220 người dùng smartphone có 1 nạn nhân**; **62,08%** gặp giả mạo ngân hàng hoặc cơ quan chức năng nhưng chỉ **45,69%** trình báo chính thức. Người dân đối mặt ba nỗi đau cốt lõi: kẻ gian lách bộ lọc bằng tiếng Việt không dấu, tách ký tự (`O.T.P`, `v_c_b`), leetspeak (`kh0a`) và tên miền giả trần/ngắt dấu; lo ngại lộ tin nhắn nhạy cảm khi dán lên API đám mây; và rủi ro vu khống sai từ danh sách cộng đồng không kiểm duyệt."

---

### Slide 3 — Existing Solutions vs. Our Gap (`0:50 – 1:20` · 30s)

- **English (Expert Defense):**
  > "Comparing existing solutions from Table 2.1 exposes the exact gap we bridge. Zalo and Facebook Messenger remain ecosystem-locked with brief warning banners and cannot inspect SMS. ChongLuaDao and Truecaller focus on malicious URLs or caller IDs rather than obfuscated Vietnamese text. Meanwhile, cloud LLM APIs force sending raw personal messages off-premise. **Anti-Scam Assistant** delivers all four capabilities together as a channel-agnostic, local privacy-first Vietnamese assistant."
- **Tiếng Việt (Tương đương):**
  > "Ma trận so sánh từ Bảng 2.1 cho thấy rõ khoảng trống hiện tại. Zalo và Messenger bị khóa kín trong ứng dụng với cảnh báo ngắn, không quét được SMS. ChongLuaDao và Truecaller tập trung vào URL hoặc cuộc gọi mà thiếu NLP chống lách từ khóa tiếng Việt. Còn các API LLM đám mây buộc gửi tin nhắn thô ra máy chủ ngoài. **Anti-Scam Assistant** lấp đầy khoảng trống này với giải pháp độc lập kênh và bảo vệ quyền riêng tư cục bộ."

---

### Slide 4 — Proposed Solution: 3 Core Pillars (`1:20 – 1:55` · 35s)

- **English (Expert Defense):**
  > "Our architecture stands on three engineering pillars. First, **Hybrid Engine v2.2** combines an anti-evasion normalizer, four behavioral threat clusters across six scam classes, and calibrated ML v2 (`TF-IDF char_wb 2–5 + LinearSVC @ 0.35`) with 4-part explainable warnings. Second, **Privacy-by-Design** runs locally on `127.0.0.1:5000` with zero raw text persisted, automatic `<PHONE>` masking, and keyed `HMAC-SHA256` phone lookup. Third, **Admin Moderation** blocks duplicates via `SHA-256` (`HTTP 409`) and restricts public phone alerts strictly to `/admin`-verified reports."
- **Tiếng Việt (Tương đương):**
  > "Kiến trúc hệ thống đứng trên ba trụ cột kỹ thuật. Thứ nhất, **Hybrid Engine v2.2** kết hợp chuẩn hóa chống lách, 4 cụm luật hành vi cho 6 nhóm lừa đảo và mô hình ML v2 (`TF-IDF char_wb 2–5 + LinearSVC @ 0,35`) kèm giải thích 4 thành phần. Thứ hai, **Privacy-by-Design** chạy cục bộ tại `127.0.0.1:5000`, không lưu văn bản thô, tự động che `<PHONE>` và tra cứu qua `HMAC-SHA256` có khóa. Thứ ba, **Admin Moderation** chặn trùng lặp `HTTP 409` và chỉ phát cảnh báo số điện thoại đã được `/admin` duyệt."

---

### Slide 5 (⭐) — System Use Cases (`1:55 – 2:20` · 25s)

- **English (Expert Defense):**
  > "Before stepping into the live demo, Figure 3.1 maps our eight use cases across two actors: **End User** and **Administrator**. The four gold-bordered ovals represent our exact end-to-end Live Demo Scope: **Analyze Scam Message**, **Submit Anonymized Report**, **Review / Approve Reports**, and **Look Up Verified Phone**."
- **Tiếng Việt (Tương đương):**
  > "Trước phần trình diễn trực tiếp, Hình 3.1 mô tả 8 ca sử dụng cho hai tác nhân **Người dùng cuối** và **Quản trị viên**. Bốn oval viền vàng chính là phạm vi trình diễn khép kín ngay sau phần kiến trúc: **Phân tích tin nhắn**, **Gửi báo cáo ẩn danh**, **Duyệt báo cáo**, và **Tra cứu số điện thoại đã xác minh**."

---

### Slide 6 (⭐) — Architecture C1: System Context (Local HTTP) (`2:20 – 2:40` · 20s)

- **English (Expert Defense):**
  > "At the C1 System Context level—matching Figure 3.2—Anti-Scam Assistant is documented transparently as a standalone **local HTTP prototype** on `127.0.0.1:5000` with zero outbound calls to external AI APIs. Public Internet deployment explicitly requires TLS/HTTPS termination via a reverse proxy, which we map directly in Slide 12."
- **Tiếng Việt (Tương đương):**
  > "Ở mức ngữ cảnh C1 (Hình 3.2), hệ thống được mô tả trung thực đúng hiện trạng triển khai là **nguyên mẫu chạy cục bộ qua HTTP** tại `127.0.0.1:5000`, hoàn toàn không gọi API bên ngoài. Yêu cầu bọc mã hóa TLS/HTTPS qua reverse proxy khi đưa ra Internet được ánh xạ rõ ở Slide 12."

---

### Slide 7 (⭐) — Architecture C2: Container Diagram (Local HTTP) (`2:40 – 3:05` · 25s)

- **English (Expert Defense):**
  > "Zooming into C2 (Figure 3.3), the prototype cleanly decouples into four flat containers: an HTML/CSS/JS **Web Frontend** calling REST APIs over `JSON / HTTP` to the **Python Flask Backend**, which invokes the **Hybrid Anti-Scam Engine** in-process via Python calls for sub-2 ms speed, and persists anonymized records in **PostgreSQL** via parameterized `psycopg2` queries."
- **Tiếng Việt (Tương đương):**
  > "Phóng to sang mức C2 (Hình 3.3), hệ thống tách bạch thành 4 container phẳng: **Web Frontend** (HTML/CSS/JS) gọi REST API qua `JSON / HTTP` tới **Backend Python/Flask** (`127.0.0.1:5000`), gọi nội bộ **Hybrid Anti-Scam Engine** qua Python để giữ độ trễ dưới 2 ms và lưu dữ liệu ẩn danh vào **PostgreSQL** bằng `psycopg2` tham số hóa."

---

### Slide 8 (⭐ TRỌNG TÂM) — Architecture C3: Hybrid Rule + ML Engine (`3:05 – 3:45` · 40s)

- **English (Expert Defense):**
  > "Figure 3.4 zooms inside the **Hybrid Anti-Scam Engine**—our core technical contribution. Raw text enters the order-sensitive **Anti-Evasion Text Normalizer**: Unicode NFC, zero-width stripping, URL-span protection, split-letter merging (`O.T.P`, `v_c_b`, `n g a n  h a n g`), leetspeak restoration strictly on letter-bearing tokens, and an ASCII mirror. Next, **four specialized components run in parallel**: the **Domain Spoofing Detector** checking bare/defanged domains against a Vietnamese whitelist; a negation-aware **Safe-Context Guard** achieving **0 FP** on genuine bank OTPs; a 4-cluster **Behavioral Rule Scorer** for 6 scam classes; and our **Calibrated ML v2 Classifier** (`TF-IDF char_wb 2–5 + LinearSVC @ 0.35`). Fusing all signals delivers deterministic zero-day template catching plus statistical generalization in **`1.6–2.2 ms` on CPU**."
- **Tiếng Việt (Tương đương):**
  > "Hình 3.4 phóng to bên trong **Hybrid Anti-Scam Engine** — đóng góp kỹ thuật trọng tâm của đồ án. Văn bản thô đi qua **Anti-Evasion Text Normalizer** theo thứ tự chặt: chuẩn hóa NFC, xóa ký tự zero-width, bảo vệ đoạn URL trước khi ghép ký tự tách (`O.T.P`, `v_c_b`), giải mã leetspeak chỉ trên token có chữ cái và tạo bản sao ASCII không dấu. Tiếp đó, **4 thành phần chạy song song**: **Domain Spoofing Detector** đối chiếu whitelist Việt Nam; **Safe-Context Guard** nhận diện phủ định đạt **0 FP** trên tin nhắn OTP thật; **Behavioral Rule Scorer** (4 cụm hành vi / 6 nhóm lừa đảo); và **Calibrated ML v2** (`TF-IDF char_wb 2–5 + LinearSVC @ 0,35`). Sự hợp nhất này vừa bắt tất định mẫu lừa đảo mới vừa tổng quát hóa câu diễn đạt khác chỉ trong **`1,6–2,2 ms` trên CPU**."

---

### Slide 9 (⭐ TRỌNG TÂM) — Live Demo Walkthrough (`3:45 – 5:45` · 2:00 Live Browser)

*(Switch to browser tabs `http://127.0.0.1:5000` and `http://127.0.0.1:5000/admin`; copy-paste scenarios from `docs/week13_submission/Final_Demo_Data_Guide.md`.)*

- **01 · Message Check (`0:40` · 3 Cases):**
  - **EN:** "First, I paste a genuine bank OTP advising *'Khong chia se ma nay cho bat ky ai'*—protected by our Safe-Context Guard and returned as **SAFE (10/100)**. Next, a fake Police/VNeID scam with bare domain `vneid-xacminh.xyz`—flagged **DANGER (95/100)** with spoofed-domain evidence and psychological tactics. Third, an obfuscated banking scam (`n g a n  h a n g`, `v_c_b`, `kh0a`, `O.T.P`, `vcb-xacthuc[.]top`)—deobfuscated and caught cleanly as **DANGER (95/100)**."
  - **VI:** "Đầu tiên, em kiểm tra tin nhắn OTP ngân hàng thật có câu nhắc không chia sẻ mã — Safe-Context Guard bảo vệ an toàn, trả về **SAFE (10/100)**. Kế tiếp, tin nhắn giả Công an/VNeID chứa tên miền trần `vneid-xacminh.xyz` bị cảnh báo **DANGER (95/100)** kèm bằng chứng tên miền và thủ đoạn tâm lý. Thứ ba, tin nhắn lách bộ lọc (`n g a n h a n g`, `v_c_b`, `kh0a`, `O.T.P`, `vcb-xacthuc[.]top`) vẫn bị chuẩn hóa và bắt chính xác **DANGER (95/100)**."
- **02 · Anonymized Report (`0:30`):**
  - **EN:** "In the Report tab, I submit a VNPost delivery scam containing phone `0905 718 264`. The API returns `HTTP 201` with `status = pending` and masks the phone to `<PHONE>`. Resubmitting the identical message immediately triggers **`HTTP 409 Conflict`**."
  - **VI:** "Tại tab Báo cáo, em gửi tin nhắn giả VNPost chứa số `0905 718 264`. Hệ thống trả `HTTP 201`, trạng thái `pending` và tự động che số thành `<PHONE>`. Gửi lại lần hai bị chặn ngay bằng **`HTTP 409 Conflict`**."
- **03 · Admin Moderation (`0:25`):**
  - **EN:** "Inside `/admin` authenticated with salted Werkzeug hashing and an `HttpOnly` cookie, the administrator views live KPIs, filters Pending items, and clicks **Approve** on the pending BIDV report (`0974 815 293`)."
  - **VI:** "Chuyển sang cổng `/admin` đăng nhập bằng mật khẩu băm muối và cookie `HttpOnly`, quản trị viên xem chỉ số trực tiếp và nhấn **Approve** duyệt báo cáo BIDV (`0974 815 293`)."
- **04 · Verified Lookup (`0:25`):**
  - **EN:** "Back in Phone Lookup, `0974 815 293`—which showed **0 alerts** while pending to prevent false defamation—now immediately returns **1 verified Banking Scam warning** matched via keyed **`HMAC-SHA256`**."
  - **VI:** "Quay lại tab Tra cứu số điện thoại, số `0974 815 293` trước khi duyệt trả **0 cảnh báo**, nay lập tức hiện **1 cảnh báo Lừa đảo ngân hàng đã xác minh** đối khớp an toàn qua **`HMAC-SHA256`**."

---

### Slide 10 (⭐ TRỌNG TÂM) — Security & Privacy-by-Design (OWASP) (`5:45 – 6:10` · 25s)

- **English (Expert Defense):**
  > "Built on Python 3.14 Flask, Scikit-learn 1.8, PostgreSQL 16, and Vanilla JS, our system enforces five verified OWASP layers: cryptographic privacy (`SHA-256`, `<PHONE>`, keyed `HMAC-SHA256`), salted Werkzeug admin auth with `HttpOnly`/`SameSite=Lax` cookies, 100% parameterized `%s` SQL with `escapeHtml()` XSS defense, per-IP rate limiting (`30/min` and `10/min` → `HTTP 429`) plus `HTTP 409` duplicate blocking, and `.env` secret isolation with HTTP Security Headers (`nosniff`, `DENY`), `debug=False`, and explicit **`HTTP 501`** on unimplemented URL/file routes."
- **Tiếng Việt (Tương đương):**
  > "Trên nền Python 3.14 Flask, Scikit-learn 1.8, PostgreSQL 16 và JS thuần, hệ thống thực thi 5 lớp phòng thủ OWASP đã kiểm chứng: ẩn danh mật mã (`SHA-256`, `<PHONE>`, `HMAC-SHA256` có khóa), xác thực `/admin` băm muối Werkzeug cùng cookie `HttpOnly`/`SameSite=Lax`, truy vấn tham số `%s` chống SQLi và `escapeHtml()` chống XSS, chống spam theo IP (`HTTP 429`) + chặn trùng (`HTTP 409`), và tách bí mật `.env`, Security Headers (`nosniff`, `DENY`), `debug=False`, trả tường minh **`HTTP 501`** ở hai route chưa triển khai."

---

### Slide 11 (⭐ TRỌNG TÂM) — Experimental Results & Blind Holdout (`6:10 – 6:35` · 25s)

- **English (Expert Defense):**
  > "All **23/23 automated system tests** plus **6/6 anti-evasion unit tests** passed. On iterative benchmarks (Table 3.5), Anti-Evasion v2.2 reached **97.1% F1** (`97.06%`) on `TEST_C` (`0 FP`, `1.62 ms`) and **92.9% F1** (`92.89%`) on `test_v2` (`1.75 ms`). Crucially, to guard against iterative refinement optimism and data leakage, we froze v2.2 and ran it on a strictly untouched social-media blind holdout—**`TEST_B` (`n = 178`)**: it sustained **99.2% Precision** (`99.19%`, only **1 FP out of 32 normal** messages) and **91.1% F1** (`91.11%`) at `2.18 ms`."
- **Tiếng Việt (Tương đương):**
  > "Toàn bộ **23/23 ca kiểm thử tự động** và **6/6 unit test chống lách** đều đạt. Trên hai tập phát triển lặp (Bảng 3.5), Anti-Evasion v2.2 đạt **97,1% F1** (`97,06%`) trên `TEST_C` (`0 FP`, `1,62 ms`) và **92,9% F1** (`92,89%`) trên `test_v2` (`1,75 ms`). Quan trọng nhất, để chống thiên lệch tinh chỉnh lặp và rò rỉ dữ liệu, em đóng băng v2.2 và đánh giá trên tập **blind holdout hoàn toàn mới `TEST_B` (`n = 178`)**: mô hình giữ vững **Precision 99,2%** (chỉ **1 FP / 32 tin bình thường**) và **F1 91,1%** ở độ trễ `2,18 ms`."

---

### Slide 12 — Honest Limitations → Prioritized Roadmap (`6:35 – 6:52` · 17s)

- **English (Expert Defense):**
  > "Every limitation in Section 4.2 maps one-to-one to our Section 4.3 engineering roadmap: unkeyed `SHA-256` on short `text_hash` values migrates first to keyed **`HMAC-SHA256`**; the `84.3%` (`84.25%`) blind recall drop on link-free conversational scams is addressed via a **PhoBERT or local LLM** second-stage verifier plus a larger blind corpus; local HTTP and in-memory throttling move behind **Nginx HTTPS/TLS, CSRF tokens, and Redis**; and manual paste plus `HTTP 501` placeholders advance to **Vietnamese screenshot OCR** and sandboxed `/scan-url`, `/scan-file` workers."
- **Tiếng Việt (Tương đương):**
  > "Mỗi hạn chế ở Mục 4.2 được ánh xạ trực tiếp 1-1 sang lộ trình nâng cấp ở Mục 4.3: chuyển `text_hash` từ `SHA-256` không khóa sang **`HMAC-SHA256` có khóa**; khắc phục độ phủ `84,3%` ở tin nhắn hội thoại không chứa link bằng tầng xác minh **PhoBERT / LLM cục bộ** kèm bộ dữ liệu mù lớn hơn; nâng cấp triển khai thực tế với **Nginx HTTPS/TLS, CSRF và Redis**; và bổ sung **OCR ảnh chụp màn hình** cùng worker cách ly cho `/scan-url`, `/scan-file`."

---

### Slide 13 — Thank You & Q&A (`6:52 – 7:00` · 8s)

- **English (Expert Defense):**
  > "That concludes my presentation right on seven minutes. Thank you very much for your attention, and I welcome your questions and technical feedback."
- **Tiếng Việt (Tương đương):**
  > "Phần trình bày của em xin kết thúc đúng trong 7 phút. Em chân thành cảm ơn quý thầy cô trong Hội đồng đã lắng nghe và rất mong nhận được câu hỏi, góp ý chuyên môn từ quý thầy cô."

---

### Slide 14 (Appendix Q&A Only) — PostgreSQL Database Schema (ERD)

*(Do NOT present during the 7-minute talk; press `14` + `Enter` if the Committee asks about database normalization, indexing, or privacy storage.)*

- **Key Facts (Figure 3.5):** 4 normalized tables in PostgreSQL `anti_scam`:
  1. `scam_categories` (`id`, unique `code`, `name_vi`) — 6 seeded Vietnamese scam classes.
  2. `checks` (`id`, `text_hash CHAR(64)`, `risk_level`, `risk_score`, `predicted_category_id FK`, `latency_ms`, `created_at`) — zero raw message text stored.
  3. `reports` (`id`, `text_hash CHAR(64)`, `masked_text` with `<PHONE>`, indexed `phone_hmac CHAR(64)`, `category_id FK`, `status CHECK`, `created_at`, `reviewed_at`) — duplicate guard + moderation workflow.
  4. `admins` (`id`, unique `email`, salted Werkzeug `password_hash`, `role`) — isolated moderator authentication.

---

## 3. Top 8 Hardest Committee Q&A Playbook (Bilingual Expert Defense)

| # | Hard Committee Question | Concise Expert English Answer (~20–30s) | Trọng tâm trả lời tiếng Việt |
| :-: | --- | --- | --- |
| **1** | **Why Hybrid (Rules + LinearSVC) instead of calling an LLM API or deploying PhoBERT directly?** | Three engineering trade-offs: **(1) Privacy** — external LLM APIs force sending raw banking/personal texts off-premise; **(2) CPU Latency** — `TF-IDF char_wb (2–5) + Calibrated LinearSVC` plus rules runs locally in **`1.62–2.18 ms`** without GPU; **(3) Determinism & XAI** — rules catch zero-day brand templates immediately and surface exact spoofed domains and manipulation tactics. We explicitly position fine-tuned PhoBERT or a quantized local LLM as a **second-stage semantic verifier** for borderline link-free scams (Slide 12 / Section 4.3). | 3 đánh đổi kỹ thuật: **(1) Quyền riêng tư** (không gửi tin nhắn thô ra API ngoài); **(2) Tốc độ CPU** (`1,62–2,18 ms`, không cần GPU); **(3) Tính tất định & giải thích** (bắt ngay mẫu giả mạo mới, chỉ rõ tên miền giả & thủ đoạn). PhoBERT/LLM cục bộ được định vị làm **tầng kiểm tra bậc 2** cho các ca hội thoại mờ. |
| **2** | **How does Anti-Evasion v2.2 defeat `O.T.P`, `v_c_b`, `kh0a`, accentless text, and `vneid-xacminh[.]xyz` without corrupting valid URLs or amounts?** | `scripts/text_normalize.py` executes an order-sensitive pipeline: Unicode NFC → zero-width strip → **URL/domain span protection** → collapsing separated letters (`O.T.P`, `v_c_b`, `n g a n  h a n g`) → token-level leetspeak restoration **strictly on letter-bearing tokens** (so numeric money/OTP amounts remain untouched) → parallel ASCII mirror for accentless rules. Meanwhile `extract_suspicious_domains()` normalizes `[.]`, `(.)`, and spaced TLDs against an official Vietnamese whitelist (verified by `TC-20`–`TC-22` and `EV-01`–`EV-06`). | Pipeline theo thứ tự nghiêm ngặt: NFC → xóa zero-width → **bảo vệ đoạn URL/domain trước** → ghép ký tự tách (`O.T.P`, `v_c_b`) → giải mã leetspeak **chỉ trên token có chữ cái** (không làm hỏng số tiền/mã OTP) → tạo bản ASCII song song. `extract_suspicious_domains()` chuẩn hóa `[.]`, `(.)` rồi đối chiếu whitelist chính thức Việt Nam (`TC-20..22`, `6/6` unit test). |
| **3** | **Real bank OTPs contain "OTP" and bank names—how does Safe-Context Guard avoid false positives without letting scammers abuse it?** | `is_safe_official_context()` is **negation-aware and strictly gated**: it only suppresses alerts when **(a)** zero suspicious or non-whitelisted domains exist, **(b)** no coercive transfer/click/OTP-supply demand is present, and **(c)** genuine anti-sharing advisories (*"Khong chia se OTP cho ai"*) or official police public-awareness headers (`[TB]`) match. If an attacker appends a fake link or asks for the OTP, the guard **automatically disarms**. This cut `test_v2` FP from `107` (Hybrid v2 OR) to **`10`** and achieved **`0 FP`** on `TEST_C` and **`1 FP / 32`** on blind `TEST_B`. | Safe-Context Guard **có điều kiện chặt và hiểu phủ định**: chỉ kích hoạt khi **(a)** không có domain lạ, **(b)** không có yêu cầu chuyển tiền/cung cấp OTP/bấm link, và **(c)** có câu khuyến cáo chính thống (*"Không chia sẻ OTP"*, `[TB]`). Kẻ gian chỉ cần chèn link giả hoặc đòi OTP là guard tự hủy. Nhờ đó giảm FP `test_v2` từ `107` xuống `10`, `TEST_C` còn `0 FP`, `TEST_B` chỉ `1 FP / 32`. |
| **4** | **Why is `TEST_B` recall (`84.25%`) lower than `TEST_C` (`94.29%`) and `test_v2` (`95.15%`), and did you avoid data leakage?** | We report this transparently as a strength of methodological rigor. `TEST_C` (`n=50`) and `test_v2` (`n=384`) were consulted iteratively across five engine iterations, creating potential adaptive optimism. Therefore, we evaluated the **frozen** v2.2 engine on a strictly untouched, zero-overlap social-media blind holdout **`TEST_B` (`n=178`: 146 scam / 32 normal)**. Precision stayed **`99.19%`** (`1 FP`), while the `23 FN` (`84.25%` recall) realistically exposed our surface lexical/rule boundary on indirect, link-free social-media persuasion scripts—directly motivating PhoBERT/local LLM Stage 2. | Chính sự trung thực này chứng minh quy trình không che giấu điểm yếu: `TEST_C` và `test_v2` là tập phát triển lặp có thể có độ lạc quan thích nghi, nên em đóng băng v2.2 và đánh giá trên tập **blind holdout `TEST_B` (`n=178`)** không trùng lặp. Precision giữ vững **`99,19%`** (1 FP), còn 23 FN (Recall `84,25%`) phản ánh đúng giới hạn của n-gram/luật trước kịch bản hội thoại mạng xã hội không có link — cơ sở trực tiếp cho Slide 12. |
| **5** | **Why use keyed `HMAC-SHA256` for `phone_hmac` but unkeyed `SHA-256` for `text_hash`? Isn't unkeyed `SHA-256` vulnerable to dictionary attacks?** | **Yes—and we explicitly document this cryptographic trade-off in Sections 2.5.2 and 4.2.** Phone numbers have only ~10⁸ Vietnamese combinations, making unkeyed SHA-256 trivially reversible via rainbow tables; hence `phone_hmac` uses **keyed `HMAC-SHA256`** (`PHONE_HMAC_SECRET` in `.env`, RFC 2104) to enable deterministic indexed lookup without storing raw digits. For `text_hash`, unkeyed SHA-256 avoided plaintext storage during prototyping, but short/templated SMS texts still have low entropy if the DB leaks. Migrating `checks.text_hash` and `reports.text_hash` to keyed `HMAC-SHA256` (`TEXT_HMAC_SECRET`) is **Priority #1 on Slide 12**. | **Đúng — và em đã phân tích thẳng thắn đánh đổi mật mã này ở Mục 2.5.2 và 4.2.** Số điện thoại VN chỉ khoảng 10⁸ tổ hợp nên bắt buộc dùng **`HMAC-SHA256` có khóa** (`PHONE_HMAC_SECRET`, RFC 2104) để chống rainbow table mà vẫn tra cứu chính xác. Với `text_hash`, `SHA-256` không khóa tránh lưu bản rõ nhưng tin nhắn ngắn/mẫu sẵn có entropy thấp vẫn có rủi ro dò từ điển offline nếu lộ DB — vì vậy chuyển `text_hash` sang `HMAC-SHA256` là **ưu tiên số 1 ở Slide 12**. |
| **6** | **Your C1 & C2 diagrams show `[HTTP]` on `127.0.0.1:5000`—isn't plain HTTP insecure for admin login and sensitive texts?** | **Correct—for any public network deployment, HTTPS/TLS is mandatory.** Following Dr. Nguyen Quang Trung's review feedback, we intentionally aligned C1 and C2 with the **actual local academic prototype** (`http://127.0.0.1:5000`, loopback-only) rather than falsely claiming HTTPS we did not deploy. On loopback, traffic does not traverse the network; for production, Slide 12 explicitly specifies **Nginx TLS/HTTPS reverse proxy + Gunicorn + `SESSION_COOKIE_SECURE=True` + CSRF tokens + Redis rate limiting** (replacing our single-process in-memory limiter). | **Đúng — nếu triển khai Internet thì bắt buộc dùng HTTPS/TLS.** Tiếp thu góp ý của TS. Nguyễn Quang Trung, sơ đồ C1/C2 phản ánh trung thực **nguyên mẫu chạy cục bộ `127.0.0.1:5000`**, không ghi khống HTTPS. Khi đưa lên sản xuất (Slide 12), hệ thống sẽ chạy sau **Nginx HTTPS/TLS + Gunicorn + `SESSION_COOKIE_SECURE=True` + CSRF token + Redis rate limiting**. |
| **7** | **How do you prevent malicious users from spamming fake reports to defame an innocent person's phone number?** | Three defense-in-depth controls protect integrity: **(1) Mandatory Moderation Gate** — every submitted report enters `status = 'pending'`, and `POST /lookup-phone` queries **strictly `status = 'approved'`** (verified in `TC-08` & `TC-11`); **(2) Duplicate Blocking** — normalized `text_hash` prevents repeat submissions with **`HTTP 409 Conflict`** (`TC-13`); and **(3) Anti-Flood Throttling** — per-IP sliding-window rate limiting caps `/report` at `10 req/min` (**`HTTP 429`**, `TC-15`). | Ba lớp bảo vệ: **(1) Kiểm duyệt bắt buộc** — báo cáo mới luôn ở `pending`, API tra cứu chỉ đếm `approved` (`TC-08`, `TC-11`); **(2) Chặn gửi trùng** — băm `text_hash` sau chuẩn hóa trả **`HTTP 409`** (`TC-13`); **(3) Chống spam tự động** — giới hạn `10 báo cáo/phút/IP`, vượt ngưỡng trả **`HTTP 429`** (`TC-15`). |
| **8** | **Why keep `/scan-url` and `/scan-file` routes in `app.py` if they are not implemented?** | **Fail-closed security engineering.** Returning a mock `SAFE` verdict on an unimplemented scanner would create dangerous false assurance for end users. Instead, both endpoints remain explicitly defined as Phase 2 placeholders returning standard **`HTTP 501 Not Implemented`** (`status = NOT_IMPLEMENTED`, verified by `TC-16`). Safe URL/APK inspection requires isolated sandboxing, redirect-chain resolution, and WHOIS/SSL verification (Slide 12) to avoid SSRF and malware-execution risks on the web host. | **Nguyên tắc an toàn fail-closed.** Nếu trả về giả định `SAFE` cho tính năng chưa hoàn thiện sẽ gây nguy hiểm cho người dùng. Hai route giữ vai trò giao diện giai đoạn 2 và trả tường minh chuẩn **`HTTP 501 Not Implemented`** (`TC-16`). Quét URL/file an toàn đòi hỏi worker cách ly (sandbox) để tránh rủi ro SSRF hoặc thực thi mã độc trực tiếp trên máy chủ web (Slide 12). |
