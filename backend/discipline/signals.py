# discipline/signals.py

from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import DisciplinaryIncident

@receiver(post_save, sender=DisciplinaryIncident)
def update_student_conduct_score(sender, instance, **kwargs):
    """
    Signal receiver to update a student's conduct score
    whenever a new disciplinary incident is saved.
    """
    student = instance.student
    student.conduct_score += instance.score_change
    student.save()