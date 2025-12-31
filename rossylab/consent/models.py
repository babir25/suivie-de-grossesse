from django.db import models
from accounts.models import User
from mamans.models import Maman
from django.utils import timezone
import hashlib
import uuid


class TypeConsentement(models.Model):
    """Types de consentements disponibles."""
    
    code = models.CharField(max_length=50, unique=True)
    nom = models.CharField(max_length=200)
    description = models.TextField()
    version = models.CharField(max_length=20, default='1.0')
    
    # Document légal
    contenu_legal = models.TextField(help_text="Texte complet du consentement")
    
    # Métadonnées
    obligatoire = models.BooleanField(default=False)
    actif = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Type de consentement"
        verbose_name_plural = "Types de consentements"
        ordering = ['nom']

    def __str__(self):
        return f"{self.nom} (v{self.version})"


class Consentement(models.Model):
    """Consentements électroniques signés par les utilisateurs."""
    
    STATUT_CHOICES = [
        ('EN_ATTENTE', 'En attente'),
        ('SIGNE', 'Signé'),
        ('REFUSE', 'Refusé'),
        ('REVOQUE', 'Révoqué'),
        ('EXPIRE', 'Expiré'),
    ]
    
    # Identifiant unique
    identifiant = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    
    # Utilisateur concerné
    utilisateur = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='consentements'
    )
    maman = models.ForeignKey(
        Maman,
        on_delete=models.CASCADE,
        related_name='consentements',
        null=True,
        blank=True
    )
    
    # Type et contenu
    type_consentement = models.ForeignKey(
        TypeConsentement,
        on_delete=models.PROTECT,
        related_name='consentements'
    )
    version_signee = models.CharField(max_length=20)
    
    # Signature
    statut = models.CharField(max_length=15, choices=STATUT_CHOICES, default='EN_ATTENTE')
    date_signature = models.DateTimeField(null=True, blank=True)
    signature_electronique = models.CharField(max_length=256, blank=True)
    
    # Informations de contexte
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    # Révocation
    date_revocation = models.DateTimeField(null=True, blank=True)
    motif_revocation = models.TextField(blank=True)
    
    # Expiration
    date_expiration = models.DateField(null=True, blank=True)
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Consentement"
        verbose_name_plural = "Consentements"
        ordering = ['-date_signature']
        unique_together = ['utilisateur', 'type_consentement', 'version_signee']

    def generer_signature(self, donnees_supplementaires=''):
        """Génère une signature électronique unique."""
        data = f"{self.identifiant}{self.utilisateur.id}{self.type_consentement.id}{timezone.now().isoformat()}{donnees_supplementaires}"
        return hashlib.sha256(data.encode()).hexdigest()

    def signer(self, ip_address=None, user_agent=''):
        """Signe le consentement."""
        self.statut = 'SIGNE'
        self.date_signature = timezone.now()
        self.version_signee = self.type_consentement.version
        self.ip_address = ip_address
        self.user_agent = user_agent
        self.signature_electronique = self.generer_signature()
        self.save()
        
        # Créer une entrée dans l'historique
        HistoriqueConsentement.objects.create(
            consentement=self,
            action='SIGNATURE',
            details=f"Consentement signé depuis {ip_address}"
        )

    def revoquer(self, motif=''):
        """Révoque le consentement."""
        self.statut = 'REVOQUE'
        self.date_revocation = timezone.now()
        self.motif_revocation = motif
        self.save()
        
        HistoriqueConsentement.objects.create(
            consentement=self,
            action='REVOCATION',
            details=motif
        )

    def refuser(self):
        """Refuse le consentement."""
        self.statut = 'REFUSE'
        self.save()
        
        HistoriqueConsentement.objects.create(
            consentement=self,
            action='REFUS',
            details="Consentement refusé par l'utilisateur"
        )

    @property
    def est_valide(self):
        """Vérifie si le consentement est valide."""
        if self.statut != 'SIGNE':
            return False
        if self.date_expiration and self.date_expiration < timezone.now().date():
            return False
        return True

    def __str__(self):
        return f"{self.type_consentement.nom} - {self.utilisateur.username} ({self.statut})"


class HistoriqueConsentement(models.Model):
    """Historique des actions sur les consentements (traçabilité)."""
    
    ACTION_CHOICES = [
        ('CREATION', 'Création'),
        ('SIGNATURE', 'Signature'),
        ('REFUS', 'Refus'),
        ('REVOCATION', 'Révocation'),
        ('MODIFICATION', 'Modification'),
        ('CONSULTATION', 'Consultation'),
    ]
    
    consentement = models.ForeignKey(
        Consentement,
        on_delete=models.CASCADE,
        related_name='historique'
    )
    
    action = models.CharField(max_length=15, choices=ACTION_CHOICES)
    details = models.TextField(blank=True)
    date_action = models.DateTimeField(default=timezone.now)
    
    # Utilisateur qui a effectué l'action (peut être différent du signataire)
    effectue_par = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='actions_consentement'
    )

    class Meta:
        verbose_name = "Historique de consentement"
        verbose_name_plural = "Historique des consentements"
        ordering = ['-date_action']

    def __str__(self):
        return f"{self.action} - {self.consentement}"


class DocumentLegal(models.Model):
    """Documents légaux (CGU, politique de confidentialité, etc.)"""
    
    TYPE_CHOICES = [
        ('CGU', 'Conditions Générales d\'Utilisation'),
        ('CONFIDENTIALITE', 'Politique de Confidentialité'),
        ('COOKIES', 'Politique des Cookies'),
        ('DONNEES', 'Traitement des Données Médicales'),
        ('AUTRE', 'Autre'),
    ]
    
    type_document = models.CharField(max_length=20, choices=TYPE_CHOICES)
    titre = models.CharField(max_length=200)
    contenu = models.TextField()
    version = models.CharField(max_length=20)
    
    # Dates
    date_effet = models.DateField()
    date_creation = models.DateTimeField(auto_now_add=True)
    
    # État
    actif = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Document légal"
        verbose_name_plural = "Documents légaux"
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.titre} (v{self.version})"
