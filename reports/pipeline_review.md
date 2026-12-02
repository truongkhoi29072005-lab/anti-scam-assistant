# Training Pipeline Review (model/train.py & model/model.pkl)

## 10. Review of model/train.py

### a. File Loaded for Training
- **File path**: `dataset/combined_dataset_v2.csv`
- **Quote (Lines 80–82)**:
```python
df = pd.read_csv(
    "dataset/combined_dataset_v2.csv"
)
```

### b. Train / Test Split
- **Split method**: Stratified 80/20 train/test split.
- **Quote (Lines 122–133)**:
```python
X_train, X_test, y_train, y_test = train_test_split(

    df["text"],

    df["label"],

    test_size=0.2,

    random_state=42,

    stratify=df["label"]
)
```

### c. Is Reported Evaluation Computed on the Same Data Used for Fitting?
- **Answer**: No.
- **Fitting Line (Lines 182–185)**:
```python
model.fit(
    X_train,
    y_train
)
```
- **Evaluation Lines (Lines 192–217)**:
```python
predictions = model.predict(
    X_test
)

accuracy = accuracy_score(
    y_test,
    predictions
)

precision = precision_score(
    y_test,
    predictions,
    pos_label="scam"
)

recall = recall_score(
    y_test,
    predictions,
    pos_label="scam"
)

f1 = f1_score(
    y_test,
    predictions,
    pos_label="scam"
)
```
- **Explanation**: The model is fit strictly on `(X_train, y_train)` and evaluated on `(X_test, y_test)`. However, note that leakage exists at the dataset construction stage because `combined_dataset_v2.csv` contains near-duplicate and overlapping rows from source datasets. Additionally, 10 hardcoded test sentences are predicted at lines 285–313 as qualitative sample tests.

### d. Is random_state Fixed?
- **Answer**: Yes.
- **Quote (Line 130)**:
```python
    random_state=42,
```

### e. Text Preprocessing Before the Split
- **Answer**: Yes.
- **Explanation**: Rule-based text cleaning (`clean_text`), string casting, label lowercasing, and label filtering are executed across the entire DataFrame `df` before `train_test_split`.
- **Quote (Lines 84–102)**:
```python
df = df.dropna()

df["text"] = (
    df["text"]
    .astype(str)
    .apply(clean_text)
)

df["label"] = (
    df["label"]
    .astype(str)
    .str.lower()
)

df = df[
    df["label"].isin(
        ["scam", "safe"]
    )
]
```
- **Note on TF-IDF**: Feature extraction (`TfidfVectorizer`) is placed inside a `Pipeline` (lines 140–171) and is fit only on `X_train` during `model.fit(X_train, y_train)`. Therefore, TF-IDF vocabulary fitting does *not* leak information from `X_test` prior to the split; only stateless regex string normalization occurs before splitting.

### f. Metrics Printed or Saved
- **Metrics printed to console**:
  1. `Accuracy` (line 224: `accuracy_score(y_test, predictions)`)
  2. `Precision` (line 228: `precision_score(y_test, predictions, pos_label="scam")`)
  3. `Recall` (line 232: `recall_score(y_test, predictions, pos_label="scam")`)
  4. `F1-score` (line 236: `f1_score(y_test, predictions, pos_label="scam")`)
  5. `Detailed Report` (line 244: `classification_report(y_test, predictions)`)
  6. Sample qualitative predictions and confidence percentages for 10 hardcoded test cases (lines 285–313)
- **Metrics saved to disk**: None. No metrics, confusion matrices, or evaluation logs are written to disk. The only artifact written is the serialized model itself via `joblib.dump(model, "model/model.pkl")` (lines 320–325).

---

## 11. Trained Model Inspection (model/model.pkl)
- **Model Loader**: `joblib.load("model/model.pkl")` (read-only)
- **Model Type**: `sklearn.pipeline.Pipeline`
- **Pipeline Components**:
  1. Step `'tfidf'`: `TfidfVectorizer(max_df=0.95, max_features=30000, min_df=2, ngram_range=(1, 2), sublinear_tf=True)`
  2. Step `'classifier'`: `LogisticRegression(class_weight='balanced', max_iter=3000)`
- **Model Classes (`clf.classes_`)**: `['safe', 'scam']`
- **Vocabulary Size (`len(vec.vocabulary_)`)**: `11107`
