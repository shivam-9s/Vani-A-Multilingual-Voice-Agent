"""Record route patterns and timings only. Never log input or session identifiers."""
import logging
from time import monotonic

log = logging.getLogger("vani.http")


async def logging_middleware(request, call_next):
    started = monotonic()
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    route = getattr(request.scope.get("route"), "path", "unmatched")
    log.info("%s %s %s %.1fms", request.method, route, response.status_code,
             (monotonic()-started)*1000)
    return response
