"""Portable baseline, with optional locally trained transformer."""
import csv
import os
import time
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = os.getenv("VANI_ENGINE", "baseline")


@lru_cache(maxsize=1)
def classifier():
    if ENGINE == "distilbert":
        from src.inference.predictor import predict, label_encoder
        return predict, len(label_encoder.classes_), None
    if ENGINE != "baseline":
        raise ValueError("Unknown VANI_ENGINE")
    from sklearn.pipeline import make_pipeline
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression

    with (ROOT / "datasets/processed/train.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    pipeline = make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True),
        LogisticRegression(C=10, class_weight="balanced", max_iter=400, random_state=42))
    pipeline.fit([r["text"] for r in rows], [r["intent"] for r in rows])

    def infer(text):
        start = time.perf_counter()
        probs = pipeline.predict_proba([text])[0]
        top = [dict(intent=str(pipeline.classes_[i]), confidence=round(float(probs[i])*100, 2))
               for i in probs.argsort()[::-1][:5]]
        return dict(prediction=top[0], top_predictions=top,
                    inference_time_ms=round((time.perf_counter()-start)*1000, 2))

    return infer, len(pipeline.classes_), len(rows)


def predict(text):
    return classifier()[0](text)
