/**
 * Admin API Module
 * Centralized API calls with automatic authorization and token refresh
 */

const AdminAPI = (function() {
    'use strict';

    const BASE_URL = '/api/v1';

    /**
     * Make an authenticated API request
     * Automatically attaches Authorization header and handles 401 refresh
     */
    async function request(method, endpoint, data = null, isRetry = false) {
        const accessToken = Auth.getAccessToken();
        
        if (!accessToken && !isRetry) {
            Auth.redirectToLogin('expired');
            throw new Error('Not authenticated');
        }

        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            }
        };

        if (accessToken) {
            options.headers['Authorization'] = `Bearer ${accessToken}`;
        }

        if (data && (method === 'POST' || method === 'PUT' || method === 'PATCH')) {
            options.body = JSON.stringify(data);
        }

        const url = endpoint.startsWith('/') ? endpoint : `${BASE_URL}/${endpoint}`;
        
        try {
            const response = await fetch(url, options);

            // Handle 401 - try token refresh once
            if (response.status === 401 && !isRetry) {
                const refreshed = await Auth.refreshAccessToken();
                if (refreshed) {
                    // Retry the original request
                    return request(method, endpoint, data, true);
                } else {
                    // Refresh failed - redirect to login
                    Auth.redirectToLogin('expired');
                    throw new Error('Session expired');
                }
            }

            // Handle 204 No Content
            if (response.status === 204) {
                return { success: true };
            }

            const responseData = await response.json();

            if (!response.ok) {
                const error = new Error(responseData.message || 'Request failed');
                error.status = response.status;
                error.data = responseData;
                throw error;
            }

            return responseData;
        } catch (error) {
            if (error.message === 'Session expired' || error.message === 'Not authenticated') {
                throw error;
            }
            throw error;
        }
    }

    /**
     * GET request
     */
    async function get(endpoint, params = {}) {
        let url = endpoint;
        const queryParams = new URLSearchParams();
        
        Object.entries(params).forEach(([key, value]) => {
            if (value !== null && value !== undefined) {
                queryParams.append(key, value);
            }
        });
        
        const queryString = queryParams.toString();
        if (queryString) {
            url += (url.includes('?') ? '&' : '?') + queryString;
        }
        
        return request('GET', url);
    }

    /**
     * POST request
     */
    async function post(endpoint, data = {}) {
        return request('POST', endpoint, data);
    }

    /**
     * PUT request
     */
    async function put(endpoint, data = {}) {
        return request('PUT', endpoint, data);
    }

    /**
     * DELETE request
     */
    async function del(endpoint) {
        return request('DELETE', endpoint);
    }

    // ---------------------------------------------------------
    // API Endpoint Helpers
    // ---------------------------------------------------------

    /**
     * Get cars list (public endpoint, but may need auth for admin context)
     */
    async function getCars(limit = 20, offset = 0) {
        return get('/api/v1/cars', { limit, offset });
    }

    /**
     * Get single car by ID
     */
    async function getCar(carId) {
        return get(`/api/v1/cars/${carId}`);
    }

    /**
     * Create a new car
     */
    async function createCar(carData) {
        return post('/api/v1/cars/admin', carData);
    }

    /**
     * Update a car
     */
    async function updateCar(carId, carData) {
        return put(`/api/v1/cars/admin/${carId}`, carData);
    }

    /**
     * Delete a car
     */
    async function deleteCar(carId) {
        return del(`/api/v1/cars/admin/${carId}`);
    }

    /**
     * Get admin analytics overview
     */
    async function getAnalyticsOverview() {
        return get('/api/v1/admin/overview');
    }

    /**
     * Reset password
     */
    async function resetPassword(oldPassword, newPassword) {
        return put('/api/v1/auth/reset-password', { 
            oldPassword, 
            newPassword 
        });
    }

    /**
     * Delete account
     */
    async function deleteAccount() {
        return del('/api/v1/auth/delete-account');
    }

    /**
     * Register new admin
     */
    async function registerAdmin(username, email, password) {
        return post('/api/v1/auth/register-admin', {
            username,
            email,
            password
        });
    }

    return {
        request,
        get,
        post,
        put,
        del,
        getCars,
        getCar,
        createCar,
        updateCar,
        deleteCar,
        getAnalyticsOverview,
        resetPassword,
        deleteAccount,
        registerAdmin
    };
})();
