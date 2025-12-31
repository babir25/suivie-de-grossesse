from django.urls import path
from . import views

app_name = 'consent'

urlpatterns = [
    path('', views.liste_consentements, name='liste_consentements'),
    path('voir/<str:type_code>/', views.voir_consentement, name='voir_consentement'),
    path('detail/<int:consentement_id>/', views.detail_consentement, name='detail_consentement'),
    path('revoquer/<int:consentement_id>/', views.revoquer_consentement, name='revoquer_consentement'),
    path('documents/', views.documents_legaux, name='documents_legaux'),
    path('documents/<int:doc_id>/', views.voir_document, name='voir_document'),
]
