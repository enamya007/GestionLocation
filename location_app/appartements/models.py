from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError

class Appartement(models.Model):
    """
    Modèle représentant un appartement à louer
    
    📌 Pourquoi cette classe ?
    - Stocke les infos d'un appartement en base de données
    - Django crée automatiquement la table SQL
    """
    
    titre = models.CharField(
        max_length=100,
        verbose_name="Titre",
        help_text="Nom de l'appartement (ex: Studio lumineux centre-ville)"
    )
    
    description = models.TextField(
        verbose_name="Description",
        help_text="Description détaillée de l'appartement"
    )
    
    adresse = models.CharField(
        max_length=200,
        verbose_name="Adresse complète"
    )
    
    loyer_mensuel = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Loyer mensuel (€)",
        validators=[MinValueValidator(0)],
        help_text="Prix du loyer par mois"
    )
    
    superficie = models.IntegerField(
        verbose_name="Superficie (m²)",
        null=True,
        blank=True,
        validators=[MinValueValidator(1)]
    )
    
    nombre_pieces = models.IntegerField(
        verbose_name="Nombre de pièces",
        default=1,
        validators=[MinValueValidator(1)]
    )
    
    disponible = models.BooleanField(
        default=True,
        verbose_name="Disponible à la location"
    )
    
    date_ajout = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date d'ajout"
    )
    
    date_modification = models.DateTimeField(
        auto_now=True,
        verbose_name="Dernière modification"
    )
    
    class Meta:
        """
        📌 Pourquoi la classe Meta ?
        - Configure les métadonnées du modèle
        - Noms d'affichage, ordre par défaut, etc.
        """
        verbose_name = "Appartement"
        verbose_name_plural = "Appartements"
        ordering = ['-date_ajout']  # Plus récent en premier
    
    def __str__(self):
        """
        📌 Pourquoi __str__ ?
        - Définit comment afficher l'objet (admin, shell, etc.)
        - Sans ça : "Appartement object (1)"
        - Avec ça : "Studio lumineux - 450€"
        """
        return f"{self.titre} - {self.loyer_mensuel}€"


class Location(models.Model):
    
    STATUT_CHOICES = [
        ('reserve', 'Réservé'),
        ('paye', 'Payé'),
        ('annule', 'Annulé'),
        ('termine', 'Terminé'),
    ]
    
    appartement = models.ForeignKey(
        Appartement,
        on_delete=models.CASCADE,  # Si appartement supprimé → locations supprimées
        verbose_name="Appartement",
        related_name="locations"  # Permet : appartement.locations.all()
    )
    
    nom_locataire = models.CharField(
        max_length=100,
        verbose_name="Nom du locataire"
    )
    
    email_locataire = models.EmailField(
        verbose_name="Email",
        blank=True
    )
    
    telephone = models.CharField(
        max_length=20,
        verbose_name="Téléphone",
        blank=True
    )
    
    date_debut = models.DateField(
        verbose_name="Date de début"
    )
    
    date_fin = models.DateField(
        verbose_name="Date de fin"
    )
    
    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default='reserve',
        verbose_name="Statut"
    )
    
    date_reservation = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date de réservation"
    )
    
    commentaire = models.TextField(
        blank=True,
        verbose_name="Commentaire",
        help_text="Notes ou remarques"
    )
    
    class Meta:
        verbose_name = "Location"
        verbose_name_plural = "Locations"
        ordering = ['-date_reservation']
    
    def __str__(self):
        return f"{self.nom_locataire} - {self.appartement.titre}"
    
    def duree_jours(self):
        """
        📌 Pourquoi cette méthode ?
        - Calcule automatiquement la durée
        - Utilisable dans templates : {{ location.duree_jours }}
        """
        return (self.date_fin - self.date_debut).days
    
    def montant_total(self):
        """Calcule le montant total de la location"""
        duree_mois = self.duree_jours() / 30
        return round(duree_mois * float(self.appartement.loyer_mensuel), 2)
    
    def clean(self):
        """Validation personnalisée"""
        super().clean()
        
        # Vérifier que date_fin > date_debut
        if self.date_debut and self.date_fin:
            if self.date_debut >= self.date_fin:
                raise ValidationError({
                    'date_fin': 'La date de fin doit être après la date de début.'
                })
        
        # Vérifier que l'appartement est disponible
        if self.appartement and not self.appartement.disponible:
            raise ValidationError({
                'appartement': 'Cet appartement n\'est pas disponible.'
            })
    
    