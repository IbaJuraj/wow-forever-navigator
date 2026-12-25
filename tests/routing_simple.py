"""Fewest-transfer routing: exhaustive layered check against an independent brute force."""
from playwright.sync_api import sync_playwright
JS="""()=>{
const K=['SW','IF','LA','DS','SH','BB','MH','TE','RP','SS','CC','FK'],V=new Set(['Let','Loď','Metro','Skycutter']);
const base={wait:'avg',walk:true,boat:true,speed:'ability',className:'shaman',race:'dwarf',level:35,trained:true,routePref:'simple'};
const out={n:0,bad:[],improved:0};
for(const o of [{...base,flight:'known',known:new Set(K)},{...base,flight:'all',known:new Set()},{...base,flight:'none',known:new Set(),speed:'foot'}]){
 const s=safeMovement12(o),ids=Object.keys(nodes),ok=e=>e.kind==='Let'?o.flight==='all'||o.flight==='known'&&o.known.has(e.a)&&o.known.has(e.b):true;
 const cost=e=>(e.kind==='Pešo'?footMinutes(e.ride,s):e.ride)+e.period*.5;
 for(const a of ids){
  // Bellman-Ford by number of vehicles, independent of the app's search.
  const L=[];for(let v=0;v<=12;v++){const d={};if(v===0)d[a]=0;for(let ch=true,g=0;ch&&g<80;g++){ch=false;for(const e of edges){if(!ok(e)||dungeonIds.has(e.a)&&e.a!==a)continue;const src=V.has(e.kind)?(v?L[v-1][e.a]:undefined):d[e.a];if(src===undefined)continue;const t=src+cost(e);if(t<(d[e.b]??Infinity)-1e-9){d[e.b]=t;ch=true}}}L.push(d)}
  for(const b of ids){if(a===b)continue;const fast=route(a,b,o);if(!fast)continue;out.n++;
   const limit=simpleLimit125(fast.time)+1e-8;let want=null;for(let v=0;v<=12;v++)if(L[v][b]<=limit){const tr=Math.max(0,v-1);if(want===null||tr<want[0]||tr===want[0]&&L[v][b]<want[1])want=[tr,L[v][b]]}
   const got=selectRoute120(withSimple125(choices(a,b,o),a,b,o),o),tr=transfers125(got),sum=got.path.reduce((x,e)=>x+e.total,0);
   const joined=got.path[0].a===a&&got.path.at(-1).b===b&&got.path.every((e,i)=>!i||got.path[i-1].b===e.a);
   if(tr<transfers125(fast))out.improved++;
   if(!joined||tr!==want[0]||got.time>want[1]+1e-6||Math.abs(sum-got.time)>1e-6)out.bad.push([a,b,o.flight,tr,got.time,want])}}}
return out}"""
with sync_playwright() as pw:
    b=pw.chromium.launch();p=b.new_page();p.goto("http://127.0.0.1:8765/")
    r=p.evaluate(JS);assert not r["bad"],(len(r["bad"]),r["bad"][:5])
    ex=p.evaluate("()=>dungeonIds.has('EX')&&route('IF','EX',{flight:'none',known:new Set(),wait:'avg',walk:true,boat:true,speed:'foot'})?.path.at(-1).b")
    assert ex=="EX"
    print("PASS fewest transfers:",r["n"],"pairs,",r["improved"],"improved over fastest; Excavation Site routed");b.close()
