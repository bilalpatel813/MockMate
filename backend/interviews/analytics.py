from decimal import Decimal, InvalidOperation

from django.db.models import F
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from common.responses import success_response
from .models import Difficulty, Interview, InterviewMode, InterviewStatus, Role


class HistoryFilterSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=Role.choices, required=False)
    mode = serializers.ChoiceField(choices=InterviewMode.choices, required=False)
    difficulty = serializers.ChoiceField(choices=Difficulty.choices, required=False)
    status = serializers.ChoiceField(choices=InterviewStatus.choices, required=False)
    date = serializers.DateField(required=False, input_formats=["%Y-%m-%d"], help_text="Exact completed_at date in the configured time zone (YYYY-MM-DD).")
    page = serializers.IntegerField(min_value=1, max_value=2147483647, default=1)
    page_size = serializers.IntegerField(min_value=1, max_value=100, default=20)

    def validate_date(self, value):
        raw = self.initial_data.get("date")
        if raw != value.isoformat():
            raise serializers.ValidationError("Use the YYYY-MM-DD format.")
        return value

    def validate(self, attrs):
        unknown = set(self.initial_data) - set(self.fields)
        errors = {key: ["Unknown filter."] for key in unknown}
        if hasattr(self.initial_data, "getlist"):
            errors.update({key: ["Provide only one value."] for key in self.initial_data if len(self.initial_data.getlist(key)) != 1})
        if errors:
            raise serializers.ValidationError(errors)
        return attrs


class HistoryInterviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interview
        fields = ("id", "role", "custom_role", "interview_mode", "category", "difficulty", "status", "started_at", "completed_at")
        read_only_fields = fields


class ScoreInterviewSerializer(HistoryInterviewSerializer):
    percentage = serializers.FloatField(allow_null=True, read_only=True)

    class Meta(HistoryInterviewSerializer.Meta):
        fields = HistoryInterviewSerializer.Meta.fields + ("percentage",)
        read_only_fields = fields


class CategoryPerformanceSerializer(serializers.Serializer):
    category = serializers.CharField()
    score = serializers.FloatField()
    maximum_score = serializers.FloatField()
    percentage = serializers.FloatField()


class DashboardSerializer(serializers.Serializer):
    total_completed_interviews = serializers.IntegerField()
    average_score = serializers.FloatField(allow_null=True)
    highest_score = serializers.FloatField(allow_null=True)
    latest_score = serializers.FloatField(allow_null=True)
    category_performance = CategoryPerformanceSerializer(many=True)
    score_progression = ScoreInterviewSerializer(many=True)
    recent_interviews = ScoreInterviewSerializer(many=True)


class HistorySerializer(serializers.Serializer):
    interviews = HistoryInterviewSerializer(many=True)
    page = serializers.IntegerField()
    page_size = serializers.IntegerField()
    total = serializers.IntegerField()
    total_pages = serializers.IntegerField()


DashboardResponse = inline_serializer(name="DashboardResponse", fields={"data": DashboardSerializer()})
HistoryResponse = inline_serializer(name="InterviewHistoryResponse", fields={"data": HistorySerializer()})
ErrorResponse = inline_serializer(name="AnalyticsErrorResponse", fields={"error": inline_serializer(
    name="AnalyticsError", fields={"code": serializers.CharField(), "details": serializers.JSONField()})})


def _numbers(score, maximum):
    try:
        score, maximum = Decimal(str(score)), Decimal(str(maximum))
        if not score.is_finite() or not maximum.is_finite() or maximum <= 0:
            return None
        return score, maximum
    except (InvalidOperation, TypeError, ValueError):
        return None


def _percentage(numbers):
    return float(round(numbers[0] * 100 / numbers[1], 2)) if numbers else None


class DashboardView(APIView):
    """Summarize owned COMPLETED interviews with reports, using completed_at.

    Percent scores are score / maximum_score * 100, rounded to two decimals.
    Average and best use valid individual percentages; latest is the newest
    interview's percentage (possibly null). Category percentages use summed
    scores / summed maximums for the matching interview.category JSON entry.
    Missing or invalid scores and nonpositive maxima yield null or are omitted
    from aggregates. Progression is oldest first; recent is newest first,
    limited to five. Both put null completed_at last and break ties by pk.
    If an interview has multiple reports, the newest by created_at then pk wins.
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: DashboardResponse, 401: ErrorResponse})
    def get(self, request):
        # The report model is provided separately and need not exist at import time.
        from .models import InterviewReport

        reports = InterviewReport.objects.filter(
            interview__user=request.user, interview__status=InterviewStatus.COMPLETED,
        ).select_related("interview").order_by("-created_at", "-pk")
        by_interview = {}
        for report in reports:
            by_interview.setdefault(report.interview_id, report)

        interviews = Interview.objects.filter(pk__in=by_interview, user=request.user).order_by(
            F("completed_at").desc(nulls_last=True), "-pk"
        )
        recent_order = []
        scores = []
        categories = {}
        for interview in interviews:
            report = by_interview[interview.pk]
            numbers = _numbers(report.overall_score, report.maximum_score)
            percentage = _percentage(numbers)
            interview.percentage = percentage
            recent_order.append(interview)
            if numbers:
                scores.append(numbers[0] * 100 / numbers[1])
            entry = report.category_scores.get(interview.category) if isinstance(report.category_scores, dict) else None
            category_numbers = _numbers(entry.get("score"), entry.get("maximum_score")) if isinstance(entry, dict) else None
            if category_numbers:
                total_score, total_maximum = categories.get(interview.category, (Decimal(0), Decimal(0)))
                categories[interview.category] = (total_score + category_numbers[0], total_maximum + category_numbers[1])

        # Reverse dated entries while keeping undated interviews last.
        dated = [item for item in recent_order if item.completed_at is not None]
        undated = [item for item in recent_order if item.completed_at is None]
        progression = list(reversed(dated)) + list(reversed(undated))
        data = {
            "total_completed_interviews": len(recent_order),
            "average_score": float(round(sum(scores) / len(scores), 2)) if scores else None,
            "highest_score": float(round(max(scores), 2)) if scores else None,
            "latest_score": recent_order[0].percentage if recent_order else None,
            "category_performance": [
                {"category": category, "score": float(values[0]), "maximum_score": float(values[1]), "percentage": _percentage(values)}
                for category, values in sorted(categories.items())
            ],
            "score_progression": ScoreInterviewSerializer(progression, many=True).data,
            "recent_interviews": ScoreInterviewSerializer(recent_order[:5], many=True).data,
        }
        return success_response(data)


class InterviewHistoryView(APIView):
    """List all owned interviews, filtered by exact role, mode, difficulty and status.

    The optional date is an exact completed_at calendar date in Django's
    configured/current time zone, in ISO YYYY-MM-DD form, not creation date.
    Undated interviews appear only without a date filter. Order is completed_at
    descending, nulls last, then pk descending; pages start at 1, default to
    20 items, and page_size is limited to 100. Out-of-range pages are empty.
    """

    permission_classes = [IsAuthenticated]

    @extend_schema(parameters=[HistoryFilterSerializer], responses={200: HistoryResponse, 400: ErrorResponse, 401: ErrorResponse})
    def get(self, request):
        filters = HistoryFilterSerializer(data=request.query_params)
        filters.is_valid(raise_exception=True)
        values = filters.validated_data
        queryset = Interview.objects.filter(user=request.user)
        for parameter, field in (("role", "role"), ("mode", "interview_mode"), ("difficulty", "difficulty"), ("status", "status"), ("date", "completed_at__date")):
            if parameter in values:
                queryset = queryset.filter(**{field: values[parameter]})
        queryset = queryset.order_by(F("completed_at").desc(nulls_last=True), "-pk")
        total = queryset.count()
        page, page_size = values["page"], values["page_size"]
        start = (page - 1) * page_size
        data = {
            "interviews": HistoryInterviewSerializer(queryset[start:start + page_size], many=True).data,
            "page": page, "page_size": page_size, "total": total,
            "total_pages": (total + page_size - 1) // page_size,
        }
        return success_response(data)
