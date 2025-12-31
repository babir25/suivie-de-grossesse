from django.contrib import admin
from .models import SuiviMensuel

@admin.register(SuiviMensuel)
class SuiviMensuelAdmin(admin.ModelAdmin):
    list_display = ['maman', 'date_suivi', 'poids', 'tension_display', 'glycemie_jeune', 'hemoglobine', 'niveau_risque', 'score_risque']
    list_filter = ['niveau_risque', 'oedemes', 'echographie_faite']
    search_fields = ['maman__user__username', 'maman__user__first_name', 'maman__user__last_name']
    date_hierarchy = 'date_suivi'
    readonly_fields = ['imc', 'score_risque', 'niveau_risque']
    
    def tension_display(self, obj):
        return f"{obj.tension_systolique}/{obj.tension_diastolique}"
    tension_display.short_description = 'Tension'
    
    fieldsets = (
        ('Patient', {
            'fields': ('maman', 'grossesse', 'date_suivi')
        }),
        ('Mesures physiques', {
            'fields': ('poids', 'taille', 'imc')
        }),
        ('Tension artérielle', {
            'fields': ('tension_systolique', 'tension_diastolique')
        }),
        ('Analyses sanguines', {
            'fields': ('glycemie_jeune', 'glycemie_post_prandiale', 'hemoglobine', 'proteinurie', 'oedemes')
        }),
        ('Échographie', {
            'fields': ('echographie_faite', 'crl', 'poids_fetal', 'bpm_foetal', 'quantite_liquide_amniotique'),
            'classes': ('collapse',)
        }),
        ('Symptômes', {
            'fields': ('douleur', 'localisation_douleur', 'fatigue', 'nausees', 'vomissements', 'maux_tete', 'troubles_visuels', 'saignements', 'contractions')
        }),
        ('Évaluation du risque', {
            'fields': ('score_risque', 'niveau_risque')
        }),
        ('Notes', {
            'fields': ('notes_maman', 'notes_medecin')
        }),
    )
