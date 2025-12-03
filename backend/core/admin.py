# core/admin.py
from django.contrib import admin
from .models import (
    AcademicYear, AcademicPeriod, SchoolSection, SubSection, Option, Level,
    Course, Staff, Parent, Guardian, PhoneNumber, Student, StudentDocument,
    HealthRecord, AdmissionTest, CourseTeacher, AuditTrail, IDSequence
)
@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ('year_label', 'start_date', 'end_date', 'is_active')
    list_filter = ('is_active',)

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'first_name', 'last_name', 'nationality', 'created_at')
    search_fields = ('student_id', 'first_name', 'last_name')
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'academic_year', 'level', 'status')
    list_filter = ('status', 'academic_year')

@admin.register(StudentDocument)
class StudentDocumentAdmin(admin.ModelAdmin):
    list_display = ('student', 'doc_type', 'file_size', 'sha256', 'uploaded_by', 'created_at')
    search_fields = ('student__student_id', 'sha256')

@admin.register(AuditTrail)
class AuditTrailAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'verb', 'actor', 'content_type', 'object_id')
    list_filter = ('verb', 'actor')
    search_fields = ('changes',)

# Register other models
admin.site.register([AcademicPeriod, SchoolSection, SubSection, Option, Level, Course,
                     Staff, Parent, Guardian, PhoneNumber, HealthRecord, AdmissionTest,
                     CourseTeacher, IDSequence])
