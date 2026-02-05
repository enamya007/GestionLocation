from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Sum, Count, Q
from .models import Appartement, Location
from .forms import LocationForm

# 📌 Pourquoi importer ces modules ?
# - render : Afficher un template avec des données
# - get_object_or_404 : Récupérer un objet ou afficher erreur 404
# - redirect : Rediriger vers une autre page
# - messages : Afficher des messages flash (success, error, etc.)
# - Sum, Count, Q : Fonctions d'agrégation de la base de données
# - models : Nos modèles (Appartement, Location)
# - forms : Notre formulaire de réservation


def liste_appartements(request):
    """
    Vue : Liste de tous les appartements
    
    📌 Pourquoi cette vue ?
    - Récupère tous les appartements de la BD
    - Les envoie au template liste.html
    
    📌 Comment ça marche ?
    1. Appartement.objects.all() → Requête SQL : SELECT * FROM appartements_appartement
    2. render() → Charge le template et injecte les données
    """
    appartements = Appartement.objects.all()
    
    # 📌 Contexte = Dictionnaire de données envoyé au template
    context = {
        'appartements': appartements
    }
    
    return render(request, 'appartements/liste.html', context)


def detail_appartement(request, id):
    """
    Vue : Détails d'un appartement
    
    📌 Pourquoi "id" en paramètre ?
    - L'URL sera : /appartement/5/
    - Django extrait "5" et le passe à la fonction
    
    📌 get_object_or_404 ?
    - Si appartement avec cet ID existe → le retourne
    - Sinon → Affiche page 404 (erreur élégante)
    """
    appartement = get_object_or_404(Appartement, pk=id)
    
    context = {
        'appartement': appartement
    }
    
    return render(request, 'appartements/detail.html', context)


def reserver_appartement(request, id):
    """
    Vue : Réservation d'un appartement
    
    📌 Pourquoi 2 blocs (POST et GET) ?
    - GET : Afficher le formulaire vide
    - POST : Traiter les données soumises
    
    📌 request.method ?
    - Quand tu cliques "Réserver" → GET (affiche formulaire)
    - Quand tu soumets le formulaire → POST (traite données)
    """
    appartement = get_object_or_404(Appartement, pk=id)
    
    # Vérifier si l'appartement est disponible
    if not appartement.disponible:
        messages.error(request, "❌ Cet appartement n'est plus disponible.")
        return redirect('liste_appartements')
    
    if request.method == 'POST':
        # 📌 Formulaire soumis : traiter les données
        form = LocationForm(request.POST)
        
        if form.is_valid():
            # 📌 commit=False : Ne pas sauvegarder tout de suite
            # Pourquoi ? On doit d'abord lier l'appartement
            location = form.save(commit=False)
            location.appartement = appartement
            location.save()
            
            # Marquer l'appartement comme non disponible
            appartement.disponible = False
            appartement.save()
            
            # 📌 Message flash : Visible une seule fois
            messages.success(
                request,
                f"✅ Réservation confirmée pour {appartement.titre} !"
            )
            
            return redirect('liste_appartements')
    else:
        # 📌 Formulaire vide (GET)
        form = LocationForm()
    
    context = {
        'form': form,
        'appartement': appartement
    }
    
    return render(request, 'appartements/reserver.html', context)


def liste_locations(request):
    """
    Vue : Liste de toutes les locations avec statistiques
    
    📌 Pourquoi cette vue ?
    - Afficher l'historique des réservations
    - Calculer des statistiques (total, payées, revenus, etc.)
    """
    locations = Location.objects.all().select_related('appartement')
    
    # 📌 select_related('appartement') ?
    # Optimisation : Charge l'appartement en 1 seule requête SQL
    # Sans ça : 1 requête par location (100 locations = 100 requêtes !)
    # Avec ça : 1 seule requête pour tout
    
    # Calculer les statistiques
    total_locations = locations.count()
    locations_payees = locations.filter(statut='paye').count()
    locations_reservees = locations.filter(statut='reserve').count()
    
    # 📌 Calculer le revenu total
    # aggregate() : Fonction d'agrégation SQL (SUM, AVG, COUNT, etc.)
    revenu_total = sum([loc.montant_total() for loc in locations.filter(statut='paye')])
    
    context = {
        'locations': locations,
        'total_locations': total_locations,
        'locations_payees': locations_payees,
        'locations_reservees': locations_reservees,
        'revenu_total': revenu_total,
    }
    
    return render(request, 'appartements/locations.html', context)