import os
import unicodedata
import subprocess
from functools import lru_cache
from threading import BoundedSemaphore
from fastapi import HTTPException
from backend.utils.transcript_normalizer import normalize_transcript

LIMIT = 8 * 1024 * 1024
slots = BoundedSemaphore(1)


@lru_cache(maxsize=1)
def model():
    from faster_whisper import WhisperModel
    return WhisperModel(os.getenv("VANI_WHISPER", "base"), device="cpu", compute_type="int8")


def decode(raw):
    if not raw:
        raise HTTPException(422, "Empty recording")
    if len(raw) > LIMIT:
        raise HTTPException(413, "Maximum recording size is 8 MiB")
    try:
        pcm = subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-protocol_whitelist", "pipe",
             "-format_whitelist", "wav,matroska,webm,ogg,mp3,mov,mp4,m4a,3gp,3g2,mj2",
             "-i", "pipe:0", "-vn", "-t", "61", "-ac", "1", "-ar", "16000",
             "-f", "s16le", "pipe:1"], input=raw, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, timeout=12, check=True).stdout
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        raise HTTPException(422, "Cannot decode recording") from None
    except FileNotFoundError:
        raise HTTPException(503, "Audio decoder unavailable") from None
    if len(pcm) > 60 * 32000:
        raise HTTPException(413, "Maximum recording duration is 60 seconds")
    if not pcm:
        raise HTTPException(422, "Empty audio")
    return pcm


def validate_transcript(text, language):
    if not text or len(text) > 1000:
        raise HTTPException(422, "Please record a shorter, clear message")
    letters = [c for c in text if c.isalpha()]
    if any(not unicodedata.name(c,"").startswith(("LATIN ", "DEVANAGARI ")) for c in letters):
        raise HTTPException(422, "Speech unclear. Try live dictation or type your message.")
    if language=="hi" and letters and not any("ऀ"<=c<="ॿ" for c in letters):
        raise HTTPException(422, "हिंदी स्पष्ट नहीं है। फिर बोलें या टाइप करें।")
    return text


def transcribe(file, language="auto"):
    if not slots.acquire(blocking=False):
        raise HTTPException(429, "Voice service busy")
    try:
        import numpy as np
        pcm = decode(file.file.read(LIMIT + 1))
        audio = np.frombuffer(pcm, dtype="<i2").astype("float32") / 32768
        try:
            segments, _ = model().transcribe(
                audio, vad_filter=True, condition_on_previous_text=False,
                language=None if language=="auto" else language,
                initial_prompt="नमस्ते। कृपया हिंदी में बोलें।" if language=="hi" else None,
                beam_size=3 if language=="hi" else 1, temperature=0, max_new_tokens=min(400, 32+int(len(audio)/1600)))
            text = normalize_transcript(" ".join(segment.text for segment in segments))
        except Exception:
            raise HTTPException(503, "Voice recognition unavailable") from None
        return validate_transcript(text,language)
    finally:
        slots.release()
