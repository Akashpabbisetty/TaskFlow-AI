from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Single source of truth for runtime config.

    Every value is read from the environment (via .env in dev, real env vars
    in production). Nothing in this app should hardcode a URL, secret, or
    origin -- it should come from here instead.
    """

    APP_NAME: str = "TaskFlow AI"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # PostgreSQL
    POSTGRES_URL: str

    # MongoDB
    MONGODB_URL: str
    MONGODB_DB_NAME: str

    # JWT (used starting Milestone 5)
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


@lru_cache
def get_settings() -> Settings:
    """Cached accessor so Settings() is parsed once per process, and so
    routers/services can depend on this via FastAPI's Depends() instead of
    importing a module-level singleton directly.
    """
    return Settings()
