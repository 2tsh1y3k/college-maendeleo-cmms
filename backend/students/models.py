# students/models.py

from django.db import models
from django.conf import settings
from core.models import TimeStampedModel # Import our base class

class Person(TimeStampedModel):
    """
    Represents a person who might not be a student or a system user.
    This helps in data normalization and linking to multiple roles.
    """
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class Student(TimeStampedModel):
    """
    The core student profile. It links to a User account and other
    student-specific information.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='student_profile',
        help_text="The user account associated with this student."
    )
    person = models.OneToOneField(
        'students.Person',
        on_delete=models.CASCADE,
        related_name='student',
        help_text="The person details for this student."
    )
    student_id = models.CharField(
        max_length=20, 
        unique=True, 
        help_text="Unique student ID (Matricule)."
    )
    conduct_score = models.IntegerField(default=100)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.person.first_name} {self.person.last_name} ({self.student_id})"

class StudentPersonRole(TimeStampedModel):
    """
    Defines the flexible relationship between a student and a person, e.g., parent or guardian.
    """
    ROLE_CHOICES = [
        ('parent', 'Parent'),
        ('guardian', 'Guardian'),
        ('emergency_contact', 'Emergency Contact'),
    ]
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE)
    person = models.ForeignKey('students.Person', on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    class Meta:
        unique_together = ('student', 'person', 'role')

    def __str__(self):
        return f"{self.person.first_name} is {self.role} for {self.student.person.first_name}"

class StudentDocument(TimeStampedModel):
    """
    Stores student-specific documents.
    """
    DOCUMENT_TYPES = [
        ('birth_certificate', 'Birth Certificate'),
        ('medical_report', 'Medical Report'),
        ('school_record', 'School Record'),
    ]
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE)
    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPES)
    file = models.FileField(upload_to='student_documents/')

    def __str__(self):
        return f"{self.student.person.first_name}'s {self.document_type} Document"

class Health(TimeStampedModel):
    """
    Tracks a student's health information.
    """
    student = models.OneToOneField('students.Student', on_delete=models.CASCADE)
    blood_group = models.CharField(max_length=5, blank=True)
    allergies = models.TextField(blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"Health info for {self.student.person.first_name}"

class AdmissionTest(TimeStampedModel):
    """
    Records admission test results for a student.
    """
    student = models.OneToOneField('students.Student', on_delete=models.CASCADE)
    date = models.DateField()
    score = models.IntegerField()
    result = models.CharField(max_length=20) # e.g., "Passed", "Failed"

    def __str__(self):
        return f"Admission test for {self.student.person.first_name}"