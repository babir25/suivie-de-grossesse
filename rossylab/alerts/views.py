from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Alerte, Notification


@login_required
def liste_alertes(request):
    """Liste des alertes selon le rôle."""
    if request.user.role == 'MAMAN':
        from mamans.models import Maman
        maman = get_object_or_404(Maman, user=request.user)
        alertes = maman.alertes.all().order_by('-date_creation')
        # Marquer comme vues
        alertes.filter(vue_par_maman=False).update(vue_par_maman=True)
        context = {'alertes': alertes, 'maman': maman}
    elif request.user.role == 'MEDECIN':
        from medecins.models import Medecin
        medecin = get_object_or_404(Medecin, user=request.user)
        alertes = Alerte.objects.filter(
            maman__in=medecin.patients.all()
        ).order_by('-date_creation')
        alertes.filter(vue_par_medecin=False).update(vue_par_medecin=True)
        context = {'alertes': alertes, 'medecin': medecin}
    else:
        return redirect('dashboard')
    
    return render(request, 'alerts/liste_alertes.html', context)


@login_required
def detail_alerte(request, alerte_id):
    """Détail d'une alerte."""
    alerte = get_object_or_404(Alerte, id=alerte_id)
    
    # Vérification des droits
    if request.user.role == 'MAMAN':
        if alerte.maman.user != request.user:
            messages.error(request, "Accès non autorisé.")
            return redirect('dashboard')
        alerte.marquer_vue_maman()
    elif request.user.role == 'MEDECIN':
        from medecins.models import Medecin
        medecin = get_object_or_404(Medecin, user=request.user)
        if alerte.maman not in medecin.patients.all():
            messages.error(request, "Accès non autorisé.")
            return redirect('dashboard')
        alerte.marquer_vue_medecin()
    
    return render(request, 'alerts/detail_alerte.html', {
        'alerte': alerte,
    })


@login_required
def traiter_alerte(request, alerte_id):
    """Traiter une alerte (médecin uniquement)."""
    if request.user.role != 'MEDECIN':
        messages.error(request, "Seul un médecin peut traiter une alerte.")
        return redirect('dashboard')
    
    from medecins.models import Medecin
    medecin = get_object_or_404(Medecin, user=request.user)
    alerte = get_object_or_404(Alerte, id=alerte_id, maman__in=medecin.patients.all())
    
    if request.method == 'POST':
        notes = request.POST.get('notes', '')
        alerte.traiter(request.user, notes)
        
        # Créer une notification pour la maman
        Notification.objects.create(
            destinataire=alerte.maman.user,
            type_notification='ALERTE',
            titre='Alerte traitée',
            contenu=f"Votre alerte du {alerte.date_creation.strftime('%d/%m/%Y')} a été traitée par Dr. {medecin.user.get_full_name()}.",
            alerte=alerte
        )
        
        messages.success(request, "L'alerte a été traitée.")
        return redirect('alerts:liste_alertes')
    
    return render(request, 'alerts/traiter_alerte.html', {
        'alerte': alerte,
    })





@login_required
def liste_notifications(request):
    """Liste des notifications."""
    notifications = request.user.notifications.all().order_by('-date_creation')
    
    # Marquer comme lues les notifications affichées
    notifications.filter(lue=False).update(lue=True)
    
    return render(request, 'alerts/liste_notifications.html', {
        'notifications': notifications,
    })


@login_required
def api_notifications_count(request):
    """API pour le compteur de notifications non lues."""
    count = request.user.notifications.filter(lue=False).count()
    return JsonResponse({'count': count})


@login_required
def api_alertes_count(request):
    """API pour le compteur d'alertes non traitées."""
    if request.user.role == 'MAMAN':
        from mamans.models import Maman
        maman = Maman.objects.filter(user=request.user).first()
        if maman:
            count = maman.alertes.filter(traitee=False).count()
        else:
            count = 0
    elif request.user.role == 'MEDECIN':
        from medecins.models import Medecin
        medecin = Medecin.objects.filter(user=request.user).first()
        if medecin:
            count = Alerte.objects.filter(
                maman__in=medecin.patients.all(),
                traitee=False
            ).count()
        else:
            count = 0
    else:
        count = 0
    
    return JsonResponse({'count': count})
