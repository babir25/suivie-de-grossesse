from django.contrib import admin
from .models import Medecin, Intervention, RendezVous

@admin.register(Medecin)
class MedecinAdmin(admin.ModelAdmin):
    list_display = ['user', 'specialite', 'numero_ordre', 'nombre_patients', 'is_active']
    list_filter = ['specialite', 'is_active']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'numero_ordre']
    filter_horizontal = ['patients']


@admin.register(Intervention)
class InterventionAdmin(admin.ModelAdmin):
    list_display = ['medecin', 'maman', 'type_intervention', 'date_intervention', 'suivi_requis']
    list_filter = ['type_intervention', 'suivi_requis']
    search_fields = ['medecin__user__username', 'maman__user__username', 'description']
    date_hierarchy = 'date_intervention'


@admin.register(RendezVous)
class RendezVousAdmin(admin.ModelAdmin):
    list_display = ['maman', 'medecin', 'date_heure', 'motif', 'statut']
    list_filter = ['statut', 'medecin']
    search_fields = ['maman__user__username', 'medecin__user__username', 'motif']
    date_hierarchy = 'date_heure'
