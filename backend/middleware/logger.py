"""
==========================================================
VANI LOGGING MIDDLEWARE
==========================================================
"""

import time

from fastapi import Request


# ==========================================================
# REQUEST LOGGER
# ==========================================================

async def logging_middleware(request: Request, call_next):

    start = time.time()

    response = await call_next(request)

    end = time.time()

    elapsed = (end - start) * 1000

    print()

    print("=" * 60)

    print(request.method, request.url.path)

    print("Status Code :", response.status_code)

    print(f"Time        : {elapsed:.2f} ms")

    print("=" * 60)

    return response