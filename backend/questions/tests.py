from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase

from answers.models import Answer
from interviews.models import Interview
from questions.models import Question
from questions.serializers import CandidateQuestionSerializer
from questions.services import get_current_question

OPTIONS = [{"id": "A", "text": "One"}, {"id": "B", "text": "Two"}]


class QuestionTestBase(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("candidate@example.com", "password")
        self.interview = Interview.objects.create(
            user=self.user, role="Python Developer", experience_level="FRESHER", interview_mode="MCQ",
            category="TECHNICAL", difficulty="BEGINNER", total_questions=5,
        )

    def make(self, order, **extra):
        data = {"interview": self.interview, "order": order, "question_text": f"Question {order}",
                "question_type": "MCQ", "options": OPTIONS, "correct_answer": "A"}
        data.update(extra)
        return Question.objects.create(**data)


class QuestionModelTests(QuestionTestBase):
    def test_uuid_primary_key_defaults_and_ordering(self):
        second, first = self.make(2), self.make(1)
        self.assertEqual(first.pk.version, 4)
        self.assertEqual(first.max_score, 10)
        self.assertEqual(list(self.interview.questions.all()), [first, second])

    def test_order_is_unique_per_interview(self):
        self.make(1)
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.make(1)

    def test_order_must_be_positive(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.make(0)

    def test_max_score_range(self):
        for index, value in enumerate((0, 101), start=1):
            with self.subTest(max_score=value), self.assertRaises(IntegrityError), transaction.atomic():
                self.make(index, max_score=value)
        self.make(3, max_score=100)

    def test_same_order_allowed_in_different_interviews(self):
        other = Interview.objects.create(
            user=self.user, role="Python Developer", experience_level="FRESHER", interview_mode="MCQ",
            category="TECHNICAL", difficulty="BEGINNER", total_questions=5,
        )
        self.make(1)
        Question.objects.create(interview=other, order=1, question_text="Q", question_type="MCQ")

    def test_deleting_interview_deletes_questions(self):
        self.make(1)
        self.interview.delete()
        self.assertFalse(Question.objects.exists())


class CandidateQuestionSerializerTests(QuestionTestBase):
    def test_answer_key_and_evaluation_metadata_are_not_exposed(self):
        question = self.make(1, expected_concepts=["secret concept"], evaluation_criteria=["secret criterion"])
        data = CandidateQuestionSerializer(question).data
        self.assertEqual(set(data), {"id", "question_text", "question_type", "options", "max_score", "order"})
        self.assertEqual(data["id"], str(question.pk))
        self.assertEqual([dict(option) for option in data["options"]], OPTIONS)
        self.assertNotIn("secret", str(dict(data)))

    def test_text_question_has_empty_options(self):
        question = self.make(1, question_type="TEXT", options=[], correct_answer="")
        data = CandidateQuestionSerializer(question).data
        self.assertEqual(data["question_type"], "TEXT")
        self.assertEqual(data["options"], [])


class CurrentQuestionServiceTests(QuestionTestBase):
    def test_returns_first_unanswered_by_order_then_none(self):
        questions = [self.make(order) for order in (1, 2, 3)]
        self.assertEqual(get_current_question(self.interview), questions[0])
        Answer.objects.create(question=questions[0], text="A")
        self.assertEqual(get_current_question(self.interview), questions[1])
        for question in questions[1:]:
            Answer.objects.create(question=question, text="A")
        self.assertIsNone(get_current_question(self.interview))

    def test_is_scoped_to_interview(self):
        self.assertIsNone(get_current_question(self.interview))
