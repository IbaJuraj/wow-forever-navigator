"""Real prior-release-to-candidate service-worker update on isolated localhost."""
import subprocess
import sys
import shutil
import socket
import os
import signal
import threading
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
FILES=["index.html","sw.js","manifest.webmanifest","icon-180.png","icon-192.png","icon-512.png"]
BASES=[("1.11.3","9d4157247fb7c1369b74ef751569a5d5b54e8a62"),("1.11.4","088155835134310fc2384470cdd7d2917e543ecc"),("1.12.0","26b7b9ec4bab4c923739055758c1452f03810583"),("1.12.1","b1623efc4487e395610315a28426c6661afb4ac3"),("1.12.2","3f9de075556be295ae4cdb7907d27702b004d428"),("1.12.3","050108d0066dd591842588e3803f7983f6fcb873")]
KEY="wowForeverRoutesV17"
KNOWN=["SW","IF","LA","DS","SH","BB","MH","TE","RP","SS","CC","FK"]
# Avoid HTTP 304 caused by replacing files within the same timestamp second.
class FreshHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if getattr(self.server,"unreachable",False):
            self.close_connection=True
            try:
                self.connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            self.connection.close()
            return
        # Reproduce hosts which canonicalize index.html to the directory URL.
        if getattr(self.server,"redirect_shell",False) and self.path.split("?",1)[0].endswith("/index.html"):
            self.send_response(302)
            self.send_header("Location","./")
            self.end_headers()
            return
        super().do_GET()
    def send_head(self):
        for key in ("If-Modified-Since","If-None-Match"):
            if key in self.headers:
                del self.headers[key]
        return super().send_head()
    def end_headers(self):
        self.send_header("Cache-Control","no-store")
        super().end_headers()

# Run every migration in an independent process/browser/origin. A hung
# Playwright RPC is bounded by the parent watchdog, even during teardown.
engine=sys.argv[1] if len(sys.argv)>1 else "chromium"
assert engine in ("chromium","webkit")
if len(sys.argv)==2 or len(sys.argv)==1:
    failed=[]
    for prior,_ in BASES:
        print(f"START {engine} migration from {prior}",flush=True)
        child=subprocess.Popen([sys.executable,"-u",__file__,engine,prior],cwd=ROOT,start_new_session=True)
        try:
            rc=child.wait(timeout=190)
        except subprocess.TimeoutExpired:
            print(f"FAIL {engine} {prior}: scenario watchdog exceeded 190 seconds",flush=True)
            os.killpg(child.pid,signal.SIGKILL)
            child.wait()
            rc=124
        if rc:
            failed.append((prior,rc))
        shutil.rmtree(ROOT/("upgrade-lab-"+prior),ignore_errors=True)
    if failed:
        raise SystemExit(f"Migration failures for {engine}: {failed}")
    raise SystemExit(0)

assert len(sys.argv)==3
selected=[pair for pair in BASES if pair[0]==sys.argv[2]]
assert len(selected)==1
LAB=ROOT/("upgrade-lab-"+sys.argv[2])
LAB.mkdir(exist_ok=True)
server=ThreadingHTTPServer(("127.0.0.1",0),partial(FreshHandler,directory=str(ROOT)))
thread=threading.Thread(target=server.serve_forever,daemon=True)
thread.start()
origin=f"http://127.0.0.1:{server.server_port}"
try:
    with sync_playwright() as pw:
        browser=getattr(pw,engine).launch()
        for prior,base in selected:
            for f in FILES:
                (LAB/f).write_bytes(subprocess.check_output(["git","show",base+":"+f],cwd=ROOT))
            (LAB/"version.json").unlink(missing_ok=True)
            context=browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            page=context.new_page()
            page.set_default_timeout(20000)
            page.set_default_navigation_timeout(20000)
            print(f"PHASE {engine} {prior}: load old release",flush=True)
            page.goto(origin+"/"+LAB.name+"/")
            expect(page.locator("main > .eyebrow")).to_contain_text("V"+prior)
            page.evaluate("([key,data])=>{localStorage.setItem(key,JSON.stringify(data));localStorage.setItem(key+':second',JSON.stringify({known:['IF'],race:'dwarf',className:'priest',level:22}));localStorage.setItem('wowNavigatorActiveProfile11','original')}",[KEY,{"known":KNOWN,"race":"human","className":"shaman","level":35,"speed":"ability","trained":True}])
            # Initial install can race a reload during old worker activation.
            # Establish the old installed baseline first; do not activate or
            # otherwise modify the historical worker manually.
            print(f"PHASE {engine} {prior}: wait for old worker activation",flush=True)
            page.wait_for_function("async()=>{const r=await navigator.serviceWorker.getRegistration();return r?.active?.state==='activated'&&!r.installing&&!r.waiting}",timeout=30000)
            page.wait_for_function("(v)=>caches.keys().then(keys=>keys.some(k=>k.endsWith(v)))",arg=prior,timeout=20000)
            page.reload()
            expect(page.locator("main > .eyebrow")).to_contain_text("V"+prior)
            expect(page.locator("#overviewCount11")).to_have_text("12/35")
            page.wait_for_function("async()=>{const r=await navigator.serviceWorker.getRegistration();return !!r?.active&&navigator.serviceWorker.controller===r.active&&r.active.state==='activated'&&!r.installing&&!r.waiting}",timeout=30000)
            print(f"PASS {engine} {prior}: old controlled shell and synthetic profile established",flush=True)
            # Never click the old update button: reproduce the user path.
            for f in FILES+["version.json"]:
                shutil.copyfile(ROOT/f,LAB/f)
            server.redirect_shell=True
            print(f"PHASE {engine} {prior}: request worker update",flush=True)
            page.evaluate("""async()=>{const r=await navigator.serviceWorker.getRegistration();await Promise.race([r.update(),new Promise((_,reject)=>setTimeout(()=>reject(new Error('worker update timeout')),20000))])}""")
            # A cache name and registration state alone are not proof that this tab
            # is already controlled by the new worker. Request identity from its controller.
            try:
                automatic_ok=True
                try:
                    print(f"PHASE {engine} {prior}: verify new controller",flush=True)
                    page.wait_for_function("""async()=>{const worker=navigator.serviceWorker.controller,r=await navigator.serviceWorker.getRegistration();if(!worker||r?.active!==worker||worker.state!=='activated'||r.waiting||r.installing)return false;const answer=await new Promise(resolve=>{const ch=new MessageChannel();const timer=setTimeout(()=>{ch.port1.close();resolve(null)},700);ch.port1.onmessage=e=>{clearTimeout(timer);ch.port1.close();resolve(e.data)};worker.postMessage({type:'NAVIGATOR_STATUS'},[ch.port2])});return worker===navigator.serviceWorker.controller&&answer?.version==='1.12.4'&&answer.revision==='R3'&&answer.ready===true}""",timeout=30000)
                    expect(page.locator("main > .eyebrow")).to_contain_text("V"+prior)
                    print(f"PHASE {engine} {prior}: online reload",flush=True)
                    response=page.reload()
                    print("Navigation response", response.url if response else None, response.status if response else None, response.from_service_worker if response else None,flush=True)
                    expect(page.locator("main > .eyebrow")).to_contain_text("V1.12.4",timeout=20000)
                    expect(page.locator("#pwaStatus")).to_contain_text("Offline režim pripravený",timeout=25000)
                    print(f"PASS {engine} {prior}: automatic single reload",flush=True)
                except Exception as error:
                    automatic_ok=False
                    print(f"FAIL {engine} {prior}: automatic single reload: {error}",flush=True)
                    print("Worker trace after automatic failure",page.evaluate("""async()=>await new Promise(resolve=>{const worker=navigator.serviceWorker.controller;if(!worker)return resolve(null);const ch=new MessageChannel(),timer=setTimeout(()=>resolve(null),2000);ch.port1.onmessage=e=>{clearTimeout(timer);ch.port1.close();resolve(e.data)};worker.postMessage({type:'NAVIGATOR_STATUS'},[ch.port2])})"""),flush=True)
                # Independent fallback: close only the tab; retain the exact browser context,
                # local storage, cache and service worker registration. A versioned URL is
                # what a user would open manually; no clearing or re-seeding allowed.
                print(f"PHASE {engine} {prior}: manual versioned URL in fresh tab",flush=True)
                page.close()
                page=context.new_page()
                page.set_default_timeout(20000)
                page.set_default_navigation_timeout(20000)
                response=page.goto(origin+"/"+LAB.name+"/?v=1.12.4")
                print("Manual navigation response",response.url if response else None,response.from_service_worker if response else None,flush=True)
                expect(page.locator("main > .eyebrow")).to_contain_text("V1.12.4",timeout=20000)
                expect(page.locator("#overviewCount11")).to_have_text("12/35")
                expect(page.locator("#pwaStatus")).to_contain_text("Offline režim pripravený",timeout=45000)
                assert page.evaluate("""async()=>{const r=await navigator.serviceWorker.getRegistration(),c=await caches.open('wow-navigator:'+r.scope+':r3:1.12.4'),response=await c.match(new URL('index.html',r.scope).href);return !!response?.redirected}"""), "Redirected shell fixture was not cached"
                print(f"PASS {engine} {prior}: redirected cached shell served without navigation redirect error",flush=True)
                assert page.evaluate("""async()=>await new Promise(resolve=>{const worker=navigator.serviceWorker.controller;if(!worker)return resolve(false);const ch=new MessageChannel(),timer=setTimeout(()=>resolve(false),2000);ch.port1.onmessage=e=>{clearTimeout(timer);ch.port1.close();resolve(e.data?.version==='1.12.4'&&e.data?.revision==='R3'&&e.data?.ready===true)};worker.postMessage({type:'NAVIGATOR_STATUS'},[ch.port2])})"""), "Manual recovery not controlled by exact R3 worker"
            except Exception:
                print("Worker trace",page.evaluate("""async()=>await new Promise(resolve=>{const worker=navigator.serviceWorker.controller;if(!worker)return resolve(null);const ch=new MessageChannel(),timer=setTimeout(()=>resolve(null),2000);ch.port1.onmessage=e=>{clearTimeout(timer);ch.port1.close();resolve(e.data)};worker.postMessage({type:'NAVIGATOR_STATUS'},[ch.port2])})"""),flush=True)
                print("Migration diagnostics",engine,prior,page.url,page.evaluate("""async()=>{const r=await navigator.serviceWorker.getRegistration();return {controller:navigator.serviceWorker.controller?.state,active:r?.active?.state,waiting:r?.waiting?.state,installing:r?.installing?.state,keys:await caches.keys(),version:document.querySelector('main > .eyebrow')?.textContent,status:document.querySelector('#pwaStatus')?.textContent}}"""),flush=True)
                raise
            expect(page.locator("#overviewCount11")).to_have_text("12/35")
            expect(page.locator("#profileWarning12")).to_contain_text("Neplatná kombinácia")
            assert set(page.evaluate("(k)=>JSON.parse(localStorage.getItem(k)).known",KEY))==set(KNOWN)
            assert page.evaluate("(k)=>JSON.parse(localStorage.getItem(k+':second')).known",KEY)==["IF"]
            page.locator('[data-view="settings"]').click()
            page.locator("#checkUpdate15").click()
            expect(page.locator("#updateStatus15")).to_contain_text("Máš aktuálnu verziu 1.12.4",timeout=25000)
            print(f"PHASE {engine} {prior}: origin outage",flush=True)
            # Chromium emulation was proven. WebKit 18.4 returned an internal
            # navigation error with set_offline(True); test actual origin loss
            # independently instead, without weakening offline HTML assertions.
            if engine=="chromium":
                context.set_offline(True)
            else:
                server.unreachable=True
            try:
                assert page.evaluate("""async()=>{try{await fetch('./version.json?offline-proof='+Date.now(),{cache:'no-store'});return false}catch{return true}}"""), "Origin unexpectedly reachable"
                print(f"PHASE {engine} {prior}: offline reload",flush=True)
                page.reload()
                expect(page.locator("main > .eyebrow")).to_contain_text("V1.12.4")
                expect(page.locator("#overviewCount11")).to_have_text("12/35")
                expect(page.locator("#pwaStatus")).to_contain_text("Offline režim pripravený",timeout=25000)
                assert set(page.evaluate("(k)=>JSON.parse(localStorage.getItem(k)).known",KEY))==set(KNOWN)
                assert page.evaluate("(k)=>JSON.parse(localStorage.getItem(k+':second')).known",KEY)==["IF"]
                page.locator('[data-view="settings"]').click()
                page.locator("#checkUpdate15").click()
                if engine=="chromium":
                    expect(page.locator("#updateStatus15")).to_contain_text("Bez internetu",timeout=25000)
                else:
                    # Origin is unreachable while the browser can still report
                    # navigator.onLine=true. A failed verification is truthful.
                    expect(page.locator("#updateStatus15")).to_have_text(__import__("re").compile("Bez internetu|Aktualizáciu sa nepodarilo overiť"),timeout=35000)
                print("PASS "+engine+" verified unavailable origin and offline reload",flush=True)
            finally:
                server.unreachable=False
                print(f"PHASE {engine} {prior}: context teardown",flush=True)
                context.close()
            print("PASS "+engine+" manual versioned recovery from "+prior+"; both profiles preserved; manual check and offline reload",flush=True)
            if not automatic_ok:
                if os.environ.get("NAVIGATOR_ACCEPT_MANUAL")!="1":
                    raise AssertionError("Automatic single-reload gate remains FAIL; manual recovery passed")
                print(f"::warning::KNOWN LIMITATION {engine} {prior}: automatic single reload FAIL; owner-approved manual recovery PASS",flush=True)
        browser.close()
finally:
    server.shutdown()
    server.server_close()
    shutil.rmtree(LAB,ignore_errors=True)
