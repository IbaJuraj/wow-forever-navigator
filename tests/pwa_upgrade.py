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
BASE="8d96864bd3663cf04a723df9538ded516d30d5d8"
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
    for f in FILES:
        (LAB/f).write_bytes(subprocess.check_output(["git","show",BASE+":"+f],cwd=ROOT))
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        context=browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
        page=context.new_page()
        page.goto(origin+"/upgrade-lab/")
        expect(page.locator("main > .eyebrow")).to_contain_text("V1.11.1")
        page.evaluate("([key,data])=>localStorage.setItem(key,JSON.stringify(data))",[KEY,{"known":KNOWN,"race":"human","className":"shaman","level":35,"speed":"ability","trained":True}])
        page.reload()
        expect(page.locator("#overviewCount11")).to_have_text("12/35")
        page.wait_for_function("navigator.serviceWorker.controller !== null")
        expect(page.locator("#pwaStatus")).to_contain_text("Offline režim pripravený")
        page.wait_for_function("async()=>{const r=await navigator.serviceWorker.getRegistration();return r&&r.active&&!r.installing&&!r.waiting}")
        for f in FILES:
            shutil.copyfile(ROOT/f,LAB/f)
        assert b"1.11.2" in (LAB/"sw.js").read_bytes()
        page.evaluate("async()=>{const r=await navigator.serviceWorker.getRegistration();await r.update()}")
        try:
            page.wait_for_function("async()=>{const r=await navigator.serviceWorker.getRegistration();return !!r?.waiting}",timeout=20000)
            expect(page.locator("#updateApp")).to_be_visible(timeout=20000)
        except Exception:
            print("Upgrade diagnostics:",page.evaluate("async()=>{const r=await navigator.serviceWorker.getRegistration();return {active:r?.active?.state,installing:r?.installing?.state,waiting:r?.waiting?.state,controller:navigator.serviceWorker.controller?.state,caches:await caches.keys(),status:document.querySelector('#pwaStatus').textContent}}"))
            raise
        page.locator("#updateApp").click()
        expect(page.locator("main > .eyebrow")).to_contain_text("V1.11.2",timeout=20000)
        expect(page.locator("#overviewCount11")).to_have_text("12/35")
        expect(page.locator("#profileWarning12")).to_contain_text("Neplatná kombinácia")
        assert set(page.evaluate("(k)=>JSON.parse(localStorage.getItem(k)).known",KEY))==set(KNOWN)
        context.set_offline(True)
        page.reload()
        expect(page.locator("main > .eyebrow")).to_contain_text("V1.11.2")
        expect(page.locator("#overviewCount11")).to_have_text("12/35")
        browser.close()
        print("PASS real 1.11.1 to 1.11.2 service-worker update, invalid legacy profile, 12/35 preserved and offline reload")
finally:
    server.shutdown()
    server.server_close()
    shutil.rmtree(LAB,ignore_errors=True)
