# courses/models.py
from django.db import models

class Section(models.Model):
    name = models.CharField("Nom de la section", max_length=50, unique=True)
    code = models.CharField("Code", max_length=10, unique=True)

    def __str__(self):
        return self.name

class Level(models.Model):
    name = models.CharField("Nom du niveau/classe", max_length=50)
    section = models.ForeignKey(Section, on_delete=models.PROTECT)

    def __str__(self):
        return f"{self.section.name} - {self.name}"

class Option(models.Model):
    name = models.CharField("Nom de l'option", max_length=50)
    code = models.CharField("Code", max_length=10)

    def __str__(self):
        return self.name
        
# Tu peux ajouter tes autres modèles comme Classroom, Course, etc. ici.