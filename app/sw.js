// Offline support: keep the whole app and the strain list on the phone.
// The build replaces __BUILD__ with the build date and commit, so each release gets a fresh cache.
const CACHE = "canna-oisseur-__BUILD__";
const PRECACHE = [
  "./",
  "index.html",
  "about.html",
  "settings.html",
  "manifest.webmanifest",
  "css/app.css",
  "js/app.js",
  "js/bud.js",
  "js/card.js",
  "js/early-prefs.js",
  "js/feel.js",
  "js/profile.js",
  "js/normalize.js",
  "js/prefs.js",
  "js/search.js",
  "js/settings.js",
  "js/storage.js",
  "js/terpenes.js",
  "js/ui.js",
  "vendor/fuse.mjs",
  "vendor/FUSE-LICENSE",
  "fonts/spectral-latin-600-italic.woff2",
  "fonts/SPECTRAL-OFL.txt",
  "icons/icon-192.png",
  "icons/icon-512.png",
  "data/strains.json"
];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(PRECACHE.map((url) => new Request(url, { cache: "reload" })))).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith("canna-oisseur-") && k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

// Cache first, then refresh the cached copy in the background.
self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (request.method !== "GET" || new URL(request.url).origin !== self.location.origin) return;
  event.respondWith(
    caches.open(CACHE).then(async (cache) => {
      const cached = await cache.match(request, { ignoreSearch: true });
      const refresh = fetch(request)
        .then((response) => {
          if (response.ok) cache.put(request, response.clone());
          return response;
        })
        .catch(() => cached);
      if (cached) {
        event.waitUntil(refresh);
        return cached;
      }
      return refresh;
    }),
  );
});
