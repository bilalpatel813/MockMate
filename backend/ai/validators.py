from typing import Annotated
import re
from pydantic import BaseModel, ConfigDict, Field, StrictStr, StringConstraints, model_validator

Item = Annotated[str, StringConstraints(strict=True, max_length=2000)]


class ResumeAnalysisResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    summary: StrictStr = Field(max_length=5000)
    skills: list[Item] = Field(max_length=100)
    education: list[Item] = Field(max_length=100)
    experience: list[Item] = Field(max_length=100)
    projects: list[Item] = Field(max_length=100)
    strengths: list[Item] = Field(max_length=100)
    missing_skills: list[Item] = Field(max_length=100)
    suggested_topics: list[Item] = Field(max_length=100)

    @model_validator(mode="after")
    def reject_null_characters(self):
        values = [self.summary]
        for name in ("skills", "education", "experience", "projects", "strengths", "missing_skills", "suggested_topics"):
            values.extend(getattr(self, name))
        if any("\x00" in value for value in values):
            raise ValueError("Null characters are not allowed")
        return self


def has_source_excerpts(result, resume_text):
    def normalize(value):
        return re.sub(r"\s+", " ", value).strip().casefold()

    source = normalize(resume_text)
    values = [result.summary] if result.summary else []
    for name in ("skills", "education", "experience", "projects", "strengths", "missing_skills"):
        values.extend(getattr(result, name))
    return all(normalize(value) and normalize(value) in source for value in values)
