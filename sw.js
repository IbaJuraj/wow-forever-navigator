const VERSION='1.11.5';
const RECOVERY_BRIDGE=true; // One-time recovery; future releases set false.
const PREFIX='wow-navigator:'+self.registration.scope+':';
const CACHE=PREFIX+'r8:'+VERSION;
// New controller identity can become observable before navigation plumbing
// settles in the browser. Do not advertise a ready shell during that window.
const CONTROL_SETTLE_MS=1200;
let controlReadyAfter=Date.now()+CONTROL_SETTLE_MS;
const FILES=['./','./index.html','./manifest.webmanifest','./icon-180.png','./icon-192.png','./icon-512.png'];
const home=new URL('./index.html',self.registration.scope).href;
const urls=FILES.map(f=>new URL(f,self.registration.scope).href);
const validShell=async response=>!!(response&&response.ok&&(await response.clone().text()).includes('<meta name="navigator-version" content="'+VERSION+'">'));
async function complete(){const cache=await caches.open(CACHE);for(const url of urls)if(!(await cache.match(url)))return false;return (await validShell(await cache.match(home)))&&(await validShell(await cache.match(self.registration.scope)));}
self.addEventListener('install',event=>event.waitUntil((async()=>{
 const cache=await caches.open(CACHE);
 try{await cache.addAll(urls.map(url=>new Request(url,{cache:'reload'})));if(!(await complete()))throw new Error('Incomplete or mismatched shell');}
 catch(e){await caches.delete(CACHE);throw e;}
 if(RECOVERY_BRIDGE)await self.skipWaiting();
})()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{
 // Finish the cache transition before publishing control to existing tabs.
 // A historical worker falling back to the origin sees the new release.
 if(!(await complete()))throw new Error('Candidate shell incomplete at activation');
 for(const key of await caches.keys())if(key.startsWith(PREFIX)&&key!==CACHE)await caches.delete(key);
 if(self.registration.navigationPreload)await self.registration.navigationPreload.disable().catch(()=>{});
 await self.clients.claim();
 controlReadyAfter=Date.now()+CONTROL_SETTLE_MS;
})()));
self.addEventListener('message',event=>{
 if(event.data?.type==='ACTIVATE'){event.waitUntil(self.skipWaiting());return;}
 if(event.data?.type==='NAVIGATOR_STATUS'&&event.ports[0])event.waitUntil((async()=>{let ready=false;try{ready=Date.now()>=controlReadyAfter&&self.registration.active?.state==='activated'&&await complete()}catch{}event.ports[0].postMessage({version:VERSION,ready,scope:self.registration.scope});})());
});
async function shellResponse(response,source){
 if(!(await validShell(response)))return null;
 // A cached Response retains its original URL and browser cache metadata.
 // Construct a fresh navigation response tied to this worker and prevent
 // reuse of the document in the browser HTTP cache on a subsequent reload.
 const headers=new Headers(response.headers);
 headers.delete('content-encoding');headers.delete('content-length');headers.delete('etag');headers.delete('last-modified');
 headers.set('Content-Type','text/html; charset=utf-8');
 headers.set('Cache-Control','no-store, max-age=0, must-revalidate');
 headers.set('X-Navigator-Shell',VERSION+' '+source);
 return new Response(await response.arrayBuffer(),{status:200,headers});
}
async function navigation(request){
 const cache=await caches.open(CACHE);
 // Always prefer this worker's complete, verified shell. Do not mix future HTML with the current worker.
 const local=await shellResponse(await cache.match(home),'cache');if(local)return local;
 try{const online=await shellResponse(await fetch(new Request(request,{cache:'no-store'})),'network');if(online)return online;}catch{}
 return new Response('WoW Navigator: offline shell unavailable. Reconnect and reload.',{status:503,headers:{'Content-Type':'text/plain; charset=utf-8'}});
}
self.addEventListener('fetch',event=>{const r=event.request,u=new URL(r.url),scope=new URL(self.registration.scope);if(r.method!=='GET'||u.origin!==scope.origin||!u.pathname.startsWith(scope.pathname))return;
 if(r.mode==='navigate'&&(u.pathname===scope.pathname||u.pathname===new URL(home).pathname)){event.respondWith(navigation(r));return;}
 if(!urls.includes(u.href))return;
 event.respondWith((async()=>{const c=await caches.open(CACHE);return (await c.match(r))||fetch(r)})());
});
