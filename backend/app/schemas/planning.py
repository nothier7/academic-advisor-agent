from typing import List, Literal

from pydantic import BaseModel, Field


CareerPath = Literal["backend", "data", "ml", "general_swe"]


class HealthResponse(BaseModel):
    status: str
    program_scope: str


class RemainingRequirement(BaseModel):
    requirement_id: str
    label: str
    remaining_courses: List[str] = Field(default_factory=list)
    remaining_credits: float = 0.0


class EligibleCourse(BaseModel):
    course_code: str
    course_title: str
    credits: float
    category: str
    requirement_target: str
    career_score: float


class PlanWarning(BaseModel):
    code: str
    message: str


class SemesterCourseRecommendation(BaseModel):
    course_code: str
    course_title: str
    credits: float
    requirement_target: str
    career_score: float


class SemesterPlan(BaseModel):
    term_label: str
    total_credits: float
    courses: List[SemesterCourseRecommendation] = Field(default_factory=list)


class MachineReadablePlan(BaseModel):
    program_id: str
    target_career_path: CareerPath
    total_remaining_credits: float
    remaining_requirements: List[RemainingRequirement] = Field(default_factory=list)
    semesters: List[SemesterPlan] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    warnings: List[PlanWarning] = Field(default_factory=list)


class ContextChunk(BaseModel):
    source_id: str
    title: str
    text: str
    relevance_score: float


class PlanExplanation(BaseModel):
    summary: str
    semester_rationales: List[str] = Field(default_factory=list)
    cited_sources: List[str] = Field(default_factory=list)


class PlanningRequest(BaseModel):
    transcript_id: str
    target_career_path: CareerPath = "backend"
    max_credits_per_semester: int = Field(default=18, ge=3, le=18)
    preferred_start_term: Literal["Fall", "Spring"] = "Fall"


class AdvisingPlanResponse(BaseModel):
    plan_id: str
    transcript_id: str
    machine_readable_plan: MachineReadablePlan
    retrieved_context: List[ContextChunk] = Field(default_factory=list)
    explanation: PlanExplanation
