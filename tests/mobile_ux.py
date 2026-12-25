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
    assert not errors,errors
    print("PASS compact map, visible detail, filter reset, backup reminder, profile switch in settings");b.close()
