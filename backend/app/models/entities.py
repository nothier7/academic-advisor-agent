from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional

from app.schemas.planning import AdvisingPlanResponse
from app.schemas.transcript import ParsedTranscript


@dataclass
class StudentProfileEntity:
    student_id: str
    program_id: str
    catalog_year: str
    target_career_path: str = "backend"


@dataclass
class TranscriptEntity:
    transcript_id: str
    student_id: str
    filename: str
    storage_path: str
    file_bytes: bytes
    uploaded_at: datetime
    extracted_text: str = ""
    parsed_transcript: Optional[ParsedTranscript] = None
    review_confirmed: bool = False


@dataclass
class PlanEntity:
    plan_id: str
    student_id: str
    transcript_id: str
    response: AdvisingPlanResponse
    generated_at: datetime


@dataclass
class AppStore:
    students: Dict[str, StudentProfileEntity] = field(default_factory=dict)
    transcripts: Dict[str, TranscriptEntity] = field(default_factory=dict)
    plans: Dict[str, PlanEntity] = field(default_factory=dict)
    transcript_order: List[str] = field(default_factory=list)

