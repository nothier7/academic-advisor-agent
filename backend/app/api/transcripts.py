from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.core.config import get_settings
from app.core.store import store, utcnow
from app.models.entities import TranscriptEntity
from app.schemas.transcript import (
    ParseTranscriptResponse,
    ReviewTranscriptRequest,
    ReviewTranscriptResponse,
    TranscriptUploadResponse,
)
from app.services.storage import StorageService
from app.services.transcript_parser import TranscriptParserService


router = APIRouter(prefix="/transcripts", tags=["transcripts"])
settings = get_settings()
storage_service = StorageService()
parser_service = TranscriptParserService()


@router.post("/upload", response_model=TranscriptUploadResponse)
async def upload_transcript(file: UploadFile = File(...)) -> TranscriptUploadResponse:
    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    transcript_id = str(uuid4())
    storage_path = storage_service.upload_transcript(file.filename, file_bytes)
    entity = TranscriptEntity(
        transcript_id=transcript_id,
        student_id=settings.default_student_id,
        filename=file.filename,
        storage_path=storage_path,
        file_bytes=file_bytes,
        uploaded_at=utcnow(),
    )
    store.transcripts[transcript_id] = entity
    store.transcript_order.append(transcript_id)
    return TranscriptUploadResponse(
        transcript_id=transcript_id,
        filename=file.filename,
        storage_path=storage_path,
        upload_status="uploaded",
    )


@router.post("/{transcript_id}/parse", response_model=ParseTranscriptResponse)
def parse_transcript(transcript_id: str) -> ParseTranscriptResponse:
    transcript = store.transcripts.get(transcript_id)
    if transcript is None:
        raise HTTPException(status_code=404, detail="Transcript not found.")

    transcript.extracted_text = parser_service.extract_text_from_pdf(transcript.file_bytes)
    parsed_transcript = parser_service.parse_transcript_text(transcript.extracted_text)
    parsed_transcript.review_required = True
    transcript.parsed_transcript = parsed_transcript
    return ParseTranscriptResponse(
        transcript_id=transcript_id,
        parsed_transcript=parsed_transcript,
    )


@router.put("/{transcript_id}/review", response_model=ReviewTranscriptResponse)
def review_transcript(
    transcript_id: str,
    request: ReviewTranscriptRequest,
) -> ReviewTranscriptResponse:
    transcript = store.transcripts.get(transcript_id)
    if transcript is None:
        raise HTTPException(status_code=404, detail="Transcript not found.")
    if transcript.parsed_transcript is None:
        raise HTTPException(status_code=400, detail="Transcript must be parsed before review.")

    transcript.parsed_transcript.completed_courses = request.completed_courses
    transcript.parsed_transcript.validation_warnings = parser_service.validate_parsed_transcript(
        request.completed_courses
    )
    transcript.parsed_transcript.review_required = False
    transcript.review_confirmed = True
    return ReviewTranscriptResponse(
        transcript_id=transcript_id,
        review_status="confirmed",
        parsed_transcript=transcript.parsed_transcript,
    )

