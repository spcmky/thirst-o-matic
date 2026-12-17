"""Thirst-O-Matic (Christmas tree watering controller) - parametric enclosures (build123d).

The controller box sits behind the tree. The lid carries the 16x2 LCD, status
LED and button; every cable enters through the BOTTOM wall on a locking GX12
panel connector. Everything is screwed down: no glue.

Parts:
    box             controller base: standoffs, module bays, connectors   (PLA)
    lid             LCD window, LED + button panel board posts            (PLA)
    gasket          optional lid seal                                     (TPU)
    button_cap      plunger for the 6x6 tact switch                       (PLA)
    speaker_box     sealed box for the Dayton DMA105-8                    (PLA)
    speaker_baffle  front panel the driver screws into                    (PLA)
    speaker_grille  protective grille, held by the driver screws          (PLA)
    tube_clip       holds the pump tube on the tree-stand rim             (PLA)
    probe_hanger    hangs the soil probe in the bucket (capacitive mode)  (PLA)
    fit_test        hole-fit coupon: GX12, DC jack, inserts, M2/M2.5 pilots, LED, button  (PLA)

Sizes marked MEASURE are placeholders: check yours with calipers, edit Params,
rebuild. use_inserts=True sizes holes for M3 heat-set inserts; False sizes them
for M3 screws threaded straight into the plastic.

Run:  ./build.sh   -> out/*.stl, out/*.3mf, out/*.step, previews/*.png

Print: Bambu A1, 0.4 mm nozzle, 0.2 mm layers, 4 walls, 25% gyroid, black PLA.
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
    Circle,
    chamfer,
    Compound,
    Cone,
    Cylinder,
    Mesher,
    Part,
    Plane,
    Pos,
    Rectangle,
    RectangleRounded,
    Rot,
    Sphere,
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
    # ---- Controller box (X = length, Y = width with the connector wall at Y=0, Z = depth)
    inner_l: float = 190
    inner_w: float = 130
    inner_h: float = 56
    wall: float = 2.6
    floor_t: float = 2.4
    corner_r: float = 6
    bed_chamfer: float = 0.8      # 45-degree edge on bed-side faces: hides elephant foot
    lead_in: float = 0.5          # chamfer at hole mouths: inserts/screws start straight

    # Lid
    lid_t: float = 3.5
    lip_h: float = 4
    lip_t: float = 1.6
    fit: float = 0.3
    gasket_w: float = 1.8
    gasket_d: float = 1.2

    # Screws
    use_inserts: bool = True
    boss_d: float = 9
    insert_d: float = 4.0         # M3 heat-set insert hole
    insert_depth: float = 6
    self_tap_d: float = 2.6       # M3 screw straight into PLA
    m2_pilot: float = 1.6         # M2 screw straight into PLA (pick from fit_test: 1.5 / 1.6 / 1.8)
    m25_pilot: float = 2.1        # M2.5 screw straight into PLA (fit_test: 2.0 / 2.2)
    screw_clear: float = 3.4
    screw_head_d: float = 6.5
    screw_head_h: float = 1.8
    standoff_h: float = 6
    standoff_d: float = 7

    # Boards with mounting holes: ((l, w), hole inset, (x, y) inner coords)
    esp_board: tuple = ((72, 56), 3.8, (4, 59))      # Lonely Binary S3 terminal board: measured 2026-12-16 (4.8 mm holes, 1.4 mm from edges)
    # Relay and perfboards take M2.5 / M2 screws straight into the standoff (their holes are too small for M3)
    relay: tuple = ((50, 26), 2.8, (132, 94))        # AEDIKO 1-ch relay: measured 2026-12-16 (3 mm holes, 1.3 mm from edges): M2.5
    aux_board: tuple = ((70, 50), 2.55, (78, 26))    # 7x5 cm perfboard: 2.7 mm holes 1.2 mm from edges (measured 2026-12-16): M2.5
    buck_board: tuple = ((40, 60), 3.2, (149.5, 24)) # 4x6 cm perfboard carrying U2 + U3 on pins: 2 mm holes 2.2 mm from edges (measured 2026-12-16): M2
    buck_size: tuple = (17.2, 22)                     # MP1584 module (x, y on the carrier), measured 2026-12-16; IN end faces the connector wall

    # U4 MAX98357A amp: screwed down by its own 2 holes on the speaker-terminal edge (+X). A plain rest post
    # under the header edge (-X, towards the S3) stops the board flexing when the Dupont plug goes on.
    amp_board: tuple = ((17.75, 18.75), (2.65, 2.45), (92, 100))   # (l, w), hole centre inset from the +X corners, (x, y): measured 2026-12-16 (2.7 mm holes, 1.3 / 1.1 mm from the edges): M2.5
    amp_standoff_d: float = 5.5
    amp_rest_d: float = 4.0

    # Bottom-wall connectors, left to right: (label, hole diameter)
    # GX12 panel socket 12 mm; panel DC jack ~11 mm (MEASURE yours)
    connectors: list = field(default_factory=lambda: [
        ("PUMP", 12.2), ("LEAK", 12.2), ("STAND", 12.2), ("BUCKET", 12.2), ("SPKR", 12.2), ("12V", 11.2)])
    conn_pitch: float = 30        # 6 connectors; GX12 nuts are ~16 mm across
    conn_h: float = 30            # hole centre above the floor
    weep_hole_d: float = 2.2

    # Lid: 4.0" ST7796S + FT6336U module, landscape, pin header to the right (+X).
    # Measured 2026-12-15 except PCB height, X hole spacing and glass height (still MEASURE).
    lcd_at: tuple = (64, 78)       # PCB centre, inner coords
    lcd_pcb: tuple = (108, 60.1)   # PCB outline: W measured 2026-12-15, H 2026-12-16
    lcd_holes: tuple = (101, 54.6) # M3 hole spacing, centres: Y measured 2026-12-15 (3 mm holes), X 2026-12-16
    lcd_post_d: float = 4.0        # slim posts: holes sit right beside the glass
    lcd_bezel: tuple = (95, 60.1)  # glass + touch outline in a 1 mm recess: W measured 2026-12-15; H = PCB height (2026-12-16)
    lcd_window: tuple = (84.5, 56.7)  # 83.5 x 55.7 active area + 0.5 mm each side
    lcd_bezel_h: float = 5.3       # PCB front to glass front (measured 2026-12-15)
    lcd_win_dx: float = -0.3       # glass offset from PCB centre, away from the header: gaps L 6.4 / R 7.0 (measured)
    lcd_win_dy: float = 0
    name_dy: float = -42           # "THIRST-O-MATIC" below the screen
    flake_at: tuple = (158, 106)   # snowflake above the status LED

    # Lid: LED + button on a small perfboard behind the lid
    led_d: float = 5.2
    led_at: tuple = (158, 73.4)    # 10 perfboard holes (25.4 mm) above the button
    button_d: float = 12.5         # lid hole for the 12 mm button cap
    button_flange_d: float = 16    # cap flange under the lid: can't pass the hole
    button_proud: float = 1.5      # cap top above the lid face
    button_collar: tuple = (15.5, 0.8)   # recessed ring in the lid face around the cap: (diameter, depth)
    button_dish: float = 0.6       # depth of the finger bowl on the cap top
    tact_h: float = 4.25           # 6x6 tact switch, board to stem top (measured 2026-12-16)
    tact_stem_d: float = 3.46      # round stem (measured 2026-12-16); the cap's 10 mm flange covers it
    button_at: tuple = (158, 48)
    # Lid board: 4x6 cm perfboard, 60 x 40 mm, 2 mm corner holes 2.2 mm from the edges (measured 2026-12-16).
    # Its 20 x 14 hole grid is assumed centred (MEASURE). SW1 sits on row 2 and LED1 on row 12, both in the
    # middle column (perfboard-lid.svg), so the board's place follows from button_at; two diagonal corner
    # holes take M2 x 8 into the lid posts.
    lid_board: tuple = ((60, 40), 3.2)
    panel_post_h: float = 8

    # Mounting ears
    ear_l: float = 14
    ear_w: float = 30
    ear_t: float = 4
    ear_hole: float = 4.5

    # ---- Speaker box for Dayton DMA105-8 (measured with calipers 2026-12-12)
    spk_frame: float = 104          # square frame, outer edge
    spk_hole_inset: float = 6.75    # 90.5 mm square pattern: 83.7 mm between 6.8 mm counterbore inner edges + 6.8
    spk_hole_d: float = 3.8         # through hole (counterbored 6.8 x 2.4 on the frame)
    spk_deck_t: float = 3.6         # frame thickness
    spk_gasket_t: float = 1.5       # foam gasket already on the frame
    spk_basket_h: float = 38        # behind the deck; total height 50
    spk_magnet_d: float = 35        # back of the basket (clearance check only)
    spk_front_clear: float = 6      # frame top to underside of grille bars: ~2 mm surround + 4 mm travel
    spk_cutout_d: float = 97.5      # basket 96.8 (104 - 2 x 3.6) + clearance
    spk_outer: tuple = (140, 140, 120)  # W, H, D including baffle
    spk_wall: float = 3.0
    spk_baffle_t: float = 6

    # ---- Accessories
    tube_od: float = 8            # kit vinyl tube (MEASURE)
    rim_t: float = 4
    rim_drop: float = 18
    clip_w: float = 12
    bucket_rim_t: float = 5
    bucket_rim_drop: float = 20
    hanger_len: float = 150
    hanger_w: float = 24
    # Tube anchor: push pin through a 1/4" hole drilled in the stand's top lip + velcro strap
    anchor_hole: float = 6.35     # 1/4" drill
    stand_lip_t: float = 3.0      # plastic lip thickness at the hole (MEASURE)
    strap_w: float = 12           # velcro cable strap width

    # ---- derived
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
    def screw_hole(self):
        return (self.insert_d, self.insert_depth) if self.use_inserts else (self.self_tap_d, self.insert_depth + 2)

    @property
    def boss_xy(self):
        c = self.wall + self.boss_d / 2 - 0.5
        return [(c, c), (self.outer_l - c, c), (c, self.outer_w - c), (self.outer_l - c, self.outer_w - c)]

    def inner(self, x, y):
        return (self.wall + x, self.wall + y)

    def holed_boards(self, insert_hole):
        """(board, screw hole, standoff diameter): S3 on M3 inserts, the rest M2.5 / M2 self-tapped."""
        return ((self.esp_board, insert_hole, self.standoff_d), (self.relay, self.m25_pilot, 6.0),
                (self.aux_board, self.m25_pilot, 6.0), (self.buck_board, self.m2_pilot, 5.5))

    def board_holes(self, board):
        (l, w), i, (x, y) = board
        x0, y0 = self.inner(x, y)
        return [(x0 + a, y0 + b) for a in (i, l - i) for b in (i, w - i)]

    def connector_x(self):
        n = len(self.connectors)
        x0 = self.outer_l / 2 - (n - 1) * self.conn_pitch / 2
        return [x0 + i * self.conn_pitch for i in range(n)]

    def amp_holes(self):
        """The amp's two screw holes, both on its speaker-terminal (+X) edge."""
        (l, w), (ix, iy), at = self.amp_board
        x0, y0 = self.inner(*at)
        return [(x0 + l - ix, y0 + iy), (x0 + l - ix, y0 + w - iy)]

    def amp_rest(self):
        """Rest post under the header edge, inboard of the header's solder joints."""
        (l, w), _, at = self.amp_board
        x0, y0 = self.inner(*at)
        return (x0 + 5, y0 + w / 2)

    def bucks(self):
        """U3 (logic, nearer the main board) and U2 (pump) side by side, centred on the carrier (inner coords)."""
        (l, w), _, (x, y) = self.buck_board
        bl, bw = self.buck_size
        gap = (l - 2 * bl) / 3
        y0 = y + (w - bw) / 2
        return [("U3 LOGIC", (x + gap, y0)), ("U2 PUMP", (x + 2 * gap + bl, y0))]

    @property
    def lid_board_at(self):
        """Lid board's lower-left corner (inner coords), placed so SW1 and LED1 meet their lid holes."""
        (l, w), _ = self.lid_board
        row_margin = (w - 13 * 2.54) / 2          # 14 rows, centred
        bx, by = self.button_at
        return (bx - l / 2, by - (row_margin + 2 * 2.54))

    @property
    def panel_posts(self):
        """Two diagonal corner holes of the lid board (inner coords)."""
        (l, w), i = self.lid_board
        x0, y0 = self.lid_board_at
        return ((x0 + i, y0 + i), (x0 + l - i, y0 + w - i))


# ---------------------------------------------------------------- helpers
def rounded_block(l, w, h, r, at=(0, 0, 0)) -> Part:
    b = Box(l, w, h, align=MIN)
    b = fillet(b.edges().filter_by(Axis.Z), r)
    return Pos(*at) * b


def teardrop_y(d: float, length: float) -> Part:
    """Hole along Y, 45-degree point toward +Z (prints without support)."""
    sk = Circle(d / 2) + Rot(0, 0, 45) * Rectangle(d / 2, d / 2, align=(Align.MIN, Align.MIN))
    return extrude(Plane.XZ.offset(-length / 2) * sk, amount=length)


def lead_in_cone(x: float, y: float, z_top: float, d: float, c: float) -> Part:
    """45-degree countersink of depth c at the mouth of a vertical hole ending at z_top."""
    return Pos(x, y, z_top - c) * Cone(d / 2, d / 2 + c + 0.01, c + 0.01, align=CBOT)


def engraving(text: str, size: float, plane: Plane, depth=0.8) -> Part:
    return extrude(plane.offset(-depth) * Text(text, size), amount=depth + 0.1)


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
    cx, cy = p.outer_l / 2, p.outer_w / 2
    outer = RectangleRounded(p.outer_l - 2 * a, p.outer_w - 2 * a, p.corner_r - a)
    inner = RectangleRounded(p.outer_l - 2 * b, p.outer_w - 2 * b, p.corner_r - b)
    return Pos(cx, cy, z) * extrude(outer - inner, amount=h)


def standoff(x, y, base_z, h, d, hole_d) -> tuple[Part, Part]:
    return (Pos(x, y, 0) * Cylinder(d / 2, base_z + h, align=CBOT),
            Pos(x, y, base_z) * Cylinder(hole_d / 2, h + 1, align=CBOT))


# ---------------------------------------------------------------- controller
def make_box(p: Params) -> Part:
    ol, ow, oh = p.outer_l, p.outer_w, p.outer_h
    hole_d, hole_depth = p.screw_hole

    shell = rounded_block(ol, ow, oh, p.corner_r)
    shell = chamfer(shell.faces().sort_by(Axis.Z)[0].edges(), p.bed_chamfer)
    box = shell - rounded_block(p.inner_l, p.inner_w, p.inner_h + 1, p.corner_r - p.wall, (p.wall, p.wall, p.floor_t))

    cuts = []
    for x, y in p.boss_xy:
        box += Pos(x, y, 0) * Cylinder(p.boss_d / 2, oh, align=CBOT)
        cuts.append(Pos(x, y, oh - hole_depth) * Cylinder(hole_d / 2, hole_depth + 1, align=CBOT))
        cuts.append(lead_in_cone(x, y, oh, hole_d, p.lead_in))

    # Standoffs for boards with holes: S3 on M3 inserts, the rest self-tapped M2.5 / M2
    for board, d, post_d in p.holed_boards(hole_d):
        for x, y in p.board_holes(board):
            add, cut = standoff(x, y, p.floor_t, p.standoff_h, post_d, d)
            box += add
            cuts.append(cut)
            cuts.append(lead_in_cone(x, y, p.floor_t + p.standoff_h, d, p.lead_in))

    # U4 amp: 2 self-tap standoffs on the terminal edge, plain rest post under the header edge
    for x, y in p.amp_holes():
        add, cut = standoff(x, y, p.floor_t, p.standoff_h, p.amp_standoff_d, p.m25_pilot)
        box += add
        cuts.append(cut)
        cuts.append(lead_in_cone(x, y, p.floor_t + p.standoff_h, p.m25_pilot, p.lead_in))
    rx, ry = p.amp_rest()
    box += Pos(rx, ry, 0) * Cylinder(p.amp_rest_d / 2, p.floor_t + p.standoff_h, align=CBOT)

    # Zip-tie anchors behind each connector (tunnel along X)
    for x in p.connector_x():
        ax, ay = x - 6, p.wall + 10
        box += Pos(ax, ay, 0) * Box(12, 6, p.floor_t + 4, align=MIN)
        cuts.append(Pos(ax - 1, ay + 1.2, p.floor_t) * Box(14, 3.6, 2.2, align=MIN))

    # Mounting ears on the left/right sides, flush with the back
    for side in (0, 1):
        x = ol - 2 if side else -p.ear_l
        ear = Pos(x, ow / 2 - p.ear_w / 2, 0) * Box(p.ear_l + 2, p.ear_w, p.ear_t, align=MIN)
        tip = ol + p.ear_l if side else -p.ear_l
        ear = fillet(ear.edges().filter_by(Axis.Z).filter_by_position(Axis.X, tip - 0.1, tip + 0.1), 6)
        hx = ol + p.ear_l * 0.5 if side else -p.ear_l * 0.5
        ear -= Pos(hx, ow / 2, -1) * Cylinder(p.ear_hole / 2, p.ear_t + 2, align=CBOT)
        ear -= Pos(hx, ow / 2, p.ear_t - 1.6) * Cone(p.ear_hole / 2, p.ear_hole / 2 + 2, 1.61, align=CBOT)
        box += ear

    for c in cuts:
        box -= c

    # Connector holes + labels on the bottom (Y=0) wall, weep hole
    cz = p.floor_t + p.conn_h
    for x, (label, d) in zip(p.connector_x(), p.connectors):
        box -= Pos(x, p.wall / 2, cz) * teardrop_y(d, p.wall + 2)
        box -= engraving(label, 4, Plane(origin=(x, 0, cz + d / 2 + 6), x_dir=(1, 0, 0), z_dir=(0, -1, 0)))
    box -= Pos(p.wall + 12, p.wall / 2, p.floor_t + p.weep_hole_d / 2 + 0.4) * Rot(90, 0, 0) * Cylinder(p.weep_hole_d / 2, p.wall + 2)

    # Floor labels, back label
    (al, aw), _, aat = p.amp_board
    ax0, ay0 = p.inner(*aat)
    box -= engraving("U4 AMP", 3, Plane(origin=(ax0 + al / 2, ay0 - 5, p.floor_t), x_dir=(1, 0, 0), z_dir=(0, 0, 1)), 0.4)
    back = Plane(origin=(ol / 2, ow / 2, 0), x_dir=(-1, 0, 0), z_dir=(0, 0, -1))
    box -= engraving("THIRST-O-MATIC v3.2", 7, back)
    return box


def make_lid(p: Params) -> Part:
    """Lid in its assembled position (sits on top of the box)."""
    ol, ow, oh, w = p.outer_l, p.outer_w, p.outer_h, p.wall
    top = oh + p.lid_t

    lid = rounded_block(ol, ow, p.lid_t, p.corner_r, (0, 0, oh))
    lid = chamfer(lid.faces().sort_by(Axis.Z)[-1].edges(), p.bed_chamfer)   # top prints face-down

    in_l, in_w = p.inner_l - 2 * p.fit, p.inner_w - 2 * p.fit
    in_r = p.corner_r - w - p.fit
    lip = rounded_block(in_l, in_w, p.lip_h + 0.01, in_r, (w + p.fit, w + p.fit, oh - p.lip_h))
    lip -= rounded_block(in_l - 2 * p.lip_t, in_w - 2 * p.lip_t, p.lip_h + 2, in_r - p.lip_t,
                         (w + p.fit + p.lip_t, w + p.fit + p.lip_t, oh - p.lip_h - 1))
    lip = chamfer(lip.faces().sort_by(Axis.Z)[0].edges(), 0.6)   # lead-in: lid drops into the box
    lid += lip

    # LCD posts: PCB screws to them, bezel presses into a 1 mm recess
    lx, ly = p.inner(*p.lcd_at)
    post_h = p.lcd_bezel_h - 1.0
    hx, hy = p.lcd_holes
    lcd_posts = [(lx + sx * hx / 2, ly + sy * hy / 2) for sx in (-1, 1) for sy in (-1, 1)]
    for x, y in lcd_posts:
        lid += Pos(x, y, oh - post_h) * Cylinder(p.lcd_post_d / 2, post_h + 0.01, align=CBOT)
    for px, py in p.panel_posts:
        x, y = p.inner(px, py)
        lid += Pos(x, y, oh - p.panel_post_h) * Cylinder(3, p.panel_post_h + 0.01, align=CBOT)

    for x, y in p.boss_xy:
        lid -= Pos(x, y, oh - p.lip_h - 1) * Cylinder(p.boss_d / 2 + p.fit, p.lip_h + 1, align=CBOT)
        lid -= Pos(x, y, oh - 1) * Cylinder(p.screw_clear / 2, p.lid_t + 2, align=CBOT)
        lid -= Pos(x, y, top - p.screw_head_h) * Cylinder(p.screw_head_d / 2, p.screw_head_h + 1, align=CBOT)

    a, b = w / 2 - p.gasket_w / 2, w / 2 + p.gasket_w / 2
    lid -= gasket_ring(p, a, b, p.gasket_d, oh - 0.01)

    # LCD bezel recess + window + post pilots
    bw, bh = p.lcd_bezel
    wx, wy = lx + p.lcd_win_dx, ly + p.lcd_win_dy
    lid -= Pos(wx, wy, oh - 0.01) * Box(bw + 0.6, bh + 0.6, 1.0, align=CBOT)
    ww, wh = p.lcd_window
    lid -= Pos(wx, wy, oh - 1) * Box(ww, wh, p.lid_t + 2, align=CBOT)
    for x, y in lcd_posts:
        lid -= Pos(x, y, oh - post_h - 1) * Cylinder(p.self_tap_d / 2, post_h, align=CBOT)
    for px, py in p.panel_posts:
        x, y = p.inner(px, py)
        lid -= Pos(x, y, oh - p.panel_post_h - 1) * Cylinder(p.m2_pilot / 2, p.panel_post_h, align=CBOT)

    led = p.inner(*p.led_at)
    btn = p.inner(*p.button_at)
    lid -= Pos(*led, oh - 1) * Cylinder(p.led_d / 2, p.lid_t + 2, align=CBOT)
    lid -= Pos(*btn, oh - 1) * Cylinder(p.button_d / 2, p.lid_t + 2, align=CBOT)
    # Front bevels: clean edges on the window, LED and button
    lid -= Pos(wx, wy, top - 0.8) * extrude(Rectangle(ww, wh), amount=0.81, taper=-45)
    lid -= lead_in_cone(*led, top, p.led_d, 0.6)
    cd, ch = p.button_collar
    lid -= Pos(*btn, top - ch) * Cylinder(cd / 2, ch + 0.01, align=CBOT)

    def face_at(x, y):
        return Plane(origin=(x, y, top), x_dir=(1, 0, 0), z_dir=(0, 0, 1))

    lid -= engraving("THIRST-O-MATIC", 8, face_at(wx, ly + p.name_dy))
    fx, fy = p.inner(*p.flake_at)
    lid -= extrude(Plane.XY.offset(top - 0.6) * (Pos(fx, fy) * snowflake(8)), amount=0.7)
    lid -= engraving("STATUS", 3.4, face_at(led[0], led[1] + 7))
    lid -= engraving("TAP NEXT / HOLD RESET", 3.0, face_at(btn[0] - 4, btn[1] - p.button_collar[0] / 2 - 5))
    return lid


def make_gasket(p: Params) -> Part:
    a, b = p.wall / 2 - p.gasket_w / 2 + 0.15, p.wall / 2 + p.gasket_w / 2 - 0.15
    return gasket_ring(p, a, b, p.gasket_d + 0.6, 0)


def make_button_cap(p: Params) -> Part:
    """Plunger through the lid; flange inside stops it falling out.
    Flat bottom rests on the tact stem (tact_h above the panel board); the top then stands button_proud
    above the lid face, with a rounded edge and a shallow finger bowl.
    No centring socket: the stem only stands ~0.75 mm above the switch body, so a socket would bottom
    on the body and the switch could never be pressed. Print top up at 0.12 mm layers for a smooth bowl."""
    shaft_len = p.lid_t + p.button_proud + (p.panel_post_h - p.tact_h)
    r = p.button_d / 2 - 0.25
    cap = Cylinder(p.button_flange_d / 2, 1.2, align=CBOT) + Cylinder(r, shaft_len, align=CBOT)
    cap = fillet(cap.faces().sort_by(Axis.Z)[-1].edges(), 1.2)
    chord = r - 1.2                              # bowl spans the flat inside the rounded edge
    R = (chord ** 2 + p.button_dish ** 2) / (2 * p.button_dish)
    return cap - Pos(0, 0, shaft_len - p.button_dish + R) * Sphere(R)


# ---------------------------------------------------------------- speaker
def spk_screw_xy(p: Params):
    W, H, _ = p.spk_outer
    cx, cy = W / 2, H / 2
    o = p.spk_frame / 2 - p.spk_hole_inset
    return [(cx + sx * o, cy + sy * o) for sx in (-1, 1) for sy in (-1, 1)]


def make_speaker_box(p: Params) -> Part:
    """Open-front sealed box; baffle screws on. GX12 socket in the back.
    Prints back-down (open face up), no supports."""
    W, H, D = p.spk_outer
    t = p.spk_wall
    depth = D - p.spk_baffle_t
    box = rounded_block(W, H, depth, 8)
    box -= rounded_block(W - 2 * t, H - 2 * t, depth, 8 - t, (t, t, t))
    hole_d, hole_depth = p.screw_hole
    for x in (t + 5, W - t - 5):
        for y in (t + 5, H - t - 5):
            box += Pos(x, y, 0) * Cylinder(5, depth, align=CBOT)
            box -= Pos(x, y, depth - hole_depth) * Cylinder(hole_d / 2, hole_depth + 1, align=CBOT)
    box -= Pos(W / 2, H * 0.25, -1) * Cylinder(12.2 / 2, t + 2, align=CBOT)
    for fx in (18, W - 18):
        for fz in (18, depth - 18):
            box += Pos(fx, 0.01, fz) * Rot(90, 0, 0) * Cylinder(6, 1.5, align=CBOT)
    box -= engraving("SPKR", 5, Plane(origin=(W / 2, H * 0.25 + 12, 0), x_dir=(-1, 0, 0), z_dir=(0, 0, -1)))
    return box


def make_speaker_baffle(p: Params) -> Part:
    W, H, D = p.spk_outer
    t = p.spk_wall
    z0 = D - p.spk_baffle_t
    baffle = Pos(0, 0, z0) * rounded_block(W, H, p.spk_baffle_t, 8)
    baffle -= Pos(W / 2, H / 2, z0 - 1) * Cylinder(p.spk_cutout_d / 2, p.spk_baffle_t + 2, align=CBOT)
    for x, y in spk_screw_xy(p):
        baffle -= Pos(x, y, z0 - 1) * Cylinder(p.self_tap_d / 2, p.spk_baffle_t + 2, align=CBOT)
    assert p.spk_outer[2] - p.spk_baffle_t - p.spk_wall > p.spk_basket_h + 5, "box too shallow for the basket"
    for x in (t + 5, W - t - 5):
        for y in (t + 5, H - t - 5):
            baffle -= Pos(x, y, z0 - 1) * Cylinder(p.screw_clear / 2, p.spk_baffle_t + 2, align=CBOT)
            baffle -= Pos(x, y, D - p.screw_head_h) * Cylinder(p.screw_head_d / 2, p.screw_head_h + 1, align=CBOT)
    return baffle


def make_speaker_grille(p: Params) -> Part:
    """Square spacer ring over the driver's frame, bars raised clear of the cone and surround.
    Held by the driver screws."""
    W, H, D = p.spk_outer
    cx, cy = W / 2, H / 2
    side = p.spk_frame + 4
    bar_t, h = 2.4, p.spk_front_clear + 2.4
    plate = Pos(cx, cy, D) * rounded_block(side, side, h, 6, (-side / 2, -side / 2, 0))
    g = plate - Pos(cx, cy, D - 1) * Cylinder(p.spk_cutout_d / 2 - 1, h + 2, align=CBOT)
    for i in range(-4, 5):
        g += Pos(cx + i * 10, cy, D + h - bar_t) * Box(2.2, side, bar_t, align=CBOT)
    g = g & plate
    for x, y in spk_screw_xy(p):
        g -= Pos(x, y, D - 1) * Cylinder(p.screw_clear / 2, h + 2, align=CBOT)
    return g


# ---------------------------------------------------------------- accessories
def make_tube_clip(p: Params) -> Part:
    """Hooks over the stand rim; a vertical C-ring holds the tube pointing down."""
    t, w = 2.4, p.clip_w
    hook = Pos(-t, 0, -p.rim_drop) * Box(p.rim_t + 2 * t, w, p.rim_drop + t, align=MIN)
    hook -= Pos(0, -1, -p.rim_drop - 1) * Box(p.rim_t, w + 2, p.rim_drop + 1, align=MIN)
    r_out, r_in = p.tube_od / 2 + t, p.tube_od / 2
    cx, cy = -t - r_in, w / 2
    ring_h = p.rim_drop + t
    ring = Pos(cx, cy, t - ring_h) * (Cylinder(r_out, ring_h, align=CBOT) - Cylinder(r_in, ring_h, align=CBOT))
    ring -= Pos(cx - r_out - 1, cy - p.tube_od * 0.42, t - ring_h - 1) * Box(r_out + 1, p.tube_od * 0.84, ring_h + 2, align=MIN)
    return Pos(0, 0, p.rim_drop) * (hook + ring)


def make_probe_hanger(p: Params) -> Part:
    """Bucket-rim hook with a strip down the inside wall; probe zip-tied at the foot."""
    t, w, L = 3.0, p.hanger_w, p.hanger_len
    rim, drop = p.bucket_rim_t, p.bucket_rim_drop
    prof = Pos(-t, 0) * Rectangle(rim + 2 * t, t, align=(Align.MIN, Align.MIN))
    prof += Pos(rim, -drop) * Rectangle(t, drop + t, align=(Align.MIN, Align.MIN))
    prof += Pos(-t, -L) * Rectangle(t, L + t, align=(Align.MIN, Align.MIN))
    hanger = extrude(Plane.XZ * prof, amount=-w)
    for z in (-L + 12, -L + 38):
        hanger -= Pos(-t - 1, w / 2 - 6.5, z) * Box(t + 2, 3.6, 1.8, align=MIN)
        hanger -= Pos(-t - 1, w / 2 + 2.9, z) * Box(t + 2, 3.6, 1.8, align=MIN)
    return hanger


def make_tube_anchor(p: Params) -> Part:
    """Push pin for a 1/4" hole in the tree stand's top lip. The head sits on the lip;
    a velcro cable strap threads through both slots and wraps over the tube.
    Prints head-down, pin up, no supports."""
    head_t, hl, hw = 3.0, 30 + 2 * p.strap_w / 2, p.strap_w + 8
    head = extrude(RectangleRounded(hl, hw, 4), amount=head_t)
    head = chamfer(head.faces().sort_by(Axis.Z)[0].edges(), 0.6)        # bed side
    slot_l, slot_w = p.strap_w + 1.5, 3.2
    for sx in (-1, 1):
        head -= Pos(sx * (hl / 2 - 6), 0, -1) * Box(slot_w, slot_l, head_t + 2, align=CBOT)

    shank_d = p.anchor_hole - 0.35
    grip = p.stand_lip_t + 0.3
    barb_d, barb_h = p.anchor_hole + 1.2, 4.5
    pin = Pos(0, 0, head_t) * Cylinder(shank_d / 2, grip, align=CBOT)
    pin += Pos(0, 0, head_t + grip) * Cone(barb_d / 2, shank_d / 2 - 0.9, barb_h, align=CBOT)
    pin += Pos(0, 0, head_t - 0.01) * Cone(shank_d / 2 + 1.5, shank_d / 2, 1.5, align=CBOT)  # root fillet
    # Split so the barb squeezes through the hole, then springs out under the lip
    slot = 1.8
    pin -= Pos(0, 0, head_t + 1.2) * Box(slot, barb_d + 2, grip + barb_h, align=CBOT)
    return head + pin


def make_fit_test(p: Params) -> Part:
    """Small coupon to check hole fits before the big prints.
    Wall (upright, like the box wall): GX12 12.0-12.6 and DC jack 10.8-12.0 teardrops.
    Plate: M3 insert bosses (I) 3.8/4.0/4.2, M3 self-tap bosses (S) 2.4/2.6/2.8,
    M2 pilots (M2) 1.5/1.6/1.8, M2.5 pilots (M25) 2.0/2.2, LED holes (L) 5.0/5.2/5.4, button hole (B).
    Pick the best fit and update Params (insert_d, self_tap_d, m2_pilot, m25_pilot, led_d, button_d)."""
    L, D, T = 240.0, 40.0, 1.6
    part = Box(L, D, T, align=MIN)
    part += Pos(0, D - p.wall, 0) * Box(L, p.wall, T + 21, align=MIN)

    def top(x, y):
        return Plane(origin=(x, y, T), x_dir=(1, 0, 0), z_dir=(0, 0, 1))

    wall_holes = [12.0, 12.2, 12.4, 12.6, 10.8, 11.2, 11.6, 12.0]
    for i, d in enumerate(wall_holes):
        x = 12 + i * 18
        part -= Pos(x, D - p.wall / 2, T + 12) * teardrop_y(d, p.wall + 2)
        part -= engraving(f"{d:.1f}", 3, top(x, 30), 0.6)
    part -= engraving("GX12", 3.5, top(39, 24), 0.6)
    part -= engraving("DC JACK", 3.5, top(111, 24), 0.6)

    plate = [("I", 3.8), ("I", 4.0), ("I", 4.2), ("S", 2.4), ("S", 2.6), ("S", 2.8),
             ("M2", 1.5), ("M2", 1.6), ("M2", 1.8), ("M25", 2.0), ("M25", 2.2),
             ("L", 5.0), ("L", 5.2), ("L", 5.4), ("B", p.button_d)]
    for i, (kind, d) in enumerate(plate):
        x = 10 + i * 14.4
        if kind in ("I", "S", "M2", "M25"):
            depth = p.insert_depth if kind == "I" else p.insert_depth + 2
            part += Pos(x, 10, T) * Cylinder(4.5, depth, align=CBOT)
            part -= Pos(x, 10, T + 0.6) * Cylinder(d / 2, depth, align=CBOT)
            part -= lead_in_cone(x, 10, T + depth, d, p.lead_in)
        else:   # lid-thickness pad so the button cap / LED fit is realistic
            part += Pos(x, 10, 0) * Cylinder(d / 2 + 2.5, p.lid_t, align=CBOT)
            part -= Pos(x, 10, -1) * Cylinder(d / 2, p.lid_t + 2, align=CBOT)
        name = {"M2": "M2 ", "M25": "M2.5 "}.get(kind, kind)
        part -= engraving(f"{name}{d:.1f}", 2.6, top(x, 18), 0.6)
    return part


# ---------------------------------------------------------------- output
def print_orientation(p: Params, parts: dict) -> dict:
    out = dict(parts)
    out["lid"] = Pos(0, p.outer_w, p.outer_h + p.lid_t) * Rot(180, 0, 0) * parts["lid"]
    W, H, D = p.spk_outer
    out["speaker_baffle"] = Pos(0, H, D) * Rot(180, 0, 0) * parts["speaker_baffle"]
    out["speaker_grille"] = Pos(0, 0, -D) * parts["speaker_grille"]
    out["probe_hanger"] = Rot(-90, 0, 0) * parts["probe_hanger"]
    return out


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
            pl.add_mesh(mesh(shp), color=color, smooth_shading=False, specular=0.25, ambient=0.25)
        pl.enable_anti_aliasing("ssaa")
        pl.camera_position = cam
        pl.camera.zoom(zoom)
        pl.screenshot(str(outdir / f"{name}.png"))
        pl.close()
        print(f"wrote previews/{name}.png")

    outdir.mkdir(exist_ok=True)
    for old in outdir.glob("*.png"):
        old.unlink()
    ol, ow, oh = p.outer_l, p.outer_w, p.outer_h
    c = (ol / 2, ow / 2, oh / 2)
    box_c, lid_c = "#3a3f44", "#2b2f33"   # black PLA, lightened so details read
    lid_up = Pos(0, 0, 45) * parts["lid"]
    shot("assembly", [(parts["box"], box_c), (lid_up, lid_c)],
         [(c[0] - 140, c[1] - 300, c[2] + 260), (c[0], c[1], c[2] + 25), (0, 0, 1)], 1.15)
    shot("box-connectors", [(parts["box"], box_c)],
         [(c[0] - 40, c[1] - 300, c[2] + 60), c, (0, 0, 1)], 0.95)
    shot("box-interior", [(parts["box"], box_c)],
         [(c[0], c[1] - 60, c[2] + 330), c, (0, 1, 0)], 1.25)
    shot("lid-front", [(parts["lid"], lid_c)],
         [(c[0], c[1] - 90, oh + 300), (c[0], c[1], oh), (0, 1, 0)], 1.25)
    shot("lid-underside", [(parts["lid"], lid_c)],
         [(c[0], c[1] - 90, oh - 300), (c[0], c[1], oh), (0, 1, 0)], 1.25)
    W, H, D = p.spk_outer
    sc = (W / 2, H / 2, D / 2)
    shot("speaker", [(parts["speaker_box"], box_c), (Pos(0, 0, 30) * parts["speaker_baffle"], lid_c),
                     (Pos(0, 0, 55) * parts["speaker_grille"], "#555b61")],
         [(sc[0] + 260, sc[1] - 300, sc[2] + 330), (sc[0], sc[1], sc[2] + 30), (0, 0, 1)], 1.1)
    shot("tube-clip", [(parts["tube_clip"], box_c)], [(-70, -90, 80), (-5, 6, 10), (0, 0, 1)], 1.6)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true", help="render PNG previews")
    args = ap.parse_args()

    p = Params()
    parts = {
        "box": make_box(p),
        "lid": make_lid(p),
        "gasket": make_gasket(p),
        "button_cap": make_button_cap(p),
        "speaker_box": make_speaker_box(p),
        "speaker_baffle": make_speaker_baffle(p),
        "speaker_grille": make_speaker_grille(p),
        "tube_clip": make_tube_clip(p),
        "probe_hanger": make_probe_hanger(p),
        "tube_anchor": make_tube_anchor(p),
        "fit_test": make_fit_test(p),
    }
    for name, shp in parts.items():
        assert shp.is_valid, f"{name} is not a valid solid"
        print(f"{name:15s} volume {shp.volume / 1000:7.1f} cm³  bbox {tuple(round(v, 1) for v in shp.bounding_box().size)}")

    out = HERE / "out"
    out.mkdir(exist_ok=True)
    for old in out.glob("*"):
        old.unlink()
    for name, shp in print_orientation(p, parts).items():
        export_stl(shp, out / f"{name}.stl", tolerance=0.02, angular_tolerance=0.1)
        m = Mesher()
        m.add_shape(shp, linear_deflection=0.02, angular_deflection=0.1)
        m.write(out / f"{name}.3mf")
    export_step(Compound(children=[parts["box"], parts["lid"]]), out / "controller.step")
    export_step(Compound(children=[parts["speaker_box"], parts["speaker_baffle"], parts["speaker_grille"]]), out / "speaker.step")
    print(f"wrote {out}/ (stl, 3mf, step)")

    if args.preview:
        render_previews(p, parts, HERE / "previews")


if __name__ == "__main__":
    main()
