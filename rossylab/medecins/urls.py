from django.urls import path
from . import views

app_name = 'medecins'

urlpatterns = [
    path('profile/create/', views.create_profile, name='create_profile'),
    path('profile/', views.profile_view, name='profile'),
    path('patients/', views.liste_patients, name='liste_patients'),
    path('patients/ajouter/', views.ajouter_patient, name='ajouter_patient'),
    path('patients/<int:patient_id>/', views.detail_patient, name='detail_patient'),
    path('alertes/', views.alertes_patients, name='alertes_patients'),
    path('alertes/<int:alerte_id>/traiter/', views.traiter_alerte, name='traiter_alerte'),
    path('rdv/', views.rendez_vous_list, name='rendez_vous_list'),
    path('rdv/creer/', views.creer_rdv, name='creer_rdv'),
    path('intervention/nouvelle/', views.nouvelle_intervention, name='nouvelle_intervention'),
    path('intervention/nouvelle/<int:patient_id>/', views.nouvelle_intervention, name='nouvelle_intervention_patient'),
    path('statistiques/', views.statistiques, name='statistiques'),
]
