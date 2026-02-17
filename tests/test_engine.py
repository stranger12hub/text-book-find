import tempfile
from pathlib import Path
import unittest

from engine import NOT_UPLOADED_MESSAGE, TextbookMappingEngine, TextbookQuestion


class EngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = TextbookMappingEngine()
        self.tempdir = tempfile.TemporaryDirectory()
        self.pdf_path = Path(self.tempdir.name) / "math.pdf"
        self.pdf_path.write_bytes(b"%PDF-1.4\n%minimal\n")

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def test_missing_textbook_message(self) -> None:
        output = self.engine.map_question("Mathematics", "Find the derivative of x^2")
        self.assertEqual(output, NOT_UPLOADED_MESSAGE)

    def test_exact_mapping(self) -> None:
        self.engine.register_textbook("Mathematics", self.pdf_path)
        self.engine.load_questions(
            "Mathematics",
            [
                TextbookQuestion(
                    chapter_name="Differential Calculus",
                    chapter_number="6",
                    question_number="Ex 6.1 Q3",
                    page_number="214",
                    question_text="Find the derivative of x^2 + 3x + 2.",
                )
            ],
        )

        output = self.engine.map_question("Mathematics", "Find the derivative of x^2 + 3x + 2")

        self.assertIn("Chapter Name: Differential Calculus", output)
        self.assertIn("Textbook Question Number: Ex 6.1 Q3", output)

    def test_low_confidence_returns_not_found(self) -> None:
        self.engine.register_textbook("Physics", self.pdf_path)
        self.engine.load_questions(
            "Physics",
            [
                TextbookQuestion(
                    chapter_name="Electrostatics",
                    chapter_number="2",
                    question_number="Ex 2.3 Q4",
                    page_number="89",
                    question_text="State Coulomb's law.",
                )
            ],
        )

        output = self.engine.map_question("Physics", "Derive the lens maker formula")

        self.assertEqual(output, "Question Detected:\nResult: Exact textbook match not found.")


if __name__ == "__main__":
    unittest.main()
