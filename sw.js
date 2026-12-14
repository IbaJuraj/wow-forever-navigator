const PREFIX='wow-navigator:'+self.registration.scope+':';
const CACHE=PREFIX+'1.11.0-rc1-label1';
const FILES=['./','./index.html','./manifest.webmanifest','./icon-180.png','./icon-192.png','./icon-512.png'];
const home=new URL('./index.html',self.registration.scope).href;
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(FILES.map(f=>new Request(new URL(f,self.registration.scope),{cache:'reload'}))))));
self.addEventListener('activate',event=>event.waitUntil((async()=>{for(const key of await caches.keys())if(key.startsWith(PREFIX)&&key!==CACHE)await caches.delete(key);await self.clients.claim();})()));
self.addEventListener('message',event=>{if(event.data?.type==='ACTIVATE')event.waitUntil(self.skipWaiting());});
self.addEventListener('fetch',event=>{const r=event.request,u=new URL(r.url);if(r.method!=='GET'||!r.url.startsWith(self.registration.scope))return;
if(r.mode==='navigate'){event.respondWith((async()=>{const c=await caches.open(CACHE);return (await c.match(home))||fetch(r);})());return;}
if(!FILES.some(f=>new URL(f,self.registration.scope).href===u.href))return;
event.respondWith((async()=>{const c=await caches.open(CACHE);return (await c.match(r))||fetch(r);})());});
