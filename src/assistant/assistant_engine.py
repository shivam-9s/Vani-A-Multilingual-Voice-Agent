"""Local assistant uses the same safe flows as the HTTP service."""
import secrets
from backend.services.assistant_service import assistant_service, reset


class VaniAssistant:
    def __init__(self):
        self.key = secrets.token_hex(16)

    def chat(self, user_text):
        return assistant_service.chat(user_text, self.key)

    def reset(self):
        reset(self.key)


if __name__ == "__main__":
    assistant = VaniAssistant()
    while (message := input("You: ")).lower() != "exit":
        print(assistant.chat(message)["response"])
