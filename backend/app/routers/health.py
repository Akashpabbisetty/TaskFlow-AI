from fastapi import APIRouter, status
from sqlalchemy import text

from app.database.mongodb import mongodb
from app.database.postgres import engine

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live", status_code=status.HTTP_200_OK)
async def liveness() -> dict:
    """Always 200 if the process is up. This is what a load balancer or
    orchestrator (k8s, ECS, ...) polls to decide whether to restart the
    container -- it must never depend on the database.
    """
    return {"status": "alive"}


@router.get("/ready", status_code=status.HTTP_200_OK)
async def readiness() -> dict:
    """Checks that PostgreSQL and MongoDB are actually reachable. This is
    what an orchestrator polls to decide whether to route traffic to this
    instance -- separate from liveness because a DB outage should stop new
    traffic without triggering a restart loop.
    """
    checks = {"postgres": False, "mongodb": False}

    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        checks["postgres"] = True
    except Exception:
        pass

    try:
        if mongodb.client is not None:
            await mongodb.client.admin.command("ping")
            checks["mongodb"] = True
    except Exception:
        pass

    overall_status = "ready" if all(checks.values()) else "degraded"
    return {"status": overall_status, "checks": checks}
