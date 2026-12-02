import pandas as pd


all_data = []


# ==========================================
# 1. FACEBOOK SCAM DATASET
# ==========================================

try:

    df = pd.read_csv(
        "dataset/facebook_scam.csv"
    )

    df = df[
        ["text", "label"]
    ].dropna()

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

    all_data.append(df)

    print(
        f"Loaded facebook_scam: {len(df)} rows"
    )

except Exception as e:

    print(
        "facebook_scam error:",
        e
    )


# ==========================================
# 2. FINAL DATASET 50K
# ==========================================

try:

    df = pd.read_csv(
        "dataset/final_dataset_50k.csv"
    )

    df = df[
        ["text", "label"]
    ].dropna()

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

    all_data.append(df)

    print(
        f"Loaded final_dataset_50k: {len(df)} rows"
    )

except Exception as e:

    print(
        "final_dataset_50k error:",
        e
    )


# ==========================================
# 3. SPAM DATASET
# ==========================================

try:

    df = pd.read_csv(
        "dataset/spam.csv",
        encoding="latin-1"
    )

    df = df[
        ["v1", "v2"]
    ].dropna()

    df.columns = [
        "label",
        "text"
    ]

    df["label"] = (
        df["label"]
        .replace({
            "spam": "scam",
            "ham": "safe"
        })
    )

    all_data.append(
        df[["text", "label"]]
    )

    print(
        f"Loaded spam.csv: {len(df)} rows"
    )

except Exception as e:

    print(
        "spam.csv error:",
        e
    )


# ==========================================
# 4. FAKE JOB POSTINGS
# ==========================================

try:

    df = pd.read_csv(
        "dataset/Fake Postings.csv"
    )

    df = df[
        [
            "description",
            "fraudulent"
        ]
    ].dropna()

    df.columns = [
        "text",
        "label"
    ]

    df["label"] = (
        df["label"]
        .replace({
            1: "scam",
            0: "safe"
        })
    )

    all_data.append(df)

    print(
        f"Loaded Fake Postings: {len(df)} rows"
    )

except Exception as e:

    print(
        "Fake Postings error:",
        e
    )


# ==========================================
# MERGE DATASETS
# ==========================================

combined_df = pd.concat(
    all_data,
    ignore_index=True
)

combined_df = (
    combined_df
    .dropna()
)

combined_df["text"] = (
    combined_df["text"]
    .astype(str)
    .str.strip()
)

combined_df = combined_df[
    combined_df["text"] != ""
]

combined_df = (
    combined_df
    .drop_duplicates()
)

print(
    "\n================================="
)

print(
    f"Before balancing: {len(combined_df)} rows"
)

print(
    "\nOriginal Distribution:"
)

print(
    combined_df["label"]
    .value_counts()
)


# ==========================================
# BALANCE DATASET
# ==========================================

scam_df = combined_df[
    combined_df["label"] == "scam"
]

safe_df = combined_df[
    combined_df["label"] == "safe"
]

min_count = min(
    len(scam_df),
    len(safe_df)
)

scam_df = scam_df.sample(
    min_count,
    random_state=42
)

safe_df = safe_df.sample(
    min_count,
    random_state=42
)

combined_df = pd.concat([
    scam_df,
    safe_df
])


# ==========================================
# SHUFFLE DATASET
# ==========================================

combined_df = combined_df.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)


# ==========================================
# SAVE DATASET
# ==========================================

combined_df.to_csv(

    "dataset/combined_dataset.csv",

    index=False,

    encoding="utf-8-sig"
)

print(
    "\n================================="
)

print(
    f"FINAL DATASET: {len(combined_df)} rows"
)

print(
    "\nBalanced Distribution:"
)

print(
    combined_df[
        "label"
    ].value_counts()
)

print(
    "\n✅ Saved to dataset/combined_dataset.csv"
)