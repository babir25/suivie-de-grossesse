from django.urls import path
from . import views

app_name = 'mamans'

urlpatterns = [
    path('profile/create/', views.create_profile, name='create_profile'),
    path('profile/', views.profile_view, name='profile'),
    path('grossesse/nouvelle/', views.nouvelle_grossesse, name='nouvelle_grossesse'),
    path('grossesse/', views.grossesse_detail, name='grossesse_detail'),
    path('grossesses/historique/', views.historique_grossesses, name='historique_grossesses'),
    path('medecins/', views.mes_medecins, name='mes_medecins'),
    path('alertes/', views.mes_alertes, name='mes_alertes'),
    path('api/evolution/', views.api_evolution_data, name='api_evolution'),
]
