from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count, Avg
from django.utils import timezone
from .models import Medecin, RendezVous, Intervention
from .forms import MedecinProfileForm, RendezVousForm, InterventionForm
from mamans.models import Maman
from alerts.models import Alerte


@login_required
def create_profile(request):
    """Création du profil Médecin après inscription."""
    if request.user.role != 'MEDECIN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    if hasattr(request.user, 'medecin_profile'):
        return redirect('medecins:profile')
    
    if request.method == 'POST':
        form = MedecinProfileForm(request.POST)
        if form.is_valid():
            medecin = form.save(commit=False)
            medecin.user = request.user
            medecin.save()
            messages.success(request, "Votre profil a été créé avec succès !")
            return redirect('dashboard')
    else:
        form = MedecinProfileForm()
    
    return render(request, 'medecins/create_profile.html', {'form': form})


@login_required
def profile_view(request):
    """Affichage et modification du profil Médecin."""
    if request.user.role != 'MEDECIN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    medecin = get_object_or_404(Medecin, user=request.user)
    
    if request.method == 'POST':
        form = MedecinProfileForm(request.POST, instance=medecin)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour avec succès.")
            return redirect('medecins:profile')
    else:
        form = MedecinProfileForm(instance=medecin)
    
    context = {
        'medecin': medecin,
        'form': form,
    }
    
    return render(request, 'medecins/profile.html', context)


@login_required
def liste_patients(request):
    """Liste des patients suivis par le médecin."""
    if request.user.role != 'MEDECIN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    medecin = get_object_or_404(Medecin, user=request.user)
    patients = medecin.patients.all()
    
    # Statistiques par patient
    patients_stats = []
    for patient in patients:
        grossesse = patient.grossesses.filter(statut='EN_COURS').first()
        dernier_suivi = patient.suivis.order_by('-date_suivi').first()
        alertes_actives = patient.alertes.filter(traitee=False).count()
        
        patients_stats.append({
            'patient': patient,
            'grossesse': grossesse,
            'dernier_suivi': dernier_suivi,
            'alertes_actives': alertes_actives,
        })
    
    return render(request, 'medecins/liste_patients.html', {
        'medecin': medecin,
        'patients_stats': patients_stats,
    })


@login_required
def detail_patient(request, patient_id):
    """Détail d'un patient."""
    if request.user.role != 'MEDECIN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    medecin = get_object_or_404(Medecin, user=request.user)
    maman = get_object_or_404(Maman, id=patient_id, medecins=medecin)
    
    grossesse = maman.grossesses.filter(statut='EN_COURS').first()
    suivis = maman.suivis.all().order_by('-date_suivi')[:10]
    alertes = maman.alertes.all().order_by('-date_creation')[:5]
    rdv = maman.rendez_vous.filter(medecin=medecin).order_by('-date_heure')[:5]
    interventions = maman.interventions.filter(medecin=medecin).order_by('-date_intervention')[:5]
    
    context = {
        'medecin': medecin,
        'maman': maman,
        'grossesse': grossesse,
        'suivis': suivis,
        'alertes': alertes,
        'rdv': rdv,
        'interventions': interventions,
    }
    
    return render(request, 'medecins/detail_patient.html', context)


@login_required
def ajouter_patient(request):
    """Ajouter un patient à la liste du médecin."""
    if request.user.role != 'MEDECIN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    medecin = get_object_or_404(Medecin, user=request.user)
    
    if request.method == 'POST':
        patient_id = request.POST.get('patient_id')
        if patient_id:
            maman = get_object_or_404(Maman, id=patient_id)
            medecin.patients.add(maman)
            messages.success(request, f"{maman} a été ajoutée à votre liste de patients.")
            return redirect('medecins:liste_patients')
    
    # Patients non encore suivis par ce médecin
    patients_disponibles = Maman.objects.exclude(medecins=medecin)
    
    return render(request, 'medecins/ajouter_patient.html', {
        'medecin': medecin,
        'patients_disponibles': patients_disponibles,
    })


@login_required
def alertes_patients(request):
    """Alertes de tous les patients du médecin."""
    if request.user.role != 'MEDECIN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    medecin = get_object_or_404(Medecin, user=request.user)
    
    # Filtres
    niveau = request.GET.get('niveau', '')
    traitee = request.GET.get('traitee', '')
    
    alertes = Alerte.objects.filter(maman__in=medecin.patients.all())
    
    if niveau:
        alertes = alertes.filter(niveau=niveau)
    if traitee == 'oui':
        alertes = alertes.filter(traitee=True)
    elif traitee == 'non':
        alertes = alertes.filter(traitee=False)
    
    alertes = alertes.order_by('-date_creation')
    
    # Marquer les alertes comme vues par le médecin
    alertes.filter(vue_par_medecin=False).update(vue_par_medecin=True)
    
    return render(request, 'medecins/alertes_patients.html', {
        'medecin': medecin,
        'alertes': alertes,
        'niveau_filter': niveau,
        'traitee_filter': traitee,
    })


@login_required
def traiter_alerte(request, alerte_id):
    """Traiter une alerte."""
    if request.user.role != 'MEDECIN':
        return JsonResponse({'error': 'Non autorisé'}, status=403)
    
    medecin = get_object_or_404(Medecin, user=request.user)
    alerte = get_object_or_404(Alerte, id=alerte_id, maman__in=medecin.patients.all())
    
    if request.method == 'POST':
        notes = request.POST.get('notes', '')
        alerte.traiter(request.user, notes)
        messages.success(request, "L'alerte a été traitée.")
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True})
        return redirect('medecins:alertes_patients')
    
    return render(request, 'medecins/traiter_alerte.html', {
        'medecin': medecin,
        'alerte': alerte,
    })


@login_required
def rendez_vous_list(request):
    """Liste des rendez-vous du médecin."""
    if request.user.role != 'MEDECIN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    medecin = get_object_or_404(Medecin, user=request.user)
    
    # Filtrer par date
    date_filter = request.GET.get('date', '')
    rdv = medecin.rendez_vous.all()
    
    if date_filter:
        from datetime import datetime
        date_obj = datetime.strptime(date_filter, '%Y-%m-%d').date()
        rdv = rdv.filter(date_heure__date=date_obj)
    
    rdv = rdv.order_by('date_heure')
    
    return render(request, 'medecins/rendez_vous_list.html', {
        'medecin': medecin,
        'rendez_vous': rdv,
        'date_filter': date_filter,
        'today': timezone.now().date(),
    })


@login_required
def creer_rdv(request):
    """Créer un nouveau rendez-vous."""
    if request.user.role != 'MEDECIN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    medecin = get_object_or_404(Medecin, user=request.user)
    
    if request.method == 'POST':
        form = RendezVousForm(medecin=medecin, data=request.POST)
        if form.is_valid():
            rdv = form.save(commit=False)
            rdv.medecin = medecin
            rdv.save()
            messages.success(request, "Le rendez-vous a été créé.")
            return redirect('medecins:rendez_vous_list')
    else:
        form = RendezVousForm(medecin=medecin)
    
    return render(request, 'medecins/creer_rdv.html', {
        'medecin': medecin,
        'form': form,
    })


@login_required
def nouvelle_intervention(request, patient_id=None):
    """Créer une nouvelle intervention/consultation."""
    if request.user.role != 'MEDECIN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    medecin = get_object_or_404(Medecin, user=request.user)
    
    initial = {}
    if patient_id:
        maman = get_object_or_404(Maman, id=patient_id, medecins=medecin)
        initial['maman'] = maman
    
    if request.method == 'POST':
        form = InterventionForm(medecin=medecin, data=request.POST, files=request.FILES)
        if form.is_valid():
            intervention = form.save(commit=False)
            intervention.medecin = medecin
            intervention.save()
            messages.success(request, "L'intervention a été enregistrée.")
            return redirect('medecins:detail_patient', patient_id=intervention.maman.id)
    else:
        form = InterventionForm(medecin=medecin, initial=initial)
    
    return render(request, 'medecins/nouvelle_intervention.html', {
        'medecin': medecin,
        'form': form,
    })


@login_required
def statistiques(request):
    """Statistiques globales du médecin."""
    if request.user.role != 'MEDECIN':
        messages.error(request, "Accès non autorisé.")
        return redirect('dashboard')
    
    medecin = get_object_or_404(Medecin, user=request.user)
    
    # Statistiques
    stats = {
        'total_patients': medecin.patients.count(),
        'alertes_non_traitees': Alerte.objects.filter(
            maman__in=medecin.patients.all(),
            traitee=False
        ).count(),
        'rdv_semaine': medecin.rendez_vous.filter(
            date_heure__gte=timezone.now(),
            date_heure__lte=timezone.now() + timezone.timedelta(days=7)
        ).count(),
        'interventions_mois': medecin.interventions.filter(
            date_intervention__gte=timezone.now() - timezone.timedelta(days=30)
        ).count(),
    }
    
    # Répartition des alertes par niveau
    alertes_par_niveau = Alerte.objects.filter(
        maman__in=medecin.patients.all()
    ).values('niveau').annotate(count=Count('id'))
    
    # Patients à risque
    from followup.models import SuiviMensuel
    patients_risque = medecin.patients.filter(
        suivis__niveau_risque__in=['ELEVE', 'CRITIQUE']
    ).distinct()
    
    context = {
        'medecin': medecin,
        'stats': stats,
        'alertes_par_niveau': list(alertes_par_niveau),
        'patients_risque': patients_risque,
    }
    
    return render(request, 'medecins/statistiques.html', context)
