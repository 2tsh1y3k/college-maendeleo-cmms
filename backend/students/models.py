import re
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.conf import settings
from django.utils import timezone



class MatriculeSequence(models.Model):
    """Gère le dernier numéro de matricule utilisé pour un préfixe donné."""
    prefix = models.CharField(max_length=20, unique=True)
    last_number = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.prefix}-{self.last_number}"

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

class Parent(models.Model):
    """Informations des parents biologiques de l'étudiant"""
    GENDER_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]
    
    # Identification
    last_name = models.CharField(max_length=100, verbose_name="Nom")
    post_name = models.CharField(max_length=100, verbose_name="Post-nom", blank=True)
    first_name = models.CharField(max_length=100, verbose_name="Prénom")
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, verbose_name="Sexe")
    
    # Contact
    phone_numbers = models.JSONField(default=list, verbose_name="Numéros de téléphone")
    email = models.EmailField(blank=True, verbose_name="Adresse email")
    profession = models.CharField(max_length=100, blank=True, verbose_name="Profession")
    address = models.TextField(blank=True, verbose_name="Adresse")
    
    # Situation
    is_alive = models.BooleanField(default=True, verbose_name="Est en vie")
    lives_with_student = models.BooleanField(default=False, verbose_name="Vit avec l'étudiant")
    
    # Relation avec l'étudiant (CORRIGÉ: 'Student' entre guillemets)
    students = models.ManyToManyField('Student', through='ParentStudentRelation', verbose_name="Enfants")
    
    class Meta:
        verbose_name = "Parent"
        verbose_name_plural = "Parents"
        ordering = ['last_name', 'first_name']
    
    def __str__(self):
        return self.get_full_name()
    
    def get_full_name(self):
        names = [self.last_name]
        if self.post_name:
            names.append(self.post_name)
        names.append(self.first_name)
        return ' '.join(names)

class Student(models.Model):
    """Profil détaillé d'un étudiant avec informations d'identité complètes"""
    GENDER_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]
    
    # ==================== INFORMATIONS D'IDENTITÉ ====================
    last_name = models.CharField(max_length=100, verbose_name="Nom")
    post_name = models.CharField(max_length=100, verbose_name="Post-nom", blank=True)
    first_name = models.CharField(max_length=100, verbose_name="Prénom")
    
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, verbose_name="Sexe")
    birth_date = models.DateField(verbose_name="Date de naissance")
    birth_place = models.CharField(max_length=100, verbose_name="Lieu de naissance")
    nationality = models.CharField(max_length=50, default="Congolaise", verbose_name="Nationalité")
    
    province_origin = models.CharField(max_length=50, verbose_name="Province d'origine", blank=True)
    territory_origin = models.CharField(max_length=50, verbose_name="Territoire d'origine", blank=True)
    current_address = models.TextField(verbose_name="Adresse actuelle complète", blank=True)
    
    # ==================== INFORMATIONS ACADÉMIQUES ====================
    student_id = models.CharField(max_length=20, unique=True, verbose_name="Matricule")
    section = models.ForeignKey(SchoolSection, on_delete=models.PROTECT, verbose_name="Section")
    sub_section = models.ForeignKey(SubSection, on_delete=models.PROTECT, verbose_name="Sous-section", null=True, blank=True)
    option = models.ForeignKey(Option, on_delete=models.PROTECT, verbose_name="Option/Département", null=True, blank=True)
    
    is_active = models.BooleanField(default=True, verbose_name="Est actif")
    enrollment_date = models.DateField(auto_now_add=True, verbose_name="Date d'inscription")
    
    class Meta:
        verbose_name = "Étudiant"
        verbose_name_plural = "Étudiants"
        ordering = ['last_name', 'first_name']
    
    def __str__(self):
        return self.get_full_name()
    
    def get_full_name(self):
        """Retourne le nom complet: Nom Post-nom Prénom"""
        names = [self.last_name]
        if self.post_name:
            names.append(self.post_name)
        names.append(self.first_name)
        return ' '.join(names)
        """Génère automatiquement le matricule si non fourni"""
         # ==================== MÉTHODE SAVE() ====================
    def save(self, *args, **kwargs):
        """Génère automatiquement le matricule si non fourni"""
        if not self.student_id:
            # Déterminer la lettre de section (M, P, S)
            section_letter = self.section.name[0].upper()
            
            # Trouver le dernier numéro de cette section
            last_student = Student.objects.filter(section=self.section).order_by('-id').first()
            
            if last_student and last_student.student_id:
                # Extraire le numéro du matricule existant
                match = re.search(r'\d+', last_student.student_id)
                last_number = int(match.group()) if match else 0
            else:
                last_number = 0
                
            new_number = last_number + 1
            
            # Formater le matricule
            if self.section.code == 'SEC' and self.option:
                self.student_id = f"{section_letter}{str(new_number).zfill(3)}{self.option.code}"
            else:
                self.student_id = f"{section_letter}{str(new_number).zfill(3)}"
        
        super().save(*args, **kwargs)
    # ==================== FIN DE LA MÉTHODE ====================

class Guardian(models.Model):
    """Tuteur financier (personne responsable des paiements)"""
    RELATION_CHOICES = [
        ('PARENT', 'Parent'),
        ('UNCLE', 'Oncle/Tante'),
        ('GRANDPARENT', 'Grand-parent'),
        ('SIBLING', 'Frère/Sœur'),
        ('OTHER', 'Autre'),
    ]
    
    # Identification
    full_name = models.CharField(max_length=200, verbose_name="Nom complet")
    relation_to_student = models.CharField(max_length=20, choices=RELATION_CHOICES, verbose_name="Lien de parenté")
    other_relation = models.CharField(max_length=100, blank=True, verbose_name="Autre lien (précisez)")
    
    # Contact
    phone_number_1 = models.CharField(max_length=20, verbose_name="Téléphone principal")
    phone_number_2 = models.CharField(max_length=20, blank=True, verbose_name="Téléphone secondaire")
    email = models.EmailField(blank=True, verbose_name="Adresse email")
    profession = models.CharField(max_length=100, blank=True, verbose_name="Profession")
    address = models.TextField(verbose_name="Adresse complète")
    
    # Relation avec l'étudiant (CORRIGÉ: 'Student' entre guillemets)
    student = models.ForeignKey('Student', on_delete=models.CASCADE, verbose_name="Étudiant", related_name='guardians')
    
    class Meta:
        verbose_name = "Tuteur financier"
        verbose_name_plural = "Tuteurs financiers"
    
    def __str__(self):
        return f"{self.full_name} - {self.student.get_full_name()}"

class ParentStudentRelation(models.Model):
    """Table de liaison pour définir le type de relation parent-étudiant"""
    RELATION_TYPES = [
        ('FATHER', 'Père'),
        ('MOTHER', 'Mère'),
        ('STEPFATHER', 'Beau-père'),
        ('STEPMOTHER', 'Belle-mère'),
        ('OTHER', 'Autre'),
    ]
    
    parent = models.ForeignKey(Parent, on_delete=models.CASCADE)
    # CORRIGÉ: 'Student' entre guillemets
    student = models.ForeignKey('Student', on_delete=models.CASCADE)
    relation_type = models.CharField(max_length=20, choices=RELATION_TYPES, verbose_name="Type de relation")
    is_legal_guardian = models.BooleanField(default=False, verbose_name="Est tuteur légal")
    
    class Meta:
        unique_together = ['parent', 'student']
        verbose_name = "Relation parent-étudiant"
        verbose_name_plural = "Relations parent-étudiant"
    
    def __str__(self):
        return f"{self.parent} - {self.student} ({self.get_relation_type_display()})"
    

# course model with specifics for the Congolese education system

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
        from .models import Evaluation
        
        return Evaluation.objects.filter(
            course=self,
            academic_period=academic_period
        ).aggregate(
            total_evaluations=Count('id'),
            average_max_score=Avg('max_score'),
            average_poids=Avg('poids')
        )

# Modele grade pour la gestion et le calcul automatique de notes ou point des évaluations
class Evaluation(models.Model):
    """Évaluation avec système de notation congolais"""
    
    # Types d'évaluation simplifiés
    EVALUATION_TYPES = [
        ('DEVOIR', 'Devoir'),
        ('INTERROGATION', 'Interrogation'), 
        ('EXAMEN', 'Examen'),
        ('PROJET', 'Projet'),
    ]
    
    # Relations
    course = models.ForeignKey(
        'Course', 
        on_delete=models.CASCADE,
        verbose_name="Cours",
        related_name='evaluations'
    )
    academic_period = models.ForeignKey(
        'AcademicPeriod',
        on_delete=models.CASCADE, 
        verbose_name="Période académique",
        related_name='evaluations'
    )
    
    # Informations de base
    title = models.CharField("Titre", max_length=100, db_index=True)
    evaluation_type = models.CharField(
        "Type d'évaluation", 
        max_length=20, 
        choices=EVALUATION_TYPES,
        db_index=True
    )
    max_score = models.DecimalField(
        "Note maximale", 
        max_digits=5, 
        decimal_places=2,
        validators=[MinValueValidator(1), MaxValueValidator(100)]
    )
    poids = models.DecimalField(
        "Poids", 
        max_digits=4, 
        decimal_places=1,
        default=1.0,
        help_text="Importance dans le calcul de la moyenne"
    )
    
    # Métadonnées
    instructions = models.TextField("Instructions", blank=True)
    deadline = models.DateTimeField("Date de rendu", null=True, blank=True)
    is_published = models.BooleanField(
        "Publié", 
        default=False,
        help_text="Les notes ne peuvent être saisies que si publié"
    )
    
    # Audit
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='created_evaluations'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Évaluation"
        verbose_name_plural = "Évaluations"
        ordering = ['academic_period', 'course', 'title']
        indexes = [
            models.Index(fields=['course', 'academic_period']),
            models.Index(fields=['academic_period', 'evaluation_type']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['course', 'academic_period', 'title'],
                name='unique_evaluation_title_per_course_period'
            ),
        ]

    def __str__(self):
        return f"{self.course.code} - {self.title}"

    def clean(self):
        """Validation métier"""
        super().clean()
        
        # Vérifier que la date de rendu est après la création
        if self.deadline and self.deadline < timezone.now():
            raise ValidationError({
                'deadline': 'La date de rendu ne peut pas être dans le passé'
            })
            
        # Vérifier le poids minimum
        if self.poids <= 0:
            raise ValidationError({
                'poids': 'Le poids doit être supérieur à 0'
            })

    def save(self, *args, **kwargs):
        """Sauvegarde avec validation"""
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def is_past_due(self):
        """Vérifie si l'évaluation est en retard"""
        from django.utils import timezone
        return self.deadline and timezone.now() > self.deadline

    @property
    def grades_submitted(self):
        """Nombre de notes déjà saisies"""
        return self.grades.count()
    
class Grade(models.Model):
    """Note d'un étudiant à une évaluation"""
    
    # Relations
    student = models.ForeignKey(
        'Student',
        on_delete=models.CASCADE,
        verbose_name="Étudiant",
        related_name='grades'
    )
    evaluation = models.ForeignKey(
        'Evaluation',
        on_delete=models.CASCADE,
        verbose_name="Évaluation", 
        related_name='grades'
    )
    
    # Note
    score = models.DecimalField(
        "Note obtenue",
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    comments = models.TextField("Commentaires", blank=True)
    
    # Audit et versioning
    entered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='entered_grades'
    )
    entered_at = models.DateTimeField(auto_now_add=True)
    last_modified = models.DateTimeField(auto_now=True)
    last_modified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='modified_grades',
        null=True,
        blank=True
    )
    version = models.PositiveIntegerField("Version", default=1)
    
    class Meta:
        verbose_name = "Note"
        verbose_name_plural = "Notes"
        ordering = ['evaluation', 'student']
        indexes = [
            models.Index(fields=['student', 'evaluation']),
            models.Index(fields=['evaluation', 'score']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'evaluation'],
                name='unique_grade_per_student_evaluation'
            ),
            models.CheckConstraint(
                check=models.Q(score__gte=0),
                name='grade_score_positive'
            ),
        ]

    def __str__(self):
        return f"{self.student} - {self.evaluation}: {self.score}"

    def clean(self):
        """Validation de la note"""
        super().clean()
        
        # Vérifier que la note ne dépasse pas le maximum
        if self.score > self.evaluation.max_score:
            raise ValidationError({
                'score': f"La note ({self.score}) dépasse le maximum autorisé ({self.evaluation.max_score})"
            })
        
        # Vérifier que l'évaluation est publiée
        if not self.evaluation.is_published:
            raise ValidationError("Impossible d'ajouter une note à une évaluation non publiée")

    def save(self, *args, **kwargs):
        """Sauvegarde avec versioning"""
        self.full_clean()
        if self.pk:  # Incrémenter la version seulement si mise à jour
            self.version += 1
        super().save(*args, **kwargs)

class GradeHistory(models.Model):
    """Historique des modifications de notes pour audit"""
    
    grade = models.ForeignKey(
        Grade,
        on_delete=models.CASCADE,
        related_name='history'
    )
    old_score = models.DecimalField(
        "Ancienne note",
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True
    )
    new_score = models.DecimalField(
        "Nouvelle note", 
        max_digits=5,
        decimal_places=2
    )
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        verbose_name="Modifié par"
    )
    changed_at = models.DateTimeField(auto_now_add=True)
    reason = models.TextField("Raison du changement", blank=True)
    ip_address = models.GenericIPAddressField("Adresse IP", null=True, blank=True)
    
    class Meta:
        verbose_name = "Historique de note"
        verbose_name_plural = "Historiques de notes"
        ordering = ['-changed_at']
        indexes = [
            models.Index(fields=['grade', 'changed_at']),
        ]

    def __str__(self):
        return f"{self.grade} modifié le {self.changed_at}"

    def save(self, *args, **kwargs):
        """Validation de l'historique"""
        if self.old_score == self.new_score:
            raise ValidationError("L'ancienne et la nouvelle note sont identiques")
        super().save(*args, **kwargs)  # Appel de la méthode save() de la classe parente