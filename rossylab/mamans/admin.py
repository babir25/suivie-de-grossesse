from django.contrib import admin
from .models import Maman, Grossesse

@admin.register(Maman)
class MamanAdmin(admin.ModelAdmin):
    list_display = ['user', 'age', 'groupe_sanguin', 'imc', 'created_at']
    list_filter = ['groupe_sanguin', 'rhesus']
    search_fields = ['user__username', 'user__first_name', 'user__last_name']
    readonly_fields = ['imc', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Informations utilisateur', {
            'fields': ('user',)
        }),
        ('Informations physiques', {
            'fields': ('date_naissance', 'poids', 'taille', 'imc', 'groupe_sanguin', 'rhesus')
        }),
        ('Antécédents médicaux', {
            'fields': ('antecedents_medicaux', 'allergies', 'maladies_chroniques')
        }),
        ('Historique grossesses', {
            'fields': ('nombre_grossesses_precedentes', 'nombre_accouchements', 'nombre_fausses_couches', 'complications_precedentes')
        }),
        ('Contact d\'urgence', {
            'fields': ('contact_urgence_nom', 'contact_urgence_tel', 'contact_urgence_relation')
        }),
        ('Métadonnées', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Grossesse)
class GrossesseAdmin(admin.ModelAdmin):
    list_display = ['maman', 'date_debut', 'date_accouchement_prevue', 'statut', 'semaines_amenorrhee', 'trimestre']
    list_filter = ['statut', 'grossesse_multiple']
    search_fields = ['maman__user__username', 'maman__user__first_name', 'maman__user__last_name']
    date_hierarchy = 'date_debut'
