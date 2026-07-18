"""
============================================================
SAVE MANAGER
============================================================
Loads and saves dataset safely.
============================================================
"""

from pathlib import Path

import pandas as pd

DATASET_FILE = Path("datasets/raw/training_data.csv")


def load_dataset():

    if DATASET_FILE.exists():

        df = pd.read_csv(DATASET_FILE)

        if "text" in df.columns and "intent" in df.columns:

            return df

    return pd.DataFrame(columns=["text", "intent"])


def save_dataset(df):

    DATASET_FILE.parent.mkdir(parents=True, exist_ok=True)

    df = df.drop_duplicates(
        subset=["text", "intent"]
    )

    df.to_csv(

        DATASET_FILE,

        index=False,

        encoding="utf-8-sig"

    )


def append_examples(dataset, examples):

    new_df = pd.DataFrame(examples)

    dataset = pd.concat(

        [

            dataset,

            new_df

        ],

        ignore_index=True

    )

    dataset = dataset.drop_duplicates(

        subset=["text", "intent"]

    )

    save_dataset(dataset)

    return dataset