"""Run from the repository root with python -m scripts.benchmark_vani."""
import csv
from sklearn.metrics import classification_report
from src.inference.runtime import predict, ENGINE, ROOT

if __name__ == "__main__":
    with (ROOT / "datasets/processed/test.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    print(ENGINE, len(rows), "test examples")
    print(classification_report([r["intent"] for r in rows],
                                [predict(r["text"])["prediction"]["intent"] for r in rows],
                                digits=4, zero_division=0))
