import unittest

from app.services.transcript_parser import TranscriptParserService


class TranscriptParserServiceTest(unittest.TestCase):
    def setUp(self) -> None:
        self.parser = TranscriptParserService()

    def test_parse_transcript_text_extracts_courses(self) -> None:
        text = """
        Term: Fall 2024
        CSCI 21100 | Introduction to Computer Science | A | 4.0
        MATH 20100 | Calculus I | B+ | 4.0
        Term: Spring 2025
        CSCI 21200 Data Structures A- 4.0
        """

        parsed = self.parser.parse_transcript_text(text)

        self.assertEqual(len(parsed.completed_courses), 3)
        self.assertEqual(parsed.completed_courses[0].course_code, "CSCI 21100")
        self.assertEqual(parsed.completed_courses[2].term, "Spring 2025")

    def test_validate_parsed_transcript_warns_for_duplicates(self) -> None:
        text = """
        Term: Fall 2024
        CSCI 21100 | Introduction to Computer Science | A | 4.0
        CSCI 21100 | Introduction to Computer Science | A | 4.0
        """

        parsed = self.parser.parse_transcript_text(text)

        self.assertTrue(any(warning.code == "duplicate_course" for warning in parsed.validation_warnings))


if __name__ == "__main__":
    unittest.main()

