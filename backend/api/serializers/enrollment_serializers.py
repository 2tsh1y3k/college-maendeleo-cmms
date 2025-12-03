# backend/api/serializers/enrollment_serializers.py

from rest_framework import serializers
from django.db import transaction

# Import ALL necessary Models from their respective files
from students.models import Student, Person
from enrollment.models import Enrollment 
from core.models import AcademicYear, Level, SchoolSection, SubSection, Option 


# --- 1. Helper Serializer for the Nested Person Model ---
class PersonCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Person
        # Fields required for creating a new Person record
        fields = [
            'first_name', 'last_name', 'phone_number', 'email', 
            'date_of_birth', 'address'
        ]


# --- 2. Serializer to handle the creation of a new Student ---
class StudentCreateSerializer(serializers.ModelSerializer):
    # This must be included to handle the nested Person creation/data input
    person = PersonCreateSerializer() 

    class Meta:
        model = Student
        fields = [
            'student_id', 'person', 'conduct_score', 'is_active'
            # NOTE: We exclude 'user' here, assuming user creation is handled separately 
            # or auto-generated upon Student creation logic in the ViewSet/service layer.
        ]
        read_only_fields = ['student_id', 'conduct_score', 'is_active']
        
    # Override create() to handle the nested Person object
    def create(self, validated_data):
        person_data = validated_data.pop('person')
        
        # 1. Create the Person instance first
        person_serializer = PersonCreateSerializer(data=person_data)
        person_serializer.is_valid(raise_exception=True)
        person_instance = person_serializer.save()
        
        # 2. Create the Student instance, linking to the new Person
        student = Student.objects.create(person=person_instance, **validated_data)
        return student


# --- 3. EnrollmentSerializer: The main serializer to handle Enrollment records ---
class EnrollmentSerializer(serializers.ModelSerializer):
    # Field used for WRITING (creating a new student on the fly)
    student_obj = StudentCreateSerializer(write_only=True, required=False)
    
    # Read-only fields for displaying related information without nesting the full objects
    academic_year_label = serializers.CharField(source='academic_year.year_label', read_only=True)
    level_name = serializers.CharField(source='level.name', read_only=True)
    option_name = serializers.CharField(source='option.name', read_only=True, allow_null=True)
    
    # Read-only access to Student's name/ID
    student_full_name = serializers.CharField(source='student.person.get_full_name', read_only=True)
    student_matricule = serializers.CharField(source='student.student_id', read_only=True)


    class Meta:
        model = Enrollment
        # Include ALL fields from the Enrollment model + the write-only and read-only helpers
        fields = [
            # Writable fields from model
            'id', 'student', 'academic_year', 'level', 'section', 'subsection', 'option', 
            'is_active',
            # Write-only helper
            'student_obj', 
            # Read-only display fields
            'academic_year_label', 'level_name', 'option_name',
            'student_full_name', 'student_matricule'
        ]
        read_only_fields = [
            'id', 'academic_year_label', 'level_name', 'option_name', 
            'student_full_name', 'student_matricule'
        ]

    # Override create() to handle either nested Student creation or linking an existing one
    def create(self, validated_data):
        # 1. Pop the write-only nested data
        student_obj_data = validated_data.pop('student_obj', None)
        
        # 2. Handle Student creation/lookup logic
        with transaction.atomic():
            if student_obj_data:
                # Call the StudentCreateSerializer's create method
                student_serializer = StudentCreateSerializer(data=student_obj_data)
                student_serializer.is_valid(raise_exception=True)
                
                # The nested serializer creates Person and Student instances
                validated_data['student'] = student_serializer.save()
            
            elif 'student' not in validated_data:
                # If neither existing student ID nor new student data is provided
                raise serializers.ValidationError({
                    'student': "Must provide an existing 'student' ID or 'student_obj' data for new student creation."
                })

            # 3. Create the Enrollment instance
            enrollment = Enrollment.objects.create(**validated_data)
            return enrollment