# discipline/models.py

from django.db import models
from core.models import TimeStampedModel
from students.models import Student

class DisciplinaryIncident(TimeStampedModel):
    """
    Records a disciplinary incident for a student.
    """
    student = models.ForeignKey(
        'students.Student', 
        on_delete=models.CASCADE, 
        related_name='incidents'
    )
    date = models.DateField(auto_now_add=True)
    description = models.TextField()
    score_change = models.IntegerField(
        help_text="The amount to deduct from the student's conduct score."
    )

    def __str__(self):
        return f"Incident for {self.student.person.last_name} on {self.date}"