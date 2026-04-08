import unittest

from app.schemas.planning import MachineReadablePlan, PlanWarning, RemainingRequirement, SemesterCourseRecommendation, SemesterPlan
from app.services.catalog_service import CatalogService
from app.services.retrieval import RetrievalService


class RetrievalServiceTest(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog_service = CatalogService()
        self.retrieval = RetrievalService(self.catalog_service)

    def test_keyword_retrieval_returns_backend_context(self) -> None:
        plan = MachineReadablePlan(
            program_id="ccny-cs",
            target_career_path="backend",
            total_remaining_credits=6.0,
            remaining_requirements=[
                RemainingRequirement(
                    requirement_id="technical_electives",
                    label="Technical Electives",
                    remaining_courses=[],
                    remaining_credits=6.0,
                )
            ],
            semesters=[
                SemesterPlan(
                    term_label="Fall Semester 1",
                    total_credits=6.0,
                    courses=[
                        SemesterCourseRecommendation(
                            course_code="CSCI 34300",
                            course_title="Database Systems",
                            credits=3.0,
                            requirement_target="technical_electives",
                            career_score=5.5,
                        ),
                        SemesterCourseRecommendation(
                            course_code="CSCI 35500",
                            course_title="Internet and Web Technologies",
                            credits=3.0,
                            requirement_target="technical_electives",
                            career_score=5.0,
                        ),
                    ],
                )
            ],
            assumptions=[],
            warnings=[PlanWarning(code="example", message="example")],
        )

        chunks = self.retrieval.retrieve_plan_context(plan=plan, target_role="backend", top_k=2)

        self.assertGreaterEqual(len(chunks), 1)
        self.assertEqual(chunks[0].source_id, "backend-profile")


if __name__ == "__main__":
    unittest.main()

