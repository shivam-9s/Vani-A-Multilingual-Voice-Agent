"""
============================================================
INTENT PREDICTION
============================================================
Predict intent for user query.
============================================================
"""

import joblib
import torch

from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification
)

from src.models.config import (
    OUTPUT_DIR,
    LABEL_ENCODER,
    MAX_LENGTH
)
# --------------------------------------------------------
# LOAD MODEL
# --------------------------------------------------------

tokenizer = AutoTokenizer.from_pretrained(OUTPUT_DIR)

model = AutoModelForSequenceClassification.from_pretrained(
    OUTPUT_DIR
)

model.eval()

label_encoder = joblib.load(
    LABEL_ENCODER
)

# --------------------------------------------------------
# PREDICT
# --------------------------------------------------------

def predict(text):

    encoding = tokenizer(

        text,

        return_tensors="pt",

        truncation=True,

        padding=True,

        max_length=MAX_LENGTH

    )

    with torch.no_grad():

        outputs = model(**encoding)

    prediction = torch.argmax(
        outputs.logits,
        dim=1
    ).item()

    intent = label_encoder.inverse_transform(
        [prediction]
    )[0]

    confidence = torch.softmax(
        outputs.logits,
        dim=1
    )[0][prediction].item()

    return intent, confidence


# --------------------------------------------------------
# TEST
# --------------------------------------------------------

if __name__ == "__main__":

    print("=" * 60)
    print("INTENT PREDICTION")
    print("=" * 60)

    while True:

        text = input("\nUser : ")

        if text.lower() in ["exit", "quit"]:

            break

        intent, confidence = predict(text)

        print(f"\nIntent     : {intent}")
        print(f"Confidence : {confidence:.4f}")