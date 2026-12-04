// Tiny Tap service worker: the whole game is saved on first visit so it works offline.
// tools/build_site.mjs replaces the version on every deploy, which makes browsers fetch the new game.
const VERSION = '__VERSION__';
const CACHE = `tinytap-${VERSION}`;

self.addEventListener('install', event => event.waitUntil((async () => {
  const cache = await caches.open(CACHE);
  try {
    const res = await fetch('precache.json', { cache: 'no-store' });
    if (res.ok) await cache.addAll((await res.json()).files);
  } catch (err) { /* offline or a missing file: the fetch handler below still fills the cache as files are used */ }
  await self.skipWaiting();
})()));

self.addEventListener('activate', event => event.waitUntil((async () => {
  for (const key of await caches.keys()) if (key !== CACHE) await caches.delete(key);
  await self.clients.claim();
})()));

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== location.origin) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const page = req.mode === 'navigate';
    const hit = await cache.match(req, { ignoreSearch: page }) || (page ? await cache.match('index.html') : null);
    if (hit) return hit;
    const res = await fetch(req);
    if (res.ok) cache.put(req, res.clone());
    return res;
  })());
});
