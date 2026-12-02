import pandas as pd
import random

all_data = []


# ==========================================
# ADD DATASET FUNCTION
# ==========================================
def add_dataset(
    df,
    text_col,
    label_col,
    source_name
):
    global all_data

    try:

        df = df[
            [text_col, label_col]
        ].copy()

        df.columns = [
            "text",
            "label"
        ]

        df.dropna(inplace=True)

        df["text"] = (
            df["text"]
            .astype(str)
            .str.strip()
        )

        df["label"] = (
            df["label"]
            .astype(str)
            .str.lower()
            .str.strip()
        )

        # Normalize labels
        df["label"] = (
            df["label"]
            .replace({
                "spam": "scam",
                "ham": "safe",
                "0": "safe",
                "1": "scam",
                0: "safe",
                1: "scam",
                "fake": "scam",
                "real": "safe"
            })
        )

        df = df[
            df["label"].isin(
                ["safe", "scam"]
            )
        ]

        print(
            f"Loaded {source_name}: "
            f"{len(df)} rows"
        )

        all_data.append(df)

    except Exception as e:

        print(
            f"Error loading {source_name}:",
            e
        )


# ==========================================
# FACEBOOK SCAM DATASET
# ==========================================
try:
    df = pd.read_csv(
        "dataset/facebook_scam.csv"
    )

    add_dataset(
        df,
        "text",
        "label",
        "facebook_scam.csv"
    )

except Exception as e:
    print(e)


# ==========================================
# SOCIAL MEDIA SCAM
# ==========================================
try:
    df = pd.read_csv(
        "dataset/social_media_scam.csv"
    )

    add_dataset(
        df,
        "text",
        "label",
        "social_media_scam.csv"
    )

except Exception as e:
    print(e)


# ==========================================
# SPAM DATASET
# ==========================================
try:

    df = pd.read_csv(
        "dataset/spam.csv",
        encoding="latin-1"
    )

    # Fix columns
    if "v1" in df.columns:
        df = df.rename(
            columns={
                "v1": "label",
                "v2": "text"
            }
        )

    df = df.sample(
        n=min(3000, len(df)),
        random_state=42
    )

    add_dataset(
        df,
        "text",
        "label",
        "spam.csv"
    )

except Exception as e:
    print(e)


# ==========================================
# VI DATASET (FIXED)
# ==========================================
try:

    df = pd.read_csv(
        "dataset/vi_dataset.csv",
        header=None,
        names=[
            "label",
            "text"
        ]
    )

    df.dropna(inplace=True)

    df = df[
        df["label"].isin(
            ["spam", "ham"]
        )
    ]

    df = df.sample(
        n=min(5000, len(df)),
        random_state=42
    )

    add_dataset(
        df,
        "text",
        "label",
        "vi_dataset.csv"
    )

except Exception as e:

    print(
        "vi_dataset error:",
        e
    )


# ==========================================
# FAKE POSTINGS
# ==========================================
try:

    df = pd.read_csv(
        "dataset/Fake Postings.csv"
    )

    df = df.sample(
        n=min(3000, len(df)),
        random_state=42
    )

    add_dataset(
        df,
        "description",
        "fraudulent",
        "Fake Postings.csv"
    )

except Exception as e:
    print(e)


# ==========================================
# FINAL VIETNAMESE SCAM
# ==========================================
try:

    df = pd.read_csv(
        "dataset/final_vietnamese_scam_50k.csv"
    )

    print(
        "Vietnamese columns:",
        list(df.columns)
    )

    add_dataset(
        df,
        "text",
        "label",
        "final_vietnamese_scam_50k.csv"
    )

except Exception as e:
    print(e)


# ==========================================
# COMBINE
# ==========================================
combined_df = pd.concat(
    all_data,
    ignore_index=True
)

print("\n==============================")
print(
    f"Before cleaning: "
    f"{len(combined_df)} rows"
)

# Remove duplicates
combined_df.drop_duplicates(
    subset=["text"],
    inplace=True
)

print(
    f"After removing duplicates: "
    f"{len(combined_df)} rows"
)

print("\nOriginal Distribution:")
print(
    combined_df["label"]
    .value_counts()
)


# ==========================================
# BALANCE DATASET
# ==========================================
scam_df = combined_df[
    combined_df["label"]
    == "scam"
]

safe_df = combined_df[
    combined_df["label"]
    == "safe"
]

min_size = min(
    len(scam_df),
    len(safe_df)
)

scam_df = scam_df.sample(
    n=min_size,
    random_state=42
)

safe_df = safe_df.sample(
    n=min_size,
    random_state=42
)

combined_df = pd.concat(
    [
        scam_df,
        safe_df
    ]
)

combined_df = combined_df.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)

print("\n==============================")
print(
    f"FINAL DATASET: "
    f"{len(combined_df)} rows"
)

print("\nBalanced Distribution:")
print(
    combined_df["label"]
    .value_counts()
)


# ==========================================
# SAVE
# ==========================================
combined_df.to_csv(
    "dataset/combined_dataset_v2.csv",
    index=False,
    encoding="utf-8-sig"
)

print(
    "\n✅ Saved to "
    "dataset/combined_dataset_v2.csv"
)