# enrollment/models.py

from django.db import models
from core.models import TimeStampedModel
from students.models import Student
from core.models import AcademicYear, Level, SchoolSection, SubSection, Option

class Enrollment(TimeStampedModel):
    """
    Links a student to a specific academic context. This is the most critical
    linking model in the entire system.
    """
    student = models.ForeignKey(
        'students.Student', 
        on_delete=models.CASCADE,
        related_name='enrollments'
    )
    academic_year = models.ForeignKey('core.AcademicYear', on_delete=models.CASCADE)
    level = models.ForeignKey('core.Level', on_delete=models.CASCADE)
    section = models.ForeignKey('core.SchoolSection', on_delete=models.CASCADE)
    subsection = models.ForeignKey('core.SubSection', on_delete=models.CASCADE, blank=True, null=True)
    option = models.ForeignKey('core.Option', on_delete=models.CASCADE, blank=True, null=True)
    
    is_active = models.BooleanField(default=True)

    class Meta:
        # A student can only be enrolled in one unique academic context per year
        unique_together = ('student', 'academic_year', 'level', 'section', 'subsection', 'option')

    def __str__(self):
        return f"{self.student.person.last_name} enrolled in {self.level.name} ({self.academic_year.name})"