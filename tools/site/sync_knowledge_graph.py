"""Synchronise crawlable inline graph from canonical public JSON-LD."""
import argparse
import json
import re
from pathlib import Path
site = Path(__file__).resolve().parents[2] / "site"
graph = json.loads((site / "knowledge-graph.jsonld").read_text(encoding="utf-8"))
payload = json.dumps(graph, indent=2, ensure_ascii=False).replace("<", "\\u003c")
html = site / "index.html"
source = html.read_text(encoding="utf-8")
pattern = r'(<script type="application/ld\+json" id="vq-knowledge-graph">)[\s\S]*?(</script>)'
updated, count = re.subn(pattern, lambda m: m[1] + "\n" + payload + "\n  " + m[2], source)
if count != 1:
    raise SystemExit("Expected exactly one public graph script")
parser = argparse.ArgumentParser()
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
if args.check:
    if source != updated:
        raise SystemExit("Public graph differs from canonical JSON-LD; run sync_knowledge_graph.py")
    print("PASS: embedded and standalone graphs match")
else:
    html.write_text(updated, encoding="utf-8")
