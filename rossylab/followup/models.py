from django.db import models
from mamans.models import Maman, Grossesse
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver


class SuiviMensuel(models.Model):
    """Suivi mensuel complet de la maman."""
    
    maman = models.ForeignKey(
        Maman,
        on_delete=models.CASCADE,
        related_name='suivis'
    )
    grossesse = models.ForeignKey(
        Grossesse,
        on_delete=models.CASCADE,
        related_name='suivis',
        null=True,
        blank=True
    )
    date_suivi = models.DateField(default=timezone.now)

    # Données mesurables
    poids = models.FloatField(help_text="kg")
    taille = models.FloatField(help_text="cm")
    imc = models.FloatField(editable=False, null=True, blank=True)

    # Tension artérielle
    tension_systolique = models.PositiveIntegerField(help_text="mmHg")
    tension_diastolique = models.PositiveIntegerField(help_text="mmHg")

    # Glycémie
    glycemie_jeune = models.FloatField(help_text="g/L")
    glycemie_post_prandiale = models.FloatField(help_text="g/L", null=True, blank=True)

    # Autres mesures
    oedemes = models.BooleanField(default=False, help_text="Présence d'œdèmes/rétention d'eau")
    hemoglobine = models.FloatField(help_text="g/dL")
    proteinurie = models.FloatField(null=True, blank=True, help_text="g/24h")
    
    # Échographie (si disponible)
    echographie_faite = models.BooleanField(default=False)
    crl = models.FloatField(blank=True, null=True, help_text="Longueur cranio-caudale (mm)")
    poids_fetal = models.FloatField(blank=True, null=True, help_text="Poids fœtal estimé (g)")
    bpm_foetal = models.PositiveIntegerField(blank=True, null=True, help_text="Battements par minute")
    quantite_liquide_amniotique = models.CharField(
        max_length=20,
        choices=[
            ('NORMAL', 'Normal'),
            ('OLIGOAMNIOS', 'Oligoamnios'),
            ('POLYHYDRAMNIOS', 'Polyhydramnios'),
        ],
        blank=True,
        null=True
    )

    # Symptômes divers
    douleur = models.BooleanField(default=False)
    localisation_douleur = models.CharField(max_length=100, blank=True)
    fatigue = models.BooleanField(default=False)
    nausees = models.BooleanField(default=False)
    vomissements = models.BooleanField(default=False)
    maux_tete = models.BooleanField(default=False)
    troubles_visuels = models.BooleanField(default=False)
    saignements = models.BooleanField(default=False)
    contractions = models.BooleanField(default=False)

    # Score de risque automatique
    score_risque = models.FloatField(editable=False, default=0)
    
    # Niveau de risque calculé
    NIVEAU_RISQUE_CHOICES = [
        ('FAIBLE', 'Faible'),
        ('MODERE', 'Modéré'),
        ('ELEVE', 'Élevé'),
        ('CRITIQUE', 'Critique'),
    ]
    niveau_risque = models.CharField(max_length=10, choices=NIVEAU_RISQUE_CHOICES, editable=False, default='FAIBLE')

    # Notes et observations
    notes_maman = models.TextField(blank=True, help_text="Notes de la maman")
    notes_medecin = models.TextField(blank=True, help_text="Observations du médecin")

    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Suivi mensuel"
        verbose_name_plural = "Suivis mensuels"
        ordering = ['-date_suivi']

    def calculer_score_risque(self):
        """Calcul détaillé du score de risque."""
        score = 0
        details = []

        # Tension artérielle
        if self.tension_systolique >= 160 or self.tension_diastolique >= 110:
            score += 5
            details.append("Tension artérielle sévère")
        elif self.tension_systolique >= 140 or self.tension_diastolique >= 90:
            score += 3
            details.append("Hypertension")

        # Glycémie
        if self.glycemie_jeune > 1.26:
            score += 4
            details.append("Diabète gestationnel probable")
        elif self.glycemie_jeune > 1.05:
            score += 2
            details.append("Glycémie élevée à jeun")

        if self.glycemie_post_prandiale and self.glycemie_post_prandiale > 1.4:
            score += 2
            details.append("Glycémie post-prandiale élevée")

        # Hémoglobine (anémie)
        if self.hemoglobine < 7:
            score += 5
            details.append("Anémie sévère")
        elif self.hemoglobine < 10:
            score += 3
            details.append("Anémie modérée")
        elif self.hemoglobine < 11:
            score += 1
            details.append("Anémie légère")

        # Protéinurie (prééclampsie)
        if self.proteinurie and self.proteinurie >= 0.3:
            score += 4
            details.append("Protéinurie significative")

        # Symptômes d'alerte
        if self.oedemes:
            score += 1
            details.append("Œdèmes")
        if self.troubles_visuels:
            score += 3
            details.append("Troubles visuels")
        if self.maux_tete and (self.tension_systolique >= 140 or self.tension_diastolique >= 90):
            score += 2
            details.append("Céphalées avec hypertension")
        if self.saignements:
            score += 4
            details.append("Saignements vaginaux")
        if self.contractions:
            score += 2
            details.append("Contractions")

        # Symptômes généraux
        symptomes_count = sum([self.douleur, self.fatigue, self.nausees, self.vomissements])
        if symptomes_count >= 3:
            score += 1
            details.append("Multiples symptômes")

        return score, details

    def determiner_niveau_risque(self, score):
        """Détermine le niveau de risque basé sur le score."""
        if score >= 8:
            return 'CRITIQUE'
        elif score >= 5:
            return 'ELEVE'
        elif score >= 2:
            return 'MODERE'
        return 'FAIBLE'

    def save(self, *args, **kwargs):
        """Calcul automatique de l'IMC et du score de risque."""
        # Calcul IMC
        if self.poids and self.taille:
            self.imc = round(self.poids / ((self.taille / 100) ** 2), 2)

        # Calcul du score de risque
        score, _ = self.calculer_score_risque()
        self.score_risque = score
        self.niveau_risque = self.determiner_niveau_risque(score)

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Suivi {self.date_suivi} - {self.maman} (Risque: {self.niveau_risque})"


@receiver(post_save, sender=SuiviMensuel)
def generer_alertes_automatiques(sender, instance, created, **kwargs):
    """Génère automatiquement des alertes basées sur le suivi."""
    if not created:
        return
    
    from alerts.models import Alerte
    
    score, details = instance.calculer_score_risque()
    
    # Générer des alertes selon le niveau de risque
    if score >= 8:
        niveau = 'CRITIQUE'
    elif score >= 5:
        niveau = 'URGENT'
    elif score >= 2:
        niveau = 'MODERE'
    else:
        return  # Pas d'alerte pour risque faible
    
    message = f"Anomalies détectées lors du suivi du {instance.date_suivi}:\n"
    message += "\n".join(f"- {detail}" for detail in details)
    
    Alerte.objects.create(
        maman=instance.maman,
        suivi=instance,
        niveau=niveau,
        message=message,
        type_alerte='SANTE'
    )
