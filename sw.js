/* Offline copy of the Training Tracker.
   To release an update: raise appVersion in src/build/config.json, rebuild, then push. The build writes it here.
   Rules (since 2026-12-14.1, after a phone stuck between versions opened to a white screen when it had signal):
   1. Opening the app never waits on the network. The app page always comes from a saved copy, this version's or,
      if that is missing, any older version's. The network is only used when no saved copy exists at all.
   2. A new version saves a complete, checked copy first, then takes over by itself. Nothing asks you to tap
      Update, and the page is never reloaded under you; the new version shows the next time you open the app.
   3. Old copies are deleted only after the new copy is confirmed complete.
   4. If the phone has cleared every saved copy, the next opening comes from the network and is saved again. */
const VERSION = "2026-12-14.1";
const CACHE = "training-tracker-" + VERSION;
const FILES = ["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png"];
const MATCH = {ignoreSearch: true, ignoreVary: true};

self.addEventListener("install", event => {
  event.waitUntil(caches.open(CACHE).then(cache => Promise.all(FILES.map(f =>
    fetch(new Request(f, {cache: "reload"})).then(res => {
      // A redirected or failed answer is not a usable copy: stop, and keep the version already installed.
      if (!res.ok || res.redirected) throw new Error("Could not save " + f + " (" + res.status + ")");
      return cache.put(f, res);
    })))).then(() => self.skipWaiting()));
});

self.addEventListener("activate", event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.match("index.html", MATCH)).then(hit => !hit ? null :
    caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith("training-tracker-") && k !== CACHE).map(k => caches.delete(k)))))
    .then(() => self.clients.claim()));
});

self.addEventListener("message", event => {
  // "skip-waiting" is sent by versions up to 2026-12-10.1; this version no longer waits, but answers it anyway.
  if (event.data === "skip-waiting") self.skipWaiting();
  // The Settings status line asks which version is serving and whether its copy is complete.
  if (event.data === "status" && event.ports[0]) caches.open(CACHE).then(c => c.match("index.html", MATCH))
    .then(hit => event.ports[0].postMessage({version: VERSION, saved: !!hit}));
});

// This version's copy first, then any saved copy, then the network.
function saved(key){
  return caches.open(CACHE).then(c => c.match(key, MATCH)).then(hit => hit || caches.match(key, MATCH));
}

self.addEventListener("fetch", event => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url), scope = new URL(self.registration.scope);
  if (url.origin !== location.origin) return;
  // Opening the app (the folder or index.html, with any extras after "?") always gets the saved app page.
  const isApp = req.mode === "navigate" && (url.pathname === scope.pathname || url.pathname === scope.pathname + "index.html");
  event.respondWith(saved(isApp ? "index.html" : req).then(hit => hit ||
    fetch(req).then(res => {
      // No saved copy at all (cleared by the phone): save this one, so the next opening is instant again.
      if (isApp && res.ok && !res.redirected) { const copy = res.clone(); caches.open(CACHE).then(c => c.put("index.html", copy)); }
      return res;
    }).catch(() => req.mode === "navigate" ? saved("index.html").then(h => h || Response.error()) : Response.error())));
});
