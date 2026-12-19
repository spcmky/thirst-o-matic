"""06 Signal wiring: sensors to the main board, main board and leak probe to the S3, R5/R8/R9 at the S3 screws,
relay input, amp, and the amp's speaker output to J4."""
from build_boards import S3_LEFT, S3_RIGHT
from kit import (BLK, GREY, ORG, PINK, PURP, RED, TEAL, YEL, BLUE, block, cover, free, lines, new_svg, page, screws,
                 ticks, wire)

NAME, TITLE = "06-signal-wiring", "Thirst-O-Matic tutorial 6: signal wiring"
SIG = BLUE


def s3(s, x, y, used=(), pitch=19):
    """The S3 breakout's two screw rows, as printed on the Lonely Binary base. Screws in `used` are drawn bold.
    Returns {label: (x, y)}; the right-hand GND is "GND'"."""
    s.rect(x, y - 20, 250, len(S3_LEFT) * pitch + 30, fill="#bfdbfe", stroke="#1e3a8a", sw=2, rx=8)
    s.rect(x + 70, y, 110, len(S3_LEFT) * pitch - 10, fill="#1f2937", rx=4)
    s.text(x + 125, y + 40, "ESP32-S3", 13, "middle", "800", "#ffffff")
    s.text(x + 125, y + 58, "FPC socket end", 10.5, "middle", "700", "#cbd5e1")
    s.text(x + 125, y + len(S3_LEFT) * pitch - 20, "USB end", 10.5, "middle", "700", "#cbd5e1")
    name = lambda n: n if not n.isdigit() else f"GPIO{n}"
    pts = {}
    for col, xs, side in ((S3_LEFT, x + 22, "left"), (S3_RIGHT, x + 228, "right")):
        for i, n in enumerate(col):
            cx, cy = xs, y + i * pitch
            k = name(n)
            while k in pts:
                k += "'"
            on = k in used
            s.circle(cx, cy, 7.5, fill="#fde68a" if on else "#f1f5f9", stroke="#1e293b", sw=1.2)
            tx = cx - 13 if side == "left" else cx + 13
            s.text(tx, cy + 4, name(n), 11 if on else 9.5, "end" if side == "left" else "start", "800" if on else "400",
                   BLK if on else GREY)
            pts[k] = (cx, cy)
    return pts


def pic_cover():
    s = new_svg(790, 420)
    used = ["GPIO5", "GPIO6", "GPIO7", "3V3", "GPIO1", "GPIO4", "GPIO38", "GPIO39", "GPIO40", "5V", "GND", "GND'"]
    p = s3(s, 270, 40, used, pitch=22)
    lines(s, 10, 40, ["*Left side", "3V3 → J5 LEAK pin 1", "GND ← J5 pin 2, + R5", "GPIO5, 6 ← main board T4",
                      "GPIO7 ← J5 LEAK OUT, + R5"], 13)
    lines(s, 590, 40, ["*Right side", "5V ← main board T2 +, + R8", "GND ← main board T2 −, + R9", "GPIO1 ← R8 + R9",
                       "GPIO38, 39, 40 → amp", "GPIO4 → relay IN"], 13)
    lines(s, 590, 250, ["*Never more than two", "wires or legs under", "one screw. Screen", "wires come in", "tutorial 7."], 13, color=RED)
    return s.markup()


def pic_t4():
    s = new_svg(790, 360)
    s.rect(30, 70, 200, 70, fill="#fde68a", rx=4)
    s.text(130, 131, "main board, top edge", 12, "middle", "800")
    m = screws(s, 80, 90, ["T4 left", "T4 right"], pitch=60, side="up")
    p = s3(s, 470, 60, ["GPIO5", "GPIO6"], pitch=14)
    wire(s, [m["T4 left"], (80, 200), (380, 200), (380, p["GPIO5"][1]), p["GPIO5"]], TEAL)
    wire(s, [m["T4 right"], (140, 230), (400, 230), (400, p["GPIO6"][1]), p["GPIO6"]], PURP)
    s.text(240, 195, "W1: T4 left → GPIO5 (stand sensor)", 13, "middle", "800", TEAL)
    s.text(240, 252, "W2: T4 right → GPIO6 (bucket sensor)", 13, "middle", "800", PURP)
    return s.markup()


def pic_sensors():
    s = new_svg(790, 380)
    t5 = screws(s, 90, 80, ["+5V", "OUT", "GND"], pitch=50, side="up", colors={"+5V": RED})
    t6 = screws(s, 470, 80, ["GND", "OUT", "+5V"], pitch=50, side="up", colors={"+5V": RED})
    for x, n in ((90, "T5 (stand)"), (470, "T6 (bucket)")):
        s.rect(x - 40, 102, 180, 26, fill="#fde68a", rx=4)
        s.text(x + 50, 120, n, 12, "middle", "800")
    for (tt, x0, name) in ((t5, 90, "J2 STAND"), (t6, 470, "J3 BUCKET")):
        block(s, x0 - 30, 280, 170, 60, name, "wall socket leads", fill="#cbd5e1")
        for i, (pin, col) in enumerate((("+5V", RED), ("GND", BLK), ("OUT", YEL))):
            lx = x0 - 5 + i * 55
            wire(s, [(lx, 280), (lx, 200), (tt[pin][0], 180), tt[pin]], col)
            s.text(lx, 276, f"pin {i + 1}", 11, "middle", "700", GREY)
    lines(s, 30, 230, [], 12)
    s.text(395, 372, "T6 is T5 turned round: +5V is on the right. Go by the screw name, not the position.", 13, "middle", "800", RED)
    return s.markup()


def pic_leak():
    s = new_svg(790, 470)
    p = s3(s, 470, 40, ["3V3", "GND", "GPIO7"], pitch=24)
    block(s, 20, 360, 170, 60, "J5 LEAK", "wall socket leads", fill="#cbd5e1")
    wire(s, [(50, 360), (50, 20), (380, 20), (380, p["3V3"][1]), p["3V3"]], ORG)
    wire(s, [(105, 360), (105, 64), (400, 64), (400, p["GND"][1]), p["GND"]], BLK)
    wire(s, [(160, 360), (160, 150), (420, 150), (420, p["GPIO7"][1]), p["GPIO7"]], YEL)
    s.text(60, 14, "pin 1 → 3V3 (not 5V!)", 12.5, "start", "800", ORG)
    s.text(115, 58, "pin 2 → GND", 12.5, "start", "800")
    s.text(170, 144, "pin 3 → GPIO7", 12.5, "start", "800")
    # R5 straight from the GND screw to the GPIO7 screw, legs sleeved
    gx = p["GND"][0]
    s.line([(gx, p["GND"][1]), (gx - 45, p["GND"][1] + 6), (gx - 45, p["GPIO7"][1] - 6), (gx, p["GPIO7"][1])], "#94a3b8", w=3)
    s.rect(gx - 51, p["GND"][1] + 22, 12, 30, fill="#d6b48a", stroke="#78350f", sw=1.2, rx=4)
    s.text(gx - 58, p["GND"][1] + 42, "R5 100k", 12, "end", "800")
    s.text(gx - 58, p["GND"][1] + 58, "legs sleeved", 11, "end", "700", GREY)
    lines(s, 200, 430, ["R5 holds GPIO7 low, so an unplugged probe reads 'leak' instead of floating.",
                        "GND and GPIO7 each take one J5 wire and one R5 leg: twist them together first."], 12.5)
    return s.markup()


def pic_divider():
    s = new_svg(790, 410)
    p = s3(s, 120, 40, ["5V", "GND'", "GPIO1"], pitch=24)
    v, g, a = p["5V"], p["GND'"], p["GPIO1"]
    # R8 from 5V to GPIO1, out to the right; R9 from GND to GPIO1, closer in
    s.line([v, (v[0] + 80, v[1]), (v[0] + 80, a[1] + 4), (a[0], a[1] + 4)], "#94a3b8", w=3)
    s.rect(v[0] + 74, v[1] + 10, 12, 30, fill="#d6b48a", stroke="#78350f", sw=1.2, rx=4)
    s.line([g, (g[0] + 45, g[1]), (g[0] + 45, a[1] - 4), (a[0], a[1] - 4)], "#94a3b8", w=3)
    s.rect(g[0] + 39, g[1] + 4, 12, 22, fill="#d6b48a", stroke="#78350f", sw=1.2, rx=4)
    s.text(v[0] + 160, v[1] + 4, "R8 10k: 5V to GPIO1 (outer)", 12.5, "start", "800", RED)
    s.text(v[0] + 160, v[1] + 24, "R9 10k: GND to GPIO1 (inner)", 12.5, "start", "800")
    lines(s, 508, 170, ["5V → R8 → GPIO1 → R9 → GND", "The S3 reads half the 5 V rail here,", "so it can warn when the supply sags.", "",
                        "All three screws are side by side", "at the top of the right-hand row."], 12.5)
    return s.markup()


def pic_amp():
    s = new_svg(790, 470)
    p = s3(s, 60, 40, ["GPIO4", "GPIO38", "GPIO39", "GPIO40"], pitch=16)
    s.rect(470, 40, 150, 200, fill="#7c3aed", stroke="#4c1d95", sw=2, rx=6)
    s.text(545, 70, "Amp U4", 15, "middle", "800", "#ffffff")
    pins = ["LRC", "BCLK", "DIN", "GAIN", "SD", "GND", "Vin"]
    pp = {}
    for i, n in enumerate(pins):
        y = 95 + i * 20
        s.circle(485, y, 6, fill="#fbbf24")
        s.text(497, y + 4, n, 11, "start", "800", "#ffffff")
        pp[n] = (485, y)
    t = screws(s, 650, 210, ["+", "−"], pitch=34, body="#22c55e", side="up", colors={"+": RED})
    wire(s, [p["GPIO39"], (370, p["GPIO39"][1]), (370, pp["LRC"][1]), pp["LRC"]], PINK, 4)
    wire(s, [p["GPIO38"], (390, p["GPIO38"][1]), (390, pp["BCLK"][1]), pp["BCLK"]], PINK, 4)
    wire(s, [p["GPIO40"], (410, p["GPIO40"][1]), (410, pp["DIN"][1]), pp["DIN"]], PINK, 4)
    s.text(545, 300, "GAIN, SD: leave empty", 12, "middle", "700", GREY)
    s.text(545, 316, "GND, Vin: done in tutorial 5", 12, "middle", "700", GREY)
    block(s, 600, 330, 170, 60, "J4 SPKR", "wall socket leads", fill="#cbd5e1")
    wire(s, [t["+"], (650, 330)], RED)
    wire(s, [t["−"], (684, 330)], BLK)
    s.text(720, 280, "pin 1 red, pin 2 black", 11.5, "middle", "700")
    block(s, 330, 410, 200, 50, "Relay K1, IN screw", fill="#e9d5ff")
    wire(s, [p["GPIO4"], (440, p["GPIO4"][1]), (440, 410)], BLUE, 4)
    return s.markup()


def sections():
    return [
        cover("Signal wiring: what you are building",
              "Thin wires that carry information: sensor readings in, relay and sound out. All of them end on the S3 breakout's screws.",
              pic_cover(),
              [("", "22 AWG wire in several colours (any thin solid or stranded wire works for signals)"),
               ("1", "R5: 100k resistor (brown, black, yellow)"), ("2", "R8, R9: 10k resistors (brown, black, orange)"),
               ("", "Dupont female contacts and housings, the crimper"),
               ("", "Heat shrink, solder, small flat screwdriver, meter, zip ties")],
              ["<b>Brick unplugged</b> the whole time.", "ESP32-S3 <b>out</b> of its breakout until the last step.",
               "<b>J5 LEAK pin 1 goes to 3V3, never 5V.</b>",
               "Two wires (or a wire and a resistor leg) on one screw: twist them together before clamping. Never three.",
               "Tug every wire."], h="4.9in",
              before="tutorial 5: power wired and its 12 V check passed."),
        page(1, "W1, W2: main board to GPIO5 and GPIO6", "The two sensor signals, already cut down to 3.4 V by the main board.", pic_t4(),
             ["T4 <b>left</b> screw → S3 <b>GPIO5</b> (stand sensor).", "T4 <b>right</b> screw → S3 <b>GPIO6</b> (bucket sensor).",
              "Use two different colours and note them: ______ = GPIO5, ______ = GPIO6."], warn="Brick unplugged", h="3.6in"),
        page(2, "W3, W4: sensor sockets to T5 and T6", "J2 and J3's leads land on the main board's bottom edge.", pic_sensors(),
             ["J2 STAND: pin 1 (+5V) → T5 <b>+5V</b>, pin 2 (GND) → T5 <b>GND</b>, pin 3 (OUT) → T5 <b>OUT</b>.",
              "J3 BUCKET: pin 1 (+5V) → T6 <b>+5V</b>, pin 2 (GND) → T6 <b>GND</b>, pin 3 (OUT) → T6 <b>OUT</b>.",
              "Use the colour table from tutorial 3 to tell the three leads apart. Trim to length first, strip 6 mm, tin."],
             warn="Brick unplugged", h="3.9in"),
        page(3, "W5, W6: leak probe and R5", "The leak probe goes straight to the S3, on 3.3 V.", pic_leak(),
             ["Slide heat shrink over both R5 legs, leaving 6 mm bare at each end. Shrink it. Bend the legs to reach from the left-hand <b>GND</b> screw to <b>GPIO7</b>.",
              "J5 pin 1 → S3 <b>3V3</b> (top of the left row).",
              "J5 pin 2 twisted with one R5 leg → left-hand <b>GND</b>. J5 pin 3 twisted with R5's other leg → <b>GPIO7</b>.",
              "Beep: GPIO7 screw to the J5 pin 3 lead, beep. 3V3 screw to the 5V screw, <b>no beep</b>."],
             warn="Brick unplugged", h="4.7in"),
        page(4, "W7: 5 V monitor, R8 and R9", "Two resistors make a half-voltage tap the S3 can measure.", pic_divider(),
             ["Sleeve both legs of R8 and of R9 in heat shrink, 6 mm bare at each end.",
              "R8: one leg under <b>5V</b> (twisted with the T2 + wire already there), the other under <b>GPIO1</b>.",
              "R9: one leg under the right-hand <b>GND</b> (twisted with the T2 − wire), the other under <b>GPIO1</b>, together with R8's leg.",
              "Tug each leg. The sleeves must stop the legs touching any other screw."],
             warn="Brick unplugged", h="4.0in",
             learn=("A divider", "is two resistors in a row. The joint in the middle sits at a fraction of the voltage across both: here half, because R8 and R9 are equal.")),
        page(5, "W8, W9, W10: relay, amp and speaker", "GPIO4 switches the relay. GPIO38–40 send sound to the amp.", pic_amp(),
             ["GPIO4 → relay <b>IN</b> screw.",
              "GPIO38 → amp <b>BCLK</b>. GPIO39 → amp <b>LRC</b>. GPIO40 → amp <b>DIN</b>. Dupont females on the amp end.",
              "Amp <b>GAIN</b> and <b>SD</b>: nothing.",
              "J4's red lead → amp green terminal <b>+</b>. J4's black lead → <b>−</b>."],
             warn="Brick unplugged", h="4.3in"),
        free(6, "Plug in the S3, tidy, beep", "Last checks before the lid.",
             "<div class='off'>Brick unplugged</div><ul class='todo'>"
             + "".join(f"<li><span class='box'></span> {t}</li>" for t in [
                 "Line the ESP32-S3's pins up with the breakout's sockets, its USB sockets over the two USB marks printed on the breakout. Press down evenly until it's fully seated.",
                 "Zip-tie each wall socket's leads to the anchor loop behind it, so a tug on an outside cable can't pull on a joint.",
                 "Tuck wires flat and away from the relay's screws and the bucks' voltage screws."]) + "</ul>"
             + ticks([("J2 front hole 3", "S3 GPIO5", "<b>No beep</b> (a 4.7k sits between them). Meter on Ω: about 4.7 kΩ"),
                      ("J3 front hole 3", "S3 GPIO6", "About <b>4.7 kΩ</b>"),
                      ("J5 front hole 3", "S3 GPIO7", "<b>Beep</b>"),
                      ("J5 front hole 1", "S3 3V3", "<b>Beep</b>"),
                      ("J5 front hole 1", "S3 5V", "<b>No beep</b>"),
                      ("S3 5V", "S3 GPIO1", "About <b>10 kΩ</b> (R8)"),
                      ("S3 GPIO1", "right-hand S3 GND", "About <b>10 kΩ</b> (R9)"),
                      ("J4 front holes 1 and 2", "Amp + and −", "<b>Beep</b> each")], head=["Probe 1", "Probe 2", "Expect"])
             + "<p class='tip'>Next: tutorial 7, the lid and the screen.</p>"),
    ]
