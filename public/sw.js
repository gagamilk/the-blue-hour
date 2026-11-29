/* The Blue Hour V5.1 — network-first offline reader. No personal data is cached by this worker. */
'use strict';
const SCOPE = new URL(self.registration.scope);
const PREFIX = 'bh-offline:' + SCOPE.pathname + ':';
const CACHE = PREFIX + 'v5.1.0-art6.0-motion6.1-knowledge7.0';
const FILES = [
  "knowledge.js",
  "knowledge.css",
  "motion.js",
  "motion.css",
  "art-direction.js",
  "art-direction.css",
  "./",
  "index.html",
  "style.css",
  "app.js",
  "editions.js",
  "workspace.css",
  "workspace.js",
  "mobile-app.css",
  "mobile-app.js",
  "push-config.js",
  "push.js",
  "manifest.webmanifest",
  "assets/atlas.svg",
  "assets/botanical.svg",
  "assets/comic.svg",
  "assets/favicon.svg",
  "assets/field-cold.svg",
  "assets/field-context.svg",
  "assets/moon.svg",
  "assets/pigment.svg",
  "assets/portal.svg",
  "assets/sound.svg",
  "assets/stairs.svg",
  "assets/texture.svg",
  "assets/thought.svg",
  "assets/app-icon-180.png",
  "assets/app-icon-192.png",
  "assets/app-icon-512.png",
  "assets/app-icon-maskable.png"
];
const KEYS = new Set(FILES.map(path => new URL(path,SCOPE).href));
self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    await cache.addAll(FILES.map(path => new Request(new URL(path,SCOPE),{cache:'reload'})));
    await self.skipWaiting();
  })());
});
self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) if (key.startsWith(PREFIX) && key !== CACHE) await caches.delete(key);
    await self.clients.claim();
  })());
});
async function notifyOffline() {
  for(const client of await self.clients.matchAll({type:'window',includeUncontrolled:true})) {
    if(client.url.startsWith(SCOPE.href)) client.postMessage({type:'BH_OFFLINE_COPY'});
  }
}
self.addEventListener('fetch', event => {
  const request=event.request;
  if(request.method !== 'GET') return;
  const url=new URL(request.url); url.search=''; url.hash='';
  if(url.origin !== SCOPE.origin || !KEYS.has(url.href)) return;
  event.respondWith((async () => {
    const cache=await caches.open(CACHE);
    try {
      const response=await fetch(request,{cache:'no-cache'});
      if(!response.ok) throw new Error('HTTP '+response.status);
      if(response.type === 'basic' && new URL(response.url).origin === SCOPE.origin) {
        try { await cache.put(url.href,response.clone()); } catch (_) { /* quota errors must not block online reading */ }
      }
      return response;
    } catch(error) {
      const saved=await cache.match(url.href) || (request.mode==='navigate' ? await cache.match(new URL('./',SCOPE).href) : undefined);
      if(saved) { if(request.mode==='navigate'||url.pathname.endsWith('/editions.js')) await notifyOffline(); return saved; }
      return new Response('The Blue Hour is not available offline yet. Open it online first.',{status:503,headers:{'Content-Type':'text/plain; charset=utf-8'}});
    }
  })());
});

// Push payloads never choose an external navigation target.
self.addEventListener('push', event => {
  let data={}; try { data=event.data ? event.data.json() : {}; } catch (_) {}
  const test=data.test===true;
  const date=typeof data.date==='string' && /^\d{4}-\d{2}-\d{2}$/.test(data.date) ? data.date : '';
  event.waitUntil(self.registration.showNotification('THE BLUE HOUR', {
    body:test?'Your test notification has arrived.':'Your morning edition has arrived. A new collection of ideas awaits you.',
    icon:new URL('assets/app-icon-192.png',SCOPE).href,
    tag:test?'bh-test':'bh-edition-'+(date||'latest'),
    data:{date}, renotify:false
  }));
});
self.addEventListener('notificationclick', event => {
  event.notification.close();
  event.waitUntil((async()=>{
    const home=new URL('./',SCOPE).href;
    const windows=await self.clients.matchAll({type:'window',includeUncontrolled:true});
    for (const client of windows) {
      if(client.url.startsWith(SCOPE.href)) {
        try { if(client.navigate) await client.navigate(home); await client.focus(); return; } catch (_) {}
      }
    }
    if(self.clients.openWindow) await self.clients.openWindow(home);
  })());
});
