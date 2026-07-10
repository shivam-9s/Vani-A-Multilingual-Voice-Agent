"""
Conversation Memory
"""

class ConversationMemory:

    def __init__(self):

        self.last_order = None
        self.last_product = None
        self.last_intent = None

    # -----------------------------

    def update(self, entities, intent):

        self.last_intent = intent

        if "order_id" in entities:

            self.last_order = entities["order_id"]

        if "product" in entities:

            self.last_product = entities["product"]

    # -----------------------------

    def inject(self, text):

        if self.last_order:

            if "it" in text.lower():

                text += f" {self.last_order}"

        if self.last_product:

            if "that" in text.lower():

                text += f" {self.last_product}"

        return text


memory = ConversationMemory()