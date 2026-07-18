import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import AppException

logger = logging.getLogger("taskflow")


def register_exception_handlers(app: FastAPI) -> None:
    """Wires up every global exception handler on the given app instance.
    Called once from main.py's create_app(). Every handler returns the same
    {"detail", "error_code"} shape promised in ARCHITECTURE.md §6, so the
    frontend can branch on error_code instead of parsing message strings.
    """

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message, "error_code": exc.error_code},
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        # Framework-raised errors that never touch our code. Two distinct
        # sources land here: fastapi.HTTPException (e.g.
        # OAuth2PasswordBearer's "Not authenticated") is a *subclass* of
        # Starlette's, but Starlette's own routing (404 route not found,
        # 405 method not allowed) raises the *base* class directly.
        # Registering on the base class catches both -- registering on the
        # FastAPI subclass alone silently misses the routing-layer errors,
        # which is exactly what happened when this was first tested.
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail, "error_code": "HTTP_ERROR"},
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": exc.errors(), "error_code": "VALIDATION_ERROR"},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        # Anything not already an AppException is a bug, not an expected
        # error -- log it with a traceback but never leak internals to the client.
        logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal server error", "error_code": "INTERNAL_ERROR"},
        )
