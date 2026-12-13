#!/usr/bin/env python3
"""Checks that voice/lines.tsv and the Home Assistant package agree."""
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
LINES = ROOT / "voice" / "lines.tsv"
PKG = ROOT / "homeassistant" / "packages" / "tree_voice.yaml"
EVENT_CATEGORIES = {"thirsty", "drinking", "full", "bucket_empty", "lockout", "pet", "christmas"}

failures = []


def check(cond, msg):
    print(("ok    " if cond else "FAIL  ") + msg)
    if not cond:
        failures.append(msg)


# lines.tsv
catalog = {}
ids = []
for n, raw in enumerate(LINES.read_text().splitlines(), 1):
    if not raw.strip() or raw.startswith("#"):
        continue
    cols = raw.split("\t")
    check(len(cols) == 3 and all(c.strip() for c in cols), f"lines.tsv:{n} has 3 non-empty columns")
    if len(cols) != 3:
        continue
    cat, cid, _ = cols
    check(re.fullmatch(r"[a-z0-9_]+", cid) is not None, f"lines.tsv:{n} clip id '{cid}' is file-safe")
    check(cid.startswith(cat + "_"), f"lines.tsv:{n} clip id '{cid}' is prefixed by its category")
    ids.append(cid)
    catalog.setdefault(cat, []).append(cid)
check(len(ids) == len(set(ids)), "clip ids are unique")
check(EVENT_CATEGORIES <= catalog.keys(), "every event category has lines")

# HA package
pkg = yaml.safe_load(PKG.read_text())
say = pkg["script"]["tree_voice_say"]
check(say["variables"]["clips"] == catalog, "script clip map matches lines.tsv")
check(pkg["input_select"]["tree_voice_phrase"]["options"] == ids, "phrase picker lists every clip in order")
check(say["fields"]["category"]["selector"]["select"]["options"] == list(catalog),
      "category selector lists every category")

used = set()
for auto in pkg["automation"]:
    for step in auto["actions"]:
        if step.get("action") == "script.tree_voice_say":
            used.add(step["data"]["category"])
check(used <= catalog.keys(), f"automation categories exist: {sorted(used)}")

# Generator dry run (no API key needed)
r = subprocess.run([str(ROOT / "voice" / "generate.sh"), "--dry-run"], capture_output=True, text=True,
                   env={"PATH": "/usr/bin:/bin:/opt/homebrew/bin", "OUT_DIR": str(ROOT / "test" / "build" / "clips")})
check(r.returncode == 0 and len(r.stdout.splitlines()) == len(ids), "generate.sh --dry-run lists every clip")

print(f"\n{len(failures)} failure(s)" if failures else "\nall voice checks passed")
sys.exit(1 if failures else 0)
