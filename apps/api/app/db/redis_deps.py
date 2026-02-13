from __future__ import annotations

from collections.abc import AsyncGenerator
from app.db.redis_client import redis_client


async def get_redis() -> AsyncGenerator:
    yield redis_client
