from .gemini_client import generate_resume_analysis
from .response_parser import InvalidAIResponse, parse_resume_analysis
from .validators import has_source_excerpts


def analyze_resume(resume_text, target_role="General Software Developer"):
    result = parse_resume_analysis(generate_resume_analysis(resume_text, target_role=target_role))
    if not has_source_excerpts(result, resume_text):
        raise InvalidAIResponse("Analysis includes unsupported candidate details")
    return result
