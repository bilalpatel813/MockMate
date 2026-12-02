from typing import Annotated
import re
import logging

logger = logging.getLogger(__name__)
from pydantic import BaseModel, ConfigDict, Field, StrictInt, StrictStr, StringConstraints, model_validator

Item = Annotated[str, StringConstraints(strict=True, max_length=2000)]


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
            "skills", "education", "experience", "projects", "strengths",
            "missing_skills", "suggested_topics", "weaknesses", "skill_gaps",
            "project_evaluations", "ats_feedback", "recommendations", "learning_roadmap",
        ):
            values.extend(getattr(self, name))
        if any("\x00" in value for value in values):
            raise ValueError("Null characters are not allowed")
        if self.overall_score is not None and not 0 <= self.overall_score <= 100:
            raise ValueError("overall_score must be between 0 and 100")
        allowed = {"technical_skills", "projects", "experience", "education", "ats_quality"}
        if set(self.score_breakdown) - allowed:
            raise ValueError("Unknown score breakdown category")
        if any(not 0 <= score <= 100 for score in self.score_breakdown.values()):
            raise ValueError("Score breakdown values must be between 0 and 100")
        return self

def has_source_excerpts(result, resume_text):
    def normalize(value):
        return re.sub(r"\s+", " ", value).strip().casefold()

    source = normalize(resume_text)
    failed_fields = []

    for name in ("skills", "education", "experience", "projects"):
        for index, value in enumerate(getattr(result, name)):
            if normalize(value) not in source:
                failed_fields.append(f"{name}[{index}]")

    if failed_fields:
        logger.warning(
            "Resume source validation failed: %s",
            ", ".join(failed_fields),
        )
        return False

    return True
