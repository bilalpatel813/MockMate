from django.contrib import admin

from .models import Interview, InterviewReport


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "role",
        "experience_level",
        "interview_mode",
        "status",
        "generation_status",
    )
    search_fields = ("user__email", "id", "role")
    list_filter = (
        "role",
        "experience_level",
        "interview_mode",
        "status",
        "generation_status",
    )
    raw_id_fields = ("user", "resume")


@admin.register(InterviewReport)
class InterviewReportAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "interview",
        "overall_score",
        "performance_level",
        "created_at",
    )
    search_fields = ("interview__user__email",)
    list_filter = ("performance_level", "created_at")
    raw_id_fields = ("interview",)
