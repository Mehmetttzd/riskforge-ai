from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib


ARTIFACT_DIR = Path(__file__).resolve().parent / "artifacts"


def latest_metadata_path() -> Path | None:
    metas = sorted(ARTIFACT_DIR.glob("model_*.json"))
    return metas[-1] if metas else None


def load_latest_model() -> tuple[Any, dict] | tuple[None, None]:
    meta_path = latest_metadata_path()
    if meta_path is None:
        return None, None

    meta = json.loads(meta_path.read_text())
    model_path = ARTIFACT_DIR / meta["artifact"]
    model = joblib.load(model_path)
    return model, meta
