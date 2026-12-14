const VERSION='1.11.5';
const RECOVERY_BRIDGE=true; // One-time recovery; future releases set false.
const PREFIX='wow-navigator:'+self.registration.scope+':';
const CACHE=PREFIX+VERSION;
const FILES=['./','./index.html','./manifest.webmanifest','./icon-180.png','./icon-192.png','./icon-512.png'];
const home=new URL('./index.html',self.registration.scope).href;
self.addEventListener('install',event=>event.waitUntil((async()=>{const cache=await caches.open(CACHE);try{const response=await fetch(new Request(home,{cache:'reload'}));if(!response.ok||!(await response.clone().text()).includes('<meta name="navigator-version" content="'+VERSION+'">'))throw new Error('Shell version mismatch');await cache.addAll(FILES.slice(2).map(f=>new Request(new URL(f,self.registration.scope),{cache:'reload'})));await cache.put(home,response.clone());await cache.put(self.registration.scope,response);}catch(e){await caches.delete(CACHE);throw e;}if(RECOVERY_BRIDGE)await self.skipWaiting();})()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{for(const key of await caches.keys())if(key.startsWith(PREFIX)&&key!==CACHE)await caches.delete(key);await self.clients.claim();})()));
self.addEventListener('message',event=>{if(event.data?.type==='ACTIVATE')event.waitUntil(self.skipWaiting());});
self.addEventListener('fetch',event=>{const r=event.request,u=new URL(r.url),scope=new URL(self.registration.scope);if(r.method!=='GET'||u.origin!==scope.origin||!u.pathname.startsWith(scope.pathname))return;if(r.mode==='navigate'&&(u.pathname===scope.pathname||u.pathname===new URL(home).pathname)){event.respondWith((async()=>{const c=await caches.open(CACHE);return (await c.match(home))||fetch(r);})());return;}if(!FILES.some(f=>new URL(f,self.registration.scope).href===u.href))return;event.respondWith((async()=>{const c=await caches.open(CACHE);return (await c.match(r))||fetch(r);})());});
