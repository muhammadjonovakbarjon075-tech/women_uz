// MIRRA service worker: oflayn rejim + push bildirishnomalar.
//
// Kesh turlari:
//  * MODELS — AI modellar va WebAssembly (~37 MB, kamdan-kam o'zgaradi): cache-first, alohida saqlanadi.
//  * ASSETS — sayt qobig'i (HTML, JS, CSS, shrift, rasm): o'rnatishda oldindan yuklanadi, har build'da yangilanadi.
//  * DATA   — ochiq ma'lumotlar (xizmatlar, ustalar, portfolio, parvarish): internet bo'lmasa oxirgi nusxa.
// Shaxsiy ma'lumotlar (/api/me, yozilishlar, chat) hech qachon keshlanmaydi.
//
// PRECACHE va MODEL_FILES ro'yxatlarini build vaqtida scripts/sw-build-id.mjs to'ldiradi.
const MODELS = 'mirra-models-v1';
const ASSETS = 'mirra-assets-__BUILD__';
const DATA = 'mirra-data-v1';
const PRECACHE = [/*__PRECACHE__*/];
const MODEL_FILES = [/*__MODELS__*/];

const HEAVY = /\/(models|wasm)\//;
const STATIC = /\/(assets|icons|images|fonts)\//;
const PUBLIC_API = /^\/api\/(services|masters|portfolio|care|payments\/config|auth\/methods)$/;
const NET_TIMEOUT = 4000; // sekin internetda sahifa "qotib" qolmasin: 4 soniyadan keyin keshdagi nusxa

self.addEventListener('install', (e) => {
  e.waitUntil((async () => {
    const cache = await caches.open(ASSETS);
    // Bittasi yuklanmasa ham qolganlari saqlansin (addAll bitta xatoda hammasini bekor qiladi)
    await Promise.all(PRECACHE.map((u) => cache.add(new Request(u, { cache: 'reload' })).catch(() => {})));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (![MODELS, ASSETS, DATA].includes(k)) await caches.delete(k);
    await self.clients.claim();
  })());
});

// AI modellarni fonda yuklab qo'yamiz (sahifa so'raganda) — keyingi safar internetsiz ham ko'zgu ishlaydi.
const warmModels = async () => {
  const cache = await caches.open(MODELS);
  for (const u of MODEL_FILES) {
    try {
      if (await cache.match(u)) continue;
      const res = await fetch(u);
      if (res.ok) await cache.put(u, res);
    } catch { /* internet yo'q — keyinroq, birinchi ishlatilganda yuklanadi */ }
  }
};
self.addEventListener('message', (e) => {
  if (e.data === 'warm-models') e.waitUntil(warmModels());
});

const timeout = (ms) => new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), ms));

const networkFirst = async (req, cacheName, key = req) => {
  const cache = await caches.open(cacheName);
  const net = fetch(req).then((res) => {
    if (res.ok) cache.put(key, res.clone());
    return res;
  });
  try {
    return await Promise.race([net, timeout(NET_TIMEOUT)]);
  } catch {
    const hit = await cache.match(key);
    if (hit) return hit;
    return net; // keshda yo'q: tarmoq javobini kutamiz (yoki uning xatosini qaytaramiz)
  }
};

self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin) return;

  if (PUBLIC_API.test(url.pathname)) {
    e.respondWith(networkFirst(e.request, DATA).catch(() => new Response(JSON.stringify({ error: 'offline' }), {
      status: 503, headers: { 'content-type': 'application/json' },
    })));
    return;
  }
  if (url.pathname.startsWith('/api/') || url.pathname.startsWith('/ws') || url.pathname.startsWith('/uploads/')) return;

  if (HEAVY.test(url.pathname) || STATIC.test(url.pathname)) {
    // Cache-first: fayl nomida hash bor yoki fayl o'zgarmas
    e.respondWith((async () => {
      const cache = await caches.open(HEAVY.test(url.pathname) ? MODELS : ASSETS);
      const hit = await cache.match(e.request, { ignoreSearch: true });
      if (hit) return hit;
      const res = await fetch(e.request);
      if (res.ok) cache.put(e.request, res.clone());
      return res;
    })());
    return;
  }

  if (e.request.mode === 'navigate') {
    // Network-first: yangi versiya darhol; internet yo'q yoki juda sekin bo'lsa — keshdagi sahifa
    const page = url.pathname || '/';
    e.respondWith(networkFirst(e.request, ASSETS, page).catch(async () => {
      const cache = await caches.open(ASSETS);
      return (await cache.match(page)) ?? (await cache.match('/')) ?? (await cache.match('/index.html')) ?? Response.error();
    }));
    return;
  }

  // Qolgan o'z fayllarimiz (manifest va h.k.): tarmoq, bo'lmasa kesh
  e.respondWith(networkFirst(e.request, ASSETS).catch(() => Response.error()));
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
