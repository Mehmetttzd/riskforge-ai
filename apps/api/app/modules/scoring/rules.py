from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class RuleResult:
    name: str
    points: int
    hit: bool
    note: str


def apply_rules(
    *,
    amount: float,
    country: str | None,
    device_id: str | None,
    ip_address: str | None,
    merchant: str | None,
    velocity_tx_count: int | None = None,
    velocity_total_amount: float | None = None,
    geo_is_suspicious_switch: bool | None = None,
    geo_seconds_since_last: int | None = None,
    geo_last_country: str | None = None,
    geo_current_country: str | None = None,
    device_is_blacklisted: bool | None = None,
    device_is_whitelisted: bool | None = None,
    device_risk_score: int | None = None,
    device_bad_events: int | None = None,
    device_is_new_for_customer: bool | None = None,
) -> list[RuleResult]:
    results: list[RuleResult] = []

    # Rule 1: High amount
    hit = amount >= 2000
    results.append(
        RuleResult(
            name="high_amount_2000",
            points=35,
            hit=hit,
            note="Amount >= 2000" if hit else "OK",
        )
    )

    # Rule 2: Very high amount
    hit = amount >= 8000
    results.append(
        RuleResult(
            name="very_high_amount_8000",
            points=55,
            hit=hit,
            note="Amount >= 8000" if hit else "OK",
        )
    )

    # Rule 3: Missing device
    hit = device_id is None or device_id.strip() == ""
    results.append(
        RuleResult(
            name="missing_device_id",
            points=20,
            hit=hit,
            note="No device_id provided" if hit else "OK",
        )
    )

    # Rule 4: Suspicious merchant keyword
    if merchant:
        m = merchant.lower()
        hit = any(k in m for k in ["gift", "crypto", "voucher", "wire"])
    else:
        hit = False

    results.append(
        RuleResult(
            name="merchant_keyword_risky",
            points=15,
            hit=hit,
            note="Merchant contains risky keyword" if hit else "OK",
        )
    )

    # Rule 5: Velocity count spike
    if velocity_tx_count is not None:
        hit = velocity_tx_count >= 5
        results.append(
            RuleResult(
                name="velocity_tx_count_5_in_window",
                points=25,
                hit=hit,
                note=f"tx_count={velocity_tx_count}",
            )
        )

    # Rule 6: Velocity amount spike
    if velocity_total_amount is not None:
        hit = velocity_total_amount >= 5000
        results.append(
            RuleResult(
                name="velocity_total_amount_5000_in_window",
                points=25,
                hit=hit,
                note=f"total_amount={velocity_total_amount:.2f}",
            )
        )
        
    # Rule: Geo anomaly (country switch in short window)
    if geo_is_suspicious_switch is not None:
        hit = geo_is_suspicious_switch
        note = "OK"
        if hit:
            note = f"{geo_last_country}->{geo_current_country} in {geo_seconds_since_last}s"
        results.append(
            RuleResult(
                name="geo_country_switch_short_window",
                points=30,
                hit=hit,
                note=note,
            )
        )
        
            # Rule: Device blacklist
    if device_is_blacklisted is not None:
        hit = device_is_blacklisted is True
        results.append(
            RuleResult(
                name="device_blacklisted",
                points=60,
                hit=hit,
                note="blacklisted" if hit else "OK",
            )
        )

    # Rule: Device risk score high (ignore if whitelisted)
    if device_risk_score is not None:
        hit = (device_risk_score >= 60) and not bool(device_is_whitelisted)
        results.append(
            RuleResult(
                name="device_risk_score_high",
                points=25,
                hit=hit,
                note=f"risk_score={device_risk_score}",
            )
        )

    # Rule: New device for customer (common fraud indicator)
    if device_is_new_for_customer is not None:
        hit = device_is_new_for_customer is True
        results.append(
            RuleResult(
                name="new_device_for_customer",
                points=15,
                hit=hit,
                note="new_device" if hit else "known_device",
            )
        )



    return results


def clamp_score(score: int) -> int:
    if score < 0:
        return 0
    if score > 100:
        return 100
    return score


def summarize_hits(results: Iterable[RuleResult]) -> tuple[int, str]:
    hits = [r for r in results if r.hit]
    score = clamp_score(sum(r.points for r in hits))

    if not hits:
        return 0, "No rule hits"

    reason = "; ".join(f"{r.name}(+{r.points})" for r in hits)
    return score, reason


def decision_from_score(score: int) -> str:
    if score >= 75:
        return "block"
    if score >= 40:
        return "review"
    return "approve"
