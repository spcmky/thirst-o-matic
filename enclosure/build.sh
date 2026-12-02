#!/usr/bin/env bash
# Render printable STLs and preview PNGs from tree-watering-enclosure.scad.
set -euo pipefail
cd "$(dirname "$0")"
SCAD=tree-watering-enclosure.scad
mkdir -p stl previews
for part in box lid gasket tube_clip; do
  echo "STL: $part"
  openscad -q -D "part=\"$part\"" -o "stl/$part.stl" "$SCAD"
done
render() { openscad -q -D "part=\"$1\"" --render --imgsize=1400,1000 --colorscheme=Tomorrow \
  --camera="$2" --projection=perspective -o "previews/$3.png" "$SCAD"; }
render assembly "78,50,30,58,0,28,420" assembly
render box      "78,50,20,62,0,200,330" box-connectors
render box      "78,50,20,35,0,20,330" box-interior
render lid      "78,50,0,0,0,0,330" lid-print-face
echo done
