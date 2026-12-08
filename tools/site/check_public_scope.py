"""Fail if a public-site upgrade changes a protected path."""
import subprocess
import sys
ALLOWED_PREFIXES = ("site/", "tools/site/", "tests/site/")
ALLOWED_FILES = {".github/workflows/pages.yml", ".github/workflows/site-checks.yml", ".github/workflows/social-preview.yml"}
base, head = sys.argv[1:]
changes = subprocess.check_output(["git", "diff", "--name-only", "-z", "--no-renames", base, head]).decode().split("\0")
blocked = [p for p in changes if p and p not in ALLOWED_FILES and not p.startswith(ALLOWED_PREFIXES)]
if blocked:
    raise SystemExit("Protected paths modified: " + ", ".join(blocked))
print("PASS: all changed paths are within the public website boundary")
