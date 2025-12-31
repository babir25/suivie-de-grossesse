from django.db import models
from mamans.models import Maman
from accounts.models import User
from django.utils import timezone


class Alerte(models.Model):
    """Système d'alertes pour les urgences et anomalies."""
    
    NIVEAU_CHOICES = [
        ('MODERE', 'Modéré'),
        ('URGENT', 'Urgent'),
        ('CRITIQUE', 'Critique'),
    ]
    
    TYPE_CHOICES = [
        ('SANTE', 'Santé'),
        ('RDV', 'Rendez-vous'),
        ('MEDICAMENT', 'Médicament'),
        ('EXAMEN', 'Examen'),
        ('AUTRE', 'Autre'),
    ]

    maman = models.ForeignKey(
        Maman, 
        on_delete=models.CASCADE, 
        related_name='alertes'
    )
    suivi = models.ForeignKey(
        'followup.SuiviMensuel', 
        on_delete=models.CASCADE, 
        related_name='alertes',
        null=True,
        blank=True
    )
    
    type_alerte = models.CharField(max_length=15, choices=TYPE_CHOICES, default='SANTE')
    niveau = models.CharField(max_length=10, choices=NIVEAU_CHOICES)
    message = models.TextField()
    
    # Gestion de l'alerte
    date_creation = models.DateTimeField(default=timezone.now)
    vue_par_maman = models.BooleanField(default=False)
    vue_par_medecin = models.BooleanField(default=False)
    traitee = models.BooleanField(default=False)
    date_traitement = models.DateTimeField(null=True, blank=True)
    traitement_notes = models.TextField(blank=True)
    
    # Qui a traité l'alerte
    traitee_par = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='alertes_traitees'
    )

    class Meta:
        verbose_name = "Alerte"
        verbose_name_plural = "Alertes"
        ordering = ['-date_creation']

    @property
    def est_active(self):
        """Vérifie si l'alerte est toujours active."""
        return not self.traitee

    @property
    def couleur_niveau(self):
        """Retourne la couleur associée au niveau."""
        colors = {
            'MODERE': '#f39c12',    # Orange
            'URGENT': '#e74c3c',    # Rouge
            'CRITIQUE': '#9b59b6',  # Violet
        }
        return colors.get(self.niveau, '#3498db')

    def marquer_vue_maman(self):
        """Marque l'alerte comme vue par la maman."""
        self.vue_par_maman = True
        self.save()

    def marquer_vue_medecin(self):
        """Marque l'alerte comme vue par le médecin."""
        self.vue_par_medecin = True
        self.save()

    def traiter(self, user, notes=''):
        """Marque l'alerte comme traitée."""
        self.traitee = True
        self.date_traitement = timezone.now()
        self.traitee_par = user
        self.traitement_notes = notes
        self.save()

    def __str__(self):
        return f"Alerte {self.niveau} - {self.maman} ({self.date_creation.strftime('%d/%m/%Y')})"


class Notification(models.Model):
    """Notifications push pour les utilisateurs."""
    
    TYPE_CHOICES = [
        ('ALERTE', 'Nouvelle alerte'),
        ('RDV', 'Rappel de rendez-vous'),

        ('SUIVI', 'Rappel de suivi'),
        ('SYSTEME', 'Notification système'),
    ]
    
    destinataire = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    
    type_notification = models.CharField(max_length=15, choices=TYPE_CHOICES)
    titre = models.CharField(max_length=200)
    contenu = models.TextField()
    
    # Lien vers l'objet concerné
    alerte = models.ForeignKey(Alerte, on_delete=models.CASCADE, null=True, blank=True)
    
    # État
    lue = models.BooleanField(default=False)
    date_creation = models.DateTimeField(default=timezone.now)
    date_lecture = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ['-date_creation']

    def marquer_lue(self):
        """Marque la notification comme lue."""
        if not self.lue:
            self.lue = True
            self.date_lecture = timezone.now()
            self.save()

    def __str__(self):
        return f"{self.titre} - {self.destinataire.username}"


class HistoriqueAlerte(models.Model):
    """Historique des actions sur les alertes."""
    
    ACTION_CHOICES = [
        ('CREATION', 'Création'),
        ('VUE', 'Vue'),
        ('TRAITEMENT', 'Traitement'),
        ('ESCALADE', 'Escalade'),
        ('FERMETURE', 'Fermeture'),
    ]
    
    alerte = models.ForeignKey(
        Alerte,
        on_delete=models.CASCADE,
        related_name='historique'
    )
    
    action = models.CharField(max_length=15, choices=ACTION_CHOICES)
    utilisateur = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    details = models.TextField(blank=True)
    date_action = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Historique d'alerte"
        verbose_name_plural = "Historique des alertes"
        ordering = ['-date_action']

    def __str__(self):
        return f"{self.action} - Alerte {self.alerte.id}"