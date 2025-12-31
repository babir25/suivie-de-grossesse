from django.db import models
from accounts.models import User
from mamans.models import Maman
from django.utils import timezone


class Medecin(models.Model):
    """Profil complet du médecin."""
    
    SPECIALITE_CHOICES = [
        ('GENERALISTE', 'Médecin généraliste'),
        ('GYNECOLOGUE', 'Gynécologue-Obstétricien'),
        ('SAGE_FEMME', 'Sage-femme'),
        ('PEDIATRE', 'Pédiatre'),
        ('ENDOCRINOLOGUE', 'Endocrinologue'),
        ('CARDIOLOGUE', 'Cardiologue'),
    ]
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'MEDECIN'},
        related_name='medecin_profile'
    )
    
    specialite = models.CharField(max_length=20, choices=SPECIALITE_CHOICES)
    numero_ordre = models.CharField(max_length=50, unique=True, help_text="Numéro d'ordre des médecins")
    telephone = models.CharField(max_length=20)
    adresse_cabinet = models.TextField(blank=True)
    
    # Horaires et disponibilité
    horaires_disponibilite = models.TextField(blank=True, help_text="Jours et heures de consultation")
    
    # Patients suivis
    patients = models.ManyToManyField(
        Maman,
        related_name='medecins',
        blank=True
    )
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Médecin"
        verbose_name_plural = "Médecins"
        ordering = ['user__last_name', 'user__first_name']

    @property
    def nombre_patients(self):
        """Nombre de patients suivis."""
        return self.patients.count()

    @property
    def alertes_non_lues(self):
        """Nombre d'alertes non lues pour ses patients."""
        from alerts.models import Alerte
        return Alerte.objects.filter(
            maman__in=self.patients.all(),
            vue_par_medecin=False
        ).count()

    def __str__(self):
        return f"Dr. {self.user.get_full_name() or self.user.username} ({self.get_specialite_display()})"


class Intervention(models.Model):
    """Historique des interventions et conseils du médecin."""
    
    TYPE_CHOICES = [
        ('CONSULTATION', 'Consultation'),
        ('PRESCRIPTION', 'Prescription'),
        ('CONSEIL', 'Conseil'),
        ('EXAMEN', 'Examen'),
        ('HOSPITALISATION', 'Hospitalisation'),
        ('URGENCE', 'Intervention d\'urgence'),
    ]
    
    medecin = models.ForeignKey(
        Medecin,
        on_delete=models.CASCADE,
        related_name='interventions'
    )
    maman = models.ForeignKey(
        Maman,
        on_delete=models.CASCADE,
        related_name='interventions'
    )
    
    type_intervention = models.CharField(max_length=20, choices=TYPE_CHOICES)
    date_intervention = models.DateTimeField(default=timezone.now)
    description = models.TextField()
    recommandations = models.TextField(blank=True)
    
    # Documents joints
    document = models.FileField(upload_to='interventions/', blank=True, null=True)
    
    # Suivi
    suivi_requis = models.BooleanField(default=False)
    date_suivi_prevu = models.DateField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Intervention"
        verbose_name_plural = "Interventions"
        ordering = ['-date_intervention']

    def __str__(self):
        return f"{self.get_type_intervention_display()} - {self.maman} par {self.medecin}"


class RendezVous(models.Model):
    """Gestion des rendez-vous."""
    
    STATUT_CHOICES = [
        ('PLANIFIE', 'Planifié'),
        ('CONFIRME', 'Confirmé'),
        ('ANNULE', 'Annulé'),
        ('TERMINE', 'Terminé'),
        ('ABSENT', 'Patient absent'),
    ]
    
    medecin = models.ForeignKey(
        Medecin,
        on_delete=models.CASCADE,
        related_name='rendez_vous'
    )
    maman = models.ForeignKey(
        Maman,
        on_delete=models.CASCADE,
        related_name='rendez_vous'
    )
    
    date_heure = models.DateTimeField()
    duree_minutes = models.PositiveIntegerField(default=30)
    motif = models.CharField(max_length=200)
    notes = models.TextField(blank=True)
    
    statut = models.CharField(max_length=15, choices=STATUT_CHOICES, default='PLANIFIE')
    
    # Rappels
    rappel_envoye = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Rendez-vous"
        verbose_name_plural = "Rendez-vous"
        ordering = ['date_heure']

    @property
    def is_upcoming(self):
        """Vérifie si le RDV est à venir."""
        return self.date_heure > timezone.now() and self.statut in ['PLANIFIE', 'CONFIRME']

    def __str__(self):
        return f"RDV {self.maman} avec {self.medecin} le {self.date_heure.strftime('%d/%m/%Y %H:%M')}"
