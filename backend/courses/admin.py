from django.contrib import admin
from .models import SchoolSection, SubSection, Option, Level, Course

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
    list_per_page = 30

@admin.register(Option)
class OptionAdmin(admin.ModelAdmin):
    list_display = ('name', 'sub_section', 'code')
    list_filter = ('sub_section__section', 'sub_section')
    search_fields = ('name', 'code', 'sub_section__name')
    list_per_page = 30

@admin.register(Level)
class LevelAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'order')
    ordering = ('order',)
    search_fields = ('name', 'code')
    list_per_page = 20

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'section', 'nbre_heures_semaine', 'maxima_periode', 'coefficient', 'is_active')
    list_filter = ('section', 'is_active')
    search_fields = ('code', 'name', 'description')
    list_editable = ('is_active', 'nbre_heures_semaine', 'coefficient')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Information du Cours', {
            'fields': ('code', 'name', 'section', 'description')
        }),
        ('Configuration Académique', {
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