"""Tree Watering Controller - parametric enclosure (build123d).

Wall-mounted. The base (back) sits against the wall, the lid faces out, and
every connector exits the BOTTOM wall so water can't run into the box.

Parts:
    box        base with standoffs, connector holes, mounting ears   (PETG/ASA)
    lid        front panel with LED, button, buzzer grille           (PETG/ASA)
    gasket     lid seal                                              (TPU 95A)
    tube_clip  holds the pump tube on the tree-stand rim             (PETG)

Run:  uv run python enclosure.py          -> out/*.stl, out/*.3mf, out/assembly.step
      uv run python enclosure.py --preview -> also previews/*.png

Print: 0.4 mm nozzle, 0.2 mm layers, 4 walls, 25% gyroid.
Hardware: 4x M3x5.7 heat-set inserts, 4x M3x10 button-head screws,
          4x M3x6 thread-forming screws (perfboard), 2x #8 / 4 mm wall screws.
"""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass, field
from pathlib import Path

from build123d import (
    Align,
    Axis,
    Box,
    Compound,
    Cone,
    Cylinder,
    Location,
    Mesher,
    Part,
    Plane,
    Pos,
    Rectangle,
    RectangleRounded,
    Rot,
    Circle,
    Sketch,
    Text,
    export_step,
    export_stl,
    extrude,
    fillet,
)

HERE = Path(__file__).resolve().parent
MIN = (Align.MIN, Align.MIN, Align.MIN)
CBOT = (Align.CENTER, Align.CENTER, Align.MIN)


@dataclass
class Params:
    # Box (X = length, Y = width with the connector wall at Y=0, Z = depth back->lid)
    inner_l: float = 150
    inner_w: float = 95
    inner_h: float = 42
    wall: float = 2.5
    floor_t: float = 2.4
    corner_r: float = 6
    back_edge_r: float = 1.2

    # Lid
    lid_t: float = 3.5
    lip_h: float = 4
    lip_t: float = 1.6
    fit: float = 0.3
    gasket_w: float = 1.8
    gasket_d: float = 1.2

    # Screws / inserts
    boss_d: float = 9
    insert_d: float = 4.0
    insert_depth: float = 6
    screw_clear: float = 3.4
    screw_head_d: float = 6.5
    screw_head_h: float = 1.8

    # Perfboard 70x50
    pcb_l: float = 70
    pcb_w: float = 50
    pcb_hole_inset: float = 2.5
    pcb_at: tuple = (12, 32)
    standoff_h: float = 6
    standoff_d: float = 6.5
    standoff_hole: float = 2.7

    # Buck converter bay (LM2596 43x21; MP1584 also fits)
    buck_l: float = 44
    buck_w: float = 22
    buck_at: tuple = (96, 44)
    bay_wall: float = 1.6
    bay_h: float = 5

    # Bottom-wall connectors, left to right: (label, hole diameter)
    # GX12 aviation = 12 mm, panel DC jack = 11 mm (measure yours)
    connectors: list = field(default_factory=lambda: [("PUMP", 12.2), ("RES", 12.2), ("STAND", 12.2), ("12V", 11.2)])
    conn_pitch: float = 30
    weep_hole_d: float = 2.2

    # Front panel (interior XY coordinates)
    led_d: float = 5.2
    led_at: tuple = (128, 74)
    button_d: float = 12.2
    button_at: tuple = (128, 46)
    buzzer_d: float = 12.4
    buzzer_at: tuple = (100, 74)

    # Mounting ears
    ear_l: float = 14
    ear_w: float = 30
    ear_t: float = 4
    ear_hole: float = 4.5

    # Tube clip
    tube_od: float = 10
    rim_t: float = 4
    rim_drop: float = 18
    clip_w: float = 12

    @property
    def outer_l(self):
        return self.inner_l + 2 * self.wall

    @property
    def outer_w(self):
        return self.inner_w + 2 * self.wall

    @property
    def outer_h(self):
        return self.floor_t + self.inner_h

    @property
    def conn_z(self):
        return self.floor_t + self.inner_h * 0.55

    @property
    def boss_xy(self):
        c = self.wall + self.boss_d / 2 - 0.5
        return [(c, c), (self.outer_l - c, c), (c, self.outer_w - c), (self.outer_l - c, self.outer_w - c)]

    def connector_x(self):
        n = len(self.connectors)
        x0 = self.outer_l / 2 - (n - 1) * self.conn_pitch / 2
        return [x0 + i * self.conn_pitch for i in range(n)]

    def pcb_holes(self):
        i = self.pcb_hole_inset
        x0, y0 = self.wall + self.pcb_at[0], self.wall + self.pcb_at[1]
        return [(x0 + x, y0 + y) for x in (i, self.pcb_l - i) for y in (i, self.pcb_w - i)]


# ---------------------------------------------------------------- helpers
def rounded_block(l, w, h, r, at=(0, 0, 0)) -> Part:
    b = Box(l, w, h, align=MIN)
    b = fillet(b.edges().filter_by(Axis.Z), r)
    return Pos(*at) * b


def teardrop_y(d: float, length: float) -> Part:
    """Hole along -Y starting at y=+length/2, with a 45° point toward +Z (prints without support)."""
    sk = Circle(d / 2) + Rot(0, 0, 45) * Rectangle(d / 2, d / 2, align=(Align.MIN, Align.MIN))
    return extrude(Plane.XZ.offset(-length / 2) * sk, amount=length)


def engraving(text: str, size: float, plane: Plane, depth=0.6) -> Part:
    """Text cut `depth` into a face. `plane` sits on the face, z_dir pointing out of the part."""
    sk = Text(text, size)
    return extrude(plane.offset(-depth) * sk, amount=depth + 0.1)


def snowflake(r=9.0, w=1.4) -> Sketch:
    sk = Sketch()
    for a in (0, 60, 120):
        arm = Rectangle(2 * r, w)
        for s in (-1, 1):
            for b in (-45, 45):
                arm += Pos(s * r * 0.55, 0) * Rot(0, 0, b) * Rectangle(r * 0.55, w)
        sk += Rot(0, 0, a) * arm
    return sk


def gasket_ring(p: Params, a: float, b: float, h: float, z: float) -> Part:
    """Ring between insets a (outer) and b (inner) from the outer box edge."""
    cx, cy = p.outer_l / 2, p.outer_w / 2
    outer = RectangleRounded(p.outer_l - 2 * a, p.outer_w - 2 * a, p.corner_r - a)
    inner = RectangleRounded(p.outer_l - 2 * b, p.outer_w - 2 * b, p.corner_r - b)
    return Pos(cx, cy, z) * extrude(outer - inner, amount=h)


# ---------------------------------------------------------------- parts
def make_box(p: Params) -> Part:
    ol, ow, oh = p.outer_l, p.outer_w, p.outer_h

    shell = rounded_block(ol, ow, oh, p.corner_r)
    shell = fillet(shell.faces().sort_by(Axis.Z)[0].edges(), p.back_edge_r)
    cavity = rounded_block(p.inner_l, p.inner_w, p.inner_h + 1, p.corner_r - p.wall, (p.wall, p.wall, p.floor_t))
    box = shell - cavity

    # Lid screw bosses
    for x, y in p.boss_xy:
        box += Pos(x, y, 0) * Cylinder(p.boss_d / 2, oh, align=CBOT)
    # Perfboard standoffs
    for x, y in p.pcb_holes():
        box += Pos(x, y, 0) * Cylinder(p.standoff_d / 2, p.floor_t + p.standoff_h, align=CBOT)
    # Buck converter bay with a finger slot
    bx, by = p.wall + p.buck_at[0] - p.bay_wall, p.wall + p.buck_at[1] - p.bay_wall
    bay = Pos(bx, by, 0) * Box(p.buck_l + 2 * p.bay_wall, p.buck_w + 2 * p.bay_wall, p.floor_t + p.bay_h, align=MIN)
    bay -= Pos(bx + p.bay_wall, by + p.bay_wall, p.floor_t) * Box(p.buck_l, p.buck_w, p.bay_h + 1, align=MIN)
    bay -= Pos(bx + p.bay_wall + p.buck_l / 2 - 6, by - 1, p.floor_t + 1.5) * Box(12, p.buck_w + 2 * p.bay_wall + 2, p.bay_h, align=MIN)
    box += bay
    # Mounting ears on the left/right sides, flush with the back
    for side in (0, 1):
        x = ol - 2 if side else -p.ear_l
        ear = Pos(x, ow / 2 - p.ear_w / 2, 0) * Box(p.ear_l + 2, p.ear_w, p.ear_t, align=MIN)
        outer_edges = ear.edges().filter_by(Axis.Z).filter_by_position(Axis.X, ol + p.ear_l - 0.1, ol + p.ear_l + 0.1) if side else \
            ear.edges().filter_by(Axis.Z).filter_by_position(Axis.X, -p.ear_l - 0.1, -p.ear_l + 0.1)
        ear = fillet(outer_edges, 6)
        hx = ol + p.ear_l * 0.5 if side else -p.ear_l * 0.5
        ear -= Pos(hx, ow / 2, -1) * Cylinder(p.ear_hole / 2, p.ear_t + 2, align=CBOT)
        ear -= Pos(hx, ow / 2, p.ear_t - 1.6) * Cone(p.ear_hole / 2, p.ear_hole / 2 + 2, 1.61, align=CBOT)  # countersink
        box += ear

    # Insert holes
    for x, y in p.boss_xy:
        box -= Pos(x, y, oh - p.insert_depth) * Cylinder(p.insert_d / 2, p.insert_depth + 1, align=CBOT)
    # Standoff pilot holes
    for x, y in p.pcb_holes():
        box -= Pos(x, y, p.floor_t) * Cylinder(p.standoff_hole / 2, p.standoff_h + 1, align=CBOT)
    # Connector holes + labels on the bottom (Y=0) wall
    for x, (label, d) in zip(p.connector_x(), p.connectors):
        box -= Pos(x, p.wall / 2, p.conn_z) * teardrop_y(d, p.wall + 2)
        label_plane = Plane(origin=(x, 0, p.conn_z + d / 2 + 6), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
        box -= engraving(label, 4, label_plane)
    # Weep hole at the lowest corner
    box -= Pos(p.wall + 6, p.wall / 2, p.floor_t + p.weep_hole_d / 2 + 0.4) * Rot(90, 0, 0) * Cylinder(p.weep_hole_d / 2, p.wall + 2)
    # Back-face label (reads correctly from behind)
    back = Plane(origin=(ol / 2, ow / 2, 0), x_dir=(-1, 0, 0), z_dir=(0, 0, -1))
    box -= engraving("TREE WATERING v3", 7, back)
    return box


def make_lid(p: Params) -> Part:
    """Lid in its assembled position (sits on top of the box)."""
    ol, ow, oh, w = p.outer_l, p.outer_w, p.outer_h, p.wall
    top = oh + p.lid_t

    lid = rounded_block(ol, ow, p.lid_t, p.corner_r, (0, 0, oh))
    lid = fillet(lid.faces().sort_by(Axis.Z)[-1].edges(), 1.2)

    # Locating lip that drops inside the walls
    in_l, in_w = p.inner_l - 2 * p.fit, p.inner_w - 2 * p.fit
    in_r = p.corner_r - w - p.fit
    lip = rounded_block(in_l, in_w, p.lip_h + 0.01, in_r, (w + p.fit, w + p.fit, oh - p.lip_h))
    lip -= rounded_block(in_l - 2 * p.lip_t, in_w - 2 * p.lip_t, p.lip_h + 2, in_r - p.lip_t,
                         (w + p.fit + p.lip_t, w + p.fit + p.lip_t, oh - p.lip_h - 1))
    lid += lip

    # Buzzer sleeve on the underside
    bz = (p.buzzer_at[0] + w, p.buzzer_at[1] + w)
    lid += Pos(bz[0], bz[1], oh - 5) * Cylinder(p.buzzer_d / 2 + 1.6, 5.01, align=CBOT)

    # Clearance around the screw bosses, screw holes with counterbore
    for x, y in p.boss_xy:
        lid -= Pos(x, y, oh - p.lip_h - 1) * Cylinder(p.boss_d / 2 + p.fit, p.lip_h + 1, align=CBOT)
        lid -= Pos(x, y, oh - 1) * Cylinder(p.screw_clear / 2, p.lid_t + 2, align=CBOT)
        lid -= Pos(x, y, top - p.screw_head_h) * Cylinder(p.screw_head_d / 2, p.screw_head_h + 1, align=CBOT)

    # Gasket groove centred over the wall
    a, b = w / 2 - p.gasket_w / 2, w / 2 + p.gasket_w / 2
    lid -= gasket_ring(p, a, b, p.gasket_d, oh - 0.01)

    # Panel holes
    lid -= Pos(p.led_at[0] + w, p.led_at[1] + w, oh - 1) * Cylinder(p.led_d / 2, p.lid_t + 2, align=CBOT)
    lid -= Pos(p.button_at[0] + w, p.button_at[1] + w, oh - 1) * Cylinder(p.button_d / 2, p.lid_t + 2, align=CBOT)

    # Buzzer pocket + grille
    lid -= Pos(bz[0], bz[1], oh - 5.1) * Cylinder(p.buzzer_d / 2, 5.1 + p.lid_t - 1.2, align=CBOT)
    for i in range(7):
        r = 0 if i == 6 else 3.6
        ang = math.radians(i * 60)
        lid -= Pos(bz[0] + r * math.cos(ang), bz[1] + r * math.sin(ang), oh) * Cylinder(0.9, p.lid_t + 1, align=CBOT)

    # Front-panel engraving
    face = Plane.XY.offset(top)
    lid -= engraving("TREE WATER", 10, face.shift_origin((52, ow / 2 + 8, top)))
    lid -= extrude(Plane.XY.offset(top - 0.6) * (Pos(52, ow / 2 - 12) * snowflake(10)), amount=0.7)
    lid -= engraving("STATUS", 3.4, face.shift_origin((p.led_at[0] + w, p.led_at[1] + w + 7, top)))
    lid -= engraving("TAP MUTE / HOLD RESET", 3.2, face.shift_origin((p.button_at[0] + w, p.button_at[1] + w - 11, top)))
    return lid


def make_gasket(p: Params) -> Part:
    """Seal that sits in the lid groove: 0.15 mm narrower per side, 0.6 mm proud."""
    a, b = p.wall / 2 - p.gasket_w / 2 + 0.15, p.wall / 2 + p.gasket_w / 2 - 0.15
    return gasket_ring(p, a, b, p.gasket_d + 0.6, 0)


def make_tube_clip(p: Params) -> Part:
    """Hooks over the stand rim; a vertical C-ring on the inside face holds the
    tube pointing down into the water. The tube snaps in from the side.
    Prints as modelled (hook opening down, short 4 mm bridge), no supports."""
    t, w = 2.4, p.clip_w
    # Inverted U over the rim: rim occupies x 0..rim_t, z -rim_drop..0
    hook = Pos(-t, 0, -p.rim_drop) * Box(p.rim_t + 2 * t, w, p.rim_drop + t, align=MIN)
    hook -= Pos(0, -1, -p.rim_drop - 1) * Box(p.rim_t, w + 2, p.rim_drop + 1, align=MIN)
    # Vertical C-ring on the inner (x < 0) face, top flush with the hook top
    r_out, r_in = p.tube_od / 2 + t, p.tube_od / 2
    cx, cy = -t - r_in, w / 2
    ring_h = p.rim_drop + t  # full height so it prints from the bed
    ring = Pos(cx, cy, t - ring_h) * (Cylinder(r_out, ring_h, align=CBOT) - Cylinder(r_in, ring_h, align=CBOT))
    ring -= Pos(cx - r_out - 1, cy - p.tube_od * 0.42, t - ring_h - 1) * Box(r_out + 1, p.tube_od * 0.84, ring_h + 2, align=MIN)
    clip = hook + ring
    return Pos(0, 0, p.rim_drop) * clip  # sit on the bed


def print_orientation(p: Params, parts: dict) -> dict:
    out = dict(parts)
    # Lid prints face-down
    out["lid"] = Pos(0, p.outer_w, p.outer_h + p.lid_t) * Rot(180, 0, 0) * parts["lid"]
    return out


# ---------------------------------------------------------------- previews
def render_previews(p: Params, parts: dict, outdir: Path):
    import numpy as np
    import pyvista as pv

    pv.OFF_SCREEN = True

    def mesh(shape, tol=0.08):
        verts, tris = shape.tessellate(tol, 0.3)
        v = np.array([(q.X, q.Y, q.Z) for q in verts])
        f = np.hstack([[3, *t] for t in tris])
        return pv.PolyData(v, f)

    def shot(name, items, cam, zoom=1.0):
        pl = pv.Plotter(off_screen=True, window_size=(1600, 1100))
        pl.set_background("#f4f6f8")
        for shp, color in items:
            pl.add_mesh(mesh(shp), color=color, smooth_shading=False, specular=0.25, ambient=0.18)
        pl.enable_anti_aliasing("ssaa")
        pl.camera_position = cam
        pl.camera.zoom(zoom)
        pl.screenshot(str(outdir / f"{name}.png"))
        pl.close()
        print(f"wrote previews/{name}.png")

    outdir.mkdir(exist_ok=True)
    ol, ow, oh = p.outer_l, p.outer_w, p.outer_h
    c = (ol / 2, ow / 2, oh / 2)
    lid_up = Pos(0, 0, 35) * parts["lid"]
    gasket_up = Pos(0, 0, oh + 18) * parts["gasket"]
    # Exploded assembly, looking at the connector wall and lid
    shot("assembly", [(parts["box"], "#2e7d6b"), (lid_up, "#c0392b"), (gasket_up, "#222222")],
         [(c[0] - 120, c[1] - 260, c[2] + 230), (c[0], c[1], c[2] + 20), (0, 0, 1)], 1.15)
    # Connector wall close-up
    shot("box-connectors", [(parts["box"], "#2e7d6b")],
         [(c[0] - 40, c[1] - 260, c[2] + 60), c, (0, 0, 1)], 1.3)
    # Interior from above the open box
    shot("box-interior", [(parts["box"], "#2e7d6b")],
         [(c[0] + 10, c[1] - 120, c[2] + 260), c, (0, 0, 1)], 1.2)
    # Lid front
    shot("lid-front", [(parts["lid"], "#c0392b")],
         [(c[0], c[1] - 90, oh + 260), (c[0], c[1], oh), (0, 1, 0)], 1.25)
    # Lid underside
    shot("lid-underside", [(parts["lid"], "#c0392b")],
         [(c[0], c[1] - 90, oh - 260), (c[0], c[1], oh), (0, 1, 0)], 1.25)
    shot("tube-clip", [(parts["tube_clip"], "#2e7d6b")], [(-70, -90, 80), (-5, 6, 10), (0, 0, 1)], 1.6)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true", help="render PNG previews")
    args = ap.parse_args()

    p = Params()
    parts = {
        "box": make_box(p),
        "lid": make_lid(p),
        "gasket": make_gasket(p),
        "tube_clip": make_tube_clip(p),
    }
    for name, shp in parts.items():
        assert shp.is_valid, f"{name} is not a valid solid"
        print(f"{name:10s} volume {shp.volume / 1000:7.1f} cm³  bbox {tuple(round(v, 1) for v in shp.bounding_box().size)}")

    out = HERE / "out"
    out.mkdir(exist_ok=True)
    printable = print_orientation(p, parts)
    for name, shp in printable.items():
        export_stl(shp, out / f"{name}.stl", tolerance=0.02, angular_tolerance=0.1)
        m = Mesher()
        m.add_shape(shp, linear_deflection=0.02, angular_deflection=0.1)
        m.write(out / f"{name}.3mf")
    asm = Compound(children=[parts["box"], Pos(0, 0, 0) * parts["lid"], parts["gasket"].moved(Location((0, 0, p.outer_h)))])
    export_step(asm, out / "assembly.step")
    print(f"wrote {out}/ (stl, 3mf, step)")

    if args.preview:
        render_previews(p, parts, HERE / "previews")


if __name__ == "__main__":
    main()
