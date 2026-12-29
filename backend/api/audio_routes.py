from fastapi import APIRouter, UploadFile, Header
from backend.services.speech_service import transcribe
from backend.services.assistant_service import assistant_service

router = APIRouter()


@router.post("/assistant/audio")
def assistant_audio(file: UploadFile, x_session_id: str | None = Header(None)):
    text = transcribe(file)
    return {"transcript": text, **assistant_service.chat(text, x_session_id)}
