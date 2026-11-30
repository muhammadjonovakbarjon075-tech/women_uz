// MIRRA service worker: push bildirishnomalar + keshlash (AI modellar ~24 MB — bir marta yuklanadi).
// Ikki kesh: AI modellar (katta, kamdan-kam o'zgaradi) va sayt fayllari (har build'da yangilanadi).
// Build identifikatorini scripts/sw-build-id.mjs yozadi — eski fayllar to'planib qolmaydi.
const MODELS = 'mirra-models-v1';
const ASSETS = 'mirra-assets-__BUILD__';
const HEAVY = /\/(models|wasm)\//;        // katta, o'zgarmas fayllar: cache-first
const STATIC = /\/assets\/|\/icons\/|\/images\//;

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== MODELS && k !== ASSETS) await caches.delete(k);
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;
  if (url.pathname.startsWith('/api/') || url.pathname.startsWith('/ws') || url.pathname.startsWith('/uploads/')) return;

  if (HEAVY.test(url.pathname) || STATIC.test(url.pathname)) {
    // Cache-first
    e.respondWith((async () => {
      const cache = await caches.open(HEAVY.test(url.pathname) ? MODELS : ASSETS);
      const hit = await cache.match(e.request);
      if (hit) return hit;
      const res = await fetch(e.request);
      if (res.ok) cache.put(e.request, res.clone());
      return res;
    })());
    return;
  }
  if (e.request.mode === 'navigate') {
    // Network-first: yangi versiya darhol; internet yo'q bo'lsa — keshdagi sahifa
    e.respondWith((async () => {
      const cache = await caches.open(ASSETS);
      try {
        const res = await fetch(e.request);
        if (res.ok) cache.put(e.request, res.clone());
        return res;
      } catch {
        return (await cache.match(e.request)) ?? (await cache.match('/')) ?? Response.error();
      }
    })());
  }
});

self.addEventListener('push', (e) => {
  let d = {};
  try { d = e.data?.json() ?? {}; } catch { d = { body: e.data?.text() }; }
  e.waitUntil(self.registration.showNotification(d.title || 'MIRRA', {
    body: d.body || 'Yangi xabar',
    icon: '/icons/icon-192.png',
    badge: '/icons/icon-192.png',
    tag: d.tag || 'mirra',
    renotify: true,
    data: { url: d.url || '/#chat' },
  }));
});

self.addEventListener('notificationclick', (e) => {
  e.notification.close();
  const target = new URL(e.notification.data?.url || '/#chat', location.origin).href;
  e.waitUntil((async () => {
    const all = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    const open = all.find((c) => new URL(c.url).origin === location.origin);
    if (open) { await open.focus(); open.navigate(target); } else await self.clients.openWindow(target);
  })());
});
