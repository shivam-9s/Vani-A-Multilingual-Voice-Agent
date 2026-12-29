"""
==========================================================
RESPONSE MODELS
==========================================================
"""

from typing import Dict, List, Any

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str


class IntentResponse(BaseModel):
    intent: str
    confidence: float


class EntityResponse(BaseModel):
    entities: Dict[str, Any]


class AssistantResponse(BaseModel):
    intent: str | None
    confidence: float | str | None
    entities: Dict[str, Any]
    response: str
    top_predictions: List[Dict[str, Any]]
    inference_time_ms: float
