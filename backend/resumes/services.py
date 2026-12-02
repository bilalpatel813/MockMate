import hashlib
import logging
import uuid
from datetime import timedelta
from pathlib import Path

import httpx
import pymupdf
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from google.genai.errors import APIError
from rest_framework import serializers

from ai.gemini_client import GeminiNotConfigured
from ai.response_parser import InvalidAIResponse
from ai.resume_analyzer import analyze_resume
from common.constants import DEFAULT_MAX_UPLOAD_BYTES
from .models import ProcessingStatus, Resume, ResumeAnalysis

logger = logging.getLogger(__name__)
MAX_PAGES = 100
MAX_TEXT_CHARS = 100_000


def extract_pdf(file):
    if Path(file.name).suffix.lower() != ".pdf" or (file.content_type or "").lower() != "application/pdf":
        raise serializers.ValidationError("Upload a PDF with application/pdf content type and a .pdf extension.")
    if file.size > DEFAULT_MAX_UPLOAD_BYTES:
        raise serializers.ValidationError("File exceeds the maximum size of 5 MiB.")
    raw = file.read(DEFAULT_MAX_UPLOAD_BYTES + 1)
    file.seek(0)
    if len(raw) > DEFAULT_MAX_UPLOAD_BYTES:
        raise serializers.ValidationError("File exceeds the maximum size of 5 MiB.")
    if not raw.startswith(b"%PDF-"):
        raise serializers.ValidationError("File is not a valid PDF.")
    try:
        with pymupdf.open(stream=raw, filetype="pdf") as doc:
            if not doc.is_pdf or doc.needs_pass or doc.is_encrypted or not 0 < doc.page_count <= MAX_PAGES:
                raise serializers.ValidationError("PDF must be readable, unencrypted, and at most 100 pages.")
            parts = []
            size = 0
            for page in doc:
                page_text = page.get_text("text").replace("\x00", "")
                size += len(page_text) + bool(parts)
                if size > MAX_TEXT_CHARS:
                    raise serializers.ValidationError("Extracted PDF text exceeds 100,000 characters.")
                parts.append(page_text)
    except serializers.ValidationError:
        raise
    except (pymupdf.FileDataError, pymupdf.EmptyFileError, RuntimeError, ValueError, OSError) as exc:
        raise serializers.ValidationError("PDF is invalid or unreadable.") from exc
    extracted = "\n".join(parts).strip()
    if not extracted:
        raise serializers.ValidationError("PDF does not contain extractable text.")
    return extracted


def create_resume(user, file, extracted_text, target_role="General Software Developer"):
    resume = Resume(user=user, file=file, extracted_text=extracted_text)
    try:
        with transaction.atomic():
            resume.save()
            ResumeAnalysis.objects.create(resume=resume, target_role=target_role)
    except Exception:
        if resume.file and resume.file.name and getattr(resume.file, "_committed", False):
            resume.file.storage.delete(resume.file.name)
        raise
    return resume


def _source_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _as_gap_items(values):
    return [{"skill": value, "status": "not_found"} for value in values]


def _as_project_items(values):
    return [{"name": f"Project {index + 1}", "assessment": value} for index, value in enumerate(values)]


def _as_roadmap_items(values):
    return [{"title": value} for value in values]


def process_resume(resume_id, user):
    with transaction.atomic():
        resume = Resume.objects.select_for_update().get(pk=resume_id, user=user)
        analysis, _ = ResumeAnalysis.objects.get_or_create(resume=resume)
        source_hash = _source_hash(resume.extracted_text)
        if analysis.analysis_status == ProcessingStatus.COMPLETED and analysis.source_hash == source_hash:
            return resume
        stale_after = timedelta(seconds=max(settings.GEMINI_TIMEOUT_SECONDS * 2 + 30, 120))
        if (
            resume.processing_status == ProcessingStatus.PROCESSING
            and resume.processing_started_at
            and resume.processing_started_at > timezone.now() - stale_after
        ):
            return resume
        attempt = uuid.uuid4()
        resume.processing_status = ProcessingStatus.PROCESSING
        resume.processing_started_at = timezone.now()
        resume.processing_attempt = attempt
        resume.save(update_fields=["processing_status", "processing_started_at", "processing_attempt"])
        analysis.analysis_status = ProcessingStatus.PROCESSING
        analysis.error_code = ""
        analysis.source_hash = ""
        analysis.summary = ""
        for name in (
            "skills", "education", "experience", "projects", "strengths",
            "missing_skills", "suggested_topics", "weaknesses", "skill_gaps",
            "project_evaluations", "ats_feedback", "recommendations", "learning_roadmap",
        ):
            setattr(analysis, name, [])
        analysis.overall_score = None
        analysis.score_breakdown = {}
        analysis.save()
        text = resume.extracted_text
        target_role = analysis.target_role or "General Software Developer"

    try:
        result = analyze_resume(text, target_role=target_role)
        error = ""
    except GeminiNotConfigured:
        result, error = None, "not_configured"
    except InvalidAIResponse:
        result, error = None, "invalid_response"
    except (TimeoutError, httpx.TimeoutException):
        result, error = None, "timeout"
    except APIError as exc:
        logger.error("Gemini API failure: code=%s, error=%s", exc.code, str(exc)[:1500])
        result = None
        error = (
            "quota_exceeded" if exc.code == 429
            else "timeout" if exc.code in (408, 504)
            else "provider_error"
        )
    except Exception as exc:
        logger.warning("Resume analysis failed: %s", type(exc).__name__)
        result, error = None, "provider_error"

    with transaction.atomic():
        resume = Resume.objects.select_for_update().get(pk=resume_id, user=user)
        if resume.processing_attempt != attempt:
            return resume
        analysis = ResumeAnalysis.objects.get(resume=resume)
        if _source_hash(resume.extracted_text) != source_hash:
            resume.processing_status = analysis.analysis_status = ProcessingStatus.PENDING
        elif error:
            resume.processing_status = analysis.analysis_status = ProcessingStatus.FAILED
            analysis.error_code = error
        else:
            values = result.model_dump()
            for name in (
                "summary", "skills", "education", "experience", "projects", "strengths",
                "missing_skills", "suggested_topics", "overall_score", "score_breakdown",
                "weaknesses", "ats_feedback", "recommendations",
            ):
                setattr(analysis, name, values[name])
            analysis.skill_gaps = _as_gap_items(values["skill_gaps"])
            analysis.project_evaluations = _as_project_items(values["project_evaluations"])
            analysis.learning_roadmap = _as_roadmap_items(values["learning_roadmap"])
            resume.processing_status = analysis.analysis_status = ProcessingStatus.COMPLETED
            analysis.source_hash = source_hash
        resume.processing_attempt = None
        resume.processing_started_at = None
        analysis.save()
        resume.save(update_fields=["processing_status", "processing_attempt", "processing_started_at"])
    return resume
