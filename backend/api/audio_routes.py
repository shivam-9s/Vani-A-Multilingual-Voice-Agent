"""
==========================================================
VANI AUDIO ROUTES
==========================================================

Audio → Whisper → Intent → Entity → Response

==========================================================
"""

import os
import uuid

from fastapi import APIRouter
from fastapi import UploadFile
from fastapi import File

from backend.services.speech_service import speech_service
from backend.services.assistant_service import assistant_service

router = APIRouter(tags=["Audio"])

UPLOAD_FOLDER = "backend/uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@router.post("/assistant/audio")
async def assistant_audio(file: UploadFile = File(...)):

    extension = file.filename.split(".")[-1]

    filename = f"{uuid.uuid4()}.{extension}"

    filepath = os.path.join(
        UPLOAD_FOLDER,
        filename
    )

    with open(filepath, "wb") as buffer:

        buffer.write(await file.read())

    # --------------------------------------------------
    # Whisper
    # --------------------------------------------------

    transcript = speech_service.transcribe(filepath)

    # --------------------------------------------------
    # Assistant
    # --------------------------------------------------

    result = assistant_service.chat(transcript)

    os.remove(filepath)

    return {

        "transcript": transcript,

        "intent": result["intent"],

        "confidence": result["confidence"],

        "entities": result["entities"],

        "response": result["response"],

        "top_predictions": result["top_predictions"],

        "inference_time_ms": result["inference_time_ms"]

    }
