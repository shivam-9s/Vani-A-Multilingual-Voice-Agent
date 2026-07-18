"""
============================================================
AI DATASET GENERATOR
============================================================

✓ One Ollama call per intent
✓ 250 examples in one response
✓ Auto Save
✓ Resume Support
✓ Duplicate Removal

============================================================
"""

import time
import ollama
import pandas as pd

from pathlib import Path

from scripts.prompt_builder import build_prompt
from scripts.json_parser import safe_parse, validate_examples
from scripts.save_manager import (
    load_dataset,
    append_examples
)

# --------------------------------------------------------
# CONFIG
# --------------------------------------------------------

MODEL = "llama3.1:8b"

TARGET = 250

INTENT_FILE = Path(
    "datasets/intents/intent_list.csv"
)

# --------------------------------------------------------
# LOAD INTENTS
# --------------------------------------------------------

intents = pd.read_csv(INTENT_FILE)

dataset = load_dataset()

print("=" * 60)
print("AI DATASET GENERATOR")
print("=" * 60)
print()

print("Model           :", MODEL)
print("Target / Intent :", TARGET)
print("Total Intents   :", len(intents))
print()

# --------------------------------------------------------
# CHECK OLLAMA
# --------------------------------------------------------

try:
    result = ollama.list()
    print("✓ Ollama Connected")
    print(result)
    print()

except Exception as e:
    print("Ollama connection failed!")
    print(type(e).__name__)
    print(repr(e))
    raise
# --------------------------------------------------------
# OLLAMA
# --------------------------------------------------------

def generate_examples(
    intent,
    description,
    keywords,
    remaining
):

    prompt = build_prompt(
        intent,
        description,
        keywords,
        remaining
    )

    

    try:

        print(f"Generating {remaining} examples...")

        response = ollama.chat(

            model=MODEL,

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            options={

                "temperature": 0.9,
                "top_p": 0.95,
                "num_predict": 6000

            }

        )

        examples = safe_parse(
            response["message"]["content"]
        )

        examples = validate_examples(
            examples,
            intent
        )

        print(f"Received : {len(examples)}")

        return examples

    except Exception as e:

        print(e)

        return []
# --------------------------------------------------------
# START GENERATION
# --------------------------------------------------------

print("=" * 60)
print("STARTING DATASET GENERATION")
print("=" * 60)

for _, row in intents.iterrows():

    intent = row["intent_name"]
    description = row["description"]
    keywords = row["keywords"]

    print("\n" + "=" * 60)
    print(f"Intent : {intent}")
    print("=" * 60)

    # --------------------------------------------
    # Count existing samples
    # --------------------------------------------

    current = len(

        dataset[
            dataset["intent"] == intent
        ]

    )

    print(f"Current : {current}/{TARGET}")

    # --------------------------------------------
    # Skip completed intents
    # --------------------------------------------

    if current >= TARGET:

        print("Already completed.")

        continue

    # --------------------------------------------
# GENERATE UNTIL TARGET
# --------------------------------------------

    while current < TARGET:

        remaining = TARGET - current
        batch_size = min(50, remaining)

        print(f"\nNeed : {remaining}")
        print(f"Requesting : {batch_size}")

        examples = generate_examples(
            intent,
            description,
            keywords,
            batch_size
        )

        if len(examples) == 0:
            print("No valid examples received.")
            break

        # Don't save more than required
        examples = examples[:remaining]

        # Save immediately
        dataset = append_examples(
            dataset,
            examples
        )

        # Reload current count
        current = len(
            dataset[
                dataset["intent"] == intent
            ]
        )

        print(f"Saved : {current}/{TARGET}")

    print(f"Finished : {intent}")

# --------------------------------------------------------
# SUMMARY
# --------------------------------------------------------

print("\n" + "=" * 60)
print("DATASET GENERATION COMPLETE")
print("=" * 60)

print()

print(

    dataset["intent"].value_counts()

)

print()

print(

    "Total Samples :",

    len(dataset)

)