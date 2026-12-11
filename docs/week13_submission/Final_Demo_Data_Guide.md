# Final Defense Demo Data & Live Runbook — Week 13 (`Anti-Scam Assistant`)

- **Student:** Le Truong Khoi — Student ID `2380614604` (Class `23DTHQA3`)
- **System URLs:** End-User Portal `http://127.0.0.1:5000` | Admin Portal `http://127.0.0.1:5000/admin`
- **Data Seeder CLI:** `scripts/prepare_final_demo_data.py`

---

## 1. Pre-Demo Preparation Commands

Run these commands from the project root (`D:\scam-project`) right before the final defense:

```powershell
# 1. Seed 4 realistic demo reports (2 approved + 2 pending, idempotent)
python -X utf8 scripts/prepare_final_demo_data.py --seed

# 2. Verify seeded records in PostgreSQL (no raw phone numbers stored)
python -X utf8 scripts/prepare_final_demo_data.py --status

# 3. Start the Flask server locally (safe defaults: 127.0.0.1:5000, debug=False)
python app.py
```

After finishing the defense, remove all `[FINAL_DEMO]` records to leave PostgreSQL clean:

```powershell
python -X utf8 scripts/prepare_final_demo_data.py --cleanup
```

---

## 2. Seeded Demo Dataset Summary (`--seed`)

Every seeded record automatically replaces Vietnamese phone numbers with `<PHONE>`, stores `SHA-256` `text_hash` and `HMAC-SHA256` `phone_hmac`, and appends `[FINAL_DEMO]` to `comment` for safe cleanup.

| # | Phone Number (User Input) | Category | Initial DB Status | Role in Live Defense Demo |
| :-: | --- | --- | :---: | --- |
| 1 | `0938 412 679` | Banking Scam | `approved` | **Phone Lookup Tab:** Immediately shows verified **Banking Scam** warning (`1` approved report). |
| 2 | `0869 524 318` | Authority Scam | `approved` | **Phone Lookup Tab (Backup):** Shows verified **Authority Scam** warning (`1` approved report). |
| 3 | `0974 815 293` | Banking Scam | `pending` | **Before/After Moderation Contrast:** Returns `0` approved reports before approval; turns into verified warning immediately after Admin clicks **Approve** on `/admin`. |
| 4 | `0916 703 482` | Job Scam | `pending` | **Admin Portal Moderation Queue:** Demonstrates pending queue filtering and Reject/Approve workflow on `/admin`. |

---

## 3. Copy-Paste Live Defense Scripts

### Step A — Message Check Tab (`http://127.0.0.1:5000`)

#### Case A1: Legitimate Bank OTP (False-Positive Guard → `SAFE`)
> Paste into the **Message Check** box:
```text
Ma xac thuc OTP cua ban la 482910. Khong chia se ma nay cho bat ky ai ke ca nhan vien ngan hang.
```
- **Expected Result:** `SAFE` (`Normal Message`, `risk_score = 10`). Demonstrates that the Safe-Context Guard prevents false alarms on real banking OTP messages containing security advisories.

#### Case A2: Authority Impersonation + Bare Lookalike Domain (`DANGER`)
> Paste into the **Message Check** box:
```text
Cong an TP.HCM thong bao tai khoan VNeID cua ban bi tam khoa, truy cap ngay vneid-xacminh.xyz trong 2 gio de xac minh danh tinh.
```
- **Expected Result:** `DANGER` (`Authority Scam`, high risk score), flags `vneid-xacminh.xyz` under **Suspicious Domains**, lists psychological tactics (authority impersonation, urgency/threat, deceptive link), and displays plain-Vietnamese recommendations.

#### Case A3: Anti-Evasion Obfuscation (`O.T.P`, Spaced Words, Leetspeak, Defanged Domain → `DANGER`)
> Paste into the **Message Check** box:
```text
Thong bao n g a n  h a n g v_c_b tai khoan bi kh0a, cung cap ma O.T.P tai vcb-xacthuc[.]top ngay!
```
- **Expected Result:** `DANGER` (`Banking Scam`, `risk_score = 95`), normalizes `n g a n  h a n g`, `v_c_b`, `kh0a`, `O.T.P`, and flags `vcb-xacthuc.top` cleanly.

---

### Step B — Verified Phone Lookup Tab (Privacy + Anti-Defamation Demo)

1. **Already-Approved Scam Phone:** Enter `0938 412 679` (or `+84 938.412.679`) and click **Look Up**.
   - **Expected Result:** Displays a verified warning showing `1` approved report under **Banking Scam (Lừa đảo ngân hàng)** via `HMAC-SHA256` lookup.
2. **Unapproved (`pending`) Phone:** Enter `0974 815 293` and click **Look Up**.
   - **Expected Result:** Displays `0` approved reports, proving that unverified `pending` submissions never trigger false public warnings before administrator review.

---

### Step C — Anonymous Scam Report Tab (`<PHONE>` Masking + Duplicate `HTTP 409`)

1. Select category: **Fake Delivery Scam (Lừa đảo giao hàng giả)**.
2. Paste a fresh realistic scam message containing a phone number:
```text
[VNPost] Don hang VN88219 cua ban dang bi tam giu do thieu phi hai quan 25.000 VND. Goi ngay 0905 718 264 hoac truy cap vnpost-nhanhang.top trong hom nay.
```
3. Optional note:
```text
Tin nhan gia mao buu dien yeu cau dong phi va goi so di dong la. [FINAL_DEMO]
```
4. Click **Submit Report** → **Expected Result:** `HTTP 201`, displays `report_id`, `status = pending`, and shows `0905 718 264` automatically masked as `<PHONE>`.
5. Click **Submit Report** a second time with the exact same message → **Expected Result:** Blocked with `HTTP 409 Conflict` duplicate-report notice. *(Note: Adding `[FINAL_DEMO]` to the note ensures `--cleanup` also deletes this live demo submission afterward.)*

---

### Step D — Admin Moderation Portal (`http://127.0.0.1:5000/admin`) & Re-Lookup Verification

1. Open `http://127.0.0.1:5000/admin` and sign in with the provisioned admin account (created via `python scripts/create_admin.py --email admin@antiscam.local`).
2. Highlight the top summary bar (total checks, `pending` / `approved` / `rejected` counts) and filter by **Pending**.
3. Locate the pending **BIDV / Banking Scam** report (`[BIDV] Tai khoan tam ngung giao dich... <PHONE>`) and click **Approve**.
4. Return to `http://127.0.0.1:5000` → **Phone Lookup Tab** → enter `0974 815 293` → click **Look Up**.
   - **Expected Result:** Immediately updates from `0` to `1` verified **Banking Scam** report!

---

## 4. Safety & Verification Checklist Before Stepping on Stage

- [ ] PostgreSQL service is running and `.env` is configured locally (never open `.env` on screen during the demo!).
- [ ] Run `python -X utf8 scripts/prepare_final_demo_data.py --seed` and verify `approved=2, pending=2`.
- [ ] Confirm `http://127.0.0.1:5000` and `http://127.0.0.1:5000/admin` open cleanly in browser tabs.
- [ ] Have this file open off-screen (or on a second tab) for instant copy-paste during the 3-minute live demo segment.
