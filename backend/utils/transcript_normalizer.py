"""Normalize only explicitly introduced identifiers."""
import re
import unicodedata

DIGITS = {}
for sequence in ("zero one two three four five six seven eight nine",
                 "शून्य एक दो तीन चार पांच छह सात आठ नौ",
                 "zero ek do teen chaar paanch chhe saat aath nau"):
    DIGITS.update({word: str(i) for i, word in enumerate(sequence.split())})
DIGITS.update({"oh": "0", "पाँच": "5", "छह": "6", "छः": "6"})
TOKEN = r"(?:[0-9०-९]+|" + "|".join(sorted(DIGITS, key=len, reverse=True)) + ")"
IDENTIFIER = re.compile(
    r"(?<!\w)(?P<prefix>o[ .-]*r[ .-]*d|ord(?:er\s*(?:id|number))|"
    r"ऑर्डर\s*(?:आईडी|नंबर)|trk|inv|cmp|pay|phone number|mobile number)"
    r"(?:\s+is)?[ :#_-]*(?P<number>" + TOKEN + r"(?:[ -]+" + TOKEN + r")*)(?!\w)", re.I)


def normalize_transcript(text):
    def replace(match):
        parts = re.split("[ -]+", match["number"].lower())
        number = "".join(DIGITS.get(p, p) for p in parts)
        if len(number) < 4:
            return match[0]
        digits = "".join(str(unicodedata.decimal(c)) for c in number)
        prefix = match["prefix"].upper()
        if prefix.startswith(("PHONE", "MOBILE")):
            return prefix + " " + digits
        return ("ORD" if prefix.startswith(("O", "ऑ")) else prefix) + digits
    return IDENTIFIER.sub(replace, text.strip())
