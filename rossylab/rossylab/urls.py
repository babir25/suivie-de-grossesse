"""
URL configuration for rossylab project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts.views import dashboard_view, login_view

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Dashboard (page d'accueil après connexion)
    path('', dashboard_view, name='dashboard'),
    
    # Authentification
    path('login/', login_view, name='login'),
    path('accounts/', include('accounts.urls')),
    
    # Applications
    path('mamans/', include('mamans.urls')),
    path('medecins/', include('medecins.urls')),
    path('followup/', include('followup.urls')),
    path('alerts/', include('alerts.urls')),
    path('consent/', include('consent.urls')),
]

# Servir les fichiers media en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
