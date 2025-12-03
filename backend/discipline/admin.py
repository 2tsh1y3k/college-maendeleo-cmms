# discipline/admin.py

from django.contrib import admin
from .models import DisciplinaryIncident

@admin.register(DisciplinaryIncident)
class DisciplinaryIncidentAdmin(admin.ModelAdmin):
    list_display = ('student', 'date', 'score_change')
    list_filter = ('date', 'student')
    search_fields = ('student__person__first_name', 'description')