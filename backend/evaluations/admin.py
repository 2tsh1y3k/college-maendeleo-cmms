# evaluations/admin.py

from django.contrib import admin
from .models import Evaluation, EvaluationResult, PeriodResult, ReportCard

@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ('name', 'course', 'period')
    list_filter = ('period', 'course')

@admin.register(EvaluationResult)
class EvaluationResultAdmin(admin.ModelAdmin):
    list_display = ('enrollment', 'evaluation', 'score')
    list_filter = ('evaluation__period', 'evaluation__course')

@admin.register(PeriodResult)
class PeriodResultAdmin(admin.ModelAdmin):
    list_display = ('enrollment', 'period', 'average_score')
    list_filter = ('period',)

@admin.register(ReportCard)
class ReportCardAdmin(admin.ModelAdmin):
    list_display = ('enrollment', 'period', 'pdf_file')
    list_filter = ('period',)