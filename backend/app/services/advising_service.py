from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from app.models.entities import PlanEntity, TranscriptEntity
from app.schemas.planning import AdvisingPlanResponse, PlanExplanation, PlanningRequest
from app.services.planner import PlannerService
from app.services.retrieval import RetrievalService


class AdvisingService:
    """Coordinates planning and explanation without hiding business logic in the LLM layer."""

    def __init__(self, planner_service: PlannerService, retrieval_service: RetrievalService) -> None:
        self.planner_service = planner_service
        self.retrieval_service = retrieval_service

    def generate_advising_plan(
        self,
        transcript: TranscriptEntity,
        request: PlanningRequest,
    ) -> AdvisingPlanResponse:
        if transcript.parsed_transcript is None:
            raise ValueError("Transcript must be parsed before planning.")
        if not transcript.review_confirmed:
            raise ValueError("Transcript must be reviewed before planning.")

        machine_plan = self.planner_service.build_multi_semester_plan(
            completed_courses=transcript.parsed_transcript.completed_courses,
            target_role=request.target_career_path,
            max_credits_per_semester=request.max_credits_per_semester,
            preferred_start_term=request.preferred_start_term,
        )
        retrieved_context = self.retrieval_service.retrieve_plan_context(
            plan=machine_plan,
            target_role=request.target_career_path,
        )
        explanation = self._build_explanation(machine_plan, retrieved_context)

        return AdvisingPlanResponse(
            plan_id=str(uuid4()),
            transcript_id=transcript.transcript_id,
            machine_readable_plan=machine_plan,
            retrieved_context=retrieved_context,
            explanation=explanation,
        )

    @staticmethod
    def to_entity(student_id: str, transcript_id: str, response: AdvisingPlanResponse) -> PlanEntity:
        return PlanEntity(
            plan_id=response.plan_id,
            student_id=student_id,
            transcript_id=transcript_id,
            response=response,
            generated_at=datetime.utcnow(),
        )

    def _build_explanation(self, machine_plan, retrieved_context) -> PlanExplanation:
        course_count = sum(len(semester.courses) for semester in machine_plan.semesters)
        source_titles = [chunk.title for chunk in retrieved_context]
        summary = (
            f"The planner generated {len(machine_plan.semesters)} semesters covering {course_count} courses "
            f"for the {machine_plan.program_id} ruleset. Core requirements are scheduled before electives, "
            f"and supporting context was pulled from {', '.join(source_titles) or 'the curated advising corpus'}."
        )

        semester_rationales = []
        for semester in machine_plan.semesters:
            course_list = ", ".join(course.course_code for course in semester.courses)
            semester_rationales.append(
                f"{semester.term_label} focuses on {course_list}. The sequence preserves prerequisite order "
                f"while keeping the term near {int(semester.total_credits)} credits."
            )

        return PlanExplanation(
            summary=summary,
            semester_rationales=semester_rationales,
            cited_sources=source_titles,
        )

