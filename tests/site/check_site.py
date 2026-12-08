#!/usr/bin/env python3
"""VascuQuest website smoke tests (Python standard library only)."""
from html.parser import HTMLParser
from pathlib import Path
import json
from math import isclose

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
HTML = (SITE / "index.html").read_text(encoding="utf-8")
JS = (SITE / "app.js").read_text(encoding="utf-8")
CSS = (SITE / "styles.css").read_text(encoding="utf-8")
DATA_PATH = SITE / "assets" / "cardioacoustics-dashboard.json"
DATA = json.loads(DATA_PATH.read_text(encoding="utf-8"))


class Inventory(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.h1 = 0
        self.files = []
        self.links = []
        self.buttons = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "h1":
            self.h1 += 1
        if tag == "button":
            self.buttons += 1
        if tag == "a":
            self.links.append(a.get("href", ""))
        for key in ("href", "src", "data-source"):
            val = a.get(key, "")
            if val.startswith(("styles.css", "app.js", "assets/")):
                self.files.append(val.split("?", 1)[0])


page = Inventory()
page.feed(HTML)
assert page.h1 == 1, "Expected exactly one H1"
assert len(page.ids) == len(set(page.ids)), "Duplicate IDs"
assert {"main", "top", "frontiers", "workflow", "laboratory", "capabilities", "evidence", "start"}.issubset(page.ids)
assert {"rc-spectrum", "rc-phasor", "rc-pwv", "rc-matrix-body", "rc-pressure"}.issubset(page.ids)
assert page.buttons >= 10, "Research controls missing"
assert all(a and a != "#" for a in page.links), "Invalid internal links"
assert all((SITE / file).is_file() for file in page.files), "Local site asset missing"
assert "https://knowdyn.github.io/VascuQuest/" in HTML
assert "The future of endovascular research," in HTML
assert "assets/stroke-intervention.svg" in HTML
assert "prefers-reduced-motion" in JS and "prefers-reduced-motion" in CSS
assert "aria-pressed" in JS and "aria-expanded" in JS
assert "cardioacoustics-dashboard.json" in HTML
assert "1048" in HTML, "Subject provenance missing"
assert "M1" in HTML, "Stroke imaging context missing"

assert DATA["archive"] == "Cardioacoustics_ECs_v1.0.0"
assert DATA["subjects"] == 102
assert len(DATA["sites"]) == 5 and len(DATA["states"]) == 3
assert DATA["states"] == ["healthy", "partial", "stiff"]
assert DATA["sourceFrequencyHz"]["count"] == 61
assert DATA["sourceFrequencyHz"]["start"] == 10 and DATA["sourceFrequencyHz"]["end"] == 40
assert len(DATA["sampleFrequencyHz"]) == 21
assert isclose(DATA["sampleFrequencyHz"][0], 10.0) and isclose(DATA["sampleFrequencyHz"][-1], 40.0)
assert DATA["source_event_frequency_hz"] == 18
assert DATA["source_event_pressure_pa"] == 310
assert len(DATA["sha256"]) == 64

sites = {site["id"]: site for site in DATA["sites"]}
assert set(sites) == {"proximal_aorta", "left_common_carotid", "abdominal_aorta_iv", "left_common_iliac", "left_femoral_path"}
assert [sites[s]["segment"] for s in ["proximal_aorta", "left_common_carotid", "abdominal_aorta_iv", "left_common_iliac", "left_femoral_path"]] == [1, 15, 39, 42, 46]

for site in DATA["sites"]:
    assert len(site["states"]) == 3
    for state in site["states"]:
        for key in ("gain", "traction", "motion"):
            assert len(state[key]) == 21
            assert all(isinstance(v, (int, float)) for v in state[key])
        assert len(state["refP"]) == 2
        assert all(state[k] >= 0 for k in ("p50", "t50", "m50", "acc50", "grad50"))

assert isclose(sites["left_common_carotid"]["states"][0]["p50"], 240.6)
assert isclose(sites["abdominal_aorta_iv"]["states"][0]["p50"], 313.0)
assert isclose(sites["left_common_carotid"]["states"][0]["t50"], 0.420)
assert isclose(sites["left_common_carotid"]["states"][0]["m50"], 8.71)
assert all(len(DATA["pwv"][wall]) == 6 for wall in DATA["states"])
assert isclose(DATA["pwv"]["healthy"][0], 5.95)
assert isclose(DATA["pwv"]["stiff"][-1], 12.44)

print("PASS: semantic page, responsive controls, authentic archive summary, 5 arteries, 3 states and source provenance")

# Public semantic foundation checks; no scientific engine imports.
import re
import tomllib
from xml.etree import ElementTree as ET
base = "https://knowdyn.github.io/VascuQuest/"
graph = json.loads((SITE / "knowledge-graph.jsonld").read_text(encoding="utf-8"))
inline = re.findall(r'<script type="application/ld\+json" id="vq-knowledge-graph">([\s\S]*?)</script>', HTML)
assert len(inline) == 1 and json.loads(inline[0]) == graph
assert graph["@context"] == "https://schema.org"
nodes = graph["@graph"]
ids = {node["@id"]: node for node in nodes}
assert len(ids) == len(nodes)
assert all(k.startswith(base + "#") for k in ids)
def check_refs(obj):
    if isinstance(obj, dict):
        if set(obj) == {"@id"}:
            assert obj["@id"] in ids, "Unresolved graph reference"
        for v in obj.values():
            check_refs(v)
    elif isinstance(obj, list):
        for v in obj:
            check_refs(v)
check_refs(graph)
software = ids[base + "#software"]
citation = ids[base + "#historical-citation"]
pwdb = ids[base + "#pwdb"]
dashboard = ids[base + "#dashboard"]
version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
assert software["softwareVersion"] == version
assert software["downloadUrl"].endswith("/releases/tag/v" + version)
assert "10.13140" not in json.dumps({k:v for k,v in software.items() if k != "citation"})
assert "0.1.0" in citation["name"]
assert pwdb["identifier"] == "https://doi.org/10.5281/zenodo.3275625"
assert pwdb["license"] == "https://opendatacommons.org/licenses/pddl/1.0/"
assert "license" not in dashboard and "license" not in ids[base + "#archive"]
assert dashboard["distribution"]["contentUrl"] == base + "assets/cardioacoustics-dashboard.json"
assert set(x["termCode"] for x in nodes if x["@type"] == "DefinedTerm") == {"SOURCE","RECONSTRUCTED","DERIVED","INFERRED","MODELLED"}
assert "not clinical predictions" in HTML and "not patients" in HTML
assert "4,374" in HTML and "102" in HTML
assert "knowledge-graph.jsonld" in HTML
svg = ET.parse(SITE / "assets/favicon.svg").getroot()
assert "VQ monogram" in svg.attrib["aria-label"]
assert svg.attrib["viewBox"] == "0 0 64 64"
assert "VQ monogram" in (SITE / "assets/social-preview-source.svg").read_text()
assert ET.parse(SITE / "sitemap.xml").find("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc").text == base
print("PASS: canonical graph, entity references, version, dataset boundaries, VQ identity and sitemap")

# Public library: canonical paths, metadata, crawlable internal links and data.
from urllib.parse import urlsplit, urljoin
registry = json.loads((SITE / "research-library.json").read_text(encoding="utf-8"))
slugs = [p["slug"] for p in registry["pages"]]
assert len(slugs) == len(set(slugs)) == 13
sitemap = ET.parse(SITE / "sitemap.xml")
urls = [x.text for x in sitemap.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
assert len(urls) == len(set(urls)) == 14
assert set(urls) == {base, *(base + slug + "/" for slug in slugs)}

class PublicPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.h1 = 0
        self.links = []
        self.ids = []
        self.canonical = []
        self.title = False
        self.description = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.h1 += tag == "h1"
        self.title |= tag == "title"
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "meta" and a.get("name") == "description":
            self.description = bool(a.get("content"))
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a.get("href"))
        if tag in ("a","link","script","img"):
            val = a.get("href") or a.get("src")
            if val:
                self.links.append(val)

def inspect(path, url):
    content = path.read_text(encoding="utf-8")
    obj = PublicPage()
    obj.feed(content)
    assert obj.h1 == 1 and obj.title and obj.description
    assert obj.canonical == [url]
    assert len(obj.ids) == len(set(obj.ids))
    return content, obj

all_pages = {base: inspect(SITE / "index.html", base)}
for slug in slugs:
    url = base + slug + "/"
    content, obj = inspect(SITE / slug / "index.html", url)
    all_pages[url] = content, obj
    block = re.search(r'<script type="application/ld\+json">([\s\S]*?)</script>', content)
    assert block
    local = json.loads(block[1])
    page_node = local["@graph"][0]
    assert page_node == ids[base + "#page-" + slug.replace("/", "-")]
    assert local["@graph"][1] == ids[page_node["mainEntity"]["@id"]]
    assert "Scientific scope and limitations" in content

for url, (content, obj) in all_pages.items():
    for link in obj.links:
        absolute = urljoin(url, link)
        if not absolute.startswith(base):
            continue
        parsed = urlsplit(absolute)
        target = parsed.path.removeprefix(urlsplit(base).path)
        local_path = SITE / target
        if target.endswith("/") or not target:
            local_path /= "index.html"
        assert local_path.is_file(), f"Broken public link: {url} -> {link}"
        if parsed.fragment and local_path.suffix == ".html":
            target_url = absolute.split("#")[0].split("?")[0]
            if target_url in all_pages:
                assert parsed.fragment in all_pages[target_url][1].ids, f"Broken fragment {absolute}"

assert all(base + slug + "/" in urls for slug in slugs)
for slug in slugs:
    assert any(urljoin(base, link).split("#")[0] == base + slug + "/" for link in all_pages[base][1].links) or any(urljoin(base + "documentation/", link) == base + slug + "/" for link in all_pages[base + "documentation/"][1].links)
cardio = all_pages[base + "cardioacoustics/"][0]
for site in DATA["sites"]:
    for state in site["states"]:
        assert f"<td>{state['p50']:.1f}</td>" in cardio
assert DATA["sha256"] in cardio
print("PASS: 13 generated pages, 14 canonical sitemap URLs, internal links, page metadata and archived static data")
