# cmms/urls.py

from django.contrib import admin
from django.urls import path, include
from evaluations.views import trigger_report_generation # Import our view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    path('trigger-reports/<int:period_id>/', trigger_report_generation, name='trigger_reports'),
]
