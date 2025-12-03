# evaluations/models.py

from django.db import models
from core.models import TimeStampedModel
from enrollment.models import Enrollment

class Evaluation(TimeStampedModel):
    """
    Represents a single evaluation (e.g., an exam, a quiz).
    """
    name = models.CharField(max_length=100)
    course = models.ForeignKey('core.Course', on_delete=models.CASCADE)
    period = models.ForeignKey('core.AcademicPeriod', on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.name} ({self.course.name} - {self.period.name})"

class EvaluationResult(TimeStampedModel):
    """
    The grade a student received for a specific evaluation.
    This links directly to an Enrollment record, not the student itself.
    """
    evaluation = models.ForeignKey('evaluations.Evaluation', on_delete=models.CASCADE)
    enrollment = models.ForeignKey('enrollment.Enrollment', on_delete=models.CASCADE)
    score = models.DecimalField(max_digits=5, decimal_places=2)
    
    class Meta:
        unique_together = ('evaluation', 'enrollment')

    def __str__(self):
        return f"{self.enrollment.student.person.last_name}'s result for {self.evaluation.name}"

class PeriodResult(TimeStampedModel):
    """
    Stores a student's calculated average score for a specific period.
    """
    enrollment = models.ForeignKey('enrollment.Enrollment', on_delete=models.CASCADE)
    period = models.ForeignKey('core.AcademicPeriod', on_delete=models.CASCADE)
    average_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    class Meta:
        unique_together = ('enrollment', 'period')

    def __str__(self):
        return f"Average for {self.enrollment.student.person.last_name} in {self.period.name}"

class ReportCard(TimeStampedModel):
    """
    Represents the final generated report card file.
    """
    enrollment = models.ForeignKey('enrollment.Enrollment', on_delete=models.CASCADE)
    period = models.ForeignKey('core.AcademicPeriod', on_delete=models.CASCADE)
    pdf_file = models.FileField(upload_to='report_cards/')
    
    class Meta:
        unique_together = ('enrollment', 'period')

    def __str__(self):
        return f"Report Card for {self.enrollment.student.person.last_name} ({self.period.name})"