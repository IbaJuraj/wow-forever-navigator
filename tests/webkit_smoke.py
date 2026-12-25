"""WebKit smoke test (Linux engine, not physical iOS)."""
from playwright.sync_api import sync_playwright,expect
with sync_playwright() as pw:
    browser=pw.webkit.launch()
    context=browser.new_context(viewport={"width":430,"height":932},has_touch=True,is_mobile=True)
    page=context.new_page()
    page.on("console",lambda msg:print(msg.text,flush=True) if msg.text.startswith("Navigator update check:") else None)
    page.goto("http://127.0.0.1:8765/")
    expect(page.locator("body")).to_have_class("js-ready")
    page.evaluate("()=>localStorage.setItem('wowForeverRoutesV17',JSON.stringify({race:'human',className:'shaman',level:35,trained:true,known:['SW','IF']}))")
    page.reload()
    expect(page.locator("#profileWarning12")).to_contain_text("Neplatná kombinácia")
    expect(page.locator("#overviewCount11")).to_have_text("2/35")
    page.locator("#editCharacter11").click()
    expect(page.locator("#characterSave12")).to_be_disabled()
    page.locator("#race").select_option("dwarf")
    page.locator("#characterName12").fill("WebKit")
    page.locator("#characterSave12").click()
    expect(page.locator("#overviewCharacter11")).to_contain_text("WebKit")
    expect(page.locator("#overviewCount11")).to_have_text("2/35")
    try:
        expect(page.locator("#pwaStatus")).to_contain_text("Offline režim pripravený",timeout=25000)
    except Exception:
        print("WebKit readiness diagnostics",page.evaluate("""async()=>{const r=await navigator.serviceWorker.getRegistration();return {controller:navigator.serviceWorker.controller?.state,active:r?.active?.state,installing:r?.installing?.state,keys:await caches.keys(),url:location.href,version:document.querySelector("main > .eyebrow")?.textContent,status:document.querySelector("#pwaStatus")?.textContent}}"""),flush=True)
        raise
    header=lambda:page.evaluate("()=>[...document.querySelectorAll('main > .eyebrow,main > h1,#pwaStatus,#nav11')].map(e=>[e.getBoundingClientRect().top+scrollY,e.getBoundingClientRect().height,getComputedStyle(e).fontSize])")
    original_header=header()
    for view in ["fp","route","settings","overview"]:
        page.locator('[data-view="'+view+'"]').click()
        assert header()==original_header,(view,header(),original_header)
    expect(page.locator("#levelGuideHint121")).to_contain_text("Level 35")
    assert set(page.locator("#levelZonesRows121 [data-guide-point]").evaluate_all("(es)=>es.map(e=>e.dataset.guidePoint)"))=={"RP","BB","NP"}
    assert set(page.locator("#levelDungeonRows121 [data-guide-point]").evaluate_all("(es)=>es.map(e=>e.dataset.guidePoint)"))=={"RF","GN"}
    page.locator("#levelMap121").click()
    expect(page.locator(".map-marker11")).to_have_count(2)
    page.locator('[data-map-continent123="kal"]').click()
    expect(page.locator(".map-marker11")).to_have_count(1)
    expect(page.locator("#mapFilterLabel125")).to_contain_text("neobjavené")
    page.locator("#mapFilterReset125").click()
    expect(page.locator("#mapFilterReset125")).to_be_hidden()
    page.locator("#mapFilters125 > summary").click()
    page.locator('[data-map-continent123="ek"]').click()
    page.locator('[data-view="route"]').click()
    assert page.locator("#speed option[value=mount60]").evaluate("e=>e.disabled")
    page.locator('[data-view="fp"]').click()
    expect(page.locator(".map-marker11")).to_have_count(17)
    expect(page.locator(".mapLand11 .land124")).to_have_count(1)
    page.locator('[data-map-continent123="kal"]').click()
    expect(page.locator(".map-marker11")).to_have_count(18)
    expect(page.locator(".mapLand11 .land124")).to_have_count(1)
    for id,name in {"SE":"Summit of Eternity","TF":"Tainted Foothills","FE":"Feathermoon Stronghold","TL":"Thalanaar"}.items():
        expect(page.locator(f'[data-point="{id}"] .geoLabel11')).to_have_text(name)
    page.locator('[data-map-continent123="ek"]').click()
    assert page.locator("#mapScroll11").evaluate("e=>e.scrollHeight<=e.clientHeight+1")
    page.locator('[data-filter12="known"]').click()
    expect(page.locator(".map-marker11")).to_have_count(2)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
    page.locator('[data-view="settings"]').click()
    expect(page.locator("#checkUpdate15")).to_be_visible()
    page.locator("#checkUpdate15").click()
    try:
        expect(page.locator("#updateStatus15")).to_contain_text("Máš aktuálnu verziu 1.12.5",timeout=25000)
    except Exception:
        print("WebKit manual update diagnostics",page.evaluate("""async()=>{const r=await navigator.serviceWorker.getRegistration();return {online:navigator.onLine,controller:navigator.serviceWorker.controller?.state,active:r?.active?.state,installing:r?.installing?.state,waiting:r?.waiting?.state,keys:await caches.keys()}}"""),flush=True)
        raise
    browser.close()
    print("PASS Linux WebKit character correction, profile preservation, mount gate and map")
