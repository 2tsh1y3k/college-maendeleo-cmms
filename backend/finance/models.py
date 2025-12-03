# finance/models.py

from django.db import models
from core.models import TimeStampedModel, AcademicYear, Level, SchoolSection, Option
from students.models import Student

class FeeType(TimeStampedModel):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class PaymentMethod(TimeStampedModel):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class SchoolFeePlan(TimeStampedModel):
    academic_year = models.ForeignKey('core.AcademicYear', on_delete=models.CASCADE)
    level = models.ForeignKey('core.Level', on_delete=models.CASCADE)
    section = models.ForeignKey('core.SchoolSection', on_delete=models.CASCADE)
    option = models.ForeignKey('core.Option', on_delete=models.CASCADE, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.academic_year.name} - {self.level.name} Fee"

class Payment(TimeStampedModel):
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE)
    fee_plan = models.ForeignKey('finance.SchoolFeePlan', on_delete=models.CASCADE)
    payment_method = models.ForeignKey('finance.PaymentMethod', on_delete=models.CASCADE)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    date_paid = models.DateField(auto_now_add=True)
    
    def __str__(self):
        return f"Payment by {self.student.person.last_name}"

class StudentFinanceSummary(TimeStampedModel):
    student = models.OneToOneField('students.Student', on_delete=models.CASCADE)
    total_fee_due = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"Financial summary for {self.student.person.last_name}"