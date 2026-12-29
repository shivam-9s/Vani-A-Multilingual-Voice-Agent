"""Per-process backstop. Configure proxy limits as well for multiple workers."""
from collections import OrderedDict, deque
from time import monotonic
from starlette.responses import JSONResponse


class RequestLimits:
    def __init__(self, app):
        self.app = app
        self.windows = OrderedDict()

    def allowed(self, address, voice, now):
        key = (address, voice)
        window = self.windows.setdefault(key, deque())
        self.windows.move_to_end(key)
        if len(self.windows) > 4096:
            self.windows.popitem(last=False)
        while window and window[0] <= now - 60:
            window.popleft()
        if len(window) >= (10 if voice else 120):
            return False
        window.append(now)
        return True

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] not in {"POST", "DELETE"}:
            return await self.app(scope, receive, send)
        voice = scope["path"].rstrip("/") in {"/assistant/audio", "/speech-to-text"}
        address = (scope.get("client") or ("unknown",))[0]
        if scope["path"].rstrip("/") == "/support/login":
            address = "login:" + address
            voice_limit = True
        else:
            voice_limit = voice
        if not self.allowed(address, voice_limit, monotonic()):
            error = JSONResponse({"detail": "Too many requests. Retry in one minute."}, 429,
                                 headers={"Retry-After": "60"})
            return await error(scope, receive, send)

        # Count the actual bytes, including chunked requests, before multipart parsing.
        limit = 9 * 1024 * 1024 if voice else 16384
        body = bytearray()
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            chunk = message.get("body", b"")
            if len(body) + len(chunk) > limit:
                error = JSONResponse({"detail": "Request too large"}, 413)
                return await error(scope, receive, send)
            body.extend(chunk)
            if not message.get("more_body"):
                break

        sent = False

        async def replay():
            nonlocal sent
            if sent:
                return await receive()
            sent = True
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        return await self.app(scope, replay, send)
