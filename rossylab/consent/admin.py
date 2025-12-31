from django.contrib import admin
from .models import TypeConsentement, Consentement, HistoriqueConsentement, DocumentLegal

@admin.register(TypeConsentement)
class TypeConsentementAdmin(admin.ModelAdmin):
    list_display = ['nom', 'code', 'version', 'obligatoire', 'actif']
    list_filter = ['obligatoire', 'actif']
    search_fields = ['nom', 'code', 'description']


@admin.register(Consentement)
class ConsentementAdmin(admin.ModelAdmin):
    list_display = ['utilisateur', 'type_consentement', 'statut', 'date_signature', 'est_valide']
    list_filter = ['statut', 'type_consentement']
    search_fields = ['utilisateur__username', 'type_consentement__nom']
    readonly_fields = ['identifiant', 'signature_electronique', 'date_signature']


@admin.register(HistoriqueConsentement)
class HistoriqueConsentementAdmin(admin.ModelAdmin):
    list_display = ['consentement', 'action', 'effectue_par', 'date_action']
    list_filter = ['action']
    date_hierarchy = 'date_action'


@admin.register(DocumentLegal)
class DocumentLegalAdmin(admin.ModelAdmin):
    list_display = ['titre', 'type_document', 'version', 'date_effet', 'actif']
    list_filter = ['type_document', 'actif']
    search_fields = ['titre', 'contenu']
