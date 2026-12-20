"""Injected startup failure: rescue UI must preserve both raw profiles."""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[1]
engine=sys.argv[1]
key="wowForeverRoutesV17"
original=json.dumps({"known":["SW","IF"],"characterName":"Recovery test","race":"dwarf","className":"shaman","level":35})
second=json.dumps({"known":["BB"],"characterName":"Second"})
html=(ROOT/"index.html").read_text()
needle="updateCharacter12();fpList();resetFields();calculate();document.body.classList.add('js-ready');bootComplete125=true;"
assert html.count(needle)==1
broken=html.replace(needle,"updateCharacter12();fpList();resetFields();calculate();throw new Error('injected boot failure');document.body.classList.add('js-ready');bootComplete125=true;")
with sync_playwright() as pw:
    browser=getattr(pw,engine).launch()
    ctx=browser.new_context(service_workers="block",viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
    page=ctx.new_page()
    page.add_init_script("if(location.origin==='http://127.0.0.1:8765'){localStorage.setItem("+json.dumps(key)+","+json.dumps(original)+");localStorage.setItem("+json.dumps(key+":second")+","+json.dumps(second)+");}")
    page.route("http://127.0.0.1:8765/",lambda route:route.fulfill(status=200,content_type="text/html; charset=utf-8",body=broken))
    page.goto("http://127.0.0.1:8765/")
    expect(page.locator("#rescue125")).to_be_visible()
    page.locator("#rescueBackup125").click()
    exported=json.loads(page.locator("#rescueText125").input_value())
    assert exported["data"][key]==original
    assert exported["data"][key+":second"]==second
    assert page.evaluate("(k)=>localStorage.getItem(k)",key)==original
    assert page.evaluate("(k)=>localStorage.getItem(k)",key+":second")==second
    assert not page.locator("#pwaStatus").evaluate("e=>e.classList.contains('ready')")
    ctx.close()
    browser.close()
    print("PASS "+engine+" startup failure read-only rescue backup; both raw profiles unchanged")
