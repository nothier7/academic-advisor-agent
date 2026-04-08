from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.plans import router as plans_router
from app.api.students import router as students_router
from app.api.transcripts import router as transcripts_router
from app.core.config import get_settings


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Deterministic academic planning with retrieval-backed explanations.",
)

app.include_router(health_router)
app.include_router(transcripts_router)
app.include_router(students_router)
app.include_router(plans_router)

