from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Maman, Grossesse
from .forms import MamanProfileForm, GrossesseForm


@login_required
def create_profile(request):
    """Création du profil Maman après inscription."""
    if request.user.role != 'MAMAN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    if hasattr(request.user, 'maman_profile'):
        return redirect('mamans:profile')
    
    if request.method == 'POST':
        form = MamanProfileForm(request.POST)
        if form.is_valid():
            maman = form.save(commit=False)
            maman.user = request.user
            maman.save()
            messages.success(request, "Votre profil a été créé avec succès !")
            return redirect('dashboard')
    else:
        form = MamanProfileForm()
    
    return render(request, 'mamans/create_profile.html', {'form': form})


@login_required
def profile_view(request):
    """Affichage et modification du profil Maman."""
    if request.user.role != 'MAMAN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    maman = get_object_or_404(Maman, user=request.user)
    
    if request.method == 'POST':
        form = MamanProfileForm(request.POST, instance=maman)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour avec succès.")
            return redirect('mamans:profile')
    else:
        form = MamanProfileForm(instance=maman)
    
    context = {
        'maman': maman,
        'form': form,
        'grossesse_en_cours': maman.grossesses.filter(statut='EN_COURS').first(),
    }
    
    return render(request, 'mamans/profile.html', context)


@login_required
def nouvelle_grossesse(request):
    """Déclaration d'une nouvelle grossesse."""
    if request.user.role != 'MAMAN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    maman = get_object_or_404(Maman, user=request.user)
    
    # Vérifier s'il y a déjà une grossesse en cours
    if maman.grossesses.filter(statut='EN_COURS').exists():
        messages.warning(request, "Vous avez déjà une grossesse en cours.")
        return redirect('mamans:grossesse_detail')
    
    if request.method == 'POST':
        form = GrossesseForm(request.POST)
        if form.is_valid():
            grossesse = form.save(commit=False)
            grossesse.maman = maman
            grossesse.save()
            messages.success(request, "Félicitations ! Votre grossesse a été enregistrée.")
            return redirect('mamans:grossesse_detail')
    else:
        form = GrossesseForm()
    
    return render(request, 'mamans/nouvelle_grossesse.html', {'form': form})


@login_required
def grossesse_detail(request):
    """Détail de la grossesse en cours."""
    if request.user.role != 'MAMAN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    maman = get_object_or_404(Maman, user=request.user)
    grossesse = maman.grossesses.filter(statut='EN_COURS').first()
    
    if not grossesse:
        messages.info(request, "Aucune grossesse en cours. Déclarez votre grossesse.")
        return redirect('mamans:nouvelle_grossesse')
    
    # Historique des suivis pour cette grossesse
    suivis = grossesse.suivis.all().order_by('-date_suivi')
    
    # Données pour les graphiques
    suivis_data = list(suivis.values('date_suivi', 'poids', 'tension_systolique', 
                                       'tension_diastolique', 'glycemie_jeune', 'score_risque'))
    
    context = {
        'maman': maman,
        'grossesse': grossesse,
        'suivis': suivis,
        'suivis_data': suivis_data,
    }
    
    return render(request, 'mamans/grossesse_detail.html', context)


@login_required
def historique_grossesses(request):
    """Historique de toutes les grossesses."""
    if request.user.role != 'MAMAN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    maman = get_object_or_404(Maman, user=request.user)
    grossesses = maman.grossesses.all().order_by('-date_debut')
    
    return render(request, 'mamans/historique_grossesses.html', {
        'maman': maman,
        'grossesses': grossesses,
    })


@login_required
def mes_medecins(request):
    """Liste des médecins suivant la maman."""
    if request.user.role != 'MAMAN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    maman = get_object_or_404(Maman, user=request.user)
    medecins = maman.medecins.all()
    
    return render(request, 'mamans/mes_medecins.html', {
        'maman': maman,
        'medecins': medecins,
    })


@login_required
def mes_alertes(request):
    """Alertes de la maman."""
    if request.user.role != 'MAMAN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    maman = get_object_or_404(Maman, user=request.user)
    alertes = maman.alertes.all().order_by('-date_creation')
    
    # Marquer les alertes comme vues
    alertes.filter(vue_par_maman=False).update(vue_par_maman=True)
    
    return render(request, 'mamans/mes_alertes.html', {
        'maman': maman,
        'alertes': alertes,
    })


@login_required
def api_evolution_data(request):
    """API pour récupérer les données d'évolution (graphiques)."""
    if request.user.role != 'MAMAN':
        return JsonResponse({'error': 'Non autorisé'}, status=403)
    
    maman = get_object_or_404(Maman, user=request.user)
    grossesse = maman.grossesses.filter(statut='EN_COURS').first()
    
    if not grossesse:
        return JsonResponse({'error': 'Aucune grossesse en cours'}, status=404)
    
    suivis = grossesse.suivis.all().order_by('date_suivi').values(
        'date_suivi', 'poids', 'tension_systolique', 'tension_diastolique',
        'glycemie_jeune', 'hemoglobine', 'score_risque'
    )
    
    data = {
        'labels': [s['date_suivi'].strftime('%d/%m') for s in suivis],
        'poids': [s['poids'] for s in suivis],
        'tension_sys': [s['tension_systolique'] for s in suivis],
        'tension_dia': [s['tension_diastolique'] for s in suivis],
        'glycemie': [s['glycemie_jeune'] for s in suivis],
        'hemoglobine': [s['hemoglobine'] for s in suivis],
        'score_risque': [s['score_risque'] for s in suivis],
    }
    
    return JsonResponse(data)
