"""
============================================================
INTENT CLASSIFIER TRAINER
============================================================
Fine-tunes DistilBERT Multilingual
============================================================
"""

import numpy as np
import evaluate

from transformers import (
    AutoModelForSequenceClassification,
    DataCollatorWithPadding,
    Trainer,
    TrainingArguments,
)

from src.models.config import (
    MODEL_NAME,
    OUTPUT_DIR,
    EPOCHS,
    LEARNING_RATE,
    BATCH_SIZE,
)

from src.models.dataset_loader import (
    tokenizer,
    train_dataset,
    test_dataset,
    validation_dataset,
    NUM_LABELS,
)

# ==========================================================
# LOAD MODEL
# ==========================================================

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_NAME,
    num_labels=NUM_LABELS,
)

# ==========================================================
# DATA COLLATOR
# ==========================================================

data_collator = DataCollatorWithPadding(
    tokenizer=tokenizer
)

# ==========================================================
# METRICS
# ==========================================================

accuracy_metric = evaluate.load("accuracy")
precision_metric = evaluate.load("precision")
recall_metric = evaluate.load("recall")
f1_metric = evaluate.load("f1")


def compute_metrics(eval_pred):
    logits, labels = eval_pred

    predictions = np.argmax(logits, axis=-1)

    accuracy = accuracy_metric.compute(
        predictions=predictions,
        references=labels,
    )["accuracy"]

    precision = precision_metric.compute(
        predictions=predictions,
        references=labels,
        average="weighted",
    )["precision"]

    recall = recall_metric.compute(
        predictions=predictions,
        references=labels,
        average="weighted",
    )["recall"]

    f1 = f1_metric.compute(
        predictions=predictions,
        references=labels,
        average="weighted",
    )["f1"]

    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


# ==========================================================
# TRAINING ARGUMENTS
# ==========================================================

training_args = TrainingArguments(

    output_dir=str(OUTPUT_DIR),

    num_train_epochs=EPOCHS,

    learning_rate=LEARNING_RATE,

    per_device_train_batch_size=BATCH_SIZE,

    per_device_eval_batch_size=BATCH_SIZE,

    eval_strategy="epoch",

    save_strategy="epoch",

    logging_strategy="steps",

    logging_steps=50,

    load_best_model_at_end=True,

    metric_for_best_model="accuracy",

    greater_is_better=True,

    save_total_limit=2,

    report_to="none",

    do_train=True,

    do_eval=True,

    seed=42,

)

# ==========================================================
# TRAINER
# ==========================================================

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=validation_dataset,
    processing_class=tokenizer,
    data_collator=data_collator,
    compute_metrics=compute_metrics,
)
# ==========================================================
# TRAIN
# ==========================================================

print("=" * 60)
print("TRAINING INTENT CLASSIFIER")
print("=" * 60)

trainer.train()

print("\nTraining Completed!")

print("\nEvaluating Model...")

results = trainer.evaluate(eval_dataset=test_dataset, metric_key_prefix="test")

print("\nEvaluation Results")

for key, value in results.items():
    print(f"{key}: {value}")

print("\nSaving Model...")

trainer.save_model(str(OUTPUT_DIR))

tokenizer.save_pretrained(str(OUTPUT_DIR))

print("\nModel saved successfully!")

print(f"Location : {OUTPUT_DIR}")
