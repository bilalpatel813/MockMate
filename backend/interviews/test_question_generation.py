import json
from copy import deepcopy
from unittest.mock import patch

from django.test import SimpleTestCase

from ai.prompts.question_generation import SYSTEM_PROMPT
from ai.question_generator import GeneratedQuestions, generate_questions
from ai.response_parser import InvalidAIResponse


def question(mode="MCQ", text="What is Python?"):
    return {
        "question_text": text,
        "question_type": mode,
        "options": [{"id": "A", "text": "A language"}, {"id": "B", "text": "A database"}] if mode == "MCQ" else [],
        "correct_answer": "A" if mode == "MCQ" else "",
        "expected_concepts": ["Python"],
        "evaluation_criteria": ["Explain accurately"],
        "max_score": 10,
    }


class QuestionGenerationTests(SimpleTestCase):
    def generate(self, questions, count=1, mode="MCQ"):
        with patch("ai.question_generator.generate_structured_json", return_value=json.dumps({"questions": questions})):
            return generate_questions({"configuration": {}}, count, mode)

    def test_valid_modes_and_provider_contract(self):
        context = {"configuration": {"role": "Python Developer"}}
        for mode in ("MCQ", "TEXT"):
            for count in (5, 10, 15):
                with self.subTest(mode=mode, count=count):
                    items = [question(mode, f"Question {i}") for i in range(count)]
                    with patch("ai.question_generator.generate_structured_json", return_value=json.dumps({"questions": items})) as provider:
                        result = generate_questions(context, count, mode)
                    provider.assert_called_once_with(context, SYSTEM_PROMPT, GeneratedQuestions)
                    self.assertEqual([item.model_dump() for item in result], items)

    def test_exact_count_mode_and_normalized_duplicates(self):
        cases = [
            ([question()], 2, "MCQ"),
            ([question(), question(text="Other")], 1, "MCQ"),
            ([question("TEXT")], 1, "MCQ"),
            ([question(), question("TEXT", "Other")], 2, "MCQ"),
            ([question(text="  Explain   Python "), question(text="explain python")], 2, "MCQ"),
            ([question("TEXT", "Explain\tPython"), question("TEXT", "EXPLAIN Python")], 2, "TEXT"),
            ([], 0, "MCQ"),
            ([question(text=f"Question {i}") for i in range(16)], 16, "MCQ"),
        ]
        for items, count, mode in cases:
            with self.subTest(count=count, mode=mode, questions=len(items)):
                with self.assertRaises(InvalidAIResponse):
                    self.generate(items, count, mode)

    def test_invalid_mcq_options_and_answer(self):
        base = question()
        cases = [
            {"options": []},
            {"options": [{"id": "A", "text": "Only"}]},
            {"options": [{"id": "A", "text": "First"}, {"id": "A", "text": "Second"}]},
            {"options": [{"id": "A", "text": " Same "}, {"id": "B", "text": "same"}]},
            {"options": [{"id": "a", "text": "First"}, {"id": "B", "text": "Second"}]},
            {"options": [{"id": "AA", "text": "First"}, {"id": "B", "text": "Second"}]},
            {"options": [{"id": "A", "text": " "}, {"id": "B", "text": "Second"}]},
            {"options": [{"id": chr(65 + i), "text": str(i)} for i in range(7)]},
            {"correct_answer": "C"},
            {"correct_answer": ""},
            {"correct_answer": "AB"},
        ]
        for change in cases:
            with self.subTest(change=change):
                with self.assertRaises(InvalidAIResponse):
                    self.generate([{**base, **change}])

    def test_invalid_text_question_fields(self):
        base = question("TEXT")
        for change in ({"options": [{"id": "A", "text": "No"}]}, {"correct_answer": "A"},
                       {"evaluation_criteria": []}, {"evaluation_criteria": [" "]}):
            with self.subTest(change=change):
                with self.assertRaises(InvalidAIResponse):
                    self.generate([{**base, **change}], mode="TEXT")

    def test_schema_boundaries_leaks_and_strict_types(self):
        base = question()
        cases = [
            {"question_text": " "}, {"question_text": "x" * 2001},
            {"question_text": "Correct answer: A"}, {"question_text": "The answer key is A"},
            {"options": [{"id": "A", "text": "Correct option = A"}, {"id": "B", "text": "No"}]},
            {"expected_concepts": ["bad\x00value"]}, {"evaluation_criteria": ["bad\x00value"]},
            {"options": [{"id": "A", "text": "bad\x00value"}, {"id": "B", "text": "No"}]},
            {"max_score": 0}, {"max_score": 101}, {"max_score": True}, {"max_score": "10"},
            {"expected_concepts": ["x"] * 31}, {"evaluation_criteria": ["x"] * 31},
            {"question_type": "mcq"}, {"unexpected": "value"},
        ]
        for change in cases:
            with self.subTest(change=change):
                with self.assertRaises(InvalidAIResponse):
                    self.generate([{**base, **change}])
        missing = deepcopy(base)
        del missing["max_score"]
        with self.assertRaises(InvalidAIResponse):
            self.generate([missing])

    def test_invalid_payloads_are_wrapped_and_provider_errors_propagate(self):
        for raw in ("not json", "null", '{"questions": "wrong"}', '{"questions": [], "extra": 1}', None):
            with self.subTest(raw=raw), patch("ai.question_generator.generate_structured_json", return_value=raw):
                with self.assertRaises(InvalidAIResponse):
                    generate_questions({}, 1, "MCQ")
        with patch("ai.question_generator.generate_structured_json", side_effect=TimeoutError("provider timeout")):
            with self.assertRaises(TimeoutError):
                generate_questions({}, 1, "MCQ")
