/**
 * StudyGram Lightweight Service Worker (PWA support).
 * Caches core UI stylesheets and icons while always passing API and video
 * requests directly to the Flask backend.
 */

const CACHE_NAME = "studygram-static-v1";
const STATIC_ASSETS = [
  "/css/style.css",
  "/css/auth.css",
  "/css/feed.css",
  "/css/admin.css",
  "/css/responsive.css",
  "/assets/logo.svg",
  "/assets/default-avatar.svg",
  "/assets/icon-192.png",
  "/assets/icon-512.png"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(STATIC_ASSETS)).catch(() => {})
  );
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);

  // Never intercept API calls, uploads, or non-GET requests
  if (event.request.method !== "GET" || url.pathname.startsWith("/api/")) {
    return;
  }

  // Network-first for HTML pages and JS; cache fallback when offline
  event.respondWith(
    fetch(event.request).catch(() => caches.match(event.request))
  );
});
