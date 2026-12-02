# Rules-Only Baseline Evaluation (scanner/message_scanner.py)

## 1. Methodological Note on Rule Isolation
- `scanner/message_scanner.py` normally attempts to execute `joblib.load("model/model.pkl")` upon module import.
- To guarantee **zero AI or model involvement**, `os.path.exists` was mocked to return `False` during module import, and `message_scanner.model` was explicitly set to `None`.
- Consequently, the evaluation strictly tested the pure heuristic engine: regex normalization, the 5 scam keyword categories (`Banking Scam`, `Job Scam`, `Fake Delivery Scam`, `Phishing Scam`, `Prize Scam`), and pattern score accumulation.

## 2. Rules Performance Summary

| Metric | TEST_A (SMS) | TEST_B (Social Media) |
|---|---|---|
| **Total Samples** | 860 (764 Safe / 96 Scam) | 178 (32 Safe / 146 Scam) |
| **Scam Precision** | **1.0000** | **0.9649** |
| **Scam Recall** | **0.0104** | **0.3767** |
| **Scam F1** | **0.0206** | **0.5419** |
| **Scam F1 95% Bootstrap CI** | [0.0000, 0.0682] | [0.4559, 0.6267] |
| **Macro F1** | **0.4810** | **0.4670** |
| **ROC-AUC (Risk Score)** | **0.5052** | **0.6571** |
| **PR-AUC (Risk Score)** | **0.1209** | **0.8747** |
| **Confusion Matrix (TN, FP, FN, TP)** | [764, 0, 95, 1] | [30, 2, 91, 55] |
| **False Positives (FP)** | 0 | 2 |
| **False Negatives (FN)** | 95 | 91 |

## 3. Comparison vs ML Baseline v1
- **TEST_A**:
  - Rules Scam F1: **0.0206** vs ML v1 Scam F1: **0.8276**
  - The keyword rules miss translated SMS spam patterns (high false negative count: 95) because the rule dictionary is heavily tuned for modern Vietnamese banking/job scams rather than general SMS promotions.
- **TEST_B**:
  - Rules Scam F1: **0.5419** vs ML v1 Scam F1: **0.2073**
  - On domain-specific Vietnamese social media and banking fraud, the targeted rules achieve precision of 0.9649 and recall of 0.3767.
