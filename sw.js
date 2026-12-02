// Offline support for the installed app: always try the network first (so the
// monthly data shows as soon as it's published), fall back to the last copy.
const CACHE = 'gb-v1';
const CORE = ['./', 'index.html', 'd3geo.js', 'manifest.webmanifest', 'icons/icon-192.png',
  'data/bonds.json', 'data/fx.json', 'data/meta.json', 'data/world.json'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const same = url.origin === self.location.origin;
  if (!same && !/cdnjs\.cloudflare\.com|fonts\.(googleapis|gstatic)\.com/.test(url.host)) return;
  const key = same ? url.origin + url.pathname : req.url;  // ignore the ?v= cache-buster
  e.respondWith(
    fetch(req).then((r) => {
      if (r.ok || r.type === 'opaque') { const copy = r.clone(); caches.open(CACHE).then((c) => c.put(key, copy)); }
      return r;
    }).catch(() => caches.match(key).then((m) => m || caches.match(req, { ignoreSearch: true })))
  );
});
