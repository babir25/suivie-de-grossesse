from django import forms
from .models import SuiviMensuel


class SuiviMensuelForm(forms.ModelForm):
    """Formulaire de suivi mensuel complet."""
    
    class Meta:
        model = SuiviMensuel
        fields = [
            'date_suivi', 'poids', 'taille',
            'tension_systolique', 'tension_diastolique',
            'glycemie_jeune', 'glycemie_post_prandiale',
            'oedemes', 'hemoglobine', 'proteinurie',
            'echographie_faite', 'crl', 'poids_fetal', 'bpm_foetal', 'quantite_liquide_amniotique',
            'douleur', 'localisation_douleur', 'fatigue', 'nausees', 'vomissements',
            'maux_tete', 'troubles_visuels', 'saignements', 'contractions',
            'notes_maman'
        ]
        widgets = {
            'date_suivi': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'poids': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'min': '30', 'max': '200'}),
            'taille': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'min': '100', 'max': '220'}),
            'tension_systolique': forms.NumberInput(attrs={'class': 'form-control', 'min': '70', 'max': '250', 'placeholder': 'Ex: 120'}),
            'tension_diastolique': forms.NumberInput(attrs={'class': 'form-control', 'min': '40', 'max': '150', 'placeholder': 'Ex: 80'}),
            'glycemie_jeune': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.3', 'max': '4'}),
            'glycemie_post_prandiale': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.3', 'max': '4'}),
            'oedemes': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'hemoglobine': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'min': '3', 'max': '20'}),
            'proteinurie': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'echographie_faite': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'crl': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'min': '0'}),
            'poids_fetal': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'min': '0'}),
            'bpm_foetal': forms.NumberInput(attrs={'class': 'form-control', 'min': '80', 'max': '200'}),
            'quantite_liquide_amniotique': forms.Select(attrs={'class': 'form-control'}),
            'douleur': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'localisation_douleur': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: bas du ventre'}),
            'fatigue': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'nausees': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'vomissements': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'maux_tete': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'troubles_visuels': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'saignements': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'contractions': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'notes_maman': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Vos observations...'}),
        }
        labels = {
            'date_suivi': 'Date du suivi',
            'poids': 'Poids (kg)',
            'taille': 'Taille (cm)',
            'tension_systolique': 'Tension systolique (mmHg)',
            'tension_diastolique': 'Tension diastolique (mmHg)',
            'glycemie_jeune': 'Glycémie à jeun (g/L)',
            'glycemie_post_prandiale': 'Glycémie post-prandiale (g/L)',
            'oedemes': 'Présence d\'œdèmes',
            'hemoglobine': 'Hémoglobine (g/dL)',
            'proteinurie': 'Protéinurie (g/24h)',
            'echographie_faite': 'Échographie réalisée',
            'crl': 'CRL - Longueur cranio-caudale (mm)',
            'poids_fetal': 'Poids fœtal estimé (g)',
            'bpm_foetal': 'Rythme cardiaque fœtal (bpm)',
            'quantite_liquide_amniotique': 'Quantité de liquide amniotique',
            'douleur': 'Douleur',
            'localisation_douleur': 'Localisation de la douleur',
            'fatigue': 'Fatigue inhabituelle',
            'nausees': 'Nausées',
            'vomissements': 'Vomissements',
            'maux_tete': 'Maux de tête',
            'troubles_visuels': 'Troubles visuels',
            'saignements': 'Saignements vaginaux',
            'contractions': 'Contractions',
            'notes_maman': 'Notes personnelles',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Rendre les champs d'échographie optionnels visuellement
        echo_fields = ['crl', 'poids_fetal', 'bpm_foetal', 'quantite_liquide_amniotique']
        for field in echo_fields:
            self.fields[field].required = False
