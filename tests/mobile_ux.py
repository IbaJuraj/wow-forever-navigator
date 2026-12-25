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
    p.locator("#useAbility130").tap();expect(p.locator("#speed")).to_have_value("ability");expect(p.locator("#useAbility130")).to_have_count(0)
    p.locator('[data-view="fp"]').tap();p.locator('[data-map-continent123="ek"]').tap();p.locator('[data-point="NK"]').tap(force=True);p.locator("#mapTo11").tap()
    expect(p.locator("#result .warn")).to_contain_text("výrazne nad tebou");expect(p.locator("#result .danger130").first).to_contain_text("55")
    p.locator('[data-view="settings"]').tap();p.locator("#fullBackup120 > summary").tap();p.locator("#makeFullBackup120").tap();expect(p.locator("#fullBackupStatus120")).to_have_text("Záloha pripravená.")
    assert not errors,errors
    print("PASS compact map, visible detail, filter reset, backup reminder, profile switch in settings");b.close()
