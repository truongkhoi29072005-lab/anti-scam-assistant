# Primary External Benchmark Evaluation on Deduplicated Corpus (`reports/test_d_dedup.csv`)

## 1. Primary Set Headline Evaluation
To satisfy the fundamental independent and identically distributed (i.i.d.) assumption required for non-parametric bootstrap estimation, all exact-duplicate messages were collapsed to their first occurrence. The deduplicated dataset [`reports/test_d_dedup.csv`](file:///D:/scam-project/reports/test_d_dedup.csv) serves as the **primary, authoritative external test set**.

- **Dataset Size**: **2,296** unique rows (1,612 Benign / label 0; 684 Scam / label 1; 385 duplicate rows removed).
- **ML Configuration**: Frozen `model/v1/model_v1.joblib` evaluated at cross-validation threshold `0.35`.
- **Rules Configuration**: `scanner/message_scanner.py` heuristic rules engine in pure rule mode (`model = None`).

| Evaluation Metric | ML Model v1 (Threshold 0.35) | Rules Only (`message_scanner.py`) |
|---|---|---|
| **Scam Precision** | **0.2430** (24.30%) | **0.3580** (35.80%) |
| **Scam Recall** | **0.4810** (48.10%) | **0.3816** (38.16%) |
| **Scam F1** | **0.3229** | **0.3694** |
| **False Positives (FP)** | **1,025** | **468** |
| **False Negatives (FN)** | **355** | **423** |
| **True Positives (TP)** | 329 | 261 |
| **True Negatives (TN)** | 587 | 1,144 |

---

## 2. Uncertainty Analysis (1,000 Bootstrap Resamples)
Non-parametric bootstrap estimation (1,000 resamples with replacement, `random_state=42`) on the 2,296 independent observations:

| Metric / Contrast | Point Estimate | 95% Bootstrap Confidence Interval |
|---|---|---|
| **ML v1 Scam F1 (Threshold 0.35)** | **0.3229** | **[0.2978, 0.3498]** |
| **Rules Only Scam F1** | **0.3694** | **[0.3369, 0.4023]** |
| **Difference (Rules F1 minus ML F1)** | **+0.0466** | **[0.0112, 0.0804]** |

- **Confidence Interval Decision**:
  The 95% bootstrap confidence interval for the performance difference (`Rules F1 − ML F1`) is **[0.0112, 0.0804]**.
  Because this interval **does NOT include 0** (strictly positive lower bound of +0.0112), the heuristic rules engine achieves a **statistically significantly higher Scam F1** than ML v1 on the deduplicated primary external benchmark at the 95% confidence level.

---

## 3. Subgroup Re-check on the Primary Set
Re-assessing subgroup vulnerabilities on the 2,296 deduplicated messages using `URL_RE_V2`:

### Benign Carrier Subgroups (`label = 0`, Total Carrier n = 847)
Texts starting with `[TB]` or containing carrier brand names (`viettel`, `vinaphone`, `mobifone`, `vietnamobile`):

| Carrier Subgroup | Subgroup Sample Size (n) | ML False Positives (FP) | ML FP Rate | Rules False Positives (FP) | Rules FP Rate |
|---|---|---|---|---|---|
| **Carrier with URL (`URL_RE_V2`)** | **599** | 500 | **0.8347** (83.47%) | 230 | **0.3840** (38.40%) |
| **Carrier without URL** | **248** | 155 | **0.6250** (62.50%) | 24 | **0.0968** (9.68%) |
| **Total Benign Carrier** | **847** | 655 | **0.7733** (77.33%) | 254 | **0.2999** (29.99%) |

### Scam Subgroup Without URL (`label = 1`)
Scam messages with no hyperlink or domain matching `URL_RE_V2`:

| Scam Subgroup | Subgroup Sample Size (n) | ML True Positives (TP) | ML Recall at 0.35 | Rules True Positives (TP) | Rules Recall |
|---|---|---|---|---|---|
| **Scam without URL (`URL_RE_V2`)** | **229** | 69 | **0.3013** (30.13%) | 36 | **0.1572** (15.72%) |

---

## 4. Duplicate Carrier Template Analysis
In the full dataset, 385 duplicate rows were removed (298 benign, 87 scam). A cluster analysis was performed on the 15 most frequent benign templates:

| Rank | Total Occurrences | Duplicates Removed | Carrier Template? | Rules False Positive? | Text Snippet |
|---|---|---|---|---|---|
| 1 | 17 | 16 | Yes | Yes (score 85) | `[TB] NẠP THẺ ĐỦ ĐẦY - DATA XÀI NGAY! Tặng 20% giá trị tất cả thẻ nạp v...` |
| 2 | 17 | 16 | Yes | Yes (score 85) | `Quy khach co <AMOUNT> trong tai khoan. Bam goi *098*3# de co 3GB voi <...` |
| 3 | 12 | 11 | Yes | Yes (score 85) | `Quy khach co <AMOUNT> trong tai khoan. Bam goi *098*3# de co 3GB voi <...` |
| 4 | 10 | 9 | Yes | Yes (score 85) | `Doi thanh cong <NUMBER> tieu dung Viettel++ thanh 20 MB Data de Quy kh...` |
| 5 | 10 | 9 | Yes | Yes (score 85) | `[TB] NẠP THẺ TẶNG TIỀN - DÙNG LIỀN DATA! Tặng 20% giá trị tất cả thẻ n...` |
| 6 | 8 | 7 | Yes | Yes (score 85) | `Doi thanh cong <NUMBER> tieu dung Viettel++ thanh 20 MB Data de Quy kh...` |
| 7 | 8 | 7 | Yes | No (score 10) | `Quý khách đã đăng ký thành công gói ST5K: <AMOUNT>/ngày có 500MB sử dụ...` |
| 8 | 8 | 7 | Yes | No (score 10) | `Viettel TB: Từ <TIME>-<TIME> ngày <DATE>, gói ST60N sẽ gia hạn. Cước p...` |
| 9 | 7 | 6 | Yes | Yes (score 85) | `[TB] Tặng 20% giá trị tất cả thẻ nạp vào tài khoản viễn thông trong ng...` |
| 10 | 7 | 6 | Yes | Yes (score 85) | `[TB] NẠP THẺ TẶNG TIỀN - DÙNG LIỀN DATA! Tặng 20% giá trị tất cả thẻ n...` |
| 11 | 7 | 6 | No | Yes (score 85) | `Tai khoan cua Quy khach sap het, soan UT gui <NUMBER> (trong vong <TIM...` |
| 12 | 6 | 5 | Yes | Yes (score 85) | `Doi thanh cong <NUMBER> tieu dung Viettel++ thanh 20 MB Data de Quy kh...` |
| 13 | 6 | 5 | Yes | Yes (score 85) | `[TB] Tang 20% gia tri tat ca the nap trong ngay <DATE>. Tien KM su dun...` |
| 14 | 6 | 5 | Yes | Yes (score 85) | `Doi thanh cong <NUMBER> tieu dung Viettel++ thanh 20 MB Data de Quy kh...` |
| 15 | 6 | 5 | Yes | No (score 10) | `[TB] Tien ich Loi nhan thoai cua Viettel: Quy khach co cuoc goi nho tu...` |

### Quantitative Impact on Rules False Positives
- **Total Rules False Positives Removed Across All Duplicates**: **202** rows (dropping from 670 FP in full to 468 FP in dedup).
- **Rules False Positives Attributable to the Top 15 Templates**: Exactly **101 of 202 (50.00%)**.
- **Template Identity**: 14 of the top 15 templates are official telecom announcements (Viettel data top-ups, recharge bonuses, loyalty points). 12 of them contain keywords (`tài khoản`, `nạp thẻ`, `tiền`, `khuyến mại`) that repeatedly triggered rule false alarms in the full dataset. Collapsing these identical broadcast templates directly explains why the rules precision gained +6.55 percentage points upon deduplication.

---

## 5. Documentation of the Placeholder Artifact
An audit of tokenization formats between the model training/benchmark development splits (`dataset_v1/splits.csv`) and the primary external test set (`reports/test_d_dedup.csv`) demonstrates a severe structural discrepancy:

| Metric / Feature | Internal Splits (`dataset_v1/splits.csv`: TRAIN, TEST_A, TEST_B) | Primary External Test (`reports/test_d_dedup.csv`) |
|---|---|---|
| **Total Message Count** | 4,476 rows | 2,296 rows |
| **Contains `<NUMBER>` Token** | **0 rows** (0.00%) | **1291 rows** (**56.23%**) |
| **Contains Literal >=6 Digits or Phone Run (`0...`)** | **77 rows** (**1.72%**) | **6 rows** (**0.26%**) |

### Architectural Implication
- In the training splits (`splits.csv`), the canonical token `<NUMBER>` is **completely non-existent (0 occurrences)**. Numeric sequences and phone numbers remained raw digits or literal strings.
- In `test_d_dedup.csv`, phone numbers and long digit sequences were mechanically normalized to `<NUMBER>` during corpus ingestion per `SCHEMA.md` (affecting **56.23%** of all messages).
- Because ML Model v1 never observed the `<NUMBER>` token during training, it cannot associate this placeholder with telephone hotlines or bank accounts. Consequently, **cross-dataset comparisons regarding phone-number cues are fundamentally invalid**, representing a synthetic preprocessing artifact rather than a behavioral feature of the classifier.

---

## 6. Limitations
> [!IMPORTANT]
> - **Change in Test Set Composition**: Deduplication alters the marginal distribution of message types by penalizing mass-broadcast carrier templates that telecom users realistically receive repeatedly in practice.
> - **Sensitivity of the Heuristic Scanner**: The rules-only scanner's precision is heavily sensitive to test set duplication structure (gaining +6.55 pp in precision when 202 duplicate broadcast false alarms are removed), whereas ML v1's false positive rate remains elevated regardless of deduplication (FPR 62.50% even on non-URL carrier messages).
> - **Persistent In-Domain vs Out-of-Domain Gap**: While rules outperform ML on this external SMS corpus (F1 0.3694 vs 0.3229), both systems remain severely degraded compared to their in-distribution performance on `TEST_A` (ML F1 0.8449), demonstrating that domain shift and tokenization divergence remain the dominant bottlenecks.
