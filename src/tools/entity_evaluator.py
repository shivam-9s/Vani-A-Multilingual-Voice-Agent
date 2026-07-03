"""
============================================================
VANI ENTITY EVALUATOR
============================================================

Evaluates the Entity Extractor using
a benchmark dataset.

Input:
datasets/evaluation/entity_test_cases.csv

Output:
datasets/reports/entity_evaluation_report.csv

============================================================
"""

import os
import pandas as pd

from src.assistant.entity_extractor import EntityExtractor


# ==========================================================
# PATHS
# ==========================================================

TEST_FILE = "datasets/evaluation/entity_test_cases.csv"

REPORT_FILE = "datasets/reports/entity_evaluation_report.csv"


# ==========================================================
# MAIN
# ==========================================================

def main():

    print("=" * 60)
    print("VANI ENTITY EVALUATION")
    print("=" * 60)

    if not os.path.exists(TEST_FILE):

        print("Test file not found.")

        return

    extractor = EntityExtractor()

    df = pd.read_csv(TEST_FILE)

    results = []

    correct = 0

    for _, row in df.iterrows():

        text = row["text"]

        expected_entity = row["expected_entity"]

        expected_value = str(row["expected_value"])

        prediction = extractor.extract(text)

        predicted_value = prediction.get(expected_entity)

        if predicted_value is not None:
            predicted_value = str(predicted_value)

        status = (
            "PASS"
            if predicted_value == expected_value
            else "FAIL"
        )

        if status == "PASS":
            correct += 1

        results.append({

            "text": text,

            "expected_entity": expected_entity,

            "expected_value": expected_value,

            "predicted": predicted_value,

            "status": status

        })

    total = len(results)

    wrong = total - correct

    accuracy = (correct / total) * 100

    report = pd.DataFrame(results)

    os.makedirs("datasets/reports", exist_ok=True)

    report.to_csv(

        REPORT_FILE,

        index=False

    )

    print()

    print("Total Samples :", total)

    print("Correct       :", correct)

    print("Wrong         :", wrong)

    print(f"Accuracy      : {accuracy:.2f}%")

    print()

    print("Saved Report")

    print(REPORT_FILE)

    print("=" * 60)


# ==========================================================

if __name__ == "__main__":

    main()