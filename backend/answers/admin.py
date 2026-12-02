from django.contrib import admin

from .models import Answer, Evaluation, EvaluationAttempt


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ("id", "question")
    search_fields = ("question__question_text",)
    raw_id_fields = ("question",)


@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ("id", "answer", "score")
    search_fields = ("answer__question__question_text",)
    raw_id_fields = ("answer",)


@admin.register(EvaluationAttempt)
class EvaluationAttemptAdmin(admin.ModelAdmin):
    list_display = ("id", "question", "started_at")
    search_fields = ("question__question_text",)
    list_filter = ("started_at",)
    raw_id_fields = ("question",)
