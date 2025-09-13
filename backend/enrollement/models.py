# enrollment/models.py
from django.db import models
from students.models import Student
from core.models import AcademicYear
from courses.models import Level, Option

class Enrollment(models.Model):
    """Lie un étudiant à un niveau/classe pour une année académique spécifique."""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="enrollments")
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.PROTECT, verbose_name="Année académique")
    level = models.ForeignKey(Level, on_delete=models.PROTECT, verbose_name="Niveau/Classe")
    option = models.ForeignKey(Option, on_delete=models.PROTECT, null=True, blank=True, verbose_name="Option")
    is_current = models.BooleanField("Inscription actuelle", default=True, db_index=True)
    
    class Meta:
        verbose_name = "Inscription"
        verbose_name_plural = "Inscriptions"
        unique_together = ('student', 'academic_year') # Un élève ne peut être inscrit qu'une fois par an

    def __str__(self):
        return f"{self.student} - {self.level} ({self.academic_year})"

    def save(self, *args, **kwargs):
        # Cette logique assure qu'un seul enregistrement est marqué comme 'actuel'
        if self.is_current:
            Enrollment.objects.filter(student=self.student).exclude(pk=self.pk).update(is_current=False)
        super().save(*args, **kwargs)
