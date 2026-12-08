"""Headless Chromium acceptance against the static public site."""
import json
import os
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

root=Path(sys.argv[1]).resolve()
class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        from urllib.parse import urlsplit
        path=urlsplit(path).path
        if path.startswith("/VascuQuest/"):
            return super().translate_path(path[len("/VascuQuest"):])
        return str(root / "__not_found__")
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/VascuQuest/"
registry=json.loads((root/"research-library.json").read_text())
shots=Path(os.environ.get("VQ_SCREENSHOTS","/tmp/vq-screenshots"))
shots.mkdir(parents=True,exist_ok=True)
axe_path=Path(os.environ["VQ_AXE_PATH"])
a11y=[]
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width,height in [(1440,900),(390,844),(320,720)]:
        page=browser.new_page(viewport={"width":width,"height":height},reduced_motion="reduce")
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.route("https://**/*",lambda route:route.abort())
        for slug in [""]+[x["slug"]+"/" for x in registry["pages"]]:
            response=page.goto(base+slug,wait_until="load")
            assert response and response.ok,slug
            expect(page.locator("h1")).to_have_count(1)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),(width,slug)
            assert page.evaluate("Array.from(document.querySelectorAll('img')).every(i=>i.complete && i.naturalWidth>0)"),slug
            if not slug:
                expect(page.locator("#rc-status")).to_have_text("DATASET READY")
                expect(page.locator("#rc-pressure")).to_contain_text("240.6")
                page.screenshot(path=str(shots/f"home-{width}.png"),full_page=True)
                if width<=390:
                    page.locator("[data-menu-toggle]").click()
                    expect(page.locator("[data-mobile-nav]")).to_be_visible()
                    page.keyboard.press("Escape")
                    expect(page.locator("[data-mobile-nav]")).to_be_hidden()
                    expect(page.locator("[data-menu-toggle]")).to_be_focused()
                page.locator('[data-site="abdominal_aorta_iv"]').click()
                expect(page.locator("#rc-pressure")).to_contain_text("313.0")
                page.locator('[data-channel="traction"]').click()
                page.locator("#rc-spectrum-data summary").click()
                expect(page.locator("#rc-frequency-body tr")).to_have_count(21)
                expect(page.locator("#rc-frequency-caption")).to_contain_text("traction")
                cell=page.locator('[data-matrix-key="left_common_carotid:healthy"]')
                cell.focus()
                page.keyboard.press("Enter")
                expect(cell).to_be_focused()
                expect(page.locator("#rc-pressure")).to_contain_text("240.6")
            elif slug=="cardioacoustics/":
                expect(page.locator(".research-data tbody tr")).to_have_count(5)
                page.screenshot(path=str(shots/f"cardio-{width}.png"),full_page=True)
            page.add_script_tag(path=str(axe_path))
            result=page.evaluate("""async () => await axe.run(document, {runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}})""")
            a11y.append({"page":slug or "/", "width":width,"violations":result["violations"],"incomplete":result["incomplete"]})
            assert not errors,(slug,errors)
        page.close()
    (shots/"accessibility.json").write_text(json.dumps(a11y,indent=2))
    # Gate all automatically detected WCAG violations, not manual-review items.
    failures=[(r["page"],r["width"],[(v["id"],len(v["nodes"])) for v in r["violations"]]) for r in a11y if r["violations"]]
    print("Accessibility findings:",failures,flush=True)
    page=browser.new_page(reduced_motion="no-preference")
    page.route("https://**/*",lambda route:route.abort())
    page.goto(base)
    expect(page.locator("[data-motion-toggle]")).to_have_text("Stop animation")
    expect(page.locator("[data-motion-source]")).to_have_attribute("src","assets/stroke-intervention.svg")
    page.locator("[data-motion-toggle]").focus()
    page.keyboard.press("Enter")
    expect(page.locator("[data-motion-toggle]")).to_have_text("Play animation")
    expect(page.locator("[data-motion-source]")).to_have_attribute("src","assets/stroke-intervention-still.svg")
    page.keyboard.press("Enter")
    expect(page.locator("[data-motion-toggle]")).to_have_text("Stop animation")
    page.emulate_media(reduced_motion="reduce")
    expect(page.locator("[data-motion-source]")).to_have_attribute("src","assets/stroke-intervention-still.svg")
    page.close()
    for malformed in (False,True):
        page=browser.new_page(reduced_motion="reduce")
        page.route("https://**/*",lambda route:route.abort())
        pattern="**/assets/cardioacoustics-dashboard.json"
        if malformed:
            page.route(pattern,lambda route:route.fulfill(status=200,content_type="application/json",body='{"subjects":102}'))
        else:
            page.route(pattern,lambda route:route.fulfill(status=503,body="Unavailable"))
        page.goto(base)
        expect(page.locator("#rc-status")).to_have_text("DATASET UNAVAILABLE")
        expect(page.locator("#rc-pressure")).to_contain_text("—")
        expect(page.locator('[data-site="left_common_carotid"]')).to_be_disabled()
        expect(page.locator("#rc-fallback")).to_be_visible()
        expect(page.locator("#rc-spectrum-data")).to_be_hidden()
        page.close()
    page=browser.new_page(java_script_enabled=False,viewport={"width":390,"height":844})
    page.route("https://**/*",lambda route:route.abort())
    page.goto(base)
    expect(page.locator("#rc-pressure")).to_contain_text("—")
    expect(page.locator("#rc-fallback")).to_be_visible()
    page.locator("#rc-fallback a").click()
    expect(page.locator(".research-data tbody tr")).to_have_count(5)
    page.close()
    browser.close()
server.shutdown()
assert not failures, failures
print("PASS: 42 page/viewport checks, keyboard interactions, archive failure/malformed responses, no-JavaScript fallback")
