from django.db import models
from accounts.models import User
from django.utils import timezone


class Maman(models.Model):
    """Profil complet de la maman avec toutes les informations médicales."""
    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'MAMAN'},
        related_name='maman_profile'
    )

    # Informations personnelles
    date_naissance = models.DateField(null=True, blank=True)
    
    # Mesures physiques
    poids = models.FloatField(help_text="kg")
    taille = models.FloatField(help_text="cm")
    imc = models.FloatField(editable=False, null=True, blank=True)

    # Informations sanguines
    GROUPE_SANGUIN_CHOICES = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    ]
    groupe_sanguin = models.CharField(max_length=3, choices=GROUPE_SANGUIN_CHOICES)
    rhesus = models.CharField(
        max_length=10,
        choices=[('POSITIF', 'Positif'), ('NEGATIF', 'Négatif')],
        default='POSITIF'
    )

    # Historique médical
    antecedents_medicaux = models.TextField(blank=True, help_text="Diabète, hypertension, etc.")
    allergies = models.TextField(blank=True, help_text="Médicaments, aliments, etc.")
    maladies_chroniques = models.TextField(blank=True, help_text="Maladies longue durée")

    # Grossesses précédentes
    nombre_grossesses_precedentes = models.PositiveIntegerField(default=0)
    nombre_accouchements = models.PositiveIntegerField(default=0)
    nombre_fausses_couches = models.PositiveIntegerField(default=0)
    complications_precedentes = models.TextField(blank=True, help_text="Complications lors de grossesses précédentes")

    # Contact d'urgence
    contact_urgence_nom = models.CharField(max_length=100)
    contact_urgence_tel = models.CharField(max_length=20)
    contact_urgence_relation = models.CharField(max_length=50, blank=True, help_text="Époux, parent, etc.")

    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Maman"
        verbose_name_plural = "Mamans"
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        """Calcul automatique de l'IMC."""
        if self.poids and self.taille:
            self.imc = round(self.poids / ((self.taille / 100) ** 2), 2)
        super().save(*args, **kwargs)

    @property
    def age(self):
        """Calcul de l'âge à partir de la date de naissance."""
        if self.date_naissance:
            today = timezone.now().date()
            return today.year - self.date_naissance.year - (
                (today.month, today.day) < (self.date_naissance.month, self.date_naissance.day)
            )
        return None

    @property
    def niveau_risque(self):
        """Évaluation du niveau de risque global."""
        risque = 0
        if self.nombre_fausses_couches > 0:
            risque += 1
        if self.complications_precedentes:
            risque += 2
        if self.antecedents_medicaux:
            risque += 1
        if self.age and (self.age < 18 or self.age > 35):
            risque += 1
        if self.imc and (self.imc < 18.5 or self.imc > 30):
            risque += 1
        return risque

    def __str__(self):
        return f"Maman: {self.user.get_full_name() or self.user.username}"


class Grossesse(models.Model):
    """Suivi d'une grossesse en cours ou passée."""
    
    STATUT_CHOICES = [
        ('EN_COURS', 'En cours'),
        ('TERMINEE', 'Terminée'),
        ('FAUSSE_COUCHE', 'Fausse couche'),
        ('INTERRUPTION', 'Interruption médicale'),
    ]
    
    maman = models.ForeignKey(
        Maman,
        on_delete=models.CASCADE,
        related_name='grossesses'
    )
    
    date_debut = models.DateField(help_text="Date des dernières règles")
    date_accouchement_prevue = models.DateField(null=True, blank=True)
    date_accouchement_reel = models.DateField(null=True, blank=True)
    
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='EN_COURS')
    
    # Informations sur la grossesse
    grossesse_multiple = models.BooleanField(default=False)
    nombre_foetus = models.PositiveIntegerField(default=1)
    
    # Complications
    complications = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Grossesse"
        verbose_name_plural = "Grossesses"
        ordering = ['-date_debut']

    @property
    def semaines_amenorrhee(self):
        """Calcul des semaines d'aménorrhée."""
        if self.statut == 'EN_COURS' and self.date_debut:
            delta = timezone.now().date() - self.date_debut
            return delta.days // 7
        return None

    @property
    def trimestre(self):
        """Déterminer le trimestre actuel."""
        semaines = self.semaines_amenorrhee
        if semaines is None:
            return None
        if semaines <= 14:
            return 1
        elif semaines <= 28:
            return 2
        else:
            return 3

    def save(self, *args, **kwargs):
        """Calcul automatique de la date d'accouchement prévue (40 semaines)."""
        if self.date_debut and not self.date_accouchement_prevue:
            from datetime import timedelta
            self.date_accouchement_prevue = self.date_debut + timedelta(weeks=40)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Grossesse de {self.maman} - {self.statut}"
