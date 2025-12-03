# communication/models.py

from django.db import models
from core.models import AuditTrail
from students.models import Person

class NotificationLog(AuditTrail):
    """
    Logs every notification sent by the system for auditability.
    """
    recipient = models.ForeignKey('students.Person', on_delete=models.CASCADE)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    notification_type = models.CharField(max_length=50, choices=[('email', 'Email'), ('sms', 'SMS')])
    status = models.CharField(max_length=20, default='sent')

    def __str__(self):
        return f"Notification to {self.recipient.first_name} ({self.notification_type})"