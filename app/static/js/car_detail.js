/**
 * Car Detail Page
 * Displays detailed information for a single car
 */

(function() {
    'use strict';

    const carId = window.CAR_ID;

    // DOM Elements
    const carTitle = document.getElementById('car-title');
    const carDetail = document.getElementById('car-detail');
    const carActions = document.getElementById('car-actions');
    const evaluationLink = document.getElementById('evaluation-link');
    const errorContainer = document.getElementById('error-container');
    const errorMessage = document.getElementById('error-message');

    /**
     * Load car details from API
     */
    async function loadCarDetail() {
        try {
            const car = await API.getCar(carId);
            renderCarDetail(car);
        } catch (error) {
            showErrorState(error.message);
        }
    }

    /**
     * Render car details
     * @param {Object} car
     */
    function renderCarDetail(car) {
        carTitle.textContent = `${car.brand} ${car.model}`;
        evaluationLink.href = `/cars/${car.id}/evaluation`;
        carActions.style.display = 'block';

        carDetail.innerHTML = `
            <div class="detail-section">
                <h3>Basic Information</h3>
                <div class="detail-row">
                    <span class="detail-label">Brand</span>
                    <span class="detail-value">${escapeHtml(car.brand)}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Model</span>
                    <span class="detail-value">${escapeHtml(car.model)}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Year</span>
                    <span class="detail-value">${car.year}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Price</span>
                    <span class="detail-value detail-price">${formatPrice(car.price)}</span>
                </div>
            </div>
            
            <div class="detail-section">
                <h3>Specifications</h3>
                <div class="detail-row">
                    <span class="detail-label">Body Type</span>
                    <span class="detail-value">${escapeHtml(car.bodyType || 'N/A')}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Engine Type</span>
                    <span class="detail-value">${escapeHtml(car.engineType || 'N/A')}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Horsepower</span>
                    <span class="detail-value">${car.horsepower ? car.horsepower + ' hp' : 'N/A'}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Torque</span>
                    <span class="detail-value">${car.torque ? car.torque + ' lb-ft' : 'N/A'}</span>
                </div>
            </div>
            
            ${car.performanceData ? `
            <div class="detail-section">
                <h3>Performance Data</h3>
                <div class="detail-row">
                    <span class="detail-label">Acceleration (0-60)</span>
                    <span class="detail-value">${car.performanceData.acceleration ? car.performanceData.acceleration + 's' : 'N/A'}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Top Speed</span>
                    <span class="detail-value">${car.performanceData.topSpeed ? car.performanceData.topSpeed + ' mph' : 'N/A'}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Fuel Consumption</span>
                    <span class="detail-value">${car.performanceData.fuelConsumption ? car.performanceData.fuelConsumption + ' mpg' : 'N/A'}</span>
                </div>
            </div>
            ` : ''}
            
            ${car.safetyData ? `
            <div class="detail-section">
                <h3>Safety Ratings (NHTSA)</h3>
                <div class="detail-row">
                    <span class="detail-label">Overall Rating</span>
                    <span class="detail-value">${renderStars(car.safetyData.overallRating)}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Front Crash</span>
                    <span class="detail-value">${renderStars(car.safetyData.frontalRating)}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Side Crash</span>
                    <span class="detail-value">${renderStars(car.safetyData.sideRating)}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Rollover</span>
                    <span class="detail-value">${renderStars(car.safetyData.rolloverRating)}</span>
                </div>
            </div>
            ` : ''}
        `;
    }

    /**
     * Render star rating
     * @param {number} rating
     * @returns {string}
     */
    function renderStars(rating) {
        if (!rating) return 'N/A';
        return '★'.repeat(rating) + '☆'.repeat(5 - rating) + ` (${rating}/5)`;
    }

    /**
     * Show error state
     * @param {string} message
     */
    function showErrorState(message) {
        carTitle.textContent = 'Vehicle Not Found';
        carDetail.style.display = 'none';
        carActions.style.display = 'none';
        errorContainer.style.display = 'block';
        errorMessage.textContent = message;
    }

    // Initialize
    loadCarDetail();
})();
