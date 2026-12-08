"""Post-deployment HTTP and canonical-content qualification. Runs only after Pages deploy."""
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from urllib.robotparser import RobotFileParser
from urllib.parse import urljoin
from xml.etree import ElementTree as ET
import json
import time
import re
import hashlib
import sys
from struct import unpack
site=Path(sys.argv[1]).resolve()
base="https://knowdyn.github.io/VascuQuest/"
def get(url):
    with urlopen(Request(url,headers={"User-Agent":"VascuQuest-public-site-qualification/1.0","Cache-Control":"no-cache"}),timeout=20) as r:
        return r.read(),r.headers
# Retry propagation, but never treat stale production content as qualified.
expected=json.loads((site/"knowledge-graph.jsonld").read_text())
for attempt in range(6):
    try:
        body,headers=get(base+"knowledge-graph.jsonld")
        assert json.loads(body)==expected,"Stale semantic artifact"
        break
    except Exception:
        if attempt==5: raise
        time.sleep(10)
sitemap,_=get(base+"sitemap.xml")
urls=[x.text for x in ET.fromstring(sitemap).findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
expected_urls=[x.text for x in ET.parse(site/"sitemap.xml").findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
assert urls==expected_urls and len(urls)==14 and len(set(urls))==14
assert sitemap==(site/"sitemap.xml").read_bytes()
for url in urls:
    body,headers=get(url)
    target=url.removeprefix(base)
    assert url.startswith(base) and target.endswith("/") or url==base
    expected_page=site/target/"index.html"
    assert body==expected_page.read_bytes(),f"Deployed HTML differs from qualified artifact: {url}"
    html=body.decode()
    assert "noindex" not in headers.get("X-Robots-Tag","").lower()
    assert re.search(r'<link rel="canonical" href="'+re.escape(url)+r'">',html),url
    assert re.search(r'<script type="application/ld\+json"',html),url
    assert not re.search(r'<meta[^>]+name="robots"[^>]+content="[^"]*noindex',html,re.I),url
live,_=get(base+"assets/cardioacoustics-dashboard.json")
assert hashlib.sha256(live).digest()==hashlib.sha256((site/"assets/cardioacoustics-dashboard.json").read_bytes()).digest()
logo,_=get(base+"assets/favicon.svg")
assert logo==(site/"assets/favicon.svg").read_bytes()
preview,_=get(base+"assets/social-preview.png")
assert preview==(site/"assets/social-preview.png").read_bytes()
assert unpack(">II",preview[16:24])==(1200,630)
for asset in ("app.js","styles.css","assets/stroke-intervention.svg","assets/stroke-intervention-still.svg","knowledge-graph.jsonld"):
    content,_=get(base+asset)
    assert content==(site/asset).read_bytes(),f"Deployed asset differs: {asset}"
try:
    robots,_=get(urljoin(base,"/robots.txt"))
    parser=RobotFileParser()
    parser.parse(robots.decode().splitlines())
    for agent in ("Googlebot","*"):
        assert all(parser.can_fetch(agent,url) for url in urls),f"Host-root robots blocks {agent}"
    print("PASS: host-root robots policy permits checked URLs")
except HTTPError as e:
    if e.code in (404,410):
        print("Host-root robots absent; no robots restriction asserted")
    else:
        raise
print("PASS: all 14 live HTML pages and critical assets byte-identical to deployment artifact; canonical and index directives verified")
