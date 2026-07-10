"""
==========================================================
SPEECH ROUTES
==========================================================
"""

import os
import uuid

from fastapi import APIRouter
from fastapi import UploadFile
from fastapi import File

from backend.services.speech_service import speech_service

router = APIRouter(tags=["Speech"])

UPLOAD_FOLDER = "backend/uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@router.post("/speech-to-text")
async def speech_to_text(file: UploadFile = File(...)):

    extension = file.filename.split(".")[-1]

    filename = f"{uuid.uuid4()}.{extension}"

    filepath = os.path.join(
        UPLOAD_FOLDER,
        filename
    )

    with open(filepath, "wb") as buffer:
        buffer.write(await file.read())

    print("=" * 60)
    print("Received File :", filepath)
    print("Extension     :", extension)
    print("Size          :", os.path.getsize(filepath), "bytes")
    print("=" * 60)

    transcript = speech_service.transcribe(filepath)

    print("Transcript:", repr(transcript))

    os.remove(filepath)

    return {
        "transcript": transcript
    }