"""10 GX12 connectors: every wire that meets a GX12, first by technique (A to F), then connector by connector."""
from kit import (BLK, BLUE, GREY, GRN, ORG, RED, YEL, arrow, callout, cover, free, gx12_back, heatshrink, lines, new_svg,
                 page, screws, ticks, wire)
from t03_panel import pic_cup

NAME, TITLE = "10-gx12-connectors", "Thirst-O-Matic tutorial 10: GX12 connectors, by technique and by connector"
METAL, EDGE, CORE, CUP = "#cbd5e1", "#475569", "#1f2937", "#fbbf24"
TECH = "#15803d"


def badge(s, x, y, letter, r=13):
    s.circle(x, y, r, fill=TECH, stroke="#ffffff", sw=2)
    s.text(x, y + r * 0.4, letter, r * 1.2, "middle", "800", "#ffffff")


def tag(letter):
    return f"<b style='color:{TECH}'>{letter}</b>"


# ------------------------------------------------------------------ pictures: overview

# connector: rows of (inside end, inside technique, pin, colour, outside wire, outside technique)
PATHS = {
    "J1 PUMP": ("2-pin", "Pump", [("Relay NO screw", "E", "1  +5V_P", RED, "pump red"), ("U2 OUT − wire", "D", "2  GND", BLK, "pump black")]),
    "J2 STAND": ("3-pin", "Sensor adapter", [("T5 +5V screw", "E", "1  +5V", RED, "VCC, red"), ("T5 GND screw", "E", "2  GND", BLK, "GND, black"),
                                             ("T5 OUT screw", "E", "3  OUT", GRN, "OUT, green")]),
    "J3 BUCKET": ("3-pin", "Sensor adapter", [("T6 +5V screw", "E", "1  +5V", RED, "VCC, red"), ("T6 GND screw", "E", "2  GND", BLK, "GND, black"),
                                              ("T6 OUT screw", "E", "3  OUT", GRN, "OUT, green")]),
    "J5 LEAK": ("3-pin", "Leak probe", [("S3 3V3 screw", "E", "1  +3V3", ORG, "VCC"), ("S3 GND screw + R5", "E", "2  GND", BLK, "GND"),
                                        ("S3 GPIO7 screw + R5", "E", "3  OUT", YEL, "AOUT")]),
    "J4 SPKR": ("2-pin", "Speaker box", [("Amp + screw", "E", "1  SPK+", RED, "pin 1"), ("Amp − screw", "E", "2  SPK−", BLK, "pin 2")]),
}


def path(s, name, y, gap=44, out="D"):
    """One connector's whole run, box side on the left, outside on the right, a technique letter on every joint."""
    kind, device, rows = PATHS[name]
    h = gap * len(rows)
    cup = "B" if name == "J1 PUMP" else "A"
    s.rect(300, y, 72, h, fill=METAL, stroke=EDGE, sw=2, rx=6)
    s.rect(392, y, 82, h, fill="#94a3b8", stroke="#334155", sw=2, rx=6)
    s.text(336, y - 8, f"{name} socket", 12.5, "middle", "800")
    s.text(440, y - 8, "plug", 12.5, "middle", "800")
    s.rect(690, y, 95, h, fill="#e0f2fe", stroke="#0369a1", sw=2, rx=6)
    s.text(737, y - 8, device, 12.5, "middle", "800")
    for i, (inside, tech, pin, col, lab) in enumerate(rows):
        yy = y + gap * (i + 0.5)
        s.text(8, yy + 4, inside, 12.5, "start", "700")
        wire(s, [(165, yy), (300, yy)], col, 5)
        wire(s, [(474, yy), (690, yy)], col, 5)
        s.line([(372, yy), (392, yy)], "#94a3b8", w=5)
        s.text(312, yy + 4, pin, 11.5, "start", "800")
        s.text(433, yy + 4, f"pin {i + 1}", 11.5, "middle", "800")
        s.text(737, yy + 4, lab, 11.5, "middle", "800")
        badge(s, 165, yy, tech)
        badge(s, 288, yy, cup)
        badge(s, 487, yy, "C")
        if out:
            badge(s, 600, yy, out)


def pic_all():
    s = new_svg(790, 625)
    y = 30
    for name in ("J1 PUMP", "J5 LEAK", "J2 STAND", "J3 BUCKET", "J4 SPKR"):
        path(s, name, y, 30, None if name == "J4 SPKR" else "D")
        y += 30 * len(PATHS[name][2]) + 36
    s.text(230, 615, "← inside the box", 13, "middle", "800", GREY)
    s.text(580, 615, "outside the box →", 13, "middle", "800", GREY)
    return s.markup()


def pic_one(name, out="D"):
    n = len(PATHS[name][2])
    s = new_svg(790, 50 + 46 * n)
    path(s, name, 32, 46, out)
    return s.markup()


# ------------------------------------------------------------------ pictures: the two halves

def plug_side(s, x, y):
    """A cable plug taken apart, seen from the side. Cable comes in from the left."""
    s.add(f"<path d='M{x},{y - 16} h26 v-12 h22 v56 h-22 v-12 h-26 z' fill='#94a3b8' stroke='#334155' stroke-width='2'/>")
    for dy in (-20, 20):
        s.circle(x + 37, y + dy, 5, fill="#f1f5f9", stroke="#334155", sw=1.5)
    s.rect(x + 48, y - 24, 90, 48, fill="#94a3b8", stroke="#334155", sw=2, rx=4)
    s.rect(x + 215, y - 20, 60, 40, fill=CORE, stroke="#0f172a", rx=3)
    for dy in (-10, 10):
        s.rect(x + 190, y + dy - 5, 26, 10, fill=CUP, stroke="#78350f", sw=1.5, rx=3)
    s.rect(x + 238, y - 28, 34, 56, fill="#e2e8f0", stroke=EDGE, sw=2, rx=4)
    for i in range(4):
        s.line([(x + 244 + i * 7, y - 25), (x + 244 + i * 7, y + 25)], EDGE, w=1)


def pic_halves():
    s = new_svg(790, 560)
    s.text(10, 22, "PANEL SOCKET (in the box wall)", 15, weight="800")
    x, y = 60, 100
    for dy in (-10, 10):
        s.rect(x, y + dy - 5, 28, 10, fill=CUP, stroke="#78350f", sw=1.5, rx=3)
    s.rect(x + 28, y - 26, 70, 52, fill=METAL, stroke=EDGE, sw=2)
    s.rect(x + 52, y - 36, 18, 72, fill="#e2e8f0", stroke=EDGE, sw=2, rx=3)
    s.rect(x + 98, y - 36, 9, 72, fill=METAL, stroke=EDGE, sw=2)
    s.rect(x + 107, y - 29, 40, 58, fill=METAL, stroke=EDGE, sw=2, rx=2)
    s.text(x + 14, y + 62, "cups", 12, "middle", "700")
    s.text(x + 61, y + 62, "nut", 12, "middle", "700")
    s.text(x + 125, y + 62, "front", 12, "middle", "700")
    s.text(330, 22, "CABLE PLUG (taken apart)", 15, weight="800")
    plug_side(s, 400, 100)
    wire(s, [(330, 100), (398, 100)], "#374151", 14)
    for tx, t in ((424, "clamp,"), (500, "shell"), (602, "cups"), (655, "locking ring")):
        s.text(tx, 162, t, 12, "middle", "700")
    s.text(424, 177, "2 screws", 12, "middle", "700")
    s.line([(10, 200), (780, 200)], "#cbd5e1", w=1.5)
    s.text(395, 228, "The two cup sides are MIRROR IMAGES of each other", 16, "middle", "800", RED)
    for cx, mir, title in ((110, False, "3-pin socket"), (290, True, "3-pin plug"), (500, False, "2-pin socket"), (680, True, "2-pin plug")):
        gx12_back(s, cx, 325, ["", "", ""] if "3" in title else ["", ""], r=56, title=title, mirror=mir)
    lines(s, 395, 462, ["*All four seen from the cup side, key notch at the top.",
                        "Pin 1 is on opposite sides because the halves face each other when they join.",
                        "*Your part may put the pins in other places. Find the tiny number beside each cup and go by that."],
          13.5, "middle", gap=24)
    return s.markup()


# ------------------------------------------------------------------ pictures: techniques

def cup(s, x, y, h=70):
    """One cup from the side, open at the top."""
    s.add(f"<path d='M{x - 19},{y} v{h} h38 v-{h - 22} q-19,-10 -38,-22 z' fill='{CUP}' stroke='#78350f' stroke-width='2'/>")


def pic_joints():
    s = new_svg(790, 210)
    good = [("GOOD", "Wire at the bottom of the", "cup, solder smooth, 1 mm gap", GRN), ("TOO LITTLE", "Wire can pull out.", "Reheat, add solder", RED),
            ("BLOB OUTSIDE", "Can touch the next cup.", "Reheat, wipe the iron along it", RED), ("STRAY STRAND", "Will short to the next pin.", "Unsolder, retwist, redo", RED)]
    for i, (t, a, b, c) in enumerate(good):
        x = 100 + i * 197
        s.text(x, 18, t, 14, "middle", "800", c)
        s.line([(x, 60), (x, 125)], "#d97706", w=9)
        wire(s, [(x, 28), (x, 68)], RED, 13)
        cup(s, x, 82)
        if i != 1:
            s.rect(x - 13, 100, 26, 46, fill="#e5e7eb", rx=6)
        else:
            s.rect(x - 13, 134, 26, 12, fill="#e5e7eb", rx=4)
        if i == 2:
            s.circle(x + 24, 120, 17, fill="#e5e7eb", stroke="#94a3b8")
        if i == 3:
            s.line([(x + 4, 78), (x + 30, 88), (x + 48, 118)], "#d97706", w=3)
        s.text(x, 176, a, 12, "middle", "700", GREY)
        s.text(x, 192, b, 12, "middle", "700", GREY)
    return s.markup()


def pic_diode():
    s = new_svg(790, 330)
    for ox, t in ((130, "PLAN 1: both fit in the cup"), (520, "PLAN 2: cup too small for both")):
        s.text(ox + 60, 22, t, 15, "middle", "800")
        for cx, col in ((ox, RED), (ox + 120, BLK)):
            s.line([(cx + 5, 110), (cx + 5, 200)], "#d97706", w=6)
            wire(s, [(cx + 5, 50), (cx + 5, 130)], col, 10)
        for cx in (ox, ox + 120):
            cup(s, cx, 160)
        for n, cx in ((1, ox), (2, ox + 120)):
            s.text(cx, 252, f"pin {n}", 13, "middle", "800")
        a, b = (ox - 8, ox + 112) if ox == 130 else (ox + 19, ox + 101)
        dy = 142 if ox == 130 else 205
        if ox == 130:
            s.line([(a, 195), (a, dy), (b, dy), (b, 195)], "#64748b", w=4)
        else:
            s.line([(a, dy), (b, dy)], "#64748b", w=4)
            for px in (a, b):
                s.circle(px, dy, 8, fill="#e5e7eb", stroke="#94a3b8")
        s.rect(ox + 34, dy - 10, 52, 20, fill=CORE, rx=4)
        s.rect(ox + 36, dy - 10, 9, 20, fill="#e5e7eb")
    s.text(190, 280, "Leg and wire side by side, then solder", 12.5, "middle", "700", GREY)
    s.text(580, 280, "Wire in the cup. Leg soldered to the cup's outside", 12.5, "middle", "700", GREY)
    s.text(395, 315, "The grey stripe on D1 is at pin 1 in both", 15, "middle", "800", RED)
    return s.markup()


def pic_cable():
    s = new_svg(790, 400)
    s.text(10, 22, "1. Thread the parts on first, in this order", 15, weight="800")
    y = 80
    wire(s, [(20, y), (560, y)], "#374151", 16)
    s.rect(110, y - 24, 70, 48, fill="#94a3b8", stroke="#334155", sw=2, rx=5)
    s.rect(225, y - 22, 110, 44, fill="#94a3b8", stroke="#334155", sw=2, rx=5)
    s.text(145, y + 44, "clamp end", 12.5, "middle", "700")
    s.text(280, y + 44, "shell (open end →)", 12.5, "middle", "700")
    s.text(465, y + 44, "small sleeve on each wire", 12.5, "middle", "700")
    for dy, c in ((-14, RED), (0, BLK), (14, GRN)):
        wire(s, [(556, y), (580, y + dy), (650, y + dy)], c, 5)
        heatshrink(s, 590, y + dy, 26, h=11, shrunk=False)
        s.line([(650, y + dy), (668, y + dy)], "#d97706", w=5)
    s.rect(700, y - 26, 60, 52, fill=CORE, rx=4)
    s.text(730, y + 44, "pin insert", 12.5, "middle", "700")
    s.text(10, 165, "2. Strip to these lengths", 15, weight="800")
    y = 215
    wire(s, [(60, y), (400, y)], "#374151", 26)
    for dy, c in ((-13, RED), (0, BLK), (13, GRN)):
        wire(s, [(398, y + dy * .6), (430, y + dy), (580, y + dy)], c, 7)
        s.line([(580, y + dy), (630, y + dy)], "#d97706", w=6)
    for a, b, t in ((402, 578, "15 mm of wire"), (582, 630, "4 mm bare")):
        s.line([(a, y + 34), (b, y + 34)], GREY, w=2)
        for q in (a, b):
            s.line([(q, y + 27), (q, y + 41)], GREY, w=2)
        s.text((a + b) / 2, y + 56, t, 13, "middle", "800")
    s.text(230, y + 40, "outer jacket", 13, "middle", "800")
    s.text(10, 305, "3. The clamp grips the jacket, never the thin wires", 15, weight="800")
    y = 355
    wire(s, [(40, y), (470, y)], "#374151", 18)
    s.rect(410, y - 28, 40, 56, fill="#94a3b8", stroke="#334155", sw=2, rx=4)
    for dy in (-20, 20):
        s.circle(430, y + dy, 6, fill="#f1f5f9", stroke="#334155", sw=1.5)
    s.rect(450, y - 24, 150, 48, fill="#94a3b8", stroke="#334155", sw=2, rx=4, op=0.55)
    s.rect(600, y - 28, 60, 56, fill="#e2e8f0", stroke=EDGE, sw=2, rx=4)
    s.text(385, y - 20, "clamp on jacket", 12.5, "end", "800", GRN)
    return s.markup()


def pic_splice():
    s = new_svg(790, 330)
    s.text(10, 22, "1. Sleeves on, then stagger the cuts so the joints never sit side by side", 15, weight="800")
    y = 90
    s.rect(20, y - 24, 130, 48, fill="#374151", rx=8)
    s.rect(640, y - 24, 130, 48, fill="#374151", rx=8)
    s.text(85, y + 44, "device lead", 12.5, "middle", "700")
    s.text(705, y + 44, "cable to the plug", 12.5, "middle", "700")
    for (dy, c, jx) in ((-15, RED, 260), (0, BLK, 390), (15, GRN, 520)):
        wire(s, [(150, y + dy), (jx - 14, y + dy)], c, 4)
        wire(s, [(jx + 14, y + dy), (640, y + dy)], c, 7)
        s.line([(jx - 16, y + dy), (jx + 16, y + dy)], "#d97706", w=7)
        heatshrink(s, jx + 28, y + dy, 40, h=12, shrunk=False)
    s.text(10, 175, "2. Lay the two bare ends side by side, twist, solder", 15, weight="800")
    y = 225
    wire(s, [(60, y), (190, y)], RED, 7)
    wire(s, [(290, y), (420, y)], RED, 11)
    s.line([(190, y - 4), (285, y - 4)], "#d97706", w=6)
    s.line([(195, y + 4), (290, y + 4)], "#d97706", w=6)
    for i in range(6):
        s.line([(203 + i * 14, y - 9), (211 + i * 14, y + 9)], "#78350f", w=2.5)
    s.text(240, y + 34, "10 mm overlap", 12.5, "middle", "700")
    lines(s, 460, y - 14, ["Thin factory wire? Strip it double", "length and fold it back on itself", "so it's as fat as the other wire."], 13)
    s.text(10, 290, "3. A small sleeve over each joint, then one big sleeve over all of them", 15, weight="800")
    wire(s, [(40, 312), (750, 312)], "#374151", 14)
    heatshrink(s, 230, 312, 330, h=24)
    return s.markup()


def pic_far():
    s = new_svg(790, 300)
    s.text(130, 24, "E  One wire under a screw", 15, "middle", "800")
    t = screws(s, 130, 90, ["+5V"], colors={"+5V": RED})
    wire(s, [(130, 230), (130, 118)], RED, 7)
    s.line([(130, 116), t["+5V"]], "#cbd5e1", w=6)
    lines(s, 130, 254, ["Strip 6 mm, tin lightly,", "clamp, tug"], 12.5, "middle", "700", GREY)
    s.text(395, 24, "E  Two under one screw (J5)", 15, "middle", "800")
    t = screws(s, 395, 90, ["GPIO7"])
    wire(s, [(370, 230), (370, 160), (391, 130)], YEL, 7)
    s.line([(430, 230), (430, 160), (399, 130)], "#64748b", w=4)
    s.rect(421, 172, 18, 40, fill="#e7d3a6", stroke="#8a6a2c", rx=6)
    s.text(446, 197, "R5", 13, weight="800")
    s.line([(395, 132), t["GPIO7"]], "#cbd5e1", w=8)
    lines(s, 395, 254, ["Twist the wire and R5's leg", "together, then clamp both"], 12.5, "middle", "700", GREY)
    s.text(660, 24, "F  Spade (speaker)", 15, "middle", "800")
    for x, w, c, lab, body in ((605, 36, RED, "4.8 mm: +", "#ef4444"), (715, 22, BLK, "2.8 mm: −", "#3b82f6")):
        s.rect(x - w / 2, 62, w, 46, fill="#cbd5e1", stroke="#64748b", sw=1.5, rx=3)
        s.rect(x - 14, 106, 28, 48, fill=body, rx=5)
        wire(s, [(x, 230), (x, 154)], c, 7)
        s.text(x, 52, lab, 12.5, "middle", "800")
    lines(s, 660, 254, ["Strip 5 mm, DON'T tin,", "crimp, tug"], 12.5, "middle", "700", GREY)
    return s.markup()


def pic_adapter():
    s = new_svg(790, 260)
    s.circle(75, 110, 42, fill="#f8fafc", stroke=EDGE, sw=2)
    s.circle(92, 100, 5, fill=RED)
    s.text(75, 172, "sensor", 13, "middle", "800")
    wire(s, [(117, 110), (250, 110)], "#111827", 11)
    s.text(183, 92, "black cable", 12, "middle", "700")
    s.text(183, 138, "don't cut", 12.5, "middle", "800", RED)
    s.rect(250, 45, 170, 130, fill="#111827", rx=8)
    s.text(335, 68, "adapter board", 13.5, "middle", "800", "#ffffff")
    s.rect(250, 92, 26, 38, fill="#f8fafc", stroke=EDGE)
    s.rect(394, 92, 26, 38, fill="#f8fafc", stroke=EDGE)
    for x, t in ((305, "SET"), (365, "5V/3V")):
        s.rect(x - 11, 116, 22, 34, fill="#64748b", rx=2)
        s.rect(x - 7, 118, 14, 14, fill="#ffffff")
        s.text(x, 166, t, 11, "middle", "800", "#ffffff")
    s.text(335, 200, "BOTH switches UP", 14.5, "middle", "800", GRN)
    for i, (c, t) in enumerate(((BLK, "GND, black"), (RED, "VCC, red"), (GRN, "OUT, green"))):
        y = 99 + i * 12
        wire(s, [(420, y), (470, y), (520, 70 + i * 42), (610, 70 + i * 42)], c, 6)
        s.text(620, 74 + i * 42, t, 14, weight="800", color=c)
    s.text(565, 200, "cut the end sockets off, then splice (D)", 13, "middle", "800")
    s.text(395, 240, "Keep the adapter board dry: above the water line and off the floor.", 13.5, "middle", "800", RED)
    return s.markup()


# ------------------------------------------------------------------ pages

LINE = "____________"


def colour_table(rows):
    return ticks([(f"Pin {i + 1}", job, dev, LINE) for i, (job, dev) in enumerate(rows)],
                 head=["Plug pin", "Job", "Device end", "Colour in my cable"])


def sections():
    a, b, c, d, e, f = (tag(x) for x in "ABCDEF")
    chart = [
        ("<b>J1</b> pump", f"{b} D1 + 20 AWG", f"pin 1 {e} relay NO<br>pin 2 {d} U2 OUT − wire", f"{c} 20 AWG 2-core", f"{d} pump leads", "8"),
        ("<b>J2</b> stand sensor", f"{a} 22 AWG", f"{e} main board T5", f"{c} 22 AWG 3-core", f"{d} adapter lead", "9"),
        ("<b>J3</b> bucket sensor", f"{a} 22 AWG", f"{e} main board T6", f"{c} 22 AWG 3-core", f"{d} adapter lead", "9"),
        ("<b>J5</b> leak probe", f"{a} 22 AWG", f"{e} S3 screws, R5 on pins 2 and 3", f"{c} 22 AWG 3-core", f"{d} probe lead", "10"),
        ("<b>J4</b> speaker", f"{a} 20 AWG", f"{e} amp green terminal", f"{c} 20 AWG 2-core", f"{c} second plug", "11"),
        ("<b>Speaker box</b> socket", f"{a} 20 AWG", f"{f} speaker tabs", "takes J4's second plug", "", "11"),
    ]
    return [
        cover("GX12 connectors: every wire, every joint",
              "Six techniques cover every wire that meets a GX12 in this build. Learn the technique, then follow the page for your connector.",
              pic_all(),
              [("", "The GX12 socket and plug you are wiring. A pair is one socket and one plug. In all: 3 × 3-pin pairs, 2 × 2-pin pairs, plus 1 extra 2-pin socket and plug for the speaker"),
               ("", "22 AWG hook-up wire and 3-core cable. 20 AWG wire and 2-core cable"),
               ("", "Soldering iron, solder, flux pen, heat shrink, wire strippers, meter, a clamp or helping hands, small screwdriver")],
              ["<b>Brick</b> (the 12 V power supply) <b>unplugged</b> for every step.",
               "Clamp, shell and heat shrink go on the wire <b>before</b> you solder.",
               "Go by the tiny number beside each cup, not by where it sits in a drawing.",
               "<b>J5 pin 1 is 3.3 V.</b> J2 and J3 pin 1 are 5 V. All three plugs fit all three sockets, so label them."],
              h="5.2in", note="The green letters are the techniques. A, B, C: soldering into cups. D: splice. E: under a screw. F: spade.",
              before="tutorial 0. Use this sheet alongside tutorials 3, 5, 6, 8 and 9: they say when to do each joint, this one shows how."),
        free(1, "Find your joint", "Look up the connector, then turn to the pages for its letters.",
             ticks(chart, head=["Connector", "Socket cups", "Inside end", "Plug cups", "Device end", "Page"])
             + "<h2>The techniques</h2>"
             + ticks([(a, "One wire into one cup", "Leads on the wall sockets", "3"), (b, "A wire and a diode leg on one cup", "J1 only", "4"),
                      (c, "Jacketed cable into a plug", "Every outside cable", "5"), (d, "Splice two wires", "Thin or short factory leads", "6"),
                      (e, "Under a screw", "Main board, relay, S3, amp", "7"), (f, "Spade crimp", "The speaker's two tabs", "7")],
                     head=["", "What it is", "Used for", "Page"])
             + "<h2>Which wire?</h2><p><b>22 AWG</b> for the sensors and leak probe. <b>20 AWG</b> for the pump and speaker. "
             "If 20 AWG won't go into your cups, 22 AWG is fine there too: the pump only draws about 0.2 A.</p>"
             "<p class='tip'>J0, the 12 V jack, is not a GX12. It's in tutorial 3, page 7.</p>"),
        page(2, "Know the two halves", "Each connector is a socket in the wall and a plug on the cable. A notch lets them join only one way.", pic_halves(),
             ["Hold a socket and a plug, cups facing you. Find the number beside each cup (a phone camera zoom helps).",
              "Push the two together. Meter on beep: socket cup 1 to plug cup 1, <b>beep</b>. Same for 2 and 3. Now you know the numbers match.",
              "Number too faint? Whichever cups beep together are the same pin. Mark pin 1 on both with a marker.",
              "Take each plug apart once: undo the small screws, unscrew the shell. Lay the parts in order."],
             extra="<p class='tip'>One half has pins and the other has holes. Which half has the pins depends on the kit. The wiring is the same either way.</p>", h="5.6in"),
        page(3, "A: one wire into one cup", "For the leads on J2, J3, J4, J5 and the speaker box socket.",
             [(pic_cup(), "3.5in"), (pic_joints(), "2.0in")],
             ["<b>Dry fit</b> (no solder yet). Strip 4 mm, twist the strands. The bare end should reach the bottom of the cup.",
              "Clamp the socket or plug, cups up. Slide a heat shrink sleeve onto the wire, 5 cm away from the end. Tin the wire <b>thinly</b>: a fat blob won't go in.",
              "Flux the cup. Hold the iron (about 330 °C) on the <b>outside</b> of the cup and feed solder in until it's about half full.",
              "Keep the iron there, lower the wire in, take the iron away. Hold still for 5 seconds.",
              "Tug the wire. Let it cool, then slide the sleeve over the cup and shrink it."],
             learn=("Quick in, quick out.", "Aim for 2 to 3 seconds of heat per cup. Longer can soften the plastic around the pins and let a pin lean. If it isn't working, let it cool, add flux, try again. On a 3-pin, start with the middle cup or the one furthest from you.")),
        page(4, "B: a wire and a diode on one cup", "J1 only. D1 sits across the pump's two pins to soak up the motor's kick when it stops.", pic_diode(),
             ["Hold D1 across the two cups, <b>stripe at pin 1</b>. Trim and bend its legs to fit.",
              "Dry fit: does D1's leg go into the cup <b>beside</b> the wire? If yes, use plan 1. If not, use plan 2. Never cut strands off the wire to make room.",
              "Two kinds of sleeve go on now. A thin one over each of D1's legs, leaving about 4 mm bare at the tip. <b>One wide one over both wires together</b>, big enough to slide over both cups and D1 later. Push it well away.",
              "<b>Plan 1:</b> flux the cup, put the leg and wire in together, solder as in A.",
              "<b>Plan 2:</b> solder both wires into the cups first. Tin the outside of each cup and D1's legs, then hold each leg against its cup and heat both for a second.",
              "Look again: stripe at pin 1? Nothing bare touches between the two cups? Then slide the wide sleeve down over both cups and D1, and shrink it. (A sleeve on each wire can't get past D1's legs.)",
              "D1 and its sleeve must stay inside the circle of the thread, or the nut won't go on."],
             warn="D1 backwards shorts the pump supply when the relay clicks on", h="3.5in"),
        page(5, "C: jacketed cable into a plug", "For every cable outside the box. The clamp takes the pull so the solder doesn't have to.", pic_cable(),
             ["<b>Will the cable fit?</b> Push it through the clamp end. If the jacket is too fat, see the tip below.",
              "Thread on the clamp end and the shell (on some plugs they are one piece), shell's open end toward the pins. Push them well out of the way.",
              "Strip the jacket back about 20 mm without nicking the wires. Hold it against your plug: the jacket must end <b>inside</b> the clamp. Adjust if yours is longer or shorter.",
              "Strip each wire 4 mm, tin thinly, slide on a small sleeve.",
              "Solder each wire into its cup as in A, starting with the middle cup or the one furthest from you. Read the number each time.",
              "Cool, shrink the sleeves. <b>Beep test now</b> (page 12), before you close it.",
              "Screw the shell on. Hold the pin insert (the part with the cups) still and turn the <b>shell</b>, so the wires don't twist.",
              "Tighten both clamp screws evenly until the cable can't slide. Tug it."],
             extra="<p class='tip'><b>Jacket too fat?</b> Many GX12 plugs only take about a 4 mm cable. Strip more jacket so just the inner wires go through, and cover them "
             "with one snug piece of heat shrink where the clamp grips. <b>Too thin?</b> Build it up with a layer or two of heat shrink.</p>", h="4.0in"),
        page(6, "D: splice two wires", "For joining thin or short factory leads to the cable that runs to the plug.", pic_splice(),
             ["Slide the big sleeve onto the cable and a small sleeve onto each wire. Keep them well away from the joints.",
              "Cut the wires to different lengths, about 15 mm apart. Cut the other side the opposite way, so each long wire meets a short one.",
              "Strip 10 mm. Lay the bare ends side by side and twist them. Add flux, then solder until it soaks through.",
              "Match the <b>job</b>, not the colour: +5V to +5V, GND to GND. Your cable's colours may differ from the device's.",
              "Snip any sharp end. Shrink the small sleeves, then the big one."],
             extra="<p class='tip warn'>Heat shrink is not waterproof. Keep splices off the floor and out of the stand. Need one near water? Use glue-lined heat shrink.</p>", h="3.9in"),
        page(7, "E and F: the other end of the wire", "The inside leads end under a screw, or on the speaker's tabs.", pic_far(),
             [f"{e} Loosen the screw fully. Bare end in, insulation right up to the terminal, tighten, tug.",
              f"{e} J5 pins 2 and 3 share their screws with <b>R5</b> (100k). Sleeve R5's legs first, with 6 mm left bare at each end. Then twist each wire with its R5 leg.",
              f"{f} Bare strands into the spade's barrel, squeeze in the spade crimper, tug. The 4.8 mm one is + (red).",
              f"{d} J1's black lead has no screw. Splice it (page 6) to the black wire from U2 OUT −, next to the relay."],
             warn="Brick unplugged", h="3.6in"),
        page(8, "J1 PUMP", "2-pin. This one carries the diode.", pic_one("J1 PUMP"),
             [f"<b>Socket:</b> 15 cm of 20 AWG, red to pin 1, black to pin 2, with D1 across them, stripe to pin 1 ({b}, page 4).",
              f"<b>Inside:</b> red under relay <b>NO</b> ({e}). Black spliced to the U2 OUT − wire ({d}).",
              f"<b>Plug:</b> 20 AWG 2-core, + wire to pin 1, − wire to pin 2 ({c}).",
              f"<b>Pump:</b> splice red to +, black to − ({d}). Keep the splice above the water and out of the bucket.",
              "Label the plug <b>PUMP</b>."],
             extra=colour_table([("+5V_P", "Pump red"), ("GND", "Pump black")])
             + "<p class='tip'>J1 and J4 are both 2-pin, so the plugs fit either socket. The label is what stops the speaker getting the pump's 5 V.</p>", h="2.0in"),
        page(9, "J2 STAND and J3 BUCKET", "3-pin. Two identical CQRobot sensors, two identical cables.",
             [(pic_one("J2 STAND"), "2.1in"), (pic_adapter(), "2.7in")],
             [f"<b>Sockets:</b> 15 cm of 22 AWG on each cup: pin 1 +5V, pin 2 GND, pin 3 OUT ({a}).",
              f"<b>Inside:</b> J2 to <b>T5</b>, J3 to <b>T6</b> ({e}). T6's screws run the other way round, so read the names.",
              "<b>Adapter:</b> plug the sensor's black cable into it. Set both switches <b>up</b>: OUT then gives 5 V when it senses water. Set to 3V, the signal is too weak for the S3 after the main board's resistors.",
              f"<b>Plug:</b> 22 AWG 3-core, each wire to its pin ({c}). Splice the other end to the adapter's lead: VCC, GND, OUT ({d}).",
              "Label the plugs <b>STAND</b> and <b>BUCKET</b>."],
             extra=colour_table([("+5V", "VCC, red"), ("GND", "GND, black"), ("OUT", "OUT, green")])),
        page(10, "J5 LEAK", "3-pin, and the only one on 3.3 V.", pic_one("J5 LEAK"),
             [f"<b>Socket:</b> 15 cm of 22 AWG: pin 1 +3V3 in its <b>own colour</b> (not red), pin 2 GND, pin 3 OUT ({a}).",
              f"<b>Inside:</b> pin 1 to S3 <b>3V3</b>. Pin 2 with one R5 leg to the left-hand <b>GND</b>. Pin 3 with R5's other leg to <b>GPIO7</b> ({e}).",
              f"<b>Plug:</b> 22 AWG 3-core ({c}).",
              f"<b>Probe:</b> cut the end sockets off its lead and splice ({d}). Follow each wire back to the name printed on the probe: <b>VCC</b>, <b>GND</b>, <b>AOUT</b>.",
              "Coat the probe's electronics and the wire joints on it, everything above the white line, with two coats of clear nail polish. Leave the flat part bare.",
              "Label the plug <b>LEAK</b>. It also fits J2 and J3, where it would give false readings."],
             warn="J5 pin 1 goes to 3V3, never 5V: on 5 V the probe can send GPIO7 more than it can take",
             extra=colour_table([("+3V3", "VCC"), ("GND", "GND"), ("OUT", "AOUT")]), h="2.4in"),
        page(11, "J4 SPEAKER and the speaker box", "2-pin. One cable with a plug on both ends, and a second socket in the speaker box.", pic_one("J4 SPKR", None),
             [f"<b>J4 socket:</b> 15 cm of 20 AWG, red to pin 1 (SPK +), black to pin 2 (SPK −) ({a}). No diode.",
              f"<b>Inside:</b> red to the amp's green terminal <b>+</b>, black to <b>−</b> ({e}).",
              f"<b>Speaker box socket:</b> 10 cm of 20 AWG, red to pin 1, black to pin 2 ({a}). Other ends: 4.8 mm spade on red, 2.8 mm on black ({f}).",
              f"<b>Cable:</b> 20 AWG 2-core. <b>Both</b> clamps and shells go on before you solder the second plug, facing opposite ways. Pin 1 to pin 1, pin 2 to pin 2 ({c}).",
              "Label both plugs <b>SPKR</b>."],
             extra=colour_table([("SPK +", "Pin 1 of the other plug"), ("SPK −", "Pin 2 of the other plug")])
             + "<p class='tip warn'>Never join SPK − to GND. This amp drives both wires, so neither one is ground.</p>", h="2.0in"),
        free(12, "Test every connector", "Test each plug before you close it, and again after.",
             "<div class='off'>Brick unplugged. Socket and plug apart, unless the table says otherwise.</div>"
             + ticks([("Every socket and plug", "Front contact 1 to wire 1, 2 to 2, 3 to 3", "<b>Beep</b> each"),
                      ("J2, J3, J5, J4: loose leads, or a plug with nothing on its cable", "Each pin to every other pin", "<b>No beep</b>"),
                      ("Every socket and plug", "Each pin to the metal body", "<b>No beep</b>"),
                      ("J1 socket, before the relay is wired", "Meter on the diode setting. Red probe on pin 2, black on pin 1", "About <b>0.5 V</b>. Swapped: <b>OL</b> (nothing)"),
                      ("Pump plug, pump attached", "Meter on Ω, pin 1 to pin 2", "A few Ω or more, or OL, is fine. <b>Under 1 Ω</b> is a short"),
                      ("Speaker cable, plugged into the speaker box", "Meter on Ω, pin 1 to pin 2", "About <b>6 to 8 Ω</b>"),
                      ("Every wire", "Wiggle it while the meter is beeping", "The beep never breaks up")],
                     head=["Part", "Probes", "Expect"])
             + "<p class='tip'>Contacts are small. Touch a probe to a pin, or push a male Dupont pin into a hole and touch that.</p>"
             "<h2>Something wrong?</h2>"
             + ticks([("No beep on one pin", "Cold joint, or the wire is in another cup. Reheat with flux, or find which pin does beep"),
                      ("Beep between two pins", "Solder bridge or a stray strand. Look between the cups with a torch"),
                      ("Beep to the metal body", "Bare wire touching the shell. Add or replace the sleeve"),
                      ("Beep breaks up when wiggled", "Cracked joint, or the clamp isn't gripping the jacket"),
                      ("J1 diode reads the wrong way round", "D1 is backwards. Turn it round before any power"),
                      ("Plug won't go in", "Turn it until the notch lines up. Don't force it: check for a leaning pin"),
                      ("Forgot the shell or clamp", "Unsolder, thread them on, solder again. There's no way round it")],
                     head=["You see", "Do this"])
             + "<p class='tip'><b>To join them:</b> line up the notch, push straight in, then turn the locking ring until it's finger-tight. "
             "<b>To unplug:</b> loosen the ring first, then pull the plug, never the cable.</p>"),
    ]
