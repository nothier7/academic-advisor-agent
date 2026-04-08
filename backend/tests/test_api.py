import unittest

from fastapi.testclient import TestClient

from app.core.store import store
from app.main import app


class ApiWorkflowTest(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)
        store.transcripts.clear()
        store.plans.clear()
        store.transcript_order.clear()

    def test_end_to_end_workflow(self) -> None:
        transcript_text = b"""
Term: Fall 2024
CSCI 21100 | Introduction to Computer Science | A | 4.0
MATH 20100 | Calculus I | B+ | 4.0
Term: Spring 2025
CSCI 21200 | Data Structures | A- | 4.0
MATH 39100 | Discrete Mathematics | A | 3.0
"""

        upload_response = self.client.post(
            "/transcripts/upload",
            files={"file": ("sample-transcript.pdf", transcript_text, "application/pdf")},
        )
        self.assertEqual(upload_response.status_code, 200)
        transcript_id = upload_response.json()["transcript_id"]

        parse_response = self.client.post(f"/transcripts/{transcript_id}/parse")
        self.assertEqual(parse_response.status_code, 200)
        parsed_transcript = parse_response.json()["parsed_transcript"]
        self.assertEqual(len(parsed_transcript["completed_courses"]), 4)

        review_response = self.client.put(
            f"/transcripts/{transcript_id}/review",
            json={"completed_courses": parsed_transcript["completed_courses"]},
        )
        self.assertEqual(review_response.status_code, 200)
        self.assertFalse(review_response.json()["parsed_transcript"]["review_required"])

        plan_response = self.client.post(
            "/plans/generate",
            json={
                "transcript_id": transcript_id,
                "target_career_path": "backend",
                "max_credits_per_semester": 9,
                "preferred_start_term": "Fall",
            },
        )
        self.assertEqual(plan_response.status_code, 200)
        payload = plan_response.json()
        self.assertEqual(payload["machine_readable_plan"]["program_id"], "ccny-cs")
        self.assertGreaterEqual(len(payload["machine_readable_plan"]["semesters"]), 1)
        self.assertGreaterEqual(len(payload["retrieved_context"]), 1)

    def test_plan_generation_requires_reviewed_transcript(self) -> None:
        transcript_text = b"""
Term: Fall 2024
CSCI 21100 | Introduction to Computer Science | A | 4.0
"""

        upload_response = self.client.post(
            "/transcripts/upload",
            files={"file": ("sample-transcript.pdf", transcript_text, "application/pdf")},
        )
        transcript_id = upload_response.json()["transcript_id"]

        parse_response = self.client.post(f"/transcripts/{transcript_id}/parse")
        self.assertEqual(parse_response.status_code, 200)

        plan_response = self.client.post(
            "/plans/generate",
            json={
                "transcript_id": transcript_id,
                "target_career_path": "backend",
                "max_credits_per_semester": 9,
                "preferred_start_term": "Fall",
            },
        )
        self.assertEqual(plan_response.status_code, 400)
        self.assertIn("reviewed", plan_response.json()["detail"])


if __name__ == "__main__":
    unittest.main()
