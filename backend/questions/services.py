from .models import Question


def get_current_question(interview):
    """Return the first unanswered question of an interview by order, or None when all are answered."""
    return Question.objects.filter(interview=interview, answer__isnull=True).order_by("order").first()
