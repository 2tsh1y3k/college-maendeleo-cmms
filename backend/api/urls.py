# api/urls.py
from rest_framework.routers import DefaultRouter
from django.urls import path, include

# Import the REAL working viewsets we created
from api.views.enrollment_views import (
    EnrollmentViewSet,
    StudentViewSet,
    StudentDocumentViewSet,
)

router = DefaultRouter()
router.register(r'students', StudentViewSet, basename='student')
router.register(r'enrollments', EnrollmentViewSet, basename='enrollment')
router.register(r'student-documents', StudentDocumentViewSet, basename='student-documents')

urlpatterns = [
    path('', include(router.urls)),
]
