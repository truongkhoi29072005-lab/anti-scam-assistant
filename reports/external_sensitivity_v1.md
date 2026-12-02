# Sensitivity and Duplicate Analysis Report (TEST_D: Vietnamese SMS Benchmark)

## 1. Duplicates Inside TEST_D
An exact-duplicate audit was performed on `dataset_v1/external/test_d.csv` by comparing normalized text strings (Unicode NFC, whitespace collapsed, trimmed, lowercased):

- **Original Row Count**: **2,681** rows (1,910 Benign / label 0; 771 Scam / label 1).
- **Exact Duplicate Rows Identified**: **385** rows.
  - **Benign Duplicates (Label 0)**: **298** rows.
  - **Scam Duplicates (Label 1)**: **87** rows.
  - **Cross-Label Conflicting Duplicates**: **0** rows.
- **Unique Rows Retained (First Occurrence Kept)**: **2,296** rows (1,612 Benign; 684 Scam).
- **Deduplicated File Output**: Exported to [`reports/test_d_dedup.csv`](file:///D:/scam-project/reports/test_d_dedup.csv) preserving all original columns (`text, label, label_source, source_file`).

---

## 2. Sensitivity Table: Full TEST_D vs Deduplicated TEST_D

Evaluation of ML Model v1 (frozen cross-validation threshold `0.35`) and the Rules-Only Scanner (`message_scanner.py` with `model = None`) across both corpora:

| Evaluation Setup | Model / Method | Precision | Recall | F1 | False Positives (FP) | False Negatives (FN) | True Positives (TP) | True Negatives (TN) |
|---|---|---|---|---|---|---|---|---|
| **Full TEST_D** (n = 2,681; 771 Scam) | **ML v1 @ 0.35** | **0.2342** | **0.4747** | **0.3136** | 1,197 | 405 | 366 | 713 |
| **Deduplicated** (n = 2,296; 684 Scam) | **ML v1 @ 0.35** | **0.2430** | **0.4810** | **0.3229** | 1,025 | 355 | 329 | 587 |
| *Difference (Dedup − Full)* | *ML v1 @ 0.35* | *+0.0088* | *+0.0063* | *+0.0092* | *-172* | *-50* | *-37* | *-126* |
| | | | | | | | | |
| **Full TEST_D** (n = 2,681; 771 Scam) | **Rules Only** | **0.2925** | **0.3593** | **0.3225** | 670 | 494 | 277 | 1,240 |
| **Deduplicated** (n = 2,296; 684 Scam) | **Rules Only** | **0.3580** | **0.3816** | **0.3694** | 468 | 423 | 261 | 1,144 |
| *Difference (Dedup − Full)* | *Rules Only* | *+0.0655* | *+0.0223* | *+0.0470* | *-202* | *-71* | *-16* | *-96* |

### Key Sensitivity Findings
1. **Model Robustness to Duplication**:
   - Deduplication yields negligible changes to ML v1 metrics: Precision increases by +0.0088 (+0.88 pp) and F1 increases by +0.0092 (+0.92 pp). The core failure mode (elevated false alarms on administrative carrier patterns) persists with 1,025 false positives out of 1,612 benign messages (63.59% FPR).
2. **Rules Sensitivity to Repeated False Positives**:
   - The Rules-Only engine exhibits higher sensitivity to deduplication: Precision rises from **0.2925** to **0.3580** (+6.55 pp) and F1 from **0.3225** to **0.3694** (+4.70 pp). This is because 202 false-positive rows in the full dataset were repetitive instances of standard carrier broadcast templates matching heuristic triggers.

---

## 3. Phone-Number Cue in Scam Rows Without a URL

Scam messages (`label = 1`) that do not contain any hyperlink or domain matching the extended regex `URL_RE_V2` were audited for phone contact cues:
- Definition of phone cues: presence of the canonical `<NUMBER>` token (produced during corpus import for masked digit runs) OR explicit phone-format digit sequences (`\b0\d{9,10}\b`).

| Dataset Scope | Scam Rows Without URL (n) | Contains `<NUMBER>` Token | Contains Literal Phone Digits (`0...`) | Contains Any Phone Cue | Share of Subgroup |
|---|---|---|---|---|---|
| **Full TEST_D** | **303** | 232 | 0 | **232** | **0.7657** (76.57%) |
| **Deduplicated TEST_D** | **229** | 158 | 0 | **158** | **0.6900** (69.00%) |

**Core Finding**:
Among scam messages lacking URLs in Full TEST_D, **76.57%** (232 of 303) contain phone contact cues (specifically `<NUMBER>` placeholders representing masked 10/11-digit phone numbers and hotline numbers). Literal unmasked 10-digit numbers (`0...`) are absent (0 occurrences) because raw digit sequences were mechanically masked or filtered during corpus ingestion per `SCHEMA.md`.

---

## 4. Limitations
> [!IMPORTANT]
> - **Descriptive, Non-Causal Count**: The observation that 76.57% of non-URL scam messages contain phone cues is strictly a descriptive attribute of the corpus. It does not establish that phone-number presence is a causal scam indicator, nor does it guarantee that conditioning on phone cues would improve out-of-domain classification accuracy without elevating false positives on benign contact texts.
> - **Ingestion Artifacts**: The absence of unmasked phone numbers reflects benchmark ingestion rules (Rule 2 dropping sensitive unmasked sequences and token mapping to `<NUMBER>`), rather than the intrinsic format of real-world scam SMS.
> - **Read-Only Protocol Integrity**: These sensitivity and cue analyses are diagnostic and have not been used to adjust model weights, rule conditions, or classification thresholds.
