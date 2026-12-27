"""03 Panel connectors: leads on the GX12 sockets, D1 on J1, the 12 V input harness (J0, F1, D2), then into the wall."""
from kit import (BLK, GREY, GRN, ORG, RED, ROOT, YEL, arrow, callout, cover, free, gx12_back, heatshrink, lines, meter,
                 new_svg, page, picture, probe, ticks, wire)

NAME, TITLE = "03-panel-connectors", "Thirst-O-Matic tutorial 3: panel connectors"

# connector, pins: (job, wire, suggested colour)
GX = [("J1 PUMP", "2-pin", [("+5V_P from the relay", "20 AWG", "red"), ("GND from U2 OUT −", "20 AWG", "black")]),
      ("J5 LEAK", "3-pin", [("+3V3 (never 5 V)", "22 AWG", "orange or white"), ("GND", "22 AWG", "black"), ("OUT to GPIO7", "22 AWG", "yellow or green")]),
      ("J2 STAND", "3-pin", [("+5V", "22 AWG", "red"), ("GND", "22 AWG", "black"), ("OUT", "22 AWG", "yellow or green")]),
      ("J3 BUCKET", "3-pin", [("+5V", "22 AWG", "red"), ("GND", "22 AWG", "black"), ("OUT", "22 AWG", "yellow or green")]),
      ("J4 SPKR", "2-pin", [("SPK + from the amp", "20 AWG", "red"), ("SPK − from the amp", "20 AWG", "black")])]
COLOR = {"red": RED, "black": BLK}


def pic_plan():
    s = new_svg(790, 280)
    for i, (name, kind, pins) in enumerate(GX):
        cx = 80 + i * 158
        s.text(cx, 24, name, 14, "middle", "800")
        pts = gx12_back(s, cx, 100, [p[0] for p in pins], r=46)
        for n, (x, y) in pts.items():
            col = COLOR.get(pins[n - 1][2].split()[0], ORG if "3V3" in pins[n - 1][0] else YEL)
            wire(s, [(x, y + 14), (x, 235)], col, 5)
    s.text(395, 268, "Seen from the back (the cup side). Your socket has tiny pin numbers moulded next to the cups: go by those.", 12.5, "middle", "700", GREY)
    return s.markup()


def pic_cup():
    s = new_svg(790, 380)
    s.text(10, 24, "Solder a wire into a cup", 16, weight="800")
    steps = ("1. Heat shrink on", "2. Flux, fill with solder", "3. Tinned wire into the melt", "4. Cool, slide, shrink")
    for i, t in enumerate(steps):
        x = 30 + i * 190
        s.text(x + 75, 70, t, 13.5, "middle", "800")
        s.rect(x + 50, 210, 50, 120, fill="#cbd5e1", stroke="#475569", rx=4)        # socket body (side)
        s.add(f"<path d='M{x + 62},210 L{x + 62},160 Q{x + 75},150 {x + 88},160 L{x + 88},210 Z' fill='#fbbf24' stroke='#78350f' stroke-width='2'/>")
        if i >= 1:
            s.rect(x + 66, 168, 18, 20, fill="#e5e7eb" if i < 3 else "#cbd5e1")
        if i == 0:
            wire(s, [(x + 75, 90), (x + 75, 150)], RED, 6)
            heatshrink(s, x + 66, 115, 18, h=24, shrunk=False)
            s.rect(x + 63, 100, 24, 26, fill="#1f2937", rx=3)
        if i == 2:
            wire(s, [(x + 75, 90), (x + 75, 180)], RED, 6)
            s.line([(x + 140, 120), (x + 92, 175)], "#94a3b8", w=7)
            s.text(x + 150, 116, "iron on", 12, weight="700", color=GREY)
            s.text(x + 150, 131, "the cup", 12, weight="700", color=GREY)
        if i == 3:
            wire(s, [(x + 75, 90), (x + 75, 180)], RED, 6)
            s.rect(x + 58, 150, 34, 46, fill="#1f2937", rx=8)
    lines(s, 30, 354, ["Hold the socket in helping hands or a clamp, cups up.", "Keep the heat shrink 5 cm away while you solder, so it doesn't shrink early."], 13)
    return s.markup()


def pic_d1():
    s = new_svg(790, 300)
    pts = gx12_back(s, 200, 140, ["+5V_P", "GND"], r=80, title="J1 PUMP, back")
    (x1, y1), (x2, y2) = pts[1], pts[2]
    s.line([(x1, y1), (x2, y2)], "#94a3b8", w=4)
    mx = (x1 + x2) / 2
    s.rect(mx - 22, y1 - 9, 44, 18, fill="#1f2937", rx=4)
    s.rect(mx - 22, y1 - 9, 8, 18, fill="#e5e7eb")
    callout(s, (mx - 18, y1 + 9), (380, 250), ["Stripe end goes to pin 1 (+5V_P)", "D1 lies across the cups, inside the circle"], RED, 14)
    lines(s, 380, 60, ["*D1 1N4007 across the pump pins", "When the pump turns off, its motor kicks", "back a voltage spike. D1 soaks it up so", "the relay contacts last.",
                       "", "*Backwards, D1 shorts the pump rail", "the moment the relay clicks on."], 13.5)
    return s.markup()


def pic_harness():
    s = new_svg(790, 410)
    s.text(10, 22, "The 12 V input harness. Build it on the bench, then fit it in the box.", 15, weight="800")
    # J0 jack
    s.rect(30, 140, 70, 70, fill="#94a3b8", stroke="#334155", sw=2, rx=6)
    s.text(65, 128, "J0 jack", 13, "middle", "800")
    s.circle(65, 175, 12, fill="#1f2937")
    wire(s, [(100, 160), (190, 160)], RED, 6)
    wire(s, [(100, 190), (190, 190), (190, 300), (430, 300)], BLK, 6)
    s.text(140, 150, "+ pigtail", 12, "middle", "700", RED)
    s.text(140, 212, "− pigtail", 12, "middle", "700")
    # fuse holder
    wire(s, [(190, 160), (250, 160)], RED, 6)
    s.rect(250, 145, 90, 30, fill="#ea580c", stroke="#7c2d12", sw=1.5, rx=6)
    s.text(295, 166, "F1 2 A", 13, "middle", "800", "#ffffff")
    wire(s, [(340, 160), (430, 160)], RED, 6)
    heatshrink(s, 198, 160, 40, h=18)
    s.text(218, 135, "P1 splice", 11.5, "middle", "700", GREY)
    # + splice and − splice
    for y, col, name in ((160, RED, "+12 V splice (P2)"), (300, BLK, "GND splice (P3): the star ground")):
        heatshrink(s, 420, y, 50, h=22)
        s.text(445, y + (-22 if y < 200 else 34), name, 12.5, "middle", "800", col)
        wire(s, [(470, y - 6), (560, y - 40), (700, y - 40)], col, 4)
        wire(s, [(470, y + 6), (560, y + 30), (700, y + 30)], col, 4)
    s.text(705, 124, "to U2 IN +", 13, weight="800", color=RED)
    s.text(705, 194, "to U3 IN +", 13, weight="800", color=RED)
    s.text(705, 264, "to U2 IN −", 13, weight="800")
    s.text(705, 334, "to U3 IN −", 13, weight="800")
    s.text(600, 380, "22 AWG, 15 cm, ends tinned", 12.5, "middle", "700", GREY)
    # D2
    s.line([(445, 171), (445, 289)], "#94a3b8", w=4)
    s.rect(433, 205, 24, 50, fill="#1f2937", rx=4)
    s.rect(433, 205, 24, 9, fill="#e5e7eb")
    callout(s, (433, 210), (360, 360), ["D2 1N5822", "stripe toward +12 V"], RED, 13, "end")
    return s.markup()


def pic_mount():
    return picture(ROOT / "enclosure/previews/box-connectors.png", 790, 380)


def pic_test12():
    s = new_svg(790, 330)
    s.rect(40, 60, 110, 70, fill="#1f2937", rx=8)
    s.text(95, 100, "12 V BRICK", 13, "middle", "800", "#ffffff")
    wire(s, [(150, 95), (230, 95)], BLK, 6)
    s.rect(230, 75, 60, 40, fill="#94a3b8", stroke="#334155", rx=4)
    s.text(260, 64, "J0", 13, "middle", "800")
    wire(s, [(290, 85), (400, 85)], RED, 5)
    s.rect(330, 72, 40, 26, fill="#ea580c", rx=4)
    wire(s, [(290, 108), (400, 108), (400, 220)], BLK, 5)
    wire(s, [(400, 85), (470, 85)], RED, 4)
    wire(s, [(400, 220), (470, 220)], BLK, 4)
    for y in (85, 220):
        s.circle(470, y, 5, fill="#d97706")
    r, k = meter(s, 600, 50, "12.1")
    probe(s, [r, (r[0], 85), (476, 85)], RED)
    probe(s, [k, (k[0], 250), (476, 250), (476, 220)], BLK)
    s.text(470, 290, "Red probe on a red wire end, black probe on a black wire end", 12.5, "middle", "700")
    s.text(470, 308, "Wire ends spread apart: no bare end may touch another", 12.5, "middle", "700", RED)
    return s.markup()


def sections():
    plan_rows = []
    for name, kind, pins in GX:
        for i, (job, w, col) in enumerate(pins):
            plan_rows.append((f"<b>{name}</b> pin {i + 1}", job, w, col, "____________"))
    return [
        cover("Panel connectors: what you are building",
              "Every cable from outside plugs into the bottom wall of the box. Here you put inside leads on those sockets, then fit them.",
              pic_mount(),
              [("3", "GX12 3-pin panel sockets with nuts: J2 STAND, J3 BUCKET, J5 LEAK"), ("2", "GX12 2-pin panel sockets with nuts: J1 PUMP, J4 SPKR"),
               ("1", "5.5 × 2.1 mm panel DC jack with pigtails and nut: J0"), ("1", "Inline blade fuse holder + a 2 A fuse: F1"),
               ("1", "D1: 1N4007 diode (black, grey stripe)"), ("1", "D2: 1N5822 diode (bigger, black, grey stripe)"),
               ("", "22 AWG wire (red, black, two other colours) and 20 AWG red and black"),
               ("", "Heat shrink, flux pen, solder, helping hands or a clamp, masking tape, marker, meter"),
               ("", "The printed box")],
              ["Slide heat shrink onto every wire <b>before</b> you solder it.",
               "<b>J5 LEAK pin 1 is 3.3 V, never 5 V.</b> Give it its own colour.",
               "D1 and D2 each have a stripe. Stripe = the end toward +.",
               "The brick stays unplugged except for the + check in step 7 and the test in step 8."],
              h="3.4in", note="The connector wall. Left to right from outside: J1 PUMP, J5 LEAK, J2 STAND, J3 BUCKET, J4 SPKR, J0 12V. The names are engraved on the wall.",
              before="tutorial 0, and the box printed."),
        page(1, "Plan the leads", "Thirteen wires, each 15 cm long. Write down the colours you use: later tutorials ask for them.",
             pic_plan(),
             ["Cut each lead 15 cm. Strip 4 mm at one end, 6 to 7 mm at the other, tin both ends.",
              "Pick a colour for each pin and fill in the last column. Use red for +5 V, black for GND, and a colour of its own for J5's 3.3 V."],
             extra=ticks(plan_rows, head=["Pin", "Job", "Wire", "Suggested", "Colour I used"], cls="small"), h="2.9in"),
        page(2, "Solder a GX12 cup", "A cup is a little bucket of metal on the back of each pin.", pic_cup(),
             ["Practise once on the speaker box's spare 2-pin socket if you like: it gets the same leads in tutorial 8.",
              "Each joint: the wire's insulation stops 1 mm above the cup, no strands outside the cup.",
              "Each cup's sleeve covers the whole cup and 5 mm of the wire's insulation."],
             learn=("Heat-proof hands.", "Cups get hot right through the socket. Hold the socket in a clamp, never in your fingers."), h="4.3in"),
        page(3, "J2, J3 and J5: the 3-pin sockets", "The two level sensors and the leak probe.", pic_plan(),
             ["J2 STAND and J3 BUCKET: pin 1 <b>+5V</b>, pin 2 <b>GND</b>, pin 3 <b>OUT</b>.",
              "J5 LEAK: pin 1 <b>+3V3</b> (its own colour), pin 2 <b>GND</b>, pin 3 <b>OUT</b>.",
              "Do one cup at a time, the middle one first, so the iron can reach the others.",
              "Mark each socket with tape: <b>J2</b>, <b>J3</b>, <b>J5</b>. They look the same."], h="2.9in"),
        page(4, "J1 PUMP and D1", "The pump socket carries the diode that protects the relay.", pic_d1(),
             ["Bend D1's legs so it lies across the two cups. Clip the legs to cup depth.",
              "Pin 1: the <b>striped</b> end of D1 and the 20 AWG <b>red</b> lead go into the cup together.",
              "Pin 2: D1's other leg and the 20 AWG <b>black</b> lead.",
              "Keep D1 tight against the back, inside the circle of the thread: the socket still has to slide through its hole.",
              "Before soldering: is the stripe at pin 1? Look again. Then solder and let it cool. D1's legs stop a sleeve sliding over each cup, so use one wide sleeve over both: tutorial 10, page 4, has the steps. Its sleeves go on <b>before</b> you solder.",
              "Tape label: <b>J1</b>."], h="3.6in"),
        page(5, "J4 SPKR", "Speaker socket: the same as J1 without the diode.", pic_plan(),
             ["Pin 1: 20 AWG <b>red</b> (SPK +). Pin 2: 20 AWG <b>black</b> (SPK −).", "Shrink both cups. Tape label: <b>J4</b>."], h="2.9in"),
        free(6, "Beep test the sockets", "Check each pin reaches its own lead and nothing else.",
             "<p>The front holes are small. Push a male Dupont pin or a short piece of resistor leg into a hole and touch the probe to that.</p>"
             + ticks([("J2, J3, J5", "Front hole 1 to the pin 1 lead end, hole 2 to lead 2, hole 3 to lead 3", "<b>Beep</b> each"),
                      ("J2, J3, J5", "Lead 1 to lead 2, 2 to 3, 1 to 3", "<b>No beep</b>"),
                      ("J4", "Hole 1 to red lead, hole 2 to black lead. Then red to black", "<b>Beep, beep, no beep</b>"),
                      ("J1", "Hole 1 to red lead, hole 2 to black lead", "<b>Beep</b> each"),
                      ("J1, diode check", "Meter on the diode setting. Red probe on the <b>black</b> lead, black probe on the <b>red</b> lead", "About <b>0.5 V</b>. Swap the probes: <b>OL</b> (nothing)")],
                     head=["Socket", "Probes", "Expect"])
             + "<p class='tip warn'>J1 shows 0.5 V with the probes the other way round (red on red)? D1 is backwards. Fix it now: it would short the pump rail.</p>"),
        page(7, "12 V input harness", "Jack, fuse, diode and four wires, joined in three splices. <b>Tutorial 11 takes this page and the next one slowly.</b> Box on its back, pigtails pulled out.", pic_harness(),
             ["<b>Fit J0 first.</b> The fuse holder won't fit through the jack's hole, so the harness is built with the jack already in the wall. Pigtails in from outside, turn the jack until its flat lines up with the hole's flat, nut on from inside: finger-tight plus a quarter turn.",
              "Find the jack's <b>+ pigtail</b>: plug the brick into J0, meter on DC volts, read both pigtails (ends apart!). The one that reads +12 V with the red probe on it is +. <b>Unplug</b>, then tape it red.",
              "<b>P1:</b> + pigtail to one fuse holder lead. Heat shrink on first, twist, solder, shrink.",
              "<b>+12 V splice:</b> heat shrink on. Twist the fuse holder's other lead, two 15 cm red 22 AWG wires and D2's <b>striped</b> leg together. Solder. Shrink.",
              "<b>GND splice:</b> heat shrink on. Twist the − pigtail, two 15 cm black 22 AWG wires and D2's other leg. Solder. Shrink.",
              "Sleeve D2's bare legs with heat shrink so nothing can touch them. Tin the four free wire ends. Tape labels: U2 IN +, U3 IN +, U2 IN −, U3 IN −."],
             learn=("A splice", "joins several wires in one joint. Lay the stripped ends side by side, twist them, solder until the solder soaks through, then shrink a sleeve over it."),
             warn="Brick plugged in only for the + check. Pigtail ends apart. Unplug before you solder.", h="4.0in"),
        page(8, "Test the harness", "The full power-on test. It proves the jack, fuse and D2 before the box sees 12 V.", pic_test12(),
             ["Fuse in. Beep test first: red ends to black ends, <b>no steady beep</b>.",
              "Plug in the brick. Each red end reads about <b>+12 V</b> against a black end.",
              "Touch D2: cold. Warm D2 means it's backwards: <b>unplug</b> and fix it.",
              "<b>Unplug.</b>"], warn="Wire ends apart and away from metal. Unplug before you touch any bare end.", h="3.4in"),
        page(9, "Fit the sockets in the wall", "Each GX12 socket goes in from outside, its nut on from inside.", pic_mount(),
             ["Feed the leads in through the hole from <b>outside</b>, then push the socket into the hole. Turn it until its flat side lines up with the flat in the hole.",
              "Inside: slide the nut over the leads and screw it onto the socket. Finger-tight, then <b>one quarter turn</b> with pliers. The wall is plastic: too tight cracks it.",
              "Order, left to right from outside: <b>J1, J5, J2, J3, J4</b>, then J0 (already in). Check each socket against the name engraved by its hole.",
              "Fold the leads out of the way. They get connected in tutorials 5 and 6."], h="3.7in"),
    ]
