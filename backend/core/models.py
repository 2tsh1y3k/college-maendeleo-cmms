# core/models.py
from django.db import models

class AcademicYear(models.Model):
    """Définit une année scolaire (ex: '2024-2025') avec ses dates de début et de fin."""
    year = models.CharField("Année Académique", max_length=9, unique=True, help_text="Format: 2024-2025")
    start_date = models.DateField("Date de début")
    end_date = models.DateField("Date de fin")
    is_active = models.BooleanField("Est active", default=False, help_text="Cochez pour marquer cette année comme l'année en cours.")

    class Meta:
        verbose_name = "Année Académique"
        verbose_name_plural = "Années Académiques"
        ordering = ['-year']

    def __str__(self):
        return self.year