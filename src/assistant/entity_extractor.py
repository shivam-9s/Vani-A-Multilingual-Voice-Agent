"""
==========================================================
VANI ENTITY EXTRACTOR
==========================================================

Extracts structured entities from user text.

Pipeline

Text
  ↓
Regex Extraction
  ↓
Validation
  ↓
Structured Entities

==========================================================
"""

import re
from src.assistant.entity_normalizer import EntityNormalizer
from src.assistant.entity_patterns import *
from src.assistant.entity_validator import EntityValidator


# ==========================================================
# ENTITY EXTRACTOR
# ==========================================================

class EntityExtractor:

    def __init__(self):
        self.validator = EntityValidator()
        self.normalizer = EntityNormalizer()

    # ======================================================
    # MAIN FUNCTION
    # ======================================================

    def extract(self, text):

        entities = {}

        entities.update(self.extract_contact(text))
        entities.update(self.extract_ids(text))
        entities.update(self.extract_location(text))
        entities.update(self.extract_datetime(text))
        entities.update(self.extract_product(text))
        entities = self.normalizer.normalize(entities)

        return entities

    # ======================================================
    # CONTACT
    # ======================================================

    def extract_contact(self, text):

        entities = {}

        email = EMAIL_PATTERN.search(text)

        if email:

            value = email.group()

            if self.validator.is_valid_email(value):
                entities["email"] = value

        phone = PHONE_PATTERN.search(text)

        if phone:

            value = phone.group()

            if self.validator.is_valid_phone(value):
                entities["phone"] = value

        pincode = PINCODE_PATTERN.search(text)

        if pincode:

            value = pincode.group()

            if self.validator.is_valid_pincode(value):
                entities["pincode"] = value

        return entities

    # ======================================================
    # IDs
    # ======================================================

    def extract_ids(self, text):

        entities = {}

        order = ORDER_ID_PATTERN.search(text)

        if order:

            value = order.group().upper()

            if self.validator.is_valid_order_id(value):
                entities["order_id"] = value

        tracking = TRACKING_ID_PATTERN.search(text)

        if tracking:

            value = tracking.group().upper()

            if self.validator.is_valid_tracking_id(value):
                entities["tracking_id"] = value

        invoice = INVOICE_ID_PATTERN.search(text)

        if invoice:

            value = invoice.group().upper()

            if self.validator.is_valid_invoice_id(value):
                entities["invoice_id"] = value

        payment = PAYMENT_ID_PATTERN.search(text)

        if payment:

            value = payment.group().upper()

            if self.validator.is_valid_payment_id(value):
                entities["payment_id"] = value

        complaint = COMPLAINT_ID_PATTERN.search(text)

        if complaint:

            value = complaint.group().upper()

            if self.validator.is_valid_complaint_id(value):
                entities["complaint_id"] = value

        return entities

    # ======================================================
    # LOCATION
    # ======================================================

    def extract_location(self, text):

        entities = {}

        words = text.lower().split()

        for word in words:

            if word in CITY_LIST:

                if self.validator.is_valid_city(word):
                    entities["city"] = word.title()

            if word in STATE_LIST:

                if self.validator.is_valid_state(word):
                    entities["state"] = word.title()

            if word in COUNTRY_LIST:

                if self.validator.is_valid_country(word):
                    entities["country"] = word.title()

        return entities

    # ======================================================
    # DATE & TIME
    # ======================================================

    def extract_datetime(self, text):

        entities = {}

        date = DATE_PATTERN.search(text)

        if date:

            entities["date"] = date.group().lower()

        time = TIME_PATTERN.search(text)

        if time:

            value = time.group().strip()

            # Only accept proper time expressions
            if (
                ":" in value
                or "am" in value.lower()
                or "pm" in value.lower()
            ):

                if self.validator.is_valid_time(value):

                    entities["time"] = value

        return entities

    # ======================================================
    # PRODUCT
    # ======================================================

    def extract_product(self, text):

        entities = {}

        # --------------------------------------------------
        # Skip quantity & price extraction when IDs exist
        # --------------------------------------------------

        if any(pattern.search(text) for pattern in [

            ORDER_ID_PATTERN,
            TRACKING_ID_PATTERN,
            INVOICE_ID_PATTERN,
            PAYMENT_ID_PATTERN,
            COMPLAINT_ID_PATTERN

        ]):

            return entities

        lower = text.lower()

        # --------------------------------------------------
        # PRICE
        # --------------------------------------------------

        if (
            "₹" in text
            or "rs" in lower
            or "price" in lower
            or "cost" in lower
            or "amount" in lower
        ):

            price = PRICE_PATTERN.search(text)

            if price:

                value = price.group(1)

                if self.validator.is_valid_price(value):

                    entities["price"] = value

        # --------------------------------------------------
        # QUANTITY
        # --------------------------------------------------

        quantity_keywords = [

            "buy",
            "order",
            "qty",
            "quantity",
            "piece",
            "pieces",
            "units"

        ]

        if any(keyword in lower for keyword in quantity_keywords):

            quantity = QUANTITY_PATTERN.search(text)

            if quantity:

                value = quantity.group()

                if self.validator.is_valid_quantity(value):

                    entities["quantity"] = value

        return entities


# ==========================================================
# TESTING
# ==========================================================

if __name__ == "__main__":

    extractor = EntityExtractor()

    tests = [

        "Track my order ORD12345",

        "Track shipment TRK98765",

        "Invoice INV45678",

        "Complaint CMP12345",

        "Payment PAY99887",

        "Send invoice to abc@gmail.com",

        "Call me on 9876543210",

        "Deliver tomorrow",

        "Meeting at 8 PM",

        "Deliver to 560001",

        "Nearest store in Delhi",

        "I live in Bangalore Karnataka",

        "Deliver to India",

        "Buy 3 phones",

        "Price is ₹599"

    ]

    print("=" * 60)
    print("VANI ENTITY EXTRACTOR")
    print("=" * 60)

    for sentence in tests:

        print("\nInput")
        print(sentence)

        print("\nEntities")
        print(extractor.extract(sentence))

        print("-" * 60)