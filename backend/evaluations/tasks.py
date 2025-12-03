# evaluations/tasks.py
"""
TEMPORARY NO-CELERY VERSION
This lets the project run without Celery installed.
Later, when Celery is added, we will replace these functions.
"""

from django.db.models import Avg

def generate_bulletin_task(period_id):
    """
    Dummy synchronous bulletin generator.
    Runs instantly, no Celery, no async.
    """
    try:
        from .models import EvaluationResult, PeriodResult, ReportCard
        from enrollment.models import Enrollment
        from core.models import Period

        period = Period.objects.get(id=period_id)

        # Get enrolled students for this academic year
        enrollments = Enrollment.objects.filter(
            is_active=True,
            academic_year=period.academic_year
        )

        for enrollment in enrollments:
            # Calculate period average
            results = EvaluationResult.objects.filter(
                enrollment=enrollment,
                evaluation__period=period
            )
            average = results.aggregate(Avg('score'))['score__avg'] or 0

            # Store/update PeriodResult
            PeriodResult.objects.update_or_create(
                enrollment=enrollment,
                period=period,
                defaults={'average_score': average}
            )

            # Placeholder for future PDF generation
            print(
                f"[NO-CELERY] Bulletin generated for "
                f"{enrollment.student.person.last_name} "
                f"in period {period.name}"
            )

        return True

    except Exception as e:
        print("Error in generate_bulletin_task:", str(e))
        return False
