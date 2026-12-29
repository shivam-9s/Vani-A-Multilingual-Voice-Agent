"""Short-lived, anonymous demo sessions. No customer records or real purchases."""
import json
import os
import re
import secrets
import sqlite3
import time
from contextlib import closing
from functools import lru_cache

from fastapi import HTTPException
from src.assistant.entity_extractor import EntityExtractor
from src.assistant.input_validator import is_valid
from src.inference.runtime import predict
from backend.services.knowledge import lookup
from backend.utils.transcript_normalizer import normalize_transcript

TTL = 1800
NEGATIVE = re.compile(r"\b(no|never|not|don't|dont|don't|mat|nahi|nahin|stop)\b|मत|नहीं|नही", re.I)
CANCEL = re.compile(r"cancel|रद्द|कैंसल|कैंसिल", re.I)
TRACK = re.compile(r"track|order status|where.*(?:order|parcel|package)|kaha|कहाँ|कहां|ट्रैक", re.I)
ID = re.compile(r"(?<![\w-])(?=[A-Z0-9-]{1,64}(?![\w-]))(?=[A-Z0-9-]*\d)[A-Z0-9]+(?:-[A-Z0-9]+)*(?![\w-])", re.I)
YES = {"yes", "yeah", "yep", "confirm", "yes confirm", "haan", "han", "हाँ", "हां"}


def connect():
    return sqlite3.connect(os.getenv("VANI_DB", "vani.sqlite3"), timeout=5)


def session_key(value):
    if value and not re.fullmatch(r"[a-f0-9]{32}", value):
        raise HTTPException(400, "Invalid session")
    return value or secrets.token_hex(16)


def reset(key):
    with closing(connect()) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, expires REAL, pending TEXT, status TEXT, language TEXT)")
        db.execute("DELETE FROM sessions WHERE id=?", (session_key(key),))


@lru_cache(maxsize=1)
def topics():
    from pathlib import Path
    path = Path(__file__).with_name("topics.tsv")
    return [line.split("|") for line in path.read_text(encoding="utf8").splitlines() if line]


def topic(text):
    for name, phrases, en, hi in topics():
        if any(re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", text) for p in phrases.split(";")):
            return name, en, hi


class AssistantService:
    def chat(self, text, key=None):
        key = session_key(key)
        text = normalize_transcript(text)
        query = text.lower().replace("’", "'").strip(" .!?।")
        if not is_valid(query):
            raise HTTPException(422, "Please provide a message")
        result = predict(text)
        best = result["prediction"]
        entities = EntityExtractor().extract(text)
        ids = set(ID.findall(text.upper()))
        language = "hi" if re.search("[ऀ-ॿ]|\\b(mera|meri|kaha|kaise|mujhe|karo|chahiye)\\b", query) else "en"
        guide = None
        if not (ids or query in YES or NEGATIVE.search(query) or CANCEL.search(query) or TRACK.search(query) or topic(query)):
            guide=lookup(query,language)
        with closing(connect()) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, expires REAL, pending TEXT, status TEXT, language TEXT)")
            db.execute("CREATE INDEX IF NOT EXISTS expiry ON sessions(expires)")
            now = time.time()
            db.execute("DELETE FROM sessions WHERE expires<=?", (now,))
            row = db.execute("SELECT pending,status,language FROM sessions WHERE id=?", (key,)).fetchone()
            pending, status, previous = row or ("", "processing", language)
            if pending and (ids or query in YES or query == "no"):
                language = previous
            cancelled = set(json.loads(status)) if status.startswith("[") else set()
            hi = language == "hi"
            def answer(intent, en, hindi, next_step=""):
                db.execute("INSERT OR REPLACE INTO sessions VALUES (?,?,?,?,?)",
                           (key, now+TTL, next_step, json.dumps(sorted(cancelled)), language))
                return dict(intent=intent, confidence=best["confidence"] if best["intent"] == intent else None,
                            response=hindi if hi else en, entities=entities,
                            top_predictions=result["top_predictions"], inference_time_ms=result["inference_time_ms"])

            if (NEGATIVE.search(query) and (pending or CANCEL.search(query))) or query in {"no", "नहीं", "stop", "reset", "abort"}:
                return answer("declined", "No changes made.", "कोई बदलाव नहीं किया गया।")
            if pending.startswith("confirm:") and query in YES:
                code = pending.split(":",1)[1]
                if len(cancelled) >= 200:
                    return answer("limit","Simulation limit reached.","सीमा पूरी हुई।")
                cancelled.add(code)
                return answer("cancel_order",f"Simulation · Order {code} cancelled.",
                              f"डेमो · ऑर्डर {code} रद्द हुआ।")
            if query in YES:
                return answer("clarify", "There is nothing to confirm.", "पुष्टि के लिए कोई अनुरोध नहीं है।")
            if CANCEL.search(query):
                action = "cancel_order"
            elif TRACK.search(query) and not topic(query):
                action = "order_status"
            elif pending in {"cancel_order", "order_status"} and ids:
                action = pending
            elif ids and (ID.fullmatch(query) or "order" in query or "ऑर्डर" in query):
                action = "order_status"
            elif match := topic(query):
                return answer(*match)
            elif guide and guide["source"]:
                return answer(guide["source"],guide["answer"],guide["answer"])
            elif best["confidence"] >= 75 and best["intent"] == "order_status":
                action = "order_status"
            else:
                return answer("clarify", "Try ‘track my order’, ‘refund policy’ or ‘help’. No changes made.",
                              "‘मेरा ऑर्डर कहाँ है’, ‘रिफंड’ या ‘मदद’ लिखें। कोई बदलाव नहीं हुआ।")
            if not ids:
                return answer(action, "What’s the order ID?", "डेमो के लिए ऑर्डर आईडी बताएं।", action)
            if len(ids) != 1:
                return answer(action,"Which single order should I check?","एक ऑर्डर आईडी बताएं।", action)
            code = ids.pop()
            entities["order_id"] = code
            if code in cancelled:
                return answer(action, f"Simulation · Order {code} is cancelled.", f"डेमो · ऑर्डर {code} रद्द है।")
            if action == "cancel_order":
                return answer(action, f"Simulation · Cancel order {code}? Reply yes or no.",
                              f"डेमो · ऑर्डर {code} रद्द करें? हाँ या नहीं लिखें।", "confirm:"+code)
            return answer(action, f"Simulation · Order {code} is processing.", f"डेमो · ऑर्डर {code} तैयार हो रहा है।")


assistant_service = AssistantService()
