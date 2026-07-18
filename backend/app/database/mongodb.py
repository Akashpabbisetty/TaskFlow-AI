from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config.settings import get_settings

settings = get_settings()


class MongoDB:
    """Holds the single Motor client for the app's lifetime. Created empty
    at import time; populated by connect_to_mongo() during startup so the
    client is opened once per process, not once per request.
    """

    client: AsyncIOMotorClient | None = None


mongodb = MongoDB()


async def connect_to_mongo() -> None:
    # serverSelectionTimeoutMS bounds how long any operation (e.g. the
    # readiness check's ping) waits before giving up on a down/unreachable
    # Mongo instance. The driver default is 30s, which would make a health
    # check endpoint hang for 30 seconds instead of reporting "degraded".
    mongodb.client = AsyncIOMotorClient(settings.MONGODB_URL, serverSelectionTimeoutMS=5000)


async def close_mongo_connection() -> None:
    if mongodb.client is not None:
        mongodb.client.close()


def get_mongo_db() -> AsyncIOMotorDatabase:
    """FastAPI dependency that returns the app's Mongo database handle.
    Raises if called before startup has run, which should never happen
    outside of a broken test setup.
    """
    if mongodb.client is None:
        raise RuntimeError("MongoDB client not initialized -- did the app startup lifespan run?")
    return mongodb.client[settings.MONGODB_DB_NAME]
