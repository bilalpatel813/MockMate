
import logging

from .gemini_client import generate_resume_analysis
from .response_parser import InvalidAIResponse, parse_resume_analysis
from .validators import has_source_excerpts

logger = logging.getLogger(__name__)


def analyze_resume(
    resume_text,
    target_role="General Software Developer",
):
    raw = generate_resume_analysis(
        resume_text,
        target_role=target_role,
    )

    try:
        result = parse_resume_analysis(raw)
    except InvalidAIResponse:
        logger.exception("Resume AI response failed validation")
        raise

    if not has_source_excerpts(result, resume_text):
        logger.error(
            "Resume AI response contains unsupported extracted facts"
        )
        raise InvalidAIResponse(
            "Analysis includes unsupported candidate details"
        )

    return result
