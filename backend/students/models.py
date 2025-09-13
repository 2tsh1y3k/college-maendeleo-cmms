import re
from django.db import models, transaction
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.conf import settings
from django.utils import timezone

from courses.models import SchoolSection, SubSection, Option
from core.models import AcademicYear, AcademicPeriod


# ==================== UTILITAIRES ====================

class MatriculeSequence(models.Model):
    """Gère le dernier numéro de matricule par préfixe (évite les collisions en cas d'inscriptions simultanées)."""
    prefix = models.CharField(max_length=20, unique=True)
    last_number = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.prefix}-{self.last_number}"

    @classmethod
    def get_next_matricule(cls, section_code, option_code=None):
        """Retourne un nouveau matricule atomiquement (safe même avec plusieurs utilisateurs)."""
        prefix = section_code[0].upper()
        if option_code:
            prefix = f"{prefix}{option_code}"

        with transaction.atomic():
            seq, _ = cls.objects.select_for_update().get_or_create(prefix=prefix)
            seq.last_number += 1
            seq.save()
            return f"{prefix}{str(seq.last_number).zfill(3)}"


# ==================== PERSONNES ====================

class Person(models.Model):
    """Personne de référence (parent, tuteur, etc.)."""
    GENDER_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]

    last_name = models.CharField("Nom", max_length=100)
    post_name = models.CharField("Post-nom", max_length=100, blank=True)
    first_name = models.CharField("Prénom", max_length=100)
    gender = models.CharField("Sexe", max_length=1, choices=GENDER_CHOICES)

    phone_numbers = models.JSONField("Numéros de téléphone", default=list)
    email = models.EmailField("Adresse email", blank=True)
    profession = models.CharField("Profession", max_length=100, blank=True)
    address = models.TextField("Adresse", blank=True)

    is_alive = models.BooleanField("Est en vie", default=True)

    class Meta:
        verbose_name = "Personne"
        verbose_name_plural = "Personnes"
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.last_name} {self.post_name} {self.first_name}".strip()


class ParentStudentRelation(models.Model):
    """Lien parent ↔ étudiant"""
    RELATION_TYPES = [
        ('FATHER', 'Père'),
        ('MOTHER', 'Mère'),
        ('STEPFATHER', 'Beau-père'),
        ('STEPMOTHER', 'Belle-mère'),
        ('OTHER', 'Autre'),
    ]
    parent = models.ForeignKey(Person, on_delete=models.CASCADE, verbose_name="Parent")
    student = models.ForeignKey("Student", on_delete=models.CASCADE, verbose_name="Étudiant")
    relation_type = models.CharField("Type de relation", max_length=20, choices=RELATION_TYPES)
    is_legal_guardian = models.BooleanField("Est tuteur légal", default=False)

    class Meta:
        unique_together = ['parent', 'student']
        verbose_name = "Relation parent-étudiant"
        verbose_name_plural = "Relations parent-étudiant"

    def __str__(self):
        return f"{self.parent} - {self.student} ({self.get_relation_type_display()})"


class Guardian(models.Model):
    """Responsable financier (peut être un parent ou une autre personne)."""
    RELATION_CHOICES = [
        ('PARENT', 'Parent'),
        ('UNCLE', 'Oncle/Tante'),
        ('GRANDPARENT', 'Grand-parent'),
        ('SIBLING', 'Frère/Sœur'),
        ('OTHER', 'Autre'),
    ]

    student = models.ForeignKey("Student", on_delete=models.CASCADE, related_name="guardians", verbose_name="Étudiant")
    person = models.ForeignKey(Person, on_delete=models.CASCADE, verbose_name="Personne")
    relation_to_student = models.CharField("Lien avec l'élève", max_length=20, choices=RELATION_CHOICES)
    other_relation = models.CharField("Autre lien", max_length=100, blank=True)

    class Meta:
        verbose_name = "Tuteur financier"
        verbose_name_plural = "Tuteurs financiers"

    def __str__(self):
        return f"{self.person} ({self.get_relation_to_student_display()})"


# ==================== ETUDIANT ====================

class Student(models.Model):
    """Profil complet d'un étudiant."""
    GENDER_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]
    RELIGION_CHOICES = [
        ('CATHOLIC', 'Catholique'),
        ('PROTESTANT', 'Protestant'),
        ('MUSLIM', 'Musulman'),
        ('KIMBANGU', 'Kimbanguiste'),
        ('OTHER', 'Autre'),
        ('NONE', 'Aucune'),
    ]
    TRANSPORT_CHOICES = [
        ('WALK', 'À pied'),
        ('BICYCLE', 'Vélo'),
        ('MOTORBIKE', 'Moto'),
        ('CAR', 'Voiture privée'),
        ('BUS', 'Bus scolaire'),
        ('OTHER', 'Autre'),
    ]

    # Identité
    last_name = models.CharField("Nom", max_length=100)
    post_name = models.CharField("Post-nom", max_length=100, blank=True)
    first_name = models.CharField("Prénom", max_length=100)
    gender = models.CharField("Sexe", max_length=1, choices=GENDER_CHOICES)
    birth_date = models.DateField("Date de naissance")
    birth_place = models.CharField("Lieu de naissance", max_length=100)
    nationality = models.CharField("Nationalité", max_length=50, default="Congolaise")

    province_origin = models.CharField("Province d'origine", max_length=50, blank=True)
    territory_origin = models.CharField("Territoire d'origine", max_length=50, blank=True)
    current_address = models.TextField("Adresse actuelle", blank=True)

    religion = models.CharField("Religion", max_length=20, choices=RELIGION_CHOICES, default="NONE")
    transport_mode = models.CharField("Moyen de déplacement", max_length=20, choices=TRANSPORT_CHOICES, blank=True)

    photo = models.ImageField("Photo d'identité", upload_to="students/photos/", blank=True, null=True)

    # Académique
    student_id = models.CharField("Matricule", max_length=20, unique=True)
    section = models.ForeignKey(SchoolSection, on_delete=models.PROTECT, verbose_name="Section")
    sub_section = models.ForeignKey(SubSection, on_delete=models.PROTECT, null=True, blank=True, verbose_name="Sous-section")
    option = models.ForeignKey(Option, on_delete=models.PROTECT, null=True, blank=True, verbose_name="Option")

    enrollment_date = models.DateField("Date d'inscription", auto_now_add=True)
    is_active = models.BooleanField("Actif", default=True)

    # Notes internes
    admin_notes = models.TextField("Notes internes", blank=True)

    class Meta:
        verbose_name = "Étudiant"
        verbose_name_plural = "Étudiants"
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return self.get_full_name()

    def get_full_name(self):
        return f"{self.last_name} {self.post_name} {self.first_name}".strip()

    def save(self, *args, **kwargs):
        if not self.student_id:
            option_code = self.option.code if self.option else None
            self.student_id = MatriculeSequence.get_next_matricule(self.section.code, option_code)
        super().save(*args, **kwargs)


# ==================== MODULES ANNEXES ====================

class StudentDocument(models.Model):
    """Documents scolaires liés à l'élève."""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="documents")
    document_type = models.CharField("Type de document", max_length=100)
    file = models.FileField("Fichier", upload_to="students/documents/")
    year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    description = models.TextField("Description", blank=True)

    def __str__(self):
        return f"{self.document_type} - {self.student}"


class Health(models.Model):
    """État de santé de l'élève."""
    student = models.OneToOneField(Student, on_delete=models.CASCADE, related_name="health")
    vision = models.CharField("Vision", max_length=100, blank=True)
    hearing = models.CharField("Audition", max_length=100, blank=True)
    mobility = models.CharField("Mobilité", max_length=100, blank=True)
    allergies = models.TextField("Allergies", blank=True)
    chronic_conditions = models.TextField("Conditions chroniques", blank=True)
    notes = models.TextField("Observations", blank=True)

    def __str__(self):
        return f"Santé - {self.student}"


class AdmissionTest(models.Model):
    """Résultats du test d'admission."""
    student = models.OneToOneField(Student, on_delete=models.CASCADE, related_name="admission_test")
    test_date = models.DateField("Date du test")
    score_raw = models.DecimalField("Score obtenu", max_digits=5, decimal_places=2)
    max_score = models.DecimalField("Score maximum", max_digits=5, decimal_places=2, default=100)
    level_suggested = models.CharField("Niveau suggéré", max_length=100)
    notes = models.TextField("Notes du jury", blank=True)

    def __str__(self):
        return f"Admission - {self.student}"
