const CACHE_NAME = "defence-ai-pwa-v3";

const APP_FILES = [
    "/pwa/",
    "/pwa/index.html",
    "/pwa/style.css",
    "/pwa/app.js",
    "/pwa/manifest.json",
    "/offline/storage.js"
];


// INSTALL
self.addEventListener("install", function (event) {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(function (cache) {
                return cache.addAll(APP_FILES);
            })
            .then(function () {
                return self.skipWaiting();
            })
    );
});


// ACTIVATE
self.addEventListener("activate", function (event) {
    event.waitUntil(
        caches.keys().then(function (cacheNames) {
            return Promise.all(
                cacheNames
                    .filter(function (name) {
                        return name !== CACHE_NAME;
                    })
                    .map(function (name) {
                        return caches.delete(name);
                    })
            );
        }).then(function () {
            return self.clients.claim();
        })
    );
});


// FETCH
self.addEventListener("fetch", function (event) {
    const request = event.request;
    const url = new URL(request.url);

    // Only handle requests from this application.
    if (url.origin !== self.location.origin) {
        return;
    }

    // Never cache login or API responses.
    if (url.pathname.startsWith("/auth/") ||
        url.pathname.startsWith("/admin/") ||
        url.pathname.startsWith("/reviewer/")) {
        return;
    }

    // Navigation: try network first, then cached app page.
    if (request.mode === "navigate") {
        event.respondWith(
            fetch(request)
                .then(function (response) {
                    if (response.ok) {
                        const copy = response.clone();
                        caches.open(CACHE_NAME).then(function (cache) {
                            cache.put(request, copy);
                        });
                    }
                    return response;
                })
                .catch(async function () {
                    return await caches.match(request) ||
                        await caches.match("/pwa/index.html") ||
                        Response.error();
                })
        );
        return;
    }

    // Static application files: cache first.
    if (url.pathname.startsWith("/pwa/") || url.pathname.startsWith("/offline/")) {
        event.respondWith(
            caches.match(request).then(function (cachedResponse) {
                if (cachedResponse) {
                    return cachedResponse;
                }

                return fetch(request).then(function (response) {
                    if (response.ok) {
                        const copy = response.clone();
                        caches.open(CACHE_NAME).then(function (cache) {
                            cache.put(request, copy);
                        });
                    }
                    return response;
                });
            })
        );
    }
});
