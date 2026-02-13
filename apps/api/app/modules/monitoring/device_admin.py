from __future__ import annotations

from fastapi import APIRouter, Depends
from app.db.redis_deps import get_redis

router = APIRouter(prefix="/admin/devices", tags=["admin-devices"])


@router.post("/{device_id}/blacklist")
async def blacklist(device_id: str, redis=Depends(get_redis)) -> dict:
    await redis.set(f"rf:dev:flag:{device_id}", "black")
    await redis.expire(f"rf:dev:flag:{device_id}", 90 * 24 * 60 * 60)
    return {"device_id": device_id, "flag": "black"}


@router.post("/{device_id}/whitelist")
async def whitelist(device_id: str, redis=Depends(get_redis)) -> dict:
    await redis.set(f"rf:dev:flag:{device_id}", "white")
    await redis.expire(f"rf:dev:flag:{device_id}", 90 * 24 * 60 * 60)
    return {"device_id": device_id, "flag": "white"}


@router.delete("/{device_id}/flag")
async def clear_flag(device_id: str, redis=Depends(get_redis)) -> dict:
    await redis.delete(f"rf:dev:flag:{device_id}")
    return {"device_id": device_id, "flag": None}
