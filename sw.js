// Service Worker: macht die App offline-fähig.
// Nach Änderungen die Versionsnummer erhöhen, damit die Handys die neue Version laden.
const VERSION = 'adr-scan-v3';
const FILES = ['./', 'index.html', 'style.css', 'app.js', 'data/produkte.js', 'lib/qrcode.js', 'lib/html5-qrcode.min.js',
  'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png'];

self.addEventListener('install', e => { e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES))); self.skipWaiting(); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k)))));
  self.clients.claim();
});
// Zuerst Netz (immer aktuell), ohne Netz aus dem Cache
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(fetch(e.request).then(r => { const copy = r.clone(); caches.open(VERSION).then(c => c.put(e.request, copy)); return r; })
    .catch(() => caches.match(e.request, { ignoreSearch: true })));
});
