from django.contrib import admin

from .models import CandidateProfile


@admin.register(CandidateProfile)
class CandidateProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "experience_level", "college", "graduation_year")
    search_fields = ("user__email", "college", "education")
    list_filter = ("experience_level", "graduation_year")
    raw_id_fields = ("user",)
