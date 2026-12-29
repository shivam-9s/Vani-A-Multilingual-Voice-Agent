"""
============================================================
DATASET LOADER
============================================================
Loads train/test datasets and tokenizes them.
============================================================
"""

import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from transformers import AutoTokenizer

from torch.utils.data import Dataset

from src.models.config import(
    MODEL_NAME,
    TRAIN_FILE,
    TEST_FILE,
    MAX_LENGTH,
    OUTPUT_DIR
)

import joblib


# --------------------------------------------------------
# LOAD DATA
# --------------------------------------------------------

train_df = pd.read_csv(TRAIN_FILE)
train_df, validation_df = train_test_split(train_df, test_size=0.125, random_state=42, stratify=train_df["intent"])
test_df = pd.read_csv(TEST_FILE)


# --------------------------------------------------------
# LABEL ENCODER
# --------------------------------------------------------

label_encoder = LabelEncoder()

train_df["label"] = label_encoder.fit_transform(
    train_df["intent"]
)

validation_df["label"] = label_encoder.transform(validation_df["intent"])
test_df["label"] = label_encoder.transform(
    test_df["intent"]
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

from src.models.config import LABEL_ENCODER

joblib.dump(
    label_encoder,
    LABEL_ENCODER
)

NUM_LABELS = len(label_encoder.classes_)


# --------------------------------------------------------
# TOKENIZER
# --------------------------------------------------------

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_NAME
)


# --------------------------------------------------------
# PYTORCH DATASET
# --------------------------------------------------------

class IntentDataset(Dataset):

    def __init__(self, dataframe):

        self.texts = dataframe["text"].tolist()
        self.labels = dataframe["label"].tolist()

    def __len__(self):

        return len(self.texts)

    def __getitem__(self, idx):

        encoding = tokenizer(

            self.texts[idx],

            truncation=True,

            padding="max_length",

            max_length=MAX_LENGTH,

            return_tensors="pt"

        )

        return {

            "input_ids": encoding["input_ids"].squeeze(),

            "attention_mask": encoding["attention_mask"].squeeze(),

            "labels": self.labels[idx]

        }


# --------------------------------------------------------
# DATASETS
# --------------------------------------------------------

train_dataset = IntentDataset(train_df)

validation_dataset = IntentDataset(validation_df)
test_dataset = IntentDataset(test_df)

print("=" * 60)
print("DATASET LOADER")
print("=" * 60)
print(f"Training Samples : {len(train_dataset)}")
print(f"Testing Samples  : {len(test_dataset)}")
print(f"Number of Labels : {NUM_LABELS}")
