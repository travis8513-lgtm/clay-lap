// STAGGER KARTS. Copyright (c) 2026 Stagger. All rights reserved.
// STAGGER KARTS offline cache. Bump VERSION when app files change.
const VERSION = "claylap-app-128";
const FILES = ["./", "./index.html", "./manifest.json", "./icon-192.png", "./icon-512.png", "./qr.svg"];
self.addEventListener("install", e => { e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES.map(f => new Request(f, { cache: "reload" }))))); self.skipWaiting(); });
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k)))));
  self.clients.claim();
});
// Network first (so updates show up), fall back to the saved copy when there's no signal.
self.addEventListener("fetch", e => {
  if (e.request.headers.has("Authorization") || e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return; // weather etc. always live
  // "no-cache" = always ask the server for the newest copy (GitHub tells phones to reuse old copies for 10 minutes)
  e.respondWith(fetch(e.request.url, { cache: "no-cache" }).then(r => {
    if (!r.ok) throw new Error(r.status);
    const copy = r.clone(); caches.open(VERSION).then(c => c.put(e.request, copy)); return r;
  }).catch(() => caches.match(e.request).then(r => r || caches.match("./index.html"))));
});
