from django.db import models
from django.contrib.auth.models import User

class JobOffer(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    requirements = models.TextField(help_text="List of required skills or qualifications")
    posted_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    phase1_threshold = models.FloatField(
       default=0.0,
       help_text="Seuil min (%) pour le 1er tri (0–100)"
    )
    phase1_top_k    = models.PositiveIntegerField(
       default=50,
       help_text="Nb max de candidats à présélectionner (phase 1)"
    )
    phase2_threshold = models.FloatField(
       default=0.0,
       help_text="Seuil min (%) pour le tri CV (phase 2)"
    )
    phase2_top_k    = models.PositiveIntegerField(
       default=20,
       help_text="Nb max de candidats à garder après tri CV (phase 2)"
    )
    EXPERIENCE_CHOICES = [
    ('1-5', '1-5 ans'),
    ('6-10', '6-10 ans'),
    ('10+', '10+ ans'),
    ]

    min_experience_years = models.CharField(
        max_length=4,
        choices=EXPERIENCE_CHOICES,
        default='1-5',
        help_text="Nombre d’années d’expérience minimum requis"
    )

   
    def __str__(self):
        return self.title
    

DIPLOME_CHOICES = [
    ('Bachelor', 'Bachelor'),
    ('Master of Business Administration', 'Master of Business Administration'),
    ('Doctorat', 'Doctorat'),
    ('Ingénieur dEtat', 'Ingénieur dEtat'),
    ('Master Sciences et Techniques', 'Master Sciences et Techniques'),
    ('Master Recherche', 'Master Recherche'),
    ('Master Spécialisé', 'Master Spécialisé'),
    ('Licence Sciences et Techniques', 'Licence Sciences et Techniques'),
    ('Licence Professionnelle', 'Licence Professionnelle'),
    ('Licence Fondamentale', 'Licence Fondamentale'),
    ('Diplôme de Technicien', 'Diplôme de Technicien'),
    ('Diplôme de Technicien Spécialisé', 'Diplôme de Technicien Spécialisé'),
    ('Brevet de Technicien Supérieur', 'Brevet de Technicien Supérieur'),
    ('Diplôme universitaire de Technologie', 'Diplôme universitaire de Technologie'),
    ('Diplôme d’Etudes Universitaires Scientifiques et Techniques',
     'Diplôme d’Etudes Universitaires Scientifiques et Techniques'),
    ('Diplôme detudes universitaires générales', 'Diplôme detudes universitaires générales'),
    ('Baccalauréat', 'Baccalauréat'),
]


class CandidateApplication(models.Model):
    job = models.ForeignKey(JobOffer, on_delete=models.CASCADE, related_name='applications')
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    experience = models.TextField(help_text="Describe your previous experience")
    education = models.CharField(
        max_length=80,
        choices=DIPLOME_CHOICES,
        help_text="Sélectionnez votre diplôme le plus élevé"
    )
    skills = models.TextField(help_text="Comma-separated list of skills")
    submitted_at = models.DateTimeField(auto_now_add=True)
    resume = models.FileField(upload_to='resumes/')  # for uploaded CVs
    cover_letter = models.TextField(blank=True, null=True)
    EXPERIENCE_CHOICES = [
    ('1-5', '1-5 ans'),
    ('6-10', '6-10 ans'),
    ('10+', '10+ ans'),
    ]

    years_experience = models.CharField(
        max_length=4,
        choices=EXPERIENCE_CHOICES,
        default='1-5',
        help_text="Nombre d’années d’expérience minimum requis"
    )


    match_score = models.FloatField(default=0)  # To be calculated later by AI

    def __str__(self):
        return f"{self.full_name} - {self.job.title}"

from django.core.validators import MinValueValidator, MaxValueValidator

class CVAnalysis(models.Model):
    application = models.OneToOneField(
        CandidateApplication,
        on_delete=models.CASCADE,
        related_name='analysis'
    )
    score = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(5), MaxValueValidator(100)],
        help_text="Score LLM entre 5 et 100"
    )
    strengths = models.JSONField(help_text="Liste des points forts")
    gap = models.TextField(help_text="Valeur temporaire avant nettoyage")
    analyzed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Analysis for {self.application.full_name} ({self.score}%)"