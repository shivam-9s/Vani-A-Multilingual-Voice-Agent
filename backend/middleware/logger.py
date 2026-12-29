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
    record(route, response.status_code, monotonic()-started)
    return response


from collections import defaultdict
from threading import Lock

stats = defaultdict(lambda: [0,0,0.0])
lock = Lock()


def record(route, status, duration):
    with lock:
        row = stats[route]
        row[0] += 1
        row[1] += int(status>=500)
        row[2] += duration


def snapshot():
    with lock:
        return [dict(route=route,requests=n,errors=errors,mean_ms=round(1000*elapsed/n,2))
                for route,(n,errors,elapsed) in stats.items()]
