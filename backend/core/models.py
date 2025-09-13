from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.forms import ValidationError


class AcademicYear(models.Model):
    """Année académique (ex: 2024-2025)"""
    name = models.CharField("Nom", max_length=20, unique=True)  # "2024-2025"
    start_date = models.DateField("Date de début")
    end_date = models.DateField("Date de fin")
    is_current = models.BooleanField("Année actuelle", default=False)
    
    class Meta:
        verbose_name = "Année académique"
        verbose_name_plural = "Années académiques"
        ordering = ['-start_date']

    def __str__(self):
        return self.name

    def clean(self):
        if self.start_date >= self.end_date:
            raise ValidationError("La date de début doit être avant la date de fin")

    def save(self, *args, **kwargs):
        # S'assurer qu'une seule année est courante
        if self.is_current:
            AcademicYear.objects.exclude(pk=self.pk).update(is_current=False)
        super().save(*args, **kwargs)
class AcademicPeriod(models.Model):
    """Période académique (Trimestre/Semestre) selon système congolais"""
    PERIOD_TYPES = [
        ('TRIMESTRE', 'Trimestre'),
        ('SEMESTRE', 'Semestre'),
    ]
    
    name = models.CharField("Nom", max_length=50, db_index=True)
    period_type = models.CharField("Type", max_length=20, choices=PERIOD_TYPES)
    year = models.PositiveIntegerField("Année scolaire")
    order = models.PositiveIntegerField("Ordre")
    start_date = models.DateField("Date de début")
    end_date = models.DateField("Date de fin")
    is_active = models.BooleanField("Période active", default=False)
    
    class Meta:
        verbose_name = "Période académsique"
        verbose_name_plural = "Périodes académiques"
        unique_together = ['name', 'year']
        ordering = ['year', 'order']
        indexes = [
            models.Index(fields=['year', 'is_active']),
        ]

    def __str__(self):
        return f"{self.name} {self.year}"

    def clean(self):
        """Validation des dates"""
        if self.start_date >= self.end_date:
            raise ValidationError("La date de début doit être avant la date de fin")
        
        if self.order <= 0:
            raise ValidationError("L'ordre doit être un nombre positif")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)