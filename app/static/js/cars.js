/**
 * Cars Listing Page
 * Handles car listing with pagination and sorting
 */

(function() {
    'use strict';

    const ITEMS_PER_PAGE = 12;
    
    let currentOffset = 0;
    let totalItems = 0;
    let currentSortBy = null;
    let currentOrder = null;

    // DOM Elements
    const carsContainer = document.getElementById('cars-container');
    const resultsCount = document.getElementById('results-count');
    const pageInfo = document.getElementById('page-info');
    const pageInfoBottom = document.getElementById('page-info-bottom');
    const prevBtn = document.getElementById('prev-btn');
    const nextBtn = document.getElementById('next-btn');
    const prevBtnBottom = document.getElementById('prev-btn-bottom');
    const nextBtnBottom = document.getElementById('next-btn-bottom');
    const sortSelect = document.getElementById('sort-select');

    /**
     * Load cars from API
     */
    async function loadCars() {
        showLoading(carsContainer);
        
        try {
            const data = await API.getCars(ITEMS_PER_PAGE, currentOffset, currentSortBy, currentOrder);
            totalItems = data.total;
            renderCars(data.cars);
            updatePagination();
        } catch (error) {
            showError(carsContainer, error.message);
        }
    }

    /**
     * Handle sort selection change
     */
    function handleSortChange() {
        const value = sortSelect.value;
        
        if (value === '') {
            currentSortBy = null;
            currentOrder = null;
        } else if (value === 'price_asc') {
            currentSortBy = 'price';
            currentOrder = 'asc';
        } else if (value === 'price_desc') {
            currentSortBy = 'price';
            currentOrder = 'desc';
        }
        
        // Reset to first page when sorting changes
        currentOffset = 0;
        loadCars();
    }

    /**
     * Render cars grid
     * @param {Array} cars
     */
    function renderCars(cars) {
        if (cars.length === 0) {
            carsContainer.innerHTML = `
                <div class="placeholder-text">
                    <p>No vehicles found in the database.</p>
                </div>
            `;
            return;
        }

        carsContainer.innerHTML = cars.map(car => createCarCard(car)).join('');
    }

    /**
     * Update pagination controls
     */
    function updatePagination() {
        const currentPage = Math.floor(currentOffset / ITEMS_PER_PAGE) + 1;
        const totalPages = Math.ceil(totalItems / ITEMS_PER_PAGE);
        
        // Update results count
        const start = currentOffset + 1;
        const end = Math.min(currentOffset + ITEMS_PER_PAGE, totalItems);
        resultsCount.textContent = `Showing ${start}–${end} of ${totalItems} vehicles`;

        // Update page info
        const pageText = `Page ${currentPage} of ${totalPages}`;
        pageInfo.textContent = pageText;
        pageInfoBottom.textContent = pageText;

        // Update button states
        const hasPrev = currentOffset > 0;
        const hasNext = currentOffset + ITEMS_PER_PAGE < totalItems;
        
        prevBtn.disabled = !hasPrev;
        nextBtn.disabled = !hasNext;
        prevBtnBottom.disabled = !hasPrev;
        nextBtnBottom.disabled = !hasNext;
    }

    /**
     * Go to previous page
     */
    function goToPrevPage() {
        if (currentOffset > 0) {
            currentOffset = Math.max(0, currentOffset - ITEMS_PER_PAGE);
            loadCars();
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }
    }

    /**
     * Go to next page
     */
    function goToNextPage() {
        if (currentOffset + ITEMS_PER_PAGE < totalItems) {
            currentOffset += ITEMS_PER_PAGE;
            loadCars();
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }
    }

    // Event Listeners
    prevBtn.addEventListener('click', goToPrevPage);
    nextBtn.addEventListener('click', goToNextPage);
    prevBtnBottom.addEventListener('click', goToPrevPage);
    nextBtnBottom.addEventListener('click', goToNextPage);
    sortSelect.addEventListener('change', handleSortChange);

    // Initialize
    loadCars();
})();
