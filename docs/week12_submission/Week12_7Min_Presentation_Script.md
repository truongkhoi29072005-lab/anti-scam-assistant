# 7-Minute Trial Defense Presentation Script & Q&A Guide (Week 12)

- **Project:** Anti-Scam Assistant — A Hybrid Rule-Based & Machine Learning System for Vietnamese Scam Detection
- **Student:** Le Truong Khoi — ID `2380614604` (Class `23DTHQA3`)
- **Supervisor:** MSc. Nguyen Quang Trung — Faculty of IT, HUTECH
- **Slide Deck:** `docs/week12_submission/AntiScam_Trial_Defense_LeTruongKhoi.pptx` (13 Main Slides + 1 Q&A Appendix ERD)

---

## 1. 7-Minute Time Allocation (HUTECH Defense Handbook — Part B)

| Presentation Block | Time Window | Duration | Slides |
| --- | :---: | :---: | --- |
| **1. Opening & Problem Statement** | `0:00 – 0:45` | `0:45` | Slides 1 – 2 |
| **2. Target Users, Existing Gap & Proposed Solution** | `0:45 – 2:15` | `1:30` | Slides 3 – 5 |
| **3. Use Case & C4 Architecture (Before Demo)** | `2:15 – 3:45` | `1:30` | Slides 6 – 8 |
| **4. Live Demo of 4 Core Use Cases** | `3:45 – 5:45` | `2:00` | Slide 9 (Live Web App) |
| **5. Tech Stack, Security, Results & Conclusion** | `5:45 – 7:00` | `1:15` | Slides 10 – 13 *(+ Slide 14 Q&A)* |

---

## 2. Slide-by-Slide English Speaking Script (`0:00 → 7:00`)

### Slide 1 — Title Slide (`0:00 – 0:15` · 15s)
> "Good morning, Supervisor and Committee members. My name is Le Truong Khoi from Class 23DTHQA3, Faculty of Information Technology at HUTECH. Today, I am pleased to present my capstone project, **Anti-Scam Assistant** — a hybrid rule-based and machine learning web system for Vietnamese scam detection and verified phone lookup."
- *Gợi ý nhanh (VI):* Chào Thầy/Hội đồng, giới thiệu tên, lớp và tên đề tài.

### Slide 2 — Problem Statement & Value Proposition (`0:15 – 0:45` · 30s)
> "In Vietnam, fraudulent messages impersonating commercial banks, police VNeID notices, and couriers are escalating rapidly. Attackers actively evade basic keyword filters using accentless typing, split characters like `O.T.P` or `v_c_b`, and bare lookalike domains without `http://`. Therefore, our value proposition is clear: **real-time Vietnamese scam message and phone verification with explainable warnings and strict privacy-by-design.**"
- *Gợi ý nhanh (VI):* Nêu thực trạng lừa đảo + chiêu lách luật → chốt 1 câu định vị giải pháp.

### Slide 3 — Target Users & Pain Points (`0:45 – 1:15` · 30s)
> "Our target audience is everyday Vietnamese citizens who receive suspicious SMS, Zalo, and Messenger texts daily. They face three core pain points: first, distinguishing disguised scams under urgent psychological pressure; second, privacy anxiety when pasting personal banking messages or phone numbers into external websites; and third, unmoderated community blacklists that risk false defamation."
- *Gợi ý nhanh (VI):* Đối tượng phổ thông + 3 nỗi đau (khó phân biệt, sợ lộ dữ liệu, thiếu nguồn duyệt uy tín).

### Slide 4 — Existing Solutions & Gap (`1:15 – 1:45` · 30s)
> "Looking at existing solutions, built-in warnings in Zalo and Facebook Messenger only operate within their own closed apps and offer minimal explanation of Vietnamese manipulation tactics. Community platforms like ChongLuaDao and Truecaller excel at URL blacklists and caller IDs, yet lack Vietnamese anti-evasion text NLP. Meanwhile, third-party cloud AI APIs expose raw personal messages externally. Anti-Scam Assistant bridges this exact gap."
- *Gợi ý nhanh (VI):* So nhanh Zalo/Messenger, Chống Lừa Đảo/Truecaller, API ngoài → chốt khoảng trống.

### Slide 5 — Proposed Solution (`1:45 – 2:15` · 30s)
> "Our solution stands on three pillars. First, a **Hybrid Anti-Evasion Engine** combining text deobfuscation, protocol-free domain detection, four behavioral scam clusters across six Vietnamese categories, and calibrated Machine Learning v2 with explainable warnings. Second, **Privacy-by-Design**: logging only `SHA-256` hashes, auto-masking phones to `<PHONE>`, and hashing phone lookups with keyed `HMAC-SHA256`. Third, **Admin Moderation** at `/admin` so only verified reports trigger phone alerts."
- *Gợi ý nhanh (VI):* 3 trụ cột: Engine lai có giải thích, Ẩn danh mặc định, Admin kiểm duyệt.

### Slide 6 (⭐) — System Use Cases (`2:15 – 2:50` · 35s)
> "Before the live demo, here is our System Use Case diagram with two actors—End User and Administrator—and eight use cases. The four gold-highlighted ovals define our live demo scope: **Analyze Scam Message**, **Submit Anonymized Report**, **Review / Approve Reports**, and **Look Up Verified Phone**."
- *Gợi ý nhanh (VI):* Chỉ tay vào 2 vai trò & nhấn mạnh 4 ô viền vàng sẽ demo.

### Slide 7 (⭐) — Architecture: C1 System Context (`2:50 – 3:15` · 25s)
> "At the C1 System Context level, Anti-Scam Assistant runs as a standalone local web system. Both End Users and Administrators interact through their browsers over HTTPS, ensuring raw personal messages never leave the local deployment."
- *Gợi ý nhanh (VI):* Hệ thống chạy độc lập cục bộ, không gửi tin gốc ra ngoài.

### Slide 8 (⭐) — Architecture: C2 Container (`3:15 – 3:45` · 30s)
> "Zooming into C2, the system is structured into four flat containers: a **Web Frontend** in HTML/CSS/JS sending HTTPS/JSON requests to the **Python Flask Backend**, which invokes the **Hybrid Anti-Scam Engine** internally and persists anonymized data to **PostgreSQL** via parameterized `psycopg2` queries."
- *Gợi ý nhanh (VI):* Đọc nhanh luồng 4 container từ Frontend → Flask → Engine & PostgreSQL.

### Slide 9 — Live Demo Walkthrough (`3:45 – 5:45` · 2:00)
*(Switch to live browser at `http://127.0.0.1:5000` and `/admin`)*
- **Step 1 — Analyze Scam Message (`0:40`):**
  > "First, I test a legitimate bank OTP with the security reminder *'Do not share OTP'*. Thanks to our Safe-Context Guard, it returns **SAFE (10/100)** with zero false alarms. Next, I test a fake Police VNeID message containing `vneid-xacminh.xyz` and an obfuscated banking scam with split characters `n g a n  h a n g`, `O.T.P`, and `vcb-xacthuc[.]top`. Both are accurately flagged as **DANGER (95/100)**, highlighting the spoofed domains, psychological tactics, and actionable safety steps."
- **Step 2 — Submit Anonymized Report (`0:30`):**
  > "Second, in the Report tab, I submit a realistic scam containing a mobile phone number. The system returns confirmation with the phone automatically masked to `<PHONE>` in `pending` status. Resubmitting the identical message immediately triggers our `HTTP 409` duplicate guard."
- **Step 3 — Admin Moderation (`0:25`):**
  > "Third, inside the authenticated `/admin` portal, the administrator views live KPI counters, inspects the masked report, and clicks **Approve** to move it to `approved`."
- **Step 4 — Look Up Verified Phone (`0:25`):**
  > "Finally, back in the Phone Lookup tab, the same phone number—which returned zero alerts while pending—now triggers a verified scam category warning matched securely via `HMAC-SHA256`."
- *Gợi ý nhanh (VI):* Bám sát 4 bước thật gọn, không đọc lan man, chỉ thẳng vào `<PHONE>`, `DANGER`, `APPROVED`, `CẢNH BÁO`.

### Slide 10 — Technology Stack & Security Hardening (`5:45 – 6:10` · 25s)
> "Technologically, the platform integrates Python Flask, Scikit-learn (`TF-IDF char_wb + Calibrated LinearSVC`), and PostgreSQL. We implemented and verified five security layers: cryptographic anonymization (`SHA-256`, `<PHONE>`, `HMAC-SHA256`), salted Werkzeug admin auth with `HttpOnly`/`SameSite=Lax` cookies, parameterized SQL with `escapeHtml` XSS defense, per-IP rate limiting (`HTTP 429`), and HTTP Security Headers with `debug=False`."
- *Gợi ý nhanh (VI):* Chốt ngắn ngăn xếp công nghệ & 5 lớp bảo mật đã kiểm chứng.

### Slide 11 — Experimental Results & Honest Limitations (`6:10 – 6:40` · 30s)
> "All **23 automated system tests passed**. On the independent `TEST_C` dataset (50 real messages), **Anti-Evasion v2.2** achieved **96.00% Accuracy**, **100% Precision**, **94.29% Recall**, and **97.06% F1**. On the 384-sample `test_v2` split, it achieved **96.09% Accuracy** and **92.89% F1** at approximately **1.6 ms** average latency. Honestly noting limitations: `test_v2` still shows **10 False Positives** on sensitive service notices and **5 False Negatives** on indirect conversational scams, and screenshot OCR plus deep URL scanning remain out of scope for this release."
- *Gợi ý nhanh (VI):* Nhấn số thật (`23/23`, `97.06%`, `92.89%`, `~1.6 ms`) + nêu thẳng 10 FP / 5 FN & giới hạn.

### Slide 12 — Future Work (`6:40 – 6:52` · 12s)
> "For future enhancements, we outline three clear next steps: integrating screenshot OCR for mobile images, completing deep URL and file inspection (`/scan-url`, `/scan-file`), and exploring fine-tuned PhoBERT or local LLMs for indirect scams."
- *Gợi ý nhanh (VI):* 3 hướng phát triển ngắn gọn (OCR, `/scan-url`, PhoBERT/LLM).

### Slide 13 — Thank You & Q&A (`6:52 – 7:00` · 8s)
> "That concludes my presentation. Thank you very much for your attention, and I look forward to your questions and feedback."

---

## 3. Top 7 Defense Q&A Answers (English — HUTECH Handbook Section 21)

| # | Anticipated Committee Question | Concise English Defense Answer (~20–30s) |
| :-: | --- | --- |
| **1** | *Why use Hybrid Rules + LinearSVC instead of calling ChatGPT/LLM or deploying PhoBERT directly?* | Three practical reasons: **(1) Privacy** — external LLM APIs require transmitting raw personal messages off-premise; **(2) Speed & efficiency** — our local `TF-IDF char_wb + Calibrated LinearSVC` hybrid runs on CPU in **~1.6 ms/message**; **(3) Explainability** — behavioral rules and domain inspection expose exact spoofed domains and tactics. PhoBERT or local LLMs are explicitly scoped as our next-phase upgrade. |
| **2** | *How does the system resist evasion like accentless text, split characters (`O.T.P`, `v_c_b`), or defanged domains (`[.]`)?* | Our `Anti-Evasion v2.2` normalizer (`scripts/text_normalize.py`) applies Unicode NFC, strips zero-width characters, merges separated letters while **preserving URLs/domains**, and runs parallel accent-stripped rule matching. Simultaneously, `extract_suspicious_domains()` normalizes `[.]`, `(.)`, and spaced TLDs against an official Vietnamese whitelist (verified in `TC-20`–`TC-22`). |
| **3** | *Legitimate bank OTPs also contain "OTP" and bank names—how do you avoid false positives?* | We use a negation-aware **Safe-Context Guard** (`is_safe_official_context`). When a message contains no suspicious domains and no coercive transfer/OTP demand, official anti-sharing reminders (e.g., *"Khong gui OTP cho ai"*) and public police safety advisories (`[TB]`) return `SAFE` (`TC-19`, `TC-23`). This cut `TEST_C` false positives from 15 (v1) to **0**, and `test_v2` FP from 107 to **10**. |
| **4** | *How can phone lookup match a number if you never store raw phone numbers in PostgreSQL?* | Both reporting and lookup normalize Vietnamese phone numbers to `0xxxxxxxxx` and compute a keyed **`HMAC-SHA256`** digest using `PHONE_HMAC_SECRET` from `.env`. Because the same number + secret deterministically produces the same 64-character hex digest (`phone_hmac`, indexed via `idx_reports_phone_hmac`), PostgreSQL matches accurately without storing raw digits and resists rainbow-table reversal. |
| **5** | *How do you prevent malicious users from falsely reporting innocent phone numbers?* | Three safeguards protect integrity: **(1)** newly submitted reports stay `pending` and never appear in phone lookups (`TC-08`); **(2)** only administrator-approved reports (`status = 'approved'`) are counted (`TC-11`); and **(3)** per-IP rate limiting (`10 reports/min`, `HTTP 429`) plus `text_hash` duplicate blocking (`HTTP 409`) curb automated abuse. |
| **6** | *What causes the remaining 10 False Positives and 5 False Negatives on `test_v2.csv`?* | Our error audit (`reports/eval_anti_evasion.md`) shows the **10 FPs** come from legitimate service/gaming notices sharing verification keywords with scams that cross the `0.35` ML threshold, while the **5 FNs** are indirect conversational scams without explicit spoofed links or threats. Expanding legitimate service Hard Negatives and adding contextual PhoBERT embeddings will directly address both. |
| **7** | *Why do `/scan-url` and `/scan-file` exist in `app.py` if they are not demonstrated?* | They are planned Phase 2 modules. Rather than returning a misleading `SAFE` response, both endpoints explicitly return **`HTTP 501 Not Implemented`** (`status = NOT_IMPLEMENTED`), verified by automated test `TC-16`. *(If asked about the schema, jump directly to **Slide 14 — Appendix ERD**.)* |
