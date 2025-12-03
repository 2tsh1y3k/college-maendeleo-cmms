# finance/signals.py

from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Payment
from communication.tasks import send_payment_confirmation_task

@receiver(post_save, sender=Payment)
def payment_post_save_handler(sender, instance, created, **kwargs):
    if created:
        # Trigger the asynchronous task to send a confirmation
        send_payment_confirmation_task.delay(instance.id)