"""11 The 12 V input: brick, J0, fuse F1, the three splices (P1, P2, P3) with D2, and into the buck carrier.

Goes slower through tutorial 3 pages 7 and 8, and tutorial 5 page 2. Same parts and splice names.
"""
from kit import (BLK, GREY, GRN, HL, RED, arrow, box_map, callout, cover, free, heatshrink, lines, meter, new_svg, page,
                 probe, screws, ticks, wire)
from t05_power import pic_photo

NAME, TITLE = "11-12v-input", "Thirst-O-Matic tutorial 11: 12 V input, brick to buck carrier"
COPPER, SOLDER = "#d97706", "#cbd5e1"


# ------------------------------------------------------------------ parts

def glow(s, x, y, w, h):
    s.rect(x, y, w, h, fill=HL, rx=12, op=0.75)


def brick(s, x, y):
    s.rect(x, y, 96, 60, fill="#1f2937", stroke="#030712", sw=2, rx=8)
    s.text(x + 48, y + 27, "12 V BRICK", 12.5, "middle", "800", "#ffffff")
    s.text(x + 48, y + 44, "12 V 3 A", 11, "middle", "400", "#cbd5e1")


def jack(s, x, y):
    """J0 in the box wall, outside on the left. Returns the ends of its + and − pigtails."""
    s.rect(x, y - 50, 12, 100, fill="#4ade80", stroke="#166534", sw=1.5)
    s.rect(x - 12, y - 20, 12, 40, fill="#94a3b8", stroke="#334155", sw=1.5, rx=3)
    s.rect(x + 12, y - 16, 36, 32, fill="#94a3b8", stroke="#334155", sw=1.5, rx=3)
    s.text(x + 30, y + 5, "J0", 13, "middle", "800")
    return (x + 48, y - 9), (x + 48, y + 9)


def fuse(s, x, y, fitted=True, name="F1 2 A"):
    """Inline blade fuse holder, 90 wide, centred on y. fitted=False draws the fuse pulled out above it."""
    s.rect(x, y - 17, 90, 34, fill="#334155", stroke="#0f172a", sw=2, rx=6)
    fy = y - 12 if fitted else y - 72
    if not fitted:
        for dx in (32, 52):
            s.rect(x + dx, fy + 24, 7, 18, fill=SOLDER, stroke="#64748b", sw=1)
        arrow(s, (x + 104, y - 14), (x + 104, y - 62), GREY)
    s.rect(x + 14, fy, 62, 24, fill="#9ca3af", stroke="#374151", sw=1.5, rx=4)
    s.text(x + 45, fy + 17, name, 13, "middle", "800")


def d2(s, x, y0, y1):
    """D2 upright between two wires, stripe at the top (+12 V)."""
    m = (y0 + y1) / 2
    s.line([(x, y0), (x, y1)], "#94a3b8", w=5)
    s.rect(x - 14, m - 32, 28, 64, fill="#1f2937", stroke="#020617", sw=1, rx=4)
    s.rect(x - 14, m - 26, 28, 10, fill="#e5e7eb")
    s.text(x, m + 14, "D2", 13, "middle", "800", "#ffffff")


# ------------------------------------------------------------------ the whole path

def pic_path(new=(), fitted=True, lengths=False, later=False):
    """Map of the 12 V path. new: names to ring in yellow, from P1 and F1. later: fade everything after the fuse."""
    s = new_svg(790, 380)
    where = {"P1": (238, 76, 62, 48), "F1": (322, 72, 106, 56)}
    for n in new:
        glow(s, *where[n])
    brick(s, 6, 170)
    wire(s, [(102, 200), (134, 200)], BLK, 6)
    plus, minus = jack(s, 146, 200)
    wire(s, [plus, (222, plus[1]), (222, 100), (330, 100)], RED, 6)
    fuse(s, 330, 100, fitted)
    wire(s, [(420, 100), (480, 100)], RED, 6)
    wire(s, [minus, (222, minus[1]), (222, 310), (480, 310)], BLK, 6)
    heatshrink(s, 248, 100, 42, h=22)
    s.add(f"<g opacity='{0.25 if later else 1}'>")
    d2(s, 495, 100, 310)
    # carrier, turned so its IN edge faces left (as in the photo): U3 on top, − above +
    s.rect(640, 84, 144, 222, fill="#f1e6c8", stroke="#a88b4a", sw=2, rx=8)
    for y, u, job in ((101, "U3", "LOGIC"), (211, "U2", "PUMP")):
        s.rect(692, y, 78, 74, fill="#15803d", stroke="#0f172a", sw=1.5, rx=4)
        s.text(731, y + 36, u, 18, "middle", "800", "#ffffff")
        s.text(731, y + 54, job, 11, "middle", "700", "#dcfce7")
    pts = {}
    for y, u in ((122, "U3"), (232, "U2")):
        t = screws(s, 656, y, ["−", "+"], vertical=True, body="#22c55e", side="right", colors={"+": RED}, size=14)
        pts[u + "−"], pts[u + "+"] = t["−"], t["+"]
    wire(s, [(510, 95), (590, 95), (590, pts["U3+"][1]), pts["U3+"]], RED, 4)
    wire(s, [(510, 106), (570, 106), (570, pts["U2+"][1]), pts["U2+"]], RED, 4)
    wire(s, [(510, 316), (625, 316), (625, pts["U3−"][1]), pts["U3−"]], BLK, 4)
    wire(s, [(510, 304), (608, 304), (608, pts["U2−"][1]), pts["U2−"]], BLK, 4)
    for y in (100, 310):
        heatshrink(s, 470, y, 50, h=22)
    s.text(495, 68, "P2", 15, "middle", "800", RED)
    s.text(495, 350, "P3 (star ground)", 14, "middle", "800")
    if fitted:
        s.text(375, 68, "fuse F1", 14, "middle", "800")
    s.text(712, 74, "buck carrier, IN edge", 13, "middle", "800")
    s.add("</g>")
    if later:
        s.text(712, 336, "faded: comes later", 12.5, "middle", "700", GREY)
    s.text(269, 68, "P1", 15, "middle", "800")
    s.text(66, 160, "outside", 12, "middle", "700", GREY)
    s.text(236, 40, "inside the box", 12, "middle", "700", GREY)
    if lengths:
        for x, y, text in ((222, 152, "8–10 cm"), (308, 134, "8 cm"), (448, 134, "8 cm"), (300, 336, "8–10 cm"), (582, 200, "15 cm each")):
            w = len(text) * 7.4 + 12
            s.rect(x - w / 2, y - 15, w, 21, fill="#fef9c3", stroke="#a16207", sw=1.2, rx=4)
            s.text(x, y, text, 13, "middle", "800")
    else:
        s.text(300, 142, "always + side", 12, "middle", "700", RED)
        s.text(330, 334, "− side: no fuse", 12, "middle", "700", GREY)
    return s.markup()


# ------------------------------------------------------------------ step pictures

def pic_fuse_place():
    s = new_svg(790, 470)
    rows = (("Right: in the + wire, before it splits", True, "One fuse guards both red wires, D2 and both bucks."),
            ("Wrong: after the split", False, "The other red wire has no fuse. A short there gets everything the brick can give."),
            ("Wrong: in the − wire", False, "A blown fuse would leave +12 V live all through the box."))
    for i, (title, ok, why) in enumerate(rows):
        y = 30 + i * 156
        c = GRN if ok else RED
        s.rect(4, y - 24, 782, 146, stroke=c, sw=2, rx=8)
        s.text(18, y, ("✓  " if ok else "✗  ") + title, 15, weight="800", color=c)
        s.rect(24, y + 24, 60, 56, fill="#94a3b8", stroke="#334155", sw=1.5, rx=4)
        s.text(54, y + 57, "J0", 14, "middle", "800")
        p, m = y + 34, y + 72
        wire(s, [(84, p), (400, p)], RED, 5)
        wire(s, [(84, m), (440, m), (440, y + 64), (600, y + 64)], BLK, 5)
        wire(s, [(440, m), (440, y + 84), (600, y + 84)], BLK, 5)
        wire(s, [(400, p), (400, y + 22), (600, y + 22)], RED, 5)
        wire(s, [(400, p), (400, y + 44), (600, y + 44)], RED, 5)
        s.circle(400, p, 6, fill=RED)
        s.circle(440, m, 6, fill=BLK)
        s.rect(600, y + 10, 150, 86, fill="#f1e6c8", stroke="#a88b4a", sw=1.5, rx=6)
        s.text(675, y + 58, "buck carrier", 13.5, "middle", "800")
        s.text(394, y + 14, "split", 12, "end", "700", GREY)
        fx, fy = ((190, p), (470, y + 22), (190, m))[i]
        s.rect(fx, fy - 12, 74, 24, fill="#ea580c", stroke="#7c2d12", sw=1.5, rx=5)
        s.text(fx + 37, fy + 5, "F1 2 A", 13, "middle", "800", "#ffffff")
        s.text(24, y + 112, why, 13, weight="600")
    return s.markup()


def pic_cut():
    s = new_svg(790, 250)
    s.text(10, 22, "Cut four wires, 22 AWG, 15 cm each. The two ends are stripped differently.", 15, weight="800")
    for i, (lab, c) in enumerate((("U2 IN +", RED), ("U3 IN +", RED), ("U2 IN −", BLK), ("U3 IN −", BLK))):
        y = 78 + i * 40
        s.rect(190, y - 4, 40, 8, fill=COPPER, rx=3)
        s.rect(230, y - 6, 330, 12, fill=c, rx=5)
        s.rect(560, y - 4, 25, 8, fill=SOLDER, stroke="#64748b", sw=1, rx=3)
        s.rect(465, y - 13, 74, 26, fill="#fef9c3", stroke="#a16207", sw=1.2, rx=3)
        s.text(502, y + 5, lab, 13, "middle", "800")
    s.text(178, 118, "splice end", 13, "end", "800")
    s.text(178, 136, "strip 10 mm", 12.5, "end", "600", GREY)
    s.text(178, 153, "don't tin it", 12.5, "end", "600", GREY)
    s.text(600, 118, "terminal end", 13, weight="800")
    s.text(600, 136, "strip 6 mm, tin lightly", 12.5, weight="600", color=GREY)
    s.text(502, 48, "tape label", 12, "middle", "700", GREY)
    return s.markup()


def pic_polarity():
    s = new_svg(790, 270)
    brick(s, 10, 70)
    wire(s, [(106, 100), (170, 100)], BLK, 6)
    plus, minus = jack(s, 182, 100)
    wire(s, [plus, (270, plus[1]), (270, 60), (380, 60)], RED, 6)
    wire(s, [minus, (270, minus[1]), (270, 170), (380, 170)], BLK, 6)
    for y in (60, 170):
        s.line([(380, y), (396, y)], COPPER, w=6)
    r, k = meter(s, 640, 20, "12.1")
    probe(s, [r, (r[0], 225), (560, 225), (560, 60), (398, 60)], RED)
    probe(s, [k, (k[0], 205), (520, 205), (520, 170), (398, 170)], BLK)
    s.text(320, 44, "+ pigtail: tape it red", 13, "middle", "800", RED)
    s.text(320, 194, "− pigtail", 13, "middle", "800")
    lines(s, 10, 220, ["*Reads −12.1? The probes are swapped:", "the red probe must be on the + pigtail.",
                       "The meter decides. Ignore the wire colours."], 13)
    return s.markup()


def pic_technique():
    s = new_svg(790, 430)
    cells = (("1. Sleeve on first, pushed far away", 0, 0), ("2. Bare ends side by side, twist", 400, 0),
             ("3. Flux, heat from below, solder on top", 0, 215), ("4. Cool, slide the sleeve over, shrink", 400, 215))
    for i, (t, x, y) in enumerate(cells):
        s.rect(x + 4, y + 4, 382, 206, stroke="#cbd5e1", sw=1.5, rx=8)
        s.text(x + 18, y + 28, t, 14, weight="800")
        cy = y + 110
        wire(s, [(x + 14, cy), (x + 150, cy)], RED, 13)
        for dy in (-24, 24):
            wire(s, [(x + 250, cy + dy / 6), (x + 290, cy + dy), (x + 375, cy + dy)], RED, 8)
        col = COPPER if i < 2 else SOLDER
        if i == 0:
            s.line([(x + 150, cy), (x + 190, cy)], col, w=9)
            for dy in (-4, 4):
                s.line([(x + 208, cy + dy), (x + 250, cy + dy)], col, w=5)
        else:
            s.line([(x + 150, cy), (x + 250, cy)], col, w=15)
            if i == 1:
                for k in range(8):
                    s.line([(x + 156 + k * 12, cy - 8), (x + 164 + k * 12, cy + 8)], "#78350f", w=2.5)
        if i < 3:
            heatshrink(s, x + 34, cy, 72, h=26, shrunk=False)
        else:
            heatshrink(s, x + 128, cy, 144, h=28)
        if i == 0:
            s.text(x + 70, cy + 38, "sleeve", 12, "middle", "700", GREY)
        if i == 1:
            s.text(x + 200, cy + 44, "10 mm of bare wire, twisted together", 12, "middle", "700", GREY)
        if i == 2:
            s.line([(x + 205, cy + 9), (x + 160, cy + 62)], "#94a3b8", w=9)
            s.line([(x + 160, cy + 62), (x + 132, cy + 92)], "#1d4ed8", w=20)
            s.line([(x + 208, cy - 9), (x + 232, cy - 58)], "#94a3b8", w=4)
            s.text(x + 240, cy - 50, "solder", 12, weight="700", color=GREY)
            s.text(x + 176, cy + 80, "iron", 12, weight="700", color=GREY)
        if i == 3:
            for dx in (0, 144):
                s.line([(x + 128 + dx, cy + 18), (x + 128 + dx, cy + 40)], GREY, w=1.5)
            s.text(x + 200, cy + 56, "covers at least 5 mm of insulation each end", 12, "middle", "700", GREY)
    return s.markup()


def bundle(s, x, y, w=70, soldered=False):
    """A bare splice with the outline of the sleeve that will cover it."""
    s.line([(x, y), (x + w, y)], SOLDER if soldered else COPPER, w=17)
    for k in range(int(w // 11)):
        s.line([(x + 5 + k * 11, y - 8), (x + 12 + k * 11, y + 8)], "#78350f" if not soldered else "#64748b", w=2)
    s.add(f"<rect x='{x - 16}' y='{y - 20}' width='{w + 32}' height='40' rx='10' fill='none' stroke='#1f2937' "
          "stroke-width='2' stroke-dasharray='6 4'/>")


def pic_p1():
    s = new_svg(790, 220)
    plus, minus = jack(s, 20, 110)
    wire(s, [minus, (110, minus[1]), (110, 185), (210, 185)], BLK, 7)
    s.text(218, 190, "− pigtail: leave it for P3", 13, weight="700", color=GREY)
    wire(s, [plus, (110, plus[1]), (110, 90), (250, 90)], RED, 7)
    glow(s, 226, 62, 118, 56)
    bundle(s, 250, 90)
    wire(s, [(320, 90), (470, 90)], RED, 10)
    fuse(s, 470, 90, fitted=False)
    wire(s, [(560, 90), (700, 90)], RED, 10)
    s.line([(700, 90), (722, 90)], COPPER, w=9)
    s.text(285, 48, "P1", 16, "middle", "800")
    s.text(160, 76, "+ pigtail", 13, "middle", "800", RED)
    s.text(395, 76, "either lead", 13, "middle", "700", GREY)
    s.text(712, 122, "other lead: free, for P2", 13, "middle", "700", GREY)
    s.text(590, 42, "fuse out while you solder", 13, weight="800")
    return s.markup()


def pic_p23(stage):
    """Close-up of P2 and P3 with D2 bent into a U between them. stage 2: P2 being made; 3: P3 being made."""
    s = new_svg(790, 400)
    y2, y3, x = 110, 300, 290
    dx = 470
    glow(s, x - 24, (y2 if stage == 2 else y3) - 30, 118, 60)
    glow(s, 438, 36 if stage == 2 else 312, 330, 64)
    if stage == 2:
        glow(s, dx - 26, 104, 52, 202)
    # into the joints from the left
    fuse(s, 40, y2, fitted=False)
    wire(s, [(130, y2), (x, y2)], RED, 10)
    late = 1 if stage == 3 else 0.3
    s.add(f"<g opacity='{late}'>")
    wire(s, [(40, y3), (x, y3)], BLK, 8)
    s.text(40, y3 - 16, "− pigtail from J0", 13, weight="800")
    s.add("</g>")
    # out of the joints to the right
    for y, c, names in ((y2, RED, ("U2 IN +", "U3 IN +")), (y3, BLK, ("U2 IN −", "U3 IN −"))):
        op = 1 if y == y2 or stage == 3 else 0.3
        s.add(f"<g opacity='{op}'>")
        up = y == y2
        for i, nm in enumerate(names):
            yy = y - 58 + i * 34 if up else y + 24 + i * 34
            wire(s, [(x + 70, y + (-6 if up else 6)), (x + 150, yy), (650, yy)], c, 6)
            s.line([(650, yy), (668, yy)], SOLDER, w=6)
            s.text(678, yy + 5, nm, 14, weight="800", color=c)
        s.add("</g>")
    # D2, a U that opens to the left
    s.line([(x + 60, y2 + 6), (dx, y2 + 6)], "#94a3b8", w=5)
    s.line([(x + 60 if stage == 3 else x + 110, y3 - 6), (dx, y3 - 6)], "#94a3b8", w=5)
    d2(s, dx, y2 + 6, y3 - 6)
    for y in (y2 + 6, y3 - 6):
        heatshrink(s, x + 98, y, dx - x - 108, h=12)
    bundle(s, x, y2, soldered=stage == 3)
    if stage == 3:
        bundle(s, x, y3)
        heatshrink(s, x - 16, y2, 102, h=30)
    callout(s, (dx + 14, (y2 + y3) / 2 - 21), (540, 178), ["stripe at the P2 end (+12 V)"], RED, 13.5)
    callout(s, (dx - 40, y2 + 6), (540, 214), ["a small sleeve on each bare leg"], BLK, 13)
    s.text(x + 35, y2 - 32, "P2", 16, "middle", "800", RED)
    s.text(x + 35, y3 + 44, "P3", 16, "middle", "800", BLK if stage == 3 else GREY)
    s.text(200, y2 + 36, "fuse holder's free lead", 13, "middle", "700", GREY)
    s.text(x - 40, (y2 + y3) / 2 + 4, "D2 bent into a U", 13, "middle", "700", GREY)
    return s.markup()


def pic_diode_check():
    s = new_svg(790, 260)
    for ox, reading, good in ((0, "0.25", "Right: a small number"), (400, "OL", "Right: OL (nothing)")):
        r, k = meter(s, ox + 230, 40, reading, "diode")
        s.text(ox + 100, 24, "Probes swapped" if not ox else "Probes matched", 14, "middle", "800")
        for y, c, nm in ((80, RED, "red wire end"), (150, BLK, "black wire end")):
            wire(s, [(ox + 10, y), (ox + 100, y)], c, 7)
            s.line([(ox + 100, y), (ox + 118, y)], SOLDER, w=7)
            s.text(ox + 55, y - 12, nm, 12.5, "middle", "700", c)
        # which wire each probe lands on
        yr, yk = (150, 80) if not ox else (80, 150)
        probe(s, [r, (r[0], 236), (ox + 205, 236), (ox + 205, yr), (ox + 120, yr)], RED)
        probe(s, [k, (k[0], 216), (ox + 180, 216), (ox + 180, yk), (ox + 120, yk)], BLK)
        s.text(ox + 80, 200, good, 13, "middle", "800", GRN)
    return s.markup()


def pic_fuse_test():
    s = new_svg(790, 270)
    for ox, fitted, reading, t in ((0, False, "0.0", "A. Fuse out: about 0 V"), (400, True, "12.1", "B. Fuse in: about 12 V")):
        s.text(ox + 10, 22, t, 15, weight="800")
        s.rect(ox + 6, 120, 40, 60, fill="#94a3b8", stroke="#334155", sw=1.5, rx=4)
        s.text(ox + 26, 155, "J0", 13, "middle", "800")
        wire(s, [(ox + 46, 132), (ox + 70, 132)], RED, 6)
        fuse(s, ox + 70, 132, fitted)
        wire(s, [(ox + 160, 132), (ox + 190, 132)], RED, 6)
        wire(s, [(ox + 46, 172), (ox + 190, 172)], BLK, 6)
        r, k = meter(s, ox + 252, 40, reading)
        probe(s, [r, (r[0], 250), (ox + 238, 250), (ox + 238, 132), (ox + 192, 132)], RED)
        probe(s, [k, (k[0], 228), (ox + 216, 228), (ox + 216, 172), (ox + 192, 172)], BLK)
    return s.markup()


def pic_carrier_in():
    """IN edge as it sits in the box, seen from above with the connector wall toward you."""
    s = new_svg(790, 260)
    s.rect(150, 14, 490, 130, fill="#f1e6c8", stroke="#a88b4a", sw=2, rx=8)
    for bx, u, job in ((190, "U3", "LOGIC"), (440, "U2", "PUMP")):
        s.rect(bx, 0, 160, 66, fill="#15803d", stroke="#0f172a", sw=1.5, rx=4)
        s.text(bx + 80, 42, f"{u} {job}", 16, "middle", "800", "#ffffff")
        t = screws(s, bx + 54, 112, ["−", "+"], body="#22c55e", side="up", colors={"+": RED}, pitch=52, size=17)
        for sign, c, lab in (("−", BLK, f"{u} IN −"), ("+", RED, f"{u} IN +")):
            tx, ty = t[sign]
            glow(s, tx - 13, ty + 18, 26, 72)
            wire(s, [(tx, ty + 6), (tx, 196)], c, 7)
            lx = tx - 40 if sign == "−" else tx + 40
            s.rect(lx - 35, 168, 70, 24, fill="#fef9c3", stroke="#a16207", sw=1.2, rx=3)
            s.text(lx, 185, lab, 13, "middle", "800", c)
    s.rect(100, 214, 590, 14, fill="#4ade80", stroke="#166534", sw=1.5)
    s.text(395, 248, "connector wall, toward you", 13, "middle", "700", GREY)
    return s.markup()


def pic_power():
    s = new_svg(790, 330)
    s.rect(40, 60, 330, 220, fill="#f1e6c8", stroke="#a88b4a", sw=2, rx=8)
    for bx, u, job in ((70, "U3", "LOGIC"), (230, "U2", "PUMP")):
        s.rect(bx, 124, 110, 90, fill="#15803d", stroke="#0f172a", sw=1.5, rx=4)
        s.text(bx + 55, 168, u, 20, "middle", "800", "#ffffff")
        s.text(bx + 55, 188, job, 11, "middle", "700", "#dcfce7")
        o = screws(s, bx + 38, 90, ["−", "+"], body="#22c55e", side="up", colors={"+": RED}, pitch=34, size=14)
        i = screws(s, bx + 38, 250, ["−", "+"], body="#22c55e", side="down", colors={"+": RED}, pitch=34, size=14)
        s.text(bx + 55, 232, f"{u} IN", 12, "middle", "800")
        s.text(bx + 55, 118, f"{u} OUT", 12, "middle", "800")
        wire(s, [i["−"], (i["−"][0], 322)], BLK, 5)
        wire(s, [i["+"], (i["+"][0], 322)], RED, 5)
        if u == "U2":
            r, k = meter(s, 620, 60, "5.12")
            probe(s, [r, (r[0], 292), (520, 292), (520, 30), (o["+"][0] + 40, 30), o["+"]], RED)
            probe(s, [k, (k[0], 268), (560, 268), (560, 8), (o["−"][0] - 30, 8), o["−"]], BLK)
    lines(s, 392, 110, ["*IN: about 12 V", "*OUT: 5.05 to 5.15 V", "", "Nothing wired", "to OUT yet"], 13)
    return s.markup()


# ------------------------------------------------------------------ pages

def sections():
    return [
        cover("12 V input: from the brick to the buck carrier",
              "One jack, one fuse, three splices, four wires. This sheet takes tutorial 3's harness slowly, then connects it.",
              pic_path(),
              [("1", "J0: the panel DC jack with pigtails (short wires already on it), and its nut"),
               ("1", "F1: the inline blade fuse holder and a 2 A fuse, plus a spare fuse"),
               ("1", "D2: 1N5822 diode (the fat black one with a grey stripe)"),
               ("", "22 AWG red and black wire, about 40 cm of each (30 cm to use, the rest to practise on)"),
               ("", "Heat shrink in several sizes, solder, flux pen, masking tape, electrical tape (some red), marker, zip ties"),
               ("", "Iron, stripper, cutters, small flat screwdriver, meter, a clamp or helping hands"),
               ("", "The printed box, and the finished buck carrier")],
              ["<b>Don't cut the brick's cord.</b> Its plug pushes into J0. Every splice is inside the box.",
               "<b>Unplug the brick</b> before you touch any bare wire. Only steps 3, 8 and 10 use power.",
               "Slide the heat shrink on <b>before</b> you twist.",
               "The fuse stays <b>out of its holder</b> until step 8."],
              h="3.7in", note="A map, not to scale. The dark sleeves are the three splices. Red is +12 V, black is ground (−).",
              before="tutorial 0 (tinning, heat shrink, the meter). Steps 1 to 8 replace tutorial 3, pages 7 and 8. "
                     "Steps 9 and 10 replace tutorial 5, page 2, once the carrier is screwed into the box (tutorial 4)."),
        page(1, "Where the fuse goes, and why", "In the + wire, right after J0, before the wire splits in two.", pic_fuse_place(),
             ["Still have the bench setup from the buck carrier sheet? <b>Unplug the brick</b>, then take the jack and fuse holder off the strip.",
              "Find your fuse. It should say <b>2</b>, for 2 amps. Keep a spare with it.",
              "Beep test the fuse: one probe on each blade. It <b>beeps</b>. No beep means it's blown."],
             learn=[("What a fuse does.", "It's a thin strip of metal that melts when too much current flows. If a wire inside the box ever shorts to ground, "
                     "the strip melts and cuts the power. The brick may switch itself off first. Either way, unplug it and find the short."),
                    ("Why 2 A?", "The whole box uses under 1 A, so 2 A never blows in normal use, and it's low enough to protect the 22 AWG wire. "
                     "The brick can give 3 A. Never fit a bigger fuse, and never bridge one with wire or foil.")],
             extra="<p class='tip'><b>Which way round?</b> A fuse has no + or −. Either lead of the holder can face J0.</p>", h="4.9in", warn="Brick unplugged"),
        page(2, "How long to cut everything", "The run is short: J0 sits right in front of the carrier, under 4 cm from the IN screws. The extra is so you can solder outside the box.",
             [(pic_path(lengths=True), "3.0in"), (pic_cut(), "2.05in")],
             ["Cut the two red and two black wires. Strip 10 mm at one end and 6 mm at the other. Tin only the 6 mm end.",
              "Label them near the tinned end: <b>U2 IN +</b>, <b>U3 IN +</b>, <b>U2 IN −</b>, <b>U3 IN −</b>.",
              "Pull the <b>fuse out</b> of its holder if it's still in. Trim the holder's leads and strip 10 mm on both. Holder came as one closed loop of wire? Cut the loop in the middle."],
             extra=ticks([("U2 IN + and U3 IN + (red, 22 AWG)", "2", "<b>15 cm</b> each", "About 10 cm, once trimmed at the carrier"),
                          ("U2 IN − and U3 IN − (black, 22 AWG)", "2", "<b>15 cm</b> each", "The same as the red ones"),
                          ("J0's pigtails", "2", "<b>8 to 10 cm</b>, both the same", "Already shorter? Leave them as they are"),
                          ("Fuse holder leads", "2", "<b>8 cm</b> each side", "5 cm still works if yours are already cut"),
                          ("Big sleeves, for P1, P2 and P3", "3", "<b>30 mm</b> each", "Covers the joint and some insulation"),
                          ("Small sleeves, for D2's legs", "2", "<b>About 12 mm</b> each", "Cut to fit once the legs are bent")],
                         head=["What", "How many", "Cut to", "Note"], cls="small")
             + "<p class='tip'>These lengths come from the box drawing. They haven't been tried yet, so lay each piece in the box before you trim it. "
               "Too long can be trimmed. Too short means another splice.</p>", warn="Brick unplugged"),
        page(3, "Fit the jack and find its + wire", "J0 goes in the wall first: the fuse holder won't fit through its hole later.",
             pic_polarity(),
             ["Pass J0's pigtails in through the 12V hole from <b>outside</b>. Line up the flats. Nut on from inside: finger-tight, plus a quarter turn.",
              "Trim both pigtails to the same length, strip 10 mm, and tape them down well apart.",
              "Meter on DC volts. Plug in the brick. Touch one probe to each pigtail. No minus sign? The red probe is on the <b>+</b> pigtail.",
              "<b>Unplug</b>, then mark that pigtail with red tape.",
              "Label the other pigtail <b>−</b>."],
             warn="Brick plugged in only for the + check. Never let the two pigtails touch.", h="3.0in"),
        page(4, "How to make a splice", "A splice joins wires without a connector. Practise this one on scrap first.", pic_technique(),
             ["Practice piece: one scrap wire joined to two others, like the picture.",
              "Slide a sleeve about 30 mm long onto the single wire. Push it well away from the heat.",
              "Strip 10 mm on all three. Lay the bare ends side by side, pointing at each other, and twist them into one bundle.",
              "Flux it. Hold the iron under the bundle and feed solder in from the top until it has soaked right through.",
              "Let it cool for 10 seconds without moving it. Snip off any sharp strand.",
              "<b>Tug each wire.</b> None may move. Then slide the sleeve over and shrink it.",
              "Beep test end to end: <b>beep</b> on both wires."],
             learn=("What size of sleeve?", "The smallest one that still slides over the finished bundle. Shrink tube closes to about half its width. "
                    "Test it on the twisted wires before you solder."), h="4.4in"),
        page(5, "Splice P1: jack to fuse", "J0's + pigtail to either lead of the fuse holder. Two wires, one joint.",
             [(pic_path(("P1", "F1"), fitted=False, later=True), "3.1in"), (pic_p1(), "2.1in")],
             ["Box on its back, pigtails pulled up and out, so the iron stays away from the plastic.",
              "Sleeve onto the fuse holder's lead. Push it up against the holder.",
              "Twist the <b>+ pigtail</b> (red tape) and the fuse holder's lead together. Solder.",
              "Tug. Beep test: the bare joint to J0's <b>− pigtail</b>, <b>no beep</b>.",
              "Slide the sleeve over the joint and shrink it."],
             warn="Brick unplugged. Fuse out.",
             learn=("Thick wire, thin wire.", "The fuse holder's leads are probably thicker than the pigtail. Rest the iron on the thick one: it takes longer to heat. "
                    "Solder that sits on top in a ball means the wire isn't hot enough yet."),
             extra="<p class='tip warn'><b>P1 is the one joint the fuse can't protect</b>, because it comes before the fuse. Keep it short, sleeve it fully, "
                   "and leave no strand poking out.</p>"),
        page(6, "Splice P2: fuse to both bucks", "Four things in one joint: the fuse holder's free lead, two red wires, and D2's striped leg.", pic_p23(2),
             ["Bend both of D2's legs the same way, to make a <b>U</b>. Start each bend at least 3 mm from the black body.",
              "Put a small sleeve on each D2 leg, from the black body to the last 10 mm. Shrink it. Tin the bare ends.",
              "Slide the big sleeve onto the <b>fuse holder's</b> lead.",
              "Lay the fuse holder's lead against the two red wires (their untinned ends) and D2's <b>striped</b> leg. Twist the wires around D2's leg: the leg is too stiff to twist.",
              "<b>Look at D2 again.</b> The striped end is the one in this joint.",
              "Flux and solder until it soaks through. Be quick on D2's leg, then let it cool.",
              "Tug all four. Slide the big sleeve over and shrink it."],
             warn="Brick unplugged. Fuse out.",
             learn=("What D2 does.", "It guards against a wrong brick. Normally it does nothing. If a brick with + and − swapped is ever plugged in, "
                    "D2 takes the current itself, so the bucks don't get the reversed voltage. Fitted backwards, it shorts out the good brick."), h="4.3in"),
        page(7, "Splice P3: the star ground", "The same again on the − side: J0's − pigtail, two black wires, and D2's other leg.", pic_p23(3),
             ["Slide the big sleeve onto J0's <b>− pigtail</b>.",
              "Lay the − pigtail against the two black wires and D2's <b>plain</b> leg. Twist, flux, solder.",
              "Tug all four. Sleeve over, shrink.",
              "Look along D2: no bare metal between the two big sleeves. If you can see any, wrap it in electrical tape now.",
              "Zip-tie the four wires together about 2 cm after the splices, so a pull doesn't land on the joints."],
             warn="Brick unplugged. Fuse out.",
             learn=("Star ground", "means every ground wire comes back to one point, and P3 is that point. The pump's current goes home on its own wire, "
                    "so it can't disturb the electronics."), h="4.3in"),
        page(8, "Test it before it meets the carrier", "First with no power, then with. The carrier isn't connected yet.",
             [(pic_diode_check(), "2.45in"), (pic_fuse_test(), "2.55in")],
             ["Fuse still out, brick unplugged. Meter on the <b>diode</b> setting (an arrow pointing at a bar). Red probe on a <b>black</b> wire, black probe on a <b>red</b> wire: a small number, about <b>0.1 to 0.4</b>.",
              "Swap the probes: <b>OL</b>. If it's the other way round, D2 is backwards. Stop and redo it.",
              "Beep test: both red ends <b>beep</b> to each other. Both black ends <b>beep</b> to each other.",
              "Tape the four wire ends to the bench, well apart. Meter to <b>DC volts</b>. <b>A.</b> Fuse still out, plug in the brick: <b>each</b> red end reads about <b>0 V</b> against a black end. So nothing gets around the fuse.",
              "<b>Unplug.</b> Push the fuse in. <b>B.</b> Plug in: each red end reads about <b>+12 V</b> against a black end.",
              "<b>Unplug.</b> Touch D2: it's cold."],
             warn="Wire ends taped apart. Unplug before you touch the fuse or any bare end.",
             extra="<p class='tip warn'><b>12 V in test A?</b> Something goes around the fuse. Unplug, and check that P1 and P2 are on opposite sides of the holder.</p>"),
        page(9, "Four wires into the carrier", "One wire per screw. That's why the wires were joined in splices and not at the terminals.",
             [(pic_carrier_in(), "2.6in"), (pic_photo(), "2.9in")],
             ["Pull the <b>fuse out</b> again.",
              "Lay the wires from J0 to the carrier's IN edge. Too long? Move the label back first, then trim, strip 6 mm and tin.",
              "<b>U2 IN +</b> and <b>U2 IN −</b> into U2's IN terminal. <b>U3 IN +</b> and <b>U3 IN −</b> into U3's. Seen with the wall toward you, <b>− is left and + is right</b>.",
              "Insulation right up to the terminal, no bare copper showing. Tighten. Tug each one.",
              "Read all four labels again against the signs. A reversed buck will probably die.",
              "Lay the fuse holder on the floor of the box, in the gap between the connector wall and the boards. Not under a board: you must be able to pull the fuse with only the lid off."],
             warn="Brick unplugged. Fuse out."),
        page(10, "First power into the carrier", "Two readings at each buck: 12 V going in, 5.1 V coming out.", pic_power(),
             ["Nothing wired to either <b>OUT</b> terminal yet. (Already wired them? Take the ESP32-S3 out of its base and unplug J1 to J5 first.)",
              "Beep test each IN terminal: red probe on +, black on −. A short chirp is fine. A <b>steady beep</b> is not: stop and find it.",
              "Fuse in, then plug in the brick. Any smell, smoke or heat: <b>unplug first</b>, then look.",
              "Meter to <b>DC volts</b>. Take the four readings below. Don't let the probe tips touch each other.",
              "<b>Unplug.</b> Wait for U2 OUT to fall to 0 V: C2 holds its charge for a while.",
              "Write <b>12V ONLY</b> on a label next to J0 and on the brick.",
              "Carry on with tutorial 5, page 3."],
             warn="Hands off bare metal while it's plugged in.",
             extra=ticks([("U3 IN, + to −", "About 12 V", ""), ("U3 OUT, + to −", "5.05 to 5.15 V", "5.11 V"),
                          ("U2 IN, + to −", "About 12 V", ""), ("U2 OUT, + to −", "5.05 to 5.15 V", "5.12 V")],
                         head=["Where", "Expect", "On the bench, Dec 18"]), h="3.6in"),
        free("?", "If something's wrong", "Unplug first, every time. Then work down this list.",
             ticks([("0 V at both INs", "Fuse not pushed in, or blown", "Pull it and beep test it. Good? Then check P1 and P2 for a loose joint."),
                    ("The fuse blew", "A short after the fuse, or + and − swapped", "Don't just fit another one. Unplug. Do the swap check below. Then take the four wires off the "
                     "carrier, repeat step 8's diode test, and beep test each IN terminal, red probe on +."),
                    ("0 V, or the brick's light blinks", "D2 is backwards, the pigtails were mixed up in step 3, or something is shorted", "Unplug. Do the swap check below. Then take the wires off the carrier: step 8's diode test finds a backwards D2. The brick may switch itself off before the fuse blows."),
                    ("D2 is warm or hot", "D2 is backwards, or the brick has + and − swapped", "Unplug at once. Do the swap check below, and look at D2's stripe. Beep test the fuse. Then, wires off the carrier, repeat step 8's diode test: D2 may be damaged."),
                    ("The meter reads −12 V", "The meter's probes are swapped", "Red probe on a red wire, black probe on a black one."),
                    ("12 V at one IN only", "One wire is loose", "Tug it at the screw, then at the splice."),
                    ("12 V in, but not 5.1 V out", "That buck needs setting, or is damaged", "Connect nothing to OUT. Go back to the buck carrier sheet, step 5.")],
                   head=["What you see", "Likely cause", "What to do"])
             + "<h2>Swap check: are + and − the right way round?</h2><p>Brick unplugged, <b>fuse out</b>. Meter on DC volts. Red probe in the fuse holder's slot on the "
               "<b>J0 side</b>, black probe on a black wire's end or its IN − screw. Plug in and read it, then unplug. <b>+12 V</b>: right. <b>−12 V</b>: swapped. "
               "Check the brick's plug first (the centre must be +). If the plug is right, the pigtails were mixed up: redo P1 and P3. About 0 V? You're in the other slot.</p>"
             + "<h2>The rules for this fuse</h2><ul><li>Only ever a <b>2 A</b> blade fuse.</li><li>Unplug the brick before you pull it or push it in.</li>"
               "<li>A fuse that blows twice is telling you something is shorted. Find it before you fit a third.</li></ul>"
             + f"<h2>Where it all sits</h2><div class='pic' style='height:3.2in'>{box_map('carrier')}</div>"),
    ]
