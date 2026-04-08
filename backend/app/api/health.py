from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.planning import HealthResponse


router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    settings = get_settings()
    return HealthResponse(status="ok", program_scope=settings.program_scope)

