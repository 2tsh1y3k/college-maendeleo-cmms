from django.contrib import admin
from .models import AttendanceSummary

@admin.register(AttendanceSummary)
class AttendanceSummaryAdmin(admin.ModelAdmin):
    list_display = ('student_display', 'period_display', 'present_days_display', 'absent_days_display')
    search_fields = ('student__first_name', 'student__last_name')
    list_filter = ('period',)
    readonly_fields = ()  # remove fields that don’t exist

    def student_display(self, obj):
        return getattr(obj, 'student', None) or '-'
    student_display.short_description = "Student"

    def period_display(self, obj):
        return getattr(obj, 'period', None) or '-'
    period_display.short_description = "Period"

    def present_days_display(self, obj):
        return getattr(obj, 'present_days', None)
    present_days_display.short_description = "Present days"

    def absent_days_display(self, obj):
        return getattr(obj, 'absent_days', None)
    absent_days_display.short_description = "Absent days"
