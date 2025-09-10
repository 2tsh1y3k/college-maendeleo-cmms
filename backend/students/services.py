# backend/students/services.py
from django.db.models import Avg, Count, Q
from django.db import transaction
from .models import Grade, Evaluation

class GradeService:
    """Service métier pour les opérations sur les notes"""
    
    @staticmethod
    @transaction.atomic
    def enter_grade(student, evaluation, score, entered_by, comments=""):
        """Entrée sécurisée d'une note avec historique"""
        grade, created = Grade.objects.get_or_create(
            student=student,
            evaluation=evaluation,
            defaults={
                'score': score,
                'comments': comments,
                'entered_by': entered_by
            }
        )
        
        if not created:
            # Créer l'entrée d'historique avant modification
            GradeHistory.objects.create(
                grade=grade,
                old_score=grade.score,
                new_score=score,
                changed_by=entered_by,
                reason=f"Modification: {comments}" if comments else "Modification de note"
            )
            grade.score = score
            grade.comments = comments
            grade.last_modified_by = entered_by
            grade.save()
        
        return grade

    @staticmethod
    def get_class_statistics(evaluation_id):
        """Statistiques complètes d'une évaluation"""
        stats = Grade.objects.filter(evaluation_id=evaluation_id).aggregate(
            average=Avg('score'),
            count=Count('id'),
            max_score=Max('score'),
            min_score=Min('score')
        )
        return stats

    @staticmethod
    def get_student_progress(student_id, course_id=None):
        """Progression détaillée d'un étudiant"""
        query = Q(student_id=student_id)
        if course_id:
            query &= Q(evaluation__course_id=course_id)
            
        return Grade.objects.filter(query).select_related(
            'evaluation', 'evaluation__course'
        ).order_by('evaluation__evaluation_date')
    
class CongoleseGradeService:
    """Service spécialisé pour le système éducatif congolais"""
    
    @staticmethod
    def calculer_moyenne_cours(student_id, course_id, period_id):
        """
        Calcule la moyenne d'un cours selon système congolais
        Formule: (Total points obtenus / Total points maximaux) × Maxima période
        """
        grades = Grade.objects.filter(
            student_id=student_id,
            evaluation__course_id=course_id,
            evaluation__academic_period_id=period_id
        ).select_related('evaluation')
        
        if not grades:
            return 0
        
        total_obtenu = sum(grade.score for grade in grades)
        total_maximal = sum(grade.evaluation.max_score for grade in grades)
        
        if total_maximal == 0:
            return 0
            
        course = Course.objects.get(id=course_id)
        pourcentage = (total_obtenu / total_maximal) * 100
        moyenne_ponderee = (pourcentage * course.maxima_periode) / 100
        
        # Arrondi selon règles congolaises
        return round(moyenne_ponderee, 1)

    @staticmethod
    def calculer_moyenne_generale(student_id, period_id):
        """
        Calcule la moyenne générale selon système congolais
        Formule: (Σ(Moyenne cours × Coefficient) / Σ(Maxima période × Coefficient)) × 100
        """
        student = Student.objects.get(id=student_id)
        period = AcademicPeriod.objects.get(id=period_id)
        
        # Cours suivis par l'étudiant cette période
        courses = Course.objects.filter(
            grade__student=student,
            grade__evaluation__academic_period=period
        ).distinct()
        
        total_points_ponderes = 0
        total_maxima_ponderes = 0
        
        for course in courses:
            moyenne_cours = CongoleseGradeService.calculer_moyenne_cours(
                student_id, course.id, period_id
            )
            total_points_ponderes += moyenne_cours * course.coefficient
            total_maxima_ponderes += course.maxima_periode * course.coefficient
        
        if total_maxima_ponderes == 0:
            return 0
            
        return round((total_points_ponderes / total_maxima_ponderes) * 100, 2)

    @staticmethod
    def generer_decision_passage(student_id, year):
        """
        Génère la décision de passage selon règles congolaises
        - ≥ 50%: Passage
        - 48-50%: Repêchage  
        - < 48%: Redoublement
        """
        moyenne_generale = CongoleseGradeService.calculer_moyenne_annuelle(student_id, year)

        if moyenne_generale >= 50:
            return 'PASSAGE', moyenne_generale
        elif moyenne_generale >= 48:
            return 'REPECHAGE', moyenne_generale
        else:
            return 'REDOUBLEMENT', moyenne_generale