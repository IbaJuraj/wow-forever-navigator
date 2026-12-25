const VERSION='1.13.0';
const RECOVERY_BRIDGE=true; // Activate immediately; open pages then switch themselves once.
const PREFIX='wow-navigator:'+self.registration.scope+':';
const CACHE=PREFIX+'r3:'+VERSION;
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
// Pages up to 1.12.4 cannot finish an update themselves. Move those open tabs once, after activation.
// Newer pages do it on their own (finishUpdate125), so this bridge is skipped for them.
const needsBridge=key=>{const m=/(\d+)\.(\d+)\.(\d+)$/.exec(key);return !!m&&(+m[1]-1||+m[2]-12||+m[3]-5)<0};
async function bridgeOldPages(){
 for(let i=0;i<40&&self.registration.active?.state!=='activated';i++)await new Promise(r=>setTimeout(r,50));
 await new Promise(r=>setTimeout(r,300));
 for(const client of await self.clients.matchAll({type:'window'})){const u=new URL(client.url);u.searchParams.set('v',VERSION);try{await client.navigate(u.href)}catch{}}
}
self.addEventListener('activate',event=>event.waitUntil((async()=>{await self.clients.claim();let bridge=false;for(const key of await caches.keys())if(key.startsWith(PREFIX)&&key!==CACHE){bridge=bridge||needsBridge(key);await caches.delete(key)}if(bridge)bridgeOldPages();})()));
self.addEventListener('message',event=>{
 if(event.data?.type==='CLAIM_IF_READY'){event.waitUntil((async()=>{let claimed=false;try{if(await complete()){await self.clients.claim();claimed=true}}catch{}event.ports[0]?.postMessage({claimed});})());return;}
 if(event.data?.type==='ACTIVATE'){event.waitUntil(self.skipWaiting());return;}
 if(event.data?.type==='NAVIGATOR_STATUS'&&event.ports[0])event.waitUntil((async()=>{let ready=false;try{ready=await complete()}catch{}event.ports[0].postMessage({version:VERSION,ready,scope:self.registration.scope,revision:'R3',lastNavigation});})());
});
// Safari rejects a redirected Response returned to a navigation request.
// Only rebuild a verified version-matched document; do not launder a login/error redirect.
async function navigationShell(response){
 if(!response.redirected)return response;
 const headers=new Headers(response.headers);
 for(const name of ['Content-Encoding','Content-Length','Transfer-Encoding','Location','Content-Range'])headers.delete(name);
 headers.set('Content-Type','text/html; charset=utf-8');
 headers.set('Cache-Control','no-store');
 return new Response(await response.arrayBuffer(),{status:200,headers});
}
async function navigation(request){
 const cache=await caches.open(CACHE);
 // Always prefer this worker's complete, verified shell. Do not mix future HTML with the current worker.
 const local=await cache.match(home);if(local&&await validShell(local)){lastNavigation={url:request.url,source:'verified-cache'};return navigationShell(local);}
 try{const response=await fetch(new Request(request,{cache:'reload'}));if(await validShell(response)){lastNavigation={url:request.url,source:'verified-network'};return navigationShell(response);}}catch{}
 return new Response('WoW Navigator: offline shell unavailable. Reconnect and reload.',{status:503,headers:{'Content-Type':'text/plain; charset=utf-8'}});
}
self.addEventListener('fetch',event=>{const r=event.request,u=new URL(r.url),scope=new URL(self.registration.scope);if(r.method!=='GET'||u.origin!==scope.origin||!u.pathname.startsWith(scope.pathname))return;
 if(r.mode==='navigate'&&(u.pathname===scope.pathname||u.pathname===new URL(home).pathname)){event.respondWith(navigation(r));return;}
 if(!urls.includes(u.href))return;
 event.respondWith((async()=>{const c=await caches.open(CACHE);return (await c.match(r))||fetch(r)})());
});
