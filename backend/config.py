"""
==========================================================
VANI BACKEND CONFIGURATION
==========================================================
"""

# ==========================================================
# API INFORMATION
# ==========================================================

API_TITLE = "VANI API"

API_DESCRIPTION = "Multilingual Voice Assistant Backend"

API_VERSION = "1.0.0"

# ==========================================================
# SERVER
# ==========================================================

HOST = "127.0.0.1"

PORT = 8000

DEBUG = False

# ==========================================================
# CORS
# ==========================================================

ALLOWED_ORIGINS = [

    "http://localhost:3000",

    "http://127.0.0.1:3000",

    "http://localhost:5173",

    "http://127.0.0.1:5173"

]

import os
if os.getenv("VANI_ORIGINS"):
    ALLOWED_ORIGINS = [s.strip() for s in os.environ["VANI_ORIGINS"].split(",") if s.strip()]
