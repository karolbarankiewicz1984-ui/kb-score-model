// Build injects CACHE, PREFIX, FILES (canonical URL paths) and DIGESTS.
const root = new URL('/', self.registration.scope).href;
const urls = new Map(FILES.map(p => [new URL(p, root).href, p]));
const key = p => new URL(p, root).href;
function valid(response, path) {
  if (!response || response.status !== 200 || response.redirected ||
      response.type === 'opaque' || response.type === 'opaqueredirect' ||
      response.headers.get('X-MultiModel-Shell') !== 'v2') return false;
  if (response.url !== key(path)) return false;
  const type = (response.headers.get('Content-Type') || '').toLowerCase();
  if (path === '/') return type.includes('text/html');
  if (path.endsWith('.js')) return /(?:javascript|ecmascript)/.test(type);
  if (path.endsWith('.css')) return type.includes('text/css');
  if (path.endsWith('.png')) return type.includes('image/png');
  if (path.endsWith('.svg')) return type.includes('image/svg+xml');
  return path.endsWith('.webmanifest') && /(?:json|manifest)/.test(type);
}
async function verified(response, path) {
  if (!valid(response, path)) return false;
  const digest = await crypto.subtle.digest('SHA-256', await response.clone().arrayBuffer());
  return Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2, '0')).join('') === DIGESTS[path];
}
self.addEventListener('install', event => event.waitUntil((async () => {
  // A deployment may change mid-download. Check every byte before storing a new shell.
  const entries = await Promise.all(FILES.map(async path => {
    const response = await fetch(key(path), {cache:'no-store', credentials:'same-origin', redirect:'error'});
    if (!(await verified(response,path))) throw new Error('Unverified shell: '+path);
    return [key(path), response];
  }));
  const cache = await caches.open(CACHE);
  await Promise.all(entries.map(([url,response]) => cache.put(url,response)));
  await self.skipWaiting();
})()));
self.addEventListener('activate', event => event.waitUntil((async () => {
  await self.clients.claim();
  // Preserve other applications' caches, and never touch IndexedDB.
  const keys = await caches.keys();
  await Promise.all(keys.filter(k=>k.startsWith(PREFIX)&&k!==CACHE).map(k=>caches.delete(k)));
})()));
async function cached(path) {
  try {
    const response = await (await caches.open(CACHE)).match(key(path));
    if (valid(response,path)) return response;
  } catch { /* an unavailable cache must not break online access */ }
  return null;
}
function unavailable() {
  return new Response('MultiModel: brak połączenia i poprawnej kopii aplikacji. Spróbuj ponownie online.', {status:503,headers:{'Content-Type':'text/plain; charset=utf-8','Cache-Control':'no-store'}});
}
async function navigate(request) {
  // Preserve the original navigation request and browser redirect semantics.
  // Never substitute cached HTML for an online 401/403/redirect/5xx.
  try { return await fetch(request); }
  catch { return (await cached('/')) || unavailable(); }
}
async function asset(request,path) {
  // Immutable assets from this exact installed build can work offline.
  return (await cached(path)) || fetch(request);
}
self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET') return;
  const u = new URL(request.url);
  if (u.origin !== self.location.origin) return;
  if (u.pathname.startsWith('/api/') || u.pathname === '/api' || u.pathname.startsWith('/cdn-cgi/')) return;
  if (request.mode === 'navigate') {
    if (u.pathname === '/' || u.pathname === '/index.html') event.respondWith(navigate(request));
    return;
  }
  const path = urls.get(u.href);
  if (path && path !== '/') event.respondWith(asset(request,path));
});
