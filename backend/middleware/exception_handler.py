"""
==========================================================
VANI GLOBAL EXCEPTION HANDLER
==========================================================
"""

from fastapi import Request
from fastapi.responses import JSONResponse


# ==========================================================
# GLOBAL EXCEPTION
# ==========================================================

async def global_exception_handler(
    request: Request,
    exc: Exception
):

    return JSONResponse(

        status_code=500,

        content={

            "success": False,

            "error": "Internal Server Error",

            "message": "Request failed"

        }

    )


# ==========================================================
# 404
# ==========================================================

async def not_found_handler(
    request: Request,
    exc
):

    return JSONResponse(

        status_code=404,

        content={

            "success": False,

            "error": "Route Not Found"

        }

    )
