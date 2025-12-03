# finance/admin.py

from django.contrib import admin
from .models import FeeType, PaymentMethod, SchoolFeePlan, Payment, StudentFinanceSummary

@admin.register(FeeType)
class FeeTypeAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(SchoolFeePlan)
class SchoolFeePlanAdmin(admin.ModelAdmin):
    list_display = ('academic_year', 'level', 'section', 'amount')
    list_filter = ('academic_year', 'level', 'section')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('student', 'amount_paid', 'date_paid', 'payment_method')
    list_filter = ('date_paid', 'payment_method')
    search_fields = ('student__person__first_name', 'student__person__last_name')

@admin.register(StudentFinanceSummary)
class StudentFinanceSummaryAdmin(admin.ModelAdmin):
    list_display = ('student', 'total_fee_due', 'total_paid', 'balance')
    search_fields = ('student__person__first_name',)