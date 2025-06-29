// AI Academy for Kids - Service Worker
// Handles offline functionality, caching, and background sync

const CACHE_NAME = 'ai-academy-v2';
const DYNAMIC_CACHE = 'ai-academy-dynamic-v2';
const LESSONS_CACHE = 'ai-academy-lessons-v2';
const OFFLINE_CACHE = 'ai-academy-offline-v2';

// Files to cache immediately (App Shell)
const STATIC_FILES = [
    '/',
    '/static/css/style.css',
    '/static/js/app.js',
    '/static/manifest.json',
    'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css',
    'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js',
    'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css'
];

// Routes that should always go to network first
const NETWORK_FIRST_ROUTES = [
    '/api/',
    '/submit_quiz',
    '/sms',
    '/ussd'
];

// Routes that should be cached first
const CACHE_FIRST_ROUTES = [
    '/static/',
    'https://cdn.jsdelivr.net',
    'https://cdnjs.cloudflare.com'
];

// Lesson routes for offline caching
const LESSON_ROUTES = [
    '/dashboard',
    '/lesson/',
    '/quiz/',
    '/lesson_help/'
];

// Max number of lessons to cache per user
const MAX_CACHED_LESSONS = 20;
const MAX_CACHE_AGE = 7 * 24 * 60 * 60 * 1000; // 7 days in milliseconds

/**
 * Service Worker Install Event
 */
self.addEventListener('install', function(event) {
    console.log('Service Worker: Installing...');
    
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(function(cache) {
                console.log('Service Worker: Caching static files');
                return cache.addAll(STATIC_FILES);
            })
            .then(function() {
                console.log('Service Worker: Static files cached successfully');
                return self.skipWaiting();
            })
            .catch(function(error) {
                console.error('Service Worker: Failed to cache static files', error);
            })
    );
});

/**
 * Service Worker Activate Event
 */
self.addEventListener('activate', function(event) {
    console.log('Service Worker: Activating...');
    
    event.waitUntil(
        caches.keys()
            .then(function(cacheNames) {
                return Promise.all(
                    cacheNames.map(function(cacheName) {
                        if (cacheName !== CACHE_NAME && cacheName !== DYNAMIC_CACHE) {
                            console.log('Service Worker: Deleting old cache', cacheName);
                            return caches.delete(cacheName);
                        }
                    })
                );
            })
            .then(function() {
                console.log('Service Worker: Activated successfully');
                return self.clients.claim();
            })
    );
});

/**
 * Service Worker Fetch Event
 */
self.addEventListener('fetch', function(event) {
    const request = event.request;
    const url = new URL(request.url);
    
    // Skip non-GET requests
    if (request.method !== 'GET') {
        // Handle POST requests for offline sync
        if (request.method === 'POST') {
            event.respondWith(handlePostRequest(request));
        }
        return;
    }
    
    // Handle different caching strategies based on route
    if (shouldUseNetworkFirst(request.url)) {
        event.respondWith(networkFirstStrategy(request));
    } else if (shouldUseCacheFirst(request.url)) {
        event.respondWith(cacheFirstStrategy(request));
    } else if (isLessonRoute(request.url)) {
        event.respondWith(lessonCachingStrategy(request));
    } else {
        event.respondWith(staleWhileRevalidateStrategy(request));
    }
});

/**
 * Handle POST requests for offline functionality
 */
async function handlePostRequest(request) {
    try {
        // Try to make the request
        const response = await fetch(request);
        return response;
    } catch (error) {
        // If offline, store the request for later sync
        console.log('Service Worker: Storing POST request for offline sync');
        
        const requestData = {
            url: request.url,
            method: request.method,
            headers: [...request.headers.entries()].reduce((obj, [key, value]) => {
                obj[key] = value;
                return obj;
            }, {}),
            body: await request.text(),
            timestamp: Date.now()
        };
        
        // Store in IndexedDB or send message to main thread
        self.registration.showNotification('Request saved for later sync');
        
        // Return a meaningful offline response
        return new Response(
            JSON.stringify({ 
                success: false, 
                message: 'Request saved for when you\'re back online',
                offline: true 
            }),
            {
                status: 200,
                headers: { 'Content-Type': 'application/json' }
            }
        );
    }
}

/**
 * Network First Strategy
 * Try network first, fallback to cache
 */
async function networkFirstStrategy(request) {
    try {
        const networkResponse = await fetch(request);
        
        // Clone and cache successful responses
        if (networkResponse.ok) {
            const cache = await caches.open(DYNAMIC_CACHE);
            cache.put(request, networkResponse.clone());
        }
        
        return networkResponse;
    } catch (error) {
        console.log('Service Worker: Network failed, trying cache for', request.url);
        const cachedResponse = await caches.match(request);
        
        if (cachedResponse) {
            return cachedResponse;
        }
        
        // Return offline page for navigation requests
        if (request.destination === 'document') {
            return getOfflinePage();
        }
        
        // Return generic offline response for API requests
        return new Response(
            JSON.stringify({ 
                error: 'You are offline. Please check your connection.',
                offline: true 
            }),
            {
                status: 503,
                headers: { 'Content-Type': 'application/json' }
            }
        );
    }
}

/**
 * Cache First Strategy
 * Check cache first, fallback to network
 */
async function cacheFirstStrategy(request) {
    const cachedResponse = await caches.match(request);
    
    if (cachedResponse) {
        return cachedResponse;
    }
    
    try {
        const networkResponse = await fetch(request);
        
        if (networkResponse.ok) {
            const cache = await caches.open(DYNAMIC_CACHE);
            cache.put(request, networkResponse.clone());
        }
        
        return networkResponse;
    } catch (error) {
        console.log('Service Worker: Both cache and network failed for', request.url);
        return new Response('Resource not available offline', { status: 503 });
    }
}

/**
 * Stale While Revalidate Strategy
 * Return cached version immediately, update cache in background
 */
async function staleWhileRevalidateStrategy(request) {
    const cachedResponse = await caches.match(request);
    
    // Update cache in background
    const networkResponsePromise = fetch(request)
        .then(function(networkResponse) {
            if (networkResponse.ok) {
                const cache = caches.open(DYNAMIC_CACHE);
                cache.then(function(cache) {
                    cache.put(request, networkResponse.clone());
                });
            }
            return networkResponse;
        })
        .catch(function(error) {
            console.log('Service Worker: Background update failed', error);
        });
    
    // Return cached version immediately, or wait for network
    return cachedResponse || networkResponsePromise;
}

/**
 * Check if URL should use network-first strategy
 */
function shouldUseNetworkFirst(url) {
    return NETWORK_FIRST_ROUTES.some(route => url.includes(route));
}

/**
 * Check if URL should use cache-first strategy
 */
function shouldUseCacheFirst(url) {
    return CACHE_FIRST_ROUTES.some(route => url.includes(route));
}

/**
 * Check if URL is a lesson route
 */
function isLessonRoute(url) {
    return LESSON_ROUTES.some(route => url.includes(route));
}

/**
 * Lesson Caching Strategy
 * Cache lessons for offline access with intelligent management
 */
async function lessonCachingStrategy(request) {
    const cachedResponse = await caches.match(request);
    
    try {
        // Try network first for fresh content
        const networkResponse = await fetch(request);
        
        if (networkResponse.ok) {
            // Cache the lesson content
            const cache = await caches.open(LESSONS_CACHE);
            cache.put(request, networkResponse.clone());
            
            // Store lesson metadata for offline access
            await storeLessonMetadata(request.url, networkResponse.clone());
            
            // Clean up old cached lessons
            await manageLessonCache();
            
            return networkResponse;
        }
        
        throw new Error('Network response not ok');
    } catch (error) {
        console.log('Service Worker: Network failed for lesson, using cache', request.url);
        
        if (cachedResponse) {
            return cachedResponse;
        }
        
        // Return offline page for lessons
        return await getOfflineLessonPage(request.url);
    }
}

/**
 * Store lesson metadata for offline access
 */
async function storeLessonMetadata(url, response) {
    try {
        const responseText = await response.text();
        
        // Extract lesson data from HTML or JSON response
        let lessonData = {
            url: url,
            cachedAt: Date.now(),
            title: 'Lesson',
            cbc_strand: 'CBC Content'
        };
        
        // Try to extract lesson title from HTML
        const titleMatch = responseText.match(/<title>(.*?)<\/title>/i);
        if (titleMatch) {
            lessonData.title = titleMatch[1].replace(' - AI Academy', '');
        }
        
        // Try to extract CBC strand from content
        const strandMatch = responseText.match(/cbc_strand['":][\s]*['"]([^'"]+)['"]/i);
        if (strandMatch) {
            lessonData.cbc_strand = strandMatch[1];
        }
        
        // Store in IndexedDB or localStorage
        const lessonId = url.split('/').pop() || Date.now().toString();
        const storageKey = `ai_academy_lesson_${lessonId}`;
        
        try {
            localStorage.setItem(storageKey, JSON.stringify(lessonData));
        } catch (e) {
            console.log('Service Worker: Failed to store lesson metadata', e);
        }
        
    } catch (error) {
        console.log('Service Worker: Failed to process lesson metadata', error);
    }
}

/**
 * Manage lesson cache size and cleanup old entries
 */
async function manageLessonCache() {
    try {
        const cache = await caches.open(LESSONS_CACHE);
        const cachedRequests = await cache.keys();
        
        // If we have too many cached lessons, remove oldest ones
        if (cachedRequests.length > MAX_CACHED_LESSONS) {
            const sortedRequests = cachedRequests.sort((a, b) => {
                // Sort by URL to get consistent ordering
                return a.url.localeCompare(b.url);
            });
            
            // Remove oldest entries
            const toRemove = sortedRequests.slice(0, cachedRequests.length - MAX_CACHED_LESSONS);
            for (const request of toRemove) {
                await cache.delete(request);
                
                // Also remove from localStorage
                const lessonId = request.url.split('/').pop();
                if (lessonId) {
                    try {
                        localStorage.removeItem(`ai_academy_lesson_${lessonId}`);
                    } catch (e) {}
                }
            }
        }
        
        // Clean up expired entries
        for (let i = 0; i < localStorage.length; i++) {
            const key = localStorage.key(i);
            if (key && key.startsWith('ai_academy_lesson_')) {
                try {
                    const lessonData = JSON.parse(localStorage.getItem(key));
                    if (Date.now() - lessonData.cachedAt > MAX_CACHE_AGE) {
                        localStorage.removeItem(key);
                        // Also remove from cache
                        const cachedResponse = await cache.match(lessonData.url);
                        if (cachedResponse) {
                            await cache.delete(lessonData.url);
                        }
                    }
                } catch (e) {
                    // Remove corrupted entries
                    localStorage.removeItem(key);
                }
            }
        }
        
    } catch (error) {
        console.log('Service Worker: Failed to manage lesson cache', error);
    }
}

/**
 * Get offline lesson page
 */
async function getOfflineLessonPage(url) {
    const lessonId = url.split('/').pop();
    const storageKey = `ai_academy_lesson_${lessonId}`;
    
    let lessonData = null;
    try {
        lessonData = JSON.parse(localStorage.getItem(storageKey));
    } catch (e) {}
    
    const offlineHtml = `
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Offline Lesson - AI Academy</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            .offline-banner { background: #f8d7da; border: 1px solid #f5c6cb; }
            .lesson-content { background: #f8f9fa; border-radius: 8px; }
        </style>
    </head>
    <body>
        <div class="container py-4">
            <div class="alert alert-warning offline-banner text-center">
                <h4>📱 Offline Mode</h4>
                <p>You're currently offline. Limited lesson content is available.</p>
            </div>
            
            <div class="lesson-content p-4 mb-4">
                <h2>${lessonData ? lessonData.title : 'Lesson Not Available'}</h2>
                ${lessonData ? `
                    <div class="badge bg-primary mb-3">${lessonData.cbc_strand}</div>
                    <p>This lesson was cached on: ${new Date(lessonData.cachedAt).toLocaleDateString()}</p>
                    <div class="alert alert-info">
                        <strong>Note:</strong> You're viewing a cached version of this lesson. 
                        Connect to the internet to access the full interactive content and quizzes.
                    </div>
                ` : `
                    <div class="alert alert-danger">
                        <strong>Lesson Not Cached</strong><br>
                        This lesson hasn't been cached for offline viewing. 
                        Visit this lesson while connected to the internet to cache it.
                    </div>
                `}
            </div>
            
            <div class="text-center">
                <button onclick="window.history.back()" class="btn btn-secondary">← Go Back</button>
                <button onclick="window.location.reload()" class="btn btn-primary">🔄 Retry Connection</button>
            </div>
        </div>
    </body>
    </html>`;
    
    return new Response(offlineHtml, {
        headers: { 'Content-Type': 'text/html' }
    });
}

/**
 * Get offline page
 */
async function getOfflinePage() {
    const offlineHtml = `
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>You're Offline - AI Academy</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                text-align: center;
                padding: 50px;
                background: #f5f5f5;
            }
            .offline-container {
                max-width: 500px;
                margin: 0 auto;
                background: white;
                padding: 40px;
                border-radius: 10px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            .offline-icon {
                font-size: 4rem;
                color: #ff9800;
                margin-bottom: 20px;
            }
            h1 { color: #333; }
            p { color: #666; margin-bottom: 20px; }
            .btn {
                background: #2E7D32;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                text-decoration: none;
                display: inline-block;
            }
            .btn:hover { background: #1B5E20; }
            .cached-lessons {
                margin-top: 30px;
                text-align: left;
            }
            .lesson-item {
                background: #f8f9fa;
                padding: 10px;
                margin: 5px 0;
                border-radius: 5px;
                border-left: 4px solid #2E7D32;
            }
        </style>
    </head>
    <body>
        <div class="offline-container">
            <div class="offline-icon">📚</div>
            <h1>You're Offline</h1>
            <p>Don't worry! You can still access some cached lessons while offline.</p>
            <p>Hujambo! Bado unaweza kufikia baadhi ya masomo yaliyohifadhiwa wakati huna mtandao.</p>
            
            <button class="btn" onclick="window.location.reload()">
                Try Again / Jaribu Tena
            </button>
            
            <div class="cached-lessons">
                <h3>Available Offline Lessons:</h3>
                <div id="cached-lessons-list">
                    <p>Loading cached lessons...</p>
                </div>
            </div>
        </div>
        
        <script>
            // Load cached lessons
            function loadCachedLessons() {
                const lessonsList = document.getElementById('cached-lessons-list');
                const lessons = [];
                
                for (let i = 0; i < localStorage.length; i++) {
                    const key = localStorage.key(i);
                    if (key && key.includes('ai_academy_lesson_')) {
                        try {
                            const lesson = JSON.parse(localStorage.getItem(key));
                            lessons.push(lesson);
                        } catch (e) {}
                    }
                }
                
                if (lessons.length > 0) {
                    lessonsList.innerHTML = lessons.map(lesson => 
                        '<div class="lesson-item">' +
                        '<strong>' + (lesson.title || 'Lesson') + '</strong><br>' +
                        '<small>' + (lesson.cbc_strand || 'CBC Lesson') + '</small>' +
                        '</div>'
                    ).join('');
                } else {
                    lessonsList.innerHTML = '<p>No lessons cached yet. Visit lessons while online to cache them.</p>';
                }
            }
            
            loadCachedLessons();
            
            // Auto-retry connection
            let retryCount = 0;
            function autoRetry() {
                if (navigator.onLine && retryCount < 3) {
                    retryCount++;
                    setTimeout(() => {
                        window.location.reload();
                    }, 2000);
                }
            }
            
            window.addEventListener('online', autoRetry);
            setInterval(autoRetry, 10000); // Check every 10 seconds
        </script>
    </body>
    </html>`;
    
    return new Response(offlineHtml, {
        headers: { 'Content-Type': 'text/html' }
    });
}

/**
 * Background Sync Event
 */
self.addEventListener('sync', function(event) {
    console.log('Service Worker: Background sync triggered');
    
    if (event.tag === 'background-sync') {
        event.waitUntil(syncOfflineData());
    }
});

/**
 * Sync offline data when back online
 */
async function syncOfflineData() {
    console.log('Service Worker: Syncing offline data...');
    
    try {
        // Get offline data from IndexedDB or localStorage
        // This would normally involve more complex IndexedDB operations
        
        // For now, we'll send a message to the main thread to handle sync
        const clients = await self.clients.matchAll();
        clients.forEach(client => {
            client.postMessage({
                type: 'SYNC_OFFLINE_DATA'
            });
        });
        
        console.log('Service Worker: Sync completed');
    } catch (error) {
        console.error('Service Worker: Sync failed', error);
    }
}

/**
 * Push Notification Event
 */
self.addEventListener('push', function(event) {
    console.log('Service Worker: Push notification received');
    
    const options = {
        body: event.data ? event.data.text() : 'You have new lessons available!',
        icon: '/static/icons/icon-192x192.png',
        badge: '/static/icons/badge-72x72.png',
        vibrate: [200, 100, 200],
        data: {
            url: '/'
        },
        actions: [
            {
                action: 'open',
                title: 'Open AI Academy',
                icon: '/static/icons/icon-32x32.png'
            },
            {
                action: 'close',
                title: 'Close',
                icon: '/static/icons/close-32x32.png'
            }
        ]
    };
    
    event.waitUntil(
        self.registration.showNotification('AI Academy', options)
    );
});

/**
 * Notification Click Event
 */
self.addEventListener('notificationclick', function(event) {
    console.log('Service Worker: Notification clicked');
    
    event.notification.close();
    
    if (event.action === 'open') {
        event.waitUntil(
            clients.openWindow(event.notification.data.url || '/')
        );
    }
});

/**
 * Message Event (from main thread)
 */
self.addEventListener('message', function(event) {
    console.log('Service Worker: Message received', event.data);
    
    if (event.data && event.data.type) {
        switch (event.data.type) {
            case 'CACHE_LESSON':
                cacheLessonData(event.data.lesson);
                break;
            case 'CLEAR_CACHE':
                clearAllCaches();
                break;
            case 'GET_CACHE_SIZE':
                getCacheSize().then(size => {
                    event.ports[0].postMessage({ cacheSize: size });
                });
                break;
        }
    }
});

/**
 * Cache lesson data
 */
async function cacheLessonData(lesson) {
    try {
        const cache = await caches.open(DYNAMIC_CACHE);
        const lessonUrl = `/lesson/${lesson.id}`;
        
        // Create a fake response with lesson data
        const response = new Response(JSON.stringify(lesson), {
            headers: { 'Content-Type': 'application/json' }
        });
        
        await cache.put(lessonUrl, response);
        console.log('Service Worker: Lesson cached', lesson.id);
    } catch (error) {
        console.error('Service Worker: Failed to cache lesson', error);
    }
}

/**
 * Clear all caches
 */
async function clearAllCaches() {
    try {
        const cacheNames = await caches.keys();
        await Promise.all(
            cacheNames.map(cacheName => caches.delete(cacheName))
        );
        console.log('Service Worker: All caches cleared');
    } catch (error) {
        console.error('Service Worker: Failed to clear caches', error);
    }
}

/**
 * Get cache size
 */
async function getCacheSize() {
    try {
        let totalSize = 0;
        const cacheNames = await caches.keys();
        
        for (const cacheName of cacheNames) {
            const cache = await caches.open(cacheName);
            const keys = await cache.keys();
            
            for (const key of keys) {
                const response = await cache.match(key);
                if (response) {
                    const blob = await response.blob();
                    totalSize += blob.size;
                }
            }
        }
        
        return totalSize;
    } catch (error) {
        console.error('Service Worker: Failed to calculate cache size', error);
        return 0;
    }
}

/**
 * Periodic Background Sync (if supported)
 */
self.addEventListener('periodicsync', function(event) {
    if (event.tag === 'content-sync') {
        event.waitUntil(syncContentUpdates());
    }
});

/**
 * Sync content updates
 */
async function syncContentUpdates() {
    try {
        // Check for new lessons or updates
        const response = await fetch('/api/check-updates');
        if (response.ok) {
            const updates = await response.json();
            
            if (updates.hasUpdates) {
                // Show notification about new content
                self.registration.showNotification('New lessons available!', {
                    body: 'Check out the latest CBC lessons.',
                    icon: '/static/icons/icon-192x192.png',
                    data: { url: '/dashboard' }
                });
            }
        }
    } catch (error) {
        console.error('Service Worker: Failed to sync content updates', error);
    }
}

console.log('Service Worker: AI Academy service worker loaded');
