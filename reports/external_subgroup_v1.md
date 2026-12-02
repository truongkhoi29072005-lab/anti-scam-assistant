# Exploratory Subgroup Analysis Report (TEST_D: Vietnamese SMS Benchmark)

## 1. Overview and Setup
- **Dataset**: `dataset_v1/external/test_d.csv` (Total samples: 2681; Benign label 0: 1910, Scam label 1: 771).
- **ML Model**: `model/v1/model_v1.joblib` evaluated at frozen cross-validation threshold **0.35**.
- **Rules Engine**: `scanner/message_scanner.py` evaluated in pure rule mode (`os.path.exists` mocked False, `model = None`).
- **URL Regex Definition**:
  ```regex
  https?://\S+|www\.\S+|\b\S+\.(com|vn|net|org|info|xyz|top|vip|club|cc|site|me)\b
  ```
  *(Case-insensitive match).*

---

## 2. Benign Subgroups Analysis (Label 0, Total n = 1910)
Investigating whether carrier/telecom broadcast notices disproportionately trigger false alarms.

- **Group A (Carrier / Telecom / [TB])**: Texts starting with `[TB]` or containing carrier brand tokens (`viettel`, `vinaphone`, `mobifone`, `vietnamobile`, `my viettel`).
- **Group B (Other Benign)**: All remaining benign messages.

| Subgroup | Sample Size (n) | ML False Positives (FP) | ML FP Rate | Rules False Positives (FP) | Rules FP Rate |
|---|---|---|---|---|---|
| **Group A (Carrier / [TB])** | 1073 | 809 | **0.7540** (75.40%) | 413 | **0.3849** (38.49%) |
| **Group B (Other Benign)** | 837 | 388 | **0.4636** (46.36%) | 257 | **0.3070** (30.70%) |

**Key Finding**:
The ML false positive rate is drastically elevated on carrier announcements (**75.40%** in Group A vs **46.36%** in Group B). Official carrier messages often include customer portals, service activation links, and formal account maintenance alerts which ML v1 (trained on translated general spam) heavily misclassifies as phishing.

---

## 3. Scam Subgroups Analysis (Label 1, Total n = 771)
Investigating whether scam detection capability depends on the presence of explicit hyperlinks.

- **Group C (Scam with URL)**: Scam messages matching the URL regex.
- **Group D (Scam without URL)**: Scam messages with no URL matching the regex.

| Subgroup | Sample Size (n) | ML True Positives (TP) | ML Recall at 0.35 | Rules True Positives (TP) | Rules Recall |
|---|---|---|---|---|---|
| **Group C (Scam with URL)** | 454 | 269 | **0.5925** (59.25%) | 229 | **0.5044** (50.44%) |
| **Group D (Scam without URL)** | 317 | 97 | **0.3060** (30.60%) | 48 | **0.1514** (15.14%) |

**Key Finding**:
Both ML and rule detection drop sharply when scam messages lack explicit URLs. ML recall drops from **59.25%** to **30.60%**, while heuristic rules recall collapses from **50.44%** down to **15.14%**. The rules rely heavily on link patterns (`http`, `www`, suspicious TLDs), rendering them blind to text-only or obfuscated scams.

---

## 4. Ranking Performance Within Subsets

Evaluated on all texts (both benign and scam) stratified by URL presence:

| Subset | Total Samples (n) | Benign (0) | Scam (1) | ML Model ROC-AUC | Rules Engine ROC-AUC |
|---|---|---|---|---|---|
| **Texts WITH URL** | 1545 | 1091 | 454 | **0.3787** | **0.5168** |
| **Texts WITHOUT URL** | 1136 | 819 | 317 | **0.4299** | **0.4489** |

**Key Finding**:
Within messages containing a URL, ML ROC-AUC is inverted at **0.3787** (< 0.50), reflecting that legitimate messages with links are assigned higher scam probabilities than actual phishing texts with links. Within messages lacking URLs, both models perform close to random chance (ML ROC-AUC: 0.4299, Rules ROC-AUC: 0.4489).

---

## 5. Headline Comparison Uncertainty (Bootstrap 1,000 Resamples)

Bootstrap estimation with 1,000 resamples (`random_state=42`) on the full `TEST_D` dataset (n = 2681):

| Metric | Point Estimate | 95% Bootstrap Confidence Interval |
|---|---|---|
| **ML v1 Scam F1 (Threshold 0.35)** | **0.3136** | **[0.2890, 0.3376]** |
| **Rules Only Scam F1** | **0.3225** | **[0.2926, 0.3516]** |
| **Difference (Rules F1 minus ML F1)** | **0.0088** | **[-0.0221, 0.0394]** |

- **Confidence Interval Check for Difference**:
  The 95% bootstrap confidence interval for `Rules F1 - ML F1` is **[-0.0221, 0.0394]**.
  Because this interval **includes 0**, there is **no statistically significant difference** between the headline performance of ML v1 and the rules-only engine on TEST_D at the 95% confidence level.

---

## 6. Interpretation Limits
> [!IMPORTANT]
> - **Exploratory Nature**: This subgroup analysis is strictly exploratory and diagnostic, designed to explain root causes of domain generalization failure on the external benchmark.
> - **Evaluation Integrity**: The findings must **NOT** be used to alter, retrain, or tune the model weights, rule definitions, pattern dictionaries, or classification thresholds on TEST_D.
> - **Domain Specificity**: The high false positive rate on carrier broadcasts highlights a domain discrepancy between the translated SMS training corpus and genuine Vietnamese carrier infrastructure notifications.
