import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import get_settings
from app.core.exception_handlers import register_exception_handlers
from app.core.logging_config import setup_logging
from app.database.mongodb import close_mongo_connection, connect_to_mongo
from app.middleware.logging import RequestLoggingMiddleware
from app.routers import auth, categories, health, tasks

settings = get_settings()
setup_logging(level=logging.DEBUG if settings.DEBUG else logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: open the Mongo client once for the process's lifetime.
    await connect_to_mongo()
    yield
    # Shutdown: close it cleanly instead of letting connections leak.
    await close_mongo_connection()


def create_app() -> FastAPI:
    """App factory instead of a bare module-level `app`. This is what lets
    tests spin up isolated FastAPI instances (e.g. with overridden
    dependencies) without importing side effects from this module.
    """
    app = FastAPI(
        title=settings.APP_NAME,
        debug=settings.DEBUG,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestLoggingMiddleware)

    register_exception_handlers(app)

    app.include_router(health.router, prefix=settings.API_V1_PREFIX)
    app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
    app.include_router(categories.router, prefix=settings.API_V1_PREFIX)
    app.include_router(tasks.router, prefix=settings.API_V1_PREFIX)

    return app


app = create_app()
