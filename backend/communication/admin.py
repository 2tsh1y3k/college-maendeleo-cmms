# communication/admin.py

from django.contrib import admin
from .models import NotificationLog

@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'notification_type', 'sent_at', 'status')
    list_filter = ('notification_type', 'status')
    search_fields = ('recipient__first_name', 'message')