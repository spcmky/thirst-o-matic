#!/usr/bin/env bash
# Build printable parts (out/*.stl, *.3mf, controller.step, speaker.step) and previews/*.png.
# Open out/controller.step or out/speaker.step in FreeCAD/Fusion to inspect; send *.3mf to Bambu Studio.
set -euo pipefail
cd "$(dirname "$0")"
uv run python enclosure.py --preview "$@"
