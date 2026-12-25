// Offline support for Terminus 3D. Everything is kept in this game's own database rather than the browser's shared
// cache: every game on this address shares that cache, and the original Terminus clears it whenever it updates.
// The game's code is network-first, so an update shows on the next open. Pictures are kept once and reused: their
// address changes when they do. Bump VERSION whenever files change.
const VERSION = 'terminus3d-1';
const ASSETS = [
  './', 'index.html', 'style.css', 'manifest.webmanifest',
  'js/main.js', 'js/app.js', 'js/audio.js', 'js/data.js', 'js/orbit.js', 'js/vessel.js', 'js/state.js', 'js/render.js', 'js/art.js', 'js/launchers.js', 'js/ui.js', 'js/report.js', 'js/runs.js', 'js/art2.js', 'js/depot.js', 'js/sprites.js', 'art/manifest.js', 'dev/kit.js', 'dev/designs/buildings.js', 'dev/designs/buildings3.js', 'dev/designs/power9.js', 'dev/designs/craft.js', 'dev/designs/ark3.js', 'dev/designs/colony7.js', 'dev/designs/colonylvl.js', 'dev/designs/orbitlvl.js', 'dev/designs/colony.js', 'dev/designs/orbital3.js',
  'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png',
  'fonts/barlow-condensed-latin-500-normal.woff2', 'fonts/barlow-condensed-latin-600-normal.woff2', 'fonts/barlow-latin-400-normal.woff2', 'fonts/barlow-latin-500-normal.woff2', 'fonts/ibm-plex-mono-latin-400-normal.woff2', 'fonts/ibm-plex-mono-latin-500-normal.woff2',
];
const DB = 'terminus3d-files';
let dbp = null;
const db = () => dbp || (dbp = new Promise((ok, no) => { const q = indexedDB.open(DB, 1); q.onupgradeneeded = () => q.result.createObjectStore('f'); q.onsuccess = () => { q.result.onclose = () => { dbp = null; }; ok(q.result); }; q.onerror = () => { dbp = null; no(q.error); }; }));
const tx = async (mode, fn) => { const d = await db(); return new Promise((ok, no) => { const t = d.transaction('f', mode), r = fn(t.objectStore('f')); t.oncomplete = () => ok(r && r.result); t.onerror = t.onabort = () => no(t.error); }); };
const keyOf = u => { const p = new URL(u, self.registration.scope); return p.href.slice(self.registration.scope.length).split('?')[0] || './'; };
const put = async (key, res, v) => { const body = await res.blob(); await tx('readwrite', s => s.put({ body, type: res.headers.get('content-type') || body.type, v }, key)); };
const get = async (key, v) => { const e = await tx('readonly', s => s.get(key)).catch(() => null); return e && (v === undefined || e.v === v) ? new Response(e.body, { headers: { 'content-type': e.type } }) : null; };
self.addEventListener('install', e => {
  e.waitUntil(Promise.all(ASSETS.map(async a => { const r = await fetch(a, { cache: 'no-cache' }); if (!r.ok) throw new Error(a); await put(keyOf(a), r, VERSION); })).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const req = e.request, u = new URL(req.url);
  if (req.method !== 'GET' || u.origin !== location.origin || !u.href.startsWith(self.registration.scope)) return;
  const key = keyOf(req.url);
  if (key.startsWith('art/') && key.endsWith('.webp')) {
    const v = u.search;
    e.respondWith(get(key, v).then(hit => hit || fetch(req).then(res => { if (res.ok) e.waitUntil(put(key, res.clone(), v).catch(() => {})); return res; }).catch(async () => (await get(key)) || new Response('Offline', { status: 503 }))));
    return;
  }
  e.respondWith(fetch(req, { cache: 'no-cache' }).then(res => { if (res.ok) e.waitUntil(put(key, res.clone(), VERSION).catch(() => {})); return res; })
    .catch(async () => (await get(key)) || (req.mode === 'navigate' ? await get('./') : null) || new Response('Offline', { status: 503 })));
});
