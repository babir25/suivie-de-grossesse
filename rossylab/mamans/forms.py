from django import forms
from .models import Maman, Grossesse


class MamanProfileForm(forms.ModelForm):
    """Formulaire de création/édition du profil Maman."""
    
    class Meta:
        model = Maman
        fields = [
            'date_naissance', 'poids', 'taille', 'groupe_sanguin', 'rhesus',
            'antecedents_medicaux', 'allergies', 'maladies_chroniques',
            'nombre_grossesses_precedentes', 'nombre_accouchements', 
            'nombre_fausses_couches', 'complications_precedentes',
            'contact_urgence_nom', 'contact_urgence_tel', 'contact_urgence_relation'
        ]
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'poids': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'min': '30', 'max': '200'}),
            'taille': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'min': '100', 'max': '220'}),
            'groupe_sanguin': forms.Select(attrs={'class': 'form-control'}),
            'rhesus': forms.Select(attrs={'class': 'form-control'}),
            'antecedents_medicaux': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'allergies': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'maladies_chroniques': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'nombre_grossesses_precedentes': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'nombre_accouchements': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'nombre_fausses_couches': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'complications_precedentes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'contact_urgence_nom': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_urgence_tel': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+33 6 XX XX XX XX'}),
            'contact_urgence_relation': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Époux, mère, etc.'}),
        }
        labels = {
            'date_naissance': 'Date de naissance',
            'poids': 'Poids (kg)',
            'taille': 'Taille (cm)',
            'groupe_sanguin': 'Groupe sanguin',
            'rhesus': 'Rhésus',
            'antecedents_medicaux': 'Antécédents médicaux',
            'allergies': 'Allergies connues',
            'maladies_chroniques': 'Maladies chroniques',
            'nombre_grossesses_precedentes': 'Nombre de grossesses précédentes',
            'nombre_accouchements': 'Nombre d\'accouchements',
            'nombre_fausses_couches': 'Nombre de fausses couches',
            'complications_precedentes': 'Complications lors de grossesses précédentes',
            'contact_urgence_nom': 'Nom du contact d\'urgence',
            'contact_urgence_tel': 'Téléphone d\'urgence',
            'contact_urgence_relation': 'Relation avec le contact',
        }


class GrossesseForm(forms.ModelForm):
    """Formulaire pour déclarer une nouvelle grossesse."""
    
    class Meta:
        model = Grossesse
        fields = ['date_debut', 'grossesse_multiple', 'nombre_foetus', 'notes']
        widgets = {
            'date_debut': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'grossesse_multiple': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'nombre_foetus': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'max': '4'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'date_debut': 'Date des dernières règles',
            'grossesse_multiple': 'Grossesse multiple ?',
            'nombre_foetus': 'Nombre de fœtus',
            'notes': 'Notes complémentaires',
        }
