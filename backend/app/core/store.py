from datetime import datetime

from app.core.config import get_settings
from app.models.entities import AppStore, StudentProfileEntity


settings = get_settings()

store = AppStore(
    students={
        settings.default_student_id: StudentProfileEntity(
            student_id=settings.default_student_id,
            program_id="ccny-cs",
            catalog_year="2025-2026",
            target_career_path="backend",
        )
    }
)


def utcnow() -> datetime:
    return datetime.utcnow()

