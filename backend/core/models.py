# core/models.py
from django.db import models, transaction
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
import hashlib

User = get_user_model()

# ---------- Base / Utilities ----------
class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True


# ---------- System Core ----------
class AuditTrail(models.Model):
    """
    Global audit model. Stores actor (User), verb (create/update/delete/download),
    generic relation to target object, json 'changes' with old/new values, timestamp, ip.
    """
    actor = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    verb = models.CharField(max_length=50)  # create / update / delete / download / etc.
    timestamp = models.DateTimeField(auto_now_add=True)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.BigIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    changes = models.JSONField(blank=True, null=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, null=True, blank=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['timestamp']),
            models.Index(fields=['actor']),
        ]

    def __str__(self):
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] {self.verb} - {self.content_type}({self.object_id})"


class IDSequence(models.Model):
    """
    Sequence table for robust ID generation.
    Example usage: IDSequence.next_id(prefix='STU', year='2025')
    """
    prefix = models.CharField(max_length=10, default='STU')
    year = models.CharField(max_length=10)  # e.g. "2025"
    last_seq = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('prefix', 'year')

    @classmethod
    def next_id(cls, prefix='STU', year=None, padding=4):
        year = year or str(timezone.now().year)
        with transaction.atomic():
            obj, _ = cls.objects.select_for_update().get_or_create(prefix=prefix, year=year)
            obj.last_seq += 1
            obj.save()
            seq = str(obj.last_seq).zfill(padding)
            base = f"{prefix}{year[-2:]}{seq}"
            # optional simple check digit
            check = sum(ord(c) for c in base) % 9
            return f"{base}{check}"


# ---------- Academic structure ----------
class AcademicYear(TimeStampedModel):
    year_label = models.CharField(max_length=20, unique=True)  # e.g. "2025-2026"
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=False)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return self.year_label


class AcademicPeriod(TimeStampedModel):
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='periods')
    name = models.CharField(max_length=100)  # "Semester 1", "Trimester 2"
    start_date = models.DateField()
    end_date = models.DateField()
    order = models.IntegerField(default=0)

    class Meta:
        unique_together = ('academic_year', 'name')
        ordering = ['academic_year', 'order']

    def __str__(self):
        return f"{self.name} ({self.academic_year.year_label})"


class SchoolSection(TimeStampedModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, null=True, blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    def __str__(self):
        return self.name


class SubSection(TimeStampedModel):
    section = models.ForeignKey(SchoolSection, on_delete=models.PROTECT, related_name='subsections')
    name = models.CharField(max_length=120)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        unique_together = ('section', 'name')

    def __str__(self):
        return f"{self.section.name} - {self.name}"


class Option(TimeStampedModel):
    subsection = models.ForeignKey(SubSection, on_delete=models.PROTECT, related_name='options')
    name = models.CharField(max_length=120)

    class Meta:
        unique_together = ('subsection', 'name')

    def __str__(self):
        return f"{self.subsection.name} / {self.name}"


class Level(TimeStampedModel):
    section = models.ForeignKey(SchoolSection, on_delete=models.PROTECT, related_name='levels')
    name = models.CharField(max_length=64)  # e.g. "6ème A"
    order = models.IntegerField(default=0)

    class Meta:
        unique_together = ('section', 'name')

    def __str__(self):
        return f"{self.name} ({self.section.name})"


class Course(TimeStampedModel):
    code = models.CharField(max_length=30)
    title = models.CharField(max_length=200)
    level = models.ForeignKey(Level, on_delete=models.CASCADE, related_name='courses')
    option = models.ForeignKey(Option, on_delete=models.SET_NULL, null=True, blank=True, related_name='courses')
    is_mandatory = models.BooleanField(default=True)

    class Meta:
        unique_together = ('level', 'code')
        ordering = ['level', 'code']

    def __str__(self):
        return f"{self.code} - {self.title}"


# ---------- People ----------
class Staff(TimeStampedModel):
    user = models.OneToOneField(User, null=True, blank=True, on_delete=models.SET_NULL)
    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120)
    role = models.CharField(max_length=80)  # Teacher, Librarian, Accountant...
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.role})"


class Parent(TimeStampedModel):
    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120)
    relationship = models.CharField(max_length=60, blank=True)  # father/mother/guardian
    profession = models.CharField(max_length=120, blank=True)
    email = models.EmailField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    lives_with_student = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Guardian(TimeStampedModel):
    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120)
    relationship = models.CharField(max_length=60, blank=True)
    profession = models.CharField(max_length=120, blank=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class PhoneNumber(TimeStampedModel):
    # Using generic owner pattern (ContentType) would be ideal; to keep things simple we store owner_type + owner_id
    owner_type = models.CharField(max_length=30)  # e.g. 'parent', 'guardian', 'staff', 'student'
    owner_id = models.PositiveIntegerField()
    number = models.CharField(max_length=30)
    label = models.CharField(max_length=30, blank=True)  # SMS, WhatsApp...
    is_primary = models.BooleanField(default=False)

    def __str__(self):
        return self.number


# ---------- Student & lifecycle ----------
def student_doc_upload_path(instance, filename):
    sid = instance.student.student_id if instance.student_id is None else instance.student.student_id
    return f"students/{sid}/docs/{filename}"


class Student(TimeStampedModel):
    student_id = models.CharField(max_length=30, unique=True)  # generated by IDSequence
    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120)
    gender = models.CharField(max_length=20, blank=True, null=True)
    date_of_birth = models.DateField(null=True, blank=True)
    place_of_birth = models.CharField(max_length=150, blank=True, null=True)
    nationality = models.CharField(max_length=100, default='RDC')
    photo = models.ImageField(upload_to='students/photos/', null=True, blank=True)

    parents = models.ManyToManyField(Parent, related_name='children', blank=True)
    guardian = models.ForeignKey(Guardian, on_delete=models.SET_NULL, null=True, blank=True, related_name='wards')

    def __str__(self):
        return f"{self.student_id} - {self.first_name} {self.last_name}"


""" class Enrollment(TimeStampedModel):
    #STATUS_CHOICES = [
        ('active', 'Active'),
        ('repeated', 'Repeated'),
        ('graduated', 'Graduated'),
        ('transferred', 'Transferred'),
        ('inactive', 'Inactive'),
    ]
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='enrollments')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    level = models.ForeignKey(Level, on_delete=models.PROTECT)
    option = models.ForeignKey(Option, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='active')
    justification = models.TextField(blank=True, null=True)

    class Meta:
        unique_together = ('student', 'academic_year')

    def __str__(self):
        return f"{self.student} - {self.academic_year}"""


class StudentDocument(TimeStampedModel):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='documents')
    doc_type = models.CharField(max_length=100)
    file = models.FileField(upload_to=student_doc_upload_path)
    file_size = models.BigIntegerField(null=True, blank=True)
    sha256 = models.CharField(max_length=64, blank=True, null=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def compute_hash(self):
        """
        Compute sha256 of the file. Note: file must be open.
        """
        hasher = hashlib.sha256()
        self.file.seek(0)
        for chunk in self.file.chunks():
            hasher.update(chunk)
        self.file.seek(0)
        return hasher.hexdigest()

    def save(self, *args, **kwargs):
        # compute file_size and sha256 when first saved or when file changed
        if self.file:
            try:
                self.file_size = self.file.size
            except Exception:
                pass
            if not self.sha256:
                self.sha256 = self.compute_hash()
        super().save(*args, **kwargs)


class HealthRecord(TimeStampedModel):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='health_records')
    date = models.DateField(default=timezone.now)
    vision = models.CharField(max_length=120, blank=True, null=True)
    hearing = models.CharField(max_length=120, blank=True, null=True)
    mobility = models.CharField(max_length=120, blank=True, null=True)
    allergies = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)


class AdmissionTest(TimeStampedModel):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='admission_tests')
    date = models.DateField(default=timezone.now)
    score = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    recommendation = models.CharField(max_length=200, blank=True, null=True)
    placed_class = models.ForeignKey(Level, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.student} - {self.score or 'N/A'}"


class CourseTeacher(TimeStampedModel):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='course_teachers')
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='teaching_assignments')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('course', 'staff', 'academic_year')
