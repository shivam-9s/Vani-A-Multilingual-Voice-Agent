"""
==========================================================
VANI FASTAPI SERVER
==========================================================

Main entry point for the VANI Backend.

Responsibilities
----------------
• Create FastAPI application
• Configure CORS
• Register Exception Handlers
• Register API Routes
• Start Uvicorn Server

==========================================================
"""
from backend.api.support import router as support_router
from backend.api.audio_routes import router as audio_router
from backend.api.speech_routes import router as speech_router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from backend.middleware.limits import RequestLimits
from backend.middleware.logger import logging_middleware
from backend.api.routes import router
from backend.config import (
    API_TITLE,
    API_DESCRIPTION,
    API_VERSION,
    ALLOWED_ORIGINS,
    HOST,
    PORT,
    DEBUG
)

from backend.middleware.exception_handler import (
    global_exception_handler,
    not_found_handler
)

# ==========================================================
# CREATE FASTAPI APPLICATION
# ==========================================================

app = FastAPI(

    title=API_TITLE,

    description=API_DESCRIPTION,

    version=API_VERSION

)
# ==========================================================
# MIDDLEWARE
# ==========================================================

app.include_router(support_router)
app.middleware("http")(logging_middleware)
app.add_middleware(RequestLimits)

# ==========================================================
# EXCEPTION HANDLERS
# ==========================================================

app.add_exception_handler(

    Exception,

    global_exception_handler

)

app.add_exception_handler(

    404,

    not_found_handler

)

# ==========================================================
# CORS CONFIGURATION
# ==========================================================

app.add_middleware(

    CORSMiddleware,

    allow_origins=ALLOWED_ORIGINS,

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"]

)

# ==========================================================
# REGISTER API ROUTES
# ==========================================================

app.include_router(
    router,
    tags=["VANI APIs"]
)

app.include_router(
    speech_router,
    tags=["Speech"]
)

app.include_router(
    audio_router,
    tags=["Audio"]

)
# ==========================================================
# START SERVER
# ==========================================================

from backend.api.routes import WEB
from fastapi.staticfiles import StaticFiles
if (WEB / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=WEB / "assets"), name="assets")

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(

        "backend.app:app",

        host=HOST,

        port=PORT,

        reload=DEBUG

    )
