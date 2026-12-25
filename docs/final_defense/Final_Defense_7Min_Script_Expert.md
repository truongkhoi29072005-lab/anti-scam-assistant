# Final Defense Expert Speaking Script, 22-Error Checklist & 16 Q&A Playbook (7 Minutes — HUTECH + JoyBell Edition)

- **Project:** Anti-Scam Assistant — Self-Hostable Vietnamese Scam Detection · Zero-Cloud Privacy · Verified Phone Lookup
- **Student:** Le Truong Khoi — Student ID `2380614604` (Class `23DTHQA3`, Major: Information Technology)
- **Supervisor:** **Dr. Nguyen Quang Trung** — Ho Chi Minh City University of Technology (HUTECH)
- **Final Report Reference:** `docs/week15_submission/CMP436_LeTruongKhoi_NguyenQuangTrung.pdf` (62 pages, 45-page main body, December 2026)
- **Interactive Offline HTML Deck:** `docs/final_defense/html_slides/index.html` + Dual-Screen Console `docs/final_defense/html_slides/presenter.html`
- **Backup PowerPoint / PDF:** `docs/final_defense/AntiScam_Final_Defense_LeTruongKhoi.pptx` & `AntiScam_Final_Defense_LeTruongKhoi.pdf` (**13 Main Slides + 3 Q&A Appendices: Slides 14–16**)

---

## 1. Exact 5-Block 07:00 Time Budget (HUTECH + JoyBell "7 Phút Sinh Tử")

| Block | Time Window | Duration | Slides | Engineering & Storytelling Focus |
| --- | :---: | :---: | :---: | --- |
| **1. 2-Hour Scam Hook, NCA 2024 & Fair Gap** | `0:00 – 1:25` | `1:25` | Slides 1 – 3 | 2-hour bank/police panic hook (35s), 3 NCA 2024 stats & 3 bottlenecks (25s), fair strengths+gaps survey (25s) |
| **2. Zero-Cloud Trust Pillars & Use Case** | `1:25 – 2:10` | `0:45` | Slides 4 – 5 | *Trust Architecture* (`Inspect-and-Forget`) + Week 0 Web App rationale + Use Case 4 gold Demo flows |
| **3. C4 Architecture (C1 → C2 → C3)** | `2:10 – 3:15` | `1:05` | Slides 6 – 8 | Self-hostable Zero-Cloud C1, 4-layer C2 (`~2 ms`), C3 Normalizer + 4 parallel detectors (`~1.7–2.2 ms`) |
| **4. Live Demo (3 Contrasting Scenarios)** | `3:15 – 5:25` | `2:10` | Slide 9 (Browser) | Point at flow bar first → 3 scenarios (~45s / ~30s / ~55s); **hard stop at `01:35` left** |
| **5. Stack/OWASP, Wilson CI, Limits & 3-Piece Close** | `5:25 – 7:00` | `1:35` | Slides 10 – 13 | Stack + ownership split, `24/24 PASS` + `TEST_B` Wilson 95% CIs, 4 limits → 3-piece closing |
| **On-Demand Appendices** | *Q&A only* | — | Slides 14 – 16 (`E`/`D`/`M`) | Slide 14 ERD (`E`), Slide 15 Data & Anti-Leakage (`D`), Slide 16 ML & Error Analysis (`M`) |

---

## 2. Slide-by-Slide Bilingual Script (`0:00 → 7:00` · ~140 wpm)

> **Core Thesis (Resolving the Trust Paradox):** Never ask users to trust a promise—let them verify **three architectural guarantees**: **Zero-Cloud** (`<15 MB` CPU model, `0` external AI calls), **Inspect-and-Forget** (drop raw check text from RAM after `~2 ms`, persist only keyed `HMAC-SHA256` & `<PHONE>`), and **Self-Hostable** (deployed on-premise by universities, banks, or enterprises behind Nginx HTTPS—or packaged on-device).

---

### Slide 1 — Cover: ANTI-SCAM ASSISTANT (`0:00 – 0:35` · 35s · Remaining `06:25`)

- **Tiếng Việt (Tình huống 2 tiếng):**
  > "Thưa quý thầy cô, giả sử người thân mình bất ngờ nhận tin nhắn giả **Công an hoặc ngân hàng**, dọa khóa tài khoản và ép bấm đường dẫn lạ **trong vòng 2 tiếng**. Lúc hoảng loạn không biết thật hay giả, họ thường hỏi người xung quanh, tra Google hay dán lên các trang web lạ — nhưng vừa mất thời gian, vừa dễ lộ thông tin nhạy cảm. *(Ngừng 1 nhịp)* Em là **Lê Trường Khôi**, lớp 23DTHQA3, dưới sự hướng dẫn của **Tiến sĩ Nguyễn Quang Trung**. Hôm nay em trình bày **Anti-Scam Assistant** — công cụ kiểm tra tin nhắn lừa đảo tiếng Việt trong **khoảng 2 mili-giây**, chỉ rõ chiêu trò, **không đẩy dữ liệu sang AI ngoài hay lưu tin kiểm tra gốc**, và chỉ cảnh báo số điện thoại đã kiểm duyệt."
- **English Equivalent:**
  > "Good morning, Committee members and Dr. Nguyen Quang Trung. Imagine a family member suddenly receiving a fake police or bank SMS threatening to lock their account unless they click an unfamiliar link within 2 hours. In panic, people ask friends, Google it, or paste it onto unknown websites—wasting time and risking sensitive data leaks. I am **Le Truong Khoi** (23DTHQA3). **Anti-Scam Assistant** scans Vietnamese scam messages locally in **around 2 milliseconds**, explains manipulation tactics, never sends data to external AI or stores raw check text, and warns only on admin-verified phone numbers."

---

### Slide 2 — `18,900B VND Lost — Static Filters Miss Evasion & Cloud AI Leaks SMS` (`0:35 – 1:00` · 25s · Remaining `06:00`)

- **Tiếng Việt:**
  > "Tình huống vừa rồi không hề hiếm — theo khảo sát **NCA 2024**, lừa đảo trực tuyến gây thiệt hại **18.900 tỷ đồng**, cứ **220 người dùng smartphone có 1 nạn nhân**, và hơn **62%** đúng là giả mạo ngân hàng hoặc công an. Người dùng vướng 3 nút thắt: kẻ gian tách **O.T.P**, đổi **kh0a**, dùng tên miền trần vượt bộ lọc tĩnh; dán SMS ngân hàng lên web/AI bên thứ ba dễ lộ dữ liệu; và danh sách SĐT chưa kiểm duyệt dễ vu khống oan."
- **English Equivalent:**
  > "That scenario is far from rare—per the 2024 NCA survey, online scams caused **VND 18,900 billion** in losses, hit **1 in 220** smartphone users, and over **62%** impersonated banks or police. Three bottlenecks persist: split `O.T.P`, `kh0a`, and bare domains bypass static filters; pasting bank SMS onto third-party web/AI services risks leaks; and unmoderated phone lists risk false defamation."

---

### Slide 3 — `Existing Tools Excel Narrowly Yet Miss Self-Hosted Vietnamese NLP` (`1:00 – 1:25` · 25s · Remaining `05:35`)

- **Tiếng Việt:**
  > "**Zalo & Messenger** cảnh báo chat tốt, nhưng đóng kín, không quét SMS ngoài; **Chống Lừa Đảo** mạnh kho URL xác minh, chưa phân tích tiếng Việt lách chữ; **Truecaller** mạnh nhận diện cuộc gọi, thiếu kiểm duyệt trước cảnh báo. Đồ án lấp khoảng trống: NLP tiếng Việt **tự host**, giải thích chiêu trò và duyệt SĐT."
- **English Equivalent:**
  > "Existing tools each excel narrowly: Zalo and Messenger provide strong in-app chat alerts but remain closed ecosystems; ChongLuaDao excels at verified URL databases yet omits obfuscated Vietnamese text NLP; Truecaller provides crowd caller ID without pre-alert moderation. Our system bridges this gap with channel-agnostic, self-hostable Vietnamese NLP, tactic XAI, and moderated HMAC lookup."

---

### Slide 4 — `Trust Architecture, Not Promises: 3 Verifiable Security Pillars` (`1:25 – 1:55` · 30s · Remaining `05:05`)

- **Tiếng Việt:**
  > "Thay vì gắn chặt vào tiện ích trình duyệt hay Telegram Bot dễ lệ thuộc nền tảng, em chọn Web App độc lập để người dùng chủ động dán tin từ bất kỳ kênh nào, dựa trên **3 trụ kiến trúc**: **Hybrid v2.2** khử lách chữ, 4 cụm hành vi + ML v2 giải thích chiêu trò; **Inspect-and-Forget** không gọi AI ngoài (`<15 MB`), hủy tin gốc sau **khoảng 2 ms**, lưu keyed **HMAC-SHA256** & **&lt;PHONE&gt;**; và **Duyệt mới cảnh báo** chặn trùng `409`, `/admin` khóa CSRF `403`."
- **English Equivalent:**
  > "Rather than locking into a browser extension or Telegram Bot tied to one platform, we chose a channel-agnostic Web App built on three verifiable pillars: **Hybrid Engine v2.2** normalizes evasion and explains domains and tactics; **Inspect-and-Forget** makes zero external AI calls (`<15 MB` CPU), drops raw check text after `~2 ms`, and stores only keyed `HMAC-SHA256` and `<PHONE>`; and **Moderated Alerts** combine `HTTP 409` deduplication with CSRF-guarded `/admin` review (`HTTP 403`)."

---

### Slide 5 (⭐) — `Use Case: 2 Actors, 8 Functions — 4 Gold Flows Anchor Our Demo` (`1:55 – 2:10` · 15s · Remaining `04:50`)

- **Tiếng Việt:**
  > "*(Bước 1)* Sơ đồ Use Case gồm **2 vai trò** và **8 chức năng** hoàn chỉnh. *(Bước 2 sáng 4 ô vàng)* Demo chạy khép kín đúng **4 ô vàng**: kiểm tra tin → báo cáo ẩn danh → duyệt `/admin` → tra SĐT đã xác minh."
- **English Equivalent:**
  > "Figure 3.1 maps 2 actors and 8 implemented use cases. The 4 gold-bordered flows define our closed-loop Live Demo: scan message, submit anonymized report, approve on `/admin`, and look up verified phone."

---

### Slide 6 (⭐) — `C1 Context: Offline Zero-Cloud Prototype, Ready to Self-Host` (`2:10 – 2:25` · 15s · Remaining `04:35`)

- **Tiếng Việt:**
  > "Ở **C1**, nguyên mẫu hôm nay chạy cục bộ `127.0.0.1:5000` qua HTTP, **0 gọi AI ngoài**. Ra thực tế, người dân không tự cài Python — **trường học, ngân hàng, doanh nghiệp** tự host sau **Nginx HTTPS** hoặc đóng gói chạy ngay trên thiết bị."
- **English Equivalent:**
  > "At C1, our prototype runs locally at `127.0.0.1:5000` over HTTP with zero external AI calls. In real-world deployment, end users do not install Python—schools, banks, and enterprises self-host it behind Nginx HTTPS or package it on-device."

---

### Slide 7 (⭐) — `C2 Container: 4 Flat Layers Keep Inference Around ~2 ms` (`2:25 – 2:45` · 20s · Remaining `04:15`)

- **Tiếng Việt:**
  > "**C2** tách 4 tầng phẳng có nhãn động từ + giao thức: Web gọi **Flask** qua JSON xử lý auth, CSRF và HMAC; Flask gọi trực tiếp **Hybrid Engine** trong Python giữ độ trễ **khoảng 2 mili-giây**; dữ liệu ẩn danh lưu vào **PostgreSQL** qua SQL tham số hóa."
- **English Equivalent:**
  > "C2 separates four flat containers: Web Frontend calls the Flask API over JSON/HTTP for auth, CSRF, and keyed HMAC; Flask invokes the Hybrid Engine in-process in Python to keep inference around `~2 ms`; and PostgreSQL stores anonymized records via parameterized SQL."

---

### Slide 8 (⭐) — `C3 Engine: Normalizer + 4 Parallel Detectors in ~1.7–2.2 ms` (`2:45 – 3:15` · 30s · Remaining `03:45`)

- **Tiếng Việt:**
  > "Bên trong **C3** gồm 3 tầng: **Normalizer** gỡ `O.T.P`, `kh0a` nhưng giữ nguyên tên miền; **4 bộ song song** gồm soi tên miền giả VN, **Safe-Context Guard** (lookbehind 22 ký tự) giữ OTP thật, 4 cụm hành vi và **Calibrated ML v2** ngưỡng `0.35`; cuối cùng **Aggregator** trả điểm rủi ro và lời khuyên trong **1,7–2,2 mili-giây** CPU."
- **English Equivalent:**
  > "Inside C3, three stages execute sequentially: Text Normalizer deobfuscates `O.T.P` and `kh0a` while preserving URL spans; four parallel detectors combine Vietnamese domain whitelisting, a 22-char negation Safe-Context Guard, 4 behavioral clusters, and Calibrated ML v2 (`@ 0.35`); and Decision Aggregator fuses risk, tactics, and advice in `~1.7–2.2 ms` on CPU."

---

### Slide 9 — `Live Demo: 3 Real Scenarios From Message Scan to Verified Alert` (`3:15 – 5:25` · 130s · **Hard Stop at `01:35` Left**)

> **3 JoyBell Live Demo Rules:** (1) Point at the top 3-step horizontal flow bar **before** `Alt+Tab` to the pre-opened projector browser (`127.0.0.1:5000` & `/admin`); (2) Narrate continuously while clicking—never go silent; (3) Zoom into verdict/OTP areas with `Win + '+'` (`Win + Esc` to exit). If anything fails, open the Offline Backup Modal (`6 screenshots + local video`).

1. **Scenario 1 · 3-Case Scan (`~45s`):** Real bank OTP (*"Không chia sẻ cho ai"*) → **SAFE (10/100)**; fake Police VNeID + bare domain `vneid-xacminh.xyz` → **DANGER** with spoofed domain & tactics; split evasion `O.T.P / kh0a` → **DANGER**.
2. **Scenario 2 · Privacy Report (`~30s`):** Submit scam message with real phone → `HTTP 201`, auto-masked `<PHONE>`, `pending`; repeat identical submission → immediately blocked via **`HTTP 409`** (`keyed HMAC text_hash`).
3. **Scenario 3 · Anti-Defamation & Lookup (`~55s`):** Look up `0974 815 293` while still `pending` → **0 alerts** (proving anti-defamation) → switch to pre-logged-in `/admin` tab (mutating calls carry `X-CSRF-Token`) and click **Approve** on the BIDV report → re-lookup `0974 815 293` → immediately shows **1 Verified Banking Scam alert** via keyed `HMAC-SHA256`.

---

### Slide 10 — `Lightweight Stack & 3 OWASP Layers Protect Privacy and /admin` (`5:25 – 5:50` · 25s · Remaining `01:10`)

- **Tiếng Việt:**
  > "Chọn **Flask, LinearSVC `<15 MB`, PostgreSQL, Vanilla JS** vì gọn nhẹ. Trên nền đó, em tự xây **Anti-Evasion v2.2** và **3 lớp OWASP**: keyed **HMAC-SHA256** cả tin lẫn SĐT kèm `<PHONE>` và khóa `.env`; `/admin` khóa bằng Werkzeug băm muối, `HttpOnly/Lax` và **X-CSRF-Token** (`403`); chống lạm dụng bằng SQL `%s`, `escapeHtml()`, rate limit `429`, chặn trùng `409` và đóng an toàn `501`."
- **English Equivalent:**
  > "We selected Flask, LinearSVC (`<15 MB`), PostgreSQL, and Vanilla JS for lightweight CPU performance. On that base, we self-built Anti-Evasion v2.2 and 3 OWASP layers: keyed `HMAC-SHA256` + `<PHONE>` + `.env` isolation; Werkzeug salted auth + `HttpOnly/SameSite=Lax` + `X-CSRF-Token` (`403`); and parameterized `%s` SQL, `escapeHtml()`, IP rate limits (`429`), deduplication (`409`), and fail-closed `HTTP 501` stubs."

---

### Slide 11 — `99.2% Blind Precision (1 FP/32) · 24/24 Automated Tests Pass` (`5:50 – 6:15` · 25s · Remaining `00:45`)

- **Tiếng Việt:**
  > "`test_full_system.py` đạt **24/24 PASS** (gồm CSRF `TC-24` và **6/6** lách chữ). Đo mù một lần trên **TEST_B** (178 tin MXH): **Precision 99,2%** (nhầm **1/32 tin thường**), **F1 91,1%** trong **2,18 mili-giây**. Em gắn **Wilson 95% CI** để minh bạch cỡ mẫu nhỏ (Specificity **96,9%** `[84,3–99,5%]`). Trên `TEST_C` đạt **97,1%** (`0 FP`, `1,62 ms`), `test_v2` đạt **92,9%** (`1,75 ms`)."
- **English Equivalent:**
  > "`test_full_system.py` passes **24/24 automated tests** (including `TC-24` CSRF `403` and `6/6` anti-evasion checks). On untouched blind holdout **TEST_B** (`n=178`), frozen v2.2 achieves **99.2% Precision** (`1 FP / 32 normal`), **91.1% F1** at **`2.18 ms`**, reported with exact **95% Wilson CIs** (`Prec 95.6–99.9%`, `Spec 96.9% [84.3–99.5%]`, `Rec 84.3% [77.5–89.3%]`). Iterative splits reach **97.1% F1** on `TEST_C` (`0 FP`, `1.62 ms`) and **92.9% F1** on `test_v2` (`1.75 ms`)."

---

### Slide 12 — `4 Honest Limitations Define Our Next Production Milestones` (`6:15 – 6:40` · 25s · Remaining `00:20`)

- **Tiếng Việt:**
  > "4 hạn chế hiện tại định hướng 4 mốc tiếp theo: tập mù mới **32 tin thường** → mở rộng tập mù và Hard Negatives; **Recall 84,3%** tin không link → thêm **PhoBERT / LLM cục bộ** tầng 2; HTTP cục bộ và RAM → **On-prem Nginx HTTPS, xoay vòng khóa, Redis**; dán chữ và tuyến `501` → **OCR ảnh chụp** và sandbox URL/tệp."
- **English Equivalent:**
  > "Four honest limitations map 1-to-1 to our production roadmap: expand beyond `TEST_B`'s 32 normal samples with Hard Negatives; add a 2nd-stage PhoBERT or local LLM verifier for `84.3%` link-free recall; deploy on-premise behind Nginx HTTPS with HMAC key rotation and Redis; and add Vietnamese screenshot OCR plus sandboxed `/scan-url` and `/scan-file` workers."

---

### Slide 13 — `THANK YOU & Q&A — Inspect Locally, Forget Raw Data` (`6:40 – 7:00` · 20s · Remaining `00:00`)

- **Tiếng Việt (3-Piece Closing):**
  > "**Đã làm:** **99,2% Precision tập mù** (~**2,18 ms**), **không gửi dữ liệu ra AI ngoài, không lưu tin nhắn kiểm tra gốc hay SĐT thô**, **24/24 PASS** cùng 3 chứng chỉ AWS (100h). **Còn yếu:** Recall **84,3%** tin không link, mẫu thường nhỏ (32), bản HTTP cục bộ. **Bước tiếp:** PhoBERT/LLM cục bộ, On-prem HTTPS/Redis, OCR và sandbox. *(Ngừng 1 nhịp)* Em cảm ơn quý thầy cô và mời phản biện ạ!"
- **English Equivalent:**
  > "**Delivered:** `99.2%` blind precision (`~2.18 ms`), zero cloud AI calls, zero raw check text or raw phone numbers stored, `24/24 PASS` and 3 AWS Academy certificates (`100 hrs`). **Honest limit:** `84.3%` recall on link-free conversational scams, `n=32` blind normal subgroup, local HTTP prototype. **Next step:** 2nd-stage PhoBERT/local LLM, on-prem Nginx HTTPS & Redis, screenshot OCR & sandbox. Thank you, and I welcome your questions."

---

### Slide 14 (Appendix `E` — Q&A Only) — `Appendix ERD: 4 Normalized Tables Store Zero Raw Phone or Check Text`

Four normalized PostgreSQL tables in `anti_scam`: `scam_categories` (6 seeded Vietnamese classes), `checks` (keyed `HMAC-SHA256 text_hash`, risk score/level, `predicted_category_id FK`, `latency_ms` — zero raw check text), `reports` (keyed `HMAC-SHA256 text_hash`, `<PHONE>`-masked `masked_text`, indexed keyed `HMAC-SHA256 phone_hmac`, `category_id FK`, `status CHECK`, `reviewed_at` — zero raw phone numbers), and `admins` (unique `email`, salted Werkzeug `password_hash`, `role`).

### Slide 15 (Appendix `D` — Q&A Only) — `Appendix Data: 7,099 → 3,057 Clean Samples With 0% Cross-Split Leakage`

Verified from `dataset_v2/dataset_v2_stats.json`: audit of `dataset_v1` caught `<NUMBER>` artifact skew (`0.00%` TRAIN vs `56.23%` `TEST_D`); filtered `7,099 → 3,057` real Vietnamese messages (dropped `4,479` Kaggle translations, `15` promo/spam, `48` `TEST_C` overlaps; `0%` synthetic; `+0` crawled news quotes) + added `500` short casual VN chats (`train_v2` only) fixing `TC-01`. Exact split counts (`seed=42`, `0%` overlap): `train_v2` `2,289` (`480/1,809`), `val_v2` `384` (`103/281`, tuned threshold `0.35`, `Val F1 = 96.52%`), `test_v2` `384` (`103/281`), `TEST_C Real` `50` (`35/15`), `TEST_B Blind` `178` (`146/32`).

### Slide 16 (Appendix `M` — Q&A Only) — `Appendix ML: Evolution, Confusion Matrices & Representative Error Cases`

Pipeline: `TF-IDF (char_wb, n-gram 2–5, sublinear_tf)` + `LinearSVC (class_weight='balanced')` + `CalibratedClassifierCV (cv=3)` @ `0.35`. Four-version progression (`TEST_C` / `test_v2`): `Hybrid v1` (`61.1%` / `35.4%`, `209 FP`) → `ML v2 Only` (`88.9%` / `94.2%`, `7 FP`) → `Hybrid v2 OR` (`88.9%` / `64.1%`, `107 FP`) → `Anti-Evasion v2.2` (`97.1%` `0 FP` / `92.9%` `10 FP`). Blind holdout `TEST_B` (`n=178`) contrast & confusion matrices (`TP/TN/FP/FN`): **`TEST_B` ML v2 Only** reaches `Acc 82.58%`, `Prec 99.15%`, `Rec 79.45%`, `Spec 96.88%`, **`F1 88.21%`** (`116/31/1/30`, `2.05 ms`), whereas **`TEST_B` Anti-Evasion v2.2** improves to **`F1 91.11%` (`+2.90 pp`)**, `Rec 84.25%` (`+7` scams caught: `123/31/1/23`) with zero added FPs (`1 FP/32`, `2.18 ms`); `TEST_C` `33/15/0/2`; `test_v2` `98/271/10/5`. Real `TEST_B` errors: FP *"Review laptop cho sinh viên CNTT"* (`WARNING 55`, n-gram skew on *sinh viên*) and FN *"Làm online lương 1000k mỗi ngày không cần kinh nghiệm"* (`SAFE 10`, link-free lure → 2nd-stage PhoBERT/Local LLM). Drift loop: `/report (<PHONE>) → /admin Approve → export_approved_reports.py (CSV) → Retrain & Re-tune on val_v2`.

---

## 3. Top 16 Hardest Committee Q&A Playbook

> **Q&A Golden Rule:** Listen fully → Lead with the direct answer in sentence 1 → If asked about out-of-scope features (OCR, sandboxed URL/file scanning, `/admin/login` rate limiting, phone appeal workflow), state directly: *"Phần này em chưa triển khai trong bản hiện tại, em ghi nhận để bổ sung vào lộ trình."*

| # | Hard Committee Question | Concise Expert Answer (~20–30s) |
| :-: | --- | --- |
| **1** | **Tại sao dùng Keyed `HMAC-SHA256` cho cả `text_hash` lẫn `phone_hmac`? Lộ DB thì sao?** | SĐT VN 10 số (`< 10^9`) và SMS mẫu ngắn có entropy thấp — SHA-256 trần không khóa có thể bị dò từ điển offline trong vài giây nếu lộ DB. Keyed `HMAC-SHA256` (RFC 2104) với khóa bí mật giữ riêng trong `.env` (`TEXT_HMAC_SECRET`, `PHONE_HMAC_SECRET`) khiến bảng băm vô nghĩa nếu thiếu khóa server. *(Bấm `E` chiếu ERD)* |
| **2** | **Tại sao không gọi ChatGPT API hay chạy thẳng PhoBERT thay vì Luật + LinearSVC?** | 3 lý do: (1) Riêng tư — gửi SMS ngân hàng ra API đám mây trái mục tiêu Zero-Cloud; (2) Tốc độ — chạy CPU thường chỉ `~1,62–2,18 ms` (`< 15 MB`), không cần GPU; (3) Giải thích được (XAI) — chỉ rõ tên miền giả & chiêu trò. PhoBERT/LLM cục bộ được định vị làm tầng kiểm tra bậc 2 cho tin hội thoại không link (`84,3%` recall). |
| **3** | **Vì sao `TEST_B` Recall (`84,3%`) thấp hơn `test_v2` (`95,2%`)? Sao vẽ thanh Wilson 95%?** | `test_v2` là tập phát triển lặp nên lạc quan hơn; `TEST_B` là 178 tin MXH đóng băng chấm mù 1 lần duy nhất. Vì `TEST_B` chỉ có 32 tin thường (`1 FP`), báo cáo đầy đủ **Wilson 95% CI** (`Prec 95,6–99,9%`, `Spec 96,9% [84,3–99,5%]`, `Rec 77,5–89,3%`) giúp minh bạch độ bất định thay vì giấu cỡ mẫu nhỏ. |
| **4** | **Đã bật `SameSite=Lax` cho cookie Admin rồi, thêm `X-CSRF-Token` làm gì?** | Theo OWASP CSRF Cheat Sheet, `SameSite=Lax` chỉ giảm thiểu một phần (vẫn hở với subdomain cùng site hoặc trình duyệt cũ). Khi login `/admin`, server cấp token 256-bit trong session và bắt buộc gửi header `X-CSRF-Token`, so sánh hằng thời gian bằng `hmac.compare_digest` — thiếu/sai trả **`HTTP 403`** (`TC-24`). |
| **5** | **C1/C2 dùng HTTP có mất an toàn không? Sao `/scan-url` và `/scan-file` trả `HTTP 501`?** | Ra Internet bắt buộc HTTPS/TLS — ghi `[HTTP]` để sơ đồ trung thực 100% với bản cục bộ `127.0.0.1:5000`; lên sản xuất đặt sau Nginx TLS + `SESSION_COOKIE_SECURE=True`. Còn `/scan-url` & `/scan-file` trả `HTTP 501` theo nguyên tắc fail-closed thay vì báo `SAFE` giả mạo khi chưa có sandbox chống SSRF/mã độc (`TC-16`). |
| **6** | **Anti-Evasion v2.2 & Safe-Context Guard xử lý `O.T.P`, `kh0a`, `vneid-xacminh[.]xyz` thế nào mà không báo nhầm OTP thật?** | Chuẩn hóa theo thứ tự chặt: NFC → xóa zero-width → bảo vệ vùng URL → ghép ký tự tách (`O.T.P`, `v_c_b`, `n g a n h a n g`) → giải leetspeak chỉ trên token có chữ cái (`kh0a → khoa`) → bản ASCII. Safe-Context Guard dùng Lookbehind phủ định 22 ký tự (`"khong "`, `"tuyet doi khong "`) và tự tắt ngay nếu xuất hiện link lạ hoặc yêu cầu đòi tiền/OTP → giảm FP `test_v2` từ `107 → 10`, `TEST_C` `0 FP`, `TEST_B` `1 FP/32`. |
| **7** | **Chống spam báo cáo giả vu khống SĐT vô tội & xử lý Cold Start của tra cứu cộng đồng ra sao?** | 3 lớp bảo vệ: (1) Kiểm duyệt bắt buộc (`reports` mặc định `pending`, `/lookup-phone` chỉ đếm `approved`, `TC-08`/`TC-11`); (2) Chặn trùng keyed HMAC (`HTTP 409`, `TC-13`); (3) Rate limit `10 req/phút/IP` (`HTTP 429`, `TC-15`). Hạn chế Cold Start được thừa nhận thẳng ở Mục 4.2: độ phủ tra cứu tăng dần theo báo cáo duyệt, còn Tính năng #1 bảo vệ tức thì trên mọi tin nhắn. |
| **8** | **Tình huống sinh viên gia sư mất 58,385 triệu đồng (Mục 2.1.2) liên quan gì đến thiết kế hệ thống?** | Kẻ gian không dùng 1 mẫu cố định mà chuyển pha từ Job Scam sang giả giao dịch ngân hàng, dụ OTP rồi ép vay tín dụng `58,385` triệu đồng. Điều này chứng minh luật 1 từ khóa thất bại — nên em thiết kế **4 cụm hành vi kết hợp** (mạo danh + tạo áp lực + dẫn dụ/đòi OTP/tiền) kèm giải thích chiêu trò tâm lý. |
| **9** | **3 chứng chỉ AWS Academy (`100` giờ) đóng góp cụ thể gì cho nguyên mẫu chạy local này?** | Cloud Security Foundations (20h), Cloud Foundations (20h) và Cloud Architecting (60h, tổng `100` giờ) định hình 3 quyết định kiến trúc: (1) Data Protection at Rest (keyed `HMAC-SHA256`, `.env` isolation); (2) Least-Privilege Access Control (tách bảng `/admin` băm muối, `HttpOnly/Lax` + `X-CSRF-Token`); (3) Kiến trúc C2 tách tầng sẵn sàng gắn Nginx TLS, xoay vòng khóa & Redis. |
| **10** | **Dữ liệu `dataset_v2` được lọc sạch thế nào để chống rò rỉ dữ liệu, và vì sao chọn ngưỡng `0,35`?** | Từ `7.099` dòng nguồn thô, loại toàn bộ `4.479` dòng dịch máy Kaggle, lọc sạch spam quảng cáo và loại `48` mẫu trùng `TEST_C` → còn **`3.057` mẫu Việt Nam sạch** (`train 2.289 / val 384 / test_v2 384`, `seed=42`, `0%` rò rỉ). Giữ nguyên TF-IDF + LinearSVC, F1 trên `test_v2` tăng từ `34,5%` (v1) lên `94,2%` (v2). Ngưỡng `0,35` chọn trên `val_v2` (`Val F1 = 96,52%`) rồi đóng băng trước khi chấm mù `TEST_B`. |
| **11** | **Anti-Evasion v2.2 kết hợp Luật + Học máy theo cơ chế gì (thay phép OR cũ)? Xoay vòng khóa HMAC trên sản xuất ra sao?** | Anti-Evasion v2.2 thay phép OR từ khóa tĩnh cũ (vốn gây `107 FP` trên `test_v2`) bằng cơ chế phối hợp 3 lớp: **4 cụm hành vi kết hợp + Safe-Context Guard có Lookbehind phủ định 22 ký tự bảo vệ OTP thật + Calibrated ML v2 @ `0.35`** (giảm FP từ `107 → 10` và đẩy `TEST_C` lên `97,1%` F1). Trên production, xoay vòng `TEXT_HMAC_SECRET` / `PHONE_HMAC_SECRET` dùng cơ chế **dual-key** (kiểm tra song song khóa mới & cũ trong giai đoạn chuyển tiếp rồi re-hash theo lịch). |
| **12** | **Tại sao trên `test_v2`, Anti-Evasion v2.2 (F1 `92,9%`) thấp hơn ML v2 Only (`94,2%`)? Thêm tầng luật để làm gì?** | Trên `test_v2` (384 mẫu cùng phân phối huấn luyện), `ML v2 Only` nhỉnh hơn nhẹ (`94,23%` vs `92,89%` do luật thêm 3 FP, giữ nguyên Recall `95,15%`). **Nhưng trên tập mù ngoài phân phối `TEST_B` (`n=178`), hệ lai `Anti-Evasion v2.2` vượt rõ `ML v2 Only`: F1 tăng từ `88,21%` lên `91,11%` (`+2,90 điểm %`), Recall tăng từ `79,45%` lên `84,25%` (bắt thêm `7` tin lừa đảo: `123` vs `116 TP`) mà giữ nguyên `1 FP/32` (`Spec 96,88%`, `2,18 ms` vs `2,05 ms`).** Đồng thời trên `TEST_C` kéo F1 từ `88,89%` lên `97,06%` (`0 FP`), chặn tên miền giả mới, đạt `6/6` ca lách chữ `EV-01..EV-06` và cung cấp giải thích chiêu trò XAI cho người dùng cuối. *(Bấm `M` chiếu Phụ lục ML)* |
| **13** | **`TEST_B` có 82% tin lừa đảo (`146/178`); ra đời thực tin thường nhiều hơn thì Precision có còn `99,2%` không?** | Dạ không ạ — theo định lý Bayes, khi tỷ lệ tin lừa đảo ngoài đời thực thấp (vd `5%`), với tỷ lệ báo nhầm `~3,1%` (`1 FP / 32`), Precision thực tế giảm còn khoảng `~59%`. Vì vậy em không chỉ nêu Precision `99,2%`, mà báo cáo kèm **`Specificity 96,9% [Wilson 95% CI: 84,3–99,5%]`** (không phụ thuộc tỷ lệ lớp) và đặt mở rộng mẫu tin thường + Hard Negatives làm ưu tiên #1 ở Slide 12. |
| **14** | **Ở Slide 1 em nói người dùng sợ dán lên trang web lạ vì dễ lộ dữ liệu — vậy tại sao họ lại tin dùng web của em?** | Em không đòi người dùng tin lời hứa — em thiết kế 3 tầng kiến trúc kiểm chứng được: **(1) Zero-Cloud** — mô hình LinearSVC + luật `< 15 MB` chạy CPU nội bộ, `0` gọi AI đám mây; **(2) Inspect-and-Forget** — văn bản kiểm tra hủy ngay khỏi RAM sau `~2 ms`, DB chỉ lưu keyed `HMAC-SHA256` & `<PHONE>`; **(3) Self-Hostable** — người dân không tự cài Python mà nhà trường, ngân hàng, doanh nghiệp tự triển khai nội bộ sau Nginx HTTPS hoặc đóng gói chạy ngay trên thiết bị (On-device). |
| **15** | **Đề cương Week 0 đề xuất làm Browser Extension/Telegram Bot, dùng LLM và demo giả mạo người thân — sao bản cuối lại chuyển sang Web App + Hybrid LinearSVC?** | Ba quyết định kỹ thuật có chủ đích trong quá trình thực hiện: **(1)** Chuyển sang Web App độc lập nền tảng để không phải xin quyền đọc toàn bộ nội dung chat hay đi qua máy chủ Telegram, đồng thời tích hợp trọn vòng báo cáo ẩn danh, duyệt `/admin` và tra SĐT HMAC; **(2)** Chọn Hybrid Luật + LinearSVC thay vì LLM đám mây để đảm bảo `0` dữ liệu ra ngoài và tốc độ `~2 ms` trên CPU, đặt PhoBERT/Local LLM làm tầng xác minh bậc 2; **(3)** Demo tập trung vào nhóm chiếm `>62%` thực tế Việt Nam (ngân hàng/Công an + lách chữ), còn lừa đảo hội thoại mềm như giả người thân không link được ghi nhận trung thực trong hạn chế Recall `84,3%`. |
| **16** | **Nếu chiêu lừa đảo thay đổi theo thời gian (Data Drift) thì hệ thống cập nhật thế nào? Em kiểm soát overfit ra sao khi không vẽ learning curve?** | Hai cơ chế rõ ràng: **(1)** Chống Data Drift theo vòng lặp có người duyệt — người dùng báo cáo mẫu mới qua `/report` (che `<PHONE>`), quản trị viên duyệt trên `/admin`, chạy `scripts/export_approved_reports.py` xuất CSV sạch bổ sung huấn luyện lại và tinh chỉnh ngưỡng riêng trên `val_v2`; **(2)** Kiểm soát overfit cho LinearSVC điều chuẩn L2 — không chỉ nhìn `val_v2` (`F1 96,5%`) mà đối chiếu tổng quát hóa trên 3 tập hoàn toàn tách biệt: `test_v2` (`92,9%`), `TEST_C` (`97,1%`) và tập mù `TEST_B` (`91,1%` kèm Wilson 95% CI). *(Bấm `M` chiếu Phụ lục ML)* |

---

## 4. Phiếu Tự Soát 22 Lỗi (5 Nhóm A–E — Tích Hợp Sẵn Trong `presenter.html`, Phím `C`)

- **Nhóm A · Câu chuyện & Cấu trúc (1–5):** Ẩn dụ Feynman 25s · Use Case + C1→C2→C3 trước Demo · Khảo sát nêu cả ưu & khuyết · Tách nền tảng vs. tự xây · Kết bài 3 mảnh.
- **Nhóm B · Thiết kế Slide (6–10):** Quy tắc 6×6 · 100% tiêu đề thông điệp · Cỡ chữ ≥28pt / ≥20pt · Sơ đồ C4 có `động từ + [giao thức]` · Không đặt đỏ–xanh lá sát nhau.
- **Nhóm C · Người nói & Nhịp 7 phút (11–14):** Giao tiếp mắt, không đọc slide · Nhấn nhá & ngừng nhịp · Cắt Demo lúc còn `≤ 01:35` · Nhất quán số đo (`~2 ms / 2,18 ms`, không lưu tin gốc & SĐT thô).
- **Nhóm D · Demo & Thiết bị (15–18):** 3 tình huống đối lập · Chỉ thanh sơ đồ luồng trước khi `Alt+Tab` · Vừa bấm vừa nói + `Win + '+'` · Mở sẵn cửa sổ bên màn chiếu (Extend) + Modal dự phòng.
- **Nhóm E · Số liệu & Hỏi đáp Q&A (19–22):** Nêu rõ đo gì · bằng gì · ra bao nhiêu · Minh bạch Wilson 95% CI & hạn chế · Nghe trọn câu hỏi, trả lời thẳng ý chính · Nhận thẳng phần ngoài phạm vi.

---

## 5. Phụ Lục Thực Chiến: 3 Mẫu Test Bất Ngờ (Nếu Hội Đồng Yêu Cầu Gõ Tự Do)

> *(Chỉ dùng trong 3 phút Q&A nếu thầy cô yêu cầu gõ thử tin nhắn ngoài kịch bản — cả 3 tình huống dưới đây đã được chạy kiểm chứng trực tiếp qua `scanner/message_scanner.py`!)*

| # | Kịch bản kiểm thử tự do | Nội dung gõ thử | Kết quả thực tế của hệ thống | Cách giải thích trước Hội đồng |
| :-: | --- | --- | :---: | --- |
| **(a)** | **Tin cực ngắn đời thường** | `Tối nay 7h ra quán cũ nha m` | **`SAFE` (`10/100`)** | Nhờ bổ sung `+500` câu chat đời thường vào `train_v2`, hệ không báo động giả trên tin nhắn ngắn hàng ngày. |
| **(b)** | **Tin viết tắt / tiếng lóng giục chuyển khoản** | `chuyen khoan gap 5tr vao stk nay giup tao, ko kip bi khoa the bay gio` *(hoặc kèm lách chữ: `tk bi kh0a trong 2h, ck gap 5tr hoac gui ma o.t.p xac minh ngay`)* | **`WARNING` (`68/100`)** / **`DANGER` (`85/100`)** | Minh họa ML v2 bắt được câu tiếng lóng không link (`WARNING`), và Hybrid v2.2 bật `DANGER` ngay khi kèm lách chữ `kh0a`/`o.t.p`. *(Lưu ý: nếu viết tắt cực đoan `"ck gap 5tr vao tk nay giup tao, ko kip khoa the bay gio"` thiếu `chuyen khoan`/`stk`/`o.t.p` thì bản hiện tại trả `SAFE 10/100` — có thể dùng để giải thích trung thực giới hạn tiếng lóng siêu ngắn của n-gram!)* |
| **(c)** | **Tin hội thoại mềm không link (giai đoạn 1 gia sư)** | `Chào em, anh có lớp gia sư Toán lớp 7 tuần 3 buổi, học phí 300k/buổi ở quận Bình Thạnh, em nhận được không?` | **`SAFE` (`10/100`)** | Minh họa **trung thực ca `FN`** ở Slide 12: tin nhắn mở đầu hội thoại hoàn toàn hợp lệ về bề mặt ngôn ngữ (chưa có link, chưa đòi OTP/tiền) — đúng lý do cần tầng 2 PhoBERT / Local LLM đa lượt ở lộ trình tiếp theo. |
