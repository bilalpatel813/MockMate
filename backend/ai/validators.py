

import logging
import re
import unicodedata
from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    StrictStr,
    StringConstraints,
    model_validator,
)

logger = logging.getLogger(__name__)

Item = Annotated[
    str,
    StringConstraints(strict=True, max_length=2000),
]


class ResumeAnalysisResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    summary: StrictStr = Field(default="", max_length=5000)

    skills: list[Item] = Field(default_factory=list, max_length=100)
    education: list[Item] = Field(default_factory=list, max_length=100)
    experience: list[Item] = Field(default_factory=list, max_length=100)
    projects: list[Item] = Field(default_factory=list, max_length=100)
    strengths: list[Item] = Field(default_factory=list, max_length=100)
    missing_skills: list[Item] = Field(default_factory=list, max_length=100)
    suggested_topics: list[Item] = Field(default_factory=list, max_length=100)

    overall_score: StrictInt | None = None
    score_breakdown: dict[str, StrictInt] = Field(default_factory=dict)

    weaknesses: list[Item] = Field(default_factory=list, max_length=30)
    skill_gaps: list[Item] = Field(default_factory=list, max_length=40)
    project_evaluations: list[Item] = Field(default_factory=list, max_length=30)
    ats_feedback: list[Item] = Field(default_factory=list, max_length=30)
    recommendations: list[Item] = Field(default_factory=list, max_length=30)
    learning_roadmap: list[Item] = Field(default_factory=list, max_length=30)

    @model_validator(mode="after")
    def validate_values(self):
        values = [self.summary]

        for name in (
            "skills",
            "education",
            "experience",
            "projects",
            "strengths",
            "missing_skills",
            "suggested_topics",
            "weaknesses",
            "skill_gaps",
            "project_evaluations",
            "ats_feedback",
            "recommendations",
            "learning_roadmap",
        ):
            values.extend(getattr(self, name))

        if any("\x00" in value for value in values):
            raise ValueError("Null characters are not allowed")

        if self.overall_score is not None:
            if not 0 <= self.overall_score <= 100:
                raise ValueError("overall_score must be between 0 and 100")

        allowed = {
            "technical_skills",
            "projects",
            "experience",
            "education",
            "ats_quality",
        }

        if set(self.score_breakdown) - allowed:
            raise ValueError("Unknown score breakdown category")

        if any(
            not 0 <= score <= 100
            for score in self.score_breakdown.values()
        ):
            raise ValueError(
                "Score breakdown values must be between 0 and 100"
            )

        return self


def normalize_text(value: str) -> str:
    """Normalize Unicode, punctuation and whitespace."""

    value = unicodedata.normalize("NFKC", value)
    value = value.casefold()

    return re.sub(r"[^a-z0-9]+", " ", value).strip()


def source_match(value: str, source: str) -> bool:
    """
    Check whether an extracted fact is supported by resume text.

    Exact normalized matches are preferred.
    For longer descriptions, allow minor wording differences
    while requiring most meaningful words to exist in the source.
    """

    normalized_value = normalize_text(value)
    normalized_source = normalize_text(source)

    if not normalized_value:
        return False

    if normalized_value in normalized_source:
        return True

    value_words = normalized_value.split()

    # Short facts must match exactly.
    if len(value_words) < 4:
        return False

    source_words = set(normalized_source.split())

    meaningful_words = {
        word
        for word in value_words
        if len(word) > 2
    }

    if len(meaningful_words) < 3:
        return False

    matched_words = meaningful_words.intersection(source_words)

    coverage = len(matched_words) / len(meaningful_words)

    # Require at least 85% of meaningful words to be present.
    return coverage >= 0.85


def has_source_excerpts(result, resume_text):
    """
    Validate extracted resume facts.

    AI-generated assessments such as strengths, weaknesses,
    recommendations and summaries are not required to be
    exact excerpts from the PDF.
    """

    for name in (
        "skills",
        "education",
        "experience",
        "projects",
    ):
        for index, value in enumerate(getattr(result, name)):
            if not source_match(value, resume_text):
                logger.warning(
                    "Resume source validation failed: %s[%s]",
                    name,
                    index,
                )
                return False

    return True
