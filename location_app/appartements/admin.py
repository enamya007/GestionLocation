from django.contrib import admin
from .models import Appartement, Location
# Register your models here.

@admin.register(Appartement)
class AppartementAdmin(admin.ModelAdmin):
   
    
    # Colonnes affichées dans la liste
    list_display = (
        'titre',
        'adresse',
        'loyer_mensuel',
        'nombre_pieces',
        'disponible',
        'date_ajout'
    )
    
    # Filtres sur la droite
    list_filter = (
        'disponible',
        'nombre_pieces',
        'date_ajout'
    )
    
    # Barre de recherche
    search_fields = (
        'titre',
        'adresse',
        'description'
    )
    
    # Champs modifiables directement dans la liste
    list_editable = ('disponible',)
    
    # Ordre par défaut
    ordering = ('-date_ajout',)  # Plus récent en premier
    
    # Champs en lecture seule
    readonly_fields = ('date_ajout', 'date_modification')
    
    # Organisation des champs dans le formulaire
    fieldsets = (
        ('Informations principales', {
            'fields': ('titre', 'description', 'adresse')
        }),
        ('Caractéristiques', {
            'fields': ('loyer_mensuel', 'superficie', 'nombre_pieces')
        }),
        ('Disponibilité', {
            'fields': ('disponible',)
        }),
        ('Dates', {
            'fields': ('date_ajout', 'date_modification'),
            'classes': ('collapse',)  # Section repliable
        }),
    )


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
   
    list_display = (
        'nom_locataire',
        'appartement',
        'date_debut',
        'date_fin',
        'statut',
        'montant_total_display'
    )
    
    list_filter = (
        'statut',
        'date_reservation',
        'date_debut'
    )
    
    search_fields = (
        'nom_locataire',
        'email_locataire',
        'appartement__titre'  # Recherche dans l'appartement lié
    )
    
    date_hierarchy = 'date_debut'  # Navigation par date
    
    ordering = ('-date_reservation',)
    
    readonly_fields = ('date_reservation', 'montant_total_display')
    
    fieldsets = (
        ('Locataire', {
            'fields': ('nom_locataire', 'email_locataire', 'telephone')
        }),
        ('Appartement', {
            'fields': ('appartement',)
        }),
        ('Dates', {
            'fields': ('date_debut', 'date_fin')
        }),
        ('Statut', {
            'fields': ('statut', 'commentaire')
        }),
        ('Informations', {
            'fields': ('date_reservation', 'montant_total_display'),
            'classes': ('collapse',)
        }),
    )
    
    def montant_total_display(self, obj):
        return f"{obj.montant_total()} €"
    
    montant_total_display.short_description = "Montant total"