from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import pandas as pd
import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, accuracy_score
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import SessionLocal
from app.db.models.transaction import Transaction
from app.db.models.transaction_label import TransactionLabel
from app.modules.ml.features import extract_features


ARTIFACT_DIR = Path(__file__).resolve().parents[1] / "apps" / "api" / "app" / "modules" / "ml" / "artifacts"
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)


async def load_dataset(db: AsyncSession) -> pd.DataFrame:
    stmt = (
        select(Transaction, TransactionLabel)
        .join(TransactionLabel, TransactionLabel.transaction_id == Transaction.id)
    )
    res = await db.execute(stmt)
    rows = res.all()

    data = []
    for tx, lab in rows:
        feats = extract_features(tx)
        feats["label"] = int(lab.label)
        data.append(feats)

    return pd.DataFrame(data)


async def main() -> None:
    async with SessionLocal() as db:
        df = await load_dataset(db)

    if df.empty or df["label"].nunique() < 2:
        raise SystemExit("Need at least 2 classes of labels (0 and 1) to train.")

    X = df.drop(columns=["label"])
    y = df["label"]

    model = LogisticRegression(max_iter=1000)
    model.fit(X, y)

    prob = model.predict_proba(X)[:, 1]
    pred = (prob >= 0.5).astype(int)

    metrics = {
        "accuracy": float(accuracy_score(y, pred)),
        "roc_auc": float(roc_auc_score(y, prob)),
        "rows": int(len(df)),
        "features": list(X.columns),
    }

    model_version = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + str(uuid4())[:8]
    artifact_name = f"model_{model_version}.joblib"
    meta_name = f"model_{model_version}.json"

    joblib.dump(model, ARTIFACT_DIR / artifact_name)

    meta = {
        "model_version": model_version,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "artifact": artifact_name,
        "algo": "LogisticRegression",
        "metrics": metrics,
    }
    (ARTIFACT_DIR / meta_name).write_text(json.dumps(meta, indent=2))

    print("Saved:", artifact_name)
    print("Meta:", meta_name)
    print("Metrics:", metrics)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
