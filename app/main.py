from fastapi import FastAPI

from app.api.routes.evaluate import router as evaluate_router
from app.api.routes.ingest import router as ingest_router
from app.api.routes.judge import router as judge_router
from app.config import get_settings

settings = get_settings()

app = FastAPI(title=settings.app_name, version="0.1.0")
app.include_router(ingest_router)
app.include_router(evaluate_router)
app.include_router(judge_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
