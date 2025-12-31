from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import TypeConsentement, Consentement, DocumentLegal


@login_required
def liste_consentements(request):
    """Liste des consentements de l'utilisateur."""
    consentements = request.user.consentements.all().order_by('-date_signature')
    
    # Types de consentements disponibles
    types_disponibles = TypeConsentement.objects.filter(actif=True)
    
    # Consentements manquants
    types_signes = set(c.type_consentement_id for c in consentements.filter(statut='SIGNE'))
    types_manquants = types_disponibles.exclude(id__in=types_signes)
    
    return render(request, 'consent/liste_consentements.html', {
        'consentements': consentements,
        'types_manquants': types_manquants,
    })


@login_required
def voir_consentement(request, type_code):
    """Voir et signer un consentement."""
    type_consent = get_object_or_404(TypeConsentement, code=type_code, actif=True)
    
    # Vérifier si déjà signé
    consentement_existant = Consentement.objects.filter(
        utilisateur=request.user,
        type_consentement=type_consent,
        statut='SIGNE'
    ).first()
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'signer':
            # Créer ou mettre à jour le consentement
            consent, created = Consentement.objects.get_or_create(
                utilisateur=request.user,
                type_consentement=type_consent,
                version_signee=type_consent.version,
                defaults={'statut': 'EN_ATTENTE'}
            )
            
            # Récupérer l'adresse IP
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                ip = x_forwarded_for.split(',')[0]
            else:
                ip = request.META.get('REMOTE_ADDR')
            
            user_agent = request.META.get('HTTP_USER_AGENT', '')
            
            # Signer
            consent.signer(ip_address=ip, user_agent=user_agent)
            
            # Lier au profil maman si applicable
            if request.user.role == 'MAMAN' and hasattr(request.user, 'maman_profile'):
                consent.maman = request.user.maman_profile
                consent.save()
            
            messages.success(request, f"Le consentement '{type_consent.nom}' a été signé avec succès.")
            return redirect('consent:liste_consentements')
        
        elif action == 'refuser':
            consent, created = Consentement.objects.get_or_create(
                utilisateur=request.user,
                type_consentement=type_consent,
                version_signee=type_consent.version,
                defaults={'statut': 'EN_ATTENTE'}
            )
            consent.refuser()
            messages.info(request, "Vous avez refusé ce consentement.")
            return redirect('consent:liste_consentements')
    
    return render(request, 'consent/voir_consentement.html', {
        'type_consent': type_consent,
        'consentement_existant': consentement_existant,
    })


@login_required
def revoquer_consentement(request, consentement_id):
    """Révoquer un consentement signé."""
    consentement = get_object_or_404(
        Consentement,
        id=consentement_id,
        utilisateur=request.user,
        statut='SIGNE'
    )
    
    if request.method == 'POST':
        motif = request.POST.get('motif', '')
        consentement.revoquer(motif=motif)
        messages.success(request, "Votre consentement a été révoqué.")
        return redirect('consent:liste_consentements')
    
    return render(request, 'consent/revoquer_consentement.html', {
        'consentement': consentement,
    })


@login_required
def detail_consentement(request, consentement_id):
    """Voir le détail d'un consentement signé."""
    consentement = get_object_or_404(
        Consentement,
        id=consentement_id,
        utilisateur=request.user
    )
    
    # Historique
    historique = consentement.historique.all().order_by('-date_action')
    
    return render(request, 'consent/detail_consentement.html', {
        'consentement': consentement,
        'historique': historique,
    })


def documents_legaux(request):
    """Afficher les documents légaux publics."""
    documents = DocumentLegal.objects.filter(actif=True).order_by('type_document')
    
    return render(request, 'consent/documents_legaux.html', {
        'documents': documents,
    })


def voir_document(request, doc_id):
    """Afficher un document légal."""
    document = get_object_or_404(DocumentLegal, id=doc_id, actif=True)
    
    return render(request, 'consent/voir_document.html', {
        'document': document,
    })
