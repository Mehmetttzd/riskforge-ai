from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.deps import get_db
from app.db.redis_deps import get_redis
from app.modules.cases.service import (
    create_case_for_transaction,
    get_case_by_transaction,
)
from app.modules.ingestion.repo import get_latest_risk_score, get_transaction
from app.modules.ingestion.schemas import TransactionDecisionOut, TransactionIn
from app.modules.ingestion.service import (
    log_idempotent_replay,
    persist_transaction_bundle,
)
from app.modules.ml.features import merchant_keyword_risky
from app.modules.ml.inference import ml_score as infer_ml_score
from app.modules.scoring.device_rep import (
    get_device_reputation,
    record_bad_device_event,
)
from app.modules.scoring.features import compute_velocity
from app.modules.scoring.geo import compute_geo_anomaly
from app.modules.scoring.rules import apply_rules, decision_from_score, summarize_hits

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.post("", response_model=TransactionDecisionOut, status_code=status.HTTP_201_CREATED)
async def ingest_transaction(
    payload: TransactionIn,
    response: Response,
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
) -> TransactionDecisionOut:
    # 1) Idempotency: if tx exists, return existing latest score/decision
    existing = await get_transaction(db, payload.id)
    if existing is not None:
        latest = await get_latest_risk_score(db, payload.id)
        if latest is not None:
            await log_idempotent_replay(db, payload.id)
            response.status_code = status.HTTP_200_OK
            return TransactionDecisionOut(
                transaction_id=payload.id,
                score=latest.score,
                decision=latest.decision,
                reason=latest.reason,
            )
        # If tx exists but no score (shouldn't happen), we fall through and rescore.

    # 2) Compute velocity features (10-minute window)
    vel = await compute_velocity(
        redis=redis,
        customer_id=payload.customer_id,
        amount=payload.amount,
        window_seconds=600,
    )

    # 2.1) Compute geo anomaly (6-hour suspicious switch window)
    geo = await compute_geo_anomaly(
        redis=redis,
        customer_id=payload.customer_id,
        country=payload.country,
        suspicious_window_seconds=6 * 60 * 60,
    )

    # 2.2) Compute device reputation
    dev = await get_device_reputation(
        redis=redis,
        customer_id=payload.customer_id,
        device_id=payload.device_id,
    )

    # 3) Rule scoring (rules + features)
    results = apply_rules(
        amount=payload.amount,
        country=payload.country,
        device_id=payload.device_id,
        ip_address=payload.ip_address,
        merchant=payload.merchant,
        velocity_tx_count=vel.tx_count,
        velocity_total_amount=vel.total_amount,
        geo_is_suspicious_switch=geo.is_suspicious_switch,
        geo_seconds_since_last=geo.seconds_since_last,
        geo_last_country=geo.last_country,
        geo_current_country=geo.current_country,
        device_is_blacklisted=dev.is_blacklisted,
        device_is_whitelisted=dev.is_whitelisted,
        device_risk_score=dev.risk_score,
        device_bad_events=dev.bad_events,
        device_is_new_for_customer=dev.is_new_for_customer,
    )

    score, reason = summarize_hits(results)
    rule_score = score  # keep rule score separate

    # Add feature context into reason (audit-friendly)
    reason = (
        f"{reason}; velocity(tx_count={vel.tx_count}, total={vel.total_amount:.2f}); "
        f"geo(last={geo.last_country}, curr={geo.current_country}, dt={geo.seconds_since_last}s); "
        f"device(id={dev.device_id}, new={dev.is_new_for_customer}, risk={dev.risk_score}, "
        f"bad={dev.bad_events}, flag={'black' if dev.is_blacklisted else 'white' if dev.is_whitelisted else 'none'})"
    )

    # 4) ML scoring (build features from payload)
    features = {
        "amount": float(payload.amount),
        "has_device": 0
        if (payload.device_id is None or str(payload.device_id).strip() == "")
        else 1,
        "has_country": 0
        if (payload.country is None or str(payload.country).strip() == "")
        else 1,
        "merchant_risky": merchant_keyword_risky(payload.merchant),
        "currency_usd": 1 if (payload.currency or "").upper() == "USD" else 0,
    }

    ml_s, model_version = infer_ml_score(features)

    # 5) Combine scores (simple weighted blend)
    if ml_s is None:
        final_score = rule_score
    else:
        final_score = int(round(0.65 * rule_score + 0.35 * ml_s))
        if final_score > 100:
            final_score = 100

    # Decision uses final_score
    decision = decision_from_score(final_score)

    # Add ML context into reason (audit-friendly)
    reason = (
        f"{reason}; rule={rule_score}; ml={ml_s if ml_s is not None else 'na'}; "
        f"model={model_version if model_version else 'na'}"
    )

    # 6) Case auto-create for review/block decisions
    if decision in {"review", "block"}:
        existing_case = await get_case_by_transaction(db, payload.id)
        if existing_case is None:
            priority = "high" if decision == "block" else "medium"
            await create_case_for_transaction(db=db, tx_id=payload.id, priority=priority)

        # Update device reputation on bad outcomes
        await record_bad_device_event(
            redis=redis,
            device_id=payload.device_id,
            increment_risk=15,
        )

    # 7) Persist bundle (store rule + ml + final)
    await persist_transaction_bundle(
        db=db,
        tx_id=payload.id,
        customer_id=payload.customer_id,
        amount=payload.amount,
        currency=payload.currency,
        country=payload.country,
        ip_address=payload.ip_address,
        device_id=payload.device_id,
        merchant=payload.merchant,
        rule_score=rule_score,
        ml_score=ml_s,
        model_version=model_version,
        final_score=final_score,
        decision=decision,
        reason=reason,
    )

    return TransactionDecisionOut(
        transaction_id=payload.id,
        score=final_score,
        decision=decision,
        reason=reason,
    )
