/**
 * Admin Account Controller
 * Handles password reset, account deletion, and admin registration
 */

(function() {
    'use strict';

    // Require authentication
    if (!Auth.requireAuth()) return;

    // Check which page we're on
    const isRegisterPage = document.getElementById('register-form') !== null;
    const isAccountPage = document.getElementById('password-form') !== null;

    if (isRegisterPage) {
        initRegisterPage();
    } else if (isAccountPage) {
        initAccountPage();
    }

    // =========================================================================
    // ACCOUNT PAGE
    // =========================================================================

    function initAccountPage() {
        // Password change form
        const passwordForm = document.getElementById('password-form');
        if (passwordForm) {
            passwordForm.addEventListener('submit', handlePasswordChange);
        }

        // Delete account button
        const deleteAccountBtn = document.getElementById('delete-account-btn');
        if (deleteAccountBtn) {
            deleteAccountBtn.addEventListener('click', showDeleteModal);
        }

        // Modal handlers
        const deleteModal = document.getElementById('delete-modal');
        const deleteCancel = document.getElementById('delete-cancel');
        const deleteConfirm = document.getElementById('delete-confirm');
        const confirmInput = document.getElementById('confirm-delete');

        if (deleteCancel) {
            deleteCancel.addEventListener('click', closeDeleteModal);
        }
        if (deleteConfirm) {
            deleteConfirm.addEventListener('click', confirmDeleteAccount);
        }
        if (deleteModal) {
            deleteModal.querySelector('.modal-backdrop').addEventListener('click', closeDeleteModal);
        }
        if (confirmInput) {
            confirmInput.addEventListener('input', function() {
                deleteConfirm.disabled = this.value !== 'DELETE';
            });
        }
    }

    async function handlePasswordChange(e) {
        e.preventDefault();

        const oldPassword = document.getElementById('old-password').value;
        const newPassword = document.getElementById('new-password').value;
        const confirmPassword = document.getElementById('confirm-password').value;
        const submitBtn = document.getElementById('change-password-btn');

        // Validation
        if (!oldPassword || !newPassword || !confirmPassword) {
            Auth.showAlert('Please fill in all password fields', 'error');
            return;
        }

        if (newPassword !== confirmPassword) {
            Auth.showAlert('New passwords do not match', 'error');
            return;
        }

        if (newPassword.length < 4) {
            Auth.showAlert('New password must be at least 4 characters', 'error');
            return;
        }

        submitBtn.disabled = true;
        submitBtn.textContent = 'Updating...';

        try {
            await AdminAPI.resetPassword(oldPassword, newPassword);
            Auth.showAlert('Password changed successfully', 'success');
            
            // Clear form
            document.getElementById('old-password').value = '';
            document.getElementById('new-password').value = '';
            document.getElementById('confirm-password').value = '';
        } catch (error) {
            Auth.showAlert('Failed to change password: ' + error.message, 'error');
        } finally {
            submitBtn.disabled = false;
            submitBtn.textContent = 'Change Password';
        }
    }

    function showDeleteModal() {
        document.getElementById('delete-modal').classList.remove('hidden');
        document.getElementById('confirm-delete').value = '';
        document.getElementById('delete-confirm').disabled = true;
    }

    function closeDeleteModal() {
        document.getElementById('delete-modal').classList.add('hidden');
    }

    async function confirmDeleteAccount() {
        const confirmBtn = document.getElementById('delete-confirm');
        confirmBtn.disabled = true;
        confirmBtn.textContent = 'Deleting...';

        try {
            await AdminAPI.deleteAccount();
            Auth.showAlert('Account deleted. Redirecting...', 'success');
            
            // Clear tokens and redirect
            setTimeout(() => {
                Auth.clearTokens();
                window.location.href = '/admin/login';
            }, 1500);
        } catch (error) {
            Auth.showAlert('Failed to delete account: ' + error.message, 'error');
            confirmBtn.disabled = false;
            confirmBtn.textContent = 'Delete Account';
        }
    }

    // =========================================================================
    // REGISTER ADMIN PAGE
    // =========================================================================

    function initRegisterPage() {
        const registerForm = document.getElementById('register-form');
        if (registerForm) {
            registerForm.addEventListener('submit', handleRegisterAdmin);
        }
    }

    async function handleRegisterAdmin(e) {
        e.preventDefault();

        const username = document.getElementById('username').value.trim();
        const email = document.getElementById('email').value.trim();
        const password = document.getElementById('password').value;
        const confirmPassword = document.getElementById('confirm-password').value;
        const submitBtn = document.getElementById('register-btn');

        // Validation
        if (!username || !password || !confirmPassword) {
            Auth.showAlert('Please fill in all required fields', 'error');
            return;
        }

        if (password !== confirmPassword) {
            Auth.showAlert('Passwords do not match', 'error');
            return;
        }

        if (password.length < 4) {
            Auth.showAlert('Password must be at least 4 characters', 'error');
            return;
        }

        submitBtn.disabled = true;
        submitBtn.textContent = 'Creating...';

        try {
            const result = await AdminAPI.registerAdmin(username, email || null, password);
            Auth.showAlert(`Admin "${result.username}" created successfully`, 'success');
            
            // Clear form
            document.getElementById('username').value = '';
            document.getElementById('email').value = '';
            document.getElementById('password').value = '';
            document.getElementById('confirm-password').value = '';

            // Redirect after delay
            setTimeout(() => {
                window.location.href = '/admin';
            }, 1500);
        } catch (error) {
            Auth.showAlert('Failed to create admin: ' + error.message, 'error');
        } finally {
            submitBtn.disabled = false;
            submitBtn.textContent = 'Create Admin';
        }
    }
})();
