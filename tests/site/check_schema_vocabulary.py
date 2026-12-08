"""Check every authored type/property against the official Schema.org vocabulary.

This is vocabulary existence verification, not Google's rich-result eligibility
test, a full domain/range validator, or a ranking prediction.
"""
import json
from pathlib import Path
from urllib.request import urlopen

site=Path(__file__).resolve().parents[2]/"site"
with urlopen("https://schema.org/version/latest/schemaorg-current-https.jsonld",timeout=45) as response:
    vocabulary=json.load(response)
terms={n["@id"].removeprefix("https://schema.org/").removeprefix("schema:"): n for n in vocabulary["@graph"] if n.get("@id","").startswith(("https://schema.org/","schema:"))}
types=set()
properties=set()
def walk(v):
    if isinstance(v,dict):
        t=v.get("@type")
        if isinstance(t,str): types.add(t)
        for k,x in v.items():
            if not k.startswith("@"): properties.add(k)
            walk(x)
    elif isinstance(v,list):
        for x in v: walk(x)
walk(json.loads((site/"knowledge-graph.jsonld").read_text()))
assert types<=terms.keys(), f"Unknown types: {types-terms.keys()}"
assert properties<=terms.keys(), f"Unknown properties: {properties-terms.keys()}"
print(f"PASS: {len(types)} types and {len(properties)} properties exist in official Schema.org vocabulary")
