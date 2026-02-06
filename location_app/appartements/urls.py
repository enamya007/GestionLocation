from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.liste_appartements, name='liste_appartements'),
    path('appartement/<int:id>/', views.detail_appartement, name='detail_appartement'),
    path('appartement/<int:id>/reserver/', views.reserver_appartement, name='reserver_appartement'),
    path('locations/', views.liste_locations, name='liste_locations'),
    
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),
    
    path('profil/', views.profil_utilisateur, name='profil'),
]

