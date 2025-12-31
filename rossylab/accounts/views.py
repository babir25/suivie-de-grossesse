from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import CreateView, UpdateView
from django.urls import reverse_lazy
from .forms import CustomUserCreationForm, CustomAuthenticationForm, UserProfileForm
from .models import User


def register_view(request):
    """Vue d'inscription."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Bienvenue {user.first_name} ! Votre compte a été créé.")
            
            # Rediriger vers la création de profil selon le rôle
            if user.role == 'MAMAN':
                return redirect('mamans:create_profile')
            elif user.role == 'MEDECIN':
                return redirect('medecins:create_profile')
            
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Vue de connexion."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Bienvenue {user.first_name} !")
            
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
    else:
        form = CustomAuthenticationForm()
    
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """Vue de déconnexion."""
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('login')


@login_required
def dashboard_view(request):
    """Dashboard principal selon le rôle."""
    user = request.user
    
    context = {
        'user': user,
    }
    
    if user.role == 'MAMAN':
        # Récupérer le profil maman et les données associées
        if hasattr(user, 'maman_profile'):
            maman = user.maman_profile
            context['maman'] = maman
            context['suivis_recents'] = maman.suivis.all()[:5]
            context['alertes_actives'] = maman.alertes.filter(traitee=False)
            context['rdv_prochains'] = maman.rendez_vous.filter(
                statut__in=['PLANIFIE', 'CONFIRME']
            ).order_by('date_heure')[:3]
            
            # Grossesse en cours
            grossesse_en_cours = maman.grossesses.filter(statut='EN_COURS').first()
            context['grossesse'] = grossesse_en_cours
        else:
            return redirect('mamans:create_profile')
        
        return render(request, 'accounts/dashboard_maman.html', context)
    
    elif user.role == 'MEDECIN':
        # Récupérer le profil médecin et les données associées
        if hasattr(user, 'medecin_profile'):
            medecin = user.medecin_profile
            context['medecin'] = medecin
            context['patients'] = medecin.patients.all()
            context['alertes_non_lues'] = medecin.alertes_non_lues
            
            # Alertes urgentes des patients
            from alerts.models import Alerte
            context['alertes_urgentes'] = Alerte.objects.filter(
                maman__in=medecin.patients.all(),
                traitee=False,
                niveau__in=['URGENT', 'CRITIQUE']
            ).order_by('-date_creation')[:5]
            
            # Rendez-vous du jour
            from django.utils import timezone
            today = timezone.now().date()
            context['rdv_aujourdhui'] = medecin.rendez_vous.filter(
                date_heure__date=today
            ).order_by('date_heure')
        else:
            return redirect('medecins:create_profile')
        
        return render(request, 'accounts/dashboard_medecin.html', context)
    
    return render(request, 'accounts/dashboard.html', context)


@login_required
def profile_view(request):
    """Vue du profil utilisateur."""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour avec succès.")
            return redirect('profile')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'accounts/profile.html', {'form': form})
