import pandas as pd
import joblib
import re

from sklearn.model_selection import train_test_split

from sklearn.pipeline import Pipeline

from sklearn.feature_extraction.text import (
    TfidfVectorizer
)

from sklearn.linear_model import (
    LogisticRegression
)

from sklearn.metrics import (
    classification_report,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)


# ==========================================
# CLEAN TEXT
# ==========================================

def clean_text(text):

    text = str(text).lower()

    # replace url
    text = re.sub(
        r"http\S+|www\S+",
        " URL ",
        text
    )

    # replace phone numbers
    text = re.sub(
        r"\d{9,12}",
        " PHONE ",
        text
    )

    # replace numbers
    text = re.sub(
        r"\d+",
        " NUMBER ",
        text
    )

    # remove punctuation
    text = re.sub(
        r"[^\w\s]",
        " ",
        text
    )

    # remove spaces
    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ==========================================
# LOAD DATASET
# ==========================================

print(
    "\nLoading dataset..."
)

df = pd.read_csv(
    "dataset/combined_dataset_v2.csv"
)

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

print(
    f"Loaded {len(df)} rows"
)

print(
    "\nLabel Distribution:"
)

print(
    df["label"]
    .value_counts()
)


# ==========================================
# TRAIN TEST SPLIT
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(

    df["text"],

    df["label"],

    test_size=0.2,

    random_state=42,

    stratify=df["label"]
)


# ==========================================
# MODEL PIPELINE
# ==========================================

model = Pipeline([

    (

        "tfidf",

        TfidfVectorizer(

            max_features=30000,

            ngram_range=(1, 2),

            min_df=2,

            max_df=0.95,

            sublinear_tf=True
        )
    ),

    (

        "classifier",

        LogisticRegression(

            max_iter=3000,

            class_weight="balanced"
        )
    )
])


# ==========================================
# TRAIN MODEL
# ==========================================

print(
    "\nTraining AI model..."
)

model.fit(
    X_train,
    y_train
)


# ==========================================
# EVALUATION
# ==========================================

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

print(
    "\n========== MODEL EVALUATION =========="
)

print(
    f"Accuracy  : {accuracy:.4f}"
)

print(
    f"Precision : {precision:.4f}"
)

print(
    f"Recall    : {recall:.4f}"
)

print(
    f"F1-score  : {f1:.4f}"
)

print(
    "\nDetailed Report:\n"
)

print(
    classification_report(
        y_test,
        predictions
    )
)


# ==========================================
# TEST CASES
# ==========================================

print(
    "\n========== SAMPLE TEST ==========\n"
)

test_cases = [

    # scam
    "Bán iphone 15 pro max giá chỉ 5 triệu",

    "Nhận quà miễn phí click link",

    "Đầu tư crypto lợi nhuận 30% mỗi ngày",

    "Việc làm online thu nhập 500k/ngày",

    "Tài khoản ngân hàng bị khóa xác minh ngay",

    "Click link xác minh tài khoản MB Bank",

    # safe
    "Hôm nay đi ăn với bạn",

    "Review laptop cho sinh viên CNTT",

    "Ai biết quán cafe đẹp không",

    "Mọi người nghĩ gì về iPhone mới"
]


for text in test_cases:

    prediction = model.predict(
        [text]
    )[0]

    probability = model.predict_proba(
        [text]
    )[0]

    confidence = max(
        probability
    )

    print(
        f"TEXT: {text}"
    )

    print(
        f"PREDICTION: {prediction}"
    )

    print(
        f"CONFIDENCE: {confidence:.2%}"
    )

    print(
        "-" * 60
    )


# ==========================================
# SAVE MODEL
# ==========================================

joblib.dump(

    model,

    "model/model.pkl"
)

print(
    "\n✅ Model saved to model/model.pkl"
)