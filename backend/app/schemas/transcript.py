from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class ValidationWarning(BaseModel):
    code: str
    message: str


class CompletedCourse(BaseModel):
    course_code: str
    course_title: str
    term: str
    grade: str
    credits: float


class ParsedTranscript(BaseModel):
    student_name: str | None = None
    institution_name: str | None = None
    completed_courses: List[CompletedCourse] = Field(default_factory=list)
    validation_warnings: List[ValidationWarning] = Field(default_factory=list)
    review_required: bool = True


class TranscriptUploadResponse(BaseModel):
    transcript_id: str
    filename: str
    storage_path: str
    upload_status: str


class ParseTranscriptResponse(BaseModel):
    transcript_id: str
    parsed_transcript: ParsedTranscript


class ReviewTranscriptRequest(BaseModel):
    completed_courses: List[CompletedCourse]


class ReviewTranscriptResponse(BaseModel):
    transcript_id: str
    review_status: str
    parsed_transcript: ParsedTranscript


class TranscriptSummaryResponse(BaseModel):
    student_id: str
    transcript_id: str
    completed_courses: List[CompletedCourse]
    review_confirmed: bool
