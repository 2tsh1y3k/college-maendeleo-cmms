# communication/tasks.py
"""
Temporary NO-CELERY version of notification tasks.
This allows the project to run without Celery being installed.
Later, when Celery is added, we replace these with real shared_tasks.
"""

from .models import NotificationLog
from students.models import Person


def send_payment_confirmation_task(payment_id):
    """
    Dummy NO-CELERY task.
    Called directly by Django signals.
    Does not require Celery.
    """
    try:
        from finance.models import Payment  # avoid circular imports
        payment = Payment.objects.get(id=payment_id)

        # Simplified assumption: student has a person (guardian/parent logic later)
        recipient = payment.student.person

        message = (
            f"Hello {recipient.first_name}, a payment of "
            f"{payment.amount_paid} has been confirmed for "
            f"{payment.student.person.first_name}."
        )

        # Log the notification only — do NOT try to send actual email/SMS yet
        NotificationLog.objects.create(
            recipient=recipient,
            message=message,
            notification_type='internal',
            status='sent'
        )

        print("Dummy notification sent (NO CELERY):", message)
        return True

    except Exception as e:
        print("Error in send_payment_confirmation_task:", str(e))
        return False
