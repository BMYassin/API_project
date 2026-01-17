/**
 * Auth Module
 * Handles JWT token storage, refresh, and authentication state
 */

const Auth = (function() {
    'use strict';

    const ACCESS_TOKEN_KEY = 'admin_access_token';
    const REFRESH_TOKEN_KEY = 'admin_refresh_token';

    /**
     * Store tokens in sessionStorage
     */
    function setTokens(accessToken, refreshToken) {
        sessionStorage.setItem(ACCESS_TOKEN_KEY, accessToken);
        sessionStorage.setItem(REFRESH_TOKEN_KEY, refreshToken);
    }

    /**
     * Get access token
     */
    function getAccessToken() {
        return sessionStorage.getItem(ACCESS_TOKEN_KEY);
    }

    /**
     * Get refresh token
     */
    function getRefreshToken() {
        return sessionStorage.getItem(REFRESH_TOKEN_KEY);
    }

    /**
     * Clear all tokens
     */
    function clearTokens() {
        sessionStorage.removeItem(ACCESS_TOKEN_KEY);
        sessionStorage.removeItem(REFRESH_TOKEN_KEY);
    }

    /**
     * Check if user is authenticated (has access token)
     */
    function isAuthenticated() {
        return !!getAccessToken();
    }

    /**
     * Redirect to login page
     */
    function redirectToLogin(reason = null) {
        clearTokens();
        const url = reason ? `/admin/login?reason=${reason}` : '/admin/login';
        window.location.href = url;
    }

    /**
     * Require authentication - redirect if not authenticated
     */
    function requireAuth() {
        if (!isAuthenticated()) {
            redirectToLogin();
            return false;
        }
        return true;
    }

    /**
     * Attempt to refresh the access token
     * @returns {Promise<boolean>} True if refresh succeeded
     */
    async function refreshAccessToken() {
        const refreshToken = getRefreshToken();
        if (!refreshToken) {
            return false;
        }

        try {
            const response = await fetch('/api/v1/auth/refresh', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${refreshToken}`
                },
                body: JSON.stringify({ refreshToken: refreshToken })
            });

            if (response.ok) {
                const data = await response.json();
                setTokens(data.accessToken, data.refreshToken);
                return true;
            }
        } catch (error) {
            console.warn('Token refresh failed:', error);
        }

        return false;
    }

    /**
     * Logout - revoke tokens via API and clear local storage
     */
    async function logout() {
        const accessToken = getAccessToken();
        const refreshToken = getRefreshToken();

        if (accessToken) {
            try {
                await fetch('/api/v1/auth/logout', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${accessToken}`
                    },
                    body: JSON.stringify({ refreshToken: refreshToken })
                });
            } catch (error) {
                // Ignore logout errors - we'll clear tokens anyway
            }
        }

        clearTokens();
        window.location.href = '/admin/login';
    }

    /**
     * Show alert message in the alert container
     */
    function showAlert(message, type = 'info') {
        const container = document.getElementById('alert-container');
        if (!container) return;

        const alert = document.createElement('div');
        alert.className = `alert alert-${type}`;
        alert.innerHTML = `
            <span>${escapeHtml(message)}</span>
            <button class="alert-close" onclick="this.parentElement.remove()">×</button>
        `;
        
        container.innerHTML = '';
        container.appendChild(alert);

        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            if (alert.parentElement) {
                alert.remove();
            }
        }, 5000);
    }

    /**
     * Escape HTML to prevent XSS
     */
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    /**
     * Initialize auth - set up logout button handler
     */
    function init() {
        const logoutBtn = document.getElementById('logout-btn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', logout);
        }
    }

    // Auto-initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    return {
        setTokens,
        getAccessToken,
        getRefreshToken,
        clearTokens,
        isAuthenticated,
        redirectToLogin,
        requireAuth,
        refreshAccessToken,
        logout,
        showAlert,
        escapeHtml
    };
})();
