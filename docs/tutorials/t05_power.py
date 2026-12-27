"""05 Power wiring: harness into the buck carrier, pump rail to relay and J1, logic rail to the main board, S3 and amp."""
from kit import (HERE, image, BLK, GREY, GRN, ORG, RED, block, box_map, callout, cover, heatshrink, lines, meter, new_svg, page, probe,
                 screws, ticks, wire)

NAME, TITLE = "05-power-wiring", "Thirst-O-Matic tutorial 5: power wiring"
PUMP = ORG          # +5V_P, the pump rail


def carrier(s, x, y):
    """The buck carrier from above, IN edge at the bottom. Returns its 8 terminal screws."""
    s.rect(x, y, 260, 230, fill="#f1e6c8", stroke="#a88b4a", sw=2, rx=8)
    pts = {}
    for i, u in enumerate(("U3", "U2")):
        bx = x + 30 + i * 120
        s.rect(bx, y + 60, 80, 110, fill="#15803d", stroke="#0f172a", sw=1.5, rx=4)
        s.text(bx + 40, y + 112, u, 20, "middle", "800", "#ffffff")
        s.text(bx + 40, y + 132, "LOGIC" if u == "U3" else "PUMP", 11, "middle", "700", "#dcfce7")
        for end, ty in (("OUT", y + 28), ("IN", y + 202)):
            t = screws(s, bx + 24, ty, ["−", "+"], body="#22c55e", side="up" if end == "OUT" else "down",
                       colors={"+": RED}, pitch=32, size=14)
            s.text(bx + 40, ty + (28 if end == "OUT" else -20), f"{u} {end}", 11.5, "middle", "800")
            pts[f"{u}{end}−"], pts[f"{u}{end}+"] = t["−"], t["+"]
    s.circle(x + 215, y + 60, 15, fill="#1e293b")
    s.text(x + 215, y + 64, "C2", 10, "middle", "800", "#ffffff")
    return pts


def relay(s, x, y):
    """Your relay module from above, input end on the left: DC+, DC−, IN top to bottom; NC, COM, NO on the
    right end, top to bottom (as printed, photo Dec 19 2026). Returns the screws by name."""
    s.rect(x, y, 240, 130, fill="#e9d5ff", stroke="#334155", sw=2, rx=8)
    s.text(x + 120, y + 55, "K1 relay", 16, "middle", "800")
    s.text(x + 120, y + 75, "jumper on H", 12, "middle", "700", GREY)
    b = screws(s, x + 18, y + 30, ["DC+", "DC−", "IN"], vertical=True, pitch=35, body="#2563eb", side="right",
               colors={"DC+": PUMP})
    a = screws(s, x + 222, y + 30, ["NC", "COM", "NO"], vertical=True, pitch=35, body="#2563eb", side="left")
    return {**a, **b}


def pic_overview():
    s = new_svg(790, 480)
    c = carrier(s, 20, 200)
    r = relay(s, 477, 105)
    block(s, 560, 400, 170, 60, "J1 PUMP", "wall socket", fill="#cbd5e1")
    block(s, 20, 20, 300, 80, "Main board T1", "then on to the S3 and amp", fill="#fde68a")
    wire(s, [c["U3OUT+"], (c["U3OUT+"][0], 100)], RED)
    wire(s, [c["U3OUT−"], (c["U3OUT−"][0], 100)], BLK)
    dcm, dcp, com, no = r["DC−"], r["DC+"], r["COM"], r["NO"]
    wire(s, [c["U2OUT−"], (c["U2OUT−"][0], dcm[1]), dcm], BLK)
    wire(s, [(400, dcm[1]), (400, 430), (560, 430)], BLK)
    s.circle(400, dcm[1], 6, fill=BLK)
    wire(s, [c["U2OUT+"], (c["U2OUT+"][0], dcp[1]), dcp], PUMP)
    wire(s, [(430, dcp[1]), (430, 290), (765, 290), (765, com[1]), com], PUMP)
    s.circle(430, dcp[1], 6, fill=PUMP)
    wire(s, [no, (745, no[1]), (745, 400)], RED)
    s.text(345, dcm[1] - 8, "Y-splice", 11.5, "middle", "700", GREY)
    s.text(600, 284, "to COM", 11.5, "middle", "700", PUMP)
    for n in ("U2IN+", "U3IN+"):
        wire(s, [c[n], (c[n][0], 470)], RED, 4)
    for n in ("U2IN−", "U3IN−"):
        wire(s, [c[n], (c[n][0], 470)], BLK, 4)
    s.text(300, 470, "← 12 V harness", 12, "start", "700", GREY)
    lines(s, 350, 20, ["*Orange: +5V_P, the pump rail (U2)", "*Red: +5 V logic (U3), and relay NO to J1",
                       "*Black: ground", "Relay drawn from above: inputs left,", "switch screws right, as printed on yours."], 12.5)
    return s.markup()


def pic_screw():
    s = new_svg(790, 300)
    s.text(10, 24, "A wire under a screw terminal", 16, weight="800")
    for i, (t, ok) in enumerate((("Right: tinned end all the way in", True), ("Wrong: insulation under the clamp", False),
                                 ("Wrong: bare copper sticking out", False))):
        x = 30 + i * 260
        s.rect(x + 60, 80, 90, 110, fill="#3b82f6", stroke="#1e3a8a", sw=2, rx=5)
        s.circle(x + 105, 110, 14, fill="#f1f5f9", stroke="#1e293b", sw=2)
        s.rect(x + 80, 150, 50, 22, fill="#94a3b8")
        if ok:
            wire(s, [(x, 161), (x + 70, 161)], RED, 8)
            s.rect(x + 70, 157, 55, 8, fill="#cbd5e1", rx=3)
        elif i == 1:
            wire(s, [(x, 161), (x + 115, 161)], RED, 8)
        else:
            wire(s, [(x, 161), (x + 35, 161)], RED, 8)
            s.rect(x + 35, 157, 90, 8, fill="#cbd5e1", rx=3)
        s.text(x + 105, 220, t, 13, "middle", "800", GRN if ok else RED)
    lines(s, 30, 262, ["Strip 6 to 7 mm, tin lightly. Push in until the insulation just touches the terminal. Tighten. Tug: it must not move."], 13)
    return s.markup()


def pic_y():
    s = new_svg(790, 230)
    s.text(10, 24, "A Y-splice: one wire in, two wires out", 16, weight="800")
    wire(s, [(40, 120), (300, 120)], PUMP, 6)
    wire(s, [(330, 110), (520, 70), (700, 70)], PUMP, 5)
    wire(s, [(330, 130), (520, 170), (700, 170)], PUMP, 5)
    heatshrink(s, 290, 120, 60, h=26)
    s.text(40, 105, "from U2 OUT + (22 AWG)", 13, weight="700")
    s.text(705, 74, "to relay DC+", 13, weight="800")
    s.text(705, 174, "to relay COM", 13, weight="800")
    s.text(320, 160, "solder + heat shrink", 12, "middle", "700", GREY)
    lines(s, 40, 210, ["The tiny terminals on the carrier take one wire each. Where one terminal feeds two places, splice near the far end."], 13)
    return s.markup()


def pic_logic():
    s = new_svg(790, 400)
    m = screws(s, 80, 70, ["T1 +", "T1 −", "T2 +", "T2 −", "T3 +", "T3 −"], pitch=56, body="#3b82f6", side="up",
               colors={"T1 +": RED, "T2 +": RED, "T3 +": RED})
    s.rect(40, 92, 330, 30, fill="#fde68a", rx=4)
    s.text(205, 112, "main board, top edge", 12, "middle", "800")
    block(s, 30, 270, 140, 70, "Carrier", "U3 OUT")
    block(s, 260, 270, 170, 70, "S3 breakout", "5V and GND screws", fill="#bfdbfe")
    block(s, 500, 270, 170, 70, "Amp U4", "Vin and GND pins", fill="#fee2e2")
    wire(s, [m["T1 +"], (80, 270)], RED)
    wire(s, [m["T1 −"], (136, 270)], BLK)
    wire(s, [m["T2 +"], (192, 200), (300, 200), (300, 270)], RED)
    wire(s, [m["T2 −"], (248, 180), (360, 180), (360, 270)], BLK)
    wire(s, [m["T3 +"], (304, 160), (540, 160), (540, 270)], RED)
    wire(s, [m["T3 −"], (360, 140), (620, 140), (620, 270)], BLK)
    lines(s, 450, 40, ["*Every red here is +5 V (logic).", "*Every black is GND.", "All of it is 22 AWG, to fit", "the carrier's tiny terminals."], 13)
    return s.markup()


def pic_check():
    s = new_svg(790, 360)
    c = carrier(s, 30, 70)
    r, k = meter(s, 600, 40, "5.10")
    probe(s, [r, (r[0], 250), (c["U3OUT+"][0], 250), (c["U3OUT+"][0] - 30, 40), c["U3OUT+"]], RED)
    probe(s, [k, (k[0], 300), (c["U3OUT−"][0] - 60, 300), (c["U3OUT−"][0] - 60, 40), c["U3OUT−"]], BLK)
    lines(s, 320, 40, ["Then the same at:", "main board T1, T2, T3", "S3 breakout 5V to GND", "amp Vin to GND", "relay DC+ to DC− (U2)"], 13)
    return s.markup()


def pic_photo():
    """The real carrier, built Dec 18, with its terminals named. IN edge on the left here."""
    s = new_svg(790, 360)
    k = 0.42
    s.add(image(HERE / "img/buck-carrier-built.jpg", 1500 * k, 2000 * k, 0, -260))
    tag = lambda x, y, text, col: (s.rect(x - 4, y - 15, len(text) * 7.6 + 8, 21, fill="#ffffff", stroke=col, sw=2, rx=4),
                                   s.text(x, y + 1, text, 13, "start", "800", col))
    for (px, py), (lx, ly), text, col in (((134, 59), (10, 16), "U3 IN", RED), ((130, 206), (10, 290), "U2 IN", RED),
                                          ((445, 34), (470, 16), "U3 OUT", BLK), ((496, 164), (560, 120), "U2 OUT", PUMP),
                                          ((265, 59), (230, 16), "U3 logic", BLK), ((277, 194), (200, 300), "U2 pump", PUMP),
                                          ((424, 160), (420, 300), "C2", BLK)):
        s.line([(px, py), (lx + 20, ly)], col, w=2.5)
        s.circle(px, py, 5, fill=col)
        tag(lx, ly, text, col)
    lines(s, 640, 60, ["*Your carrier", "Here the IN edge is", "on the left. In the box", "it faces the wall.", "",
                       "On every terminal,", "with IN toward you:", "− left, + right."], 12.5)
    return s.markup()


def sections():
    return [
        cover("Power wiring: what you are building",
              "12 V comes in at J0. U2 makes 5 V for the pump and relay, U3 makes 5 V for everything else. The two only meet at ground.",
              pic_overview(),
              [("", "22 AWG red and black wire, and some of a third colour for the pump rail if you have one"),
               ("", "The 12 V harness and J1 leads from tutorial 3"),
               ("", "Heat shrink, solder, flux, small flat screwdriver, wire stripper, meter"),
               ("", "Dupont female contacts and single housings (for the amp's header pins)")],
              ["<b>Brick unplugged</b> for every step except the last.",
               "Check + and − twice at every terminal. A reversed buck input will probably kill it.",
               "The pump rail (U2) and the logic rail (U3) never join except at ground.",
               "Tug every wire after tightening its screw."],
              h="4.5in", before="tutorials 3 and 4: connectors in the wall, every board screwed down."),
        page(1, "Wires under screws", "Almost every power wire ends under a screw. Learn the good one once.", pic_screw(),
             ["Practise on a spare terminal: strip 6 to 7 mm, tin lightly, clamp, tug.",
              "Header pins instead of screws (the amp)? Crimp a Dupont female on the wire instead (tutorial 0, page 7) and push it on."],
             learn=("Ferrules", "are little metal tubes crimped over the strands. They do the same job as tinning. Use either, not both."), h="3.2in"),
        page(2, "12 V into the carrier", "The harness's four ends go into the two IN terminals. Tutorial 11, step 9, takes this slowly. Its step 10 is a powered check to do before page 3.", [(pic_photo(), "3.3in"), (pic_overview(), "3.6in")],
             ["Route the harness from J0 to the carrier's IN edge. Trim the four wires so they reach with a little slack, strip 6 mm, tin.",
              "Red <b>U2 IN +</b> wire into U2 IN <b>+</b> (right screw). Black <b>U2 IN −</b> into U2 IN <b>−</b> (left screw).",
              "Red <b>U3 IN +</b> into U3 IN <b>+</b>. Black <b>U3 IN −</b> into U3 IN <b>−</b>.",
              "Look again: on every carrier terminal, <b>− is left, + is right</b>, seen from above with IN toward the wall."],
             warn="Brick unplugged"),
        page(3, "Pump rail: U2 to the relay", "U2's 5 V feeds the relay's coil and its switch.", [(pic_y(), "2.2in"), (pic_overview(), "3.4in")],
             ["Cut a 22 AWG wire from U2 OUT <b>+</b> to near the relay. Y-splice it into two short ends: one to relay <b>DC+</b>, one to relay <b>COM</b>.",
              "Cut a black 22 AWG wire from U2 OUT <b>−</b> to near the relay. Y-splice it: one end to relay <b>DC−</b>, the other to <b>J1's black lead</b> (solder and shrink, no screw).",
              "Into U2 OUT: + wire right, − wire left. Tug both."],
             warn="Brick unplugged",
             learn=("Why not through the main board?", "The pump's current kicks the ground around when it starts. Keeping its ground on its own wire back to U2 keeps that noise away from the sensors and the S3.")),
        page(4, "Relay to J1", "The relay is the pump's on/off switch: COM is the common side, NO joins to it when the relay clicks on.",
             pic_overview(),
             ["J1's <b>red</b> lead (pin 1, the D1 stripe side) into the relay's <b>NO</b> screw.",
              "Nothing in <b>NC</b>.",
              "Beep test: relay NO to COM, <b>no beep</b> (relay off). J1 black lead to U2 OUT −, <b>beep</b>."],
             warn="Brick unplugged", h="4.5in"),
        page(5, "Logic rail: U3 to the main board, S3 and amp", "Main board T1 is the hub that shares U3's 5 V out.", pic_logic(),
             ["U3 OUT <b>+</b> → main board <b>T1 +</b>. U3 OUT <b>−</b> → <b>T1 −</b>. Red and black 22 AWG.",
              "<b>T2 +</b> → S3 breakout <b>5V</b> screw (top of the right-hand row). <b>T2 −</b> → the <b>GND</b> screw just below it. Leave room: the screen's power joins T2 in tutorial 7.",
              "<b>T3 +</b> → amp <b>Vin</b>. <b>T3 −</b> → amp <b>GND</b> (Dupont females on the amp's pins).",
              "<b>Never</b> power the S3 through its breakout's barrel jack. Its only power is this 5V screw."],
             warn="Brick unplugged", h="3.9in"),
        page(6, "Beep tests", "Every power wire checked before 12 V goes in.", None,
             ["Meter on beep. Work down the table. A short chirp on a capacitor is fine, a steady beep is not."],
             warn="Brick unplugged",
             extra=ticks([("U2 IN +", "U2 IN −", "<b>No steady beep</b>"), ("U3 IN +", "U3 IN −", "<b>No steady beep</b>"),
                          ("U2 OUT +", "U3 OUT +", "<b>No beep</b>: the two rails stay apart"),
                          ("U2 OUT −", "U3 OUT −", "<b>Beep</b>: grounds meet"),
                          ("U3 OUT +", "T1 +, T2 +, T3 +, S3 5V, amp Vin", "<b>Beep</b> each"),
                          ("U2 OUT +", "Relay DC+ and COM", "<b>Beep</b> each"),
                          ("U2 OUT −", "Relay DC−, J1 black lead", "<b>Beep</b> each"),
                          ("Relay NO", "J1 red lead", "<b>Beep</b>"),
                          ("Relay NO", "Relay COM", "<b>No beep</b>")], head=["Probe 1", "Probe 2", "Expect"])),
        page(7, "First 12 V", "Power with the S3 not plugged in and nothing on the outside sockets.", pic_check(),
             ["ESP32-S3 <b>not</b> in its breakout. Nothing plugged into J1–J5.",
              "Plug in the brick. Nothing should smell, click loudly, or get warm.",
              "Meter on DC volts: <b>5.05 to 5.15 V</b> at each place in the list. Tick them on the table below.",
              "The relay's power LED may light. The relay must <b>not</b> click on.",
              "<b>Unplug.</b> Wait until U2 OUT reads 0 V (C2 holds charge for a while)."],
             warn="Hands off bare metal while it's plugged in. Smoke or heat: unplug first, then look.",
             extra=ticks([("U3 OUT", ""), ("Main board T1, T2, T3", ""), ("S3 breakout 5V to GND", ""), ("Amp Vin to GND", ""),
                          ("U2 OUT", ""), ("Relay DC+ to DC−", "")], head=["Where", "Reading"]), h="3.5in"),
    ]
