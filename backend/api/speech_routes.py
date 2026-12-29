from typing import Literal
from fastapi import APIRouter, UploadFile
from backend.services.speech_service import transcribe

router = APIRouter()


@router.post("/speech-to-text")
def speech_to_text(file: UploadFile, language: Literal["auto","en","hi"]="auto"):
    return {"transcript": transcribe(file, language)}
