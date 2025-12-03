# students/admin.py

from django.contrib import admin
from .models import Student, Person, StudentPersonRole, StudentDocument, Health, AdmissionTest
from enrollment.models import Enrollment # Import the Enrollment model
from finance.models import StudentFinanceSummary # Import the StudentFinanceSummary model

class StudentPersonRoleInline(admin.TabularInline):
    model = StudentPersonRole
    extra = 1
    
class EnrollmentInline(admin.TabularInline):
    model = Enrollment
    extra = 0
    # You can specify fields to display if needed
    # fields = ('academic_year', 'level', 'section', 'option', 'is_active')

class FinanceSummaryInline(admin.TabularInline):
    model = StudentFinanceSummary
    extra = 0
    # fields = ('total_fee_due', 'total_paid', 'balance')

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'person', 'is_active', 'conduct_score')
    list_filter = ('is_active',)
    search_fields = ('student_id', 'person__first_name', 'person__last_name')
    # Add the inlines to the StudentAdmin
    inlines = [StudentPersonRoleInline, EnrollmentInline, FinanceSummaryInline]

# Continue with the other admin classes...
@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    # ... (rest of the class)
    pass
# ... (all other admin classes)