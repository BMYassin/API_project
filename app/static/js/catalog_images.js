/**
 * Catalog Images Module
 * Fetches and displays vehicle images via backend proxy
 * Images are decorative only and do not affect functionality
 */

const CatalogImages = (function() {
    'use strict';

    // In-memory cache for image URLs
    const imageCache = {};

    // Track if a sequential load is in progress to prevent duplicate runs
    let isLoadingImages = false;

    // Delay between API requests to avoid rate limiting (ms)
    const REQUEST_DELAY_MS = 400;

    /**
     * Delay helper for rate limiting
     * @param {number} ms - Milliseconds to wait
     * @returns {Promise<void>}
     */
    function delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    /**
     * Build cache key from car data
     * @param {string} brand 
     * @param {string} model 
     * @param {number} year 
     * @returns {string}
     */
    function buildCacheKey(brand, model, year) {
        return `${brand.toLowerCase()}-${model.toLowerCase()}-${year}`;
    }

    /**
     * Fetch image URL via backend proxy
     * @param {string} brand 
     * @param {string} model 
     * @param {number} year 
     * @returns {Promise<string|null>}
     */
    async function fetchImageUrl(brand, model, year) {
        const cacheKey = buildCacheKey(brand, model, year);

        // Return cached image if available
        if (imageCache[cacheKey]) {
            return imageCache[cacheKey];
        }

        try {
            const url = new URL('/api/v1/images/car', window.location.origin);
            url.searchParams.append('brand', brand);
            url.searchParams.append('model', model);
            url.searchParams.append('year', year.toString());

            const response = await fetch(url.toString());

            if (!response.ok) {
                console.warn(`Image proxy returned ${response.status} for ${cacheKey}`);
                return null;
            }

            const data = await response.json();

            // Check if imageUrl exists
            if (data && data.imageUrl) {
                imageCache[cacheKey] = data.imageUrl;
                return data.imageUrl;
            }

            return null;
        } catch (error) {
            // Silently fail - images are decorative only
            console.warn(`Failed to fetch image for ${cacheKey}:`, error.message);
            return null;
        }
    }

    /**
     * Update image container with fetched image or placeholder
     * @param {HTMLElement} container 
     * @param {string|null} imageUrl 
     */
    function updateImageContainer(container, imageUrl) {
        if (imageUrl) {
            const img = document.createElement('img');
            img.src = imageUrl;
            img.alt = 'Vehicle image';
            img.loading = 'lazy';
            
            // Handle image load errors gracefully
            img.onerror = function() {
                container.innerHTML = '<span class="image-placeholder">No image available</span>';
            };

            container.innerHTML = '';
            container.appendChild(img);
        } else {
            container.innerHTML = '<span class="image-placeholder">No image available</span>';
        }
    }

    /**
     * Load images for all car cards currently in the DOM
     * Processes cards sequentially with delays to respect rate limits
     */
    async function loadImagesForCards() {
        // Prevent concurrent sequential loads
        if (isLoadingImages) {
            return;
        }

        const carCards = document.querySelectorAll('.car-card[data-car-id]');
        if (carCards.length === 0) {
            return;
        }

        isLoadingImages = true;

        try {
            for (const card of carCards) {
                const carId = card.dataset.carId;
                const brand = card.dataset.carBrand;
                const model = card.dataset.carModel;
                const year = card.dataset.carYear;

                if (!brand || !model || !year) {
                    continue;
                }

                const container = document.getElementById(`car-image-${carId}`);
                if (!container) {
                    continue;
                }

                // Skip if image is already loaded (not showing placeholder)
                if (container.querySelector('img')) {
                    continue;
                }

                const cacheKey = buildCacheKey(brand, model, year);

                // If cached, use immediately without delay
                if (imageCache[cacheKey]) {
                    updateImageContainer(container, imageCache[cacheKey]);
                    continue;
                }

                // Fetch image and update container
                const imageUrl = await fetchImageUrl(brand, model, year);
                updateImageContainer(container, imageUrl);

                // Wait before next request to avoid rate limiting
                await delay(REQUEST_DELAY_MS);
            }
        } finally {
            isLoadingImages = false;
        }
    }

    /**
     * Observe DOM for new car cards and load their images
     */
    function observeCarCards() {
        // Observe multiple possible containers
        const containerIds = ['cars-container', 'filter-results-container'];
        
        containerIds.forEach(containerId => {
            const container = document.getElementById(containerId);
            if (!container) return;

            const observer = new MutationObserver((mutations) => {
                for (const mutation of mutations) {
                    if (mutation.type === 'childList' && mutation.addedNodes.length > 0) {
                        // New cards were added, load their images
                        loadImagesForCards();
                        break;
                    }
                }
            });

            observer.observe(container, { childList: true });
        });
    }

    /**
     * Initialize the catalog images module
     */
    function init() {
        // Load images for any existing cards
        loadImagesForCards();

        // Watch for new cards being added (pagination, etc.)
        observeCarCards();
    }

    // Auto-initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    // Expose public API
    return {
        loadImagesForCards,
        fetchImageUrl,
        clearCache: function() {
            Object.keys(imageCache).forEach(key => delete imageCache[key]);
        }
    };
})();
