import whisper

print("Loading Whisper model...")

model = whisper.load_model("base")

print("Whisper loaded successfully.")

def transcribe(audio_path):
    """
    Convert speech to text.
    """

    result = model.transcribe(
        audio_path,
        language="en"
    )

    return result["text"].strip()


if __name__ == "__main__":

    audio = input("Audio file path: ")

    text = transcribe(audio)

    print("\nRecognized Text:")
    print(text)