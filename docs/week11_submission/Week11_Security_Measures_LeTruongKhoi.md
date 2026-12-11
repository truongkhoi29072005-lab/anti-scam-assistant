# Security Measures & Verification Evidence Report — Week 11 (`Anti-Scam Assistant`)

- **Student:** Le Truong Khoi — Student ID `2380614604` (Class `23DTHQA3`)
- **Project:** Anti-Scam Assistant — Vietnamese Scam Message Detection, Anonymized Reporting, and Verified Phone Lookup System
- **Reference Security Frameworks:** Cisco Ethical Hacker (Access Control, Web Application Security, Availability / Anti-DoS), AWS Cloud & Security Foundations (IAM, Data Protection, Shared Responsibility), OWASP Cheat Sheet Series
- **Runtime & UI Verification Screenshots:** `docs/week11_submission/screenshots/` (`01` through `05`)

---

## Summary of 5 Implemented Security Measures

| # | Security Measure | Foundational Principle | Primary Source / Config Files | Verified Test Cases |
| :-: | --- | --- | --- | :---: |
| 1 | Admin Authentication & Session Hardening | Cisco Access Control · AWS IAM | `scripts/create_admin.py`, `app.py` | `TC-09`, `TC-10`, `TC-12` |
| 2 | Cryptographic Privacy & One-Way Anonymization | AWS Data Protection · Privacy by Design | `db/db.py`, `db/schema.sql`, `app.py` | `TC-06`, `TC-08`, `TC-11` |
| 3 | Input Validation, Parameterized SQL & XSS Defense | Cisco Web App Security · OWASP | `app.py`, `db/db.py`, `static/main.js` | `TC-07`, `TC-06`..`TC-14` |
| 4 | IP Rate Limiting & Duplicate Flood Control | Cisco Availability / Anti-DoS | `app.py`, `db/db.py` | `TC-13`, `TC-15` |
| 5 | Secure Defaults, Secret Isolation & Security Headers | AWS Shared Responsibility · CIS Hardening | `app.py`, `.env.example`, `.gitignore` | `TC-12`, `TC-16` |

---

## Measure 1: Admin Authentication & Session Hardening
*(Cisco Access Control / AWS IAM Principles — Least Privilege & Credential Protection)*

### Implementation Details
- Administrator accounts are provisioned via `scripts/create_admin.py` using hidden password prompts (`getpass`, minimum 8 characters, zero hardcoded passwords) and stored as salted cryptographic hashes via `werkzeug.security.generate_password_hash`.
- `POST /admin/login` validates credentials with `check_password_hash` and invokes `session.clear()` before assigning session keys to mitigate Session Fixation.
- Flask session cookies enforce `SESSION_COOKIE_HTTPONLY = True` (blocking client-side JavaScript access) and `SESSION_COOKIE_SAMESITE = "Lax"` (mitigating CSRF).
- Every administrative API (`/api/admin/stats`, `/api/admin/reports`, `/api/admin/reports/<id>/review`, `/api/admin/categories`) checks `_is_admin_logged_in()` and returns `HTTP 401 Unauthorized` when unauthenticated.

### Source Code Evidence
- **`scripts/create_admin.py` (Lines 43–48):**
```python
if len(password) < 8:
    print("Lỗi: Mật khẩu phải có ít nhất 8 ký tự.", file=sys.stderr)
    sys.exit(1)

password_hash = generate_password_hash(password)
admin = upsert_admin(email=email, password_hash=password_hash, role=args.role.strip() or "admin")
```
- **`app.py` (Lines 50–53, 448–480, 508–511):**
```python
app.secret_key = os.environ.get("FLASK_SECRET_KEY")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

def _is_admin_logged_in() -> bool:
    return session.get("admin_id") is not None

# Inside POST /admin/login:
admin = get_admin_by_email(email)
if not admin or not check_password_hash(admin["password_hash"], password):
    return jsonify({"error": "Email hoặc mật khẩu không chính xác."}), 401
session.clear()
session["admin_id"] = admin["id"]

# Inside GET /api/admin/reports:
if not _is_admin_logged_in():
    return jsonify({"error": "Chưa đăng nhập quản trị viên."}), 401
```

---

## Measure 2: Cryptographic Privacy & One-Way Anonymization
*(AWS Data Protection / Privacy by Design — Data Minimization)*

### Implementation Details
- **Zero storage of raw messages or raw phone numbers in PostgreSQL:**
  - `checks` records only the `SHA-256` digest (`text_hash CHAR(64)`) of normalized messages.
  - `POST /report` automatically masks Vietnamese phone numbers (`0xxxxxxxxx`, `+84xxxxxxxxx`, `84xxxxxxxxx`, with spaces/dots/dashes) into `<PHONE>` via `mask_vietnamese_phones()` before persisting `masked_text`.
  - To support exact phone number lookups without storing raw phone digits or exposing vulnerability to rainbow-table reversal, normalized phone numbers are hashed with keyed **`HMAC-SHA256`** (`PHONE_HMAC_SECRET` loaded from `.env`) and indexed in `phone_hmac` (`idx_reports_phone_hmac`).
  - `POST /lookup-phone` queries only records with `status = 'approved'` to prevent unverified defamation.

### Source Code Evidence
- **`db/db.py` (Lines 12–18, 45–54):**
```python
VN_PHONE_RE = re.compile(r"(?<!\d)(?:\+84|84|0)(?:[\s.\-]?\d){9,10}(?!\d)")

def mask_vietnamese_phones(text: str) -> str:
    """Replace Vietnamese phone numbers (0xxx, +84xxx, 84xxx with optional spaces/dots/dashes) with <PHONE>."""
    return VN_PHONE_RE.sub("<PHONE>", str(text))

def hash_phone_hmac(normalized_phone: str) -> str:
    """Compute HMAC-SHA256 hex digest of a normalized Vietnamese phone number using PHONE_HMAC_SECRET."""
    secret = os.environ.get("PHONE_HMAC_SECRET")
    if not secret:
        raise RuntimeError("PHONE_HMAC_SECRET environment variable is not set.")
    return hmac.new(
        secret.encode("utf-8"),
        normalized_phone.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
```
- **`app.py` (Lines 356–373):**
```python
normalized_text = norm(stripped_message)
text_hash = hashlib.sha256(normalized_text.encode("utf-8")).hexdigest()
masked_text = mask_vietnamese_phones(normalized_text)
if normalized_phone is None:
    normalized_phone = extract_first_vn_phone(normalized_text)
phone_hmac = hash_phone_hmac(normalized_phone) if normalized_phone else None
```

---

## Measure 3: Input Validation, Parameterized SQL & XSS Defense
*(Cisco Web Application Security / OWASP Top 10 — Injection & XSS Prevention)*

### Implementation Details
- **Strict Server-Side Input Validation (`app.py`):** Validates JSON types, report message length (`5–2000` characters), optional comment length (`<= 500` characters), foreign-key existence via `category_exists()`, and Vietnamese phone syntax (`normalize_vn_phone()`). Invalid payloads are rejected with `HTTP 400 Bad Request`.
- **100% Parameterized SQL (`db/db.py`):** All PostgreSQL queries pass user values exclusively through `psycopg2` `%s` parameter tuples, eliminating SQL Injection vectors.
- **Client-Side XSS Escaping (`static/main.js` & `templates/admin.html`):** All dynamic values rendered into HTML (`masked_text`, `comment`, `category`, `recommendation`, `suspicious_domains`, `scam_tactics`, and API errors) are sanitized via `escapeHtml()`.

### Source Code Evidence
- **`app.py` (Lines 316–328, 353–354):**
```python
if len(stripped_message) < 5:
    return jsonify({"error": "Nội dung tin nhắn phải có ít nhất 5 ký tự."}), 400
if len(stripped_message) > 2000:
    return jsonify({"error": "Nội dung tin nhắn không được vượt quá 2000 ký tự."}), 400
...
if not category_exists(category_id):
    return jsonify({"error": "Nhóm lừa đảo đã chọn không tồn tại."}), 400
```
- **`db/db.py` (Lines 180–194):**
```python
cur.execute(
    """
    INSERT INTO reports (text_hash, masked_text, phone_hmac, category_id, comment, status)
    VALUES (%s, %s, %s, %s, %s, 'pending')
    RETURNING id, masked_text, status
    """,
    (text_hash, masked_text, phone_hmac, category_id, comment),
)
```
- **`static/main.js` (Lines 287–294):**
```javascript
function escapeHtml(str) {
    return String(str ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}
```

---

## Measure 4: IP Rate Limiting & Duplicate Flood Control
*(Cisco Availability / Anti-DoS & Database Integrity)*

### Implementation Details
- **Thread-Safe In-Memory IP Rate Limiter (`app.py`):** Uses a 60-second sliding window (`threading.Lock` + `deque`) capping traffic at **30 requests/minute/IP** for `POST /analyze-content` and **10 requests/minute/IP** for `POST /report`. Excess requests receive `HTTP 429 Too Many Requests`.
- **Duplicate Report Prevention (`HTTP 409`):** `find_active_report_by_hash(text_hash)` rejects duplicate submissions matching an existing `pending` or `approved` report with `HTTP 409 Conflict`, preventing database bloat.

### Source Code Evidence
- **`app.py` (Lines 70–72, 86–101, 359–365):**
```python
RATE_LIMIT_WINDOW_SEC = 60.0
RATE_LIMIT_ANALYZE_PER_MIN = 30
RATE_LIMIT_REPORT_PER_MIN = 10

def _is_rate_limited(bucket_name: str, limit: int) -> bool:
    ...
    with _RATE_LIMIT_LOCK:
        q = _RATE_LIMIT_BUCKETS[key]
        cutoff = now - RATE_LIMIT_WINDOW_SEC
        while q and q[0] <= cutoff:
            q.popleft()
        if len(q) >= limit:
            return True
        q.append(now)
        return False

existing = find_active_report_by_hash(text_hash)
if existing is not None:
    return jsonify({
        "error": "Nội dung tin nhắn này đã được báo cáo trước đó và đang chờ duyệt/đã được xác nhận.",
        "existing_report_id": existing["id"],
        "existing_status": existing["status"],
    }), 409
```

---

## Measure 5: Secure Defaults, Secret Isolation & HTTP Security Headers
*(AWS Shared Responsibility / CIS Hardening)*

### Implementation Details
- **Secret Isolation:** All secrets (`DATABASE_URL`, `FLASK_SECRET_KEY`, `PHONE_HMAC_SECRET`) are loaded from `.env` (strictly excluded in `.gitignore`); the repository tracks only `.env.example` with blank secret placeholders.
- **Safe Runtime Defaults:** `FLASK_DEBUG` defaults to `false` (preventing debugger/traceback exposure) and `FLASK_HOST` defaults to `127.0.0.1` (avoiding unintended `0.0.0.0` exposure).
- **HTTP Security Headers (`@app.after_request`):** Automatically attaches `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` (anti-clickjacking), and `Referrer-Policy: strict-origin-when-cross-origin` to every response.

### Source Code & Configuration Evidence
- **`app.py` (Lines 51, 56–61, 731–740):**
```python
app.debug = os.environ.get("FLASK_DEBUG", "false").strip().lower() in ("1", "true", "yes")

@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response

if __name__ == "__main__":
    flask_debug = os.environ.get("FLASK_DEBUG", "false").strip().lower() in ("1", "true", "yes")
    flask_host = os.environ.get("FLASK_HOST", "127.0.0.1").strip() or "127.0.0.1"
    flask_port = int(os.environ.get("FLASK_PORT", "5000"))
    app.run(debug=flask_debug, host=flask_host, port=flask_port)
```
- **`.env.example` (Lines 1–8 — placeholder template only, zero real secrets):**
```env
DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/anti_scam
FLASK_SECRET_KEY=
PHONE_HMAC_SECRET=

# Optional server runtime settings (safe defaults shown)
FLASK_DEBUG=false
FLASK_HOST=127.0.0.1
FLASK_PORT=5000
```

---

## Security Verification Summary (`tests/test_full_system.py`)

| Test ID | Security Control Verified | Observed Automated Result | Status |
| :---: | --- | --- | :---: |
| `TC-06` | `<PHONE>` masking + `SHA-256` / `HMAC-SHA256` storage | `HTTP 201`, `status=pending`, `0901234567` masked to `<PHONE>` in `masked_text` | **PASS** |
| `TC-07` | Server-side Input Validation (`POST /report`) | Empty text → `HTTP 400`; nonexistent `category_id=999` → `HTTP 400` | **PASS** |
| `TC-09` | Admin API Auth Enforcement (`GET /api/admin/reports`) | Unauthenticated call rejected with `HTTP 401 Unauthorized` | **PASS** |
| `TC-10` | Salted Password Hash Auth & Moderation (`POST /admin/login`) | `login=HTTP 200`, `review=HTTP 200`, `status=approved` + `reviewed_at` | **PASS** |
| `TC-12` | Security Headers, Cookie Flags & `app.debug=False` | All 3 headers verified, `HttpOnly=True`, `SameSite=Lax`, `app.debug=False` | **PASS** |
| `TC-13` | Duplicate `text_hash` Protection (`POST /report`) | Duplicate submission blocked with `HTTP 409 Conflict` | **PASS** |
| `TC-15` | Per-IP Rate Limiting (`10 req/min` on `POST /report`) | First 10 requests pass limiter (`HTTP 400`), 11th throttled with `HTTP 429` | **PASS** |

- **Live Runtime & Polished UI Proofs:** See `docs/week11_submission/screenshots/` (`01_security_headers_and_auth_proof.png` through `05_ui_polished_admin_dashboard.png`).
