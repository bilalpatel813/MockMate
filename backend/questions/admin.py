from django.contrib import admin

from .models import Question


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("order", "short_text", "question_type", "max_score", "interview")
    list_filter = ("question_type",)
    search_fields = ("question_text", "interview__id")
    ordering = ("interview", "order")
    raw_id_fields = ("interview",)
    readonly_fields = ("id",)

    @admin.display(description="Question")
    def short_text(self, obj):
        return obj.question_text[:80]
