"""Record route patterns and timings only. Never log input or session identifiers."""
import logging
from time import monotonic
from fastapi.responses import JSONResponse

log = logging.getLogger("vani.http")


async def logging_middleware(request, call_next):
    started = monotonic()
    size = request.headers.get("content-length")
    if size is not None:
        try:
            length = int(size)
        except ValueError:
            return JSONResponse({"detail": "Invalid content length"}, 400)
        limit = 9*1024*1024 if request.url.path in ("/assistant/audio", "/speech-to-text") else 16384
        if length > limit:
            return JSONResponse({"detail": "Request too large"}, 413)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    route = getattr(request.scope.get("route"), "path", "unmatched")
    log.info("%s %s %s %.1fms", request.method, route, response.status_code,
             (monotonic()-started)*1000)
    return response
