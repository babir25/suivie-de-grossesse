from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Message
from accounts.models import User

@login_required
def envoyer_message(request, destinataire_id):
    destinataire = User.objects.get(id=destinataire_id)
    if request.method == 'POST':
        contenu = request.POST.get('contenu')
        Message.objects.create(
            expéditeur=request.user,
            destinataire=destinataire,
            contenu=contenu
        )
        return redirect('boite_reception')
    return render(request, 'communication/envoyer.html', {'destinataire': destinataire})

@login_required
def boite_reception(request):
    messages = Message.objects.filter(destinataire=request.user).order_by('-date_envoi')
    return render(request, 'communication/boite.html', {'messages': messages})
