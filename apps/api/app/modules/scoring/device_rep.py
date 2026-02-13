from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass(frozen=True)
class DeviceReputation:
    device_id: str | None
    is_blacklisted: bool
    is_whitelisted: bool
    risk_score: int  # 0-100
    bad_events: int
    is_new_for_customer: bool


def _flag_key(device_id: str) -> str:
    return f"rf:dev:flag:{device_id}"  # "black" | "white"


def _rep_key(device_id: str) -> str:
    return f"rf:dev:rep:{device_id}"  # hash: risk_score, bad_events, updated_at


def _cust_dev_key(customer_id: str) -> str:
    return f"rf:cust:devset:{customer_id}"  # set of device_ids


async def get_device_reputation(
    *,
    redis,
    customer_id: str,
    device_id: str | None,
) -> DeviceReputation:
    if not device_id:
        return DeviceReputation(
            device_id=None,
            is_blacklisted=False,
            is_whitelisted=False,
            risk_score=0,
            bad_events=0,
            is_new_for_customer=False,
        )

    flag = await redis.get(_flag_key(device_id))
    flag_s = flag.decode("utf-8") if isinstance(flag, (bytes, bytearray)) else (str(flag) if flag else "")

    is_black = flag_s == "black"
    is_white = flag_s == "white"

    # Read reputation hash
    rep = await redis.hgetall(_rep_key(device_id))
    # rep values are bytes
    def _b(v) -> str:
        return v.decode("utf-8") if isinstance(v, (bytes, bytearray)) else str(v)

    risk_score = int(_b(rep.get(b"risk_score", b"0")))
    bad_events = int(_b(rep.get(b"bad_events", b"0")))

    # Is device new for this customer?
    existed = await redis.sismember(_cust_dev_key(customer_id), device_id)
    is_new_for_customer = not bool(existed)

    # Update customer-device set
    await redis.sadd(_cust_dev_key(customer_id), device_id)
    await redis.expire(_cust_dev_key(customer_id), 30 * 24 * 60 * 60)  # 30 days

    return DeviceReputation(
        device_id=device_id,
        is_blacklisted=is_black,
        is_whitelisted=is_white,
        risk_score=max(0, min(100, risk_score)),
        bad_events=max(0, bad_events),
        is_new_for_customer=is_new_for_customer,
    )


async def record_bad_device_event(
    *,
    redis,
    device_id: str | None,
    increment_risk: int = 15,
) -> None:
    """
    Call this when we BLOCK a tx or open a case.
    """
    if not device_id:
        return
    key = _rep_key(device_id)
    now = int(time.time())

    # bump counters
    await redis.hincrby(key, "bad_events", 1)
    await redis.hincrby(key, "risk_score", increment_risk)
    await redis.hset(key, "updated_at", str(now))
    await redis.expire(key, 90 * 24 * 60 * 60)  # 90 days
