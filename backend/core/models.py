from django.db import models

class AcademicYear(models.Model):
    """Represents a school year, e.g., 2023-2024."""
    name = models.CharField(max_length=9, unique=True, help_text="Format: YYYY-YYYY")
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=False, help_text="The current academic year.")

    class Meta:
        verbose_name = "Année académique"
        verbose_name_plural = "Années académiques"
        ordering = ['-start_date']

    def __str__(self):
        return self.name

class Term(models.Model):
    """Represents a term or semester within an academic year."""
    TERM_CHOICES = [
        ('FIRST_TERM', 'Premier Trimestre'),
        ('SECOND_TERM', 'Deuxième Trimestre'),
        ('THIRD_TERM', 'Troisième Trimestre'),
        ('FIRST_SEMESTER', 'Premier Semestre'),
        ('SECOND_SEMESTER', 'Deuxième Semestre'),
    ]

    name = models.CharField(max_length=20, choices=TERM_CHOICES)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='terms')
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=False, help_text="The current term.")

    class Meta:
        verbose_name = "Période académique"
        verbose_name_plural = "Périodes académiques"
        unique_together = ('name', 'academic_year')
        ordering = ['academic_year', 'start_date']

    def __str__(self):
        return f"{self.get_name_display()} {self.academic_year}"
