// Main Application JavaScript
class ComplaintApp {
    constructor() {
        this.baseURL = window.location.origin;
        this.csrfToken = null;
        this.currentUser = null;
        this.isLoading = false;
    }

    // Initialize application
    async initialize() {
        console.log('🚀 Initializing AI Complaint Management System...');
        
        // Get CSRF token
        this.csrfToken = this.getCSRFToken();
        
        // Get current user
        this.currentUser = this.getCurrentUser();
        
        // Initialize components
        this.initializeComponents();
        
        // Setup event listeners
        this.setupEventListeners();
        
        console.log('✅ Application initialized successfully');
    }

    // Get CSRF token from meta tag
    getCSRFToken() {
        const meta = document.querySelector('meta[name="csrf-token"]');
        return meta ? meta.getAttribute('content') : null;
    }

    // Get current user from page data
    getCurrentUser() {
        const userElement = document.querySelector('[data-current-user]');
        return userElement ? userElement.dataset.currentUser : null;
    }

    // Initialize UI components
    initializeComponents() {
        // Initialize tooltips
        this.initializeTooltips();
        
        // Initialize modals
        this.initializeModals();
        
        // Initialize forms
        this.initializeForms();
        
        // Initialize navigation
        this.initializeNavigation();
    }

    // Setup global event listeners
    setupEventListeners() {
        // Handle form submissions
        document.addEventListener('submit', (e) => {
            this.handleFormSubmit(e);
        });

        // Handle navigation
        document.addEventListener('click', (e) => {
            this.handleNavigation(e);
        });

        // Handle keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            this.handleKeyboardShortcuts(e);
        });

        // Handle online/offline status
        window.addEventListener('online', () => {
            this.showNotification('Connection restored', 'success');
        });

        window.addEventListener('offline', () => {
            this.showNotification('Connection lost', 'error');
        });
    }

    // Initialize tooltips
    initializeTooltips() {
        const tooltipElements = document.querySelectorAll('[data-tooltip]');
        
        tooltipElements.forEach(element => {
            element.addEventListener('mouseenter', (e) => {
                this.showTooltip(e.target, e.target.dataset.tooltip);
            });
            
            element.addEventListener('mouseleave', (e) => {
                this.hideTooltip(e.target);
            });
        });
    }

    // Show tooltip
    showTooltip(element, text) {
        const tooltip = document.createElement('div');
        tooltip.className = 'tooltip';
        tooltip.textContent = text;
        tooltip.style.cssText = `
            position: absolute;
            background: #333;
            color: white;
            padding: 8px 12px;
            border-radius: 6px;
            font-size: 14px;
            z-index: 1000;
            pointer-events: none;
            white-space: nowrap;
            top: ${element.offsetTop - 40}px;
            left: ${element.offsetLeft}px;
        `;
        
        document.body.appendChild(tooltip);
        element._tooltip = tooltip;
    }

    // Hide tooltip
    hideTooltip(element) {
        if (element._tooltip) {
            element._tooltip.remove();
            delete element._tooltip;
        }
    }

    // Initialize modals
    initializeModals() {
        const modalTriggers = document.querySelectorAll('[data-modal-target]');
        
        modalTriggers.forEach(trigger => {
            trigger.addEventListener('click', (e) => {
                e.preventDefault();
                this.openModal(trigger.dataset.modalTarget);
            });
        });

        // Close modal handlers
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('modal') || e.target.classList.contains('modal-close')) {
                this.closeModal(e.target.closest('.modal'));
            }
        });
    }

    // Open modal
    openModal(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.add('modal-open');
            modal.style.display = 'flex';
            document.body.style.overflow = 'hidden';
        }
    }

    // Close modal
    closeModal(modal) {
        if (modal) {
            modal.classList.remove('modal-open');
            modal.style.display = 'none';
            document.body.style.overflow = '';
        }
    }

    // Initialize forms
    initializeForms() {
        const forms = document.querySelectorAll('form[data-ajax]');
        
        forms.forEach(form => {
            form.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleAjaxForm(form);
            });
        });
    }

    // Handle AJAX form submission
    async handleAjaxForm(form) {
        if (this.isLoading) {
            return;
        }

        this.setLoading(true);
        
        try {
            const formData = new FormData(form);
            const method = form.method || 'POST';
            const action = form.action || window.location.href;
            
            const response = await fetch(action, {
                method: method,
                body: formData,
                headers: {
                    'X-CSRFToken': this.csrfToken,
                    'Accept': 'application/json'
                }
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.showNotification(result.message || 'Success!', 'success');
                
                // Redirect if specified
                if (result.redirect) {
                    window.location.href = result.redirect;
                } else if (result.reload) {
                    window.location.reload();
                }
            } else {
                this.showNotification(result.message || 'Error occurred', 'error');
            }
        } catch (error) {
            console.error('Form submission error:', error);
            this.showNotification('Network error. Please try again.', 'error');
        } finally {
            this.setLoading(false);
        }
    }

    // Initialize navigation
    initializeNavigation() {
        // Handle mobile navigation
        const mobileMenuToggle = document.querySelector('[data-mobile-menu-toggle]');
        const mobileMenu = document.querySelector('[data-mobile-menu]');
        
        if (mobileMenuToggle && mobileMenu) {
            mobileMenuToggle.addEventListener('click', () => {
                mobileMenu.classList.toggle('mobile-menu-open');
            });
        }
    }

    // Handle form submissions
    handleFormSubmit(event) {
        const form = event.target;
        
        // Add loading state
        const submitButton = form.querySelector('[type="submit"]');
        if (submitButton) {
            submitButton.disabled = true;
            submitButton.classList.add('loading');
        }
    }

    // Handle navigation
    handleNavigation(event) {
        const link = event.target.closest('a');
        
        if (link && (link.classList.contains('nav-link') || link.dataset.nav)) {
            // Show loading state for navigation
            link.classList.add('nav-loading');
        }
    }

    // Handle keyboard shortcuts
    handleKeyboardShortcuts(event) {
        // Ctrl+K for quick search
        if (event.ctrlKey && event.key === 'k') {
            event.preventDefault();
            this.focusSearch();
        }
        
        // Escape to close modals
        if (event.key === 'Escape') {
            const openModal = document.querySelector('.modal-open');
            if (openModal) {
                this.closeModal(openModal);
            }
        }
    }

    // Focus search input
    focusSearch() {
        const searchInput = document.querySelector('[data-search-input]');
        if (searchInput) {
            searchInput.focus();
            searchInput.select();
        }
    }

    // Set loading state
    setLoading(loading) {
        this.isLoading = loading;
        const loadingElements = document.querySelectorAll('[data-loading]');
        
        loadingElements.forEach(element => {
            if (loading) {
                element.classList.add('loading');
                element.disabled = true;
            } else {
                element.classList.remove('loading');
                element.disabled = false;
            }
        });
    }

    // Show notification
    showNotification(message, type = 'info', duration = 5000) {
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <div class="notification-content">
                <span class="notification-message">${message}</span>
                <button class="notification-close" onclick="this.parentElement.parentElement.remove()">×</button>
            </div>
        `;
        
        // Add to page
        document.body.appendChild(notification);
        
        // Auto-remove after duration
        setTimeout(() => {
            if (notification.parentElement) {
                notification.remove();
            }
        }, duration);
        
        // Animate in
        setTimeout(() => {
            notification.classList.add('notification-show');
        }, 100);
    }

    // Confirm action
    confirm(message, callback) {
        const confirmed = window.confirm(message);
        if (confirmed && callback) {
            callback();
        }
        return confirmed;
    }

    // Format date
    formatDate(date) {
        const options = {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        };
        
        return new Date(date).toLocaleDateString('en-US', options);
    }

    // Format relative time
    formatRelativeTime(date) {
        const now = new Date();
        const diff = now - date;
        const seconds = Math.floor(diff / 1000);
        const minutes = Math.floor(seconds / 60);
        const hours = Math.floor(minutes / 60);
        const days = Math.floor(hours / 24);
        
        if (days > 0) {
            return `${days} day${days > 1 ? 's' : ''} ago`;
        } else if (hours > 0) {
            return `${hours} hour${hours > 1 ? 's' : ''} ago`;
        } else if (minutes > 0) {
            return `${minutes} minute${minutes > 1 ? 's' : ''} ago`;
        } else {
            return 'Just now';
        }
    }

    // Debounce function
    debounce(func, wait) {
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

    // Throttle function
    throttle(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }

    // Copy to clipboard
    async copyToClipboard(text) {
        try {
            await navigator.clipboard.writeText(text);
            this.showNotification('Copied to clipboard!', 'success');
            return true;
        } catch (error) {
            console.error('Failed to copy text:', error);
            this.showNotification('Failed to copy text', 'error');
            return false;
        }
    }

    // Download data
    downloadData(data, filename, type = 'application/json') {
        const blob = new Blob([JSON.stringify(data, null, 2)], { type });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
    }

    // Print content
    printContent(elementId) {
        const element = document.getElementById(elementId);
        if (element) {
            const printWindow = window.open('', '_blank');
            printWindow.document.write(`
                <html>
                    <head>
                        <title>Print</title>
                        <style>
                            body { font-family: Arial, sans-serif; margin: 20px; }
                            h1 { color: #333; }
                            table { width: 100%; border-collapse: collapse; }
                            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                            th { background-color: #f2f2f2; }
                        </style>
                    </head>
                    <body>
                        ${element.innerHTML}
                    </body>
                </html>
            `);
            printWindow.document.close();
            printWindow.print();
        }
    }
}

// Initialize application
let app = null;

document.addEventListener('DOMContentLoaded', function() {
    app = new ComplaintApp();
    app.initialize();
});

// Export for global access
window.ComplaintApp = ComplaintApp;
window.app = app;
