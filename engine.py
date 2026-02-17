from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Iterable


NOT_UPLOADED_MESSAGE = "Textbook not uploaded for this subject."
NOT_FOUND_BLOCK = "Question Detected:\nResult: Exact textbook match not found."


@dataclass(frozen=True)
class TextbookQuestion:
    chapter_name: str
    chapter_number: str
    question_number: str
    page_number: str
    question_text: str


class TextbookMappingEngine:
    """Strict 12th Standard textbook question detection and mapping engine."""

    def __init__(self) -> None:
        self._subject_pdfs: dict[str, Path] = {}
        self._subject_questions: dict[str, list[TextbookQuestion]] = {}

    def register_textbook(self, subject: str, pdf_path: str | Path) -> None:
        path = Path(pdf_path)
        if not path.exists() or path.stat().st_size == 0:
            raise ValueError(NOT_UPLOADED_MESSAGE)
        if path.suffix.lower() != ".pdf":
            raise ValueError("Only PDF textbooks are supported.")
        self._subject_pdfs[subject] = path

    def load_questions(self, subject: str, questions: Iterable[TextbookQuestion]) -> None:
        """Load extracted official textbook questions for a subject.

        This method accepts questions extracted from the single official subject PDF.
        """
        self._subject_questions[subject] = list(questions)

    def map_question(self, subject: str, user_input: str) -> str:
        if not self._is_textbook_readable(subject):
            return NOT_UPLOADED_MESSAGE

        detected_questions = self._detect_text_questions(user_input)
        if not detected_questions:
            return NOT_FOUND_BLOCK

        blocks: list[str] = []
        for detected in detected_questions:
            match = self._find_best_match(subject, detected)
            if match is None:
                blocks.append(
                    "Question Detected:\n"
                    "Result: Exact textbook match not found."
                )
                continue

            blocks.append(
                "Question Detected:\n"
                f"Chapter Name: {match.chapter_name}\n"
                f"Chapter Number: {match.chapter_number}\n"
                f"Textbook Question Number: {match.question_number}\n"
                f"Page Number: {match.page_number}\n"
                f"Textbook Question (verbatim): {match.question_text}"
            )

        return "\n\n".join(blocks)

    def _is_textbook_readable(self, subject: str) -> bool:
        path = self._subject_pdfs.get(subject)
        if path is None:
            return False
        if not path.exists() or path.stat().st_size == 0:
            return False
        return path.suffix.lower() == ".pdf"

    @staticmethod
    def _detect_text_questions(user_input: str) -> list[str]:
        text = user_input.strip()
        if not text:
            return []

        numbered_chunks = re.split(r"\n\s*(?=\d+[.)]\s+|[a-zA-Z][.)]\s+)", text)
        cleaned = [chunk.strip() for chunk in numbered_chunks if chunk.strip()]

        if len(cleaned) == 1:
            return cleaned

        leading_number_pattern = re.compile(r"^(?:\d+[.)]|[a-zA-Z][.)])\s+")
        if all(leading_number_pattern.match(chunk) for chunk in cleaned):
            return [leading_number_pattern.sub("", chunk, count=1).strip() for chunk in cleaned]

        return [text]

    def _find_best_match(self, subject: str, detected_question: str) -> TextbookQuestion | None:
        source_questions = self._subject_questions.get(subject, [])
        if not source_questions:
            return None

        normalized_detected = self._normalize(detected_question)
        if not normalized_detected:
            return None

        best_match: TextbookQuestion | None = None
        best_score = 0.0
        for question in source_questions:
            normalized_source = self._normalize(question.question_text)
            score = self._similarity(normalized_detected, normalized_source)
            if score > best_score:
                best_score = score
                best_match = question

        if best_score < 0.92:
            return None
        return best_match

    @staticmethod
    def _normalize(text: str) -> str:
        text = text.lower()
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    @staticmethod
    def _similarity(source: str, candidate: str) -> float:
        if source == candidate:
            return 1.0
        source_tokens = source.split()
        candidate_tokens = candidate.split()
        if not source_tokens or not candidate_tokens:
            return 0.0

        source_set = set(source_tokens)
        candidate_set = set(candidate_tokens)
        overlap = len(source_set & candidate_set)
        union = len(source_set | candidate_set)
        jaccard = overlap / union if union else 0.0

        in_order_hits = sum(1 for token in source_tokens if token in candidate_set)
        order_ratio = in_order_hits / max(len(source_tokens), 1)

        return (0.7 * jaccard) + (0.3 * order_ratio)
