"""
==========================================================
VANI ENTITY PATTERNS
==========================================================

Centralized regex patterns used by the Entity Extractor.

Keeping every regex here makes the extractor cleaner
and easier to maintain.
==========================================================
"""

import re


# ==========================================================
# CUSTOMER INFORMATION
# ==========================================================

EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    re.IGNORECASE
)

PHONE_PATTERN = re.compile(
    r"\b(?:\+91[- ]?)?[6-9]\d{9}\b"
)

PINCODE_PATTERN = re.compile(
    r"\b\d{6}\b"
)

# ==========================================================
# ORDER RELATED
# ==========================================================

ORDER_ID_PATTERN = re.compile(
    r"\bORD\d{4,}\b",
    re.IGNORECASE
)

TRACKING_ID_PATTERN = re.compile(
    r"\bTRK\d{4,}\b",
    re.IGNORECASE
)

INVOICE_ID_PATTERN = re.compile(
    r"\bINV\d{4,}\b",
    re.IGNORECASE
)

PAYMENT_ID_PATTERN = re.compile(
    r"\bPAY\d{4,}\b",
    re.IGNORECASE
)

COMPLAINT_ID_PATTERN = re.compile(
    r"\bCMP\d{4,}\b",
    re.IGNORECASE
)

# ==========================================================
# PRODUCT
# ==========================================================

QUANTITY_PATTERN = re.compile(
    r"\b\d+\b"
)

PRICE_PATTERN = re.compile(
    r"(?:₹|Rs\.?|INR)?\s*(\d+(?:\.\d+)?)",
    re.IGNORECASE
)

# ==========================================================
# DATE
# ==========================================================

DATE_PATTERN = re.compile(
    r"\b(today|tomorrow|yesterday)\b",
    re.IGNORECASE
)

TIME_PATTERN = re.compile(
    r"\b\d{1,2}(?::\d{2})?\s?(?:am|pm)?\b",
    re.IGNORECASE
)

# ==========================================================
# LOCATION
# ==========================================================

CITY_LIST = {

    "delhi",

    "mumbai",

    "bangalore",

    "bengaluru",

    "hyderabad",

    "pune",

    "chennai",

    "kolkata",

    "ahmedabad",

    "jaipur",

    "lucknow",

    "surat",

    "bhopal",

    "indore",

    "patna",

    "kanpur",

    "nagpur",

    "visakhapatnam",

    "noida",

    "gurgaon"

}

STATE_LIST = {

    "karnataka",

    "maharashtra",

    "delhi",

    "uttar pradesh",

    "rajasthan",

    "gujarat",

    "madhya pradesh",

    "bihar",

    "telangana",

    "tamil nadu",

    "west bengal"

}

COUNTRY_LIST = {

    "india",

    "usa",

    "uk",

    "canada",

    "australia"

}