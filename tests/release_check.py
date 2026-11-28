"""Read-only local static and Chromium regression suite; no deployment side effects."""
import json
import os
import re
import threading
from pathlib import Path
from html.parser import HTMLParser
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
OUT = ROOT / "qa-output"
OUT.mkdir(exist_ok=True)
html = (ROOT / "index.html").read_text()
headers = (ROOT / "_headers").read_text()
robots = (ROOT / "robots.txt").read_text()
production = "staging.goreallybig.com" not in html
class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.refs = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            assert a["id"] not in self.ids, f"Duplicate id: {a['id']}"
            self.ids.add(a["id"])
        for attr in ("src", "href"):
            if a.get(attr):
                self.refs.append((tag, a[attr]))
        if tag == "img":
            assert a.get("alt") is not None and a.get("width") and a.get("height"), f"Image metadata: {a}"
        if tag == "a" and a.get("target") == "_blank":
            assert {"noopener", "noreferrer"} <= set(a.get("rel", "").split()), a
m = Markup()
m.feed(html)
for tag, ref in m.refs:
    u = urlparse(ref)
    if ref.startswith("#"):
        assert ref[1:] in m.ids, f"Broken anchor: {ref}"
    elif not u.scheme and not u.netloc:
        assert (ROOT / u.path.lstrip("/")).is_file(), f"Missing asset: {ref}"
assert html.count('href="https://websites.goreallybig.com"') == 3
assert 'rel="canonical" href="https://goreallybig.com/"' in html
if production:
    assert not re.search(r"jobpuntertest\.goreallybig|uudatest\.goreallybig|data-cf-beacon", html)
    assert html.count('product-status">Coming soon</span>') == 4
    assert 'https://goreallybig.com/assets/grb-social-blue.png' in html
# Candidate and staging are deliberately unindexed. Once released, all three
# controls must agree; fail if any stale restriction is mixed with allow.
flags = ["noindex" in html, "noindex" in headers, "Disallow: /" in robots]
assert len(set(flags)) == 1, f"Inconsistent indexing controls: {flags}"
if not production:
    assert all(flags), "Staging must remain noindex"
elif not any(flags):
    assert (ROOT / "sitemap.xml").is_file()
    assert "https://goreallybig.com/sitemap.xml" in robots

server = ThreadingHTTPServer(("127.0.0.1", 0), SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/"
report = []
try:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width, height in [(360,800),(390,844),(768,1024),(1366,768),(1440,900)]:
            page = browser.new_page(viewport={"width":width,"height":height}, device_scale_factor=1)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(url, wait_until="load")
            page.locator(".hero-stage img").evaluate("(img) => img.decode()")
            page.screenshot(path=str(OUT / f"{width}-hero.png"), animations="disabled")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), f"Horizontal overflow at {width}"
            if width <= 720:
                menu = page.locator(".nav-menu")
                menu.click()
                assert menu.get_attribute("aria-expanded") == "true"
                page.keyboard.press("Escape")
                assert menu.get_attribute("aria-expanded") == "false"
                menu.click()
                page.locator('.nav-links a[href="#where-we-are"]').click()
                assert menu.get_attribute("aria-expanded") == "false"
            page.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')")
            bad = page.evaluate("async () => {const images=[...document.images]; await Promise.allSettled(images.map(i=>i.decode()));return images.filter(i=>!i.naturalWidth).map(i=>i.getAttribute('src'))}")
            assert not bad, f"Broken images: {bad}"
            gallery = page.locator(".jp-stage")
            if width <= 900 and gallery.evaluate("(g)=>g.scrollWidth>g.clientWidth"):
                assert gallery.get_attribute("tabindex") == "0"
                gallery.focus()
                page.keyboard.press("ArrowRight")
                page.wait_for_function("document.querySelector('.jp-stage').scrollLeft > 0")
            if width >= 961:
                shell = page.locator("#hero-scroll-shell")
                distance = shell.evaluate("(el)=>parseFloat(el.style.getPropertyValue('--hero-scroll-distance')) || 0")
                assert distance > 0, f"No hero scroll travel at {width}"
                for fraction, phase in [(0.5,"middle"),(1,"end"),(0.2,"reverse")]:
                    shell.evaluate("(el,f)=>window.scrollTo(0,el.getBoundingClientRect().top+scrollY-document.querySelector('.nav').getBoundingClientRect().height+parseFloat(el.style.getPropertyValue('--hero-scroll-distance'))*f)", fraction)
                    page.wait_for_timeout(150)
                    offset = page.locator(".hero-stage").evaluate("(el)=>parseFloat(el.style.getPropertyValue('--hero-art-offset'))")
                    assert abs(offset + distance*fraction) < 8, f"Hero offset mismatch {width}: {phase}, {offset}"
                    if phase == "end":
                        bottom_delta = page.evaluate("Math.abs(document.querySelector('.hero-stage img').getBoundingClientRect().bottom-document.querySelector('.hero-cta-row').getBoundingClientRect().bottom)")
                        assert bottom_delta < 10, f"Hero artwork/CTA alignment: {bottom_delta}"
                    page.screenshot(path=str(OUT / f"{width}-hero-{phase}.png"), animations="disabled")
                for selector in [".websites.cinematic-card", ".uuda.cinematic-card"]:
                    card = page.locator(selector)
                    travel = int(card.get_attribute("data-travel") or "0")
                    assert travel > 0, f"No gallery travel at {width}: {selector}"
                    for fraction, phase in [(0,"start"),(0.6,"middle"),(1,"end"),(0.2,"reverse")]:
                        card.evaluate("(el,f)=>window.scrollTo(0,el.getBoundingClientRect().top+scrollY-document.querySelector('.nav').getBoundingClientRect().height+Number(el.dataset.travel)*f)", fraction)
                        page.wait_for_timeout(100)
                        offset = card.evaluate("(el)=>parseFloat(el.style.getPropertyValue('--cinematic-offset'))")
                        assert abs(offset + travel*fraction) < 8, f"Gallery travel mismatch {selector}: {offset}"
                        if phase == "end":
                            last = card.locator(".cinematic-slide").last
                            bounds = last.bounding_box()
                            view = card.locator(".cinematic-viewport").bounding_box()
                            assert bounds and view and bounds["y"]+bounds["height"] <= view["y"]+view["height"]+5, f"Final slide clipped: {selector}"
                        page.screenshot(path=str(OUT / f"{width}-{selector.split('.')[1]}-{phase}.png"), animations="disabled")
                cta = page.locator(".websites .business-content a.business-link")
                cta.focus()
                assert cta.evaluate("(el)=>el.matches(':focus-visible') || getComputedStyle(el).outlineStyle !== 'none'")
                cta.hover()
                assert cta.evaluate("(el)=>el.matches(':hover')")
                page.emulate_media(reduced_motion="reduce")
                page.wait_for_timeout(100)
                assert page.locator(".websites.cinematic-card").get_attribute("data-travel") == "0"
                assert shell.evaluate("(el)=>!el.style.getPropertyValue('--hero-scroll-distance')")
                page.emulate_media(reduced_motion="no-preference")
                page.wait_for_timeout(150)
            for selector, name in [(".websites","websites"),(".jobpunter","jobpunter"),(".uuda","uuda"),(".future","mission"),(".footer","footer")]:
                page.locator(selector).scroll_into_view_if_needed()
                page.wait_for_timeout(100)
                page.screenshot(path=str(OUT / f"{width}-{name}.png"), animations="disabled")
            assert not errors, f"JavaScript errors at {width}: {errors}"
            report.append({"width":width,"height":height,"images":"pass","overflow":"pass","javascript":"pass","navigation_and_gallery":"pass"})
            print(json.dumps(report[-1]), flush=True)
            page.close()
        browser.close()
finally:
    server.shutdown()
    (OUT / "report.json").write_text(json.dumps(report,indent=2))
print("Release verification completed", flush=True)
