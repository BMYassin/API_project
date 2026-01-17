/**
 * Evaluation Page
 * Displays evaluation scores for a single car
 */

(function() {
    'use strict';

    const carId = window.CAR_ID;

    // DOM Elements
    const evalTitle = document.getElementById('eval-title');
    const backLink = document.getElementById('back-link');
    const evalContainer = document.getElementById('evaluation-container');
    const errorContainer = document.getElementById('error-container');
    const errorMessage = document.getElementById('error-message');

    /**
     * Load evaluation data from API
     */
    async function loadEvaluation() {
        backLink.href = `/cars/${carId}`;
        
        try {
            // Fetch car details and evaluation in parallel
            const [car, evaluation] = await Promise.all([
                API.getCar(carId),
                API.getEvaluation(carId)
            ]);
            
            // Combine car data with evaluation data
            const data = {
                car: car,
                performanceScore: evaluation.performanceScore,
                safetyScore: evaluation.safetyScore,
                warnings: evaluation.warnings
            };
            
            renderEvaluation(data);
        } catch (error) {
            showErrorState(error.message);
        }
    }

    /**
     * Render evaluation results
     * @param {Object} data
     */
    function renderEvaluation(data) {
        evalTitle.textContent = `Evaluation: ${data.car.brand} ${data.car.model} (${data.car.year})`;

        const perfScore = formatScore(data.performanceScore);
        const safetyScore = formatScore(data.safetyScore);

        let html = `
            <div class="score-cards">
                <div class="score-card">
                    <div class="score-card-label">Performance Score</div>
                    <div class="score-card-value ${perfScore.className}">${perfScore.value}</div>
                </div>
                <div class="score-card">
                    <div class="score-card-label">Safety Score</div>
                    <div class="score-card-value ${safetyScore.className}">${safetyScore.value}</div>
                </div>
            </div>
        `;

        // Score breakdown
        html += `
            <div class="detail-section">
                <h3>Score Details</h3>
                <div class="car-detail-grid">
                    <div>
                        <h4>Performance Metrics</h4>
                        ${renderMetricList([
                            { label: 'Horsepower', value: data.car.horsepower ? data.car.horsepower + ' hp' : 'N/A' },
                            { label: 'Torque', value: data.car.torque ? data.car.torque + ' lb-ft' : 'N/A' }
                        ])}
                    </div>
                    <div>
                        <h4>Safety Ratings</h4>
                        ${data.car.safetyData ? renderMetricList([
                            { label: 'Overall', value: renderStars(data.car.safetyData.overallRating) },
                            { label: 'Front Crash', value: renderStars(data.car.safetyData.frontalRating) },
                            { label: 'Side Crash', value: renderStars(data.car.safetyData.sideRating) },
                            { label: 'Rollover', value: renderStars(data.car.safetyData.rolloverRating) }
                        ]) : '<p class="text-muted">No safety data available</p>'}
                    </div>
                </div>
            </div>
        `;

        // Warnings
        if (data.warnings && data.warnings.length > 0) {
            html += `
                <div class="warnings-section">
                    <h3>⚠ Warnings</h3>
                    <ul class="warnings-list">
                        ${data.warnings.map(w => `<li>${escapeHtml(w)}</li>`).join('')}
                    </ul>
                </div>
            `;
        }

        evalContainer.innerHTML = html;
    }

    /**
     * Render a list of metrics
     * @param {Array} metrics
     * @returns {string}
     */
    function renderMetricList(metrics) {
        return metrics.map(m => `
            <div class="detail-row">
                <span class="detail-label">${m.label}</span>
                <span class="detail-value">${m.value}</span>
            </div>
        `).join('');
    }

    /**
     * Render star rating
     * @param {number} rating
     * @returns {string}
     */
    function renderStars(rating) {
        if (!rating) return 'N/A';
        return '★'.repeat(rating) + '☆'.repeat(5 - rating);
    }

    /**
     * Show error state
     * @param {string} message
     */
    function showErrorState(message) {
        evalTitle.textContent = 'Evaluation Error';
        evalContainer.style.display = 'none';
        errorContainer.style.display = 'block';
        errorMessage.textContent = message;
    }

    // Initialize
    loadEvaluation();
})();
