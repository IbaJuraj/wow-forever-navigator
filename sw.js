const VERSION='1.12.3';
const RECOVERY_BRIDGE=true; // One-time recovery; future releases set false.
const PREFIX='wow-navigator:'+self.registration.scope+':';
const CACHE=PREFIX+'r1:'+VERSION;
const FILES=['./','./index.html','./manifest.webmanifest','./icon-180.png','./icon-192.png','./icon-512.png'];
let lastNavigation=null;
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
self.addEventListener('activate',event=>event.waitUntil((async()=>{for(const key of await caches.keys())if(key.startsWith(PREFIX)&&key!==CACHE)await caches.delete(key);await self.clients.claim();})()));
self.addEventListener('message',event=>{
 if(event.data?.type==='CLAIM_IF_READY'){event.waitUntil((async()=>{if(await complete())await self.clients.claim()})());return;}
 if(event.data?.type==='ACTIVATE'){event.waitUntil(self.skipWaiting());return;}
 if(event.data?.type==='NAVIGATOR_STATUS'&&event.ports[0])event.waitUntil((async()=>{let ready=false;try{ready=await complete()}catch{}event.ports[0].postMessage({version:VERSION,ready,scope:self.registration.scope,lastNavigation});})());
});
async function navigation(request){
 const url=new URL(request.url);
 // A version-specific URL prevents reuse of the previous document after activation.
 // The URL stays in the same scope and origin; localStorage is never touched.
 if(url.searchParams.get('v')!==VERSION){
  url.searchParams.set('v',VERSION);
  lastNavigation={url:request.url,source:'redirect',target:url.href};
  return Response.redirect(url.href,302);
 }
 const cache=await caches.open(CACHE);
 const local=await cache.match(home);
 if(local&&await validShell(local)){lastNavigation={url:request.url,source:'verified-cache',version:VERSION};return local;}
 try{const response=await fetch(new Request(request,{cache:'no-store'}));if(await validShell(response)){lastNavigation={url:request.url,source:'verified-network',version:VERSION};return response;}}catch{}
 lastNavigation={url:request.url,source:'unavailable'};
 return new Response('WoW Navigator: offline shell unavailable. Reconnect and reload.',{status:503,headers:{'Content-Type':'text/plain; charset=utf-8','Cache-Control':'no-store'}});
}
self.addEventListener('fetch',event=>{const r=event.request,u=new URL(r.url),scope=new URL(self.registration.scope);if(r.method!=='GET'||u.origin!==scope.origin||!u.pathname.startsWith(scope.pathname))return;
 if(r.mode==='navigate'&&(u.pathname===scope.pathname||u.pathname===new URL(home).pathname)){event.respondWith(navigation(r));return;}
 if(!urls.includes(u.href))return;
 event.respondWith((async()=>{const c=await caches.open(CACHE);return (await c.match(r))||fetch(r)})());
});
