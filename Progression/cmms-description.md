. Project Context & High-Level Plan
Purpose: The CMMS is a unified digital platform to streamline school operations, enhance communication, and provide a secure, auditable record of all school activities.

Scope: The system manages the entire student lifecycle, including personal data, academic performance, finance, and discipline. It supports multiple school sections and offers role-based access for different users.

Key Goals:

Auditability: Full traceability of all financial and administrative actions.

Scalability: A modular design to support future expansion (e.g., HR, Library) without core changes.

Data Integrity: Unique identifiers, consistent relationships, and business rule validation.

User Experience: A professional, multi-platform interface for all stakeholders.

2. Core System Architecture (Docker-Ready) 🐳
This architecture is designed for containerization using Docker, ensuring that the development, testing, and production environments are consistent.

Web Server (Frontend): A Docker container running a Vue.js application served by Nginx.

Application Server (Backend): A Docker container running Django with Gunicorn or daphne as the WSGI server.

Database: A dedicated PostgreSQL Docker container.

Caching/Message Broker: A Redis container for Celery tasks and caching.

Background Tasks: A Celery Docker container to handle tasks like PDF generation, report creation, and email notifications.

3. Consolidated Database Schema
This section outlines the final, refined database schema. The models are organized by their respective apps, with a focus on clear relationships and data integrity.

core App
This app contains the foundational models and utilities.

AuditedModel (Abstract): An abstract base class for audit fields (created_at, created_by, updated_at, updated_by). All major models will inherit from this.

MatriculeSequence: Manages the unique matricule generation sequence. It is moved to core to centralize a shared utility.

AcademicYear: Defines the global academic calendar.

SchoolSection: Represents school sections (e.g., Maternelle).

SubSection: Subdivisions of a section (e.g., Humanités).

Option: Academic options within a SubSection.

Level: Represents academic levels or classes (e.g., 1ère année).

AcademicPeriod: Defines semesters or trimesters for a specific section and year.

Period: An optional subdivision of an AcademicPeriod.

** students App
This app manages all student and guardian information.

Person: A normalized model for any person associated with the school (parents, guardians).

Student: The central model for a student. New field: conduct_score.

StudentPersonRole: NEW Model that replaces ParentStudentRelation and Guardian. It links a Student to a Person and defines their relationship role (is_legal_guardian, is_financial_guardian).

StudentDocument: Stores student-specific files.

Health: Manages a student's health records.

AdmissionTest: Records admission test results.

enrollment App
This app tracks a student's enrollment for each academic year.

Enrollment: Links a Student to their Level, Section, SubSection, Option, and AcademicYear. This model is critical as it will be used as a foreign key for academic and financial records.

courses App
This app manages the curriculum structure.

Course: Represents a course taught at a specific Level within a SchoolSection.

evaluations App
This app handles grades and academic performance.

Evaluation: A single test or assignment.

EvaluationResult: A student's score for an Evaluation. Refactored: This model now links to Enrollment instead of Student for improved data integrity.

PeriodResult: Aggregates EvaluationResults to provide a per-course average for a Period.

ReportCard: The final academic bulletin, aggregating all PeriodResults.

discipline App
This app records disciplinary incidents.

DisciplinaryIncident: Records an incident, linking a Student to a Teacher. Action: The save method on this model or a post_save signal will update the conduct_score on the Student model.

finance App
This app manages all financial transactions.

FeeType: Categories of fees.

PaymentMethod: Available payment modes.

SchoolFeePlan: Defines the expected amount for each fee type by academic year and level.

Payment: Records a transaction. Refactored: The is_complete method is now more robust, checking against the student's Enrollment for the specific academic_year.

PaymentReceipt: A receipt for a payment.

StudentFinanceSummary: NEW Model to store a pre-calculated summary of each student's financial status.

4. Python Code Snippets (Refined)
Here are key code snippets incorporating the suggested changes.

core/models.py
Python

from django.db import models, transaction
from django.conf import settings
from django.utils import timezone

class AuditedModel(models.Model):
    created_at = models.DateTimeField("Créé le", auto_now_add=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, # Better than PROTECT
        related_name="%(class)s_created",
        null=True,
        blank=True
    )
    updated_at = models.DateTimeField("Mis à jour le", auto_now=True)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="%(class)s_updated",
        null=True,
        blank=True
    )

    class Meta:
        abstract = True

class MatriculeSequence(models.Model):
    prefix = models.CharField(max_length=20, unique=True)
    last_number = models.PositiveIntegerField(default=0)

    @classmethod
    def get_next_matricule(cls, section_code, option_code=None):
        prefix = section_code[0].upper()
        if option_code:
            prefix = f"{prefix}{option_code}"

        with transaction.atomic():
            seq, _ = cls.objects.select_for_update().get_or_create(prefix=prefix)
            seq.last_number += 1
            seq.save()
            return f"{prefix}{str(seq.last_number).zfill(3)}"

# ... other core models (AcademicYear, SchoolSection, etc.)
students/models.py
Python

from django.db import models
from django.conf import settings
from core.models import AuditedModel, MatriculeSequence, AcademicYear
# ... other imports

class Student(AuditedModel):
    # ... existing fields
    conduct_score = models.PositiveIntegerField("Score de conduite", default=100)
    
    def save(self, *args, **kwargs):
        if not self.student_id:
            # Assumes enrollment exists and has section/option
            try:
                current_enrollment = self.enrollments.get(is_current=True)
                section_code = current_enrollment.section.code
                option_code = current_enrollment.option.code if current_enrollment.option else None
                self.student_id = MatriculeSequence.get_next_matricule(section_code, option_code)
            except Enrollment.DoesNotExist:
                # Fallback for students without an enrollment yet
                self.student_id = MatriculeSequence.get_next_matricule("Unassigned")
                
        super().save(*args, **kwargs)

class StudentPersonRole(AuditedModel):
    student = models.ForeignKey('Student', on_delete=models.CASCADE)
    person = models.ForeignKey('Person', on_delete=models.CASCADE)
    is_legal_guardian = models.BooleanField("Est tuteur légal", default=False)
    is_financial_guardian = models.BooleanField("Est tuteur financier", default=False)
    relation_type = models.CharField("Type de relation", max_length=20, choices=RELATION_CHOICES)
    
    class Meta:
        unique_together = ['student', 'person']
        verbose_name = "Rôle de la personne"
        verbose_name_plural = "Rôles des personnes"

# ... other student-related models
evaluations/models.py
Python

from django.db import models
from students.models import Student
from courses.models import Course
from core.models import Period
from enrollment.models import Enrollment # Import Enrollment
# ... other imports

class EvaluationResult(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='evaluation_results')
    evaluation = models.ForeignKey('Evaluation', on_delete=models.CASCADE, related_name='results')
    score = models.FloatField()
    remarks = models.TextField(blank=True, null=True)

    class Meta:
        unique_together = ('enrollment', 'evaluation')
    
    def __str__(self):
        return f"{self.enrollment.student} - {self.evaluation}: {self.score}"

# ... other evaluation models
finance/models.py
Python

from django.db import models
from django.core.validators import MinValueValidator
from core.models import AuditedModel
from enrollment.models import Enrollment # Import Enrollment
# ... other imports

class Payment(AuditedModel):
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name="payments")
    academic_year = models.ForeignKey('core.AcademicYear', on_delete=models.PROTECT)
    # ... other fields
    
    @property
    def is_complete(self):
        try:
            enrollment = self.student.enrollments.get(academic_year=self.academic_year)
            plan = self.fee_type.schoolfeeplan_set.get(
                academic_year=self.academic_year,
                level=enrollment.level,
                option=enrollment.option
            )
            return self.amount >= plan.amount_expected
        except (Enrollment.DoesNotExist, SchoolFeePlan.DoesNotExist):
            return False

class StudentFinanceSummary(models.Model):
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name='finance_summaries')
    academic_year = models.ForeignKey('core.AcademicYear', on_delete=models.CASCADE)
    total_expected = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_paid_in_full = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ('student', 'academic_year')