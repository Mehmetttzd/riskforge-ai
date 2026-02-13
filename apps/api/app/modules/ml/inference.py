from __future__ import annotations

from app.modules.ml.registry import load_latest_model

_cached = {"model": None, "meta": None}


def ml_score(features: dict) -> tuple[int | None, str | None]:
    """
    Returns (ml_score_0_100, model_version) or (None, None) if no model exists.
    """
    if _cached["model"] is None:
        model, meta = load_latest_model()
        _cached["model"] = model
        _cached["meta"] = meta

    model = _cached["model"]
    meta = _cached["meta"]
    if model is None or meta is None:
        return None, None

    # model expects a dataframe-like dict of columns
    import pandas as pd
    X = pd.DataFrame([features])
    prob = float(model.predict_proba(X)[:, 1][0])
    score = int(round(prob * 100))
    return max(0, min(100, score)), str(meta["model_version"])
