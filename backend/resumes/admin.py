from django.contrib import admin

from .models import Resume, ResumeAnalysis


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "processing_status", "uploaded_at")
    search_fields = ("user__email", "id")
    list_filter = ("processing_status", "uploaded_at")
    readonly_fields = (
        "id",
        "uploaded_at",
        "processing_started_at",
        "processing_attempt",
    )
    raw_id_fields = ("user",)


@admin.register(ResumeAnalysis)
class ResumeAnalysisAdmin(admin.ModelAdmin):
    list_display = ("id", "resume", "analysis_status", "error_code")
    search_fields = ("resume__user__email", "id")
    list_filter = ("analysis_status", "error_code")
    readonly_fields = ("id", "source_hash")
    raw_id_fields = ("resume",)
