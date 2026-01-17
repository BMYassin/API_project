/**
 * Filters Page
 * Allows filtering cars by various criteria
 */

(function() {
    'use strict';

    // DOM Elements
    const tabButtons = document.querySelectorAll('.tab-btn');
    const filterForms = document.querySelectorAll('.filter-form');
    const resultsContainer = document.getElementById('filter-results-container');
    const resultsCount = document.getElementById('filter-results-count');
    
    // Filter-specific elements
    const bodyTypeSelect = document.getElementById('body-type-select');
    const engineTypeSelect = document.getElementById('engine-type-select');

    let metaOptions = null;

    /**
     * Load metadata options for dropdowns
     */
    async function loadMetaOptions() {
        try {
            metaOptions = await API.getMetaOptions();
            populateDropdowns();
        } catch (error) {
            console.error('Failed to load meta options:', error);
        }
    }

    /**
     * Populate filter dropdowns with metadata
     */
    function populateDropdowns() {
        if (!metaOptions) return;

        // Body types
        const bodyOptions = metaOptions.bodyTypes.map(bt => 
            `<option value="${escapeHtml(bt)}">${escapeHtml(bt)}</option>`
        ).join('');
        bodyTypeSelect.innerHTML = '<option value="">Select body type...</option>' + bodyOptions;

        // Engine types
        const engineOptions = metaOptions.engineTypes.map(et => 
            `<option value="${escapeHtml(et)}">${escapeHtml(et)}</option>`
        ).join('');
        engineTypeSelect.innerHTML = '<option value="">Select engine type...</option>' + engineOptions;
    }

    /**
     * Switch active filter tab
     * @param {string} filterType
     */
    function switchTab(filterType) {
        // Update tab buttons
        tabButtons.forEach(btn => {
            btn.classList.toggle('active', btn.dataset.filter === filterType);
        });

        // Show/hide filter forms
        filterForms.forEach(form => {
            const formType = form.id.replace('filter-', '');
            form.classList.toggle('hidden', formType !== filterType);
        });
    }

    /**
     * Apply filter based on endpoint type
     * @param {string} endpoint
     */
    async function applyFilter(endpoint) {
        showLoading(resultsContainer);
        resultsCount.textContent = '';

        try {
            let data;
            
            switch (endpoint) {
                case 'price':
                    const minPrice = document.getElementById('min-price').value || null;
                    const maxPrice = document.getElementById('max-price').value || null;
                    data = await API.filterByPrice(minPrice, maxPrice);
                    break;
                    
                case 'body-type':
                    const bodyType = bodyTypeSelect.value;
                    if (!bodyType) {
                        showFilterError('Please select a body type');
                        return;
                    }
                    data = await API.filterByBodyType(bodyType);
                    break;
                    
                case 'engine-type':
                    const engineType = engineTypeSelect.value;
                    if (!engineType) {
                        showFilterError('Please select an engine type');
                        return;
                    }
                    data = await API.filterByEngineType(engineType);
                    break;
                    
                case 'performance-score':
                    const minPerfScore = document.getElementById('min-perf-score').value || 0;
                    data = await API.filterByPerformanceScore(minPerfScore);
                    break;
                    
                case 'safety-score':
                    const minSafetyScore = document.getElementById('min-safety-score').value || 0;
                    data = await API.filterBySafetyScore(minSafetyScore);
                    break;
                    
                case 'total-score':
                    const minTotalScore = document.getElementById('min-total-score').value || 0;
                    data = await API.filterByTotalScore(minTotalScore);
                    break;
                    
                default:
                    showFilterError('Unknown filter type');
                    return;
            }

            renderResults(data);
        } catch (error) {
            showFilterError(error.message);
        }
    }

    /**
     * Render filter results
     * @param {Object} data
     */
    function renderResults(data) {
        const cars = data.cars || [];
        const total = data.total || cars.length;

        resultsCount.textContent = `${total} vehicle${total !== 1 ? 's' : ''} found`;

        if (cars.length === 0) {
            resultsContainer.innerHTML = `
                <div class="placeholder-text">
                    <p>No vehicles match your filter criteria.</p>
                </div>
            `;
            return;
        }

        resultsContainer.innerHTML = cars.map(car => createCarCard(car)).join('');
    }

    /**
     * Show filter error
     * @param {string} message
     */
    function showFilterError(message) {
        resultsCount.textContent = '';
        resultsContainer.innerHTML = `
            <div class="error-message">
                <p>${escapeHtml(message)}</p>
            </div>
        `;
    }

    // Event Listeners
    
    // Tab switching
    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            switchTab(btn.dataset.filter);
        });
    });

    // Filter submit buttons
    document.querySelectorAll('.filter-submit').forEach(btn => {
        btn.addEventListener('click', () => {
            applyFilter(btn.dataset.endpoint);
        });
    });

    // Allow Enter key to submit
    document.querySelectorAll('.filter-form input').forEach(input => {
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                const form = input.closest('.filter-form');
                const submitBtn = form.querySelector('.filter-submit');
                if (submitBtn) {
                    applyFilter(submitBtn.dataset.endpoint);
                }
            }
        });
    });

    // Initialize
    loadMetaOptions();
})();
