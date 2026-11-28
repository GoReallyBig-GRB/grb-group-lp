"""Read-only public release smoke checks; no lead records are created."""
from urllib.request import Request, urlopen, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
from html.parser import HTMLParser
from urllib.parse import urlparse
import json
import sys

def get(url):
    with urlopen(Request(url, headers={"User-Agent":"GoReallyBig release QA"}), timeout=25) as r:
        return r.geturl(), dict(r.headers.items()), r.read().decode("utf-8", errors="replace")

def value(headers, key):
    return next((v for k,v in headers.items() if k.lower()==key.lower()), "")

preview = "--preview" in sys.argv
base = "https://grb-group-production.pages.dev" if preview else "https://goreallybig.com"
url, headers, html = get(base+"/")
assert urlparse(url).hostname == urlparse(base).hostname
assert 'rel="canonical" href="https://goreallybig.com/"' in html
assert 'id="hero-scroll-shell"' in html
assert html.count('href="https://websites.goreallybig.com"') == 3
assert 'jobpuntertest.goreallybig.com' not in html and 'uudatest.goreallybig.com' not in html
if not preview:
    assert "noindex" not in value(headers,"X-Robots-Tag").lower()
assert 'content="index,follow"' in html
assert value(headers,"X-Content-Type-Options") == "nosniff"
assert 'Sitemap: https://goreallybig.com/sitemap.xml' in get(base+"/robots.txt")[2]
assert '<loc>https://goreallybig.com/</loc>' in get(base+"/sitemap.xml")[2]
for asset in ("/assets/site.css", "/assets/site.js", "/assets/hero-giant-tight.webp"):
    with urlopen(base+asset,timeout=25) as r:
        assert r.status == 200 and r.read(16), asset
url, h, stage = get("https://staging.goreallybig.com/")
assert "noindex" in value(h,"X-Robots-Tag").lower() and "noindex" in stage
assert 'Disallow: /' in get("https://staging.goreallybig.com/robots.txt")[2]
url, h, websites = get("https://websites.goreallybig.com/")
assert 'https://websites.goreallybig.com/' in websites and 'id="hero-scroll-shell"' not in websites
try:
    get("https://websites.goreallybig.com/api/submit-lead")
    raise AssertionError("Lead GET unexpectedly allowed")
except HTTPError as e:
    assert e.code == 405, e.code
if not preview:
    url, h, body = get("https://www.goreallybig.com/?release_qa=1")
    assert url=="https://goreallybig.com/?release_qa=1", url
    assert 'id="hero-scroll-shell"' in body
print(json.dumps({"target":base,"root":"not checked" if preview else "pass","www_redirect":"not checked" if preview else "pass","staging_noindex":"pass","websites":"pass","seo":"pass","assets":"pass","analytics_beacon_present":"static.cloudflareinsights.com/beacon.min.js" in html}), flush=True)
