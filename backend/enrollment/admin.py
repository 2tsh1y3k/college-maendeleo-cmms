# enrollment/admin.py

from django.contrib import admin
from .models import Enrollment

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'academic_year', 'level', 'section', 'option', 'is_active')
    list_filter = ('academic_year', 'level', 'section', 'is_active')
    search_fields = ('student__person__first_name', 'student__person__last_name')

