from django.urls import path
from . import views

# 📌 Pourquoi importer path ?
# path() = Fonction pour définir une URL

# 📌 urlpatterns = Liste de toutes les URLs de l'app
urlpatterns = [
    # URL : /
    # Vue : liste_appartements
    # Nom : 'liste_appartements' (utilisé dans {% url 'liste_appartements' %})
    path('', views.liste_appartements, name='liste_appartements'),
    
    # URL : /appartement/5/
    # <int:id> = Capture un nombre et le passe à la vue
    path('appartement/<int:id>/', views.detail_appartement, name='detail_appartement'),
    
    # URL : /appartement/5/reserver/
    path('appartement/<int:id>/reserver/', views.reserver_appartement, name='reserver_appartement'),
    
    # URL : /locations/
    path('locations/', views.liste_locations, name='liste_locations'),
]

# 📌 Pourquoi name= ?
# Permet de référencer l'URL dans les templates sans écrire le chemin en dur
# Exemple : {% url 'detail_appartement' 5 %} → /appartement/5/