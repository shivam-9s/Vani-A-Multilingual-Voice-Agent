import re

# ----------------------------------------------------------
# Spoken numbers
# ----------------------------------------------------------

NUMBER_MAP = {

    "ZERO": "0",
    "OH": "0",
    "O": "0",

    "ONE": "1",
    "TWO": "2",
    "THREE": "3",
    "FOUR": "4",
    "FIVE": "5",
    "SIX": "6",
    "SEVEN": "7",
    "EIGHT": "8",
    "NINE": "9"

}

# ----------------------------------------------------------
# Spoken alphabet
# ----------------------------------------------------------

LETTER_MAP = {

    "AY":"A",
    "A":"A",

    "BEE":"B",
    "BE":"B",
    "B":"B",

    "SEE":"C",
    "SEA":"C",
    "C":"C",

    "DEE":"D",
    "D":"D",

    "EE":"E",
    "E":"E",

    "EF":"F",
    "F":"F",

    "GEE":"G",
    "G":"G",

    "AITCH":"H",
    "H":"H",

    "EYE":"I",
    "I":"I",

    "JAY":"J",
    "J":"J",

    "KAY":"K",
    "K":"K",

    "EL":"L",
    "L":"L",

    "EM":"M",
    "M":"M",

    "EN":"N",
    "N":"N",

    "OH":"O",
    "O":"O",

    "PEE":"P",
    "P":"P",

    "QUEUE":"Q",
    "Q":"Q",

    "ARE":"R",
    "R":"R",

    "ESS":"S",
    "S":"S",

    "TEE":"T",
    "T":"T",

    "YOU":"U",
    "U":"U",

    "VEE":"V",
    "V":"V",

    "DOUBLE U":"W",
    "W":"W",

    "EX":"X",
    "X":"X",

    "WHY":"Y",
    "Y":"Y",

    "ZEE":"Z",
    "ZED":"Z",
    "Z":"Z"

}


def normalize_transcript(text: str):

    text = text.upper()

    text = text.replace("-", " ")

    text = text.replace("_", " ")

    words = text.split()

    output = []

    for word in words:

        if word in NUMBER_MAP:

            output.append(NUMBER_MAP[word])

        elif word in LETTER_MAP:

            output.append(LETTER_MAP[word])

        else:

            output.append(word)

    text = " ".join(output)

    # ------------------------------------------------------
    # Convert:
    #
    # O R D 1 2 3 4 5
    #
    # ->
    #
    # ORD12345
    #
    # ------------------------------------------------------

    text = re.sub(

        r"\bO\s*R\s*D\s*((?:\d\s*)+)",

        lambda m:

        "ORD" + "".join(

            re.findall(r"\d", m.group(1))

        ),

        text

    )

    # ------------------------------------------------------

    text = re.sub(

        r"(?<=\d)\s+(?=\d)",

        "",

        text

    )

    # ------------------------------------------------------
    # Remove spaces between letters
    # Example:
    #
    # A B C
    #
    # ->
    #
    # ABC
    # ------------------------------------------------------

    text = re.sub(

        r"\b([A-Z])\s+([A-Z])\b",

        r"\1\2",

        text

    )

    return text