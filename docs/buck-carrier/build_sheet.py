#!/usr/bin/env python3
"""Buck carrier bench sheet: one page per step, with a picture on each.

Writes buck-carrier.pdf (US Letter) next to this file. Needs Google Chrome:
    python3 docs/buck-carrier/build_sheet.py
The outline (17.2 x 22 mm) was measured. Each corner pad is two joined holes 2.54 mm apart. Four 2-pin header
pieces per buck fit a perfboard with the outer pins 5 x 7 holes apart (dry fitted Dec 17 2026).
"""
import base64
import subprocess
import sys
import tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "diagrams"))
from build_boards import COL, Perf, Svg  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

PAD_W = 5            # outer pins, VIN- to VIN+, in 2.54 mm holes
PAD_L = 7            # pins, VIN end to OUT end
PLUS_LEFT = False    # IN at the bottom, parts up: + is on the right

RED, BLK, ORG, GRN, GREY = "#dc2626", "#111827", "#c2570c", "#16a34a", "#64748b"
COLS, ROWS = 14, 20
IN_ROW, T_IN, T_OUT, CAP_ROW = 15, 18, 1, 4      # rows P, S, B, E (terminals one row in from each edge, as built Dec 17)
OUT_ROW = IN_ROW - PAD_L
BASE = {"U3": 0, "U2": 8}                        # first column of each buck
SIGN = ("+", "−") if PLUS_LEFT else ("−", "+")

for u in BASE:                                   # every buck pin is its own net: nothing on the carrier is shared
    COL[f"{u}in+"] = RED
    COL[f"{u}out+"] = ORG
    COL[f"{u}in−"] = COL[f"{u}out−"] = COL["gnd"]


def hole(c, r):
    return f"{chr(65 + r)}{c + 1}"


def new_svg(w, h):
    s = Svg(w, h)
    s.markup = lambda: (f"<svg viewBox='0 0 {w} {h}' xmlns='http://www.w3.org/2000/svg'>" + "".join(s.el) + "</svg>")
    return s


def wire(s, pts, color, w=5):
    s.line(pts, "#ffffff", w=w + 4)
    s.line(pts, color, w=w)


# ------------------------------------------------------------------ the carrier layout

class Carrier(Perf):
    def _draw_terminal(self, s, xy, leads, label, entry):
        P = self.P
        (x1, y), (x2, _) = xy(*leads[0][:2]), xy(*leads[1][:2])
        x0, w = x1 - P * 0.62, x2 - x1 + P * 1.24
        s.rect(x0, y - P * 0.9, w, P * 1.8, fill="#22c55e", stroke="#14532d", sw=1.5, rx=3)
        for x, (_, _, net) in zip((x1, x2), leads):
            s.circle(x, y, P * 0.34, fill="#e2e8f0", stroke="#1e293b", sw=1.2)
            s.text(x, y + 5, net[-1], 15, "middle", "800", COL[net])
        s.text(x0 + w + 6, y + 5, label, 13, weight="800")

    def _draw_buck(self, s, xy, leads, name, job):
        P = self.P
        (xa, yb), (xb, _) = xy(*leads[0][:2]), xy(*leads[1][:2])
        _, yt = xy(*leads[2][:2])
        k = P / 2.54
        mx, my = (xa + xb) / 2, (yb + yt) / 2
        s.rect(mx - 8.6 * k, my - 11 * k, 17.2 * k, 22 * k, fill="#15803d", stroke="#0f172a", sw=1.5, rx=3, op=0.88)
        s.text(mx, my - 6, name, 24, "middle", "800", "#ffffff")
        s.text(mx, my + 14, job, 12, "middle", "700", "#dcfce7")
        s.text(mx, yb + 5, "IN", 12, "middle", "800", "#ffffff")
        s.text(mx, yt + 5, "OUT", 12, "middle", "800", "#ffffff")
        s.circle(mx + 6.8 * k, my - 5 * k, 1.4 * k, fill="#e5e7eb", stroke="#334155", sw=1.5)
        for c, r, net in leads:
            x, y = xy(c, r)
            s.circle(x, y, P * 0.36, fill="#fde68a", stroke="#78350f", sw=1.5)
            s.text(x, y + 5, net[-1], 15, "middle", "800", COL[net])

    def _draw_can(self, s, xy, leads):
        (x1, y), (x2, _) = xy(*leads[0][:2]), xy(*leads[1][:2])
        mx, rr = (x1 + x2) / 2, self.P / 2.54 * 6
        s.circle(mx, y, rr, fill="#1e293b", stroke="#0f172a", sw=1.5)
        neg = x1 if leads[0][2][-1] == "−" else x2
        d = 1 if neg > mx else -1
        s.add(f"<path d='M{mx + d * rr * .5},{y - rr * .86} A{rr},{rr} 0 0 {1 if d > 0 else 0} {mx + d * rr * .5},{y + rr * .86} Z' fill='#cbd5e1'/>")
        for x, (_, _, net) in zip((x1, x2), leads):
            s.text(x, y + 6, net[-1], 18, "middle", "800", BLK if net[-1] == "−" else "#fecaca")
        s.text(mx, y - rr + 13, "C2", 12, "middle", "800", "#ffffff")


def carrier():
    b = Carrier(COLS, ROWS, P=25)
    runs = []
    for u, job in (("U3", "LOGIC"), ("U2", "PUMP")):
        a = BASE[u]
        l, r = SIGN
        left, right, tl, tr = a, a + PAD_W, a + 2, a + 3
        b.part("buck", name=u, job=job, leads=[(left, IN_ROW, f"{u}in{l}"), (right, IN_ROW, f"{u}in{r}"),
                                               (left, OUT_ROW, f"{u}out{l}"), (right, OUT_ROW, f"{u}out{r}"),
                                               (left + 1, IN_ROW, f"{u}in{l}"), (right - 1, IN_ROW, f"{u}in{r}"),
                                               (left + 1, OUT_ROW, f"{u}out{l}"), (right - 1, OUT_ROW, f"{u}out{r}")])
        b.part("terminal", label=f"{u} IN", entry="down", leads=[(tl, T_IN, f"{u}in{l}"), (tr, T_IN, f"{u}in{r}")])
        b.part("terminal", label=f"{u} OUT", entry="up", leads=[(tl, T_OUT, f"{u}out{l}"), (tr, T_OUT, f"{u}out{r}")])
        # The right-hand run stays one column out until the terminal row, so + and - are never in neighbouring holes
        # except at the terminal's own pins. C2 sits on U2's two OUT runs.
        paths = [(f"{u}{end}{sg}", pts) for end, row, term in (("in", IN_ROW, T_IN), ("out", OUT_ROW, T_OUT))
                 for sg, pts in ((l, [(left, row), (tl, row), (tl, term)]),
                                 (r, [(right, row), (tr + 1, row), (tr + 1, term), (tr, term)]))]
        if u == "U2":
            b.part("can", leads=[(tl, CAP_ROW, f"{u}out{l}"), (tr + 1, CAP_ROW, f"{u}out{r}")])
        for net, pts in paths:
            b.trace(net, pts)
            runs.append((net, " → ".join(hole(*p) for p in pts)))
    b.check_neighbours()
    return b, runs


def draw_carrier():
    b, runs = carrier()
    P = b.P
    bw, bh = (COLS + 1) * P, (ROWS + 1) * P
    s = new_svg(2 * bw + 110, bh + 84)
    for ox, mirror, title, color in ((26, False, "PARTS SIDE: parts go in here", BLK),
                                     (bw + 84, True, "COPPER SIDE: flipped left to right", "#92400e")):
        s.text(ox + bw / 2, 16, title, 15, "middle", "800", color)
        oy = 44
        s.rect(ox, oy, bw, bh, fill=COL["board"], rx=8)
        b.draw(s, ox, oy, mirror)
        for x in (ox + P * .42, ox + bw - P * .42):
            for y in (oy + P * .42, oy + bh - P * .42):
                s.circle(x, y, P * .3, fill="#ffffff", stroke=GREY, sw=1.5)
        s.text(ox + bw / 2, oy + bh + 24, "IN edge: faces the box's connector wall", 12, "middle", "700", GREY)
    return s.markup(), runs


# ------------------------------------------------------------------ bench drawings

def meter(s, x, y, reading, mode="DC volts"):
    s.rect(x, y, 130, 180, fill="#facc15", stroke="#713f12", sw=2, rx=14)
    s.rect(x + 14, y + 14, 102, 50, fill="#d9f99d", stroke="#365314", sw=1.5, rx=4)
    s.text(x + 65, y + 48, reading, 25, "middle", "700", mono=True)
    s.text(x + 65, y + 82, mode, 12.5, "middle", "700")
    s.circle(x + 65, y + 112, 22, fill="#1f2937")
    s.line([(x + 65, y + 112), (x + 65, y + 95)], "#ffffff", w=4)
    for dx, c, n in ((38, BLK, "COM"), (92, RED, "V")):
        s.circle(x + dx, y + 158, 8, fill=c, stroke="#ffffff", sw=2)
        s.text(x + dx, y + 146, n, 10, "middle", "700")
    return (x + 92, y + 158), (x + 38, y + 158)       # red, black sockets


def probe(s, pts, color):
    """A meter lead; its last point is where the tip touches."""
    wire(s, pts, color, 4)
    (x1, y1), (x2, y2) = pts[-2:]
    n = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5
    ux, uy = (x2 - x1) / n, (y2 - y1) / n
    s.line([(x2 - ux * 44, y2 - uy * 44), (x2 - ux * 13, y2 - uy * 13)], color, w=11)
    s.line([(x2 - ux * 12, y2 - uy * 12), (x2, y2)], "#94a3b8", w=4)


def supply(s, x, y):
    """Brick and panel jack. Returns the ends of the jack's + and - leads."""
    s.rect(x, y, 110, 70, fill="#1f2937", stroke="#030712", sw=2, rx=8)
    s.text(x + 55, y + 32, "12 V BRICK", 13, "middle", "800", "#ffffff")
    s.text(x + 55, y + 50, "to the wall", 11, "middle", "400", "#cbd5e1")
    wire(s, [(x + 110, y + 35), (x + 148, y + 35)], BLK, 6)
    s.rect(x + 146, y + 20, 34, 30, fill="#334155", stroke="#0f172a", sw=1.5, rx=3)
    s.rect(x + 182, y + 14, 26, 42, fill="#94a3b8", stroke="#334155", sw=1.5, rx=3)
    s.text(x + 180, y + 2, "plug + jack J0", 12, "middle", "700")
    return (x + 208, y + 24), (x + 208, y + 46)


def strip(s, x, y):
    """Barrier strip, three columns. Returns (top, bottom) screw centres."""
    s.rect(x, y, 150, 92, fill="#0f172a", stroke="#030712", sw=2, rx=5)
    pts = []
    for i in range(3):
        cx = x + 25 + i * 50
        s.rect(cx - 15, y + 10, 30, 72, fill="#cbd5e1", rx=3)
        for cy in (y + 24, y + 68):
            s.circle(cx, cy, 10, fill="#f8fafc", stroke="#475569", sw=1.5)
            s.line([(cx - 6, cy), (cx + 6, cy)], "#475569", w=2)
        s.text(cx, y + 51, str(i + 1), 14, "middle", "800")
        pts.append(((cx, y + 24), (cx, y + 68)))
    return pts


def feed(s, x, y):
    """Brick + strip + fuse. Returns where +12 V (column 3, top) and GND (column 1, bottom) come out."""
    plus, minus = supply(s, x, y)
    cols = strip(s, x + 268, y + 78)
    wire(s, [minus, (cols[0][0][0], minus[1]), cols[0][0]], BLK)
    wire(s, [plus, (cols[1][0][0], plus[1]), cols[1][0]], RED)
    (x2, y2), (x3, y3) = cols[1][1], cols[2][1]
    fy = y2 + 66
    wire(s, [(x2, y2), (x2, fy), (x3, fy), (x3, y3)], RED)
    mx = (x2 + x3) / 2
    s.rect(mx - 24, fy - 13, 48, 30, fill="#ea580c", stroke="#7c2d12", sw=1.5, rx=5)
    s.text(mx, fy + 7, "F1 2A", 12.5, "middle", "800", "#ffffff")
    return cols[2][0], cols[0][1]


def pic_supply():
    s = new_svg(790, 600)
    s.text(10, 22, "A.  Find the + lead (no fuse, nothing else connected)", 16, weight="800")
    plus, minus = supply(s, 20, 66)
    ex = 330
    wire(s, [plus, (ex, 90)], RED)
    wire(s, [minus, (ex, 112), (ex, 142)], BLK)
    r, k = meter(s, 600, 40, "+12.1")
    probe(s, [r, (r[0], 244), (470, 244), (470, 90), (ex, 90)], RED)
    probe(s, [k, (k[0], 222), (ex, 222), (ex, 142)], BLK)
    s.text(350, 78, "+ lead", 13, weight="800", color=RED)
    s.text(ex - 12, 146, "− lead", 13, "end", "800")
    s.text(20, 196, "Shows −12? The probes are on the wrong", 12.5, weight="700")
    s.text(20, 212, "leads. The red probe must be on +.", 12.5, weight="700")
    s.line([(10, 262), (780, 262)], "#cbd5e1", w=1.5)
    s.text(10, 288, "B.  Add the strip and fuse, then check again", 16, weight="800")
    p12, gnd = feed(s, 20, 322)
    r, k = meter(s, 636, 310, "+12.1")
    probe(s, [r, (r[0], 540), (580, 540), (580, p12[1]), p12], RED)
    probe(s, [k, (k[0], 586), (gnd[0], 586), gnd], BLK)
    s.text(462, p12[1] - 14, "+12 V out", 13, weight="800", color=RED)
    s.text(gnd[0] - 12, gnd[1] + 44, "GND out", 13, "end", "800")
    return s.markup()


def pic_photo():
    """The real board with its pads named."""
    s = new_svg(790, 420)
    data = base64.b64encode((OUT / "mp1584.jpg").read_bytes()).decode()
    k, ox, oy = 0.435, 235, 6
    s.add(f"<image href='data:image/jpeg;base64,{data}' x='{ox}' y='{oy}' width='{770 * k}' height='{940 * k}'/>")
    at = lambda x, y: (ox + (x - 150) * k, oy + (y - 560) * k)        # photo pixels
    pads = [((275, 667), (374, 667), 60, "OUT −", "(minus in a circle)", BLK, 1), ((789, 665), (691, 665), 60, "OUT +", "(plus in a circle)", RED, 0),
            ((265, 1405), (375, 1405), 366, "VIN −", "", BLK, 1), ((812, 1397), (708, 1398), 366, "VIN +", "", RED, 0)]
    for use, spare, ly, name, note, color, left in pads:
        x, y = at(*use)
        ex, an, tx = (222, "end", 212) if left else (580, "start", 590)
        s.line([(x, y), (ex, ly)], color, w=2.5)
        for px, py in (at(*use), at(*spare)):
            s.circle(px, py, 12, stroke="#22c55e", sw=4)
        s.text(tx, ly + 2, name, 18, an, "800", color)
        s.text(tx, ly + 19, note, 12, an, "400", GREY)
    x, y = at(795, 835)
    s.line([(x, y), (580, 160)], "#7c3aed", w=2.5)
    s.text(590, 160, "Voltage screw", 15, weight="800", color="#7c3aed")
    s.text(590, 178, "turns less than one full turn", 12, color=GREY)
    s.circle(596, 250, 10, stroke="#22c55e", sw=4)
    s.text(614, 248, "Green ring: a pin goes here", 13, weight="800", color="#15803d")
    s.text(614, 265, "(all 8 holes)", 12, color=GREY)
    s.text(212, 200, "Each pad has two holes", 12.5, "end", "700")
    s.text(212, 217, "joined together.", 12.5, "end")
    s.text(212, 234, "One 2-pin piece fits both.", 12.5, "end")
    return s.markup()


def pic_pins():
    """Side view: 2-pin header pieces between the perfboard and the buck."""
    s = new_svg(790, 250)
    k, cx, by = 14, 330, 176
    s.rect(cx - 17 * k, by, 34 * k, 1.6 * k, fill=COL["board"], stroke="#a88b4a", sw=2)
    top = by - 2.5 * k
    s.rect(cx - 11 * k, top - 1.4 * k, 22 * k, 1.4 * k, fill="#15803d", stroke="#0f172a", sw=1.5)
    s.rect(cx + 1 * k, top - 5 * k, 6.4 * k, 3.6 * k, fill="#78716c", rx=3)
    s.text(cx - 3.5 * k, top - 2 * k, "buck, parts up", 12.5, "middle", "700")
    for d, end in ((-1, "VIN"), (1, "OUT")):
        a = cx + d * PAD_L / 2 * 2.54 * k
        s.rect(a - 1.25 * k, top, 2.5 * k, 2.5 * k, fill="#1f2937", stroke="#030712", sw=1)
        s.line([(a, top - 6 * k), (a, top - 2.9 * k)], "#cbd5e1", w=6, dash="4 4")
        s.line([(a, top - 2.9 * k), (a, top)], "#94a3b8", w=6)
        s.line([(a, by), (a, by + 2.8 * k)], "#94a3b8", w=6)
        for y in (top - 1.4 * k, by + 1.6 * k):
            up = -1 if y < by else 1
            s.add(f"<path d='M{a - 13},{y} Q{a - 4},{y + up} {a - 3},{y + up * k} H{a + 3} Q{a + 4},{y + up} {a + 13},{y} Z' fill='#e5e7eb' stroke='#64748b'/>")
        s.text(a, by + 4.6 * k, f"{end} end, row {hole(0, IN_ROW if d < 0 else OUT_ROW)[0]}", 12.5, "middle", "700")
    a = cx + PAD_L / 2 * 2.54 * k
    for (x, y), ly, lines in (((a + 6, top - 4.6 * k), 50, ("3. Clip the long pins last", "")),
                              ((a + 10, top - 1.8 * k), 98, ("1. Solder on top", "of the buck")),
                              ((a + 10, by + 2 * k), 214, ("2. Then solder the", "copper side"))):
        s.line([(x, y), (586, ly - 4)], GRN, w=2)
        for i, line in enumerate(lines):
            s.text(592, ly + i * 17, line, 13.5, weight="800", color=GRN)
    s.line([(a + 1.25 * k, by - 1.2 * k), (586, 150)], GREY, w=1.5)
    s.text(592, 154, "header plastic, flat on the board", 12.5, weight="700")
    return s.markup()


def pic_voltage(cap=False):
    s = new_svg(790, 620)
    p12, gnd = feed(s, 16, 40)
    ox, oy = 380, 300
    pts = mini(s, ox, oy, 4.9, cap)
    ip, im = pts["U2in+"], pts["U2in−"]
    wire(s, [p12, (470, p12[1]), (470, 284), (330, 284), (330, 612), (ip[0], 612), ip], RED)
    wire(s, [gnd, (gnd[0], 602), (im[0], 602), im], BLK)
    r, k = meter(s, 648, 60, "5.10")
    op, om = pts["U2out+"], pts["U2out−"]
    probe(s, [r, (r[0], op[1]), op], RED)
    probe(s, [k, (k[0], 280), (om[0], 280), om], BLK)
    if not cap:
        cx, cy = pts["U2screw"]
        s.line([(cx + 4, cy - 2), (cx + 60, cy - 30)], "#334155", w=5)
        s.line([(cx + 60, cy - 30), (cx + 118, cy - 59)], "#7c3aed", w=16)
        s.text(cx + 50, cy + 14, "tiny turns,", 13, weight="800", color="#7c3aed")
        s.text(cx + 50, cy + 30, "watch the meter", 13, weight="800", color="#7c3aed")
        s.text(20, 330, "Picture shows U2.", 13, weight="700")
        s.text(20, 348, "For U3, move both wires and", 13)
        s.text(20, 366, "both probes to U3's terminals.", 13)
    return s.markup()


def pic_side(h=300):
    """Finished carrier from the side, 11 px per mm."""
    s = new_svg(790, h)
    k, x0, by = 11, 66, h - 62
    X = lambda mm: x0 + mm * k
    s.rect(X(0), by, 60 * k, 1.6 * k, fill=COL["board"], stroke="#a88b4a", sw=2)
    y_mm = lambda r: 60 - (5.87 + 2.54 * r)                     # distance from the IN edge
    # buck on its pins
    c = (y_mm(IN_ROW) + y_mm(OUT_ROW)) / 2
    top = by - 2.5 * k
    s.rect(X(c - 11), top - 1.2 * k, 22 * k, 1.2 * k, fill="#15803d", stroke="#0f172a", sw=1.5)
    s.rect(X(c + 1), top - 4.4 * k, 7 * k, 3.2 * k, fill="#475569", rx=3)
    s.rect(X(c - 6), top - 2.8 * k, 5 * k, 1.6 * k, fill="#111827", rx=2)
    for r in (IN_ROW, OUT_ROW):
        px = X(y_mm(r))
        s.rect(px - 1.25 * k, top, 2.5 * k, 2.5 * k, fill="#1f2937")
        s.line([(px, top - 2.2 * k), (px, top)], "#94a3b8", w=5)
        s.line([(px, by), (px, by + 2.6 * k)], "#94a3b8", w=5)
        s.circle(px, by + 1.9 * k, 7, fill="#d1d5db", stroke=GREY)
    # terminals
    for r, n in ((T_IN, "IN"), (T_OUT, "OUT")):
        px = X(y_mm(r))
        s.rect(px - 3.3 * k, by - 8 * k, 6.6 * k, 8 * k, fill="#22c55e", stroke="#14532d", sw=1.5, rx=3)
        s.text(px, by - 3.6 * k, n, 13, "middle", "800", "#ffffff")
        s.circle(px, by + 1.9 * k, 6, fill="#d1d5db", stroke=GREY)
        s.text(px, by + 3.9 * k, "wires this way", 11.5, "middle", "700", GREY)
    # C2
    px = X(y_mm(CAP_ROW))
    s.rect(px - 6 * k, by - 18 * k, 12 * k, 17.6 * k, fill="#1e293b", stroke="#0f172a", sw=1.5, rx=6)
    s.text(px, by - 10 * k, "C2", 18, "middle", "800", "#ffffff")
    s.text(px, by - 8 * k, "(U2 only)", 12, "middle", "700", "#cbd5e1")
    s.circle(px, by + 1.9 * k, 6, fill="#d1d5db", stroke=GREY)
    s.text(X(c), top - 5.8 * k, "buck, parts up", 13, "middle", "700")
    return s.markup()


def mini(s, x, y, k=3.9, cap=True):
    """Finished carrier from above, small. Returns terminal screws by name."""
    s.rect(x, y, 40 * k, 60 * k, fill=COL["board"], stroke="#a88b4a", sw=2, rx=5)
    px = lambda c, r: (x + (3.49 + 2.54 * c) * k, y + (5.87 + 2.54 * r) * k)
    out = {}
    for u, a in BASE.items():
        mx = (px(a, 0)[0] + px(a + PAD_W, 0)[0]) / 2
        my = (px(0, IN_ROW)[1] + px(0, OUT_ROW)[1]) / 2
        s.rect(mx - 8.6 * k, my - 11 * k, 17.2 * k, 22 * k, fill="#15803d", stroke="#0f172a", sw=1, rx=2)
        s.text(mx, my + 6, u, 17, "middle", "800", "#ffffff")
        out[u + "screw"] = (mx + 6.8 * k, my - 5 * k)
        s.circle(*out[u + "screw"], 1.4 * k, fill="#e5e7eb", stroke="#334155")
        for end, r in (("in", T_IN), ("out", T_OUT)):
            (x1, ty), (x2, _) = px(a + 2, r), px(a + 3, r)
            s.rect(x1 - 9, ty - 11, x2 - x1 + 18, 22, fill="#22c55e", stroke="#14532d", sw=1, rx=2)
            for tx, sg in ((x1, SIGN[0]), (x2, SIGN[1])):
                s.circle(tx, ty, 4.6, fill="#f8fafc", stroke="#1e293b")
                s.text(tx + (-13 if tx == x1 else 13), ty + 4, sg, 13, "middle", "800", RED if sg == "+" else BLK)
                out[f"{u}{end}{sg}"] = (tx, ty)
    if cap:
        cx, cy = px(BASE["U2"] + 3, CAP_ROW)
        s.circle(cx, cy, 6 * k, fill="#1e293b")
        s.text(cx, cy + 4, "C2", 11, "middle", "800", "#ffffff")
    return out


def pic_tests():
    s = new_svg(790, 350)
    cases = [("1.  + to −, every terminal", "U3out+", "U3out−", "NO steady beep", RED),
             ("2.  IN− to OUT−, same buck", "U3in−", "U3out−", "BEEPS", GRN),
             ("3.  any U2 to any U3", "U3out+", "U2out+", "NO beep", RED)]
    for i, (title, a, b, res, color) in enumerate(cases):
        ox = 8 + i * 264
        s.rect(ox, 4, 248, 342, fill="#f8fafc", stroke="#cbd5e1", sw=1.5, rx=8)
        s.text(ox + 124, 26, title, 14, "middle", "800")
        pts = mini(s, ox + 46, 70, cap=False)
        (ax, ay), (bx, by) = pts[a], pts[b]
        if i == 1:
            probe(s, [(ox + 14, ay + 34), (ax, ay)], RED)
            probe(s, [(ox + 14, by - 34), (bx, by)], BLK)
        else:
            probe(s, [(ax - 34, 36), (ax, ay)], RED)
            probe(s, [(bx + 34, 36), (bx, by)], BLK)
        s.text(ox + 124, 332, res, 16, "middle", "800", color)
    return s.markup()


# ------------------------------------------------------------------ pages

BOX = "<span class='box'></span>"


def page(n, title, why, pic, todo, warn=None, extra="", h="4.9in"):
    w = f"<div class='off'>{warn}</div>" if warn else ""
    steps = "".join(f"<li>{BOX} {t}</li>" for t in todo)
    return (f"<section><header><span class='letter'>{n}</span><div><h1>{title}</h1><p>{why}</p></div></header>{w}"
            f"<div class='pic' style='height:{h}'>{pic}</div><ul class='todo'>{steps}</ul>{extra}</section>")


def html():
    carrier_svg, runs = draw_carrier()
    names = {"in+": "IN +", "in−": "IN −", "out+": "OUT +", "out−": "OUT −"}
    rows = "".join(f"<tr><td>{BOX}</td><td><b>{n[:2]} {names[n[2:]]}</b></td><td>{p}</td></tr>" for n, p in runs)
    half = len(runs) // 2
    cells = rows.split("</tr>")
    table = lambda r: "<table>" + "</tr>".join(r) + "</tr></table>"
    cap_l, cap_r = hole(BASE["U2"] + 2, CAP_ROW), hole(BASE["U2"] + 4, CAP_ROW)
    cap_p, cap_n = (cap_l, cap_r) if PLUS_LEFT else (cap_r, cap_l)
    pin = lambda c, d, w: f"{hole(c, w)} {hole(c + d, w)}"
    pins = {u: f"VIN− <b>{pin(a, 1, IN_ROW)}</b>, VIN+ <b>{pin(a + PAD_W - 1, 1, IN_ROW)}</b>, "
               f"OUT− <b>{pin(a, 1, OUT_ROW)}</b>, OUT+ <b>{pin(a + PAD_W - 1, 1, OUT_ROW)}</b>" for u, a in BASE.items()}
    parts = [("2", "MP1584 buck boards (you have 6)"), ("1", "4×6 cm perfboard"),
             ("8", "2-pin pieces, snapped off a 2.54 mm header strip"), ("4", "green 2-pin 2.54 mm screw terminals"),
             ("1", "C2: 1000 µF 25 V capacitor"), ("1", "12 V brick and the DC jack with leads"),
             ("1", "fuse holder with a 2 A fuse"), ("1", "barrier strip, 3 positions or more"),
             ("2", "22 AWG wires, red and black, ends stripped and tinned"), ("", "Bare wire for the copper-side runs"), ("", "Multimeter, iron, solder, flux, small screwdriver")]
    plist = "".join(f"<tr><td>{BOX}</td><td>{q}</td><td>{t}</td></tr>" for q, t in parts)
    body = [
        f"""<section><header><span class='letter'>&#9733;</span><div><h1>Buck carrier: what you are building</h1><p>One small board holding U2 (pump power) and U3 (logic power).</p></div></header>
<div class='pic' style='height:3.6in'>{pic_side()}</div><p class='key'>Finished board from the side. Both bucks stand next to each other, so you see only one here.</p>
<h2>Get these</h2><table>{plist}</table>
<h2>Four rules</h2><ol><li><b>Unplug the brick from the wall</b> before you move any wire.</li><li><b>Check + and − twice</b> before power. Reversed input will probably kill a buck.</li>
<li>Set the voltage <b>before</b> any other board is connected to OUT.</li><li>Smoke, smell or heat: unplug first, then look.</li></ol></section>""",
        page(1, "Check the 12 V feed", "Wire colours on the jack can be wrong. The meter decides.", pic_supply(),
             ["<b>A.</b> Meter on DC volts. Bare lead ends apart, brick plugged in. Find which lead is <b>+</b> and mark it with tape.",
              "<b>Unplug.</b> Screw the − lead to column 1 (top) and the + lead to column 2 (top).",
              "Fuse holder: one end to column 2 (bottom), the other to column 3 (bottom). Put in the 2 A fuse.",
              "<b>B.</b> Plug in. Red probe on column 3, black on column 1: about <b>+12 V</b>. Unplug again."],
             "Never let the two bare leads touch", h="5.7in"),
        f"""<section><header><span class='letter'>2</span><div><h1>Mount the bucks</h1><p>Four 2-pin header pieces hold each buck and carry its power.</p></div></header>
<div class='off'>Brick unplugged</div><div class='pic' style='height:3.75in'>{pic_photo()}</div><div class='pic' style='height:2.3in'>{pic_pins()}</div>
<ul class='todo'><li>{BOX} Write the hole letters and numbers on the perfboard edges (see step 3). Row T is the last row of <b>round</b> holes: don't count the long oval pads.</li>
<li>{BOX} <b>Short pins down</b>, plastic flat on the parts side. U3: {pins['U3']}.<br>U2: {pins['U2']}.</li>
<li>{BOX} Lower each buck onto its 8 long pins, <b>parts up, VIN end towards row T</b>. Count: <b>4 rows</b> (Q, R, S, T) between the VIN pins and the edge.</li>
<li>{BOX} Check that VIN+ and OUT+ are on the <b>right</b>.</li>
<li>{BOX} Solder one pin per corner on top. Level? Solder the rest of the top, then the copper side.</li>
<li>{BOX} Clip the long pins just above the solder. Wear eye protection.</li></ul></section>""",
        f"""<section><header><span class='letter'>3</span><div><h1>Terminals and copper runs</h1><p>Letters are rows, numbers are columns. The right picture is the same board turned over.</p></div></header>
<div class='pic' style='height:5.75in'>{carrier_svg}</div>
<div class='cols'><div><h2>In this order</h2><ul class='todo'><li>{BOX} 4 green terminals, wire openings facing the board's edges.</li>
<li>{BOX} The 8 runs on the copper side. Each one is <b>one piece of bare wire</b> laid flat across every hole it lists, soldered at each hole. Solder dots alone don't connect: every hole is separate. <b>The copper side's letters run the other way</b>: its A is the parts side's T.</li><li>{BOX} Solder every hole a run crosses. Trim everything on this side to <b>under 3 mm</b>: that's all the room the box leaves under the board.</li></ul>
<p class='tip warn'><b>Not yet: C2.</b> It goes in at step 6. It stands right next to U2's voltage screw and would be in the way.</p>
<p class='tip'>On every terminal, <b>− is left and + is right</b>, seen from the parts side with IN at the bottom.</p></div>
<div><h2>Copper-side runs</h2><div class='runs'>{table(cells[:half])}{table(cells[half:-1])}</div></div></div></section>""",
        page(4, "Beep tests", "Meter on the beep setting. Touch the terminal screws.", pic_tests(),
             ["<b>Test 1.</b> Do all 4 terminals. A short chirp is fine, a steady beep is not.",
              "<b>Test 2.</b> Do both bucks. They join − inside, so a beep is right.",
              "<b>Test 3.</b> Try every U2 screw against every U3 screw.",
              "<b>Pins to screws.</b> On each buck, each corner's pins beep to their own terminal screw: VIN+ to IN +, VIN− to IN −, and the same for OUT.",
              "Wrong result? Look for a solder bridge or a missed joint on the copper side. Don't power it until all four pass."],
             "Brick unplugged", h="4.0in"),
        page(5, "Set each buck to 5.1 V", "Straight out of the bag, a buck can put out far more than 5 V.", pic_voltage(),
             ["Strip column 3 to <b>U2 IN +</b>. Strip column 1 to <b>U2 IN −</b>. Check both again.",
              "Meter on DC volts, probes on <b>U2 OUT</b>. Don't let the tips touch each other. Plug in.",
              "Turn the voltage screw a hair at a time until you read <b>5.1 V</b> (5.05 to 5.15 is fine). It has end stops: never force it.",
              "Keep the screwdriver on the screw. Slipping onto the parts next to it can short them.",
              "Unplug, plug back in: still 5.1 V? <b>Unplug</b>, then do the same for U3."],
             "Unplug before you move any wire. Nothing on OUT except the meter.", h="5.9in"),
        page(6, "Add C2, then the last check", "C2 keeps the pump's power steady. It goes on U2 only.", pic_voltage(cap=True),
             [f"Brick unplugged. C2 on the parts side: <b>long leg (+) in {cap_p}</b>, <b>striped side (−) in {cap_n}</b>.",
              f"Dry fit first. Touches U2's OUT terminal? Use <b>{hole(BASE['U2'] + 4, CAP_ROW + 1)} (+)</b> and <b>{hole(BASE['U2'] + 2, CAP_ROW + 1)} (−)</b>: same runs, one row lower.",
              "<b>Look at the stripe again.</b> Backwards, C2 can heat up and burst. Then solder both legs and trim.",
              "Beep test U2 OUT + to −: one chirp is fine, a steady beep is not.",
              "Plug in. U2 OUT still reads <b>5.1 V</b>. Unplug. Label the bucks <b>U2 PUMP</b> and <b>U3 LOGIC</b>.",
              "Stop here. Nothing connects to OUT until the main board passes its own tests."],
             "Unplug before you solder. After power, C2 stays charged: wait until the meter falls to 0 V.", h="5.9in"),
    ]
    return ("<!doctype html><html lang='en'><meta charset='utf-8'><title>Buck carrier bench sheet</title><style>" + CSS + "</style><body>"
            + "".join(body) + "</body></html>")


CSS = """
@page{size:letter;margin:0}*{box-sizing:border-box}body{margin:0;font:13px/1.4 Arial,Helvetica,sans-serif;color:#111827;-webkit-print-color-adjust:exact;print-color-adjust:exact}
section{width:8.5in;height:11in;padding:.4in .5in;page-break-after:always;overflow:hidden}section:last-child{page-break-after:auto}
header{display:flex;gap:14px;align-items:center;border-bottom:3px solid #15803d;padding-bottom:8px}header p{margin:2px 0 0;color:#475569}h1{margin:0;font-size:23px}
.letter{flex:none;width:46px;height:46px;border-radius:50%;background:#15803d;color:#fff;font-size:27px;font-weight:700;display:flex;align-items:center;justify-content:center}
h2{font-size:15px;margin:10px 0 4px;color:#14532d}p{margin:4px 0}
.off{margin:8px 0 6px;background:#b91c1c;color:#fff;font-weight:700;text-align:center;padding:5px;border-radius:6px;font-size:14px}
.pic{margin-top:8px}svg{width:100%;height:100%;display:block}.key{font-size:11.5px;color:#475569}
.todo{list-style:none;padding:0;margin:8px 0}.todo li{margin:5px 0;padding-left:22px;text-indent:-22px}ol{margin:4px 0;padding-left:20px}ol li{margin:3px 0}
.box{display:inline-block;width:13px;height:13px;border:1.8px solid #111827;border-radius:3px;vertical-align:-2px;margin-right:5px;text-indent:0}
.cols{display:grid;grid-template-columns:1fr 1.15fr;gap:18px}.meas{grid-template-columns:1.5fr 1fr;align-items:center}.meas div{height:1.75in}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #e2e8f0;padding:4px 6px;text-align:left}td:first-child{width:26px}.meas th{width:55%}.meas td{text-align:right;border-bottom:1.5px solid #111827}
.runs{font-size:11.5px}.tip{background:#eff6ff;border-left:4px solid #2563eb;padding:6px 10px;margin:8px 0}.warn{background:#fef3c7;border-color:#f59e0b}
"""

if __name__ == "__main__":
    pdf = OUT / "buck-carrier.pdf"
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "page.html"
        f.write_text(html())
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", f.as_uri()],
                       check=True, capture_output=True)
    print("wrote", pdf)
