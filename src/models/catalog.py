from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "backend/services/intents.psv"
LANGS = ("en", "hi", "hinglish")


def examples():
    train, test = [], []
    for line in DATA.read_text(encoding="utf8").splitlines():
        label, *parts = line.split("|")
        assert len(parts) == 6
        for i, lang in enumerate(LANGS):
            train.append((parts[i], label, lang))
            test.append((parts[i+3], label, lang))
    assert len(set(t[1] for t in train)) == 50
    assert not {r[0].casefold() for r in train} & {r[0].casefold() for r in test}
    return train, test
