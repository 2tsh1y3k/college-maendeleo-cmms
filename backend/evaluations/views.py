# evaluations/views.py

from django.http import JsonResponse
from .tasks import generate_bulletin_task

def trigger_report_generation(request, period_id):
    """
    A view to trigger the asynchronous report card generation task.
    """
    # Simply call the Celery task with .delay() to make it asynchronous
    generate_bulletin_task.delay(period_id)
    return JsonResponse({'status': 'Task triggered', 'period_id': period_id})