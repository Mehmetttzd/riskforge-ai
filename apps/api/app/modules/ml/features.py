from __future__ import annotations

def merchant_keyword_risky(merchant: str | None) -> int:
    if not merchant:
        return 0
    m = merchant.lower()
    return int(any(k in m for k in ["gift", "crypto", "voucher", "wire"]))


def extract_features(tx) -> dict:
    # tx is Transaction ORM row
    return {
        "amount": float(tx.amount),
        "has_device": 0 if (tx.device_id is None or str(tx.device_id).strip() == "") else 1,
        "has_country": 0 if (tx.country is None or str(tx.country).strip() == "") else 1,
        "merchant_risky": merchant_keyword_risky(tx.merchant),
        "currency_usd": 1 if (tx.currency or "").upper() == "USD" else 0,
    }
