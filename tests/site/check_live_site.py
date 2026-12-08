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
site=Path(__file__).resolve().parents[2]/"site"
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
assert len(urls)==14 and len(set(urls))==14
for url in urls:
    body,headers=get(url)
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
assert preview[:8]==bytes.fromhex("89504e470d0a1a0a")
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
print("PASS: 14 live pages, canonical and index directives, graph, archived data and identity assets")
