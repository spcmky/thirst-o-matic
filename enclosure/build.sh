#!/usr/bin/env bash
# Build printable parts (out/*.stl, *.3mf, assembly.step) and previews/*.png.
# Open out/assembly.step in FreeCAD/Fusion to inspect; send *.3mf to Bambu Studio.
set -euo pipefail
cd "$(dirname "$0")"
uv run python enclosure.py --preview "$@"
