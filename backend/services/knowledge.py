"""Read-only multilingual retrieval. Remote generation sees public snippets only."""
import json
import os
import re
from functools import lru_cache
from typing import TypedDict
from src.models.catalog import examples


class Query(TypedDict, total=False):
    text: str
    language: str
    source: str
    answer: str
    score: float
    generated: bool


@lru_cache(maxsize=1)
def index():
    from sklearn.feature_extraction.text import TfidfVectorizer
    from backend.services.assistant_service import topics
    docs = {row[0]:row[2:] for row in topics()}
    rows = [(x,y) for x,y,_ in examples()[0] if y in docs]
    rows += [(p,row[0]) for row in topics() for p in row[1].split(";")]
    vector = TfidfVectorizer(analyzer="char_wb",ngram_range=(2,5),sublinear_tf=True)
    matrix = vector.fit_transform([x for x,_ in rows])
    return docs, rows, vector, matrix


def retrieve(state: Query):
    docs, rows, vector, matrix = index()
    scores = (matrix @ vector.transform([state["text"]]).T).toarray().ravel()
    i = scores.argmax()
    source = rows[i][1]
    score = float(scores[i])
    if score < .90 or any(scores[j] > score-.055 and rows[j][1]!=source for j in scores.argsort()[-6:]):
        return {"source":"","answer":"","score":score,"generated":False}
    return {"source":source, "answer":docs[source][int(state["language"]=="hi")],
            "score":round(score,3),"generated":False}


def generate(state: Query):
    key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("VANI_GEMINI_MODEL","")
    if not key or not re.fullmatch("[a-zA-Z0-9.-]+",model):
        return {"generated":False}
    import httpx
    # Only summarize the public help card. Never include user input, identifiers or history.
    prompt = ("Shorten this help card in its original language. Return a JSON array of exact "
              "sentence indexes to keep. Do not add facts. " + json.dumps(state["answer"].split(". ")))
    try:
        r = httpx.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                       headers={"x-goog-api-key":key},timeout=4,
                       json={"contents":[{"parts":[{"text":prompt}]}],
                             "generationConfig":{"responseMimeType":"application/json","temperature":0}})
        r.raise_for_status()
        ids = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
        sentences = state["answer"].split(". ")
        if isinstance(ids,list) and ids and all(type(i)==int and 0<=i<len(sentences) for i in ids):
            return {"answer":". ".join(sentences[i] for i in sorted(set(ids))),"generated":True}
    except (httpx.HTTPError,KeyError,IndexError,TypeError,ValueError):
        pass
    return {"generated":False}


@lru_cache(maxsize=1)
def graph():
    from langgraph.graph import StateGraph, START, END
    flow = StateGraph(Query)
    flow.add_node("retrieve",retrieve)
    flow.add_node("summarize",generate)
    flow.add_edge(START,"retrieve")
    flow.add_conditional_edges("retrieve",lambda s:"summarize" if s.get("source") else END)
    flow.add_edge("summarize",END)
    return flow.compile()


def lookup(text,language):
    state = Query(text=text,language=language)
    try:
        flow=graph()
    except ImportError:
        return retrieve(state)
    result=flow.invoke(state)
    return {k:result[k] for k in ("source","answer","score","generated")}
