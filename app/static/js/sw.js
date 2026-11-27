// Women UZ service worker: core pages open offline, static files load fast on slow internet.
const VERSION = "v5";
const STATIC_CACHE = `static-${VERSION}`;
const PAGE_CACHE = `pages-${VERSION}`;

const PRECACHE = [
  "/",
  "/oflayn",
  "/kalkulyator/",
  "/static/css/app.css",
  "/static/js/app.js",
  "/static/js/theme-init.js",
  "/static/icons/icon.svg",
  "/static/fonts/noto-sans-latin-400-normal.woff2",
  "/static/fonts/noto-sans-latin-700-normal.woff2",
  "/static/fonts/noto-serif-latin-700-normal.woff2",
];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(STATIC_CACHE).then((c) => c.addAll(PRECACHE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => ![STATIC_CACHE, PAGE_CACHE].includes(k)).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== self.location.origin) return;
  // Never cache personal pages (the server also marks them "no-store").
  var PRIVATE = ["/ai", "/admin", "/kirish", "/mahalla/panel", "/mahalla/admin", "/akademiya/usta", "/imkoniyatlar/admin"];
  if (PRIVATE.some(function (p) { return url.pathname.startsWith(p); })) return;

  if (url.pathname.startsWith("/static/")) {
    // cache-first for static assets
    event.respondWith(
      caches.match(req).then((hit) => hit || fetch(req).then((res) => {
        const copy = res.clone();
        caches.open(STATIC_CACHE).then((c) => c.put(req, copy));
        return res;
      }))
    );
    return;
  }

  if (req.mode === "navigate") {
    // network-first for pages, fall back to cache, then to the offline page
    event.respondWith(
      fetch(req).then((res) => {
        if (res.ok && !(res.headers.get("Cache-Control") || "").includes("no-store")) {
          const copy = res.clone();
          caches.open(PAGE_CACHE).then((c) => c.put(req, copy));
        }
        return res;
      }).catch(() => caches.match(req).then((hit) => hit || caches.match("/oflayn")))
    );
  }
});

// The page asks to forget cached pages on logout (shared phones).
self.addEventListener("message", (event) => {
  if (event.data === "logout") {
    event.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k.startsWith("pages-")).map((k) => caches.delete(k)))));
  }
});
