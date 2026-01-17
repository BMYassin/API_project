/**
 * Admin Cars Controller
 * Handles car list, create, edit, and delete operations
 */

(function() {
    'use strict';

    // Require authentication
    if (!Auth.requireAuth()) return;

    const ITEMS_PER_PAGE = 20;
    let currentOffset = 0;
    let totalItems = 0;
    let deleteTargetId = null;

    // Check if we're on the form page or list page
    const isFormPage = document.getElementById('car-form') !== null;

    if (isFormPage) {
        initFormPage();
    } else {
        initListPage();
    }

    // =========================================================================
    // LIST PAGE
    // =========================================================================

    function initListPage() {
        const prevBtn = document.getElementById('prev-btn');
        const nextBtn = document.getElementById('next-btn');
        const prevBtnBottom = document.getElementById('prev-btn-bottom');
        const nextBtnBottom = document.getElementById('next-btn-bottom');
        
        if (prevBtn) prevBtn.addEventListener('click', goToPrevPage);
        if (nextBtn) nextBtn.addEventListener('click', goToNextPage);
        if (prevBtnBottom) prevBtnBottom.addEventListener('click', goToPrevPage);
        if (nextBtnBottom) nextBtnBottom.addEventListener('click', goToNextPage);

        // Modal handlers
        const deleteModal = document.getElementById('delete-modal');
        const deleteCancel = document.getElementById('delete-cancel');
        const deleteConfirm = document.getElementById('delete-confirm');
        
        if (deleteCancel) {
            deleteCancel.addEventListener('click', closeDeleteModal);
        }
        if (deleteConfirm) {
            deleteConfirm.addEventListener('click', confirmDelete);
        }
        if (deleteModal) {
            deleteModal.querySelector('.modal-backdrop').addEventListener('click', closeDeleteModal);
        }

        loadCars();
    }

    async function loadCars() {
        const tbody = document.getElementById('cars-tbody');
        if (!tbody) return;

        tbody.innerHTML = '<tr><td colspan="8" class="loading-cell">Loading cars...</td></tr>';

        try {
            const data = await AdminAPI.getCars(ITEMS_PER_PAGE, currentOffset);
            totalItems = data.total;
            renderCarsTable(data.cars);
            updatePagination();
        } catch (error) {
            tbody.innerHTML = `<tr><td colspan="8" class="error-cell">Error: ${Auth.escapeHtml(error.message)}</td></tr>`;
        }
    }

    function renderCarsTable(cars) {
        const tbody = document.getElementById('cars-tbody');
        if (!tbody) return;

        if (cars.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="empty-cell">No vehicles found</td></tr>';
            return;
        }

        tbody.innerHTML = cars.map(car => `
            <tr>
                <td>${car.id}</td>
                <td>${Auth.escapeHtml(car.brand)}</td>
                <td>${Auth.escapeHtml(car.model)}</td>
                <td>${car.year}</td>
                <td>${Auth.escapeHtml(car.bodyType || '—')}</td>
                <td>${Auth.escapeHtml(car.engineType || '—')}</td>
                <td>${car.price ? '$' + car.price.toLocaleString() : '—'}</td>
                <td class="actions-cell">
                    <a href="/admin/cars/${car.id}/edit" class="btn btn-sm btn-secondary">Edit</a>
                    <button class="btn btn-sm btn-danger" onclick="showDeleteModal(${car.id}, '${Auth.escapeHtml(car.brand)} ${Auth.escapeHtml(car.model)}')">Delete</button>
                </td>
            </tr>
        `).join('');
    }

    function updatePagination() {
        const currentPage = Math.floor(currentOffset / ITEMS_PER_PAGE) + 1;
        const totalPages = Math.max(1, Math.ceil(totalItems / ITEMS_PER_PAGE));

        const resultsCount = document.getElementById('results-count');
        const pageInfo = document.getElementById('page-info');
        const pageInfoBottom = document.getElementById('page-info-bottom');

        if (resultsCount) {
            const start = totalItems > 0 ? currentOffset + 1 : 0;
            const end = Math.min(currentOffset + ITEMS_PER_PAGE, totalItems);
            resultsCount.textContent = `Showing ${start}–${end} of ${totalItems} vehicles`;
        }

        const pageText = `Page ${currentPage} of ${totalPages}`;
        if (pageInfo) pageInfo.textContent = pageText;
        if (pageInfoBottom) pageInfoBottom.textContent = pageText;

        const hasPrev = currentOffset > 0;
        const hasNext = currentOffset + ITEMS_PER_PAGE < totalItems;

        const prevBtn = document.getElementById('prev-btn');
        const nextBtn = document.getElementById('next-btn');
        const prevBtnBottom = document.getElementById('prev-btn-bottom');
        const nextBtnBottom = document.getElementById('next-btn-bottom');

        if (prevBtn) prevBtn.disabled = !hasPrev;
        if (nextBtn) nextBtn.disabled = !hasNext;
        if (prevBtnBottom) prevBtnBottom.disabled = !hasPrev;
        if (nextBtnBottom) nextBtnBottom.disabled = !hasNext;
    }

    function goToPrevPage() {
        if (currentOffset > 0) {
            currentOffset = Math.max(0, currentOffset - ITEMS_PER_PAGE);
            loadCars();
        }
    }

    function goToNextPage() {
        if (currentOffset + ITEMS_PER_PAGE < totalItems) {
            currentOffset += ITEMS_PER_PAGE;
            loadCars();
        }
    }

    // Delete modal functions - exposed globally for onclick handlers
    window.showDeleteModal = function(carId, carName) {
        deleteTargetId = carId;
        document.getElementById('delete-car-name').textContent = carName;
        document.getElementById('delete-modal').classList.remove('hidden');
    };

    function closeDeleteModal() {
        deleteTargetId = null;
        document.getElementById('delete-modal').classList.add('hidden');
    }

    async function confirmDelete() {
        if (!deleteTargetId) return;

        const confirmBtn = document.getElementById('delete-confirm');
        confirmBtn.disabled = true;
        confirmBtn.textContent = 'Deleting...';

        try {
            await AdminAPI.deleteCar(deleteTargetId);
            Auth.showAlert('Car deleted successfully', 'success');
            closeDeleteModal();
            loadCars();
        } catch (error) {
            Auth.showAlert('Failed to delete car: ' + error.message, 'error');
        } finally {
            confirmBtn.disabled = false;
            confirmBtn.textContent = 'Delete';
        }
    }

    // =========================================================================
    // FORM PAGE
    // =========================================================================

    function initFormPage() {
        const form = document.getElementById('car-form');
        const carId = window.CAR_ID;

        if (carId) {
            loadCarForEdit(carId);
        }

        form.addEventListener('submit', handleFormSubmit);
    }

    async function loadCarForEdit(carId) {
        try {
            const car = await AdminAPI.getCar(carId);
            populateForm(car);
        } catch (error) {
            Auth.showAlert('Failed to load car: ' + error.message, 'error');
        }
    }

    function populateForm(car) {
        document.getElementById('brand').value = car.brand || '';
        document.getElementById('model').value = car.model || '';
        document.getElementById('year').value = car.year || '';
        document.getElementById('price').value = car.price || '';
        document.getElementById('bodyType').value = car.bodyType || '';
        document.getElementById('engineType').value = car.engineType || '';
        document.getElementById('horsepower').value = car.horsepower || '';
        document.getElementById('torque').value = car.torque || '';
    }

    async function handleFormSubmit(e) {
        e.preventDefault();

        const carId = document.getElementById('car-id').value;
        const submitBtn = document.getElementById('submit-btn');

        // Gather form data
        const carData = {
            brand: document.getElementById('brand').value.trim(),
            model: document.getElementById('model').value.trim(),
            year: parseInt(document.getElementById('year').value, 10),
            price: parseInt(document.getElementById('price').value, 10),
            bodyType: document.getElementById('bodyType').value,
            engineType: document.getElementById('engineType').value
        };

        // Optional fields
        const horsepower = document.getElementById('horsepower').value;
        const torque = document.getElementById('torque').value;
        if (horsepower) carData.horsepower = parseInt(horsepower, 10);
        if (torque) carData.torque = parseInt(torque, 10);

        // Basic validation
        if (!carData.brand || !carData.model || !carData.year || !carData.price || 
            !carData.bodyType || !carData.engineType) {
            Auth.showAlert('Please fill in all required fields', 'error');
            return;
        }

        submitBtn.disabled = true;
        submitBtn.textContent = carId ? 'Updating...' : 'Creating...';

        try {
            if (carId) {
                await AdminAPI.updateCar(carId, carData);
                Auth.showAlert('Car updated successfully', 'success');
            } else {
                await AdminAPI.createCar(carData);
                Auth.showAlert('Car created successfully', 'success');
            }
            
            // Redirect to cars list after short delay
            setTimeout(() => {
                window.location.href = '/admin/cars';
            }, 1000);
        } catch (error) {
            Auth.showAlert('Failed to save car: ' + error.message, 'error');
            submitBtn.disabled = false;
            submitBtn.textContent = carId ? 'Update Car' : 'Create Car';
        }
    }
})();
