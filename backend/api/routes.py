from time import monotonic
from fastapi import APIRouter, Header, HTTPException
from backend.config import API_VERSION
from backend.schemas.request_models import TextRequest
from backend.schemas.response_models import AssistantResponse, IntentResponse, EntityResponse
from backend.services.assistant_service import assistant_service, reset, topics
from src.assistant.entity_extractor import EntityExtractor
from src.inference.runtime import classifier, ENGINE, predict

router = APIRouter()
started = monotonic()


def home():
    return dict(project="VANI", version=API_VERSION, status="Running", mode="demo")


@router.get("/live")
@router.get("/health")
def health():
    return {"status": "healthy"}


@router.get("/ready")
def ready():
    try:
        classifier()
        topics()
    except Exception:
        raise HTTPException(503, "Text service unavailable") from None
    return {"status": "ready", "scope": "text"}


@router.post("/predict", response_model=IntentResponse)
def predict_intent(request: TextRequest):
    return predict(request.text)["prediction"]


@router.post("/extract", response_model=EntityResponse)
def extract(request: TextRequest):
    return {"entities": EntityExtractor().extract(request.text)}


@router.post("/assistant", response_model=AssistantResponse)
def assistant(request: TextRequest, x_session_id: str | None = Header(None)):
    return assistant_service.chat(request.text, x_session_id)


@router.delete("/session", status_code=204)
def clear(x_session_id: str = Header()):
    reset(x_session_id)


@router.get("/metrics")
def metrics():
    _, count, size = classifier()
    return dict(project="VANI", version=API_VERSION, model=ENGINE, order_followups=True, speech_script_guard=True, intents=count,
                training_samples=size, guidance_topics=len(topics()), uptime_seconds=round(monotonic()-started, 2))


@router.post("/knowledge")
def knowledge(request: TextRequest):
    import re
    from backend.services.knowledge import lookup
    return lookup(request.text, "hi" if re.search("[ऀ-ॿ]", request.text) else "en")


from pathlib import Path
from fastapi.responses import FileResponse

WEB = Path(__file__).resolve().parents[2] / "web"


@router.get("/", include_in_schema=False)
@router.get("/chat", include_in_schema=False)
@router.get("/about", include_in_schema=False)
@router.get("/account", include_in_schema=False)
def frontend():
    return FileResponse(WEB / "index.html") if (WEB / "index.html").exists() else home()
