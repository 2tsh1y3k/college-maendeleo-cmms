from django.contrib import admin
from .models import SchoolSection, SubSection, Option, Student, Parent, Guardian, ParentStudentRelation
from django.db.models import Avg, Count
from .models import Course, Evaluation, Grade 
from .models import GradeHistory
from django.utils import timezone
from core.models import AcademicPeriod

@admin.register(SchoolSection)
class SchoolSectionAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'description')
    search_fields = ('name', 'code')
    list_per_page = 20

@admin.register(SubSection)
class SubSectionAdmin(admin.ModelAdmin):
    list_display = ('name', 'section', 'subsection_type', 'has_options')
    list_filter = ('section', 'subsection_type', 'has_options')
    search_fields = ('name', 'section__name')
    list_per_page = 20

@admin.register(Option)
class OptionAdmin(admin.ModelAdmin):
    list_display = ('name', 'sub_section', 'code')
    list_filter = ('sub_section__section', 'sub_section')
    search_fields = ('name', 'sub_section__name', 'code')
    list_per_page = 20

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'get_full_name', 'gender', 'birth_date', 'section', 'is_active')
    list_filter = ('section', 'sub_section', 'option', 'is_active', 'gender', 'province_origin')
    search_fields = ('student_id', 'last_name', 'post_name', 'first_name')
    fieldsets = (
        ('Identité', {
            'fields': ('last_name', 'post_name', 'first_name', 'gender', 'birth_date', 'birth_place', 'nationality')
        }),
        ('Origine', {
            'fields': ('province_origin', 'territory_origin', 'current_address')
        }),
        ('Scolarité', {
            'fields': ('student_id', 'section', 'sub_section', 'option', 'is_active')
        }),
    )
    readonly_fields = ('student_id',)
    list_per_page = 50

@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = ('get_full_name', 'gender', 'profession', 'is_alive', 'lives_with_student')
    list_filter = ('gender', 'is_alive', 'lives_with_student')
    search_fields = ('last_name', 'first_name', 'post_name', 'phone_numbers')
    filter_horizontal = ('students',)
    list_per_page = 50

@admin.register(Guardian)
class GuardianAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'student', 'relation_to_student', 'phone_number_1')
    list_filter = ('relation_to_student',)
    search_fields = ('full_name', 'student__last_name', 'student__first_name', 'phone_number_1')
    list_per_page = 50

admin.site.register(ParentStudentRelation)


# ==================== COURS ADMIN ====================
@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'section', 'weekly_hours', 'is_active', 'created_at')
    list_filter = ('section', 'is_active', 'created_at')
    search_fields = ('code', 'name', 'description')
    list_editable = ('is_active', 'weekly_hours')
    readonly_fields = ('created_at', 'updated_at', 'created_by')
    list_per_page = 50
    
    fieldsets = (
        ('Information du Cours', {
            'fields': ('code', 'name', 'section', 'description', 'weekly_hours', 'is_active')
        }),
        ('Audit', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        if not obj.pk:  # Only set created_by on first save
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

# ==================== EVALUATION ADMIN ====================
class GradeInline(admin.TabularInline):
    model = Grade
    extra = 0
    readonly_fields = ('entered_at', 'entered_by', 'last_modified')
    fields = ('student', 'score', 'comments', 'entered_by', 'entered_at')
    can_delete = False

@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'evaluation_type', 'max_score', 'weight', 
                   'evaluation_date', 'is_published', 'grades_count')
    list_filter = ('evaluation_type', 'evaluation_date', 'is_published', 'course__section')
    search_fields = ('title', 'course__name', 'course__code')
    list_editable = ('is_published', 'weight')
    readonly_fields = ('created_at', 'updated_at', 'created_by', 'grades_count')
    date_hierarchy = 'evaluation_date'
    inlines = [GradeInline]
    list_per_page = 30
    
    fieldsets = (
        ('Information Évaluation', {
            'fields': ('course', 'title', 'evaluation_type', 'max_score', 'weight')
        }),
        ('Dates', {
            'fields': ('evaluation_date', 'due_date')
        }),
        ('Publication', {
            'fields': ('is_published',)
        }),
        ('Audit', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def grades_count(self, obj):
        return obj.grade_set.count()
    grades_count.short_description = 'Notes saisies'

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

# ==================== GRADE ADMIN ====================
@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ('student', 'evaluation', 'score_display', 'entered_by', 'entered_at', 'version')
    list_filter = ('evaluation__course', 'evaluation__evaluation_date', 'entered_at')
    search_fields = ('student__last_name', 'student__first_name', 'evaluation__title')
    readonly_fields = ('entered_at', 'last_modified', 'entered_by', 'last_modified_by', 'version')
    list_per_page = 100
    
    fieldsets = (
        ('Information Note', {
            'fields': ('student', 'evaluation', 'score', 'comments')
        }),
        ('Audit', {
            'fields': ('entered_by', 'entered_at', 'last_modified_by', 'last_modified', 'version'),
            'classes': ('collapse',)
        }),
    )

    def score_display(self, obj):
        return f"{obj.score}/{obj.evaluation.max_score}"
    score_display.short_description = 'Note'
    score_display.admin_order_field = 'score'

    def save_model(self, request, obj, form, change):
        if not change:  # New grade
            obj.entered_by = request.user
        else:  # Update
            obj.last_modified_by = request.user
        super().save_model(request, obj, form, change)

# ==================== GRADE HISTORY ADMIN ====================
@admin.register(GradeHistory)
class GradeHistoryAdmin(admin.ModelAdmin):
    list_display = ('grade', 'old_score', 'new_score', 'changed_by', 'changed_at')
    list_filter = ('changed_at', 'changed_by')
    search_fields = ('grade__student__last_name', 'grade__evaluation__title', 'reason')
    readonly_fields = ('changed_at', 'changed_by', 'ip_address')
    date_hierarchy = 'changed_at'
    list_per_page = 50
    
    fieldsets = (
        ('Modification', {
            'fields': ('grade', 'old_score', 'new_score', 'reason')
        }),
        ('Audit', {
            'fields': ('changed_by', 'changed_at', 'ip_address'),
            'classes': ('collapse',)
        }),
    )

    def has_add_permission(self, request):
        return False  # L'historique est créé automatiquement

    def has_change_permission(self, request, obj=None):
        return False  # L'historique est immuable


# ==================== COURS ADMIN ====================
@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'section', 'nbre_heures_semaine', 'maxima_periode', 'is_active')
    list_filter = ('section', 'is_active')
    search_fields = ('code', 'name')
    list_editable = ('is_active', 'nbre_heures_semaine')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Information du Cours', {
            'fields': ('code', 'name', 'section', 'description')
        }),
        ('Configuration Congolaise', {
            'fields': ('nbre_heures_semaine', 'maxima_periode', 'coefficient', 'nbre_evaluations_requises')
        }),
        ('Statut', {
            'fields': ('is_active',)
        }),
        ('Audit', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

# ==================== PERIODE ACADEMIQUE ADMIN ====================
@admin.register(AcademicPeriod)
class AcademicPeriodAdmin(admin.ModelAdmin):
    list_display = ('name', 'year', 'period_type', 'start_date', 'end_date', 'is_active')
    list_filter = ('period_type', 'year', 'is_active')
    list_editable = ('is_active',)
    ordering = ('-year', 'order')

# ==================== EVALUATION ADMIN ====================
@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'evaluation_type', 'max_score', 'poids', 'is_published')
    list_filter = ('evaluation_type', 'course__section', 'is_published')
    search_fields = ('title', 'course__name')
    list_editable = ('is_published', 'poids')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Information Évaluation', {
            'fields': ('course', 'academic_period', 'title', 'evaluation_type')
        }),
        ('Notation', {
            'fields': ('max_score', 'poids')
        }),
        ('Dates', {
            'fields': ('deadline',)
        }),
        ('Publication', {
            'fields': ('is_published', 'instructions')
        }),
        ('Audit', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

# ==================== GRADE ADMIN ====================
@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ('student', 'evaluation', 'score', 'entered_by', 'entered_at')
    list_filter = ('evaluation__course', 'entered_at')
    search_fields = ('student__last_name', 'evaluation__title')
    readonly_fields = ('entered_at', 'last_modified', 'entered_by')
    
    fieldsets = (
        ('Information Note', {
            'fields': ('student', 'evaluation', 'score', 'comments')
        }),
        ('Audit', {
            'fields': ('entered_by', 'entered_at', 'last_modified'),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.entered_by = request.user
        super().save_model(request, obj, form, change)