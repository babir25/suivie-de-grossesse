from django import forms
from .models import Medecin, RendezVous, Intervention


class MedecinProfileForm(forms.ModelForm):
    """Formulaire de création/édition du profil Médecin."""
    
    class Meta:
        model = Medecin
        fields = ['specialite', 'numero_ordre', 'telephone', 'adresse_cabinet', 'horaires_disponibilite']
        widgets = {
            'specialite': forms.Select(attrs={'class': 'form-control'}),
            'numero_ordre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Numéro d\'ordre'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+33 X XX XX XX XX'}),
            'adresse_cabinet': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'horaires_disponibilite': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Ex: Lundi-Vendredi 9h-18h'}),
        }
        labels = {
            'specialite': 'Spécialité',
            'numero_ordre': 'Numéro d\'ordre des médecins',
            'telephone': 'Téléphone professionnel',
            'adresse_cabinet': 'Adresse du cabinet',
            'horaires_disponibilite': 'Horaires de disponibilité',
        }


class RendezVousForm(forms.ModelForm):
    """Formulaire de création de rendez-vous."""
    
    class Meta:
        model = RendezVous
        fields = ['maman', 'date_heure', 'duree_minutes', 'motif', 'notes']
        widgets = {
            'maman': forms.Select(attrs={'class': 'form-control'}),
            'date_heure': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'duree_minutes': forms.NumberInput(attrs={'class': 'form-control', 'min': '15', 'max': '120'}),
            'motif': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'maman': 'Patiente',
            'date_heure': 'Date et heure',
            'duree_minutes': 'Durée (minutes)',
            'motif': 'Motif du rendez-vous',
            'notes': 'Notes complémentaires',
        }
    
    def __init__(self, medecin=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if medecin:
            self.fields['maman'].queryset = medecin.patients.all()


class InterventionForm(forms.ModelForm):
    """Formulaire d'intervention/consultation."""
    
    class Meta:
        model = Intervention
        fields = ['maman', 'type_intervention', 'description', 'recommandations', 
                  'document', 'suivi_requis', 'date_suivi_prevu']
        widgets = {
            'maman': forms.Select(attrs={'class': 'form-control'}),
            'type_intervention': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'recommandations': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'document': forms.FileInput(attrs={'class': 'form-control'}),
            'suivi_requis': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'date_suivi_prevu': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }
        labels = {
            'maman': 'Patiente',
            'type_intervention': 'Type d\'intervention',
            'description': 'Description',
            'recommandations': 'Recommandations',
            'document': 'Document joint',
            'suivi_requis': 'Suivi requis ?',
            'date_suivi_prevu': 'Date de suivi prévue',
        }
    
    def __init__(self, medecin=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if medecin:
            self.fields['maman'].queryset = medecin.patients.all()
