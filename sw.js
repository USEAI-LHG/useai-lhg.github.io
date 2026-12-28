/* 앱 설치랑 인터넷 없이 열기에 필요한 파일.
   인터넷이 되면 무조건 새 걸 먼저 가져오고, 안 될 때만 저장해 둔 걸 보여 줌.
   로그인(구글, 파이어베이스)은 절대 안 건드림 */
const C = 'useai-1', CDN = 'https://cdn.jsdelivr.net/';
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(C).then(c => c.addAll(['/', '/store/'])).catch(() => {})) });
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith('useai-') && k !== C) await caches.delete(k);
  await self.clients.claim();
})()));
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url), mine = u.origin === location.origin, cdn = r.url.startsWith(CDN);
  if (r.method !== 'GET' || r.headers.has('range') || !mine && !cdn) return;
  const page = r.mode === 'navigate', key = page ? u.origin + u.pathname : r;
  e.respondWith((async () => {
    const c = await caches.open(C);
    // 글씨체랑 3D 도구는 주소에 버전이 있어서 안 바뀜. 있으면 바로 씀
    if (cdn) { const h = await c.match(r); if (h) return h }
    try {
      const f = await fetch(r);
      if (f.status === 200 || f.type === 'opaque') e.waitUntil(c.put(key, f.clone()).catch(() => {}));
      return f;
    } catch (x) {
      const h = await c.match(key, { ignoreSearch: mine }) || page && await c.match('/');
      if (h) return h;
      throw x;
    }
  })());
});
