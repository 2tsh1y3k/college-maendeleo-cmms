from django.db import models
from students.models import Student
from core.models import AcademicPeriod as Period

class AttendanceRecord(models.Model):
    PRESENT = 'P'
    ABSENT = 'A'
    LATE = 'L'
    EXCUSED = 'E'

    STATUS_CHOICES = [
        (PRESENT, 'Present'),
        (ABSENT, 'Absent'),
        (LATE, 'Late'),
        (EXCUSED, 'Excused'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_records')
    date = models.DateField()
    period = models.ForeignKey(Period, on_delete=models.CASCADE)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default=PRESENT)
    remarks = models.TextField(blank=True, null=True)

    class Meta:
        unique_together = ('student', 'date')

    def __str__(self):
        return f"{self.student} - {self.date}: {self.get_status_display()}"


class AttendanceSummary(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_summaries')
    period = models.ForeignKey(Period, on_delete=models.CASCADE)
    total_days = models.PositiveIntegerField(default=0)
    present_days = models.PositiveIntegerField(default=0)
    absent_days = models.PositiveIntegerField(default=0)
    late_days = models.PositiveIntegerField(default=0)
    excused_days = models.PositiveIntegerField(default=0)
    attendance_percentage = models.FloatField(default=0.0)
    summary = models.ForeignKey('AttendanceSummary', on_delete=models.CASCADE, related_name='records'),
    
    class Meta:
        unique_together = ('student', 'period')

    def calculate_summary(self):
        records = self.student.attendance_records.filter(period=self.period)
        self.total_days = records.count()
        self.present_days = records.filter(status='P').count()
        self.absent_days = records.filter(status='A').count()
        self.late_days = records.filter(status='L').count()
        self.excused_days = records.filter(status='E').count()
        self.attendance_percentage = (self.present_days / self.total_days * 100) if self.total_days else 0
        self.save()

        
    def calculate_conduct(self):
        """Compute conduct score: start from 10, subtract points for disciplinary incidents in this period"""
        base_score = 10
        incidents = self.student.incidents.filter(date__range=(self.period.start_date, self.period.end_date))
        total_deduction = sum([inc.conduct_points for inc in incidents])
        self.conduct_score = max(base_score - total_deduction, 0)
        self.save()
