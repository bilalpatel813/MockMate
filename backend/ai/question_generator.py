import re
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError, model_validator

from .gemini_client import generate_structured_json
from .prompts.question_generation import SYSTEM_PROMPT
from .response_parser import InvalidAIResponse

GEMINI_QUESTION_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "questions": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "question_text": {"type": "STRING"},
                    "question_type": {"type": "STRING"},
                    "options": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "id": {"type": "STRING"},
                                "text": {"type": "STRING"}
                            },
                            "required": ["id", "text"]
                        }
                    },
                    "correct_answer": {"type": "STRING"},
                    "expected_concepts": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"}
                    },
                    "evaluation_criteria": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"}
                    },
                    "max_score": {"type": "INTEGER"}
                },
                "required": [
                    "question_text",
                    "question_type",
                    "options",
                    "correct_answer",
                    "expected_concepts",
                    "evaluation_criteria",
                    "max_score"
                ]
            }
        }
    },
    "required": ["questions"]
}

Text = Annotated[str, StringConstraints(strict=True, strip_whitespace=True, min_length=1, max_length=2000)]
OptionId = Annotated[str, StringConstraints(strict=True, pattern=r"^[A-Z]$", min_length=1, max_length=1)]


class GeneratedOption(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: OptionId
    text: Text


class GeneratedQuestion(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question_text: Text
    question_type: Literal["MCQ", "TEXT"]
    options: list[GeneratedOption] = Field(max_length=6)
    correct_answer: Annotated[str, StringConstraints(strict=True, max_length=1)]
    expected_concepts: list[Text] = Field(max_length=30)
    evaluation_criteria: list[Text] = Field(max_length=30)
    max_score: int = Field(strict=True, ge=1, le=100)

    @model_validator(mode="after")
    def validate_question(self):
        strings = [self.question_text, self.correct_answer, *self.expected_concepts, *self.evaluation_criteria]
        strings.extend(option.text for option in self.options)
        if any("\x00" in value for value in strings):
            raise ValueError("Null characters are not allowed")
        if self.question_type == "MCQ":
            ids = [option.id for option in self.options]
            labels = [option.text.casefold() for option in self.options]
            if len(ids) < 2 or len(ids) != len(set(ids)) or len(labels) != len(set(labels)) or self.correct_answer not in ids:
                raise ValueError("MCQ options and answer are invalid")
        elif self.options or self.correct_answer or not self.evaluation_criteria:
            raise ValueError("Text questions require criteria and no options or answer key")
        if any(re.search(r"\b(?:correct(?:\s+(?:answer|option))?|answer key)\s*(?:[:=]|is\b)", value, re.IGNORECASE)
               for value in [self.question_text, *[option.text for option in self.options]]):
            raise ValueError("Question content discloses an answer key")
        return self


class GeneratedQuestions(BaseModel):
    model_config = ConfigDict(extra="forbid")
    questions: list[GeneratedQuestion] = Field(min_length=1, max_length=15)


def generate_questions(context, count, mode):
    try:
        raw = generate_structured_json(
            context,
            SYSTEM_PROMPT,
            GeneratedQuestions,
            response_json_schema=GEMINI_QUESTION_SCHEMA
        )
        result = GeneratedQuestions.model_validate_json(raw)
        if len(result.questions) != count or any(q.question_type != mode for q in result.questions):
            raise ValueError("Question count or type does not match configuration")
        normalized = [re.sub(r"\s+", " ", q.question_text).casefold() for q in result.questions]
        if len(set(normalized)) != count:
            raise ValueError("Questions must be distinct")
        return result.questions
    except (ValidationError, TypeError, ValueError) as exc:
        raise InvalidAIResponse("Invalid generated questions") from exc
