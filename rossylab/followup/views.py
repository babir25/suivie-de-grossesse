from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import SuiviMensuel
from .forms import SuiviMensuelForm
from mamans.models import Maman, Grossesse


@login_required
def nouveau_suivi(request):
    """Créer un nouveau suivi mensuel."""
    if request.user.role != 'MAMAN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    maman = get_object_or_404(Maman, user=request.user)
    grossesse = maman.grossesses.filter(statut='EN_COURS').first()
    
    if not grossesse:
        messages.warning(request, "Veuillez d'abord déclarer votre grossesse.")
        return redirect('mamans:nouvelle_grossesse')
    
    if request.method == 'POST':
        form = SuiviMensuelForm(request.POST)
        if form.is_valid():
            suivi = form.save(commit=False)
            suivi.maman = maman
            suivi.grossesse = grossesse
            suivi.save()
            
            # Message selon le niveau de risque
            if suivi.niveau_risque == 'CRITIQUE':
                messages.error(request, "⚠️ ATTENTION : Des valeurs critiques ont été détectées. Consultez immédiatement un médecin.")
            elif suivi.niveau_risque == 'ELEVE':
                messages.warning(request, "⚠️ Des anomalies ont été détectées. Prenez rendez-vous avec votre médecin.")
            elif suivi.niveau_risque == 'MODERE':
                messages.warning(request, "Quelques valeurs nécessitent une attention. Surveillez-les attentivement.")
            else:
                messages.success(request, "Votre suivi a été enregistré. Tout semble normal !")
            
            return redirect('followup:detail_suivi', suivi_id=suivi.id)
    else:
        # Pré-remplir la taille depuis le profil
        initial = {'taille': maman.taille}
        form = SuiviMensuelForm(initial=initial)
    
    return render(request, 'followup/nouveau_suivi.html', {
        'form': form,
        'maman': maman,
        'grossesse': grossesse,
    })


@login_required
def detail_suivi(request, suivi_id):
    """Détail d'un suivi."""
    suivi = get_object_or_404(SuiviMensuel, id=suivi_id)
    
    # Vérifier les droits d'accès
    if request.user.role == 'MAMAN':
        if suivi.maman.user != request.user:
            messages.error(request, "Accès non autorisé.")
            return redirect('dashboard')
    elif request.user.role == 'MEDECIN':
        from medecins.models import Medecin
        medecin = get_object_or_404(Medecin, user=request.user)
        if suivi.maman not in medecin.patients.all():
            messages.error(request, "Accès non autorisé.")
            return redirect('dashboard')
    
    # Calculer les détails du risque
    score, details_risque = suivi.calculer_score_risque()
    
    # Comparaison avec le suivi précédent
    suivi_precedent = SuiviMensuel.objects.filter(
        maman=suivi.maman,
        date_suivi__lt=suivi.date_suivi
    ).order_by('-date_suivi').first()
    
    comparaison = None
    if suivi_precedent:
        comparaison = {
            'poids_diff': round(suivi.poids - suivi_precedent.poids, 2),
            'tension_sys_diff': suivi.tension_systolique - suivi_precedent.tension_systolique,
            'tension_dia_diff': suivi.tension_diastolique - suivi_precedent.tension_diastolique,
            'glycemie_diff': round(suivi.glycemie_jeune - suivi_precedent.glycemie_jeune, 2),
            'hemoglobine_diff': round(suivi.hemoglobine - suivi_precedent.hemoglobine, 2),
        }
    
    context = {
        'suivi': suivi,
        'details_risque': details_risque,
        'suivi_precedent': suivi_precedent,
        'comparaison': comparaison,
    }
    
    return render(request, 'followup/detail_suivi.html', context)


@login_required
def historique_suivis(request):
    """Historique de tous les suivis."""
    if request.user.role == 'MAMAN':
        maman = get_object_or_404(Maman, user=request.user)
        suivis = maman.suivis.all().order_by('-date_suivi')
        context = {'maman': maman, 'suivis': suivis}
    elif request.user.role == 'MEDECIN':
        from medecins.models import Medecin
        medecin = get_object_or_404(Medecin, user=request.user)
        # Récupérer les suivis de tous les patients
        suivis = SuiviMensuel.objects.filter(
            maman__in=medecin.patients.all()
        ).order_by('-date_suivi')
        context = {'medecin': medecin, 'suivis': suivis}
    else:
        return redirect('dashboard')
    
    return render(request, 'followup/historique_suivis.html', context)


@login_required
def modifier_suivi(request, suivi_id):
    """Modifier un suivi existant."""
    suivi = get_object_or_404(SuiviMensuel, id=suivi_id)
    
    # Seule la maman peut modifier son suivi
    if request.user.role != 'MAMAN' or suivi.maman.user != request.user:
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = SuiviMensuelForm(request.POST, instance=suivi)
        if form.is_valid():
            form.save()
            messages.success(request, "Suivi mis à jour avec succès.")
            return redirect('followup:detail_suivi', suivi_id=suivi.id)
    else:
        form = SuiviMensuelForm(instance=suivi)
    
    return render(request, 'followup/modifier_suivi.html', {
        'form': form,
        'suivi': suivi,
    })


@login_required  
def graphiques_evolution(request):
    """Page des graphiques d'évolution."""
    if request.user.role != 'MAMAN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    maman = get_object_or_404(Maman, user=request.user)
    grossesse = maman.grossesses.filter(statut='EN_COURS').first()
    
    if not grossesse:
        messages.info(request, "Aucune grossesse en cours.")
        return redirect('mamans:nouvelle_grossesse')
    
    suivis = grossesse.suivis.all().order_by('date_suivi')
    
    return render(request, 'followup/graphiques.html', {
        'maman': maman,
        'grossesse': grossesse,
        'suivis': suivis,
    })


@login_required
def api_graphiques_data(request):
    """API pour les données des graphiques."""
    if request.user.role == 'MAMAN':
        maman = get_object_or_404(Maman, user=request.user)
        grossesse = maman.grossesses.filter(statut='EN_COURS').first()
        
        if not grossesse:
            return JsonResponse({'error': 'Aucune grossesse en cours'}, status=404)
        
        suivis = grossesse.suivis.all().order_by('date_suivi')
    elif request.user.role == 'MEDECIN':
        patient_id = request.GET.get('patient_id')
        if not patient_id:
            return JsonResponse({'error': 'patient_id requis'}, status=400)
        
        from medecins.models import Medecin
        medecin = get_object_or_404(Medecin, user=request.user)
        maman = get_object_or_404(Maman, id=patient_id, medecins=medecin)
        grossesse = maman.grossesses.filter(statut='EN_COURS').first()
        
        if not grossesse:
            return JsonResponse({'error': 'Aucune grossesse en cours'}, status=404)
        
        suivis = grossesse.suivis.all().order_by('date_suivi')
    else:
        return JsonResponse({'error': 'Non autorisé'}, status=403)
    
    data = {
        'labels': [s.date_suivi.strftime('%d/%m/%Y') for s in suivis],
        'poids': [float(s.poids) for s in suivis],
        'imc': [float(s.imc) if s.imc else None for s in suivis],
        'tension_sys': [s.tension_systolique for s in suivis],
        'tension_dia': [s.tension_diastolique for s in suivis],
        'glycemie_jeune': [float(s.glycemie_jeune) for s in suivis],
        'hemoglobine': [float(s.hemoglobine) for s in suivis],
        'score_risque': [float(s.score_risque) for s in suivis],
        'poids_fetal': [float(s.poids_fetal) if s.poids_fetal else None for s in suivis],
    }
    
    return JsonResponse(data)


@login_required
def ajouter_notes_medecin(request, suivi_id):
    """Ajouter des notes médicales à un suivi (médecin uniquement)."""
    if request.user.role != 'MEDECIN':
        return JsonResponse({'error': 'Non autorisé'}, status=403)
    
    from medecins.models import Medecin
    medecin = get_object_or_404(Medecin, user=request.user)
    suivi = get_object_or_404(SuiviMensuel, id=suivi_id, maman__in=medecin.patients.all())
    
    if request.method == 'POST':
        notes = request.POST.get('notes_medecin', '')
        suivi.notes_medecin = notes
        suivi.save()
        messages.success(request, "Notes ajoutées avec succès.")
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True})
        return redirect('medecins:detail_patient', patient_id=suivi.maman.id)
    
    return render(request, 'followup/ajouter_notes.html', {
        'suivi': suivi,
    })
