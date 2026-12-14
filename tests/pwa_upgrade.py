"""Real prior-release-to-candidate service-worker update on isolated localhost."""
import subprocess
import shutil
import threading
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/"upgrade-lab"
FILES=["index.html","sw.js","manifest.webmanifest","icon-180.png","icon-192.png","icon-512.png"]
BASES=[("1.11.3","9d4157247fb7c1369b74ef751569a5d5b54e8a62"),("1.11.4","088155835134310fc2384470cdd7d2917e543ecc")]
KEY="wowForeverRoutesV17"
KNOWN=["SW","IF","LA","DS","SH","BB","MH","TE","RP","SS","CC","FK"]
# Avoid HTTP 304 caused by replacing files within the same timestamp second.
class FreshHandler(SimpleHTTPRequestHandler):
    def send_head(self):
        for key in ("If-Modified-Since","If-None-Match"):
            if key in self.headers:
                del self.headers[key]
        return super().send_head()
    def end_headers(self):
        self.send_header("Cache-Control","no-store")
        super().end_headers()

LAB.mkdir(exist_ok=True)
server=ThreadingHTTPServer(("127.0.0.1",0),partial(FreshHandler,directory=str(ROOT)))
thread=threading.Thread(target=server.serve_forever,daemon=True)
thread.start()
origin=f"http://127.0.0.1:{server.server_port}"
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for prior,base in BASES:
            for f in FILES:
                (LAB/f).write_bytes(subprocess.check_output(["git","show",base+":"+f],cwd=ROOT))
            (LAB/"version.json").unlink(missing_ok=True)
            context=browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
            page=context.new_page()
            page.goto(origin+"/upgrade-lab/")
            expect(page.locator("main > .eyebrow")).to_contain_text("V"+prior)
            page.evaluate("([key,data])=>{localStorage.setItem(key,JSON.stringify(data));localStorage.setItem(key+':second',JSON.stringify({known:['IF'],race:'dwarf',className:'priest',level:22}));localStorage.setItem('wowNavigatorActiveProfile11','original')}",[KEY,{"known":KNOWN,"race":"human","className":"shaman","level":35,"speed":"ability","trained":True}])
            page.reload()
            expect(page.locator("#overviewCount11")).to_have_text("12/35")
            page.wait_for_function("navigator.serviceWorker.controller !== null")
            expect(page.locator("#pwaStatus")).to_contain_text("Offline režim pripravený")
            page.wait_for_function("async()=>{const r=await navigator.serviceWorker.getRegistration();return r&&r.active&&!r.installing&&!r.waiting}")
            # Never click the old update button: reproduce the user path.
            for f in FILES+["version.json"]:
                shutil.copyfile(ROOT/f,LAB/f)
            page.evaluate("async()=>{const r=await navigator.serviceWorker.getRegistration();await r.update()}")
            page.wait_for_function("async()=>{const r=await navigator.serviceWorker.getRegistration();const keys=await caches.keys();return r&&r.active&&!r.installing&&!r.waiting&&keys.some(k=>k.endsWith('1.11.5'))&&!keys.some(k=>k.endsWith('"+prior+"'))}",timeout=25000)
            expect(page.locator("main > .eyebrow")).to_contain_text("V"+prior)
            page.reload()
            expect(page.locator("main > .eyebrow")).to_contain_text("V1.11.5")
            expect(page.locator("#overviewCount11")).to_have_text("12/35")
            expect(page.locator("#profileWarning12")).to_contain_text("Neplatná kombinácia")
            assert set(page.evaluate("(k)=>JSON.parse(localStorage.getItem(k)).known",KEY))==set(KNOWN)
            assert page.evaluate("(k)=>JSON.parse(localStorage.getItem(k+':second')).known",KEY)==["IF"]
            page.locator('[data-view="settings"]').click()
            page.locator("#checkUpdate15").click()
            expect(page.locator("#updateStatus15")).to_contain_text("Máš aktuálnu verziu 1.11.5")
            context.set_offline(True)
            page.reload()
            expect(page.locator("main > .eyebrow")).to_contain_text("V1.11.5")
            expect(page.locator("#overviewCount11")).to_have_text("12/35")
            context.close()
            print("PASS recovery from "+prior+" without clicking update; both profiles preserved; manual check and offline reload")
        browser.close()
finally:
    server.shutdown()
    server.server_close()
    shutil.rmtree(LAB,ignore_errors=True)
