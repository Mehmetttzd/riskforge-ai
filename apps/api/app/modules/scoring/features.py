from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass(frozen=True)
class VelocityFeatures:
    window_seconds: int
    tx_count: int
    total_amount: float


def _key(customer_id: str, window_seconds: int) -> str:
    return f"rf:vel:{window_seconds}:{customer_id}"


async def compute_velocity(
    *,
    redis,
    customer_id: str,
    amount: float,
    window_seconds: int = 600,  # 10 minutes
) -> VelocityFeatures:
    """
    Redis list-based sliding window.
    Stores (timestamp, amount) items and trims old ones.
    """
    now = int(time.time())
    key = _key(customer_id, window_seconds)

    # store as "ts:amount"
    await redis.rpush(key, f"{now}:{amount}")
    await redis.expire(key, window_seconds + 60)

    items = await redis.lrange(key, 0, -1)

    # prune old items
    cutoff = now - window_seconds
    kept: list[tuple[int, float]] = []
    for raw in items:
        s = raw.decode("utf-8") if isinstance(raw, (bytes, bytearray)) else str(raw)
        ts_s, amt_s = s.split(":")
        ts = int(ts_s)
        amt = float(amt_s)
        if ts >= cutoff:
            kept.append((ts, amt))

    # rewrite trimmed list if needed
    if len(kept) != len(items):
        await redis.delete(key)
        if kept:
            await redis.rpush(key, *[f"{ts}:{amt}" for ts, amt in kept])
            await redis.expire(key, window_seconds + 60)

    tx_count = len(kept)
    total_amount = sum(a for _, a in kept)

    return VelocityFeatures(window_seconds=window_seconds, tx_count=tx_count, total_amount=total_amount)
