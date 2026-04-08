import unittest

from app.schemas.transcript import CompletedCourse
from app.services.catalog_service import CatalogService
from app.services.planner import PlannerService


class PlannerServiceTest(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog_service = CatalogService()
        self.planner = PlannerService(self.catalog_service)

    def test_build_plan_respects_prerequisites(self) -> None:
        completed = [
            CompletedCourse(
                course_code="CSCI 21100",
                course_title="Introduction to Computer Science",
                term="Fall 2024",
                grade="A",
                credits=4.0,
            ),
            CompletedCourse(
                course_code="CSCI 21200",
                course_title="Data Structures",
                term="Spring 2025",
                grade="A-",
                credits=4.0,
            ),
            CompletedCourse(
                course_code="MATH 20100",
                course_title="Calculus I",
                term="Spring 2025",
                grade="B+",
                credits=4.0,
            ),
        ]

        plan = self.planner.build_multi_semester_plan(
            completed_courses=completed,
            target_role="backend",
            max_credits_per_semester=9,
            preferred_start_term="Fall",
        )

        first_term_codes = [course.course_code for course in plan.semesters[0].courses]
        self.assertIn("CSCI 31300", first_term_codes)
        self.assertIn("CSCI 34000", first_term_codes)
        self.assertNotIn("CSCI 38100", first_term_codes)

    def test_remaining_requirements_drop_after_completed_courses(self) -> None:
        completed = [
            CompletedCourse(
                course_code="CSCI 21100",
                course_title="Introduction to Computer Science",
                term="Fall 2024",
                grade="A",
                credits=4.0,
            ),
            CompletedCourse(
                course_code="CSCI 21200",
                course_title="Data Structures",
                term="Spring 2025",
                grade="A-",
                credits=4.0,
            ),
            CompletedCourse(
                course_code="MATH 20100",
                course_title="Calculus I",
                term="Spring 2025",
                grade="B+",
                credits=4.0,
            ),
            CompletedCourse(
                course_code="MATH 39100",
                course_title="Discrete Mathematics",
                term="Spring 2025",
                grade="A",
                credits=3.0,
            ),
        ]

        requirements = self.catalog_service.get_degree_requirements("ccny-cs")
        remaining = self.planner.get_remaining_requirements(
            completed=self.planner.get_completed_course_set(completed),
            requirements=requirements,
            course_catalog=self.catalog_service.get_course_catalog(),
        )

        remaining_ids = {requirement.requirement_id for requirement in remaining}
        self.assertNotIn("core_foundations", remaining_ids)
        self.assertIn("core_cs", remaining_ids)


if __name__ == "__main__":
    unittest.main()
