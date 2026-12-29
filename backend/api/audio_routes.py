from typing import Literal
from fastapi import APIRouter, UploadFile, Header
from backend.services.speech_service import transcribe
from backend.services.assistant_service import assistant_service

router = APIRouter()


@router.post("/assistant/audio")
def assistant_audio(file: UploadFile, language: Literal["auto","en","hi"]="auto", x_session_id: str | None = Header(None)):
    text = transcribe(file, language)
    return {"transcript": text, **assistant_service.chat(text, x_session_id)}
