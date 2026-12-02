import json

from django.conf import settings
from google import genai
from google.genai import types

from .prompts.resume_analysis import SYSTEM_PROMPT
from .validators import ResumeAnalysisResult

# Keep this schema deliberately shallow. Detailed validation is done by Pydantic
# after the provider response; this avoids Gemini's complex-schema state explosion.
RESUME_GEMINI_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "skills": {"type": "array", "items": {"type": "string"}},
        "education": {"type": "array", "items": {"type": "string"}},
        "experience": {"type": "array", "items": {"type": "string"}},
        "projects": {"type": "array", "items": {"type": "string"}},
        "strengths": {"type": "array", "items": {"type": "string"}},
        "missing_skills": {"type": "array", "items": {"type": "string"}},
        "suggested_topics": {"type": "array", "items": {"type": "string"}},
        "overall_score": {"type": "integer"},
        "score_breakdown": {
            "type": "object",
            "properties": {
                "technical_skills": {"type": "integer"},
                "projects": {"type": "integer"},
                "experience": {"type": "integer"},
                "education": {"type": "integer"},
                "ats_quality": {"type": "integer"},
            },
        },
        "weaknesses": {"type": "array", "items": {"type": "string"}},
        "skill_gaps": {"type": "array", "items": {"type": "string"}},
        "project_evaluations": {"type": "array", "items": {"type": "string"}},
        "ats_feedback": {"type": "array", "items": {"type": "string"}},
        "recommendations": {"type": "array", "items": {"type": "string"}},
        "learning_roadmap": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "summary", "skills", "education", "experience", "projects", "strengths",
        "missing_skills", "suggested_topics", "overall_score", "score_breakdown",
        "weaknesses", "skill_gaps", "project_evaluations", "ats_feedback",
        "recommendations", "learning_roadmap",
    ],
}


class GeminiNotConfigured(Exception):
    pass


def generate_resume_analysis(resume_text, target_role="General Software Developer"):
    payload = {"resume_text": resume_text, "target_role": target_role}
    return generate_structured_json(
        payload,
        SYSTEM_PROMPT,
        ResumeAnalysisResult,
        response_json_schema=RESUME_GEMINI_SCHEMA,
    )


def generate_structured_json(payload, system_prompt, schema, response_json_schema=None):
    if not settings.GEMINI_API_KEY:
        raise GeminiNotConfigured("Gemini API key is not configured")

    json_schema = response_json_schema if response_json_schema is not None else schema.model_json_schema()
    with genai.Client(
        api_key=settings.GEMINI_API_KEY,
        http_options=types.HttpOptions(timeout=settings.GEMINI_TIMEOUT_SECONDS * 1000),
    ) as client:
        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=json.dumps(payload, ensure_ascii=False),
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                response_json_schema=json_schema,
            ),
        )

    if not response.text:
        raise ValueError("Gemini returned an empty response")
    return response.text
