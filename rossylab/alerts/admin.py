from django.contrib import admin
from .models import Alerte, Notification, HistoriqueAlerte

@admin.register(Alerte)
class AlerteAdmin(admin.ModelAdmin):
    list_display = ['maman', 'niveau', 'type_alerte', 'date_creation', 'traitee', 'vue_par_medecin']
    list_filter = ['niveau', 'type_alerte', 'traitee', 'vue_par_medecin']
    search_fields = ['maman__user__username', 'message']
    date_hierarchy = 'date_creation'
    readonly_fields = ['date_creation']
    
    actions = ['marquer_comme_traitee']
    
    def marquer_comme_traitee(self, request, queryset):
        queryset.update(traitee=True)
    marquer_comme_traitee.short_description = "Marquer comme traitée"


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['destinataire', 'type_notification', 'titre', 'lue', 'date_creation']
    list_filter = ['type_notification', 'lue']
    search_fields = ['destinataire__username', 'titre', 'contenu']





@admin.register(HistoriqueAlerte)
class HistoriqueAlerteAdmin(admin.ModelAdmin):
    list_display = ['alerte', 'action', 'utilisateur', 'date_action']
    list_filter = ['action']
    date_hierarchy = 'date_action'
