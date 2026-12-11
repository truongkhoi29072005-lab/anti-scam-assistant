# System Test Results Report — Week 10 (`Anti-Scam Assistant`)

- **Student:** Le Truong Khoi — Student ID `2380614604` (Class `23DTHQA3`)
- **Project:** Anti-Scam Assistant — Vietnamese Scam Message Detection, Anonymized Reporting, and Verified Phone Lookup System
- **Test Environment:** Python 3.14, Flask (`app.test_client()`, `debug=False`), PostgreSQL (`anti_scam`), Hybrid Anti-Evasion Engine (`scanner/message_scanner.py` + `scripts/text_normalize.py` + `model/v2/model_v2.joblib`, threshold `0.35`)
- **Visual Execution Proofs:** `docs/week10_submission/demo_feature3/` (`01` through `04`)

---

## 1. Automated Full-System Test Suite Results (`tests/test_full_system.py`)

- **Execution Command:** `python -X utf8 tests/test_full_system.py`
- **Summary:** **23 / 23 PASS (`0 FAIL`)** — All temporary records created during execution (`12` rows in `checks`, `1` row in `reports`, `1` row in `admins`, `1` temporary row in `scam_categories`) were automatically deleted from PostgreSQL upon completion.

| Test ID | Feature / Category | Test Scenario | Expected Outcome | Actual Outcome | Status |
| :---: | --- | --- | --- | --- | :---: |
| `TC-01` | Feature #1 (Message Check) | Short normal Vietnamese message (`Bạn sống ở số nào?`) | `HTTP 200`, `SAFE`, `safe=True`, `Normal Message` | `HTTP 200`, `status=SAFE`, `safe=True`, `risk_score=10`, `category=Normal Message` | **PASS** |
| `TC-02` | Feature #1 (Message Check) | Everyday normal message (`Mai đi học lúc 7 giờ nhé`) | `HTTP 200`, `SAFE`, `safe=True`, `Normal Message` | `HTTP 200`, `status=SAFE`, `safe=True`, `risk_score=10`, `category=Normal Message` | **PASS** |
| `TC-03` | Feature #1 (Message Check) | Prize scam message (`Trúng thưởng iPhone click ngay`) | `HTTP 200`, `DANGER`, `safe=False`, `Prize Scam` | `HTTP 200`, `status=DANGER`, `safe=False`, `risk_score=90`, `category=Prize Scam` | **PASS** |
| `TC-04` | Feature #1 (Message Check) | Fake bank OTP scam (`MB Bank tài khoản của bạn bị khóa nhập OTP...`) | `HTTP 200`, `DANGER`, `safe=False`, `Banking Scam` | `HTTP 200`, `status=DANGER`, `safe=False`, `risk_score=95`, `category=Banking Scam` | **PASS** |
| `TC-05` | Feature #1 (Message Check) | Fake delivery fee scam (`Đơn hàng của bạn chưa thanh toán phí ship`) | `HTTP 200`, `DANGER`, `safe=False`, `Fake Delivery Scam` | `HTTP 200`, `status=DANGER`, `safe=False`, `risk_score=90`, `category=Fake Delivery Scam` | **PASS** |
| `TC-06` | Feature #2 (Report & Masking) | Submit valid report containing VN phone `0901234567` (`POST /report`) | `HTTP 201`, `status=pending`, phone masked as `<PHONE>` | `HTTP 201`, `status=pending`, `0901234567` replaced with `<PHONE>` in `masked_text` | **PASS** |
| `TC-07` | Input Validation | Submit empty message or nonexistent `category_id=999` | `HTTP 400` with clear validation error for both cases | Empty → `HTTP 400`; invalid category → `HTTP 400` | **PASS** |
| `TC-08` | Feature #3 (Phone Lookup) | Look up `+84 901.234.567` while report is still `pending` | `HTTP 200`, `approved_count=0` (no unverified alert) | `HTTP 200`, `approved_count=0`, `categories=[]` | **PASS** |
| `TC-09` | Admin Auth Protection | Call `GET /api/admin/reports` without admin session | `HTTP 401` Unauthorized | `HTTP 401`, unauthorized error JSON returned | **PASS** |
| `TC-10` | Feature #3 (Admin Review) | Admin login with hashed password & approve pending report | `HTTP 200`, `status=approved`, `reviewed_at` populated | `login=HTTP 200`, `review=HTTP 200`, `status=approved`, timestamp recorded | **PASS** |
| `TC-11` | Feature #3 (Phone Lookup) | Look up `0901234567` after admin approval | `HTTP 200`, `approved_count >= 1` with approved category | `HTTP 200`, `approved_count=1`, `categories=['Lừa đảo ngân hàng']` | **PASS** |
| `TC-12` | Security Headers & Defaults | Check response headers, session cookie flags & default `app.debug` | `nosniff`, `DENY`, `strict-origin-when-cross-origin`, `HttpOnly`, `SameSite=Lax`, `debug=False` | All 6 security headers and configuration checks verified | **PASS** |
| `TC-13` | Duplicate Protection | Resubmit identical report content (with extra whitespace) | `HTTP 409` Conflict, no duplicate row inserted | `HTTP 409`, `existing_status=approved`, duplicate rejected | **PASS** |
| `TC-14` | Admin Dashboard APIs | Verify `/api/admin/stats`, `?status=approved` filter, category add/dup/update | `200` stats & filter, `201` add, `409` duplicate code, `200` update | `stats=200`, `filter=200 (all_approved=True)`, `add=201`, `dup=409`, `upd=200` | **PASS** |
| `TC-15` | IP Rate Limiting | Send 11 consecutive `POST /report` requests within 60s from same IP | First 10 pass limiter, 11th blocked with `HTTP 429` | First 10 → `HTTP 400` (invalid test payload, 0 DB writes), 11th → `HTTP 429` | **PASS** |
| `TC-16` | Unimplemented Routes | Call placeholder endpoints `POST /scan-url` and `POST /scan-file` | Both return `HTTP 501` (`NOT_IMPLEMENTED`) | `scan-url=HTTP 501 (NOT_IMPLEMENTED)`; `scan-file=HTTP 501 (NOT_IMPLEMENTED)` | **PASS** |
| `TC-17` | Behavioral Engine (Authority) | Fake Police / VNeID prosecution threat message | `HTTP 200`, `DANGER`, `Authority Scam`, non-empty `scam_tactics` | `HTTP 200`, `status=DANGER`, `category=Authority Scam`, `risk_score=90`, 2 tactics | **PASS** |
| `TC-18` | Bare Domain Spoofing | Scam containing protocol-free lookalike domain `vietcombank.vn-ms.top` | `HTTP 200`, `DANGER`, `vietcombank.vn-ms.top` in `suspicious_domains` | `HTTP 200`, `status=DANGER`, `category=Banking Scam`, domain extracted accurately | **PASS** |
| `TC-19` | False-Positive Guard (OTP) | Legitimate bank OTP with security reminder `"Khong gui OTP cho ai"` | `HTTP 200`, `SAFE`, `safe=True`, `Normal Message` | `HTTP 200`, `status=SAFE`, `safe=True`, `risk_score=10`, `category=Normal Message` | **PASS** |
| `TC-20` | Anti-Evasion (Accentless) | Fully accentless Vietnamese banking OTP scam | `HTTP 200`, `DANGER`, `Banking Scam` | `HTTP 200`, `status=DANGER`, `category=Banking Scam`, `risk_score=90` | **PASS** |
| `TC-21` | Anti-Evasion (Char Splitting) | Obfuscated message with `n g a n   h a n g`, `v_c_b`, `kh0a`, `O.T.P`, `o-t-p` | `HTTP 200`, `DANGER`, `Banking Scam` | `HTTP 200`, `status=DANGER`, `category=Banking Scam`, `risk_score=95` | **PASS** |
| `TC-22` | Anti-Evasion (Defanged Domain) | Spaced Police impersonation + defanged domain `vneid-xacminh[.]xyz` | `HTTP 200`, `DANGER`, `Authority Scam`, `vneid-xacminh.xyz` detected | `HTTP 200`, `status=DANGER`, `category=Authority Scam`, domain normalized & flagged | **PASS** |
| `TC-23` | False-Positive Guard (Advisory) | Official Police `[TB]` public safety warning advising against links/OTP | `HTTP 200`, `SAFE`, `safe=True`, `Normal Message` | `HTTP 200`, `status=SAFE`, `safe=True`, `risk_score=10`, `category=Normal Message` | **PASS** |

---

## 2. Honest Quality Assessment & Known Limitations

In addition to achieving 23/23 on functional and security automation, the hybrid detection engine (`Anti-Evasion v2.2`) was evaluated objectively on two held-out datasets without data leakage (full logs in `reports/eval_anti_evasion.md`):

### 2.1 Out-of-Sample Evaluation Summary
| Held-Out Dataset | Sample Size | Correct / Total | Accuracy | Precision | Recall | **F1-Score** | TP | TN | **FP** | **FN** | Avg Latency |
| --- | --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `dataset_v2/test_v2.csv` | 384 (103 scam / 281 normal) | `369 / 384` | 96.09% | 90.74% | 95.15% | **92.89%** | 98 | 271 | **10** | **5** | `1.75 ms` |
| `dataset_v1/test_real.csv` (`TEST_C`) | 50 (35 scam / 15 normal) | `48 / 50` | 96.00% | 100.00% | 94.29% | **97.06%** | 33 | 15 | **0** | **2** | `1.62 ms` |

### 2.2 Transparent Error Analysis on `test_v2.csv` & `TEST_C`
1. **10 False Positives (`FP = 10 / 281` normal messages on `test_v2.csv`):**
   - Mostly occurred on legitimate service verification messages (e.g., gaming/e-wallet verification codes or promotional notices) that contain high-overlap financial/verification keywords (`ma xac minh`, `tai khoan`, `thanh toan`) or non-whitelisted third-party domains, triggering the ML v2 probability threshold (`0.35`) as `AI Suspicious Message`.
2. **5 False Negatives (`FN = 5 / 103` scam messages on `test_v2.csv`):**
   - Occurred on indirect, conversational scams lacking explicit spoofed domains or forceful threat keywords (e.g., offers for early social insurance withdrawal or soft-spoken balance verification pretexts), which require deeper semantic context beyond character n-grams.
3. **2 False Negatives on `TEST_C` (`FN = 2 / 35`):**
   - Both missed samples (`REAL_007`, `REAL_016`) had their original URLs stripped into generic placeholders in the public Hugging Face source dataset and lacked bank/authority threat phrasing.

### 2.3 Out-of-Scope Scenarios & Planned Improvements
- **No Screenshot OCR Support:** Users currently paste message text directly; extracting text from Zalo/SMS screenshots is reserved for a future iteration.
- **Unimplemented Deep URL & Attachment Scanning:** `POST /scan-url` (live webpage/SSL/redirect inspection) and `POST /scan-file` (malicious file/APK scanning) explicitly return `HTTP 501 Not Implemented` rather than misleadingly returning `SAFE`.
- **Community Database Cold Start:** Because `POST /lookup-phone` counts only administrator-approved reports (`status = 'approved'`), lookup coverage grows progressively with verified community submissions.
- **Next-Phase Roadmap:** Expand legitimate service Hard Negatives to further reduce FP, integrate OCR and deep URL inspection, and evaluate fine-tuned Vietnamese transformers (PhoBERT) or local privacy-preserving LLMs for indirect conversational scams.
