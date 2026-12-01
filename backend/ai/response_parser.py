from pydantic import ValidationError

from .validators import ResumeAnalysisResult


class InvalidAIResponse(Exception):
    pass


def parse_resume_analysis(text):
    try:
        return ResumeAnalysisResult.model_validate_json(text)
    except (ValidationError, TypeError, ValueError) as exc:
        raise InvalidAIResponse("Invalid structured AI response") from exc
