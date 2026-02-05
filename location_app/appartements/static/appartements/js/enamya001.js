/* ============================================
   ENAMYA001.JS - Scripts Globaux
   📌 Rôle : Fonctions communes à tout le site
   ============================================ */

// Attendre que le DOM soit chargé
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 GestionLocation - Scripts chargés');
    
    // Initialiser toutes les fonctionnalités
    initConfirmations();
    initAlerts();
    initAnimations();
    initMobileMenu();
});


/**
 * 📌 Confirmations avant suppression/action importante
 * Pourquoi ? Éviter les suppressions accidentelles
 */
function initConfirmations() {
    // Sélectionner tous les boutons de suppression
    const deleteButtons = document.querySelectorAll('.btn-danger, [data-confirm]');
    
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const message = this.getAttribute('data-confirm') || 
                           'Êtes-vous sûr de vouloir effectuer cette action ?';
            
            if (!confirm(message)) {
                e.preventDefault(); // Annuler l'action
            }
        });
    });
}


/**
 * 📌 Auto-fermeture des alertes
 * Pourquoi ? Améliorer l'UX (messages disparaissent automatiquement)
 */
function initAlerts() {
    const alerts = document.querySelectorAll('.alert');
    
    alerts.forEach(alert => {
        // Ajouter un bouton de fermeture
        const closeBtn = document.createElement('span');
        closeBtn.innerHTML = '&times;';
        closeBtn.style.cssText = `
            float: right;
            font-size: 1.5rem;
            font-weight: bold;
            cursor: pointer;
            margin-left: 10px;
        `;
        
        closeBtn.addEventListener('click', () => {
            alert.style.transition = 'opacity 0.3s';
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        });
        
        alert.insertBefore(closeBtn, alert.firstChild);
        
        // Auto-fermeture après 5 secondes
        setTimeout(() => {
            alert.style.transition = 'opacity 0.5s';
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 500);
        }, 5000);
    });
}


/**
 * 📌 Animations au scroll
 * Pourquoi ? Rendre le site plus vivant et moderne
 */
function initAnimations() {
    const cards = document.querySelectorAll('.card');
    
    // Observer pour détecter quand les éléments entrent dans le viewport
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '0';
                entry.target.style.transform = 'translateY(20px)';
                entry.target.style.transition = 'all 0.6s ease-out';
                
                setTimeout(() => {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }, 100);
                
                observer.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.1
    });
    
    cards.forEach(card => observer.observe(card));
}


/**
 * 📌 Menu mobile responsive
 * Pourquoi ? Navigation adaptée aux petits écrans
 */
function initMobileMenu() {
    const navbar = document.querySelector('.navbar');
    if (!navbar) return;
    
    // Créer le bouton hamburger sur mobile
    if (window.innerWidth <= 768) {
        const menuToggle = document.createElement('button');
        menuToggle.innerHTML = '☰';
        menuToggle.style.cssText = `
            background: none;
            border: none;
            color: white;
            font-size: 1.8rem;
            cursor: pointer;
            display: none;
        `;
        
        // Afficher le bouton sur mobile
        if (window.innerWidth <= 768) {
            menuToggle.style.display = 'block';
        }
        
        menuToggle.addEventListener('click', () => {
            const links = navbar.querySelectorAll('a');
            links.forEach(link => {
                link.style.display = link.style.display === 'none' ? 'block' : 'none';
            });
        });
        
        navbar.insertBefore(menuToggle, navbar.firstChild);
    }
}


/**
 * 📌 Fonction utilitaire : Formatter les prix
 * Pourquoi ? Afficher les prix de manière uniforme
 */
function formatPrice(price) {
    return new Intl.NumberFormat('fr-FR', {
        style: 'currency',
        currency: 'EUR'
    }).format(price);
}


/**
 * 📌 Fonction utilitaire : Formatter les dates
 * Pourquoi ? Afficher les dates en français
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return new Intl.DateTimeFormat('fr-FR', {
        day: '2-digit',
        month: 'long',
        year: 'numeric'
    }).format(date);
}


/**
 * 📌 Copier dans le presse-papier
 * Pourquoi ? Permettre de copier facilement des infos (email, téléphone, etc.)
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        // Afficher une notification
        showNotification('✅ Copié !', 'success');
    }).catch(err => {
        console.error('Erreur de copie:', err);
    });
}


/**
 * 📌 Afficher une notification toast
 * Pourquoi ? Feedback visuel pour les actions utilisateur
 */
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 9999;
        min-width: 250px;
        animation: slideIn 0.3s ease-out;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-in';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Ajouter les animations CSS dynamiquement
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(400px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);


/**
 * 📌 Validation de formulaire en temps réel
 * Pourquoi ? Feedback immédiat pour l'utilisateur
 */
function initFormValidation() {
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        const inputs = form.querySelectorAll('input[required], select[required], textarea[required]');
        
        inputs.forEach(input => {
            input.addEventListener('blur', function() {
                if (!this.value.trim()) {
                    this.style.borderColor = '#e74c3c';
                } else {
                    this.style.borderColor = '#27ae60';
                }
            });
        });
    });
}

// Initialiser la validation
initFormValidation();