#!/usr/bin/env python3
"""Board layouts: breadboard test rig, main perfboard, lid perfboard.

Writes breadboard.svg, perfboard-main.svg, perfboard-lid.svg, s3-hookup.svg next to this file.
Perfboard layouts are checked so that no hole carries two different nets, and different
nets only sit in neighbouring holes when both are pins of one part.
"""
from pathlib import Path

OUT = Path(__file__).parent

COL = {
    "5v": "#d1453b", "gnd": "#334155", "s1": "#0e7490", "s2": "#7c3aed",
    "o1": "#ea580c", "o2": "#ca8a04", "led": "#16a34a", "btn": "#2563eb",
    "i2s": "#db2777", "pump": "#b45309", "board": "#f1e6c8", "copper": "#c2873b",
}
FONT = "font-family='Helvetica, Arial, sans-serif'"
MONO = "font-family='Menlo, Consolas, monospace'"


class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.el = w, h, []

    def add(self, s):
        self.el.append(s)

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=1, rx=0, op=1):
        self.add(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' fill='{fill}' "
                 f"stroke='{stroke}' stroke-width='{sw}' opacity='{op}'/>")

    def circle(self, x, y, r, fill="none", stroke="none", sw=1):
        self.add(f"<circle cx='{x}' cy='{y}' r='{r}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}'/>")

    def line(self, pts, color, w=4, dash=None, op=1):
        p = " ".join(f"{x},{y}" for x, y in pts)
        d = f" stroke-dasharray='{dash}'" if dash else ""
        self.add(f"<polyline points='{p}' fill='none' stroke='{color}' stroke-width='{w}' "
                 f"stroke-linecap='round' stroke-linejoin='round' opacity='{op}'{d}/>")

    def text(self, x, y, s, size=12, anchor="start", weight="400", color="#0f172a", mono=False, rot=0):
        f = MONO if mono else FONT
        t = f" transform='rotate({rot} {x} {y})'" if rot else ""
        s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.add(f"<text x='{x}' y='{y}' font-size='{size}' text-anchor='{anchor}' "
                 f"font-weight='{weight}' fill='{color}' {f}{t}>{s}</text>")

    def save(self, name):
        body = "\n".join(self.el)
        (OUT / name).write_text(
            f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {self.w} {self.h}' "
            f"width='{self.w}' height='{self.h}'>\n<rect width='100%' height='100%' fill='#ffffff'/>\n{body}\n</svg>\n")
        print("wrote", OUT / name)


# --------------------------------------------------------------------------- perfboard

class Perf:
    """A perfboard drawn twice: parts side (left) and copper side, mirrored (right)."""

    def __init__(self, cols, rows, P=24):
        self.cols, self.rows, self.P = cols, rows, P
        self.parts, self.traces, self.pins = [], [], {}

    def pin(self, c, r, net):
        if (c, r) in self.pins and self.pins[(c, r)] != net:
            raise SystemExit(f"hole {c},{r}: {self.pins[(c, r)]} vs {net}")
        self.pins[(c, r)] = net

    def trace(self, net, pts):
        for (c1, r1), (c2, r2) in zip(pts, pts[1:]):
            assert c1 == c2 or r1 == r2, "traces run along rows or columns"
            for c in range(min(c1, c2), max(c1, c2) + 1):
                for r in range(min(r1, r2), max(r1, r2) + 1):
                    self.pin(c, r, net)
        self.traces.append((net, pts))

    def part(self, kind, **kw):
        self.parts.append((kind, kw))
        for c, r, net in kw.get("leads", []):
            self.pin(c, r, net)

    def check_neighbours(self):
        """Different nets may only sit in side-by-side holes when both are pins of one part."""
        same_part = set()
        for _, kw in self.parts:
            holes = [(c, r) for c, r, _ in kw.get("leads", [])]
            same_part |= {(h1, h2) for h1 in holes for h2 in holes}
        for (c, r), net in self.pins.items():
            for nb in ((c + 1, r), (c, r + 1)):
                other = self.pins.get(nb)
                if other and other != net and ((c, r), nb) not in same_part:
                    raise SystemExit(f"holes {c},{r} ({net}) and {nb[0]},{nb[1]} ({other}) are neighbours")

    # ---- drawing
    def draw(self, s, ox, oy, mirror):
        P, C, R = self.P, self.cols, self.rows

        def xy(c, r):
            cc = C - 1 - c if mirror else c
            return ox + P + cc * P, oy + P + r * P

        s.rect(ox, oy, (C + 1) * P, (R + 1) * P, fill=COL["board"], stroke="#a88b4a", sw=2, rx=8)
        for c in range(C):
            x, _ = xy(c, 0)
            s.text(x, oy - 6, str(c + 1), 10, "middle", "600", "#64748b", mono=True)
        for r in range(R):
            _, y = xy(0, r)
            s.text(ox - 8, y + 4, chr(65 + r), 10, "end", "600", "#64748b", mono=True)
        for c in range(C):
            for r in range(R):
                x, y = xy(c, r)
                s.circle(x, y, P * 0.3, fill=COL["copper"] if mirror else "#e9dcb8",
                         stroke="#8a6a2c" if mirror else "#c9b78a", sw=1)
                s.circle(x, y, P * 0.12, fill="#ffffff")
        if mirror:
            for net, pts in self.traces:
                s.line([xy(c, r) for c, r in pts], COL[net], w=P * 0.32)
            for (c, r), net in self.pins.items():
                x, y = xy(c, r)
                s.circle(x, y, P * 0.2, fill="#d4d4d8", stroke=COL[net], sw=2)
            return
        for kind, kw in self.parts:
            getattr(self, "_draw_" + kind)(s, xy, **kw)

    def _draw_terminal(self, s, xy, leads, label, entry, size="5.08"):
        """Screw terminal. Wire openings face `entry`, which must be at right angles to the pin row."""
        P = self.P
        xs = [xy(c, r)[0] for c, r, _ in leads]
        ys = [xy(c, r)[1] for c, r, _ in leads]
        vertical = len(set(xs)) == 1
        assert vertical == (entry in ("left", "right")), f"{label}: wires enter at right angles to the pins"
        along = P * (0.9 if size == "5.08" else 0.5)     # half a pitch past the end pins
        depth = P * (1.5 if size == "5.08" else 0.9)      # body depth, mostly toward the wire side
        if vertical:
            y0, y1 = min(ys) - along, max(ys) + along
            x0, x1 = (min(xs) - depth, max(xs) + depth * 0.4) if entry == "left" else \
                     (min(xs) - depth * 0.4, max(xs) + depth)
        else:
            x0, x1 = min(xs) - along, max(xs) + along
            y0, y1 = (min(ys) - depth, max(ys) + depth * 0.4) if entry == "up" else \
                     (min(ys) - depth * 0.4, max(ys) + depth)
        s.rect(x0, y0, x1 - x0, y1 - y0, fill="#3b82f6" if size == "5.08" else "#22c55e",
               stroke="#1e3a8a", sw=1.5, rx=3, op=0.85)
        for x, y in zip(xs, ys):
            s.circle(x, y, P * 0.22, fill="#e2e8f0", stroke="#1e293b", sw=1.2)
            s.line([(x - 4, y - 4), (x + 4, y + 4)], "#1e293b", w=1.5)
        # wire-entry arrows on the open face
        for x, y in zip(xs, ys):
            if entry == "up":
                s.text(x, y0 + 9, "▲", 9, "middle", "700", "#ffffff")
            elif entry == "down":
                s.text(x, y1 - 2, "▼", 9, "middle", "700", "#ffffff")
            elif entry == "left":
                s.text(x0 + 6, y + 3, "◀", 9, "middle", "700", "#ffffff")
            else:
                s.text(x1 - 6, y + 3, "▶", 9, "middle", "700", "#ffffff")
        tag = label.split()[0]
        pl = dict(self.pin_labels)
        if vertical:
            s.text((x0 + x1) / 2, y0 - 6, tag, 12, "middle", "800", "#0f172a")
            for (c, r, net), y in zip(leads, ys):
                if (c, r) in pl:
                    if entry == "left":
                        s.text(x1 + 4, y + 4, pl[(c, r)], 9.5, "start", "700", COL[net], mono=True)
                    else:
                        s.text(x0 - 4, y + 4, pl[(c, r)], 9.5, "end", "700", COL[net], mono=True)
        else:
            s.text((x0 + x1) / 2, (y0 + y1) / 2 + 4, tag, 12, "middle", "800", "#ffffff")
            for (c, r, net), x in zip(leads, xs):
                if (c, r) in pl:
                    ty = y1 + 13 if entry == "up" else y0 - 5
                    s.text(x, ty, pl[(c, r)], 9.5, "middle", "700", COL[net], mono=True)

    pin_labels = ()

    def _draw_resistor(self, s, xy, leads, label, value, bands, side=1):
        (c1, r1, _), (c2, r2, _) = leads
        (x1, y1), (x2, y2) = xy(c1, r1), xy(c2, r2)
        s.line([(x1, y1), (x2, y2)], "#94a3b8", w=2)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        L, W = self.P * 1.9, self.P * 0.62
        vert = x1 == x2
        bw, bh = (W, L) if vert else (L, W)
        s.rect(mx - bw / 2, my - bh / 2, bw, bh, fill="#e7d3a6", stroke="#8a6a2c", sw=1.2, rx=W / 2)
        for i, b in enumerate(bands):
            off = -L / 2 + L * (0.22 + 0.17 * i)
            if vert:
                s.rect(mx - W / 2, my + off, W, 3.2, fill=b)
            else:
                s.rect(mx + off, my - W / 2, 3.2, W, fill=b)
        for x, y in ((x1, y1), (x2, y2)):
            s.circle(x, y, 3, fill="#64748b")
        if vert:
            tx = mx + side * (W / 2 + 4)
            a = "start" if side > 0 else "end"
            s.text(tx, my - 2, label, 11, a, "800")
            s.text(tx, my + 11, value, 10, a, "600", "#475569")
        else:
            s.text(mx, my - W / 2 - 5, f"{label} {value}", 11, "middle", "800")

    def _draw_cap(self, s, xy, leads, label, value):
        (cp, rp, _), (cn, rn, _) = leads
        (xp, yp), (xn, yn) = xy(cp, rp), xy(cn, rn)
        mx, my = (xp + xn) / 2, (yp + yn) / 2
        rr = self.P * 1.5
        s.circle(mx, my, rr, fill="#1e293b", stroke="#0f172a", sw=1.5)
        # stripe marks the negative side: a light band on the − lead's side
        ux, uy = (xn - xp), (yn - yp)
        n = (ux * ux + uy * uy) ** 0.5
        ux, uy = ux / n, uy / n
        px, py = -uy, ux
        r2 = rr * 0.82
        ax, ay = mx + ux * r2 * 0.55 + px * r2 * 0.83, my + uy * r2 * 0.55 + py * r2 * 0.83
        bx_, by_ = mx + ux * r2 * 0.55 - px * r2 * 0.83, my + uy * r2 * 0.55 - py * r2 * 0.83
        s.add(f"<path d='M {ax} {ay} A {r2} {r2} 0 0 1 {bx_} {by_}' "
              f"fill='none' stroke='#cbd5e1' stroke-width='{rr * 0.3}'/>")
        s.text(xp, yp + 4, "+", 13, "middle", "800", "#fecaca")
        s.text(xn, yn + 4, "−", 13, "middle", "800", "#ffffff")
        s.text(mx + rr + 6, my - 2, label, 11, "start", "800")
        s.text(mx + rr + 6, my + 11, value, 10, "start", "600", "#475569")

    def _draw_led(self, s, xy, leads, label):
        (ca, ra, _), (ck, rk, _) = leads
        (xa, ya), (xk, yk) = xy(ca, ra), xy(ck, rk)
        mx, my = (xa + xk) / 2, (ya + yk) / 2
        s.circle(mx, my, self.P * 0.95, fill="#86efac", stroke="#15803d", sw=1.5)
        s.text(xa, ya + 4, "+", 12, "middle", "800", "#14532d")
        s.text(xk, yk + 4, "−", 12, "middle", "800", "#14532d")
        s.text(mx + self.P * 1.2, my + 4, label, 11, "start", "800")

    def _draw_button(self, s, xy, leads, label):
        xs = [xy(c, r)[0] for c, r, _ in leads]
        ys = [xy(c, r)[1] for c, r, _ in leads]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        s.rect(x0 - 4, y0 - 4, x1 - x0 + 8, y1 - y0 + 8, fill="#cbd5e1", stroke="#334155", sw=1.5, rx=3)
        s.circle((x0 + x1) / 2, (y0 + y1) / 2, self.P * 0.6, fill="#1e293b")
        for x, y in zip(xs, ys):
            s.circle(x, y, 3, fill="#64748b")
        s.text(x1 + 12, (y0 + y1) / 2 + 4, label, 11, "start", "800")


def render_perf(perf, title, subtitle, notes, legend, name, pin_labels):
    perf.check_neighbours()
    perf.pin_labels = tuple(pin_labels.items())
    P = perf.P
    bw, bh = (perf.cols + 1) * P, (perf.rows + 1) * P
    gap = 230
    W = 60 + bw + gap + bw + 60
    H = 140 + bh + 60 + 26 * len(notes) + 40
    s = Svg(W, H)
    s.text(40, 44, title, 24, weight="800")
    s.text(40, 70, subtitle, 13, color="#475569")
    oy = 112
    s.text(60, oy - 22, "PARTS SIDE (top) — parts go in from this side", 13, weight="800", color="#0f172a")
    perf.draw(s, 60, oy, mirror=False)
    rx = 60 + bw + gap
    s.text(rx, oy - 22, "COPPER SIDE (flipped over left-to-right) — solder & wire runs here", 13,
           weight="800", color="#92400e")
    perf.draw(s, rx, oy, mirror=True)
    # legend
    lx, ly = rx, oy + bh + 34
    for i, (net, label) in enumerate(legend):
        x = lx + (i % 3) * 210
        y = ly + (i // 3) * 22
        s.line([(x, y - 4), (x + 26, y - 4)], COL[net], w=7)
        s.text(x + 34, y, label, 11.5, weight="600")
    ty = ly + 22 * ((len(legend) + 2) // 3) + 24
    s.text(lx, ty, "Terminals", 13, weight="800")
    for i, (kind, kw) in enumerate(k for k in perf.parts if k[0] == "terminal"):
        s.text(lx, ty + 22 + i * 20, kw["label"].split()[0], 12, weight="800", mono=True)
        s.text(lx + 40, ty + 22 + i * 20, kw["label"].split(None, 1)[1] if " " in kw["label"] else "", 12)
    ny = oy + bh + 34
    for i, n in enumerate(notes):
        s.text(60, ny + i * 24, n, 12.5, weight="800" if i == 0 else "400")
    s.save(name)


def main_board():
    b = Perf(24, 18)
    # Hole (c, r) is column c+1, row chr(65+r): (0, 0) = A1, top-left on the parts side.
    # 5.08 mm terminals: pins 2 holes apart along a row, wire openings toward the nearest edge.
    # Top edge (wires in from above): power taps + the two GPIO outputs.
    b.part("terminal", label="T1  ← U3 logic buck 5.1 V out", entry="up", leads=[(1, 2, "5v"), (3, 2, "gnd")])
    b.part("terminal", label="T2  → S3 board 5V pin + GND", entry="up", leads=[(5, 2, "5v"), (7, 2, "gnd")])
    b.part("terminal", label="T3  → amp VIN + GND", entry="up", leads=[(9, 2, "5v"), (11, 2, "gnd")])
    b.part("terminal", label="T4  → S3 GPIO5 (left), GPIO6 (right)", entry="up", leads=[(15, 2, "s1"), (17, 2, "s2")])
    # Bottom edge (wires in from below): the two level sensors. T6 is mirrored so both +5V pins sit on the outside.
    b.part("terminal", label="T5  ← J2 STAND (S1): +5V, OUT, GND", entry="down",
           leads=[(2, 15, "5v"), (4, 15, "o1"), (6, 15, "gnd")])
    b.part("terminal", label="T6  ← J3 BUCKET (S2): GND, OUT, +5V", entry="down",
           leads=[(16, 15, "gnd"), (18, 15, "o2"), (20, 15, "5v")])
    yel, vio, red, orn, brn, blk, gold = "#eab308", "#7c3aed", "#dc2626", "#f97316", "#78350f", "#111827", "#b8860b"
    # R1 hops over the GND run in column 12 on the parts side: its body bridges it, its legs never touch it.
    b.part("resistor", label="R1", value="4.7k", bands=[yel, vio, red, gold], leads=[(8, 8, "o1"), (13, 8, "s1")])
    b.part("resistor", label="R2", value="10k", side=1, bands=[brn, blk, orn, gold], leads=[(13, 9, "s1"), (13, 13, "gnd")])
    b.part("resistor", label="R4", value="10k", side=-1, bands=[brn, blk, orn, gold], leads=[(16, 9, "s2"), (16, 13, "gnd")])
    b.part("resistor", label="R3", value="4.7k", side=1, bands=[yel, vio, red, gold], leads=[(18, 9, "s2"), (18, 13, "o2")])
    b.part("cap", label="C3", value="470 µF 25 V", leads=[(1, 6, "5v"), (3, 6, "gnd")])
    # Copper-side runs (bare tinned wire or resistor-leg offcuts)
    b.trace("5v", [(1, 0), (23, 0)])                     # row A: +5V along the top edge
    for c in (1, 5, 9):
        b.trace("5v", [(c, 0), (c, 2)])                  # up from each + pin
    b.trace("5v", [(1, 2), (1, 15), (2, 15)])            # down column 2 to T5 +5V (C3 + on the way)
    b.trace("5v", [(23, 0), (23, 15), (20, 15)])         # down column 24 to T6 +5V
    b.trace("gnd", [(3, 4), (11, 4)])                    # row E: GND under the power taps
    for c in (3, 7, 11):
        b.trace("gnd", [(c, 2), (c, 4)])
    b.trace("gnd", [(3, 4), (3, 6)])                     # C3 −
    b.trace("gnd", [(11, 4), (11, 17)])                  # column 12: GND spine to the bottom
    b.trace("gnd", [(6, 17), (16, 17)])                  # row R: GND along the bottom edge
    b.trace("gnd", [(6, 15), (6, 17)])                   # T5 GND
    b.trace("gnd", [(16, 13), (16, 17)])                 # R4 bottom + T6 GND
    b.trace("gnd", [(11, 13), (13, 13)])                 # R2 bottom
    b.trace("o1", [(4, 15), (4, 8), (8, 8)])             # T5 OUT up to R1
    b.trace("s1", [(13, 8), (15, 8), (15, 2)])           # R1/R2 junction → T4 GPIO5
    b.trace("s1", [(13, 8), (13, 9)])
    b.trace("o2", [(18, 15), (18, 13)])                  # T6 OUT up to R3
    b.trace("s2", [(16, 9), (18, 9)])                    # R3/R4 junction
    b.trace("s2", [(17, 9), (17, 2)])                    # → T4 GPIO6
    labels = {(1, 2): "+5V", (3, 2): "GND", (5, 2): "+5V", (7, 2): "GND",
              (9, 2): "+5V", (11, 2): "GND", (15, 2): "GPIO5", (17, 2): "GPIO6",
              (2, 15): "+5V", (4, 15): "OUT", (6, 15): "GND",
              (16, 15): "GND", (18, 15): "OUT", (20, 15): "+5V"}
    notes = [
        "Hole names: column number 1–24, row letter A–R, read on the PARTS side with T1–T4 along the top. A1 = top-left.",
        "1  Mark the board edges with a fine marker: 1–24 across the top, A–R down the left. Copper side is a mirror image.",
        "2  Six blue terminals first, wire openings facing the nearest edge (T1–T4 up, T5–T6 down).",
        "3  Resistors R1–R4, then C3 (long leg + in G2, stripe − in G4). R1 lies flat across the GND run in column 12.",
        "4  Copper side: bare tinned wire, soldered at every hole it crosses. Long runs first: row A, column 2, column 24,",
        "    row E, column 12, row R. Then the short ones. Trim every leg flush after its joint.",
        "5  Beep-test: each +5V screw to T1 +5V, each GND screw to T1 GND. +5V to GND must NOT beep.",
        "6  Beep-test T5 OUT → R1 left leg, T6 OUT → R3 bottom leg, T4 GPIO5 → R1/R2 junction, T4 GPIO6 → R3/R4 junction.",
        "7  Check no solder bridges between neighbouring pins of a terminal (e.g. P3–P5–P7). Scrape any bridge with a knife.",
        "•  C2 (1000 µF) does not go here: it screws into the pump-rail side, right at U2's output, so pump noise stays off this board.",
    ]
    legend = [("5v", "+5V (logic)"), ("gnd", "GND"), ("o1", "S1 raw out (5 V)"), ("o2", "S2 raw out (5 V)"),
              ("s1", "SENS1 → GPIO5 (3.4 V)"), ("s2", "SENS2 → GPIO6 (3.4 V)")]
    render_perf(b, "Main board — 5×7 cm perfboard (24 × 18 holes)",
                "Logic power hub + the two sensor dividers. Every hole checked: no hole carries two nets.",
                notes, legend, "perfboard-main.svg", labels)
    return b


def lid_board():
    b = Perf(20, 14)
    b.part("terminal", label="T7  BTN · GND · LED → S3 (2.54 mm green)", entry="left", size="2.54",
           leads=[(1, 7, "btn"), (1, 8, "gnd"), (1, 9, "led")])
    b.part("button", label="SW1", leads=[(8, 1, "btn"), (11, 1, "btn"), (8, 3, "gnd"), (11, 3, "gnd")])
    b.part("led", label="LED1  long leg = +", leads=[(9, 12, "led"), (10, 12, "gnd")])
    red, blk, brn, gold = "#dc2626", "#111827", "#78350f", "#b8860b"
    b.part("resistor", label="R6", value="220 Ω", bands=[red, red, brn, gold], leads=[(2, 11, "led"), (6, 11, "led")])
    b.trace("btn", [(1, 7), (1, 1), (8, 1)])
    b.trace("gnd", [(1, 8), (14, 8)])
    b.trace("gnd", [(14, 3), (14, 12)])
    b.trace("gnd", [(14, 3), (11, 3)])
    b.trace("gnd", [(14, 12), (10, 12)])
    b.trace("led", [(1, 9), (1, 11), (2, 11)])
    b.trace("led", [(6, 11), (6, 12), (9, 12)])
    labels = {(1, 7): "BTN → GPIO16", (1, 8): "GND", (1, 9): "LED → GPIO15"}
    notes = [
        "Build order:",
        "1  Button centre and LED centre are exactly 10 holes (25.4 mm) apart, both in column 10½ — that matches the lid holes.",
        "2  Button first: legs go in the 4 marked holes (they splay slightly to fit). Wired corner-to-corner on purpose —",
        "    that way it works whichever way the button is turned.",
        "3  LED: long leg (+) in M10, short leg / flat side in M11. Push it up so the dome pokes through the lid hole.",
        "4  R6 220 Ω either way round. T7 is a 3-pin 2.54 mm terminal (green) — or a JST-XH header from your kit.",
        "5  Mount holes: use the board's own corner holes. Measure them and update the lid's panel_posts (MEASURE).",
    ]
    legend = [("btn", "BTN → GPIO16"), ("led", "LED → GPIO15 (via R6)"), ("gnd", "GND")]
    render_perf(b, "Lid board — 4×6 cm perfboard (20 × 14 holes)",
                "Status LED + button behind the lid. Mirror the copper side when you flip the board.",
                notes, legend, "perfboard-lid.svg", labels)
    return b


# --------------------------------------------------------------------------- breadboard

def breadboard():
    P = 24
    NC = 30
    W, H = 1540, 1150
    s = Svg(W, H)
    s.text(40, 44, "Breadboard test rig — try everything before soldering", 24, weight="800")
    s.text(40, 70, "Half-size breadboard (30 columns) from the Arduino kit. Powered by the S3's USB. "
                   "Same parts and values as the perfboards.", 13, color="#475569")
    bx, by = 330, 200
    cols_x = {c: bx + 40 + (c - 1) * P for c in range(1, NC + 1)}
    rows_y = {}
    for i, r in enumerate("abcde"):
        rows_y[r] = by + 110 + i * P
    for i, r in enumerate("fghij"):
        rows_y[r] = by + 110 + 5 * P + 30 + i * P
    rails = {"T-": by + 30, "T+": by + 30 + P, "B+": rows_y["j"] + 50, "B-": rows_y["j"] + 50 + P}
    bw = 40 + NC * P + 20
    s.rect(bx, by, bw, rails["B-"] - by + 30, fill="#f8fafc", stroke="#94a3b8", sw=2, rx=10)
    s.rect(bx + 10, rows_y["e"] + P / 2 + 2, bw - 20, 30 - 4, fill="#e2e8f0", rx=3)
    for key, y in rails.items():
        col = COL["gnd"] if key.endswith("-") else COL["5v"]
        s.line([(bx + 20, y - P / 2 + 2), (bx + bw - 20, y - P / 2 + 2)], col, w=1.5)
        s.text(bx + 14, y + 4, "−" if key.endswith("-") else "+", 14, "middle", "800", col)
        for c in range(1, NC + 1):
            if c % 6:
                s.rect(cols_x[c] - 3.5, y - 3.5, 7, 7, fill="#cbd5e1", rx=1.5)
    for c, x in cols_x.items():
        s.text(x, rows_y["a"] - 16, str(c), 9.5, "middle", "600", "#64748b", mono=True)
        for r, y in rows_y.items():
            s.rect(x - 3.5, y - 3.5, 7, 7, fill="#cbd5e1", rx=1.5)
    for r, y in rows_y.items():
        s.text(bx + 24, y + 4, r, 10, "middle", "600", "#64748b", mono=True)

    def h(c, r):
        if r in rails:
            return cols_x[c], rails[r]
        return cols_x[c], rows_y[r]

    def wire(a, b, net, via=None):
        pts = [h(*a)] + (via or []) + [h(*b)]
        s.line(pts, COL[net], w=4.5)
        for p in (pts[0], pts[-1]):
            s.circle(*p, 4, fill=COL[net])

    def offwire(a, net, side, label, level):
        x, y = h(*a)
        ex = bx - 30 if side == "L" else bx + bw + 30
        ey = by - 16 - level * 22
        s.line([(x, y), (x, ey), (ex, ey)], COL[net], w=4.5)
        s.circle(x, y, 4, fill=COL[net])
        s.text(ex + (-8 if side == "L" else 8), ey + 4, label, 12, "end" if side == "L" else "start", "700",
               COL[net])

    def railwire(r, net, label):
        x, y = h(1, r)
        x -= P
        s.line([(x, y), (bx - 30, y)], COL[net], w=4.5)
        s.circle(x, y, 4, fill=COL[net])
        s.text(bx - 38, y + 4, label, 12, "end", "700", COL[net])

    def resistor(a, b, label, value, bands):
        (x1, y1), (x2, y2) = h(*a), h(*b)
        s.line([(x1, y1), (x2, y2)], "#94a3b8", w=2)
        for p_ in ((x1, y1), (x2, y2)):
            s.circle(*p_, 3, fill="#64748b")
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        vert = abs(x1 - x2) < abs(y1 - y2)
        L, Wd = 40, 13
        bw_, bh_ = (Wd, L) if vert else (L, Wd)
        s.rect(mx - bw_ / 2, my - bh_ / 2, bw_, bh_, fill="#e7d3a6", stroke="#8a6a2c", sw=1.2, rx=6)
        for i, band in enumerate(bands):
            off = -L / 2 + L * (0.22 + 0.17 * i)
            if vert:
                s.rect(mx - Wd / 2, my + off, Wd, 3, fill=band)
            else:
                s.rect(mx + off, my - Wd / 2, 3, Wd, fill=band)
        if vert:
            s.text(mx + 11, my - 2, label, 11, "start", "800")
            s.text(mx + 11, my + 11, value, 10, "start", "600", "#475569")
        else:
            s.text(mx, my - 12, f"{label} {value}", 11, "middle", "800")

    yel, vio, red, orn, brn, blk, gold = "#eab308", "#7c3aed", "#dc2626", "#f97316", "#78350f", "#111827", "#b8860b"

    # Power in on the top rails, bridged to the bottom rails at the right end.
    railwire("T+", "5v", "S3 board 5V")
    railwire("T-", "gnd", "S3 board GND")
    rx_ = bx + bw - 8
    wire((30, "T+"), (30, "B+"), "5v", via=[(rx_, h(30, "T+")[1]), (rx_, h(30, "B+")[1])])
    wire((29, "T-"), (29, "B-"), "gnd", via=[(rx_ + 14, h(29, "T-")[1]), (rx_ + 14, h(29, "B-")[1])])

    # S1 divider: yellow → a3, R1 c3–c7, node = column 7 (top), R2 d7–h7 across the gap, h7… j7 → GND
    offwire((3, "a"), "o1", "L", "S1 yellow (OUT)", 0)
    resistor((3, "c"), (7, "c"), "R1", "4.7k", [yel, vio, red, gold])
    offwire((7, "a"), "s1", "L", "→ S3 GPIO5", 1)
    resistor((7, "d"), (7, "h"), "R2", "10k", [brn, blk, orn, gold])
    wire((7, "j"), (7, "B-"), "gnd")
    # S2 divider: same pattern on columns 10–14
    offwire((10, "a"), "o2", "L", "S2 yellow (OUT)", 2)
    resistor((10, "c"), (14, "c"), "R3", "4.7k", [yel, vio, red, gold])
    offwire((14, "a"), "s2", "R", "→ S3 GPIO6", 2)
    resistor((14, "d"), (14, "h"), "R4", "10k", [brn, blk, orn, gold])
    wire((14, "j"), (14, "B-"), "gnd")
    # LED: GPIO15 → a17, R6 c17–c21, LED long leg e21, short leg f21, j21 → GND
    offwire((17, "a"), "led", "R", "→ S3 GPIO15", 1)
    resistor((17, "c"), (21, "c"), "R6", "220 Ω", [red, red, brn, gold])
    lx_, ly_ = cols_x[21], (rows_y["e"] + rows_y["f"]) / 2
    s.line([h(21, "e"), (lx_ + 6, ly_)], "#94a3b8", w=2)
    s.line([h(21, "f"), (lx_ + 6, ly_)], "#94a3b8", w=2)
    s.circle(lx_ + 10, ly_, 11, fill="#86efac", stroke="#15803d", sw=1.5)
    s.text(lx_ + 10, ly_ + 4, "LED", 8, "middle", "800", "#14532d")
    wire((21, "j"), (21, "B-"), "gnd")
    # Button straddles the gap: legs e25 e27 f25 f27; wired corner-to-corner
    x0, x1 = cols_x[25], cols_x[27]
    y0, y1 = rows_y["e"], rows_y["f"]
    s.rect(x0 - 6, y0 - 6, x1 - x0 + 12, y1 - y0 + 12, fill="#cbd5e1", stroke="#334155", sw=1.5, rx=3)
    s.circle((x0 + x1) / 2, (y0 + y1) / 2, 11, fill="#1e293b")
    s.text((x0 + x1) / 2, y1 + 22, "SW1", 11, "middle", "800")
    offwire((25, "a"), "btn", "R", "→ S3 GPIO16", 0)
    wire((27, "j"), (27, "B-"), "gnd")
    # C3 across the bottom rails
    cx = (cols_x[3] + cols_x[4]) / 2
    cy = rails["B-"] + 52
    s.line([(cols_x[3], rails["B+"]), (cols_x[3], cy - 10)], "#94a3b8", w=2)
    s.line([(cols_x[4], rails["B-"]), (cols_x[4], cy - 10)], "#94a3b8", w=2)
    s.circle(cx, cy, 18, fill="#1e293b")
    s.text(cx, cy + 5, "C3", 11, "middle", "800", "#ffffff")
    s.text(cx + 26, cy - 2, "470 µF: long leg (+) in the + rail,", 11, "start", "700")
    s.text(cx + 26, cy + 12, "stripe (−) in the − rail", 11, "start", "700")
    s.text(cols_x[21] + 26, rails["B-"] + 40, "LED: long leg e21, short leg f21", 11, "start", "700")
    s.text(cols_x[21] + 26, rails["B-"] + 56, "SW1 straddles the gap: e25 e27 f25 f27", 11, "start", "700")

    # Off-board modules, drawn as boxes with their wires
    def module(x, y, w, h_, title, rows):
        s.rect(x, y, w, h_, fill="#f1f5f9", stroke="#475569", sw=1.5, rx=8)
        s.text(x + 12, y + 22, title, 13, weight="800")
        for i, (pin, to, net) in enumerate(rows):
            yy = y + 46 + i * 21
            s.rect(x + 12, yy - 11, 10, 10, fill=COL[net], rx=2)
            s.text(x + 30, yy - 2, pin, 11.5, "start", "700", mono=True)
            s.text(x + 160, yy - 2, to, 11.5, "start", "400", "#334155")

    my = rails["B-"] + 110
    module(40, my, 400, 160, "K1 relay module + pump (test separately)", [
        ("VCC", "+ rail", "5v"), ("GND", "− rail", "gnd"), ("IN", "GPIO4", "pump"),
        ("COM", "+ rail", "5v"), ("NO", "pump red  (D1 stripe here too)", "pump"),
        ("pump black", "− rail  (D1 other leg here)", "gnd")])
    module(470, my, 340, 140, "U4 amp (already wired)", [
        ("VIN", "+ rail (or S3 5V)", "5v"), ("GND", "− rail", "gnd"),
        ("BCLK / LRC / DIN", "GPIO38 / 39 / 40", "i2s"), ("SD, GAIN", "leave empty", "gnd")])
    module(830, my, 310, 140, "S1 / S2 level sensors", [
        ("brown", "+ rail", "5v"), ("blue", "− rail", "gnd"), ("yellow", "a3 (S1) / a10 (S2)", "o1")])
    module(830, my + 150, 310, 120, "LK1 leak probe (kit soil probe)", [
        ("VCC", "S3 3V3  (not the + rail)", "5v"), ("GND", "− rail", "gnd"),
        ("AOUT", "GPIO7 + R5 100k to − rail", "o2")])
    module(1160, my, 330, 160, "Touchscreen (arrives Dec 14)", [
        ("VCC / GND", "+ / − rail", "5v"), ("SPI 5 pins", "GPIO 8–12", "s2"),
        ("LED", "GPIO14", "led"), ("SDA / SCL / RST", "GPIO 17 / 18 / 21", "btn"),
        ("SDO, INT, SD_CS", "not connected", "gnd")])

    notes = [
        "Breadboard rules: holes a–e in a column are joined; f–j are joined; the centre gap separates them. Rails run sideways.",
        "Test one thing at a time in HA: each sensor (wet hand on the sensor face → 'Wet'), LED, button, relay click, then pump.",
        "USB limit: run the pump with the speaker quiet. Pump + amp at full volume together can brown-out a laptop USB port.",
        "Check the divider: with S1 wet, meter the GPIO5 wire to GND — expect about 3.4 V. Never more than 3.6 V.",
    ]
    for i, n in enumerate(notes):
        s.text(40, my + 200 + i * 22, n, 12.5, weight="600" if i else "800")
    s.text(40, my + 200 + len(notes) * 22, "Leak probe: read 'Leak sensor' in HA dry and with the tip in a cup of water. "
           "Without the probe, flash with -s leak_installed false.", 12.5, weight="600")
    s.save("breadboard.svg")


# --------------------------------------------------------------------------- S3 hookup

# ESP32-S3-DevKitC-1 header order, top (antenna end) to bottom (USB end). The Lonely Binary board
# uses this pinout; its screw-terminal breakout is ASSUMED to follow the same order (check the labels).
S3_LEFT = ["3V3", "3V3", "RST", "4", "5", "6", "7", "15", "16", "17", "18", "8", "3", "46",
           "9", "10", "11", "12", "13", "14", "5V", "GND"]
S3_RIGHT = ["GND", "TX", "RX", "1", "2", "42", "41", "40", "39", "38", "37", "36", "35", "0",
            "45", "48", "47", "21", "20", "19", "GND", "GND"]

# Display header, pin 1 first, as printed on the module (check the silkscreen).
DSP_PINS = [("VCC", "5V", "5v"), ("GND", "GND", "gnd"), ("LCD_CS", "10", "s2"), ("LCD_RST", "8", "s2"),
            ("LCD_RS", "9", "s2"), ("SDI(MOSI)", "11", "s2"), ("SCK", "12", "s2"), ("LED", "14", "led"),
            ("SDO(MISO)", None, None), ("CTP_SCL", "18", "btn"), ("CTP_RST", "21", "btn"),
            ("CTP_SDA", "17", "btn"), ("CTP_INT", None, None), ("SD_CS", None, None)]


def s3_hookup():
    W, H = 1560, 1740
    s = Svg(W, H)
    s.text(40, 44, "ESP32-S3 hookup — where every wire lands", 24, weight="800")
    s.text(40, 70, "The S3 plugs into its screw-terminal breakout (top-left of the box, see box-layout.svg). "
                   "Nothing is soldered to it: every wire goes under a screw.", 13, color="#475569")
    s.text(40, 90, "Screw order below is the ESP32-S3-DevKitC-1 header order. Check it against the labels printed "
                   "by each screw on YOUR breakout before wiring.", 13, weight="700", color="#b45309")

    # what lands on each screw: (side, label) -> [(text, net)]
    disp = {g: (n, i + 1) for i, (n, g, _) in enumerate(DSP_PINS) if g}
    land = {
        ("L", "3V3", 0): [("J5 LEAK pin 1 (probe power)", "o2")],
        ("L", "4"): [("Relay IN", "pump")],
        ("L", "5"): [("Main board T4 left (C16)", "s1")],
        ("L", "6"): [("Main board T4 right (C18)", "s2")],
        ("L", "7"): [("J5 LEAK pin 3 (probe OUT)", "o2"), ("R5 100k → any GND screw (pigtail)", "gnd")],
        ("L", "15"): [("LID board T7 LED (J2)", "led")],
        ("L", "16"): [("LID board T7 BTN (H2)", "btn")],
        ("L", "5V"): [("Main board T2 +5V (C6)", "5v"), ("LID display pin 1 VCC", "5v"),
                      ("R8 10k → GPIO1 (pigtail)", "5v")],
        ("L", "GND", 21): [("Main board T2 GND (C8)", "gnd"), ("LID display pin 2 GND", "gnd")],
        ("R", "GND", 0): [("J5 LEAK pin 2", "gnd"), ("LID board T7 GND (I2)", "gnd")],
        ("R", "1"): [("R8 + R9 junction (5 V monitor)", "o1")],
        ("R", "40"): [("Amp DIN", "i2s")],
        ("R", "39"): [("Amp LRC", "i2s")],
        ("R", "38"): [("Amp BCLK", "i2s")],
        ("R", "GND", 20): [("R9 10k → GPIO1 (pigtail)", "gnd")],
    }
    for g, (n, i) in disp.items():
        if g in ("5V", "GND"):
            continue
        side = "R" if g == "21" else "L"
        land[(side, g)] = [(f"LID display pin {i} {n}", "btn" if n.startswith("CTP") else
                            "led" if n == "LED" else "s2")]

    # key every entry by (side, screw index)
    def idx(k):
        pins = S3_LEFT if k[0] == "L" else S3_RIGHT
        return (k[0], k[2] if len(k) == 3 else pins.index(k[1]))
    land = {idx(k): v for k, v in land.items()}

    bx0, bx1, by0 = 600, 960, 140
    pitch = 46
    by1 = by0 + 40 + 22 * pitch
    s.rect(bx0, by0, bx1 - bx0, by1 - by0, fill="#1e3a8a", stroke="#0f172a", sw=2, rx=10, op=0.92)
    s.text((bx0 + bx1) / 2, by0 + 24, "U1 screw-terminal breakout", 13, "middle", "800", "#ffffff")
    # the S3 itself, plugged in the middle
    s.rect(bx0 + 95, by0 + 50, bx1 - bx0 - 190, 22 * pitch - 30, fill="#111827", stroke="#64748b", sw=1.5, rx=6)
    s.rect(bx0 + 120, by0 + 56, bx1 - bx0 - 240, 70, fill="#9ca3af", rx=3)
    s.text((bx0 + bx1) / 2, by0 + 96, "antenna end", 11, "middle", "700", "#111827")
    s.text((bx0 + bx1) / 2, by0 + 22 * pitch / 2 + 40, "ESP32-S3", 18, "middle", "800", "#e5e7eb")
    s.text((bx0 + bx1) / 2, by0 + 22 * pitch / 2 + 62, "plugs in,", 12, "middle", "600", "#cbd5e1")
    s.text((bx0 + bx1) / 2, by0 + 22 * pitch / 2 + 78, "never soldered", 12, "middle", "600", "#cbd5e1")
    s.rect((bx0 + bx1) / 2 - 22, by1 - 46, 44, 26, fill="#9ca3af", rx=3)
    s.text((bx0 + bx1) / 2, by1 - 6, "USB end", 11, "middle", "700", "#ffffff")

    def screw_label(name):
        return name if not name.isdigit() else f"GPIO{name}"

    for side, pins, sx in (("L", S3_LEFT, bx0 + 22), ("R", S3_RIGHT, bx1 - 22)):
        for i, name in enumerate(pins):
            y = by0 + 60 + i * pitch
            used = land.get((side, i))
            s.rect(sx - 13, y - 13, 26, 26, fill="#3b82f6" if used else "#475569", stroke="#0f172a", sw=1, rx=3)
            s.circle(sx, y, 7, fill="#e2e8f0", stroke="#0f172a", sw=1)
            s.line([(sx - 4, y - 4), (sx + 4, y + 4)], "#0f172a", w=1.5)
            lx = sx + 20 if side == "L" else sx - 20
            s.text(lx, y + 4, screw_label(name), 11.5, "start" if side == "L" else "end",
                   "800" if used else "500", "#ffffff" if used else "#94a3b8", mono=True)
            if not used:
                continue
            for j, (txt, net) in enumerate(used):
                yy = y + (j - (len(used) - 1) / 2) * 15
                if side == "L":
                    ex = 330
                    s.line([(sx - 13, y), (sx - 40, y), (sx - 40, yy), (ex, yy)], COL[net], w=3.5)
                    s.text(ex - 6, yy + 4, txt, 11.5, "end", "700", COL[net])
                else:
                    ex = 1230
                    s.line([(sx + 13, y), (sx + 40, y), (sx + 40, yy), (ex, yy)], COL[net], w=3.5)
                    s.text(ex + 6, yy + 4, txt, 11.5, "start", "700", COL[net])

    # Display header, as a standalone table on the right
    tx, ty = 1120, by1 + 70
    s.rect(tx - 20, ty - 40, 380, 40 + 14 * 26 + 70, fill="#f0fdfa", stroke="#0d9488", sw=2, rx=10)
    s.text(tx, ty - 14, "Display header (on the LID) → S3 screw", 14, weight="800", color="#0f766e")
    for i, (name, g, net) in enumerate(DSP_PINS):
        y = ty + 12 + i * 26
        s.rect(tx, y - 10, 20, 20, fill="#fbbf24" if g else "#e2e8f0", stroke="#92400e", sw=1, rx=2)
        s.text(tx + 10, y + 4, str(i + 1), 10, "middle", "800", "#0f172a", mono=True)
        s.text(tx + 30, y + 4, name, 12, "start", "700", "#0f172a", mono=True)
        s.text(tx + 150, y + 4, ("→ " + screw_label(g)) if g else "leave empty", 12, "start",
               "700" if g else "400", COL[net] if g else "#94a3b8", mono=bool(g))
    s.text(tx, ty + 14 * 26 + 12, "11 wires. Dupont female on the display pins,", 11.5, weight="600")
    s.text(tx, ty + 14 * 26 + 28, "bare tinned end under the S3 screw. Pin names", 11.5, weight="600")
    s.text(tx, ty + 14 * 26 + 44, "are printed by the header: go by the names.", 11.5, weight="600")

    # How it talks to the screen
    hx, hy = 40, by1 + 40
    s.text(hx, hy, "How the S3 talks to the screen", 15, weight="800")
    rows = [
        ("Picture (SPI)", "s2", "GPIO12 SCK clock, GPIO11 MOSI data, GPIO10 CS select, GPIO9 RS data/command, GPIO8 reset."),
        ("Touch (I²C)", "btn", "GPIO17 SDA, GPIO18 SCL: the touch chip at address 0x38 reports finger positions. GPIO21 resets it."),
        ("Backlight", "led", "GPIO14 dims the backlight (PWM). Power: 5V + GND; the module makes its own 3.3 V."),
    ]
    for i, (a, net, b) in enumerate(rows):
        y = hy + 26 + i * 22
        s.line([(hx, y - 4), (hx + 26, y - 4)], COL[net], w=7)
        s.text(hx + 36, y, a, 12.5, weight="800")
        s.text(hx + 160, y, b, 12.5)
    ny = hy + 26 + len(rows) * 22 + 16
    s.text(hx, ny, "R5, R8, R9 (pigtails): their two screws are too far apart for bare legs. Solder a short wire to the", 12.5,
           weight="700", color="#b45309")
    s.text(hx, ny + 18, "far leg, heat-shrink the joint, screw it down. R8 and R9 join at one end; one wire from that joint "
           "goes to GPIO1.", 12.5, weight="700", color="#b45309")

    mount_stack(s, 40, ny + 70)
    s.save("s3-hookup.svg")


def mount_stack(s, ox, oy):
    """End view of U1 in the box, cut across the breakout's 56 mm width, to scale (6 px/mm)."""
    k = 6
    s.text(ox, oy, "How it's mounted: end view, cut across the breakout, to scale", 15, weight="800")
    s.text(ox, oy + 20, "Floor, standoff and breakout (72 × 56 mm, measured) from enclosure.py. "
           "S3 board, headers and terminals are typical DevKit sizes, not measured.", 12, color="#475569")
    x0 = ox + 50                 # breakout left edge
    bw = 56 * k                  # breakout width
    yf = oy + 210                # floor top
    ys = yf - 6 * k              # standoff top = breakout underside
    yp = ys - round(1.6 * k)     # breakout top
    yh = yp - round(8.5 * k)     # header / terminal top
    yd = yh - round(1.6 * k)     # S3 board top
    ym = yd - round(3.2 * k)     # module can top
    holes = (x0 + 3.8 * k, x0 + bw - 3.8 * k)

    s.rect(x0 - 40, yf, bw + 80, round(2.4 * k), fill="#cbd5e1", stroke="#475569", sw=1.5)
    for cx in holes:
        s.rect(cx - 3.5 * k, ys, 7 * k, yf - ys, fill="#cbd5e1", stroke="#475569", sw=1.5)
        s.rect(cx - 2 * k, ys, 4 * k, 5 * k, fill="#d4a017", stroke="#92400e", sw=1.2)
    s.rect(x0, yp, bw, ys - yp, fill="#1e3a8a", stroke="#0f172a", sw=1.5)
    for cx in holes:
        s.line([(cx, yp), (cx, ys + 5 * k - 3)], "#334155", w=2.5)
        s.rect(cx - 3.25 * k, yp - round(1.8 * k), 6.5 * k, round(1.8 * k), fill="#94a3b8",
               stroke="#334155", sw=1.2, rx=2)
    # screw terminals along both long edges, wire entering from the outside
    for tx0, side, net in ((x0 + 7.5 * k, "L", "5v"), (x0 + bw - 15 * k, "R", "s2")):
        s.rect(tx0, yh, 7.5 * k, yp - yh, fill="#3b82f6", stroke="#0f172a", sw=1.5, rx=2)
        s.circle(tx0 + 3.75 * k, yh + 8, 7, fill="#e2e8f0", stroke="#0f172a", sw=1)
        s.line([(tx0 + 3.75 * k - 4, yh + 4), (tx0 + 3.75 * k + 4, yh + 12)], "#0f172a", w=1.5)
        wy = yp - 5 * k
        if side == "L":
            s.line([(x0 - 50, wy), (tx0 + 2 * k, wy)], COL[net], w=4)
        else:
            s.line([(tx0 + 5.5 * k, wy), (x0 + bw + 50, wy)], COL[net], w=4)
    # female headers under the S3's two pin rows (22.86 mm apart), then the S3 board and its module can
    mid = x0 + bw / 2
    for hx in (mid - 11.43 * k, mid + 11.43 * k):
        s.rect(hx - 1.27 * k, yh, 2.54 * k, yp - yh, fill="#111827", stroke="#0f172a", sw=1)
    s.rect(mid - 12.7 * k, yd, 25.4 * k, yh - yd, fill="#111827", stroke="#64748b", sw=1.2)
    s.rect(mid - 9 * k, ym, 18 * k, yd - ym, fill="#9ca3af", stroke="#475569", sw=1.2, rx=1)

    lx = x0 + bw + 140
    labels = [
        ((mid + 9 * k, ym + 8), "ESP32-S3 board: pins push into the headers. Pull straight up to remove."),
        ((mid + 12.7 * k, yh + 26), "Female headers, part of the breakout"),
        ((x0 + bw - 11.25 * k, yh + 1), "Screw terminal: stripped, tinned wire end under the screw"),
        ((x0 + bw - 1, yp + 5), "U1 screw-terminal breakout PCB, 72 × 56 mm, 4.8 mm holes"),
        ((holes[1] + 3.25 * k, yp - 5), "M3 × 6 screw, 4 of them, one per corner"),
        ((holes[1] + 2 * k - 2, ys + 20), "M3 heat-set insert, in the standoff top"),
        ((holes[1] + 3.5 * k, yf - 4), "Standoff, 6 mm, printed as part of the box"),
        ((x0 + bw + 30, yf + 7), "Box floor, 2.4 mm"),
    ]
    for i, ((px, py), txt) in enumerate(labels):
        ly = ym - 10 + i * 28
        s.line([(px, py), (lx - 30, ly - 4), (lx - 8, ly - 4)], "#64748b", w=1.2)
        s.circle(px, py, 2.5, fill="#0f172a")
        s.text(lx, ly, txt, 12.5, weight="600")

if __name__ == "__main__":
    main_board()
    lid_board()
    breadboard()
    s3_hookup()
