"""
==========================================================
VANI ASSISTANT SERVICE
==========================================================

Loads the assistant once when the backend starts.

Every API request uses the same assistant instance.

==========================================================
"""

from src.assistant.assistant_engine import VaniAssistant


class AssistantService:

    def __init__(self):

        print("=" * 60)
        print("Loading Assistant Service...")
        print("=" * 60)

        self.assistant = VaniAssistant()

        print("Assistant Service Ready.")

    # ======================================================

    def chat(self, text):

        return self.assistant.chat(text)


# ==========================================================
# Singleton Instance
# ==========================================================

assistant_service = AssistantService()