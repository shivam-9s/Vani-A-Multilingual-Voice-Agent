"""
==========================================================
FASTER WHISPER SPEECH SERVICE
==========================================================
"""

from logging import info
import os
import shutil
import subprocess

from numpy import info

from faster_whisper import WhisperModel

from backend.utils.transcript_normalizer import normalize_transcript

print("Loading Faster-Whisper model...")

model = WhisperModel(
    "large-v3",
    device="cpu",
    compute_type="int8"
)

print("Faster-Whisper Ready!")


class SpeechService:

    def transcribe(self, audio_path: str):

        wav_path = audio_path + ".wav"

        # --------------------------------------------------
        # Convert to clean 16kHz mono WAV
        # --------------------------------------------------

        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                audio_path,

                "-ac", "1",
                "-ar", "16000",

                "-af",
                "highpass=f=80,lowpass=f=7000,volume=4",

                wav_path
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True
        )

        shutil.copy(
            wav_path,
            "last_recording.wav"
        )

        print("=" * 60)
        print("Saved last_recording.wav")
        print("=" * 60)

        # --------------------------------------------------
        # Whisper
        # --------------------------------------------------

        segments, info = model.transcribe(

            wav_path,

            beam_size=5,

            vad_filter=True,

            language=None,                    # Auto detect English/Hindi
            condition_on_previous_text=False, # Prevent language drift
            temperature=0.0,                  # More stable transcription

            vad_parameters=dict(
                min_silence_duration_ms=300
            )

        )
        transcript = ""

        for segment in segments:

            transcript += segment.text + " "

        transcript = transcript.strip()
        print(f"Detected Language: {info.language}")
        print(f"Language Probability: {info.language_probability:.2f}")

        print("\nRaw Transcript:")
        print(transcript)

        # --------------------------------------------------
        # Normalize transcript
        # --------------------------------------------------

        transcript = normalize_transcript(transcript)

        print("\nNormalized Transcript:")
        print(transcript)

        if os.path.exists(wav_path):

            os.remove(wav_path)

        return transcript


speech_service = SpeechService()