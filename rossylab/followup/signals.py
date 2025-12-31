from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import SuiviMensuel
from alerts.models import Alerte

@receiver(post_save, sender=SuiviMensuel)
def generer_alerte(sender, instance, created, **kwargs):
    if not created:
        return

    score = instance.score_risque
    message = ""
    niveau = "MODERE"

    # Déterminer le niveau
    if score >= 5:
        niveau = "CRITIQUE"
        message = "Votre suivi présente plusieurs anomalies critiques. Contactez votre médecin rapidement."
    elif score >= 3:
        niveau = "URGENT"
        message = "Votre suivi présente des anomalies importantes. Surveillez votre état et contactez votre médecin."
    elif score >= 1:
        niveau = "MODERE"
        message = "Votre suivi présente quelques anomalies. Restez vigilant."

    if score >= 1:
        # Créer l'alerte
        Alerte.objects.create(
            maman=instance.maman,
            suivi=instance,
            niveau=niveau,
            message=message
        )
