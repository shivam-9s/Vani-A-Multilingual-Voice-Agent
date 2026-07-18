"""
============================================================
PROMPT BUILDER
============================================================
Builds the prompt sent to Ollama.
============================================================
"""

def build_prompt(intent, description, keywords, count):

    return f"""
You are an expert multilingual dataset generator.

Generate EXACTLY {count} unique customer support queries.

Intent:
{intent}

Description:
{description}

Keywords:
{keywords}

Requirements:

1. Generate EXACTLY {count} examples.
2. Mix all three languages naturally:
   - English
   - Hindi
   - Hinglish
3. Make every sentence different.
4. Keep each sentence short (4–15 words).
5. Use natural customer language.
6. Do NOT repeat any sentence.
7. Do NOT number the sentences.
8. Do NOT add explanations.
9. Output ONLY valid JSON.
10. Every object must contain exactly two keys:

[
    {{
        "text": "...",
        "intent": "{intent}"
    }}
]

Return ONLY JSON.
No markdown.
No code blocks.
No extra text.
"""