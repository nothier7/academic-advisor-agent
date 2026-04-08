from fastapi import APIRouter, HTTPException

from app.core.config import get_settings
from app.core.store import store
from app.schemas.transcript import TranscriptSummaryResponse


router = APIRouter(prefix="/students", tags=["students"])


@router.get("/me/transcript-summary", response_model=TranscriptSummaryResponse)
def get_current_student_transcript_summary() -> TranscriptSummaryResponse:
    settings = get_settings()
    for transcript_id in reversed(store.transcript_order):
        transcript = store.transcripts[transcript_id]
        if transcript.student_id != settings.default_student_id:
            continue
        if transcript.parsed_transcript is None:
            continue
        return TranscriptSummaryResponse(
            student_id=settings.default_student_id,
            transcript_id=transcript_id,
            completed_courses=transcript.parsed_transcript.completed_courses,
            review_confirmed=transcript.review_confirmed,
        )

    raise HTTPException(status_code=404, detail="No transcript summary is available yet.")

