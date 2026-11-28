"""Low-cost public endpoint smoke checks; standard library only, no writes."""
from urllib.request import Request, urlopen, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
from urllib.parse import urlparse
import time
import json
import re

UA = "GoReallyBig release QA"
def read(url):
    with urlopen(Request(url, headers={"User-Agent": UA}), timeout=20) as r:
        return r.status, r.geturl(), r.headers, r.read().decode("utf-8", "replace")
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def verify():
    status, url, headers, html = read("https://goreallybig.com/")
    assert status == 200 and url == "https://goreallybig.com/"
    assert 'id="hero-scroll-shell"' in html and 'rel="canonical" href="https://goreallybig.com/"' in html
    assert "noindex" not in headers.get("X-Robots-Tag", "").lower()
    # Cloudflare may obfuscate the mailto address in the HTML response.
    emails = []
    for encoded in re.findall(r'data-cfemail="([0-9a-fA-F]+)"', html):
        data = bytes.fromhex(encoded)
        if data:
            emails.append(bytes(b ^ data[0] for b in data[1:]).decode("utf-8", "replace"))
    assert 'mailto:info@goreallybig.com' in html or "info@goreallybig.com" in emails, "Corporate contact missing"
    assert "Sitemap: https://goreallybig.com/sitemap.xml" in read("https://goreallybig.com/robots.txt")[3]
    assert "<loc>https://goreallybig.com/</loc>" in read("https://goreallybig.com/sitemap.xml")[3]
    try:
        build_opener(NoRedirect()).open(Request("https://www.goreallybig.com/robots.txt?availability=1", headers={"User-Agent": UA}), timeout=20)
        raise AssertionError("WWW returned without redirect")
    except HTTPError as e:
        assert e.code == 301 and e.headers.get("Location") == "https://goreallybig.com/robots.txt?availability=1", (e.code, e.headers.get("Location"))
    status, url, headers, html = read("https://staging.goreallybig.com/")
    assert status == 200 and urlparse(url).hostname == "staging.goreallybig.com"
    assert "noindex" in headers.get("X-Robots-Tag", "").lower() and "noindex" in html
    status, url, _, html = read("https://websites.goreallybig.com/")
    assert status == 200 and urlparse(url).hostname == "websites.goreallybig.com"
    assert "https://websites.goreallybig.com/" in html and 'id="hero-scroll-shell"' not in html
    try:
        read("https://websites.goreallybig.com/api/submit-lead")
        raise AssertionError("Lead GET unexpectedly accepted")
    except HTTPError as e:
        assert e.code == 405, e.code
    print(json.dumps({"root":"pass","www_301_path_query":"pass","seo":"pass","staging_noindex":"pass","websites_read_only":"pass","contact_link":"pass"}), flush=True)

for attempt in range(2):
    try:
        verify()
        break
    except Exception as exc:
        print(f"Attempt {attempt+1}: {exc!r}", flush=True)
        if attempt == 1:
            raise
        time.sleep(10)
