from django.db import models
from accounts.models import User
from django.utils import timezone

class Message(models.Model):
    expéditeur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages_envoyes')
    destinataire = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages_recus')
    contenu = models.TextField()
    date_envoi = models.DateTimeField(default=timezone.now)
    lu = models.BooleanField(default=False)

    def __str__(self):
        return f"Message de {self.expéditeur.username} à {self.destinataire.username} le {self.date_envoi}"
