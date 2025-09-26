/**
 * Main JavaScript file for PayrollPro application
 * Contains API functions, utilities, and common functionality
 */

// API Configuration
const API_BASE_URL = '/api';

// API Helper Functions
/**
 * Generic API call function with error handling
 * @param {string} endpoint - API endpoint
 * @param {string} method - HTTP method
 * @param {Object} data - Request data
 * @param {Object} options - Additional options
 */
async function apiCall(endpoint, method = 'GET', data = null, options = {}) {
    try {
        // CHANGE HERE: use 'access_token'
        const token = localStorage.getItem('access_token');
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };

        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }

        const config = {
            method,
            headers,
            ...options
        };

        if (data && ['POST', 'PUT', 'PATCH'].includes(method)) {
            config.body = JSON.stringify(data);
        }

        const response = await fetch(API_BASE_URL + endpoint, config);
        
        // Handle different response types
        let responseData;
        const contentType = response.headers.get('content-type');
        
        if (contentType && contentType.includes('application/json')) {
            responseData = await response.json();
        } else {
            responseData = await response.text();
        }

        if (!response.ok) {
            // Handle authentication errors
            if (response.status === 401) {
                handleAuthError();
                throw new Error('Authentication failed');
            }
            
            // Extract error message
            const errorMessage = responseData?.error || 
                                responseData?.detail || 
                                responseData?.message || 
                                `HTTP ${response.status}: ${response.statusText}`;
            
            throw new Error(errorMessage);
        }

        return {
            success: true,
            data: responseData,
            status: response.status
        };
    } catch (error) {
        console.error(`API call failed [${method} ${endpoint}]:`, error);
        return {
            success: false,
            error: error.message,
            status: error.status || 500
        };
    }
}

// Authentication Functions
/**
 * Get current user information
 */
async function getCurrentUser() {
    const response = await apiCall('/users/profile/', 'GET');
    if (response.success) {
        return response.data;
    }
    throw new Error(response.error || 'Failed to get user profile');
}

/**
 * Handle authentication errors
 */
function handleAuthError() {
    // Clear all authentication data
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user_data');
    localStorage.removeItem('user_role');

    // Don't redirect if already on login page
    if (!window.location.pathname.includes('login.html')) {
        window.location.href = '/login.html';
    }
}

/**
 * Check if user is authenticated
 */
function isAuthenticated() {
    const token = localStorage.getItem('access_token');
    const userData = localStorage.getItem('user_data');
    return !!(token && userData);
}

/**
 * Get authentication headers for API calls
 */
function getAuthHeaders() {
    const token = localStorage.getItem('access_token');
    const headers = {
        'Content-Type': 'application/json'
    };
    
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    
    return headers;
}

/**
 * Enhanced API call function with better token handling
 */
async function apiCallSecure(endpoint, method = 'GET', data = null, options = {}) {
    try {
        const headers = {
            ...getAuthHeaders(),
            ...options.headers
        };

        const config = {
            method,
            headers,
            ...options
        };

        if (data && ['POST', 'PUT', 'PATCH'].includes(method)) {
            config.body = JSON.stringify(data);
        }

        const response = await fetch(API_BASE_URL + endpoint, config);
        
        // Handle different response types
        let responseData;
        const contentType = response.headers.get('content-type');
        
        if (contentType && contentType.includes('application/json')) {
            responseData = await response.json();
        } else {
            responseData = await response.text();
        }

        if (!response.ok) {
            // Handle authentication errors
            if (response.status === 401) {
                console.warn('Authentication failed - clearing tokens and redirecting');
                handleAuthError();
                throw new Error('Authentication failed - please login again');
            }
            
            // Extract error message
            const errorMessage = responseData?.message || 
                                responseData?.error || 
                                responseData?.detail || 
                                `HTTP ${response.status}: ${response.statusText}`;
            
            throw new Error(errorMessage);
        }

        return {
            success: true,
            data: responseData,
            status: response.status
        };
    } catch (error) {
        console.error(`API call failed [${method} ${endpoint}]:`, error);
        return {
            success: false,
            error: error.message,
            status: error.status || 500
        };
    }
}

// Legacy functions (maintained for backward compatibility)
async function fetchData(url, token) {
    const headers = {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
    };
    
    const response = await fetch(url, { headers });
    if (!response.ok) {
        if (response.status === 401) {
            handleAuthError();
        }
        throw new Error('Failed to fetch data');
    }
    return response.json();
}

async function postData(url, data, token) {
    const response = await fetch(url, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    });
    
    if (!response.ok) {
        if (response.status === 401) {
            handleAuthError();
        }
        throw new Error('Failed to post data');
    }
    return response.json();
}

// Authentication API Functions
async function login(username, password) {
    const response = await apiCall('/users/login/', 'POST', { username, password });
    if (response.success) {
        // Store both access and refresh tokens
        localStorage.setItem('access_token', response.data.access);
        localStorage.setItem('refresh_token', response.data.refresh);
        localStorage.setItem('user_data', JSON.stringify(response.data.user));
        localStorage.setItem('user_role', response.data.user.role);
        return response.data;
    }
    throw new Error(response.error || 'Login failed');
}

async function signup(userData) {
    const response = await apiCall('/users/signup/', 'POST', userData);
    if (response.success) {
        return response.data;
    }
    throw new Error(response.error || 'Signup failed');
}

async function getUserRole(token) {
    const response = await apiCall('/users/profile/', 'GET');
    if (response.success) {
        return response.data.role;
    }
    throw new Error(response.error || 'Failed to get user role');
}

// Employee API Functions
async function loadEmployees(token = null) {
    const response = await apiCall('/payroll/employees/', 'GET');
    if (response.success) {
        // Handle wrapped response format
        return response.data || response;
    }
    return [];
}

async function addEmployee(employeeData) {
    const response = await apiCall('/payroll/employees/', 'POST', employeeData);
    if (!response.success) {
        throw new Error(response.error || 'Failed to add employee');
    }
    return response.data;
}

async function updateEmployee(id, employeeData) {
    const response = await apiCall(`/payroll/employees/${id}/`, 'PUT', employeeData);
    if (!response.success) {
        throw new Error(response.error || 'Failed to update employee');
    }
    return response.data;
}

async function deleteEmployee(id) {
    const response = await apiCall(`/payroll/employees/${id}/`, 'DELETE');
    if (!response.success) {
        throw new Error(response.error || 'Failed to delete employee');
    }
    return true;
}

async function getEmployee(id) {
    const response = await apiCall(`/payroll/employees/${id}/`, 'GET');
    if (!response.success) {
        throw new Error(response.error || 'Failed to get employee');
    }
    return response.data;
}

// Payroll API Functions
async function loadPayroll() {
    const response = await apiCall('/payroll/payroll/', 'GET');
    return response.success ? response.data : [];
}

async function createPayroll(payrollData) {
    const response = await apiCall('/payroll/payroll/', 'POST', payrollData);
    if (!response.success) {
        throw new Error(response.error || 'Failed to create payroll');
    }
    return response.data;
}

async function updatePayroll(id, payrollData) {
    const response = await apiCall(`/payroll/payroll/${id}/`, 'PUT', payrollData);
    if (!response.success) {
        throw new Error(response.error || 'Failed to update payroll');
    }
    return response.data;
}

async function approvePayroll(id) {
    const response = await apiCall(`/payroll/payroll/${id}/approve/`, 'POST');
    if (!response.success) {
        throw new Error(response.error || 'Failed to approve payroll');
    }
    return response.data;
}

async function rejectPayroll(id, reason) {
    const response = await apiCall(`/payroll/payroll/${id}/reject/`, 'POST', { reason });
    if (!response.success) {
        throw new Error(response.error || 'Failed to reject payroll');
    }
    return response.data;
}

// Additional Payroll API Functions for HR Dashboard
async function loadPayrollRules() {
    const response = await apiCall('/payroll/rules/', 'GET');
    if (response.success) {
        return response.data || [];
    }
    return [];
}

async function savePayrollRules(rulesData) {
    const response = await apiCall('/payroll/rules/', 'POST', rulesData);
    if (!response.success) {
        throw new Error(response.error || 'Failed to save payroll rules');
    }
    return response.data;
}

async function loadPayrollData(month, year) {
    const params = new URLSearchParams({ month, year }).toString();
    const response = await apiCall(`/payroll/preparation/?${params}`, 'GET');
    if (response.success) {
        return response.data || { payroll_data: [], summary: {} };
    }
    return { payroll_data: [], summary: {} };
}

async function submitPayroll(month, year) {
    const response = await apiCall('/payroll/submissions/', 'POST', { month, year });
    if (!response.success) {
        throw new Error(response.error || 'Failed to submit payroll');
    }
    return response.data;
}

async function loadPayrollHistory() {
    const response = await apiCall('/payroll/submissions/', 'GET');
    if (response.success) {
        return response.data || [];
    }
    return [];
}

async function loadPayslips() {
    const response = await apiCall('/payroll/payslips/', 'GET');
    if (response.success) {
        return response.data || [];
    }
    return [];
}

async function generatePayslips(payrollIds) {
    const response = await apiCall('/payroll/payslips/', 'POST', { payroll_ids: payrollIds });
    if (!response.success) {
        throw new Error(response.error || 'Failed to generate payslips');
    }
    return response.data;
}

async function loadAnalytics() {
    const response = await apiCall('/payroll/analytics/', 'GET');
    if (response.success) {
        return response.data || {};
    }
    return {};
}

// Company API Functions
async function loadCompany() {
    const response = await apiCall('/company/profile/', 'GET');
    return response.success ? response.data : null;
}

async function updateCompany(companyData) {
    const response = await apiCall('/company/profile/', 'PUT', companyData);
    if (!response.success) {
        throw new Error(response.error || 'Failed to update company');
    }
    return response.data;
}

// Utility Functions
/**
 * Show notification to user
 * @param {string} message - Notification message
 * @param {string} type - Notification type (success, error, warning, info)
 * @param {number} duration - Duration in milliseconds
 */
function showNotification(message, type = 'info', duration = 5000) {
    // Remove existing notification
    const existingNotification = document.querySelector('.notification');
    if (existingNotification) {
        existingNotification.remove();
    }

    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <span class="notification-message">${message}</span>
            <button class="notification-close" onclick="this.parentElement.parentElement.remove()">&times;</button>
        </div>
    `;

    // Add to DOM
    document.body.appendChild(notification);

    // Auto remove after duration
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, duration);
}

/**
 * Format currency amount
 * @param {number} amount - Amount to format
 * @param {string} currency - Currency code
 */
function formatCurrency(amount, currency = 'USD') {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: currency
    }).format(amount || 0);
}

/**
 * Format date
 * @param {string|Date} date - Date to format
 * @param {Object} options - Formatting options
 */
function formatDate(date, options = {}) {
    const defaultOptions = {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    };
    
    return new Intl.DateTimeFormat('en-US', { ...defaultOptions, ...options })
        .format(new Date(date));
}

/**
 * Debounce function calls
 * @param {Function} func - Function to debounce
 * @param {number} wait - Wait time in milliseconds
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Validate email format
 * @param {string} email - Email to validate
 */
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

/**
 * Validate phone format
 * @param {string} phone - Phone to validate
 */
function isValidPhone(phone) {
    const phoneRegex = /^\+?[\d\s\-\(\)]{10,}$/;
    return phoneRegex.test(phone);
}

// Form validation helpers
function validateRequired(value, fieldName) {
    if (!value || value.toString().trim() === '') {
        throw new Error(`${fieldName} is required`);
    }
}

function validateEmail(email, fieldName = 'Email') {
    if (email && !isValidEmail(email)) {
        throw new Error(`${fieldName} format is invalid`);
    }
}

function validatePhone(phone, fieldName = 'Phone') {
    if (phone && !isValidPhone(phone)) {
        throw new Error(`${fieldName} format is invalid`);
    }
}

// Modal helpers
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('hidden');
        document.body.style.overflow = 'hidden';
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('hidden');
        document.body.style.overflow = 'auto';
    }
}

// Global event listeners and initialization
document.addEventListener('DOMContentLoaded', function() {
    // Add CSS for notifications if not already present
    if (!document.querySelector('#notification-styles')) {
        const style = document.createElement('style');
        style.id = 'notification-styles';
        style.textContent = `
            .notification {
                position: fixed;
                top: 20px;
                right: 20px;
                min-width: 300px;
                max-width: 500px;
                padding: 16px;
                border-radius: 8px;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
                z-index: 10000;
                animation: slideIn 0.3s ease-out;
            }
            
            .notification-success {
                background-color: #d4edda;
                border: 1px solid #c3e6cb;
                color: #155724;
            }
            
            .notification-error {
                background-color: #f8d7da;
                border: 1px solid #f5c6cb;
                color: #721c24;
            }
            
            .notification-warning {
                background-color: #fff3cd;
                border: 1px solid #ffeaa7;
                color: #856404;
            }
            
            .notification-info {
                background-color: #d1ecf1;
                border: 1px solid #bee5eb;
                color: #0c5460;
            }
            
            .notification-content {
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            
            .notification-close {
                background: none;
                border: none;
                font-size: 18px;
                cursor: pointer;
                margin-left: 12px;
                opacity: 0.7;
            }
            
            .notification-close:hover {
                opacity: 1;
            }
            
            @keyframes slideIn {
                from {
                    transform: translateX(100%);
                    opacity: 0;
                }
                to {
                    transform: translateX(0);
                    opacity: 1;
                }
            }
        `;
        document.head.appendChild(style);
    }

    // Global error handler for unhandled promise rejections
    window.addEventListener('unhandledrejection', function(event) {
        console.error('Unhandled promise rejection:', event.reason);
        showNotification('An unexpected error occurred. Please try again.', 'error');
    });

    // Global error handler for JavaScript errors
    window.addEventListener('error', function(event) {
        console.error('JavaScript error:', event.error);
        showNotification('An unexpected error occurred. Please refresh the page.', 'error');
    });
});

// Export functions for global use (if using modules)
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        apiCall,
        getCurrentUser,
        handleAuthError,
        login,
        signup,
        getUserRole,
        loadEmployees,
        addEmployee,
        updateEmployee,
        deleteEmployee,
        getEmployee,
        loadPayroll,
        createPayroll,
        updatePayroll,
        approvePayroll,
        rejectPayroll,
        loadCompany,
        updateCompany,
        showNotification,
        formatCurrency,
        formatDate,
        debounce,
        isValidEmail,
        isValidPhone,
        validateRequired,
        validateEmail,
        validatePhone,
        openModal,
        closeModal
    };
}

async function someAsyncFunc() {
    try {
        // ...your code...
    } catch (error) {
        showNotification(error.message || 'Unknown error', 'error');
    }
}
