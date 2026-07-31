from src.inference.audio_recorder import record_audio
from src.inference.speech_to_text import transcribe
from src.assistant.assistant_engine import VaniAssistant


def main():

    assistant = VaniAssistant()

    print("=" * 60)
    print("VANI MULTILINGUAL VOICE ASSISTANT")
    print("Say 'exit' to quit.")
    print("=" * 60)

    while True:

        print("\n🎤 Listening...")

        audio_file = record_audio()

        text = transcribe(audio_file)

        print(f"\nYou : {text}")

        if text.strip().lower() == "exit":
            print("\nGoodbye!")
            break

        result = assistant.chat(text)

        print("\n" + "=" * 60)

        print("Intent      :", result["intent"])
        print("Confidence  :", result["confidence"])
        print("Inference   :", result["inference_time_ms"], "ms")

        print("\nEntities")

        if result["entities"]:
            for key, value in result["entities"].items():
                print(f"{key:<15}: {value}")
        else:
            print("None")

        if result["top_predictions"]:

            print("\nTop Predictions")

            for pred in result["top_predictions"]:
                print(
                    f"{pred['intent']:<30}"
                    f"{pred['confidence']}%"
                )

        print("\nVani")
        print(result["response"])

        print("=" * 60)


if __name__ == "__main__":
    main()