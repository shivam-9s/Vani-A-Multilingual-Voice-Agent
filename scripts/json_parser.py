"""
============================================================
JSON PARSER
============================================================
Safely parses Ollama JSON output.
============================================================
"""

import json
import re


def safe_parse(response):

    # Remove markdown if present
    response = response.replace("```json", "")
    response = response.replace("```", "")
    response = response.strip()

    # Extract JSON array
    match = re.search(r"\[.*\]", response, re.DOTALL)

    if not match:
        raise Exception("JSON not found.")

    text = match.group()

    return json.loads(text)


def validate_examples(examples, intent):

    cleaned = []

    seen = set()

    for item in examples:

        if not isinstance(item, dict):
            continue

        text = item.get("text", "").strip()

        if len(text) < 4:
            continue

        key = text.lower()

        if key in seen:
            continue

        seen.add(key)

        cleaned.append({

            "text": text,

            "intent": intent

        })

    return cleaned