from pathlib import Path

# ==========================================================
# HUGGINGFACE MODEL
# ==========================================================

MODEL_NAME = "distilbert-base-multilingual-cased"

# ==========================================================
# DATASET PATHS
# ==========================================================

RAW_DATASET = Path("datasets/raw/training_data.csv")

CLEAN_DATASET = Path("datasets/raw/training_data.csv")

INTENT_LIST = Path("datasets/intents/intent_list.csv")

TRAIN_FILE = Path("datasets/processed/train.csv")

TEST_FILE = Path("datasets/processed/test.csv")

REPORT_FOLDER = Path("datasets/reports")

# ==========================================================
# MODEL PATHS
# ==========================================================

OUTPUT_DIR = Path("models/intent_classifier")

LABEL_ENCODER = OUTPUT_DIR / "label_encoder.pkl"

# ==========================================================
# TRAINING
# ==========================================================

MAX_LENGTH = 160

BATCH_SIZE = 16

EPOCHS = 10

LEARNING_RATE = 1e-5

RANDOM_SEED = 42

# ==========================================================
# PREDICTION
# ==========================================================

TOP_K = 5

HIGH_CONFIDENCE = 80

MEDIUM_CONFIDENCE = 50