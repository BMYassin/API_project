/**
 * API Client Module
 * Centralized API calls for the Car Evaluation System
 */

const API = {
    BASE_URL: '/api/v1',

    /**
     * Make a GET request to the API
     * @param {string} endpoint - API endpoint (without base URL)
     * @param {Object} params - Query parameters
     * @returns {Promise<Object>} Response data
     */
    async get(endpoint, params = {}) {
        const url = new URL(this.BASE_URL + endpoint, window.location.origin);
        
        Object.entries(params).forEach(([key, value]) => {
            if (value !== null && value !== undefined && value !== '') {
                url.searchParams.append(key, value);
            }
        });

        try {
            const response = await fetch(url.toString());
            const data = await response.json();
            
            if (!response.ok) {
                throw new APIError(
                    data.message || data.error || 'An error occurred',
                    response.status,
                    data.error
                );
            }
            
            return data;
        } catch (error) {
            if (error instanceof APIError) {
                throw error;
            }
            throw new APIError('Network error. Please check your connection.', 0, 'network_error');
        }
    },

    // -------------------------------------------------------------------------
    // Cars Endpoints
    // -------------------------------------------------------------------------

    /**
     * Get paginated list of cars
     * @param {number} limit - Number of results per page
     * @param {number} offset - Offset for pagination
     * @param {string|null} sortBy - Field to sort by (e.g., 'price')
     * @param {string|null} order - Sort order ('asc' or 'desc')
     * @returns {Promise<Object>} { cars, total, limit, offset }
     */
    async getCars(limit = 12, offset = 0, sortBy = null, order = null) {
        return this.get('/cars', { limit, offset, sortBy, order });
    },

    /**
     * Get a single car by ID
     * @param {number} carId - Car ID
     * @returns {Promise<Object>} Car details
     */
    async getCar(carId) {
        return this.get(`/cars/${carId}`);
    },

    /**
     * Get evaluation for a car
     * @param {number} carId - Car ID
     * @returns {Promise<Object>} Evaluation results
     */
    async getEvaluation(carId) {
        return this.get(`/cars/${carId}/evaluation`);
    },

    /**
     * Compare two cars
     * @param {number} car1Id - First car ID
     * @param {number} car2Id - Second car ID
     * @param {number|null} performanceWeight - Optional performance weight
     * @param {number|null} safetyWeight - Optional safety weight
     * @returns {Promise<Object>} Comparison results
     */
    async compareCars(car1Id, car2Id, performanceWeight = null, safetyWeight = null) {
        const params = {
            car1_id: car1Id,
            car2_id: car2Id
        };
        
        if (performanceWeight !== null) {
            params.performanceWeight = performanceWeight;
        }
        if (safetyWeight !== null) {
            params.safetyWeight = safetyWeight;
        }
        
        return this.get('/cars/compare', params);
    },

    // -------------------------------------------------------------------------
    // Filter Endpoints
    // -------------------------------------------------------------------------

    /**
     * Filter cars by price range
     * @param {number|null} minPrice
     * @param {number|null} maxPrice
     * @param {number} limit
     * @param {number} offset
     * @returns {Promise<Object>}
     */
    async filterByPrice(minPrice = null, maxPrice = null, limit = 50, offset = 0) {
        return this.get('/cars/filter/price', { minPrice, maxPrice, limit, offset });
    },

    /**
     * Filter cars by body type
     * @param {string} bodyType
     * @param {number} limit
     * @param {number} offset
     * @returns {Promise<Object>}
     */
    async filterByBodyType(bodyType, limit = 50, offset = 0) {
        return this.get('/cars/filter/body-type', { bodyType, limit, offset });
    },

    /**
     * Filter cars by engine type
     * @param {string} engineType
     * @param {number} limit
     * @param {number} offset
     * @returns {Promise<Object>}
     */
    async filterByEngineType(engineType, limit = 50, offset = 0) {
        return this.get('/cars/filter/engine-type', { engineType, limit, offset });
    },

    /**
     * Filter cars by minimum performance score
     * @param {number} minScore
     * @param {number} limit
     * @param {number} offset
     * @returns {Promise<Object>}
     */
    async filterByPerformanceScore(minScore, limit = 50, offset = 0) {
        return this.get('/cars/filter/performance-score', { minScore, limit, offset });
    },

    /**
     * Filter cars by minimum safety score
     * @param {number} minScore
     * @param {number} limit
     * @param {number} offset
     * @returns {Promise<Object>}
     */
    async filterBySafetyScore(minScore, limit = 50, offset = 0) {
        return this.get('/cars/filter/safety-score', { minScore, limit, offset });
    },

    /**
     * Filter cars by minimum total score
     * @param {number} minScore
     * @param {number} limit
     * @param {number} offset
     * @returns {Promise<Object>}
     */
    async filterByTotalScore(minScore, limit = 50, offset = 0) {
        return this.get('/cars/filter/total-score', { minScore, limit, offset });
    },

    // -------------------------------------------------------------------------
    // Metadata Endpoints
    // -------------------------------------------------------------------------

    /**
     * Get metadata options for filters
     * @returns {Promise<Object>} { bodyTypes, engineTypes, minPrice, maxPrice, yearRange }
     */
    async getMetaOptions() {
        return this.get('/meta/options');
    }
};

/**
 * Custom API Error class
 */
class APIError extends Error {
    constructor(message, status, code) {
        super(message);
        this.name = 'APIError';
        this.status = status;
        this.code = code;
    }
}

// Utility functions for UI components

/**
 * Format price as currency
 * @param {number} price
 * @returns {string}
 */
function formatPrice(price) {
    if (price === null || price === undefined) return 'N/A';
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(price);
}

/**
 * Format score with appropriate CSS class
 * @param {number} score
 * @returns {Object} { value: string, className: string }
 */
function formatScore(score) {
    const value = score !== null && score !== undefined 
        ? score.toFixed(1) 
        : 'N/A';
    
    let className = '';
    if (score >= 70) className = 'good';
    else if (score >= 40) className = 'average';
    else if (score !== null) className = 'poor';
    
    return { value, className };
}

/**
 * Create a car card HTML element
 * @param {Object} car
 * @returns {string} HTML string
 */
function createCarCard(car) {
    return `
        <article class="car-card" data-car-id="${car.id}" data-car-brand="${escapeHtml(car.brand)}" data-car-model="${escapeHtml(car.model)}" data-car-year="${car.year}">
            <div class="car-card-image" id="car-image-${car.id}">
                <span class="image-placeholder">Loading image...</span>
            </div>
            <div class="car-card-header">
                <h3 class="car-card-title">${escapeHtml(car.brand)} ${escapeHtml(car.model)}</h3>
                <span class="car-card-year">${car.year}</span>
            </div>
            <div class="car-card-details">
                <div class="car-detail-item">
                    <span class="car-detail-label">Body</span>
                    <span class="car-detail-value">${escapeHtml(car.bodyType || 'N/A')}</span>
                </div>
                <div class="car-detail-item">
                    <span class="car-detail-label">Engine</span>
                    <span class="car-detail-value">${escapeHtml(car.engineType || 'N/A')}</span>
                </div>
            </div>
            <div class="car-card-price">${formatPrice(car.price)}</div>
            <div class="car-card-actions">
                <a href="/cars/${car.id}" class="btn btn-primary">View Details</a>
                <a href="/cars/${car.id}/evaluation" class="btn btn-secondary">Evaluation</a>
            </div>
        </article>
    `;
}

/**
 * Escape HTML to prevent XSS
 * @param {string} text
 * @returns {string}
 */
function escapeHtml(text) {
    if (text === null || text === undefined) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * Show error message in a container
 * @param {HTMLElement} container
 * @param {string} message
 */
function showError(container, message) {
    container.innerHTML = `
        <div class="error-message">
            <h2>Error</h2>
            <p>${escapeHtml(message)}</p>
        </div>
    `;
}

/**
 * Show loading indicator in a container
 * @param {HTMLElement} container
 */
function showLoading(container) {
    container.innerHTML = `
        <div class="loading-indicator">
            <p>Loading...</p>
        </div>
    `;
}
