from django.contrib import admin
from .models import AcademicPeriod

@admin.register(AcademicPeriod)
class AcademicPeriodAdmin(admin.ModelAdmin):
    list_display = ('name', 'year', 'period_type', 'start_date', 'end_date', 'is_active')
    list_filter = ('period_type', 'year', 'is_active')
    list_editable = ('is_active',)
    ordering = ('-year', 'order')
    search_fields = ('name', 'year')
    
    fieldsets = (
        ('Information Période', {
            'fields': ('name', 'period_type', 'year', 'order')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Statut', {
            'fields': ('is_active',)
        }),
    )