"""Assemble the same static Pages artifact in qualification and deployment."""
from pathlib import Path
from struct import unpack
import shutil
import subprocess
import sys

root=Path(__file__).resolve().parents[2]
target=Path(sys.argv[1]).resolve()
if target.exists():
    raise SystemExit(f"Expected a new artifact directory: {target}")
if target == root or root in target.parents:
    raise SystemExit("Artifact directory must be outside the repository")
shutil.copytree(root/"site",target)
shutil.copy2(root/"README.md",target/"README.md")
(target/"docs").mkdir(exist_ok=True)
for doc in (root/"docs").glob("*.md"):
    shutil.copy2(doc,target/"docs"/doc.name)
subprocess.run(["rsvg-convert","-w","1200","-h","630","-o",str(target/"assets/social-preview.png"),str(root/"site/assets/social-preview-source.svg")],check=True)
data=(target/"assets/social-preview.png").read_bytes()
assert data[:8] == bytes.fromhex("89504e470d0a1a0a")
assert unpack(">II",data[16:24]) == (1200,630)
assert len(data)>30000
assert (target/"knowledge-graph.jsonld").is_file()
print("PASS: deployment artifact assembled with current VQ social preview")
