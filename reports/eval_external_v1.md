# External Benchmark Evaluation Report (TEST_D: Vietnamese SMS Quality-Assured Benchmark)

## 1. Provenance and Version Pin
This external benchmark evaluates Model v1 and the rule-based scanner on an independent, published third-party Vietnamese SMS corpus, maintained completely held-out of training and evaluation threshold selection.

| Property | Value / Description |
|---|---|
| **Dataset Name** | Vietnamese Quality-Assured SMS Scam Dataset (Official Release) / *Quality-Assured Vietnamese SMS Phishing Dataset* |
| **Authors** | Tran Nguyen Thai Tuan (lead), Le Hoang Khang, Nguyen Minh Tai, Nguyen Van Thang, Mai Hoang Dinh (advisor) |
| **Source URL** | [https://huggingface.co/datasets/trannguyenthaituan/vietnamese_sms_dataset](https://huggingface.co/datasets/trannguyenthaituan/vietnamese_sms_dataset) |
| **Licence** | Creative Commons Attribution 4.0 International (CC BY 4.0) |
| **Label Reference** | Team Chống Lừa Đảo list of ~50,000 malicious URLs |
| **Pinned File** | `full_dataset.csv` |
| **SHA-256** | `8a29d50a6335c8938b8beef0a3daf57d276e880244394da453bc656f5a4c7847` (Verification: **MATCHED**) |
| **Total Raw Rows** | 2,991 rows (2,193 `benign` / label 0; 798 `scam` / label 1) |

**Citation**:
```bibtex
@article{tuan2026vietnamese_sms_phishing,
  title={Vietnamese SMS Dataset with Quality Assurance},
  author={Tran, Nguyen Thai Tuan and Le, Hoang Khang and Nguyen, Minh Tai and Nguyen, Van Thang and Mai, Hoang Dinh},
  journal={IEEE Access},
  year={2026}
}
```

---

## 2. Mapping and Drop Summary (Steps 3–5)

### Placeholder Mapping (Step 3)
Following `scripts/sms_import.py`, mechanical allowlist mapping was applied to standardize bracketed placeholder tokens into canonical angle-bracket tags. Prefix tags representing message text (e.g. `[TB]`, `[QC]`, and brand names like `[PUBG]`, `[LAZADA]`) were left untouched as message body per protocol.

| Source Placeholder | Target Replacement | Messages Affected |
|---|---|---|
| `[PHONE]` | `<PHONE>` | 0 |
| `[BANK_ACC]` | `<ACCOUNT>` | 0 |
| `[MONEY]` | `<AMOUNT>` | 1,802 |
| `[DATE]` | `<DATE>` | 548 |
| `[TIME]` | `<TIME>` | 748 |
| `[NAME]` | `<NAME>` | 131 |
| `[OTP]` | `<OTP>` | 0 |
| `[URL]` | `<URL>` | 1 |
| `[NUMBER]` | `<NUMBER>` | 1,582 |
| `[POINT]` | `<NUMBER>` | 144 |

### Row-Drop Rule (Step 4)
Applied Rule 2 from `SCHEMA.md` (`sms_transcribe.problems`): rows containing sensitive unmasked patterns (such as raw one-time codes or e-mail addresses) were dropped rather than repaired.

- **Total Rows Dropped**: **310** (Benign / 0: **283**, Scam / 1: **27**)
- **Rows Kept**: **2,681** (Benign / 0: **1,910**, Scam / 1: **771**)
- **Breakdown of Drop Reasons**:
  - `a digit run of four or more outside a link or an amount`: **304** occurrences (predominantly unmasked OTP numbers)
  - `an e-mail-shaped @`: **7** occurrences
  *(Note: 1 row triggered both rejection reasons).*

### Overlap Check and Final TEST_D Split (Step 5)
- All kept texts were normalized (Unicode NFC, collapsed whitespace, trimmed).
- Tested against the 4,476 unique normalized texts in `TRAIN`, `TEST_A`, and `TEST_B` (`dataset_v1/splits.csv`).
- **Overlapping Rows Found**: **0** (Removed: 0).
- Cleaned dataset exported to `dataset_v1/external/test_d.csv` with schema: `text, label, label_source, source_file`.
- **Final TEST_D Size**: **2,681** rows (1,910 `benign` / label 0; 771 `scam` / label 1).

---

## 3. Results Table (Step 6 & Step 7)

Evaluated on all 2,681 samples of `TEST_D` for the scam class (`label = 1`). Threshold for ML v1 (`0.35`) was frozen from 5-fold cross-validation on TRAIN (`reports/threshold_cv_v1_final.json`) with zero tuning on TEST_D.

| Method / Model | Threshold | Precision | Recall | F1 | False Positives (FP) | False Negatives (FN) | Confusion Matrix (TN, FP, FN, TP) |
|---|---|---|---|---|---|---|---|
| **ML v1 (Primary CV Threshold)** | **0.35** | **0.2342** | **0.4747** | **0.3136** | **1,197** | **405** | [713, 1197, 405, 366] |
| **ML v1 (Reference Only)** | 0.50 | 0.2188 | 0.3268 | 0.2621 | 900 | 519 | [1010, 900, 519, 252] |
| **Rules Only (`message_scanner.py`)** | Default | **0.2925** | **0.3593** | **0.3225** | **670** | **494** | [1240, 670, 494, 277] |

---

## 4. Base Rate and PR-AUC Analysis

| Split / Method | Total Samples | Scam Base Rate (Prevalence) | ROC-AUC | PR-AUC | PR-AUC / Base Rate |
|---|---|---|---|---|---|
| **TEST_D — ML Model v1** | 2,681 (1,910 Benign / 771 Scam) | **0.2876** (28.76%) | **0.4004** | **0.2329** | **0.8098x** |
| **TEST_D — Rules Only** | 2,681 (1,910 Benign / 771 Scam) | **0.2876** (28.76%) | **0.4926** | **0.2966** | **1.0313x** |

### Key Diagnostic Observations
1. **Severe Inversion of Model Ranking (ROC-AUC = 0.4004)**:
   - Model v1 achieves an ROC-AUC of 0.4004 and a PR-AUC of 0.2329, which is below the random prevalence base rate of 0.2876 (PR-AUC / Base Rate = **0.8098x**).
   - This occurs because authentic telecom service notifications (`[TB]`, My Viettel, Vietnamobile, banking notices) in Vietnam frequently contain technical phrases, links, and customer service contact patterns that ML v1—trained predominantly on translated SMS spam—confuses with phishing, causing 1,197 false positives out of 1,910 benign texts.
2. **Heuristic Baseline Parity**:
   - The pure keyword rule scanner (`message_scanner.py` without AI) achieves an F1 of 0.3225 (Precision: 0.2925, Recall: 0.3593), marginally outperforming the ML model's F1 of 0.3136 at threshold 0.35, primarily due to fewer false alarms (670 FP vs 1,197 FP).
   - Rules PR-AUC / Base Rate is **1.0313x**, indicating near-random discriminative power on this benchmark corpus.

---

## 5. Limitations

1. **URL-List Labelling Reference**:
   The ground truth labels were assigned by the benchmark authors primarily via domain matching against Team Chống Lừa Đảo's registry of ~50,000 blacklisted phishing domains. As a result, the labels heavily capture whether a message contains an external flagged link rather than holistic natural language scam semantics. Legitimate administrative SMS messages containing customer care portals or registration links are classified as benign, even if they share urgent phrasing with phishing campaigns.
2. **Omission of Template-Grouping Filtering**:
   The source project's full protocol (`sms_templates.py` and `sms_split.py`) applies a template-grouping step that removes repetitive nationwide carrier notices or recurring broadcast templates shared across inboxes. That template-grouping check was **NOT** executed here; all 2,681 passing rows were evaluated directly as independent samples.
3. **Dropped Sensitive One-Time Code Rows**:
   A total of 310 messages (mostly benign carrier OTP notifications containing raw 4+ digit codes) failed `SCHEMA.md` Rule 2 and were excluded. Consequently, this benchmark reflects the quality-assured sanitized subset rather than the raw 2,991-message corpus.
4. **Tokenization and Normalization Discrepancies vs TEST_A / TEST_B**:
   Performance on TEST_D cannot be directly compared to TEST_A (in-distribution translated SMS) or TEST_B (social media posts). TEST_D utilizes anonymized placeholder tokens (`<AMOUNT>`, `<NUMBER>`, `<TIME>`, `<DATE>`), whereas TRAIN, TEST_A, and TEST_B retained unmasked literal amounts and timestamps. This domain and feature shift degrades ML v1's character n-gram representations.
