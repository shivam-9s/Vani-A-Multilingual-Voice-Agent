from fastapi import APIRouter, UploadFile
from backend.services.speech_service import transcribe

router = APIRouter()


@router.post("/speech-to-text")
def speech_to_text(file: UploadFile):
    return {"transcript": transcribe(file)}
