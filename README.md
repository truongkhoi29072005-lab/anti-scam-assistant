# Anti-Scam Assistant — Vietnamese Scam Message Detection & Alert System

A **Python Flask + PostgreSQL** web application designed to detect Vietnamese scam messages using a **Hybrid Engine (Anti-Evasion Normalization + Behavioral Rules + Machine Learning)**, protect user privacy by design (zero storage of raw messages or raw phone numbers), enable anonymized community reporting, provide verified phone number lookups, and support an administrative moderation portal.

---

## 1. Project Overview & Core Features

- **Real-Time Scam Message Inspection (`POST /analyze-content`):**
  - **Anti-Evasion Normalization:** Applies Unicode NFC, removes zero-width characters, merges separated characters (e.g., `O.T.P`, `v_c_b`, `n g a n   h a n g`), normalizes token-level leetspeak while preserving URLs/numbers, and runs parallel accent-stripped matching.
  - **Hybrid Detection Engine:** Combines protocol-free/variant domain spoofing detection (`suspicious_domains`), 4-cluster behavioral rules across **6 Vietnamese scam categories** (Banking, Job, Fake Delivery, Phishing, Prize, and Authority/Government Impersonation), a Safe-Context Guard protecting legitimate OTP/safety advisories, psychological manipulation tactic explanations (`scam_tactics`), and `model/v2/model_v2.joblib` (`TF-IDF char_wb + Calibrated LinearSVC`).
  - **Anonymous Logging:** Stores only the `SHA-256` hash of normalized text, risk score, category, and latency in PostgreSQL (`checks`).
- **Anonymized Scam Reporting (`GET /categories`, `POST /report`):**
  - Automatically masks Vietnamese phone numbers as `<PHONE>` in `masked_text`, computes a keyed `HMAC-SHA256` digest (`phone_hmac`), prevents duplicate active reports via `text_hash` (`HTTP 409`), and saves new reports in `pending` status.
- **Verified Phone Number Lookup (`POST /lookup-phone`):**
  - Normalizes and hashes phone numbers with `HMAC-SHA256`, counting **only** administrator-approved reports (`status = 'approved'`) to prevent unverified defamation.
- **Administrative Moderation Portal (`/admin`):**
  - Authenticated via salted password hashes (`werkzeug.security`) with `HttpOnly` and `SameSite=Lax` session cookies.
  - Provides quick KPI statistics, status filtering, report approval/rejection, and scam category management.
- **Security Hardening:**
  - 100% parameterized SQL (`%s` via `psycopg2`), client-side XSS escaping (`escapeHtml`), per-IP rate limiting (`30 req/min` on `/analyze-content`, `10 req/min` on `/report` → `HTTP 429`), HTTP Security Headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), safe runtime defaults (`FLASK_DEBUG=false`, `127.0.0.1:5000`), and explicit `HTTP 501 Not Implemented` for future placeholder routes (`POST /scan-url`, `POST /scan-file`).

---

## 2. Directory Structure

```text
scam-project/
├── app.py                              # Flask application (Web UI, Public APIs, Admin APIs, Security)
├── requirements.txt                    # Python dependencies
├── .env.example                        # Environment variable template (never commit real .env)
├── db/
│   ├── schema.sql                      # 4 PostgreSQL tables + 6 default scam categories
│   ├── migrate_v2_phone_hmac.sql       # Migration adding phone_hmac column & lookup index
│   └── db.py                           # PostgreSQL connection, <PHONE> masking, HMAC-SHA256 helpers
├── scanner/
│   └── message_scanner.py              # Hybrid Anti-Scam Engine (Behavioral Rules, Domains, ML v2)
├── model/
│   ├── v2/                             # Active ML v2 artifacts (model_v2.joblib + metadata)
│   └── v1/                             # Baseline v1 artifacts retained for benchmarking
├── scripts/
│   ├── text_normalize.py               # Unicode NFC & anti-evasion text normalization
│   ├── create_admin.py                 # CLI tool to create/update hashed admin accounts
│   ├── export_approved_reports.py      # CLI tool to export approved reports to UTF-8-SIG CSV
│   ├── generate_week6_diagrams.py      # Generator for C1, C2, and ERD diagrams
│   └── build_week12_slides.py          # Generator for Week 12 trial defense slides & charts
├── templates/
│   ├── index.html                      # 3-tab user interface + scam alert articles modal
│   └── admin.html                      # Administrator moderation dashboard (/admin)
├── static/
│   ├── main.js                         # Client-side API logic + escapeHtml() XSS protection
│   └── style.css                       # Responsive stylesheet (Ocean / Cyber / Circuit themes)
├── tests/
│   ├── test_full_system.py             # End-to-end automated test suite (TC-01..TC-23)
│   └── test_cases_functional.md        # Functional & security test case log
├── docs/                               # Architecture diagrams, proof screenshots, reports & slides
└── reports/                            # Model evaluation, latency & security evidence reports
```

---

## 3. Prerequisites

- **Python:** 3.10 or higher (recommended Python 3.11 – 3.14)
- **PostgreSQL:** 14 or higher (database name: `anti_scam`)
- **Operating System:** Windows / Linux / macOS

---

## 4. Step-by-Step Setup & How to Run

### Step 1: Clone the Repository & Install Dependencies
```powershell
git clone https://github.com/truongkhoi29072005-lab/anti-scam-assistant.git
cd anti-scam-assistant
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Step 2: Create the PostgreSQL Database & Initialize Schema
```powershell
psql -U postgres -c "CREATE DATABASE anti_scam;"
psql -U postgres -d anti_scam -f db/schema.sql
psql -U postgres -d anti_scam -f db/migrate_v2_phone_hmac.sql
```

### Step 3: Configure `.env` from `.env.example`
```powershell
Copy-Item .env.example .env
```
Edit `.env` with your local credentials and strong random secrets (**never commit `.env`** to Git):

```env
DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/anti_scam
FLASK_SECRET_KEY=<strong-random-session-secret>
PHONE_HMAC_SECRET=<strong-random-hmac-secret>

# Optional server runtime settings (safe defaults shown)
FLASK_DEBUG=false
FLASK_HOST=127.0.0.1
FLASK_PORT=5000
```

### Step 4: Create an Administrator Account
```powershell
python scripts/create_admin.py --email admin@antiscam.local
```
*(Prompts securely for a hidden password via `getpass` and stores a salted `werkzeug.security` hash in the `admins` table.)*

### Step 5: Launch the Application
```powershell
python app.py
```
Once running (`Debug mode: off`), open in your browser:
- **End-User Portal:** `http://127.0.0.1:5000`
- **Admin Dashboard:** `http://127.0.0.1:5000/admin`

---

## 5. Automated Test Suite

```powershell
python -X utf8 tests/test_full_system.py
```

- **Verified Status:** **23 / 23 Passed (`0 Failed`)** covering `TC-01` through `TC-23` (message classification, anti-evasion variants, protocol-free spoofed domains, legitimate OTP/advisory protection, `<PHONE>` masking, duplicate `409`, `HMAC-SHA256` phone lookup, admin auth `401`, Security Headers, IP rate limiting `429`, and `501` unimplemented routes).
- All temporary test records are automatically cleaned up from PostgreSQL after each run.
