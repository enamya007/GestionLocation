from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required  
from django.contrib.auth import login, authenticate 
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

def register(request):
    """
    Vue d'inscription
    
    📌 Pourquoi cette vue ?
    - Créer un nouveau compte utilisateur
    - Connecter automatiquement après inscription
    """
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Connecter automatiquement l'utilisateur
            login(request, user)
            
            messages.success(
                request,
                f"✅ Bienvenue {user.first_name} ! Votre compte a été créé avec succès."
            )
            return redirect('liste_appartements')
    else:
        form = RegisterForm()
    
    return render(request, 'registration/register.html', {'form': form})


# 📌 MODIFIER LA VUE : reserver_appartement
@login_required  # ⬅️ Décorateur : connexion obligatoire
def reserver_appartement(request, id):
    """
    Vue de réservation (MODIFIÉE)
    
    📌 @login_required ?
    - Si l'utilisateur n'est PAS connecté → redirige vers /login/
    - Si connecté → exécute la vue normalement
    """
    appartement = get_object_or_404(Appartement, pk=id)
    
    if not appartement.disponible:
        messages.error(request, "❌ Cet appartement n'est plus disponible.")
        return redirect('liste_appartements')
    
    if request.method == 'POST':
        form = LocationForm(request.POST)
        
        if form.is_valid():
            location = form.save(commit=False)
            location.appartement = appartement
            
            # 📌 NOUVEAU : Pré-remplir avec les infos de l'utilisateur
            if not location.nom_locataire:
                location.nom_locataire = f"{request.user.first_name} {request.user.last_name}"
            if not location.email_locataire:
                location.email_locataire = request.user.email
            
            location.save()
            
            appartement.disponible = False
            appartement.save()
            
            messages.success(
                request,
                f"✅ Réservation confirmée pour {appartement.titre} !"
            )
            
            return redirect('liste_appartements')
    else:
        # Pré-remplir le formulaire avec les données de l'utilisateur
        initial_data = {
            'nom_locataire': f"{request.user.first_name} {request.user.last_name}",
            'email_locataire': request.user.email,
        }
        form = LocationForm(initial=initial_data)
    
    context = {
        'form': form,
        'appartement': appartement
    }
    
    return render(request, 'appartements/reserver.html', context)


# 📌 NOUVELLE VUE : Profil utilisateur (bonus)
@login_required
def profil_utilisateur(request):
    """
    Vue du profil utilisateur
    
    📌 Pourquoi cette vue ?
    - Afficher les réservations de l'utilisateur
    - Voir l'historique de ses locations
    """
    # Récupérer toutes les locations de l'utilisateur
    mes_locations = Location.objects.filter(
        email_locataire=request.user.email
    ).select_related('appartement')
    
    context = {
        'mes_locations': mes_locations
    }
    
    return render(request, 'appartements/profil.html', context)
def liste_appartements(request):
    """
    Vue : Liste des appartements avec filtres
    
    📌 NOUVEAU : Filtres par disponibilité, prix, nombre de pièces
    """
    # Récupérer tous les appartements
    appartements = Appartement.objects.all()
    
    # 📌 FILTRE 1 : Disponibilité
    disponible = request.GET.get('disponible')
    if disponible == 'oui':
        appartements = appartements.filter(disponible=True)
    elif disponible == 'non':
        appartements = appartements.filter(disponible=False)
    
    # 📌 FILTRE 2 : Prix maximum
    prix_max = request.GET.get('prix_max')
    if prix_max:
        try:
            appartements = appartements.filter(loyer_mensuel__lte=float(prix_max))
        except ValueError:
            pass
    
    # 📌 FILTRE 3 : Nombre de pièces minimum
    pieces_min = request.GET.get('pieces_min')
    if pieces_min:
        try:
            appartements = appartements.filter(nombre_pieces__gte=int(pieces_min))
        except ValueError:
            pass
    
    # 📌 TRI
    tri = request.GET.get('tri', '-date_ajout')
    appartements = appartements.order_by(tri)
    
    context = {
        'appartements': appartements,
        'disponible': disponible,
        'prix_max': prix_max,
        'pieces_min': pieces_min,
        'tri': tri,
    }
    
    return render(request, 'appartements/liste.html', context)