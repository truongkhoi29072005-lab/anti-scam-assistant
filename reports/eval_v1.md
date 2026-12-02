# Final Evaluation Report: Baseline Model v1

## 1. Experimental Setup & Configuration
- **Model Configuration Chosen**: `C3` (highest mean macro F1 during 5-fold CV on TRAIN)
- **Pipeline Architecture**:
  - Vectorizer: `TfidfVectorizer(analyzer='char_wb', min_df=2, ngram_range=(2, 5),
                sublinear_tf=True)`
  - Classifier: `CalibratedClassifierCV(cv=3,
                       estimator=LinearSVC(class_weight='balanced',
                                           random_state=42))`
- **Training Set**: 3,438 texts from `vi_dataset.csv` (3,054 Safe, 384 Scam)
- **Leakage Prevention**: Strictly leak-free. No overlap between TRAIN, TEST_A, or TEST_B. Zero exposure to TEST_A/TEST_B prior to final evaluation.

## 2. Test Performance Summary (Threshold = 0.5)

| Metric | TEST_A (SMS In-Distribution) | TEST_B (Social Media Out-of-Distribution) |
|---|---|---|
| **Total Samples** | 860 (764 Safe / 96 Scam) | 178 (32 Safe / 146 Scam) |
| **Scam Precision** | **0.9231** | **0.9444** |
| **Scam Recall** | **0.7500** | **0.1164** |
| **Scam F1** | **0.8276** | **0.2073** |
| **Scam F1 95% Bootstrap CI** | [0.7671, 0.8805] | [0.1176, 0.2959] |
| **Macro F1** | **0.9041** | **0.2651** |
| **ROC-AUC** | **0.9804** | **0.8146** |
| **PR-AUC** | **0.9226** | **0.9439** |
| **Confusion Matrix (TN, FP, FN, TP)** | [758, 6, 24, 72] | [31, 1, 129, 17] |
| **False Positives (FP)** | 6 | 1 |
| **False Negatives (FN)** | 24 | 129 |

## 3. Threshold Analysis (Reporting Only; Threshold NOT Chosen on Test)

### TEST_A
| Threshold | Scam Precision | Scam Recall | Scam F1 |
|---|---|---|---|
| 0.3 | 0.8200 | 0.8542 | 0.8367 |
| 0.4 | 0.8953 | 0.8021 | 0.8462 |
| 0.5 | 0.9231 | 0.7500 | 0.8276 |
| 0.6 | 0.9726 | 0.7396 | 0.8402 |
| 0.7 | 0.9846 | 0.6667 | 0.7950 |
| 0.8 | 1.0000 | 0.5833 | 0.7368 |
| 0.9 | 1.0000 | 0.4375 | 0.6087 |

### TEST_B
| Threshold | Scam Precision | Scam Recall | Scam F1 |
|---|---|---|---|
| 0.3 | 0.9783 | 0.3082 | 0.4688 |
| 0.4 | 0.9667 | 0.1986 | 0.3295 |
| 0.5 | 0.9444 | 0.1164 | 0.2073 |
| 0.6 | 1.0000 | 0.0959 | 0.1750 |
| 0.7 | 1.0000 | 0.0342 | 0.0662 |
| 0.8 | 1.0000 | 0.0205 | 0.0403 |
| 0.9 | 0.0000 | 0.0000 | 0.0000 |

## 4. Key Findings & Error Analysis
1. **In-Distribution vs Domain Shift**:
   - On **TEST_A** (in-domain Vietnamese SMS text), the model achieves high recall (0.7500) and strong ROC-AUC (0.9804).
   - On **TEST_B** (Vietnamese Facebook, banking scam alerts, and social media fraud), the model's performance reveals the impact of domain shift from SMS spam to sophisticated social media fraud.
2. **Error Distribution**:
   - Total FPs: 7 across both test sets (saved to `reports/errors_v1_fp.csv`).
   - Total FNs: 153 across both test sets (saved to `reports/errors_v1_fn.csv`).
