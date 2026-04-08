from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List, Set

from app.schemas.planning import (
    EligibleCourse,
    MachineReadablePlan,
    PlanWarning,
    RemainingRequirement,
    SemesterCourseRecommendation,
    SemesterPlan,
)
from app.schemas.transcript import CompletedCourse
from app.services.catalog_service import CatalogService


PASSING_GRADES = {"A", "A-", "B+", "B", "B-", "C+", "C"}
TERM_SEQUENCE = ["Fall", "Spring"]


class PlannerService:
    def __init__(self, catalog_service: CatalogService) -> None:
        self.catalog_service = catalog_service

    def load_degree_requirements(self, program_id: str) -> Dict[str, Any]:
        return self.catalog_service.get_degree_requirements(program_id)

    def get_completed_course_set(self, completed_courses: List[CompletedCourse]) -> Set[str]:
        return {
            course.course_code
            for course in completed_courses
            if course.grade.upper() in PASSING_GRADES
        }

    def get_remaining_requirements(
        self,
        completed: Set[str],
        requirements: Dict[str, Any],
        course_catalog: List[Dict[str, Any]],
    ) -> List[RemainingRequirement]:
        course_lookup = {course["course_code"]: course for course in course_catalog}
        remaining: List[RemainingRequirement] = []

        for group in requirements["requirement_groups"]:
            if group["type"] == "required_courses":
                missing = [code for code in group["required_courses"] if code not in completed]
                if missing:
                    remaining.append(
                        RemainingRequirement(
                            requirement_id=group["id"],
                            label=group["label"],
                            remaining_courses=missing,
                            remaining_credits=sum(course_lookup[code]["credits"] for code in missing),
                        )
                    )
            elif group["type"] == "elective_credits":
                earned = sum(
                    course_lookup[code]["credits"]
                    for code in completed
                    if code in group["options"]
                )
                remaining_credits = max(group["minimum_credits"] - earned, 0)
                if remaining_credits > 0:
                    remaining.append(
                        RemainingRequirement(
                            requirement_id=group["id"],
                            label=group["label"],
                            remaining_courses=[],
                            remaining_credits=remaining_credits,
                        )
                    )

        return remaining

    def get_eligible_courses(
        self,
        completed: Set[str],
        remaining: List[RemainingRequirement],
        course_catalog: List[Dict[str, Any]],
        target_role: str,
        preferred_term: str,
    ) -> List[EligibleCourse]:
        requirement_targets = self._build_requirement_targets(remaining)
        eligible_courses: List[EligibleCourse] = []

        for course in course_catalog:
            course_code = course["course_code"]
            if course_code in completed:
                continue
            if preferred_term not in course["offered_terms"]:
                continue
            if not self._prereqs_satisfied(course["prerequisites"], completed):
                continue

            requirement_target = requirement_targets.get(course_code)
            if requirement_target is None and not self._course_is_elective_option(course_code, remaining):
                continue

            eligible_courses.append(
                EligibleCourse(
                    course_code=course_code,
                    course_title=course["title"],
                    credits=course["credits"],
                    category=course["category"],
                    requirement_target=requirement_target or "technical_electives",
                    career_score=self.score_course_for_career(course, target_role),
                )
            )

        eligible_courses.sort(
            key=lambda course: (
                0 if course.requirement_target != "technical_electives" else 1,
                -course.career_score,
                course.course_code,
            )
        )
        return eligible_courses

    def score_course_for_career(self, course: Dict[str, Any], target_role: str) -> float:
        profile = self.catalog_service.get_career_profile(target_role)
        weights = profile["tag_weights"]
        score = 0.0
        for tag in course["tags"]:
            score += weights.get(tag, 0.0)
        return round(score, 2)

    def build_multi_semester_plan(
        self,
        completed_courses: List[CompletedCourse],
        target_role: str,
        max_credits_per_semester: int,
        preferred_start_term: str,
        program_id: str = "ccny-cs",
    ) -> MachineReadablePlan:
        requirements = self.load_degree_requirements(program_id)
        course_catalog = self.catalog_service.get_course_catalog()
        completed = self.get_completed_course_set(completed_courses)
        remaining = self.get_remaining_requirements(completed, requirements, course_catalog)
        warnings: List[PlanWarning] = []
        assumptions = [
            "The planner assumes catalog-year rules match the seeded V1 requirement set.",
            "Only reviewed transcript records with passing grades count toward prerequisites.",
        ]

        if not remaining:
            return MachineReadablePlan(
                program_id=program_id,
                target_career_path=target_role,
                total_remaining_credits=0.0,
                remaining_requirements=[],
                semesters=[],
                assumptions=assumptions,
                warnings=[
                    PlanWarning(
                        code="degree_complete",
                        message="No remaining requirements were found for the seeded ruleset.",
                    )
                ],
            )

        working_completed = set(completed)
        semesters: List[SemesterPlan] = []
        term_cursor = preferred_start_term
        term_number = 1

        while remaining:
            eligible_courses = self.get_eligible_courses(
                completed=working_completed,
                remaining=remaining,
                course_catalog=course_catalog,
                target_role=target_role,
                preferred_term=term_cursor,
            )

            semester_courses = self._select_semester_courses(
                eligible_courses=eligible_courses,
                max_credits=max_credits_per_semester,
                remaining=remaining,
            )

            if not semester_courses:
                warnings.append(
                    PlanWarning(
                        code="planning_stall",
                        message=f"No eligible courses were available for {term_cursor} {term_number}. Review prerequisite coverage or catalog data.",
                    )
                )
                break

            semesters.append(
                SemesterPlan(
                    term_label=f"{term_cursor} Semester {term_number}",
                    total_credits=sum(course.credits for course in semester_courses),
                    courses=semester_courses,
                )
            )

            for course in semester_courses:
                working_completed.add(course.course_code)

            remaining = self.get_remaining_requirements(working_completed, requirements, course_catalog)
            term_cursor = self._next_term(term_cursor)
            term_number += 1

            if term_number > 8:
                warnings.append(
                    PlanWarning(
                        code="term_limit",
                        message="Planner stopped after eight semesters to avoid an infinite planning loop.",
                    )
                )
                break

        total_remaining_credits = round(
            sum(requirement.remaining_credits for requirement in remaining)
            + sum(semester.total_credits for semester in semesters),
            2,
        )
        return MachineReadablePlan(
            program_id=program_id,
            target_career_path=target_role,
            total_remaining_credits=total_remaining_credits,
            remaining_requirements=remaining,
            semesters=semesters,
            assumptions=assumptions,
            warnings=warnings,
        )

    @staticmethod
    def _prereqs_satisfied(prerequisites: List[str], completed: Set[str]) -> bool:
        return all(prerequisite in completed for prerequisite in prerequisites)

    @staticmethod
    def _next_term(current_term: str) -> str:
        current_index = TERM_SEQUENCE.index(current_term)
        return TERM_SEQUENCE[(current_index + 1) % len(TERM_SEQUENCE)]

    @staticmethod
    def _course_is_elective_option(course_code: str, remaining: List[RemainingRequirement]) -> bool:
        return any(requirement.requirement_id == "technical_electives" for requirement in remaining)

    @staticmethod
    def _build_requirement_targets(remaining: List[RemainingRequirement]) -> Dict[str, str]:
        targets: Dict[str, str] = {}
        for requirement in remaining:
            for course_code in requirement.remaining_courses:
                targets[course_code] = requirement.requirement_id
        return targets

    @staticmethod
    def _select_semester_courses(
        eligible_courses: List[EligibleCourse],
        max_credits: int,
        remaining: List[RemainingRequirement],
    ) -> List[SemesterCourseRecommendation]:
        selected: List[SemesterCourseRecommendation] = []
        running_credits = 0.0
        elective_credits_needed = {
            requirement.requirement_id: requirement.remaining_credits
            for requirement in remaining
            if requirement.requirement_id == "technical_electives"
        }

        for course in eligible_courses:
            if running_credits + course.credits > max_credits:
                continue

            if course.requirement_target == "technical_electives":
                remaining_elective_credits = elective_credits_needed.get("technical_electives", 0.0)
                if remaining_elective_credits <= 0:
                    continue
                elective_credits_needed["technical_electives"] = max(
                    remaining_elective_credits - course.credits,
                    0.0,
                )

            selected.append(
                SemesterCourseRecommendation(
                    course_code=course.course_code,
                    course_title=course.course_title,
                    credits=course.credits,
                    requirement_target=course.requirement_target,
                    career_score=course.career_score,
                )
            )
            running_credits += course.credits

        return selected

