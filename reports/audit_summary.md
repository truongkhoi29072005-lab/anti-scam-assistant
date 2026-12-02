# Audit Summary: Anti-Scam Assistant Dataset & Training Pipeline

## 1. Files usable for a binary scam/safe evaluation (and why)
- **vi_dataset.csv**: Contains both classes (4,427 safe, 693 scam in non-empty rows; mapped from ham/spam) and 96.54% Vietnamese content. Usable for evaluating Vietnamese message-level classification, though it represents machine-translated SMS rather than native social media fraud.
- **final_vietnamese_scam_50k.csv**: Contains both classes (110 scam, 20 safe; 130 rows total) and 100% Vietnamese content covering realistic banking and social media scam messages. Usable as a focused test set, but highly imbalanced towards scam.
- **facebook_scam.csv**: Contains both classes (34 scam, 11 safe; 45 rows total) and 100% Vietnamese content. Usable as a targeted test set for social media posts and comments.
- **social_media_scam.csv**: Contains both classes (31 scam, 10 safe; 41 rows total) and 100% Vietnamese content. Usable as a mini-evaluation set, but heavily redundant with facebook_scam.csv (38 shared texts).
- **CEAS_08.csv & Ling.csv**: Both contain balanced binary classes (CEAS_08: 21,842 scam / 17,312 safe; Ling: 458 scam / 2,401 safe), but both are exclusively English email corpora. Usable only if evaluating general English email spam, NOT a Vietnamese social media scam assistant.
- **spam.csv**: Contains both classes (747 scam / 4,825 safe), but is exclusively English SMS text. Usable only for English SMS benchmark comparisons.

## 2. Files that should be excluded (and why)
- **final_dataset_50k.csv**: EXCLUDE. Single-class dataset (50,000 scam, 0 safe), preventing any evaluation of false positive rate, specificity, or ROC-AUC. Furthermore, it has extreme artificial redundancy (43,441 duplicate rows out of 50,000; only 6,559 unique texts).
- **Fake Postings.csv**: EXCLUDE. Single-class dataset (10,000 fraudulent, 0 legitimate), English job postings, and domain-incompatible with Vietnamese chat and social media scams.
- **Nazario.csv**: EXCLUDE. Single-class dataset (1,565 phishing, 0 safe) of English and multilingual email phishing.
- **combined_dataset_v2.csv**: EXCLUDE from fair evaluation. This is the training set used to fit the deployed model (model.pkl). Evaluating the model on it introduces massive train-test leakage. It is also an artificial composite dominated by English job postings and SMS.
- **combined_dataset.csv**: EXCLUDE from fair evaluation. A legacy composite that shares 2,502 texts with combined_dataset_v2.csv and is contaminated with English text.

## 3. Vietnamese data available, in total rows and unique texts
- **Dedicated Vietnamese Datasets**:
  - vi_dataset.csv: 5,569 total rows (5,120 valid non-empty rows, 4,298 unique normalized texts).
  - final_dataset_50k.csv: 50,000 total rows (50,000 valid non-empty rows, 6,559 unique normalized texts).
  - final_vietnamese_scam_50k.csv: 130 total rows (130 valid non-empty rows, 130 unique normalized texts).
  - facebook_scam.csv: 45 total rows (45 valid non-empty rows, 45 unique normalized texts).
  - social_media_scam.csv: 41 total rows (41 valid non-empty rows, 41 unique normalized texts).
- **Combined Totals**:
  - Total raw rows across dedicated Vietnamese files: 55,785
  - Total valid non-empty rows: 55,336
  - Total unique normalized texts (deduplicated union): 10,947
- **Realistic / Multi-class Vietnamese Data** (excluding single-class synthetic final_dataset_50k.csv):
  - Total raw rows: 5,785
  - Total valid non-empty rows: 5,336
  - Total unique normalized texts: 4,476 (4,036 safe, 440 scam)

## 4. Leakage risks found (overlaps between files)
- **Severe Training Contamination of Evaluation Sets**:
  The active training dataset (combined_dataset_v2.csv) directly absorbed almost all existing Vietnamese evaluation samples:
  - 123 of 130 texts in final_vietnamese_scam_50k.csv (94.6% overlap).
  - 38 of 45 texts in facebook_scam.csv (84.4% overlap).
  - 34 of 41 texts in social_media_scam.csv (82.9% overlap).
  - 2,857 texts in vi_dataset.csv.
  - 3,000 texts in Fake Postings.csv and 1,979 texts in spam.csv.
  As a result, no clean, independent Vietnamese held-out test set currently exists in the repository for model.pkl.
- **Near-Identity Between Evaluation Sets**:
  facebook_scam.csv and social_media_scam.csv share 38 identical texts (92.7% of social_media_scam is duplicated from facebook_scam).
- **Cross-File Synthetic Overlap**:
  final_vietnamese_scam_50k.csv shares 88 identical texts with final_dataset_50k.csv.
- **Internal Template Duplication**:
  final_dataset_50k.csv contains 43,441 duplicate rows (86.9% duplication rate) where identical template phrases appear up to 40 times each.

## 5. Pipeline problems found in train.py
- **Severe Language and Domain Mismatch in Training Data**:
  combined_dataset_v2.csv contains 62.58% English text (including 3,000 English fake job postings from Fake Postings.csv and ~2,000 English SMS from spam.csv). A model trained on this mixture learns English corporate job posting patterns rather than Vietnamese social media scam nuance.
- **Global Preprocessing Before Train/Test Split**:
  train.py performs regex cleaning (clean_text), lowercasing, and label filtering on the full DataFrame (lines 84–102) before calling train_test_split (line 122). While TfidfVectorizer is correctly isolated within the Pipeline, full-table transformations before splitting represent poor pipeline hygiene.
- **Artificially Inflated Evaluation Metrics**:
  The evaluation in train.py splits combined_dataset_v2.csv randomly. Because the dataset was assembled from synthetic template expansions and downsampled English benchmarks, near-duplicate texts cross the train/test boundary, yielding artificially high accuracy (>98%) that does not generalize to real Vietnamese scams.
- **No Evaluation Persistence or Model Versioning**:
  train.py prints metrics only to the console and does not write evaluation reports, test metrics, or confusion matrices to disk. Furthermore, executing train.py directly overwrites model/model.pkl without a safety check or version tag.

## 6. Uncertain / could not determine
- **Generator Script of final_dataset_50k.csv**: The file contains 50,000 synthetic banking and job scam sentences with massive redundancy, but the generator script that synthesized them is not present in the workspace.
- **Translation Provenance of vi_dataset.csv**: The dataset matches the UCI SMS Spam Collection translated into Vietnamese (with 449 rows lost as null/empty text), but the translation tooling and quality validation process are unrecorded.
- **Purpose of English Email Datasets**: CEAS_08.csv (39,154 rows), Ling.csv (2,859 rows), and Nazario.csv (1,565 rows) are present in dataset/ but untouched by all project scripts. It cannot be determined whether they are abandoned experiments or intended for future email phishing extensions.
- **Discrepancy in final_vietnamese_scam_50k.csv**: The file is named with "50k" but contains only 130 rows. It cannot be determined whether the generation script crashed, was truncated, or was misnamed.
