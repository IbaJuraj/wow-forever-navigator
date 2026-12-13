"""Build the acceptance preview, never deploy it to the production origin."""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "rc1-preview"
OUT.mkdir(exist_ok=True)
html = (ROOT / "index.html").read_text(encoding="utf-8")
mapping = {
    "wowForeverRoutesV17:second": "wowNavigatorRC1Test:second",
    "wowForeverRoutesV17": "wowNavigatorRC1Test:original",
    "wowForeverRoutesV1": "wowNavigatorRC1Test:legacy",
    "wowNavigatorActiveProfile11": "wowNavigatorRC1Test:active",
}
for old, new in mapping.items():
    pattern = r"(?<=')" + re.escape(old) + r"(?=')"
    html, count = re.subn(pattern, new, html)
    assert count > 0, old
assert all("'" + k + "'" not in html for k in mapping)
assert "V1.11 RC1" in html
html = html.replace("V1.11 RC1", "V1.11 RC1 – TEST")
(OUT / "index.html").write_text(html, encoding="utf-8")
manifest = json.loads((ROOT / "manifest.webmanifest").read_text())
manifest["name"] = "WoW Forever Navigator RC1 TEST"
manifest["short_name"] = "WoW RC1 TEST"
(OUT / "manifest.webmanifest").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
sw = (ROOT / "sw.js").read_text()
assert "wow-navigator:" in sw
(OUT / "sw.js").write_text(sw.replace("wow-navigator:", "wow-navigator-rc1-test:"), encoding="utf-8")
for f in ["icon-180.png", "icon-192.png", "icon-512.png"]:
    shutil.copyfile(ROOT / f, OUT / f)
(OUT / "README.txt").write_text("RC1 TEST ONLY. Serve on an isolated HTTPS origin, never under a production service-worker scope. Test profiles are separate; import an exported WOWFP1 code if desired. No production deployment.\n", encoding="utf-8")
print("PASS: isolated preview keys, service-worker cache namespace, manifest and static files")
