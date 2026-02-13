# 🧠 RiskForge AI — Global Fraud Detection & Risk Intelligence Platform

RiskForge AI is an enterprise-style fraud detection backend designed to simulate production-grade risk engines used in FinTech, Banking, and Payment systems.

Built inside WSL using a modular architecture with async SQLAlchemy and Redis-powered real-time features.

---

## 🚀 Tech Stack

- Python 3.12
- FastAPI
- SQLAlchemy 2.0 (async)
- PostgreSQL
- Redis
- Alembic
- Scikit-learn
- Docker Compose
- Poetry

---

## 🔍 Core Capabilities

### Rule-Based Engine
- High amount detection
- Risky merchant keyword detection
- Missing device scoring
- Geo anomaly detection
- Velocity spike detection
- Device reputation scoring

### Case Management
- Auto-create investigation cases on review/block
- Assign analysts
- Resolve workflow
- Full audit trail

### Device Reputation Engine
- Blacklist / whitelist support
- Risk accumulation via bad events
- New-device detection per customer

### ML Integration (Phase 5)
- Logistic Regression baseline model
- Feature extraction module
- Model versioning
- Blended rule + ML score
- Model artifact registry

---

## 🏗 Architecture

riskforge/
├── apps/api/app/
│ ├── core/
│ ├── db/
│ ├── modules/
│ │ ├── ingestion/
│ │ ├── scoring/
│ │ ├── cases/
│ │ ├── monitoring/
│ │ └── ml/
├── infra/
├── scripts/
└── docs/


---

## 📈 Roadmap

- Drift monitoring (PSI)
- Model registry API
- Async scoring queue (Celery)
- Analytics dashboard
- Champion/Challenger model framework

---

## ⚡ Status

Phase 1–5 completed:
- Foundation
- Rule Engine
- Case Management
- Feature Engineering
- ML Baseline Integration