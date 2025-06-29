// AI Academy for Kids - Main JavaScript Application

// Global configuration
const APP_CONFIG = {
    version: '1.0.0',
    apiBaseUrl: window.location.origin,
    offlineStoragePrefix: 'ai_academy_',
    cacheVersion: 'v1',
    supportedLanguages: ['en', 'sw'],
    maxOfflineLessons: 10
};

// Application state
const AppState = {
    isOnline: navigator.onLine,
    currentUser: null,
    currentLanguage: 'en',
    offlineMode: false,
    serviceWorkerRegistered: false
};

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

/**
 * Initialize the application
 */
function initializeApp() {
    console.log('Initializing AI Academy App...');
    
    // Register service worker for PWA functionality
    registerServiceWorker();
    
    // Setup offline/online event listeners
    setupNetworkEventListeners();
    
    // Initialize UI components
    initializeUIComponents();
    
    // Setup form validations
    setupFormValidations();
    
    // Load user preferences
    loadUserPreferences();
    
    // Initialize offline functionality
    initializeOfflineMode();
    
    // Setup auto-save functionality
    setupAutoSave();
    
    // Initialize accessibility features
    initializeAccessibility();
    
    console.log('AI Academy App initialized successfully');
}

/**
 * Register Service Worker for PWA
 */
function registerServiceWorker() {
    if ('serviceWorker' in navigator) {
        navigator.serviceWorker.register('/static/js/service-worker.js')
            .then(function(registration) {
                console.log('Service Worker registered successfully:', registration.scope);
                AppState.serviceWorkerRegistered = true;
                
                // Listen for updates
                registration.addEventListener('updatefound', function() {
                    showUpdateAvailableNotification();
                });
            })
            .catch(function(error) {
                console.log('Service Worker registration failed:', error);
            });
    }
}

/**
 * Setup network event listeners
 */
function setupNetworkEventListeners() {
    window.addEventListener('online', function() {
        AppState.isOnline = true;
        hideOfflineIndicator();
        syncOfflineData();
        console.log('App is online');
    });
    
    window.addEventListener('offline', function() {
        AppState.isOnline = false;
        showOfflineIndicator();
        console.log('App is offline');
    });
    
    // Initial check
    if (!AppState.isOnline) {
        showOfflineIndicator();
    }
}

/**
 * Initialize UI components
 */
function initializeUIComponents() {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
    // Setup smooth scrolling
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Setup loading states
    setupLoadingStates();
}

/**
 * Setup form validations
 */
function setupFormValidations() {
    // Handle parent registration form validation
    const parentCheckbox = document.getElementById('is_parent');
    const ageField = document.getElementById('age');
    const gradeField = document.getElementById('grade_level');
    
    if (parentCheckbox && ageField && gradeField) {
        parentCheckbox.addEventListener('change', function() {
            if (this.checked) {
                // Remove required validation for age and grade when registering as parent
                ageField.removeAttribute('required');
                gradeField.removeAttribute('required');
                ageField.parentElement.style.opacity = '0.5';
                gradeField.parentElement.style.opacity = '0.5';
            } else {
                // Add required validation back for student registration
                gradeField.setAttribute('required', 'required');
                ageField.parentElement.style.opacity = '1';
                gradeField.parentElement.style.opacity = '1';
            }
        });
    }
    
    // Simple login form handling without interference
    const loginForm = document.querySelector('form[action*="login"]');
    console.log('Login form found:', !!loginForm);
    
    // Let forms submit naturally without JavaScript interference
    
    // Highlight login tab when registration is successful
    const registerForm = document.querySelector('form[action*="register"]');
    if (registerForm) {
        registerForm.addEventListener('submit', function(event) {
            // After successful registration, highlight login tab
            setTimeout(() => {
                const loginTab = document.getElementById('login-tab');
                if (loginTab) {
                    loginTab.style.animation = 'pulse 2s infinite';
                }
            }, 2000);
        });
    }
    
    // Bootstrap form validation
    const forms = document.querySelectorAll('.needs-validation');
    Array.from(forms).forEach(form => {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
    
    // Custom validations
    setupCustomValidations();
}

/**
 * Setup custom form validations
 */
function setupCustomValidations() {
    // Phone number validation
    const phoneInputs = document.querySelectorAll('input[type="tel"]');
    phoneInputs.forEach(input => {
        input.addEventListener('input', function() {
            validatePhoneNumber(this);
        });
    });
    
    // Password strength validation
    const passwordInputs = document.querySelectorAll('input[type="password"]');
    passwordInputs.forEach(input => {
        input.addEventListener('input', function() {
            validatePasswordStrength(this);
        });
    });
}

/**
 * Validate phone number
 */
function validatePhoneNumber(input) {
    const phoneRegex = /^(\+254|0)[7-9]\d{8}$/;
    const isValid = phoneRegex.test(input.value);
    
    if (input.value && !isValid) {
        input.setCustomValidity('Please enter a valid Kenyan phone number');
        input.classList.add('is-invalid');
    } else {
        input.setCustomValidity('');
        input.classList.remove('is-invalid');
    }
}

/**
 * Validate password strength
 */
function validatePasswordStrength(input) {
    const password = input.value;
    const minLength = 6;
    
    if (password.length < minLength) {
        input.setCustomValidity(`Password must be at least ${minLength} characters long`);
        input.classList.add('is-invalid');
    } else {
        input.setCustomValidity('');
        input.classList.remove('is-invalid');
    }
}

/**
 * Load user preferences
 */
function loadUserPreferences() {
    const preferences = getFromStorage('user_preferences');
    if (preferences) {
        AppState.currentLanguage = preferences.language || 'en';
        if (preferences.theme) {
            applyTheme(preferences.theme);
        }
    }
}

/**
 * Initialize offline mode
 */
function initializeOfflineMode() {
    // Check if we have cached lessons
    const cachedLessons = getCachedLessons();
    if (cachedLessons.length > 0) {
        console.log(`Found ${cachedLessons.length} cached lessons`);
    }
    
    // Setup offline data sync
    if ('sync' in window && 'serviceWorker' in navigator) {
        navigator.serviceWorker.ready.then(function(registration) {
            return registration.sync.register('background-sync');
        });
    }
}

/**
 * Setup auto-save functionality
 */
function setupAutoSave() {
    // Auto-save form data
    const autoSaveForms = document.querySelectorAll('[data-auto-save]');
    autoSaveForms.forEach(form => {
        const inputs = form.querySelectorAll('input, textarea, select');
        inputs.forEach(input => {
            input.addEventListener('input', debounce(function() {
                autoSaveFormData(form);
            }, 1000));
        });
    });
    
    // Auto-save quiz progress
    const quizForm = document.getElementById('quizForm');
    if (quizForm) {
        setupQuizAutoSave(quizForm);
    }
}

/**
 * Setup quiz auto-save
 */
function setupQuizAutoSave(form) {
    const inputs = form.querySelectorAll('input[type="radio"]');
    inputs.forEach(input => {
        input.addEventListener('change', function() {
            saveQuizProgress(form);
        });
    });
    
    // Restore quiz progress on load
    restoreQuizProgress(form);
}

/**
 * Save quiz progress to localStorage
 */
function saveQuizProgress(form) {
    const formData = new FormData(form);
    const progress = {};
    
    for (let [key, value] of formData.entries()) {
        if (key !== 'lesson_id') {
            progress[key] = value;
        }
    }
    
    const lessonId = formData.get('lesson_id');
    if (lessonId) {
        saveToStorage(`quiz_progress_${lessonId}`, progress);
    }
}

/**
 * Restore quiz progress from localStorage
 */
function restoreQuizProgress(form) {
    const lessonId = form.querySelector('input[name="lesson_id"]')?.value;
    if (!lessonId) return;
    
    const progress = getFromStorage(`quiz_progress_${lessonId}`);
    if (progress) {
        for (let [key, value] of Object.entries(progress)) {
            const input = form.querySelector(`input[name="${key}"][value="${value}"]`);
            if (input) {
                input.checked = true;
                input.dispatchEvent(new Event('change'));
            }
        }
    }
}

/**
 * Auto-save form data
 */
function autoSaveFormData(form) {
    const formData = new FormData(form);
    const data = {};
    
    for (let [key, value] of formData.entries()) {
        data[key] = value;
    }
    
    const formId = form.id || form.className;
    saveToStorage(`autosave_${formId}`, data);
    
    showAutoSaveIndicator();
}

/**
 * Show auto-save indicator
 */
function showAutoSaveIndicator() {
    const indicator = document.createElement('div');
    indicator.className = 'auto-save-indicator';
    indicator.innerHTML = '<i class="fas fa-check"></i> Saved';
    indicator.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: var(--success-color);
        color: white;
        padding: 8px 12px;
        border-radius: 4px;
        font-size: 0.8rem;
        z-index: 1050;
        opacity: 0;
        transition: opacity 0.3s;
    `;
    
    document.body.appendChild(indicator);
    
    setTimeout(() => {
        indicator.style.opacity = '1';
    }, 100);
    
    setTimeout(() => {
        indicator.style.opacity = '0';
        setTimeout(() => {
            indicator.remove();
        }, 300);
    }, 2000);
}

/**
 * Initialize accessibility features
 */
function initializeAccessibility() {
    // Skip to main content link
    addSkipToMainContent();
    
    // Keyboard navigation for cards
    setupKeyboardNavigation();
    
    // ARIA labels for dynamic content
    updateAriaLabels();
    
    // High contrast mode detection
    if (window.matchMedia('(prefers-contrast: high)').matches) {
        document.body.classList.add('high-contrast');
    }
    
    // Reduced motion detection
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        document.body.classList.add('reduced-motion');
    }
}

/**
 * Add skip to main content link
 */
function addSkipToMainContent() {
    const skipLink = document.createElement('a');
    skipLink.href = '#main-content';
    skipLink.textContent = 'Skip to main content';
    skipLink.className = 'skip-to-main';
    skipLink.style.cssText = `
        position: absolute;
        top: -40px;
        left: 6px;
        background: var(--primary-color);
        color: white;
        padding: 8px;
        text-decoration: none;
        border-radius: 4px;
        z-index: 1000;
        transition: top 0.3s;
    `;
    
    skipLink.addEventListener('focus', function() {
        this.style.top = '6px';
    });
    
    skipLink.addEventListener('blur', function() {
        this.style.top = '-40px';
    });
    
    document.body.insertBefore(skipLink, document.body.firstChild);
}

/**
 * Setup keyboard navigation
 */
function setupKeyboardNavigation() {
    const cards = document.querySelectorAll('.card, .lesson-card');
    cards.forEach(card => {
        if (!card.querySelector('a, button')) {
            card.setAttribute('tabindex', '0');
            card.setAttribute('role', 'button');
            
            card.addEventListener('keydown', function(e) {
                if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    const link = this.querySelector('a');
                    if (link) {
                        link.click();
                    }
                }
            });
        }
    });
}

/**
 * Update ARIA labels
 */
function updateAriaLabels() {
    // Progress bars
    const progressBars = document.querySelectorAll('.progress-bar');
    progressBars.forEach(bar => {
        const width = bar.style.width || '0%';
        bar.setAttribute('aria-valuenow', parseInt(width));
        bar.setAttribute('aria-valuemin', '0');
        bar.setAttribute('aria-valuemax', '100');
    });
}

/**
 * Setup loading states
 */
function setupLoadingStates() {
    const buttons = document.querySelectorAll('button[type="submit"]');
    buttons.forEach(button => {
        button.addEventListener('click', function() {
            showButtonLoading(this);
        });
    });
}

/**
 * Show button loading state
 */
function showButtonLoading(button) {
    const originalText = button.innerHTML;
    button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
    button.disabled = true;
    
    // Reset after 5 seconds (fallback)
    setTimeout(() => {
        button.innerHTML = originalText;
        button.disabled = false;
    }, 5000);
}

/**
 * Show offline indicator
 */
function showOfflineIndicator() {
    let indicator = document.querySelector('.offline-indicator');
    if (!indicator) {
        indicator = document.createElement('div');
        indicator.className = 'offline-indicator';
        indicator.innerHTML = '<i class="fas fa-wifi-slash"></i> You are offline';
        document.body.appendChild(indicator);
    }
    indicator.classList.add('show');
}

/**
 * Hide offline indicator
 */
function hideOfflineIndicator() {
    const indicator = document.querySelector('.offline-indicator');
    if (indicator) {
        indicator.classList.remove('show');
    }
}

/**
 * Show update available notification
 */
function showUpdateAvailableNotification() {
    const notification = document.createElement('div');
    notification.className = 'update-notification';
    notification.innerHTML = `
        <div class="alert alert-info alert-dismissible fade show" role="alert">
            <i class="fas fa-download"></i>
            A new version of AI Academy is available!
            <button type="button" class="btn btn-sm btn-primary ms-2" onclick="updateApp()">Update Now</button>
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    const container = document.querySelector('.container');
    if (container) {
        container.insertBefore(notification, container.firstChild);
    }
}

/**
 * Update the app
 */
function updateApp() {
    if ('serviceWorker' in navigator) {
        navigator.serviceWorker.getRegistrations().then(function(registrations) {
            registrations.forEach(function(registration) {
                registration.update();
                registration.addEventListener('updatefound', function() {
                    window.location.reload();
                });
            });
        });
    }
}

/**
 * Sync offline data
 */
function syncOfflineData() {
    const offlineData = getFromStorage('offline_sync_queue') || [];
    
    if (offlineData.length > 0) {
        console.log(`Syncing ${offlineData.length} offline items...`);
        
        offlineData.forEach(async (item) => {
            try {
                await fetch(item.url, {
                    method: item.method,
                    headers: item.headers,
                    body: item.body
                });
                
                // Remove from queue
                const index = offlineData.indexOf(item);
                offlineData.splice(index, 1);
            } catch (error) {
                console.error('Failed to sync item:', error);
            }
        });
        
        saveToStorage('offline_sync_queue', offlineData);
        
        if (offlineData.length === 0) {
            showSyncCompleteNotification();
        }
    }
}

/**
 * Show sync complete notification
 */
function showSyncCompleteNotification() {
    const notification = document.createElement('div');
    notification.className = 'sync-notification';
    notification.innerHTML = '<i class="fas fa-check"></i> Data synced successfully';
    notification.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        background: var(--success-color);
        color: white;
        padding: 10px 15px;
        border-radius: 4px;
        z-index: 1050;
        animation: slideUp 0.3s ease-out;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

/**
 * Get cached lessons
 */
function getCachedLessons() {
    const lessons = [];
    for (let i = 0; i < localStorage.length; i++) {
        const key = localStorage.key(i);
        if (key.startsWith('ai_academy_lesson_')) {
            try {
                const lesson = JSON.parse(localStorage.getItem(key));
                if (lesson) {
                    lessons.push(lesson);
                }
            } catch (e) {
                console.error('Failed to parse cached lesson:', key);
            }
        }
    }
    return lessons;
}

/**
 * Cache lesson for offline access
 */
async function cacheLessonForOffline(lessonId, lessonData) {
    try {
        const cacheData = {
            id: lessonId,
            title: lessonData.title || 'Lesson',
            content: lessonData.content || '',
            cbc_strand: lessonData.cbc_strand || 'CBC Content',
            grade_level: lessonData.grade_level || '',
            difficulty_level: lessonData.difficulty_level || 1,
            estimated_duration: lessonData.estimated_duration || 10,
            cachedAt: Date.now(),
            lastAccessed: Date.now()
        };
        
        const storageKey = `ai_academy_lesson_${lessonId}`;
        localStorage.setItem(storageKey, JSON.stringify(cacheData));
        
        console.log(`Lesson ${lessonId} cached successfully`);
        showOfflineIndicator('Lesson cached for offline access!', 'success');
        
    } catch (error) {
        console.error('Failed to cache lesson:', error);
        showOfflineIndicator('Failed to cache lesson', 'error');
    }
}

/**
 * Sync offline progress when back online
 */
async function syncOfflineProgress() {
    if (!navigator.onLine) {
        return false;
    }
    
    try {
        const pendingSync = getFromStorage('pending_sync') || [];
        
        if (pendingSync.length === 0) {
            return true;
        }
        
        showOfflineIndicator('Syncing offline progress...', 'info');
        
        for (const syncItem of pendingSync) {
            try {
                const response = await fetch(syncItem.url, {
                    method: syncItem.method || 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                    },
                    body: new URLSearchParams(syncItem.data)
                });
                
                if (response.ok) {
                    console.log('Synced offline item:', syncItem.id);
                } else {
                    throw new Error('Sync failed');
                }
            } catch (error) {
                console.error('Failed to sync item:', syncItem.id, error);
                continue;
            }
        }
        
        saveToStorage('pending_sync', []);
        showOfflineIndicator('Offline progress synced successfully!', 'success');
        
        return true;
    } catch (error) {
        console.error('Failed to sync offline progress:', error);
        showOfflineIndicator('Failed to sync offline progress', 'error');
        return false;
    }
}

/**
 * Handle offline quiz submission
 */
function handleOfflineQuizSubmission(quizData) {
    try {
        const pendingSync = getFromStorage('pending_sync') || [];
        
        const syncItem = {
            id: `quiz_${Date.now()}`,
            type: 'quiz_submission',
            url: '/submit_quiz',
            method: 'POST',
            data: quizData,
            timestamp: Date.now()
        };
        
        pendingSync.push(syncItem);
        saveToStorage('pending_sync', pendingSync);
        
        showOfflineIndicator('Quiz answers saved. Will sync when online.', 'info');
        displayOfflineQuizFeedback(quizData);
        
    } catch (error) {
        console.error('Failed to handle offline quiz submission:', error);
        showOfflineIndicator('Failed to save quiz answers', 'error');
    }
}

/**
 * Display offline quiz feedback
 */
function displayOfflineQuizFeedback(quizData) {
    const feedbackContainer = document.getElementById('quiz-feedback');
    if (!feedbackContainer) return;
    
    const offlineFeedback = `
        <div class="alert alert-warning">
            <h5>📱 Offline Mode</h5>
            <p>Your answers have been saved and will be submitted when you're back online.</p>
            <p>Basic feedback:</p>
            <ul>
                <li>Great job completing the quiz!</li>
                <li>Keep practicing to improve your skills</li>
                <li>Connect to the internet for AI tutor feedback</li>
            </ul>
            <div class="mt-3">
                <button onclick="window.location.href='/dashboard'" class="btn btn-primary">
                    Return to Dashboard
                </button>
            </div>
        </div>
    `;
    
    feedbackContainer.innerHTML = offlineFeedback;
}

/**
 * Show cached lessons modal
 */
function showCachedLessons() {
    const cachedLessons = getCachedLessons();
    
    const modalContent = `
        <div class="modal fade" id="cachedLessonsModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">📱 Cached Lessons</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        ${cachedLessons.length > 0 ? 
                            cachedLessons.map(lesson => `
                                <div class="card mb-2">
                                    <div class="card-body p-3">
                                        <h6 class="card-title">${lesson.title}</h6>
                                        <p class="card-text small text-muted">
                                            ${lesson.cbc_strand} • Grade ${lesson.grade_level || 'N/A'}
                                        </p>
                                        <p class="small">
                                            Cached: ${formatDate(lesson.cachedAt)}
                                        </p>
                                        <button onclick="clearLessonCache('${lesson.id}')" 
                                                class="btn btn-sm btn-outline-danger">
                                            Remove Cache
                                        </button>
                                    </div>
                                </div>
                            `).join('') : 
                            '<p>No lessons cached yet.</p>'
                        }
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
                            Close
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    const existingModal = document.getElementById('cachedLessonsModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    document.body.insertAdjacentHTML('beforeend', modalContent);
    
    const modal = new bootstrap.Modal(document.getElementById('cachedLessonsModal'));
    modal.show();
}

/**
 * Clear specific lesson cache
 */
function clearLessonCache(lessonId) {
    try {
        const storageKey = `ai_academy_lesson_${lessonId}`;
        localStorage.removeItem(storageKey);
        
        showOfflineIndicator('Lesson cache cleared', 'success');
        
        setTimeout(() => {
            const modal = bootstrap.Modal.getInstance(document.getElementById('cachedLessonsModal'));
            if (modal) {
                modal.hide();
                setTimeout(() => showCachedLessons(), 300);
            }
        }, 1000);
        
    } catch (error) {
        console.error('Failed to clear lesson cache:', error);
        showOfflineIndicator('Failed to clear cache', 'error');
    }
}

/**
 * Save to localStorage with error handling
 */
function saveToStorage(key, data) {
    try {
        const storageKey = APP_CONFIG.offlineStoragePrefix + key;
        localStorage.setItem(storageKey, JSON.stringify(data));
        return true;
    } catch (error) {
        console.error('Failed to save to storage:', error);
        return false;
    }
}

/**
 * Get from localStorage with error handling
 */
function getFromStorage(key) {
    try {
        const storageKey = APP_CONFIG.offlineStoragePrefix + key;
        const data = localStorage.getItem(storageKey);
        return data ? JSON.parse(data) : null;
    } catch (error) {
        console.error('Failed to get from storage:', error);
        return null;
    }
}

/**
 * Remove from localStorage
 */
function removeFromStorage(key) {
    try {
        const storageKey = APP_CONFIG.offlineStoragePrefix + key;
        localStorage.removeItem(storageKey);
        return true;
    } catch (error) {
        console.error('Failed to remove from storage:', error);
        return false;
    }
}

/**
 * Apply theme
 */
function applyTheme(theme) {
    document.body.className = document.body.className.replace(/theme-\w+/, '');
    document.body.classList.add(`theme-${theme}`);
}

/**
 * Debounce function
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
 * Format date for display
 */
function formatDate(date) {
    const options = { 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    };
    return new Date(date).toLocaleDateString('en-US', options);
}

/**
 * Calculate reading time
 */
function calculateReadingTime(text) {
    const wordsPerMinute = 200; // Average reading speed
    const words = text.split(' ').length;
    const minutes = Math.ceil(words / wordsPerMinute);
    return minutes;
}

/**
 * Generate random ID
 */
function generateId() {
    return Date.now().toString(36) + Math.random().toString(36).substr(2);
}

/**
 * Sanitize HTML to prevent XSS
 */
function sanitizeHTML(html) {
    const temp = document.createElement('div');
    temp.textContent = html;
    return temp.innerHTML;
}

/**
 * Copy text to clipboard
 */
async function copyToClipboard(text) {
    try {
        await navigator.clipboard.writeText(text);
        return true;
    } catch (error) {
        console.error('Failed to copy to clipboard:', error);
        return false;
    }
}

/**
 * Share content using Web Share API
 */
async function shareContent(data) {
    if (navigator.share) {
        try {
            await navigator.share(data);
            return true;
        } catch (error) {
            console.error('Failed to share:', error);
            return false;
        }
    } else {
        // Fallback to copying link
        return await copyToClipboard(data.url || window.location.href);
    }
}

/**
 * Download content as file
 */
function downloadAsFile(content, filename, type = 'text/plain') {
    const blob = new Blob([content], { type });
    const url = URL.createObjectURL(blob);
    
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    
    URL.revokeObjectURL(url);
}

// Global functions that can be called from HTML
window.AIAcademy = {
    saveToStorage,
    getFromStorage,
    removeFromStorage,
    copyToClipboard,
    shareContent,
    downloadAsFile,
    formatDate,
    calculateReadingTime,
    sanitizeHTML,
    debounce,
    updateApp,
    AppState,
    APP_CONFIG
};

// Expose some functions globally for HTML onclick handlers
window.updateApp = updateApp;
window.copyToClipboard = copyToClipboard;

console.log('AI Academy JavaScript loaded successfully');
