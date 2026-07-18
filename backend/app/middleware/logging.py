import logging
import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

logger = logging.getLogger("taskflow.request")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Structured request logging: one line per request with method, path,
    resulting status code, and latency in milliseconds. This is the kind of
    thing you'd ship to stdout in production and let the platform (Docker,
    Render, wherever) collect -- not a replacement for real observability
    tooling, but the minimum a production API should have.
    """

    async def dispatch(self, request: Request, call_next):
        start_time = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start_time) * 1000

        logger.info(
            "%s %s -> %s (%.1fms)",
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
        )
        return response
