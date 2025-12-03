from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import EvaluationResult, PeriodResult, ReportCard
from attendance.models import AttendanceSummary
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import ReportCard, PeriodResult, EvaluationResult
# -----------------------------------
# Update PeriodResult and ReportCard when an EvaluationResult is saved
# -----------------------------------
@receiver(post_save, sender=EvaluationResult)
def update_period_result_and_report_card(sender, instance, **kwargs):
    student = instance.student
    course = instance.evaluation.course
    period = instance.evaluation.period

    # 1. Update or create the PeriodResult
    period_result, created = PeriodResult.objects.get_or_create(
        student=student,
        course=course,
        period=period
    )
    period_result.calculate_weighted_average()

    # 2. Update or create the ReportCard
    report_card, created = ReportCard.objects.get_or_create(
        student=student,
        period=period
    )
    report_card.calculate_overall_average()
    report_card.attach_attendance()
def auto_generate_report_card_pdf(sender, instance, **kwargs):
    instance.generate_pdf()


# -----------------------------------
# Optional: Handle deletion of EvaluationResult
# -----------------------------------
@receiver(post_delete, sender=EvaluationResult)
def update_after_delete(sender, instance, **kwargs):
    student = instance.student
    course = instance.evaluation.course
    period = instance.evaluation.period

    # Update PeriodResult
    try:
        period_result = PeriodResult.objects.get(student=student, course=course, period=period)
        period_result.calculate_weighted_average()
    except PeriodResult.DoesNotExist:
        pass

    # Update ReportCard
    try:
        report_card = ReportCard.objects.get(student=student, period=period)
        report_card.calculate_overall_average()
    except ReportCard.DoesNotExist:
        pass
# -----------------------------------