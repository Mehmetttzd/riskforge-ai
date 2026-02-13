from fastapi import FastAPI
from app.core.config import settings
from app.modules.monitoring.router import router as monitoring_router
from app.modules.ingestion.router import router as ingestion_router
from app.modules.cases.router import router as cases_router
from app.modules.monitoring.device_admin import router as device_admin_router
from app.modules.ml.label_router import router as ml_router

def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name)
    app.include_router(monitoring_router)
    app.include_router(ingestion_router)
    app.include_router(cases_router)
    app.include_router(device_admin_router)
    app.include_router(ml_router)

    return app


app = create_app()
