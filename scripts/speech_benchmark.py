"""Synthetic smoke test. Supply a CSV of consented recordings for field evaluation."""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path
from faster_whisper import WhisperModel
from jiwer import wer

model = WhisperModel("tiny", device="cpu", compute_type="int8")
with tempfile.TemporaryDirectory() as tmp:
    if len(sys.argv)>1:
        with open(sys.argv[1],encoding="utf8") as f:
            rows = list(csv.DictReader(f))
    else:
        rows = []
        for lang, voice, reference in [
            ("en","en","where is my order"), ("hi","hi","मेरा ऑर्डर कहाँ है"),
            ("hinglish","hi","मेरा ऑर्डर कैंसल करो")]:
            path = str(Path(tmp)/f"{lang}.wav")
            subprocess.run(["espeak-ng","-s","135","-v",voice,"-w",path,reference],check=True)
            rows.append(dict(lang=lang,path=path,text=reference))
    for lang in sorted({r["lang"] for r in rows}):
        refs, hyps = [], []
        for row in rows:
            if row["lang"] != lang:
                continue
            segments,_ = model.transcribe(row["path"], beam_size=1)
            refs.append(row["text"].lower().strip())
            hyps.append(" ".join(s.text for s in segments).lower().strip(" .?!।"))
        print("WER",lang,len(refs),wer(refs,hyps))
