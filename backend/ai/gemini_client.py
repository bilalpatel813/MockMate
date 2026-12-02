
import json

from django.conf import settings
from google import genai
from google.genai import types

from .prompts.resume_analysis import SYSTEM_PROMPT
from .validators import ResumeAnalysisResult


# Lightweight schema for Gemini structured output.
# Detailed validation remains handled by Pydantic.
RESUME_GEMINI_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "skills": {
            "type": "array",
            "items": {"type": "string"},
        },
        "education": {
            "type": "array",
            "items": {"type": "string"},
        },
        "experience": {
            "type": "array",
            "items": {"type": "string"},
        },
        "projects": {
            "type": "array",
            "items": {"type": "string"},
        },
        "strengths": {
            "type": "array",
            "items": {"type": "string"},
        },
        "missing_skills": {
            "type": "array",
            "items": {"type": "string"},
        },
        "suggested_topics": {
            "type": "array",
            "items": {"type": "string"},
        },
    },
    "required": [
        "summary",
        "skills",
        "education",
        "experience",
        "projects",
        "strengths",
        "missing_skills",
        "suggested_topics",
    ],
}


class GeminiNotConfigured(Exception):
    pass


def generate_resume_analysis(resume_text):
    return generate_structured_json(
        {"resume_text": resume_text},
        SYSTEM_PROMPT,
        ResumeAnalysisResult,
        response_json_schema=RESUME_GEMINI_SCHEMA,
    )


def generate_structured_json(
    payload,
    system_prompt,
    schema,
    response_json_schema=None,
):
    if not settings.GEMINI_API_KEY:
        raise GeminiNotConfigured(
            "Gemini API key is not configured"
        )

    json_schema = (
        response_json_schema
        if response_json_schema is not None
        else schema.model_json_schema()
    )

    with genai.Client(
        api_key=settings.GEMINI_API_KEY,
        http_options=types.HttpOptions(
            timeout=settings.GEMINI_TIMEOUT_SECONDS * 1000
        ),
    ) as client:

        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=json.dumps(
                payload,
                ensure_ascii=False,
            ),
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                response_json_schema=json_schema,
            ),
        )

    if not response.text:
        raise ValueError(
            "Gemini returned an empty response"
        )

    return response.text
