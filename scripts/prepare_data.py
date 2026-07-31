"""
============================================================
DATASET PREPARATION
============================================================
Creates train.csv and test.csv
============================================================
"""

from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

# --------------------------------------------------------
# PATHS
# --------------------------------------------------------

RAW_DATASET = Path("datasets/raw/training_data.csv")

TRAIN_FILE = Path("datasets/processed/train.csv")

TEST_FILE = Path("datasets/processed/test.csv")

RANDOM_STATE = 42

TEST_SIZE = 0.20

# --------------------------------------------------------
# LOAD DATASET
# --------------------------------------------------------

print("=" * 60)
print("DATASET PREPARATION")
print("=" * 60)

df = pd.read_csv(RAW_DATASET)

# --------------------------------------------------------
# CLEAN
# --------------------------------------------------------

df = df.dropna(subset=["text", "intent"])

df = df.drop_duplicates(
    subset=["text", "intent"]
)

df = df.sample(
    frac=1,
    random_state=RANDOM_STATE
).reset_index(drop=True)

# --------------------------------------------------------
# SPLIT
# --------------------------------------------------------

train_df, test_df = train_test_split(
    df,
    test_size=TEST_SIZE,
    random_state=RANDOM_STATE,
    stratify=df["intent"]
)

# --------------------------------------------------------
# SAVE
# --------------------------------------------------------

TRAIN_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

train_df.to_csv(
    TRAIN_FILE,
    index=False,
    encoding="utf-8-sig"
)

test_df.to_csv(
    TEST_FILE,
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------------
# SUMMARY
# --------------------------------------------------------

print(f"Total Samples : {len(df)}")
print(f"Training Samples : {len(train_df)}")
print(f"Testing Samples : {len(test_df)}")
print(f"Total Intents : {df['intent'].nunique()}")

print("\nIntent Distribution:")

print(df["intent"].value_counts().sort_index())

print("\nFiles Created:")
print(TRAIN_FILE)
print(TEST_FILE)