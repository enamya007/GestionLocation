/* ============================================
   ENAMYA003.JS - Formulaires & Calculs
   📌 Rôle : Validation, calcul de prix, interactions
   ============================================ */

document.addEventListener('DOMContentLoaded', function() {
    initReservationForm();
    initPriceCalculator();
    initDateValidation();
});


/**
 * 📌 Initialiser le formulaire de réservation
 * Pourquoi ? Validation en temps réel et UX améliorée
 */
function initReservationForm() {
    const form = document.querySelector('.reservation-form form');
    if (!form) return;
    
    console.log('✅ Formulaire de réservation initialisé');
    
    // Validation avant soumission
    form.addEventListener('submit', function(e) {
        if (!validateReservationForm(this)) {
            e.preventDefault();
            showNotification('❌ Veuillez corriger les erreurs', 'danger');
        }
    });
    
    // Validation en temps réel
    const inputs = form.querySelectorAll('input, select, textarea');
    inputs.forEach(input => {
        input.addEventListener('blur', function() {
            validateField(this);
        });
        
        input.addEventListener('input', function() {
            // Retirer la bordure rouge si l'utilisateur corrige
            if (this.classList.contains('is-invalid')) {
                this.classList.remove('is-invalid');
            }
        });
    });
}


/**
 * 📌 Valider un champ individuel
 */
function validateField(field) {
    let isValid = true;
    let errorMessage = '';
    
    // Vérifier si le champ est requis et vide
    if (field.hasAttribute('required') && !field.value.trim()) {
        isValid = false;
        errorMessage = 'Ce champ est obligatoire';
    }
    
    // Validation spécifique par type
    switch(field.type) {
        case 'email':
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            if (field.value && !emailRegex.test(field.value)) {
                isValid = false;
                errorMessage = 'Email invalide';
            }
            break;
            
        case 'tel':
            const phoneRegex = /^[\d\s\+\-\(\)]+$/;
            if (field.value && !phoneRegex.test(field.value)) {
                isValid = false;
                errorMessage = 'Numéro de téléphone invalide';
            }
            break;
            
        case 'date':
            if (field.value) {
                const selectedDate = new Date(field.value);
                const today = new Date();
                today.setHours(0, 0, 0, 0);
                
                if (selectedDate < today) {
                    isValid = false;
                    errorMessage = 'La date ne peut pas être dans le passé';
                }
            }
            break;
    }
    
    // Afficher/masquer l'erreur
    if (!isValid) {
        field.classList.add('is-invalid');
        field.style.borderColor = '#e74c3c';
        showFieldError(field, errorMessage);
    } else {
        field.classList.remove('is-invalid');
        field.style.borderColor = '#27ae60';
        removeFieldError(field);
    }
    
    return isValid;
}


/**
 * 📌 Afficher une erreur sous un champ
 */
function showFieldError(field, message) {
    removeFieldError(field); // Supprimer l'ancienne erreur
    
    const error = document.createElement('div');
    error.className = 'field-error';
    error.style.cssText = `
        color: #e74c3c;
        font-size: 0.85rem;
        margin-top: 5px;
        animation: slideDown 0.3s ease-out;
    `;
    error.textContent = message;
    
    field.parentNode.appendChild(error);
}


/**
 * 📌 Retirer l'erreur d'un champ
 */
function removeFieldError(field) {
    const error = field.parentNode.querySelector('.field-error');
    if (error) {
        error.remove();
    }
}


/**
 * 📌 Valider tout le formulaire
 */
function validateReservationForm(form) {
    let isValid = true;
    
    const inputs = form.querySelectorAll('input[required], select[required], textarea[required]');
    inputs.forEach(input => {
        if (!validateField(input)) {
            isValid = false;
        }
    });
    
    // Validation des dates (début < fin)
    const dateDebut = form.querySelector('input[name="date_debut"]');
    const dateFin = form.querySelector('input[name="date_fin"]');
    
    if (dateDebut && dateFin && dateDebut.value && dateFin.value) {
        const debut = new Date(dateDebut.value);
        const fin = new Date(dateFin.value);
        
        if (debut >= fin) {
            isValid = false;
            showFieldError(dateFin, 'La date de fin doit être après la date de début');
            dateFin.style.borderColor = '#e74c3c';
        }
    }
    
    return isValid;
}


/**
 * 📌 Calculateur de prix en temps réel
 * Pourquoi ? Montrer à l'utilisateur le coût total avant réservation
 */
function initPriceCalculator() {
    const dateDebut = document.querySelector('input[name="date_debut"]');
    const dateFin = document.querySelector('input[name="date_fin"]');
    const prixElement = document.querySelector('[data-loyer-mensuel]');
    
    if (!dateDebut || !dateFin || !prixElement) return;
    
    const loyerMensuel = parseFloat(prixElement.getAttribute('data-loyer-mensuel'));
    
    function calculatePrice() {
        if (!dateDebut.value || !dateFin.value) return;
        
        const debut = new Date(dateDebut.value);
        const fin = new Date(dateFin.value);
        
        if (debut >= fin) return;
        
        // Calculer la durée en jours
        const diffTime = Math.abs(fin - debut);
        const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
        
        // Calculer le prix (par mois)
        const dureeMois = diffDays / 30;
        const prixTotal = (dureeMois * loyerMensuel).toFixed(2);
        
        // Afficher le résultat
        displayPriceCalculation(diffDays, dureeMois, prixTotal);
    }
    
    dateDebut.addEventListener('change', calculatePrice);
    dateFin.addEventListener('change', calculatePrice);
}


/**
 * 📌 Afficher le calcul de prix
 */
function displayPriceCalculation(jours, mois, total) {
    let calculator = document.querySelector('.price-calculator');
    
    if (!calculator) {
        calculator = document.createElement('div');
        calculator.className = 'price-calculator';
        
        const form = document.querySelector('.reservation-form form');
        form.appendChild(calculator);
    }
    
    calculator.innerHTML = `
        <h3>💰 Estimation du coût</h3>
        <p><strong>Durée :</strong> ${jours} jours (${mois.toFixed(1)} mois)</p>
        <div class="total-price">${total} €</div>
        <p style="font-size: 0.9rem; opacity: 0.9;">Prix approximatif (hors charges)</p>
    `;
    
    // Animation
    calculator.style.animation = 'pulse 0.5s ease-out';
}


/**
 * 📌 Validation des dates (empêcher dates passées)
 */
function initDateValidation() {
    const dateInputs = document.querySelectorAll('input[type="date"]');
    
    // Définir la date minimum à aujourd'hui
    const today = new Date().toISOString().split('T')[0];
    
    dateInputs.forEach(input => {
        input.setAttribute('min', today);
    });
}


/**
 * 📌 Autocomplétion des champs (bonus)
 * Pourquoi ? Améliorer l'UX en se souvenant des infos
 */
function initAutocomplete() {
    const nomInput = document.querySelector('input[name="nom_locataire"]');
    const emailInput = document.querySelector('input[name="email_locataire"]');
    const telInput = document.querySelector('input[name="telephone"]');
    
    if (!nomInput) return;
    
    // Charger les données sauvegardées
    if (localStorage.getItem('lastNom')) {
        nomInput.value = localStorage.getItem('lastNom');
    }
    if (localStorage.getItem('lastEmail')) {
        emailInput.value = localStorage.getItem('lastEmail');
    }
    if (localStorage.getItem('lastTel')) {
        telInput.value = localStorage.getItem('lastTel');
    }
    
    // Sauvegarder au changement
    nomInput.addEventListener('change', () => localStorage.setItem('lastNom', nomInput.value));
    emailInput.addEventListener('change', () => localStorage.setItem('lastEmail', emailInput.value));
    telInput.addEventListener('change', () => localStorage.setItem('lastTel', telInput.value));
}

initAutocomplete();


// Ajouter les animations CSS
const style = document.createElement('style');
style.textContent = `
    @keyframes slideDown {
        from {
            opacity: 0;
            transform: translateY(-10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes pulse {
        0%, 100% {
            transform: scale(1);
        }
        50% {
            transform: scale(1.02);
        }
    }
    
    .is-invalid {
        animation: shake 0.3s;
    }
    
    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        25% { transform: translateX(-10px); }
        75% { transform: translateX(10px); }
    }
`;
document.head.appendChild(style);