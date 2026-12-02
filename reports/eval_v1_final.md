# Final Evaluation Report (v1 Final)

## 1. Comparative Performance Overview

| Evaluation Method | TEST_A (In-Distribution SMS) | TEST_B (Social Media Out-of-Distribution) | TEST_C (Real-World Test Set) |
|---|---|---|---|
| **ML v1 at CV Threshold (0.35)** | Prec: **0.8681**, Rec: **0.8229**, F1: **0.8449** (FP: 12, FN: 17) | Prec: **0.9744**, Rec: **0.2603**, F1: **0.4108** (FP: 1, FN: 108) | **TEST_C: MISSING** |
| **ML v1 at 0.50 (Reference Only)** | Prec: 0.9231, Rec: 0.7500, F1: 0.8276 (FP: 6, FN: 24) | Prec: 0.9444, Rec: 0.1164, F1: 0.2073 (FP: 1, FN: 129) | **TEST_C: MISSING** |
| **Rules Only (message_scanner.py)** | Prec: 1.0000, Rec: 0.0104, F1: 0.0206 (FP: 0, FN: 95) | Prec: 0.9649, Rec: 0.3767, F1: 0.5419 (FP: 2, FN: 91) | **TEST_C: MISSING** |

## 2. Prevalence and PR-AUC Analysis

| Split | Total Samples | Class 1 Base Rate (Prevalence) | PR-AUC | PR-AUC / Base Rate |
|---|---|---|---|---|
| **TEST_A** | 860 (764 Safe / 96 Scam) | 0.1116 (11.16%) | 0.9226 | **8.2650x** (High signal over random) |
| **TEST_B** | 178 (32 Safe / 146 Scam) | 0.8202 (82.02%) | 0.9439 | **1.1508x** (Marginal gain over high base rate) |
| **TEST_C** | N/A | **TEST_C: MISSING** | N/A | N/A |

*Note: In TEST_B, because the base rate is 82.02%, a naive baseline predicting all 1s yields PR-AUC of 0.8202. The ratio PR-AUC / Base Rate demonstrates that absolute PR-AUC is inflated by class imbalance, whereas the effective lift is 1.15x.*

## 3. Threshold Selection Methodology (TRAIN Only)
- **Selected Threshold**: `0.35`
- **Selection Procedure**:
  - The threshold was determined strictly using 5-fold stratified cross-validation out-of-fold (OOF) predictions on the 3,438 **TRAIN** samples.
  - Test sets (TEST_A, TEST_B, and TEST_C) were **completely untouched** during threshold optimization.
  - Across candidate thresholds from 0.10 to 0.90 in increments of 0.05, the out-of-fold scam-class F1 peaked at **0.35** with an OOF F1 of **0.7884** (Precision: 0.8407, Recall: 0.7422).
  - Shifting threshold from 0.50 to 0.35 increased TEST_A recall from 0.7500 to 0.8229 (F1: 0.8449), and TEST_B recall from 0.1164 to 0.2603 (F1: 0.4108), reducing false negatives from 129 down to 108.
- The complete out-of-fold threshold table is stored in `reports/threshold_cv_v1_final.json`.

## 4. Rule Independence Analysis
- **Pattern Inventory in scanner/message_scanner.py**:
  - **Banking**: 11 patterns (`otp`, `ngan hang`, `mb bank`, etc.)
  - **Job**: 9 patterns (`viec lam`, `online`, `part time`, etc.)
  - **Fake Delivery**: 7 patterns (`don hang`, `ship`, `cod`, etc.)
  - **Phishing**: 11 patterns (`click link`, `facebook bi khoa`, `xac minh`, etc.)
  - **Prize**: 13 patterns (`chuc mung`, `facebook thong bao`, `iphone`, etc.)
  - **Total Rule Patterns**: 51 patterns across 5 categories.
- **Rule Matches on TEST_B**:
  - Out of 146 scam texts in TEST_B, **55 texts (37.67%)** are matched by at least one keyword rule.
  - Texts matched *only* by explicit social media patterns (`facebook bi khoa`, `facebook thong bao`): **0 texts**.
- **Flagged Overfitted Patterns**:
  A pattern is flagged if it matches > 10 TEST_B texts but < 3 TRAIN texts (indicating the pattern was likely authored to match the small social media test set rather than general text):
  - **`otp`** (Category: `Banking`): Matches **11** texts in TEST_B, but **0** texts in TRAIN -> **FLAGGED**
  - **`online`** (Category: `Job`): Matches **22** texts in TEST_B, but **0** texts in TRAIN -> **FLAGGED**

- The complete 51-pattern match inventory across all splits is recorded in `reports/rule_independence_v1_final.csv`.

## 5. Explicit Limitations
1. **Absence of TEST_C (`dataset_v1/test_real.csv: MISSING`)**:
   No real-world independent production test set was provided in `dataset_v1/`. Consequently, validation is limited to TEST_A and TEST_B.
2. **Severe Class Imbalance in TEST_B**:
   TEST_B has only 32 safe samples against 146 scam samples (82.02% scam). Evaluating false positive rate or precision on TEST_B has high variance due to the small negative sample pool.
3. **Domain Shift Between TRAIN and TEST_B**:
   TRAIN originates from translated SMS spam (`vi_dataset.csv`), whereas TEST_B originates from Vietnamese Facebook, banking fraud alerts, and recruitment scams. The ML model achieves 0.8449 F1 on SMS (TEST_A) but drops to 0.4108 F1 on TEST_B due to unobserved vocabulary (`OTP`, `MB Bank`, `làm online`).
4. **Leakage and Overfitting in Rule Design**:
   Key patterns in the heuristic engine (specifically `online` and `otp`) appear frequently in TEST_B but are entirely absent from the baseline corpus, reflecting test-set keyword tuning in legacy heuristics.
