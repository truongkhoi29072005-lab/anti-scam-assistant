# Dataset v1 Summary & Splitting Specification

## 1. Split x Class Counts
| Split | Safe (Class 0) | Scam (Class 1) | Total |
|---|---|---|---|
| **TRAIN** (from vi_dataset.csv 80%) | 3054 | 384 | 3438 |
| **TEST_A** (from vi_dataset.csv 20% holdout) | 764 | 96 | 860 |
| **TEST_B** (deduplicated Source B: final_vietnamese_scam_50k, facebook_scam, social_media_scam) | 32 | 146 | 178 |
| **Total** | 3850 | 626 | 4476 |

- **splits.csv SHA-256**: `f8435e12a83bc9bb2896721a3ef96661de90366955c1e4a5b3a7d52d9339eb1f`
- **Leakage check**: Verified disjoint sets of normalized texts across all splits (`TRAIN ∩ TEST_A = ∅`, `TRAIN ∩ TEST_B = ∅`, `TEST_A ∩ TEST_B = ∅`).

## 2. Excluded Datasets and Rationales
The following 8 datasets from `dataset/` were intentionally excluded from `dataset_v1`:
1. **combined_dataset_v2.csv**: Excluded because it is the contaminated composite used to train the legacy model (`model.pkl`), containing over 62% English data and severe train-test overlap.
2. **combined_dataset.csv**: Excluded because it is a legacy composite that heavily overlaps with `combined_dataset_v2.csv` and contains English corpora.
3. **final_dataset_50k.csv**: Excluded because it is a single-class dataset (50,000 scam, 0 safe) with 86.9% artificial template duplication (only 6,559 unique texts), making false positive or specificity evaluation impossible.
4. **Fake Postings.csv**: Excluded because it is 100% English job postings and single-class (10,000 fraudulent).
5. **Nazario.csv**: Excluded because it is an English/multilingual email phishing corpus and single-class (1,565 phishing).
6. **CEAS_08.csv**: Excluded because it is an English email benchmark corpus (39,154 rows).
7. **Ling.csv**: Excluded because it is an English email corpus (2,859 rows).
8. **spam.csv**: Excluded because it is English SMS text (5,572 rows).

**Primary Exclusion Reason**: The product is targeted specifically at Vietnamese users detecting Vietnamese social media and chat scams. Injecting English datasets contaminates the feature vocabulary with irrelevant English tokens, distorting model calibration and evaluation.
