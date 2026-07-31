import sounddevice as sd
import soundfile as sf

SAMPLE_RATE = 16000

def record_audio(filename="recording.wav", duration=5):

    print("Speak now...")

    recording = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )

    sd.wait()

    sf.write(
        filename,
        recording,
        SAMPLE_RATE
    )

    print("Recording saved.")

    return filename


if __name__ == "__main__":

    record_audio()