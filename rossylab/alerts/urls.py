from django.urls import path
from . import views

app_name = 'alerts'

urlpatterns = [
    path('', views.liste_alertes, name='liste_alertes'),
    path('<int:alerte_id>/', views.detail_alerte, name='detail_alerte'),
    path('<int:alerte_id>/traiter/', views.traiter_alerte, name='traiter_alerte'),
    

    
    # Notifications
    path('notifications/', views.liste_notifications, name='liste_notifications'),
    
    # APIs
    path('api/notifications/count/', views.api_notifications_count, name='api_notifications_count'),
    path('api/alertes/count/', views.api_alertes_count, name='api_alertes_count'),
]
