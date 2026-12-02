# Cross-Tabulation of Carrier Messages by URL Presence (TEST_D)

## 1. Subgroup Breakdown: Carrier Group (A)
Carrier Group A comprises benign messages (`label = 0`) that start with `[TB]` or contain carrier identifiers (`viettel`, `vinaphone`, `mobifone`, `vietnamobile`), case-insensitive (total n = 1073). Messages are partitioned by the presence of a hyperlink matching `URL_RE_V2`.

| Carrier Subgroup | Sample Size (n) | ML False Positives (FP >= 0.35) | ML False Positive Rate (FPR) | Rules False Positives (FP) | Rules False Positive Rate (FPR) |
|---|---|---|---|---|---|
| **Carrier with URL (URL_RE_V2)** | 796 | 643 | **0.8078** (80.78%) | 387 | **0.4862** (48.62%) |
| **Carrier without URL** | 277 | 166 | **0.5993** (59.93%) | 26 | **0.0939** (9.39%) |
| **Total Carrier Group (A)** | 1073 | 809 | **0.7540** (75.40%) | 413 | **0.3849** (38.49%) |

## 2. Assessment: Does the URL Explain Carrier False Positives?
The cross-tabulation reveals a divergence between the rule-based scanner and the machine learning model. For the heuristic rules engine, the presence of a URL largely accounts for carrier false positives: the rules false positive rate drops from **48.62%** on carrier messages with links down to **9.39%** (26 false alarms out of 277) on carrier messages without links. For ML Model v1, however, the presence of a URL contributes to but does not fully explain the carrier false positives: while the ML false positive rate is elevated to **80.78%** when links are present, it remains notably high at **59.93%** (166 false alarms out of 277) on link-free carrier notifications. This finding indicates that while hyperlinks are an exacerbating trigger, ML v1 is also heavily confounded by carrier administrative vocabulary, urgent account maintenance phrasing, and numeric/monetary placeholder tokens (`<AMOUNT>`, `<NUMBER>`) independent of URL presence.
