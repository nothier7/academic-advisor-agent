from __future__ import annotations

from io import BytesIO
import re
from typing import List

from app.schemas.transcript import CompletedCourse, ParsedTranscript, ValidationWarning


TERM_PATTERN = re.compile(r"^(?:term|semester)\s*:\s*(.+)$", re.IGNORECASE)
PIPE_COURSE_PATTERN = re.compile(
    r"^(?P<code>[A-Z]{2,4}\s*\d{5})\s*\|\s*(?P<title>.+?)\s*\|\s*(?P<grade>[A-Z][+-]?)\s*\|\s*(?P<credits>\d+(?:\.\d+)?)$"
)
SPACE_COURSE_PATTERN = re.compile(
    r"^(?P<code>[A-Z]{2,4}\s*\d{5})\s+(?P<title>.+?)\s+(?P<grade>[A-Z][+-]?)\s+(?P<credits>\d+(?:\.\d+)?)$"
)


class TranscriptParserService:
    """Handles text extraction, parsing, normalization, and validation."""

    def extract_text_from_pdf(self, file_bytes: bytes) -> str:
        """Read text from a machine-readable PDF and fall back to byte decoding in local tests."""
        try:
            from pypdf import PdfReader

            reader = PdfReader(BytesIO(file_bytes))
            pages = [page.extract_text() or "" for page in reader.pages]
            extracted = "\n".join(pages).strip()
            if extracted:
                return extracted
        except Exception:
            pass

        return file_bytes.decode("utf-8", errors="ignore").strip()

    def needs_review(self, extracted_text: str) -> bool:
        return not extracted_text or len(extracted_text.splitlines()) < 3

    def parse_transcript_text(self, text: str) -> ParsedTranscript:
        current_term = "Unknown Term"
        courses: List[CompletedCourse] = []

        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue

            term_match = TERM_PATTERN.match(line)
            if term_match:
                current_term = term_match.group(1).strip()
                continue

            parsed_course = self._parse_course_line(line, current_term)
            if parsed_course is not None:
                courses.append(parsed_course)

        parsed = ParsedTranscript(
            completed_courses=courses,
            validation_warnings=self.validate_parsed_transcript(courses),
        )
        parsed.review_required = True
        return parsed

    def normalize_course_code(self, raw_code: str) -> str:
        normalized = raw_code.replace(" ", "")
        department = normalized[:4]
        number = normalized[4:]
        return f"{department} {number}".strip()

    def extract_completed_courses(self, parsed_transcript: ParsedTranscript) -> List[CompletedCourse]:
        return parsed_transcript.completed_courses

    def validate_parsed_transcript(self, courses: List[CompletedCourse]) -> List[ValidationWarning]:
        warnings: List[ValidationWarning] = []
        if not courses:
            warnings.append(
                ValidationWarning(
                    code="no_courses_found",
                    message="No course rows matched the known transcript format.",
                )
            )
            return warnings

        seen_codes: set[tuple[str, str]] = set()
        for course in courses:
            key = (course.course_code, course.term)
            if key in seen_codes:
                warnings.append(
                    ValidationWarning(
                        code="duplicate_course",
                        message=f"{course.course_code} appears more than once in {course.term}.",
                    )
                )
            seen_codes.add(key)

            if course.grade in {"D", "F", "W"}:
                warnings.append(
                    ValidationWarning(
                        code="non_passing_grade",
                        message=f"{course.course_code} has grade {course.grade} and may not satisfy prerequisites.",
                    )
                )

        return warnings

    def _parse_course_line(self, line: str, current_term: str) -> CompletedCourse | None:
        for pattern in (PIPE_COURSE_PATTERN, SPACE_COURSE_PATTERN):
            match = pattern.match(line)
            if not match:
                continue

            return CompletedCourse(
                course_code=self.normalize_course_code(match.group("code")),
                course_title=match.group("title").strip(),
                term=current_term,
                grade=match.group("grade"),
                credits=float(match.group("credits")),
            )

        return None

