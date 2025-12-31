from django.urls import path
from . import views

app_name = 'followup'

urlpatterns = [
    path('nouveau/', views.nouveau_suivi, name='nouveau_suivi'),
    path('suivi/<int:suivi_id>/', views.detail_suivi, name='detail_suivi'),
    path('suivi/<int:suivi_id>/modifier/', views.modifier_suivi, name='modifier_suivi'),
    path('suivi/<int:suivi_id>/notes/', views.ajouter_notes_medecin, name='ajouter_notes'),
    path('historique/', views.historique_suivis, name='historique_suivis'),
    path('graphiques/', views.graphiques_evolution, name='graphiques'),
    path('api/graphiques/', views.api_graphiques_data, name='api_graphiques'),
]
