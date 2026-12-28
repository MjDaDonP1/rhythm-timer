/* Rhythm Timer - macht die Web-Version nach dem ersten Besuch offline nutzbar.
 * Copyright (C) 2026 Marvin Jaenich (ColdFro Games) · SPDX-License-Identifier: GPL-3.0-or-later
 * Bei jeder neuen Version die Nummer in CACHE erhöhen. */
var CACHE = 'rhythm-1.5.2';
var FILES = ['./', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png'];

self.addEventListener('install', function (e) {
    e.waitUntil(caches.open(CACHE).then(function (c) {
        return c.addAll(FILES.map(function (f) { return new Request(f, { cache: 'reload' }); }));
    }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
    e.waitUntil(caches.keys().then(function (keys) {
        return Promise.all(keys.filter(function (k) {
            return k.indexOf('rhythm-') === 0 && k !== CACHE;
        }).map(function (k) { return caches.delete(k); }));
    }).then(function () { return self.clients.claim(); }));
});

self.addEventListener('fetch', function (e) {
    if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
    e.respondWith(caches.open(CACHE).then(function (c) {
        return c.match(e.request, { ignoreSearch: true });
    }).then(function (hit) { return hit || fetch(e.request); }));
});
