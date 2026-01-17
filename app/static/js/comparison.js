/**
 * Comparison Page
 * Allows comparing two cars side by side with weight and comparability validation
 */

(function() {
    'use strict';

    // DOM Elements - Form
    const car1Select = document.getElementById('car1-select');
    const car2Select = document.getElementById('car2-select');
    const perfWeightInput = document.getElementById('perf-weight');
    const safetyWeightInput = document.getElementById('safety-weight');
    const compareBtn = document.getElementById('compare-btn');
    const resetBtn = document.getElementById('reset-btn');
    const resultsContainer = document.getElementById('results-container');
    const comparisonContent = document.getElementById('comparison-content');
    const errorContainer = document.getElementById('error-container');
    const errorMessage = document.getElementById('error-message');

    // DOM Elements - Weights Modal
    const weightsModal = document.getElementById('weights-modal');
    const weightsModalMessage = document.getElementById('weights-modal-message');
    const weightsModalDetails = document.getElementById('weights-modal-details');
    const weightsModalOk = document.getElementById('weights-modal-ok');

    // DOM Elements - Comparability Modal
    const comparabilityModal = document.getElementById('comparability-modal');
    const comparabilityModalTitle = document.getElementById('comparability-modal-title');
    const comparabilityModalMessage = document.getElementById('comparability-modal-message');
    const comparabilityModalScore = document.getElementById('comparability-modal-score');
    const comparabilityModalLevel = document.getElementById('comparability-modal-level');
    const comparabilityModalWarnings = document.getElementById('comparability-modal-warnings');
    const comparabilityModalWarningsList = document.getElementById('comparability-modal-warnings-list');
    const comparabilityModalCancel = document.getElementById('comparability-modal-cancel');
    const comparabilityModalProceed = document.getElementById('comparability-modal-proceed');

    // State
    let allCars = [];
    let pendingComparisonResult = null; // Holds result awaiting user confirmation
    let isComparing = false; // Prevents multiple simultaneous comparisons

    // Constants
    const WEIGHT_TOLERANCE = 0.01;

    /**
     * Load all cars for dropdowns
     */
    async function loadCars() {
        try {
            const data = await API.getCars(500, 0);
            allCars = data.cars;
            populateDropdowns();
        } catch (error) {
            showError(error.message);
        }
    }

    /**
     * Populate car selection dropdowns
     */
    function populateDropdowns() {
        const options = allCars.map(car => 
            `<option value="${car.id}">${escapeHtml(car.brand)} ${escapeHtml(car.model)} (${car.year})</option>`
        ).join('');

        const defaultOption = '<option value="">Select a vehicle...</option>';
        car1Select.innerHTML = defaultOption + options;
        car2Select.innerHTML = defaultOption + options;
    }

    /**
     * Update compare button state
     */
    function updateCompareButton() {
        const car1 = car1Select.value;
        const car2 = car2Select.value;
        compareBtn.disabled = !car1 || !car2 || car1 === car2 || isComparing;
    }

    // =========================================================================
    // WEIGHT VALIDATION (CLIENT-SIDE)
    // =========================================================================

    /**
     * Validate weights before making API call
     * @param {number|null} perfWeight - Performance weight (0-1) or null
     * @param {number|null} safetyWeight - Safety weight (0-1) or null
     * @returns {{ valid: boolean, perfWeight: number|null, safetyWeight: number|null, error?: string, details?: string }}
     */
    function validateWeights(perfWeight, safetyWeight) {
        // If both are null/empty, that's valid (backend uses defaults)
        if (perfWeight === null && safetyWeight === null) {
            return { valid: true, perfWeight: null, safetyWeight: null };
        }

        // Auto-fill the other weight if only one is provided
        if (perfWeight !== null && safetyWeight === null) {
            safetyWeight = 1 - perfWeight;
        } else if (safetyWeight !== null && perfWeight === null) {
            perfWeight = 1 - safetyWeight;
        }

        // Check individual range [0, 1]
        if (perfWeight < 0 || perfWeight > 1) {
            return {
                valid: false,
                perfWeight,
                safetyWeight,
                error: 'Performance weight must be between 0 and 1.',
                details: `Got: ${perfWeight.toFixed(2)}`
            };
        }

        if (safetyWeight < 0 || safetyWeight > 1) {
            return {
                valid: false,
                perfWeight,
                safetyWeight,
                error: 'Safety weight must be between 0 and 1.',
                details: `Got: ${safetyWeight.toFixed(2)}`
            };
        }

        // Check sum = 1 (with tolerance)
        const sum = perfWeight + safetyWeight;
        if (Math.abs(sum - 1) > WEIGHT_TOLERANCE) {
            return {
                valid: false,
                perfWeight,
                safetyWeight,
                error: 'Performance weight + Safety weight must sum to 1.',
                details: `Got: ${perfWeight.toFixed(2)} + ${safetyWeight.toFixed(2)} = ${sum.toFixed(2)}`
            };
        }

        return { valid: true, perfWeight, safetyWeight };
    }

    /**
     * Show the invalid weights modal
     * @param {string} message - Main message
     * @param {string} details - Details about the values
     */
    function showWeightsModal(message, details) {
        weightsModalMessage.textContent = message;
        weightsModalDetails.textContent = details || '';
        weightsModal.style.display = 'flex';
    }

    /**
     * Hide the invalid weights modal
     */
    function hideWeightsModal() {
        weightsModal.style.display = 'none';
    }

    // =========================================================================
    // COMPARABILITY CONFIRMATION
    // =========================================================================

    /**
     * Show the comparability warning modal
     * @param {Object} data - Comparison result data
     * @returns {Promise<boolean>} - Resolves true if user proceeds, false if cancelled
     */
    function showComparabilityModal(data) {
        return new Promise((resolve) => {
            const level = data.comparabilityLevel;
            const score = data.comparabilityScore;
            const warnings = data.warnings || [];

            // Set title based on level
            if (level === 'LOW') {
                comparabilityModalTitle.textContent = '⛔ Low Comparability Warning';
                comparabilityModalMessage.textContent = 
                    'Comparison is likely not meaningful because the vehicles are structurally different ' +
                    '(body type, year gap, or engine type). Proceed only if you understand the limitations.';
            } else {
                comparabilityModalTitle.textContent = '⚠️ Medium Comparability Warning';
                comparabilityModalMessage.textContent = 
                    'Comparison may be less reliable because the vehicles differ in key attributes ' +
                    '(body type, year, or engine type).';
            }

            // Set score and level display
            comparabilityModalScore.textContent = score !== undefined ? score.toFixed(2) : 'N/A';
            comparabilityModalLevel.textContent = level || 'N/A';
            
            // Style the level badge
            comparabilityModalLevel.className = 'detail-value comparability-badge comparability-' + (level || '').toLowerCase();

            // Show warnings if any
            if (warnings.length > 0) {
                comparabilityModalWarnings.style.display = 'block';
                comparabilityModalWarningsList.innerHTML = warnings
                    .map(w => `<li>${escapeHtml(w)}</li>`)
                    .join('');
            } else {
                comparabilityModalWarnings.style.display = 'none';
            }

            // Set up button handlers (one-time)
            const handleProceed = () => {
                cleanup();
                resolve(true);
            };

            const handleCancel = () => {
                cleanup();
                resolve(false);
            };

            const handleOverlayClick = (e) => {
                if (e.target === comparabilityModal) {
                    handleCancel();
                }
            };

            const cleanup = () => {
                comparabilityModalProceed.removeEventListener('click', handleProceed);
                comparabilityModalCancel.removeEventListener('click', handleCancel);
                comparabilityModal.removeEventListener('click', handleOverlayClick);
                comparabilityModal.style.display = 'none';
            };

            comparabilityModalProceed.addEventListener('click', handleProceed);
            comparabilityModalCancel.addEventListener('click', handleCancel);
            comparabilityModal.addEventListener('click', handleOverlayClick);

            comparabilityModal.style.display = 'flex';
        });
    }

    // =========================================================================
    // COMPARISON FLOW
    // =========================================================================

    /**
     * Perform comparison with all validations
     */
    async function performComparison() {
        if (isComparing) return;

        const car1Id = parseInt(car1Select.value);
        const car2Id = parseInt(car2Select.value);

        // Parse weights (null if empty)
        let perfWeight = perfWeightInput.value.trim() !== '' ? parseFloat(perfWeightInput.value) : null;
        let safetyWeight = safetyWeightInput.value.trim() !== '' ? parseFloat(safetyWeightInput.value) : null;

        // Handle NaN from parseFloat
        if (perfWeight !== null && isNaN(perfWeight)) {
            showWeightsModal('Invalid performance weight.', 'Please enter a valid number.');
            return;
        }
        if (safetyWeight !== null && isNaN(safetyWeight)) {
            showWeightsModal('Invalid safety weight.', 'Please enter a valid number.');
            return;
        }

        // Step 1: Client-side weight validation (BLOCKING)
        const weightValidation = validateWeights(perfWeight, safetyWeight);
        if (!weightValidation.valid) {
            showWeightsModal(weightValidation.error, weightValidation.details);
            return; // Do NOT call API
        }

        // Use validated/auto-filled weights
        perfWeight = weightValidation.perfWeight;
        safetyWeight = weightValidation.safetyWeight;

        // Update UI state
        hideError();
        isComparing = true;
        compareBtn.disabled = true;
        compareBtn.textContent = 'Comparing...';

        try {
            // Step 2: Call compare API
            const data = await API.compareCars(car1Id, car2Id, perfWeight, safetyWeight);

            // Step 3: Check for backend weight error (defensive)
            // This should not happen with client-side validation, but just in case
            if (data.error && (data.error === 'invalid_weights' || 
                (data.message && data.message.includes('Weights must sum to')))) {
                showWeightsModal(
                    'Invalid weights (server validation).',
                    data.message || 'Please adjust your weights.'
                );
                return;
            }

            // Step 4: Check comparability level
            const level = data.comparabilityLevel;

            if (level === 'HIGH') {
                // HIGH comparability: show results immediately
                renderComparison(data);
            } else if (level === 'MEDIUM' || level === 'LOW') {
                // MEDIUM or LOW: show confirmation modal
                pendingComparisonResult = data;
                const shouldProceed = await showComparabilityModal(data);

                if (shouldProceed) {
                    renderComparison(pendingComparisonResult);
                }
                // If cancelled, don't show results (keep previous state)
                pendingComparisonResult = null;
            } else {
                // Unknown level (fallback): show results
                renderComparison(data);
            }

        } catch (error) {
            // Check if it's a weight validation error from backend
            if (error.code === 'invalid_weights' || 
                (error.message && error.message.includes('Weights must sum to'))) {
                showWeightsModal(
                    'Invalid weights.',
                    error.message || 'Performance weight + Safety weight must sum to 1.'
                );
            } else {
                showError(error.message);
            }
        } finally {
            isComparing = false;
            compareBtn.disabled = false;
            compareBtn.textContent = 'Compare Vehicles';
            updateCompareButton();
        }
    }

    /**
     * Render comparison results
     * @param {Object} data
     */
    function renderComparison(data) {
        resultsContainer.style.display = 'block';

        const car1 = data.car1;
        const car2 = data.car2;
        const winner = data.winner;
        const isDraw = winner === 'draw' || winner === 'TIE';

        const car1Score = formatScore(car1.totalScore);
        const car2Score = formatScore(car2.totalScore);

        // Determine comparability badge class
        const compLevel = (data.comparabilityLevel || '').toUpperCase();
        let compBadgeClass = 'comparability-high';
        if (compLevel === 'MEDIUM') compBadgeClass = 'comparability-medium';
        if (compLevel === 'LOW') compBadgeClass = 'comparability-low';

        comparisonContent.innerHTML = `
            <div class="comparison-grid">
                <div class="comparison-car ${!isDraw && (winner === 'car1' || winner === 'A') ? 'winner' : ''}">
                    <h3>${escapeHtml(car1.brand)} ${escapeHtml(car1.model)}</h3>
                    <p class="text-muted">${car1.year}</p>
                    <div class="comparison-score ${car1Score.className}">${car1Score.value}</div>
                    <p class="text-muted">Total Score</p>
                    ${!isDraw && (winner === 'car1' || winner === 'A') ? '<span class="winner-badge">Winner</span>' : ''}
                    
                    <div class="mt-lg">
                        <div class="detail-row">
                            <span class="detail-label">Performance</span>
                            <span class="detail-value">${car1.performanceScore?.toFixed(1) || 'N/A'}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">Safety</span>
                            <span class="detail-value">${car1.safetyScore?.toFixed(1) || 'N/A'}</span>
                        </div>
                    </div>
                </div>
                
                <div class="comparison-vs">
                    <span class="vs-text">VS</span>
                </div>
                
                <div class="comparison-car ${!isDraw && (winner === 'car2' || winner === 'B') ? 'winner' : ''}">
                    <h3>${escapeHtml(car2.brand)} ${escapeHtml(car2.model)}</h3>
                    <p class="text-muted">${car2.year}</p>
                    <div class="comparison-score ${car2Score.className}">${car2Score.value}</div>
                    <p class="text-muted">Total Score</p>
                    ${!isDraw && (winner === 'car2' || winner === 'B') ? '<span class="winner-badge">Winner</span>' : ''}
                    
                    <div class="mt-lg">
                        <div class="detail-row">
                            <span class="detail-label">Performance</span>
                            <span class="detail-value">${car2.performanceScore?.toFixed(1) || 'N/A'}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">Safety</span>
                            <span class="detail-value">${car2.safetyScore?.toFixed(1) || 'N/A'}</span>
                        </div>
                    </div>
                </div>
            </div>
            
            ${isDraw ? `
                <div class="text-center mt-lg">
                    <span class="winner-badge" style="background-color: #718096;">Draw</span>
                </div>
            ` : ''}
            
            <div class="comparison-meta">
                <div class="meta-grid">
                    <div class="meta-item">
                        <div class="meta-label">Score Delta</div>
                        <div class="meta-value">${data.delta?.toFixed(2) || '0.00'}</div>
                    </div>
                    <div class="meta-item">
                        <div class="meta-label">Comparability Score</div>
                        <div class="meta-value">${data.comparabilityScore?.toFixed(2) || 'N/A'}</div>
                    </div>
                    <div class="meta-item">
                        <div class="meta-label">Comparability Level</div>
                        <div class="meta-value"><span class="comparability-badge ${compBadgeClass}">${escapeHtml(data.comparabilityLevel || 'N/A')}</span></div>
                    </div>
                    <div class="meta-item">
                        <div class="meta-label">Performance Weight</div>
                        <div class="meta-value">${data.weights?.performance?.toFixed(2) || '0.50'}</div>
                    </div>
                    <div class="meta-item">
                        <div class="meta-label">Safety Weight</div>
                        <div class="meta-value">${data.weights?.safety?.toFixed(2) || '0.50'}</div>
                    </div>
                </div>
            </div>
            
            ${data.warnings && data.warnings.length > 0 ? `
                <div class="warnings-section">
                    <h3>⚠ Warnings</h3>
                    <ul class="warnings-list">
                        ${data.warnings.map(w => `<li>${escapeHtml(w)}</li>`).join('')}
                    </ul>
                </div>
            ` : ''}
        `;

        // Scroll to results
        resultsContainer.scrollIntoView({ behavior: 'smooth' });
    }

    /**
     * Reset form
     */
    function resetForm() {
        car1Select.value = '';
        car2Select.value = '';
        perfWeightInput.value = '';
        safetyWeightInput.value = '';
        resultsContainer.style.display = 'none';
        pendingComparisonResult = null;
        hideError();
        updateCompareButton();
    }

    /**
     * Show error message
     * @param {string} message
     */
    function showError(message) {
        errorContainer.style.display = 'block';
        errorMessage.textContent = message;
    }

    /**
     * Hide error message
     */
    function hideError() {
        errorContainer.style.display = 'none';
    }

    // =========================================================================
    // EVENT LISTENERS
    // =========================================================================

    car1Select.addEventListener('change', updateCompareButton);
    car2Select.addEventListener('change', updateCompareButton);
    compareBtn.addEventListener('click', performComparison);
    resetBtn.addEventListener('click', resetForm);

    // Weights modal OK button
    weightsModalOk.addEventListener('click', hideWeightsModal);

    // Close weights modal on overlay click
    weightsModal.addEventListener('click', (e) => {
        if (e.target === weightsModal) {
            hideWeightsModal();
        }
    });

    // Initialize
    loadCars();
})();
