/* ============================================
   ENAMYA002.JS - Configuration DataTables
   📌 Rôle : Tableaux interactifs (tri, recherche, export)
   ============================================ */

/**
 * 📌 Pourquoi DataTables ?
 * - Tri par colonne en un clic
 * - Recherche en temps réel
 * - Pagination automatique
 * - Export Excel/PDF
 * - Responsive
 */

document.addEventListener('DOMContentLoaded', function() {
    // Vérifier que jQuery et DataTables sont chargés
    if (typeof jQuery === 'undefined' || typeof jQuery.fn.DataTable === 'undefined') {
        console.warn('⚠️ jQuery ou DataTables non chargé');
        return;
    }
    
    initAppartementsTable();
    initLocationsTable();
});


/**
 * 📌 Initialiser le tableau des appartements
 */
function initAppartementsTable() {
    const table = $('#tableAppartements');
    if (table.length === 0) return; // Table n'existe pas sur cette page
    
    table.DataTable({
        // Traduction en français
        language: {
            url: '//cdn.datatables.net/plug-ins/1.13.7/i18n/fr-FR.json'
        },
        
        // Nombre de lignes par page
        pageLength: 10,
        lengthMenu: [[5, 10, 25, 50, -1], [5, 10, 25, 50, "Tous"]],
        
        // Tri par défaut (colonne 3 = date, décroissant)
        order: [[3, 'desc']],
        
        // Boutons d'export
        dom: 'Bfrtip',
        buttons: [
            {
                extend: 'copy',
                text: '📋 Copier',
                exportOptions: {
                    columns: ':visible'
                }
            },
            {
                extend: 'excel',
                text: '📊 Excel',
                title: 'Liste_Appartements',
                exportOptions: {
                    columns: ':visible'
                }
            },
            {
                extend: 'pdf',
                text: '📄 PDF',
                title: 'Liste des Appartements',
                orientation: 'landscape',
                pageSize: 'A4',
                exportOptions: {
                    columns: ':visible'
                },
                customize: function(doc) {
                    // Personnaliser le PDF
                    doc.styles.title = {
                        color: '#1e3c72',
                        fontSize: '20',
                        alignment: 'center',
                        bold: true,
                        margin: [0, 0, 0, 20]
                    };
                    doc.styles.tableHeader = {
                        bold: true,
                        fontSize: 11,
                        color: 'white',
                        fillColor: '#1e3c72',
                        alignment: 'center'
                    };
                }
            },
            {
                extend: 'print',
                text: '🖨️ Imprimer',
                title: 'Liste des Appartements',
                exportOptions: {
                    columns: ':visible'
                }
            }
        ],
        
        // Responsive (s'adapte aux mobiles)
        responsive: true,
        
        // Colonnes personnalisées
        columnDefs: [
            {
                // Colonne "Prix" : aligner à droite
                targets: 2,
                className: 'dt-right'
            },
            {
                // Colonne "Statut" : centrer
                targets: 4,
                className: 'dt-center'
            },
            {
                // Colonne "Actions" : ne pas trier
                targets: 5,
                orderable: false,
                searchable: false
            }
        ],
        
        // Callback après initialisation
        initComplete: function() {
            console.log('✅ Tableau des appartements initialisé');
            
            // Ajouter un filtre personnalisé pour le statut
            this.api().columns(4).every(function() {
                const column = this;
                const select = $('<select class="filter-select"><option value="">Tous les statuts</option></select>')
                    .appendTo($('#filterStatut'))
                    .on('change', function() {
                        const val = $.fn.dataTable.util.escapeRegex($(this).val());
                        column.search(val ? val : '', true, false).draw();
                    });
                
                // Remplir le select avec les valeurs uniques
                column.data().unique().sort().each(function(d) {
                    const text = $(d).text(); // Extraire le texte du HTML
                    select.append('<option value="' + text + '">' + text + '</option>');
                });
            });
        },
        
        // Animation lors du tri/recherche
        drawCallback: function() {
            // Animer les lignes
            $('.dataTable tbody tr').css({
                'opacity': '0',
                'transform': 'translateX(-20px)'
            }).animate({
                'opacity': '1',
                'transform': 'translateX(0)'
            }, 300);
        }
    });
}


/**
 * 📌 Initialiser le tableau des locations
 */
function initLocationsTable() {
    const table = $('#tableLocations');
    if (table.length === 0) return;
    
    table.DataTable({
        language: {
            url: '//cdn.datatables.net/plug-ins/1.13.7/i18n/fr-FR.json'
        },
        pageLength: 25,
        order: [[2, 'desc']], // Tri par date de début
        
        // Coloration des lignes selon le statut
        createdRow: function(row, data, dataIndex) {
            const statut = $(row).find('td:eq(5)').text().trim();
            
            if (statut === 'Payé') {
                $(row).css('background-color', '#d4edda');
            } else if (statut === 'Annulé') {
                $(row).css('background-color', '#f8d7da');
            } else if (statut === 'Réservé') {
                $(row).css('background-color', '#fff3cd');
            }
        },
        
        // Boutons d'export
        dom: 'Bfrtip',
        buttons: [
            {
                extend: 'excel',
                text: '📊 Excel',
                title: 'Locations'
            },
            {
                extend: 'pdf',
                text: '📄 PDF',
                title: 'Historique des Locations',
                orientation: 'landscape'
            }
        ],
        
        responsive: true,
        
        initComplete: function() {
            console.log('✅ Tableau des locations initialisé');
        }
    });
}


/**
 * 📌 Fonction pour rafraîchir un tableau
 * Pourquoi ? Utile après ajout/suppression via AJAX
 */
function refreshTable(tableId) {
    const table = $(tableId).DataTable();
    table.ajax.reload(null, false); // false = rester sur la page actuelle
}


/**
 * 📌 Exporter un tableau personnalisé
 */
function exportTableCustom(tableId, format) {
    const table = $(tableId).DataTable();
    
    switch(format) {
        case 'excel':
            table.button('.buttons-excel').trigger();
            break;
        case 'pdf':
            table.button('.buttons-pdf').trigger();
            break;
        case 'print':
            table.button('.buttons-print').trigger();
            break;
    }
}


/**
 * 📌 Filtrer le tableau par valeur
 */
function filterTable(tableId, columnIndex, value) {
    const table = $(tableId).DataTable();
    table.column(columnIndex).search(value).draw();
}


/**
 * 📌 Réinitialiser tous les filtres
 */
function resetTableFilters(tableId) {
    const table = $(tableId).DataTable();
    table.search('').columns().search('').draw();
}