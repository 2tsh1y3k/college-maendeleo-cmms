# api/views/enrollment_views.py
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db import transaction

from enrollment.models import Enrollment
from students.models import Student, StudentDocument
from core.models import AcademicYear

from api.serializers.enrollment_serializers import EnrollmentSerializer, StudentCreateSerializer

class EnrollmentViewSet(viewsets.ModelViewSet):
    """
    API endpoint for Enrollment objects.
    Accepts either:
    - student: <student_id>
    OR
    - student_obj: { person: { ... }, academic_year: <id>, ... } to create a new student on the fly
    """
    queryset = Enrollment.objects.select_related('student', 'academic_year', 'option').all()
    serializer_class = EnrollmentSerializer

    def create(self, request, *args, **kwargs):
        # Keep logic in serializer, but ensure atomicity at view level too
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            enrollment = serializer.save()
        headers = self.get_success_headers(serializer.data)
        out_serializer = self.get_serializer(enrollment)
        return Response(out_serializer.data, status=status.HTTP_201_CREATED, headers=headers)

# Minimal StudentViewSet in case it's missing (so router can register it)
from rest_framework import filters
from rest_framework import permissions
from rest_framework import mixins

from api.serializers.enrollment_serializers import StudentCreateSerializer  # reuse create serializer
from rest_framework import serializers

# Build a simple StudentSerializer for listing (depends on students.models.Student)
class StudentListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ['id', 'student_code', 'person', 'created_at'] if hasattr(Student, 'student_code') else ['id']

class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.select_related('person').all()
    # Use StudentCreateSerializer for create(), StudentListSerializer for list/retrieve
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return StudentCreateSerializer
        return StudentListSerializer

    filter_backends = [filters.SearchFilter]
    search_fields = ['person__first_name', 'person__last_name', 'student_code']
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


# StudentDocumentViewSet for file uploads
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import mixins

from students.models import StudentDocument as StudentDocumentModel
from rest_framework import serializers as drf_serializers

class StudentDocumentSerializer(drf_serializers.ModelSerializer):
    class Meta:
        model = StudentDocumentModel
        fields = ['id', 'student', 'title', 'file', 'uploaded_at']
        read_only_fields = ['uploaded_at']

class StudentDocumentViewSet(viewsets.ModelViewSet):
    queryset = StudentDocumentModel.objects.all()
    serializer_class = StudentDocumentSerializer
    parser_classes = [MultiPartParser, FormParser]
    filterset_fields = ['student']

    def perform_create(self, serializer):
        # attach uploaded_by if model has such a field
        extra = {}
        if hasattr(serializer.Meta.model, 'uploaded_by'):
            extra['uploaded_by'] = self.request.user if self.request.user.is_authenticated else None
        serializer.save(**extra)
