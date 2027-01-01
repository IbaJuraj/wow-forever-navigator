"""Phone layout of 1.12.5: map position, tapped detail, filter reset, reminder, profile switch."""
from playwright.sync_api import sync_playwright,expect
K=["SW","IF","LA","DS","SH","BB","MH","TE","RP","SS","CC","FK"]
with sync_playwright() as pw:
    b=pw.chromium.launch();c=b.new_context(viewport={"width":393,"height":760},is_mobile=True,has_touch=True);p=c.new_page()
    errors=[];p.on("pageerror",lambda e:errors.append(str(e)))
    p.goto("http://127.0.0.1:8765/");expect(p.locator("#backupHint125")).to_be_hidden()
    p.evaluate("d=>localStorage.setItem('wowForeverRoutesV17',JSON.stringify(d))",{"known":K,"className":"shaman","race":"dwarf","level":35,"trained":True});p.reload()
    expect(p.locator("#backupHint125")).to_be_visible();p.locator("#backupNow125").tap()
    expect(p.locator("#fullBackupText120")).to_have_value(__import__("re").compile("WOW-NAVIGATOR-PROFILES"));expect(p.locator("#profileSelect11")).to_be_visible();expect(p.locator("#storageState125")).not_to_be_empty()
    p.locator('[data-view="overview"]').tap();p.locator("#backupLater125").tap();expect(p.locator("#backupHint125")).to_be_hidden();p.reload();expect(p.locator("#backupHint125")).to_be_hidden()
    p.locator('[data-view="fp"]').tap();assert p.locator(".geoPlot11").bounding_box()["y"]<400
    for point in ["LH","BB","TE"]:
        p.evaluate("scrollTo(0,0)");p.locator(f'[data-point="{point}"]').tap(force=True);p.wait_for_timeout(200)
        d=p.locator("#mapDetail11").bounding_box();assert d["y"]>=0 and d["y"]+d["height"]<=760,(point,d)
    p.locator("#mapFilters125 > summary").tap();p.locator('[data-filter12="known"]').tap();expect(p.locator(".map-marker11")).to_have_count(12)
    p.locator("#mapFilterReset125").tap();expect(p.locator(".map-marker11")).to_have_count(17)
    p.locator("#listMode11").tap();expect(p.locator("#continent11")).to_be_visible();p.locator("#continent11").select_option("kal");expect(p.locator("#knownList input")).to_have_count(18)
    # Real toolbar clearance in Safari: detail keeps 100 px free at the bottom.
    p.locator("#mapMode11").tap();p.evaluate("scrollTo(0,0)");p.locator('[data-point="NP"]').tap(force=True);p.wait_for_timeout(200)
    d=p.locator("#mapDetail11").bounding_box();assert d["y"]+d["height"]<=660,d
    # First-visit access: every undiscovered point is reachable, safe routes never cross far too hard zones.
    r=p.evaluate("""K=>{const o={flight:'known',known:new Set(K),wait:'avg',walk:true,boat:true,speed:'foot',className:'shaman',race:'dwarf',level:35,trained:true};const u=Object.values(nodes).filter(n=>n.fp&&!K.includes(n.id));return {none:u.filter(n=>!route('IF',n.id,o)).map(n=>n.id),bad:u.map(n=>route('IF',n.id,{...o,avoid:true})).filter(r=>r&&r.path.some(e=>e.min&&e.min>=40)).length,np:route('IF','NP',{...o,avoid:true})?.path.at(-1).b,nk:route('IF','NK',{...o,avoid:true})}}""",K)
    assert r["none"]==[] and r["bad"]==0 and r["np"]=="NP" and r["nk"] is None,r
    p.locator('[data-view="overview"]').tap();rows=p.locator("#nextRows130 [data-next130]")
    ids=rows.evaluate_all("e=>e.map(x=>x.dataset.next130)");assert len(ids)==4 and "NP" in ids and ids[-1]=="SD",ids
    p.locator("#here130").select_option("TH");p.reload();expect(p.locator("#here130")).to_have_value("TH")
    p.locator('[data-next130="NP"] button').tap();expect(p.locator("#to")).to_have_value("Nijel's Point · Desolace");expect(p.locator("#from")).to_have_value("Theramore · Dustwallow Marsh")
    expect(p.locator("#nav11 button")).to_have_count(3);expect(p.locator("#routeResult11")).to_be_visible()
    p.locator("#planner140 > summary").tap();p.locator("#useAbility130").tap();expect(p.locator("#speed")).to_have_value("ability");expect(p.locator("#useAbility130")).to_have_count(0)
    p.locator('[data-view="fp"]').tap();p.locator('[data-map-continent123="ek"]').tap();p.locator('[data-point="NK"]').tap(force=True);p.locator("#mapTo11").tap()
    expect(p.locator("#result .warn")).to_contain_text("výrazne nad tebou");expect(p.locator("#result .danger130").first).to_contain_text("55")
    p.locator('[data-view="settings"]').tap();p.locator("#fullBackup120 > summary").tap();p.locator("#makeFullBackup120").tap();expect(p.locator("#fullBackupStatus120")).to_have_text("Záloha pripravená.")
    # Simple screens: no visible control repeats another one, and names match the checked game names.
    for view in ["overview","fp","settings"]:
        p.locator(f'[data-view="{view}"]').tap()
        labels=p.evaluate("[...document.querySelectorAll('main button,main summary')].filter(e=>e.offsetParent&&!e.classList.contains('map-marker11')&&!['Trasa','×'].includes(e.textContent.trim())).map(e=>e.textContent.trim())")
        assert len(labels)==len(set(labels)),(view,labels)
    names=p.evaluate("Object.fromEntries(Object.values(nodes).map(n=>[n.id,n.name+'|'+n.zone]))")
    assert names["CD"]=="City of Dalaran|Alterac Mountains" and names["DE"]=="The Deadmines|Westfall" and names["SW"]=="Stormwind|Elwynn Forest" and names["SWH"]=="Stormwind Harbor|Elwynn Forest"
    assert not any("(" in v for v in names.values()),names
    p.locator('[data-view="fp"]').tap();p.evaluate("scrollTo(0,0)");p.evaluate("document.getElementById('planner140').open=true");p.locator("input[name=mode][value=dungeon]").check(force=True);p.locator("#to").fill("RFK");expect(p.locator("#toSuggestions button").first).to_contain_text("Razorfen Kraul");p.keyboard.press("Escape")
    # One location everywhere, arrival in one tap, level +1, quiet status, dungeon plan from the overview.
    p.locator("input[name=mode][value=travel]").check(force=True);p.locator("#cancelRoute140").tap()
    p.locator('[data-map-continent123="kal"]').tap();p.locator('[data-point="AU"]').tap(force=True);p.locator("#mapTo11").tap()
    expect(p.locator("#from")).to_have_value("Theramore · Dustwallow Marsh");p.locator("#arrived140").tap()
    state=lambda:p.evaluate("JSON.parse(localStorage.getItem('wowForeverRoutesV17'))")
    assert "AU" in state()["known"] and state()["here"]=="AU";expect(p.locator("#routeResult11")).to_be_hidden();expect(p.locator("#mapHere140")).to_have_text("✓ Si tu");expect(p.locator('[data-point="AU"]')).to_have_class(__import__("re").compile("is-here140"))
    p.locator('[data-point="RA"]').tap(force=True);expect(p.locator("#mapHere140")).to_have_text("Som tu, objavené");p.locator("#mapHere140").tap();assert "RA" in state()["known"] and state()["here"]=="RA"
    p.locator('[data-view="overview"]').tap();expect(p.locator("#here130")).to_have_value("RA");expect(p.locator("#zones140 h3")).to_have_text("Oblasti pre level 35")
    p.locator("#levelUp140").tap();expect(p.locator("#zones140 h3")).to_have_text("Oblasti pre level 36");assert state()["level"]==36
    fit=p.locator("#zonesFit140 [data-zone140]").evaluate_all("e=>e.map(x=>x.dataset.zone140)");assert "Dustwallow Marsh" in fit and "Ashenvale" not in fit,fit
    p.reload();expect(p.locator("#overviewCharacter11")).to_contain_text("36")
    assert p.locator("#pwaStatus").bounding_box()["height"]<=1
    p.locator('#zonesFit140 [data-zone140="Dustwallow Marsh"]').tap();expect(p.locator("#mapTitle11")).to_contain_text("Theramore")
    expect(p.locator('[data-point="TH"] .geoLabel11 small')).to_have_text("36–43")
    for key in ["ek","kal"]:
        p.locator(f'[data-map-continent123="{key}"]').tap();g=p.locator(".geoPlot11").bounding_box();assert abs(g["width"]/g["height"]-.75)<.02,g
    p.locator('[data-view="overview"]').tap();p.locator("#dungeonCatalog122 > summary").tap();p.locator("#dungeonCatalogRows122 button").first.tap();expect(p.locator("#routeResult11")).to_be_visible();expect(p.locator("#arrived140")).to_be_hidden()
    # Zone names: every zone is labelled near its place, tap opens its point, the choice survives a reload.
    p.locator('[data-view="fp"]').tap();p.locator("#cancelRoute140").tap();p.locator('[data-names131="zones"]').tap()
    for key,count in [("ek",23),("kal",20)]:
        p.locator(f'[data-map-continent123="{key}"]').tap();expect(p.locator(".zoneMark131 .placed11")).to_have_count(count)
        far=p.evaluate("""()=>[...document.querySelectorAll('.zoneMark131')].map(m=>{const a=m.getBoundingClientRect(),b=m.querySelector('.geoLabel11').getBoundingClientRect();return [m.dataset.zone131,Math.hypot(a.x+a.width/2-b.x-b.width/2,a.y+a.height/2-b.y-b.height/2)]}).filter(x=>x[1]>45)""");assert not far,(key,far)
    p.locator('[data-zone131="Desolace"] .geoLabel11').tap();expect(p.locator("#mapTitle11")).to_contain_text("Nijel's Point")
    p.reload();p.locator('[data-view="fp"]').tap();expect(p.locator('[data-names131="zones"]')).to_have_attribute("aria-pressed","true")
    p.locator('[data-names131="points"]').tap();expect(p.locator(".zoneMark131")).to_have_count(0)
    assert not errors,errors
    print("PASS compact map, visible detail, filter reset, backup reminder, profile switch in settings");b.close()
