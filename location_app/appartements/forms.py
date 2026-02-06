from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Location

# 📌 Pourquoi importer forms ?
# Django fournit des classes pour créer des formulaires

class LocationForm(forms.ModelForm):
    """
    Formulaire de réservation
    
    📌 Pourquoi ModelForm ?
    - Génère automatiquement les champs depuis le modèle Location
    - Gère la validation automatiquement
    - Facilite la sauvegarde en BD
    """
    
    class Meta:
        # 📌 Meta = Configuration du formulaire
        model = Location  # Modèle source
        
        # Champs à afficher dans le formulaire
        fields = [
            'nom_locataire',
            'email_locataire',
            'telephone',
            'date_debut',
            'date_fin',
            'statut',
            'commentaire'
        ]
        
        # 📌 widgets = Personnalisation des champs HTML
        widgets = {
            'date_debut': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'date_fin': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'nom_locataire': forms.TextInput(attrs={
                'placeholder': 'Votre nom complet',
                'class': 'form-control'
            }),
            'email_locataire': forms.EmailInput(attrs={
                'placeholder': 'votre@email.com',
                'class': 'form-control'
            }),
            'telephone': forms.TextInput(attrs={
                'placeholder': '+228 XX XX XX XX',
                'class': 'form-control'
            }),
            'commentaire': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Remarques ou demandes spéciales (optionnel)',
                'class': 'form-control'
            }),
            'statut': forms.Select(attrs={
                'class': 'form-control'
            })
        }
        
        # Labels personnalisés
        labels = {
            'nom_locataire': 'Nom complet',
            'email_locataire': 'Adresse email',
            'telephone': 'Numéro de téléphone',
            'date_debut': 'Date de début de location',
            'date_fin': 'Date de fin de location',
            'statut': 'Statut de la réservation',
            'commentaire': 'Commentaire (optionnel)'
        }
        
        # Textes d'aide
        help_texts = {
            'date_debut': 'Date à partir de laquelle vous souhaitez louer',
            'date_fin': 'Date jusqu\'à laquelle vous souhaitez louer',
            'statut': 'Par défaut, votre réservation sera "Réservé"'
        }
    
    def clean(self):
        """
        Validation personnalisée
        
        📌 Pourquoi clean() ?
        - Vérifier que date_fin > date_debut
        - Valider les données avant sauvegarde
        """
        cleaned_data = super().clean()
        date_debut = cleaned_data.get('date_debut')
        date_fin = cleaned_data.get('date_fin')
        
        if date_debut and date_fin:
            if date_debut >= date_fin:
                raise forms.ValidationError(
                    "❌ La date de fin doit être après la date de début."
                )
        
        return cleaned_data
    