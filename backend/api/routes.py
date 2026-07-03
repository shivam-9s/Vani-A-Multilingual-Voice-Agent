"""
==========================================================
VANI API ROUTES
==========================================================
"""

from fastapi import APIRouter
import time
from backend.config import API_VERSION
from backend.schemas.request_models import TextRequest

from backend.schemas.response_models import (
    HealthResponse,
    IntentResponse,
    EntityResponse,
    AssistantResponse
)

from backend.services.assistant_service import assistant_service

from src.inference.predictor import predict

from src.assistant.entity_extractor import EntityExtractor

router = APIRouter()

extractor = EntityExtractor()
SERVER_START_TIME = time.time()

# ==========================================================
# HOME
# ==========================================================

@router.get("/")
def home():

    return {

        "project": "VANI",

        "version": "1.0.0",

        "status": "Running"

    }

# ==========================================================
# HEALTH
# ==========================================================

@router.get(
    "/health",
    response_model=HealthResponse
)
def health():

    return HealthResponse(

        status="healthy"

    )

# ==========================================================
# PREDICT
# ==========================================================

@router.post(
    "/predict",
    response_model=IntentResponse
)
def predict_intent(request: TextRequest):

    result = predict(request.text)

    return IntentResponse(

        intent=result["prediction"]["intent"],

        confidence=result["prediction"]["confidence"]

    )

# ==========================================================
# EXTRACT
# ==========================================================

@router.post(
    "/extract",
    response_model=EntityResponse
)
def extract_entities(request: TextRequest):

    entities = extractor.extract(request.text)

    return EntityResponse(

        entities=entities

    )

# ==========================================================
# ASSISTANT
# ==========================================================

@router.post(
    "/assistant",
    response_model=AssistantResponse
)
def assistant(request: TextRequest):

    result = assistant_service.chat(request.text)

    return AssistantResponse(

        intent=result["intent"],

        confidence=result["confidence"],

        entities=result["entities"],

        response=result["response"],

        top_predictions=result["top_predictions"],

        inference_time_ms=result["inference_time_ms"]

    )

# ==========================================================
# METRICS
# ==========================================================

@router.get("/metrics")
def metrics():

    uptime = round(time.time() - SERVER_START_TIME, 2)

    return {

        "project": "VANI",

        "version": API_VERSION,

        "model": "distilbert-base-multilingual-cased",

        "intents": 50,

        "dataset_size": 3075,

        "entity_pipeline": True,

        "assistant_api": True,

        "uptime_seconds": uptime

    }