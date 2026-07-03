"""
==========================================================
VANI ENTITY VALIDATOR
==========================================================

Validates extracted entities before they are returned.

==========================================================
"""

import re


class EntityValidator:

    # ======================================================
    # EMAIL
    # ======================================================

    @staticmethod
    def is_valid_email(email):

        pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

        return bool(re.fullmatch(pattern, email))

    # ======================================================
    # PHONE
    # ======================================================

    @staticmethod
    def is_valid_phone(phone):

        pattern = r"^(?:\+91)?[6-9]\d{9}$"

        phone = phone.replace(" ", "").replace("-", "")

        return bool(re.fullmatch(pattern, phone))

    # ======================================================
    # PINCODE
    # ======================================================

    @staticmethod
    def is_valid_pincode(code):

        return bool(re.fullmatch(r"\d{6}", code))

    # ======================================================
    # ORDER ID
    # ======================================================

    @staticmethod
    def is_valid_order_id(order):

        return bool(re.fullmatch(r"ORD\d{4,}", order, re.IGNORECASE))

    # ======================================================
    # TRACKING ID
    # ======================================================

    @staticmethod
    def is_valid_tracking_id(track):

        return bool(re.fullmatch(r"TRK\d{4,}", track, re.IGNORECASE))

    # ======================================================
    # INVOICE ID
    # ======================================================

    @staticmethod
    def is_valid_invoice_id(invoice):

        return bool(re.fullmatch(r"INV\d{4,}", invoice, re.IGNORECASE))

    # ======================================================
    # PAYMENT ID
    # ======================================================

    @staticmethod
    def is_valid_payment_id(payment):

        return bool(re.fullmatch(r"PAY\d{4,}", payment, re.IGNORECASE))

    # ======================================================
    # COMPLAINT ID
    # ======================================================

    @staticmethod
    def is_valid_complaint_id(complaint):

        return bool(re.fullmatch(r"CMP\d{4,}", complaint, re.IGNORECASE))

    # ======================================================
    # PRICE
    # ======================================================

    @staticmethod
    def is_valid_price(price):

        try:

            value = float(price)

            return 0 < value <= 100000

        except:

            return False

    # ======================================================
    # QUANTITY
    # ======================================================

    @staticmethod
    def is_valid_quantity(quantity):

        try:

            value = int(quantity)

            return 1 <= value <= 100

        except:

            return False

    # ======================================================
    # TIME
    # ======================================================

    @staticmethod
    def is_valid_time(text):

        pattern = r"^\d{1,2}(:\d{2})?\s?(AM|PM|am|pm)?$"

        return bool(re.fullmatch(pattern, text.strip()))

    # ======================================================
    # CITY
    # ======================================================

    @staticmethod
    def is_valid_city(city):

        return len(city.strip()) > 1

    # ======================================================
    # STATE
    # ======================================================

    @staticmethod
    def is_valid_state(state):

        return len(state.strip()) > 1

    # ======================================================
    # COUNTRY
    # ======================================================

    @staticmethod
    def is_valid_country(country):

        return len(country.strip()) > 1
    

# ==========================================================
# TESTING
# ==========================================================

if __name__ == "__main__":

    print("=" * 60)
    print("VANI ENTITY VALIDATOR")
    print("=" * 60)

    print("Email      :", EntityValidator.is_valid_email("abc@gmail.com"))
    print("Phone      :", EntityValidator.is_valid_phone("9876543210"))
    print("Order ID   :", EntityValidator.is_valid_order_id("ORD12345"))
    print("Invoice ID :", EntityValidator.is_valid_invoice_id("INV45678"))
    print("Price      :", EntityValidator.is_valid_price("599"))
    print("Quantity   :", EntityValidator.is_valid_quantity("5"))
    print("Time       :", EntityValidator.is_valid_time("8 PM"))
    print("City       :", EntityValidator.is_valid_city("Delhi"))