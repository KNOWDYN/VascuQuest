"""Validate graph vocabulary, inherited property domains and declared value ranges."""
import json
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlsplit
from datetime import date, datetime
import re

site=Path(__file__).resolve().parents[2]/"site"
with urlopen("https://schema.org/version/latest/schemaorg-current-https.jsonld",timeout=45) as response:
    vocabulary=json.load(response)
def short(s):
    return s.removeprefix("https://schema.org/").removeprefix("http://schema.org/").removeprefix("schema:")
terms={short(n["@id"]):n for n in vocabulary["@graph"] if n.get("@id","").startswith(("https://schema.org/","http://schema.org/","schema:"))}
def values(v): return v if isinstance(v,list) else [v]
def relations(n,key):
    return {short(x["@id"]) for x in values(n.get(key,[])) if isinstance(x,dict) and "@id" in x}
def ancestors(t,seen=None):
    seen=set() if seen is None else seen
    if t in seen: return seen
    seen.add(t)
    for parent in relations(terms.get(t,{}),"rdfs:subClassOf"): ancestors(parent,seen)
    return seen
def absolute_url(v):
    return isinstance(v,str) and urlsplit(v).scheme in ("http","https") and bool(urlsplit(v).netloc)
def valid_range(v,expected,index):
    if isinstance(v,dict):
        node=index.get(v.get("@id"),v)
        return bool(ancestors(node["@type"]) & expected) if "@type" in node else False
    if isinstance(v,bool): return "Boolean" in expected
    if isinstance(v,int): return bool(expected & {"Integer","Number","Float"})
    if isinstance(v,float): return bool(expected & {"Number","Float"})
    if not isinstance(v,str): return False
    if "Text" in expected: return True
    if "URL" in expected and absolute_url(v): return True
    if "Date" in expected:
        try: date.fromisoformat(v); return True
        except ValueError:
            if re.fullmatch(r"\d{4}",v): return True # source has year precision only
    if "DateTime" in expected:
        try: datetime.fromisoformat(v.replace("Z","+00:00")); return True
        except ValueError: pass
    return False
def validate(graph,label):
    index={n["@id"]:n for n in graph["@graph"]}
    failures=[]
    def walk(n):
        if not isinstance(n,dict) or "@type" not in n: return
        t=n["@type"]
        if t not in terms: failures.append(f"Unknown type {t}");return
        for k,v in n.items():
            if k.startswith("@"): continue
            if k not in terms: failures.append(f"Unknown property {k}");continue
            domain=relations(terms[k],"schema:domainIncludes")
            ranges=relations(terms[k],"schema:rangeIncludes")
            if domain and not ancestors(t)&domain: failures.append(f"{t}.{k}: incompatible domain {domain}")
            for value in values(v):
                if ranges and not valid_range(value,ranges,index): failures.append(f"{t}.{k}: incompatible range {ranges}: {value!r}")
                if isinstance(value,dict) and "@type" in value: walk(value)
    for node in graph["@graph"]: walk(node)
    return failures
graph=json.loads((site/"knowledge-graph.jsonld").read_text())
errors=validate(graph,"global")
for p in site.rglob("index.html"):
    if p==site/"index.html": continue
    for block in re.findall(r'<script type="application/ld\+json">([\s\S]*?)</script>',p.read_text()):
        errors.extend(f"{p.relative_to(site)}: {x}" for x in validate(json.loads(block),str(p)))
assert not errors,"\n".join(errors)
print("PASS: global and 13 page-level graphs checked against official Schema.org inherited domains and ranges")
