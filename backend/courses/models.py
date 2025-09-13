from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.conf import settings

class SchoolSection(models.Model):
    """Représente les 3 sections de l'école : Maternelle, Primaire, Secondaire"""
    name = models.CharField(max_length=50, unique=True, verbose_name="Nom de la section")
    code = models.CharField(max_length=10, unique=True, verbose_name="Code")
    description = models.TextField(blank=True, verbose_name="Description")
    
    class Meta:
        verbose_name = "Section scolaire"
        verbose_name_plural = "Sections scolaires"
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"
    
class SubSection(models.Model):
    """Représente les sous-sections du secondaire: Éducation de Base et Humanités"""
    SUBSECTION_TYPES = [
        ('EDUCATION_BASE', 'Éducation de Base'),
        ('HUMANITIES', 'Humanités'),
    ]
    
    name = models.CharField(max_length=50, verbose_name="Nom de la sous-section")
    section = models.ForeignKey(SchoolSection, on_delete=models.CASCADE, verbose_name="Section parente")
    subsection_type = models.CharField(max_length=20, choices=SUBSECTION_TYPES, verbose_name="Type de sous-section")
    has_options = models.BooleanField(default=False, verbose_name="A des options")
    
    class Meta:
        verbose_name = "Sous-section"
        verbose_name_plural = "Sous-sections"
        unique_together = ['name', 'section']
        ordering = ['section', 'name']
    
    def __str__(self):
        return f"{self.section.name} - {self.name}"
    
class Option(models.Model):
    """Représente les options des Humanités: Scientifique, Commerciale, etc."""
    name = models.CharField(max_length=50, verbose_name="Nom de l'option")
    sub_section = models.ForeignKey(SubSection, on_delete=models.CASCADE, verbose_name="Sous-section")
    code = models.CharField(max_length=10, verbose_name="Code")
    
    class Meta:
        verbose_name = "Option"
        verbose_name_plural = "Options"
        unique_together = ['name', 'sub_section']
        ordering = ['sub_section', 'name']
    
    def __str__(self):
        return f"{self.sub_section} - {self.name}"

class Level(models.Model):
    """Niveau scolaire (ex: 1ère année, 2ème année)"""
    name = models.CharField("Nom", max_length=50, unique=True)
    code = models.CharField("Code", max_length=10, unique=True)
    order = models.PositiveIntegerField("Ordre", help_text="Ordre d'affichage")
    
    class Meta:
        verbose_name = "Niveau"
        verbose_name_plural = "Niveaux"
        ordering = ['order']

    def __str__(self):
        return self.name

class Course(models.Model):
    """Matière enseignée avec spécificités du système congolais"""
    
    # Identification
    name = models.CharField("Nom du cours", max_length=100, db_index=True)
    code = models.CharField("Code", max_length=10, unique=True, db_index=True)
    section = models.ForeignKey('SchoolSection', on_delete=models.CASCADE, db_index=True)
    description = models.TextField("Description", blank=True)
    
    # Spécificités congolaises
    maxima_periode = models.DecimalField(
        "Maxima de la période", 
        max_digits=5, 
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Total points possibles pour la période (ex: 10, 20, 60)"
    )
    nbre_heures_semaine = models.PositiveIntegerField(
        "Heures par semaine",
        default=0,
        validators=[MinValueValidator(1), MaxValueValidator(40)]
    )
    nbre_evaluations_requises = models.PositiveIntegerField(
        "Évaluations requises",
        default=4,
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        help_text="Nombre minimum d'évaluations pour valider la période"
    )
    coefficient = models.DecimalField(
        "Coefficient",
        max_digits=3,
        decimal_places=1,
        default=1.0,
        validators=[MinValueValidator(0.5), MaxValueValidator(5.0)],
        help_text="Pondération dans la moyenne générale"
    )
    
    # Statut
    is_active = models.BooleanField("Actif", default=True, db_index=True)
    
    # Audit
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.PROTECT,
        related_name='created_courses'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Cours"
        verbose_name_plural = "Cours"
        ordering = ['section', 'name']
        indexes = [
            models.Index(fields=['section', 'is_active']),
            models.Index(fields=['code', 'is_active']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['section', 'code'],
                name='unique_course_code_per_section'
            ),
            models.CheckConstraint(
                check=models.Q(nbre_heures_semaine__gte=1),
                name='min_weekly_hours'
            ),
        ]

    def __str__(self):
        return f"{self.code} - {self.name}"

    def clean(self):
        """Validation métier spécifique au système congolais"""
        super().clean()
        
        # Validation des maxima de période
        if self.maxima_periode == 0:
            raise ValidationError({
                'maxima_periode': "Le maxima de période doit être supérieur à 0"
            })
        
        # Validation cohérence heures/évaluations
        if self.nbre_evaluations_requises > self.nbre_heures_semaine * 4:
            raise ValidationError({
                'nbre_evaluations_requises': 
                    "Le nombre d'évaluations ne peut pas dépasser 4× le nombre d'heures hebdomadaires"
            })

    def save(self, *args, **kwargs):
        """Sauvegarde avec validation complète"""
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def total_heures_annuelles(self):
        """Calcule le total d'heures annuelles basé sur la période"""
        if self.section.code == 'SEC':
            # Secondaire: 2 semestres × 16 semaines
            return self.nbre_heures_semaine * 32
        else:
            # Primaire/Maternelle: 3 trimestres × 12 semaines  
            return self.nbre_heures_semaine * 36

    @property
    def is_secondaire(self):
        """Vérifie si le cours est pour le secondaire"""
        return self.section.code == 'SEC'

    def get_evaluation_stats(self, academic_period):
        """Retourne les statistiques des évaluations pour une période"""
        from django.db.models import Count, Avg
        from students.models import Evaluation
        
        return Evaluation.objects.filter(
            course=self,
            academic_period=academic_period
        ).aggregate(
            total_evaluations=Count('id'),
            average_max_score=Avg('max_score'),
            average_poids=Avg('poids')
        )