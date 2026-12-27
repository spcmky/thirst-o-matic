#!/usr/bin/env python3
"""Insert maps: every heat-set insert in the controller box and its lid, with its size and its screw.

Writes insert-map-box.svg and insert-map-lid.svg next to this file. Hole positions and sizes come from
Params in enclosure.py. The screw lengths are set here, to match docs/parts.md.

Tutorial 4 redraws both maps every time it is built. To redraw them on their own:
    cd enclosure && uv run python ../docs/assembly/build_insert_map.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT / "enclosure"), str(ROOT / "docs/diagrams")]
from build_boards import Svg  # noqa: E402
from enclosure import Params  # noqa: E402

S = 5                                     # px per mm
W_PX = 1150
TOP = 60                                  # px above the outside of the box
INK, GREY, RED = "#111827", "#475569", "#b91c1c"
FILL = {"M3": "#fbbf24", "M2": "#e2e8f0"}
EDGE = {"M3": "#92400e", "M2": "#334155"}
SIZE = {"M3": "M3 × 4 × 5", "M2": "M2 × 4 × 3.2"}


class Map(Svg):
    """A box-sized drawing in inner coordinates (mm), connector wall at the bottom.
    mirror draws it flipped left to right: the lid seen from underneath."""

    def __init__(self, p: Params, legend_h, mirror=False):
        self.p, self.mirror = p, mirror
        self.left = (W_PX - p.outer_l * S) / 2
        self.bottom = TOP + p.outer_w * S
        self.h = self.bottom + legend_h
        self.count = {"M3": 0, "M2": 0}
        super().__init__(W_PX, self.h)

    def xy(self, x, y):
        x = self.p.inner_l - x if self.mirror else x
        return self.left + (x + self.p.wall) * S, self.bottom - (y + self.p.wall) * S

    def area(self, x, y, l, w, **style):
        """A rectangle from its lower-left corner (x, y) and size, in mm."""
        (xa, ya), (xb, yb) = self.xy(x, y), self.xy(x + l, y + w)
        self.rect(min(xa, xb), yb, l * S, ya - yb, **style)

    def label(self, x, y, rows, size=18, anchor="middle", color=INK, first="800"):
        """Rows of text starting at pixel (x, y). The first row is bold."""
        for i, r in enumerate(rows):
            self.text(x, y + i * (size + 3), r, size, anchor, first if i == 0 else "600", color)

    def insert(self, kind, at, screw, side, washer=False, lift=0):
        """One insert: a dot with its size, and the screw it takes beside it (side: +1 right, -1 left).
        lift moves a two-line label up, to keep it inside the board's outline."""
        x, y = self.xy(*at)
        self.circle(x, y, 17, fill=FILL[kind], stroke=EDGE[kind], sw=2.5)
        self.text(x, y + 6, kind, 16, "middle", "800", INK)
        tx, anchor = x + side * 22, "start" if side > 0 else "end"
        self.text(tx, y - lift + (0 if washer else 6), screw, 18, anchor, "800", INK)
        if washer:
            self.text(tx, y - lift + 17, "+ washer", 15, anchor, "600", GREY)
        self.count[kind] += 1

    def no_insert(self, x, y, r=11):
        """A hole or post that stays empty: a red cross at pixel (x, y)."""
        self.circle(x, y, r, fill="#ffffff", stroke=RED, sw=2)
        d = r * 0.6
        self.line([(x - d, y - d), (x + d, y + d)], RED, w=2.5)
        self.line([(x - d, y + d), (x + d, y - d)], RED, w=2.5)

    def legend(self, y, empty):
        p = self.p
        hole = {"M3": p.insert_d, "M2": p.m2_insert_d}
        for kind in ("M3", "M2"):
            if not self.count[kind]:
                continue
            self.circle(60, y, 17, fill=FILL[kind], stroke=EDGE[kind], sw=2.5)
            self.text(60, y + 6, kind, 16, "middle", "800", INK)
            self.text(88, y + 6, f"{self.count[kind]} × {kind} insert, size {SIZE[kind]}. Goes in the "
                      f"{hole[kind]:.1f} mm holes.", 19, "start", "800", INK)
            y += 42
        self.no_insert(60, y)
        self.text(88, y + 6, empty, 19, "start", "600", INK)
        self.text(88, y + 38, "The size beside each dot is the screw that goes in later.", 19, "start", "600", INK)

    def save(self, name):
        svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W_PX} {self.h:.0f}' "
               f"font-family='Helvetica, Arial, sans-serif'>"
               f"<rect width='{W_PX}' height='{self.h:.0f}' fill='#ffffff'/>{''.join(self.el)}</svg>")
        (HERE / name).write_text(svg)
        return svg


def corners(board):
    """The four corner holes of a board, as (x, y, side): side points from the hole into the board."""
    (l, w), i, (x, y) = board
    return [(x + dx, y + dy, 1 if dx == i else -1) for dx in (i, l - i) for dy in (i, w - i)]


def bosses(p: Params):
    return [(x - p.wall, y - p.wall) for x, y in p.boss_xy]


def box_map(p: Params) -> str:
    m = Map(p, legend_h=245)
    m.text(W_PX / 2, 32, "THE BOX, looking down into it. Connector wall at the bottom.", 21, "middle", "800", INK)

    # mounting ears, then the shell
    for x in (-p.wall - p.ear_l, p.inner_l + p.wall):
        m.area(x, p.inner_w / 2 - p.ear_w / 2, p.ear_l, p.ear_w, fill="#bbf7d0", stroke="#166534", sw=2, rx=8)
        ex, ey = m.xy(x + p.ear_l / 2, p.inner_w / 2)
        m.no_insert(ex, ey)
    m.area(-p.wall, -p.wall, p.outer_l, p.outer_w, fill="#4ade80", stroke="#166534", sw=2, rx=p.corner_r * S)
    m.area(0, 0, p.inner_l, p.inner_w, fill="#f0fdf4", stroke="#166534", sw=1.5, rx=(p.corner_r - p.wall) * S)

    for x, y in bosses(p):
        m.insert("M3", (x, y), "M3×6", 1 if x < p.inner_l / 2 else -1)
    lx, ly = m.xy(p.inner_l / 2, p.inner_w)
    m.text(lx, ly + 24, "4 corner posts: these hold the lid", 17, "middle", "600", GREY)

    for board, kind, name, washer, fill in (
            (p.esp_board, "M3", "S3 breakout", True, "#dbeafe"), (p.relay, "M2", "Relay", True, "#f3e8ff"),
            (p.aux_board, "M2", "Main board", False, "#fef9c3"), (p.buck_board, "M2", "Buck carrier", False, "#fef9c3")):
        (l, w), _, (x, y) = board
        m.area(x, y, l, w, fill=fill, stroke="#64748b", sw=1.5, rx=4)
        for hx, hy, side in corners(board):
            m.insert(kind, (hx, hy), f"{kind}×6", side, washer, lift=10 if washer and hy < y + w / 2 else 0)
        cx, cy = m.xy(x + l / 2, y + w / 2)
        m.label(cx, cy - 2, [name, f"4 × {kind} insert"], 20)

    # amp: two holes on one edge and a post that only props the board up
    (l, w), _, (x, y) = p.amp_board
    m.area(x, y, l, w, fill="#fee2e2", stroke="#64748b", sw=1.5, rx=4)
    for hx, hy in p.amp_holes():
        m.insert("M2", (hx - p.wall, hy - p.wall), "M2×6", 1)
    rx, ry = p.amp_rest()
    m.no_insert(*m.xy(rx - p.wall, ry - p.wall))
    cx, cy = m.xy(x + l / 2, y)
    m.label(cx, cy + 24, ["Amp", "2 × M2 insert"], 20)

    for (name, _), cx in zip(p.connectors, p.connector_x()):
        x, y = m.xy(cx - p.wall, -p.wall)
        m.rect(x - 28, y - 13, 56, 20, fill="#334155", rx=4)
        m.text(x, y + 28, name, 17, "middle", "700", GREY)

    assert m.count == {"M3": 8, "M2": 14}, f"box inserts changed ({m.count}): update parts.md and tutorial 4"
    m.legend(m.bottom + 78, "No insert: the amp's rest post, and the two ears outside (wall screws).")
    return m.save("insert-map-box.svg")


def lid_map(p: Params) -> str:
    m = Map(p, legend_h=165, mirror=True)
    m.text(W_PX / 2, 32, "THE LID, upside down: looking at its inside face. Connector-wall edge at the bottom.",
           21, "middle", "800", INK)
    m.area(-p.wall, -p.wall, p.outer_l, p.outer_w, fill="#fefce8", stroke="#a16207", sw=2, rx=p.corner_r * S)

    for x, y in bosses(p):
        m.no_insert(*m.xy(x, y))

    # screen: circuit board outline, window, four posts
    (cx, cy), (l, w), (ww, wh) = p.lcd_at, p.lcd_pcb, p.lcd_window
    m.area(cx - l / 2, cy - w / 2, l, w, fill="#e0f2fe", stroke="#64748b", sw=1.5, rx=4)
    m.area(cx + p.lcd_win_dx - ww / 2, cy + p.lcd_win_dy - wh / 2, ww, wh, fill="#ffffff", stroke="#0369a1", sw=2)
    px, py = m.xy(cx + p.lcd_win_dx, cy)
    m.label(px, py - 10, ["Window for the screen", "4 × M2 insert, in the posts around it"], 20)
    hx, hy = p.lcd_holes
    for sx in (-1, 1):
        for sy in (-1, 1):
            # labels sit above or below the window's corner, clear of the glass
            x, y = m.xy(cx + sx * hx / 2, cy + sy * hy / 2)
            m.insert("M2", (cx + sx * hx / 2, cy + sy * hy / 2), "", 1)
            # sx = 1 is the left column here, because the view is flipped
            m.text(x - sx * 17, y + (-26 if sy > 0 else 38), "M2×6 + washer", 18, "start" if sx > 0 else "end", "800", INK)

    # lid board: two of its corners
    (l, w), _ = p.lid_board
    x0, y0 = p.lid_board_at
    m.area(x0, y0, l, w, fill="#fef9c3", stroke="#64748b", sw=1.5, rx=4)
    for x, y in p.panel_posts:
        m.insert("M2", (x, y), "M2×8", 1 if x > x0 + l / 2 else -1)
    bx, by = m.xy(x0 + l / 2, y0 + w / 2)
    m.label(bx, by + 2, ["Lid board", "2 × M2 insert"], 20)
    ex, ey = m.xy(*p.led_at)
    m.no_insert(ex, ey)
    m.text(ex + 18, ey + 6, "light", 17, "start", "600", GREY)

    assert m.count == {"M3": 0, "M2": 6}, f"lid inserts changed ({m.count}): update parts.md and tutorial 4"
    m.legend(m.bottom + 40, "No insert: the 4 corner holes (the lid screws pass through) and the hole for the light.")
    return m.save("insert-map-lid.svg")


def build():
    """Draw both maps, write the files and return their markup: (box, lid)."""
    p = Params()
    assert p.use_inserts, "these maps are only for a box printed with use_inserts=True"
    return box_map(p), lid_map(p)


if __name__ == "__main__":
    build()
    print("wrote", HERE / "insert-map-box.svg", HERE / "insert-map-lid.svg")
