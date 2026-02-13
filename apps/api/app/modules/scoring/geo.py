from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass(frozen=True)
class GeoFeatures:
    last_country: str | None
    current_country: str | None
    seconds_since_last: int | None
    is_switch: bool
    is_suspicious_switch: bool


def _geo_key(customer_id: str) -> str:
    return f"rf:geo:last:{customer_id}"


async def compute_geo_anomaly(
    *,
    redis,
    customer_id: str,
    country: str | None,
    suspicious_window_seconds: int = 6 * 60 * 60,  # 6 hours
) -> GeoFeatures:
    """
    Stores last seen geo as "ts:CC" in Redis.
    Flags suspicious if country changes within suspicious_window_seconds.
    """
    now = int(time.time())
    key = _geo_key(customer_id)

    last_raw = await redis.get(key)
    last_country: str | None = None
    seconds_since_last: int | None = None

    if last_raw:
        s = last_raw.decode("utf-8") if isinstance(last_raw, (bytes, bytearray)) else str(last_raw)
        try:
            ts_s, cc = s.split(":")
            last_ts = int(ts_s)
            last_country = cc if cc else None
            seconds_since_last = max(0, now - last_ts)
        except Exception:
            last_country = None
            seconds_since_last = None

    current_country = country

    is_switch = (
        last_country is not None
        and current_country is not None
        and last_country != current_country
    )

    is_suspicious_switch = bool(
        is_switch
        and seconds_since_last is not None
        and seconds_since_last <= suspicious_window_seconds
    )

    # Update state only if current_country is present
    if current_country:
        await redis.set(key, f"{now}:{current_country}")
        await redis.expire(key, 30 * 24 * 60 * 60)  # 30 days

    return GeoFeatures(
        last_country=last_country,
        current_country=current_country,
        seconds_since_last=seconds_since_last,
        is_switch=is_switch,
        is_suspicious_switch=is_suspicious_switch,
    )
