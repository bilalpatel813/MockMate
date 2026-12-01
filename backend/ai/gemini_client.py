import json

from django.conf import settings
from google import genai
from google.genai import types

from .prompts.resume_analysis import SYSTEM_PROMPT
from .validators import ResumeAnalysisResult


class GeminiNotConfigured(Exception):
    pass


def generate_resume_analysis(resume_text):
    return generate_structured_json({"resume_text": resume_text}, SYSTEM_PROMPT, ResumeAnalysisResult)


def generate_structured_json(payload, system_prompt, schema):
    if not settings.GEMINI_API_KEY:
        raise GeminiNotConfigured("Gemini API key is not configured")
    with genai.Client(api_key=settings.GEMINI_API_KEY, http_options=types.HttpOptions(timeout=settings.GEMINI_TIMEOUT_SECONDS * 1000)) as client:
        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=json.dumps(payload, ensure_ascii=False),
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                response_json_schema=schema.model_json_schema(),
            ),
        )
    return response.text
