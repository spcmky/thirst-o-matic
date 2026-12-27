"""00 Skills: the handful of techniques every other tutorial uses, with a practice board at the end."""
from kit import (BLK, BRN, GREY, GRN, RED, YEL, BLUE, arrow, callout, cover, free, heatshrink, lines, meter, new_svg, page,
                 probe, resistor, wire)

NAME, TITLE = "00-skills", "Thirst-O-Matic tutorial 0: skills"

ORDER = [("0", "Skills (this one)", "Practise on a spare perfboard first"),
         ("1", "Main board", "Solder the 5×7 cm perfboard"),
         ("2", "Lid board", "Solder the 4×6 cm LED board"),
         ("—", "Buck carrier", "Already built and tested (Dec 18): <i>buck-carrier/buck-carrier.pdf</i>"),
         ("3", "Panel connectors", "GX12 leads, D1, DC jack, fuse and D2"),
         ("4", "Inserts and mounting", "Heat-set inserts, then every board into the box"),
         ("5", "Power wiring", "12 V in, both 5 V rails, relay"),
         ("6", "Signal wiring", "Sensors, S3 screws, relay input, amp"),
         ("7", "Lid and screen", "Screen, lid board, the lid cable"),
         ("8", "Speaker box", "Driver, socket, baffle and the speaker cable"),
         ("9", "Outside cables and first power", "Sensor, pump and leak plugs; power up in order"),
         ("10", "GX12 connectors", "Reference: keep it beside you for sheets 3, 5, 6, 8 and 9"),
         ("11", "12 V input", "Fuse, splices and lengths, slowly: use it at sheet 3 step 7 and sheet 5 step 2")]


def iron(s, x, y, ang=-35, L=170):
    """Soldering iron, tip at (x, y), handle up and to the right."""
    import math
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    tip = (x, y)
    shaft = (x + ux * 60, y + uy * 60)
    grip = (x + ux * L, y + uy * L)
    s.line([tip, shaft], "#94a3b8", w=7)
    s.line([shaft, (x + ux * 85, y + uy * 85)], "#475569", w=14)
    s.line([(x + ux * 85, y + uy * 85), grip], "#1d4ed8", w=24)
    s.circle(x, y, 4, fill="#94a3b8")


def solder_spool(s, x, y, tip):
    wire(s, [(x, y), tip], "#cbd5e1", 4)


def pic_strip():
    s = new_svg(790, 330)
    s.text(10, 24, "How much insulation to take off", 16, weight="800")
    for i, (mm, use) in enumerate(((7, "Screw terminals: 6 to 7 mm"), (2.3, "Crimp contacts (Dupont, JST-XH): 2 to 2.5 mm"),
                                   (4, "Solder cups: about 4 mm (splices: 10 mm)"))):
        y = 80 + i * 80
        k = 14
        s.rect(60, y - 9, 300, 18, fill=RED, rx=9)
        s.rect(360, y - 5, mm * k, 10, fill="#d97706", rx=4)
        s.line([(360, y + 18), (360 + mm * k, y + 18)], BLK, w=1.5)
        for xx in (360, 360 + mm * k):
            s.line([(xx, y + 12), (xx, y + 24)], BLK, w=1.5)
        s.text(360 + mm * k / 2, y + 38, f"{mm:g} mm", 12, "middle", "800")
        s.text(470, y + 5, use, 14, weight="700")
    lines(s, 60, 300, ["*Wire stripper: put the wire in the hole marked with your wire size (22 or 20 AWG), squeeze, pull.",
                       "A nick in the copper or cut strands? Cut that end off and strip again."], 13)
    return s.markup()


def pic_tin():
    s = new_svg(790, 400)
    s.text(10, 24, "Tinning: coat the bare strands with a thin layer of solder", 16, weight="800")
    for i, (title, x) in enumerate((("1. Twist the strands", 30), ("2. Flux, then heat", 290), ("3. Feed solder in", 540))):
        s.text(x + 100, 70, title, 14, "middle", "800")
        s.rect(x, 190, 120, 18, fill=RED, rx=9)
        col = "#d97706" if i < 2 else "#cbd5e1"
        s.rect(x + 120, 193, 70, 12, fill=col, rx=5)
        if i == 0:
            for k in range(6):
                s.line([(x + 125 + k * 11, 193), (x + 132 + k * 11, 205)], "#92400e", w=2)
            arrow(s, (x + 210, 150), (x + 175, 180), GREY)
            s.text(x + 212, 146, "twist tight", 12, weight="700", color=GREY)
        if i == 1:
            s.rect(x + 140, 100, 16, 70, fill="#a3e635", stroke="#3f6212", rx=4)
            s.text(x + 166, 120, "flux pen", 12, weight="700", color="#3f6212")
            iron(s, x + 165, 210, 35, 115)
        if i == 2:
            iron(s, x + 165, 210, 35, 115)
            solder_spool(s, x + 120, 110, (x + 155, 190))
            s.text(x + 60, 104, "solder", 12, weight="700", color=GREY)
    lines(s, 30, 330, ["Hold the iron UNDER the wire, the solder on TOP. Solder flows toward heat, so it soaks into the strands.",
                       "*Done when: the strands look silver and smooth, still thin enough to fit the terminal or cup.",
                       "Too much and it becomes a blob that won't fit: heat it and flick the extra off onto the sponge."], 13)
    return s.markup()


def pic_joint():
    s = new_svg(790, 420)
    s.text(10, 24, "A joint on the perfboard, seen from the side", 16, weight="800")
    by = 220
    s.rect(60, by, 330, 16, fill="#f1e6c8", stroke="#a88b4a", sw=2)
    s.rect(200, by - 3, 50, 4, fill="#c2873b")
    s.rect(200, by + 15, 50, 4, fill="#c2873b")
    s.line([(225, by - 90), (225, by + 60)], "#94a3b8", w=5)
    s.rect(205, by - 110, 40, 22, fill="#e7d3a6", stroke="#8a6a2c", rx=8)
    s.text(150, by - 60, "part leg", 13, "end", "700", GREY)
    s.text(70, by - 8, "parts side", 12, weight="700", color=GREY)
    s.text(70, by + 40, "copper side: solder here", 12, weight="700", color=BRN)
    iron(s, 210, by + 26, 150, 150)
    solder_spool(s, 330, by + 110, (238, by + 30))
    lines(s, 80, by + 130, ["1. Iron touches the pad AND the leg together.",
                            "2. Count 1-2, then feed solder into the joint, not onto the iron.",
                            "3. Solder away first, then the iron. Don't move it for 3 seconds."], 13)
    ox = 470
    s.text(ox + 150, 60, "What a joint should look like", 14, "middle", "800")
    for i, (good, name, shape) in enumerate(((True, "Good: shiny little cone", "cone"), (False, "Ball: pad wasn't hot", "ball"),
                                             (False, "Bridge: touches the next hole", "bridge"))):
        y = 110 + i * 100
        s.rect(ox, y, 140, 10, fill="#f1e6c8", stroke="#a88b4a")
        for hx in (ox + 40, ox + 100):
            s.rect(hx - 14, y + 10, 28, 3, fill="#c2873b")
        s.line([(ox + 40, y - 20), (ox + 40, y + 40)], "#94a3b8", w=4)
        if shape == "cone":
            s.add(f"<path d='M{ox + 24},{y + 13} L{ox + 40},{y + 38} L{ox + 56},{y + 13} Z' fill='#cbd5e1' stroke='#64748b'/>")
        elif shape == "ball":
            s.circle(ox + 40, y + 28, 13, fill="#cbd5e1", stroke="#64748b")
        else:
            s.add(f"<path d='M{ox + 24},{y + 13} Q{ox + 70},{y + 40} {ox + 116},{y + 13} Z' fill='#cbd5e1' stroke='#64748b'/>")
        s.text(ox + 160, y + 24, name, 13, weight="800", color=GRN if good else RED)
    s.text(ox + 160, 410, "Clip legs to under 3 mm after soldering.", 12.5, "middle", "700", GREY)
    return s.markup()


def pic_runs():
    s = new_svg(790, 380)
    s.text(10, 24, "A bare-wire run on the copper side", 16, weight="800")
    P = 38
    for c in range(8):
        for r in range(3):
            x, y = 80 + c * P, 80 + r * P
            s.circle(x, y, 12, fill="#c2873b", stroke="#8a6a2c")
            s.circle(x, y, 4, fill="#ffffff")
    y = 80 + P
    s.line([(80, y), (80 + 7 * P, y)], "#cbd5e1", w=6)
    for c in range(8):
        s.circle(80 + c * P, y, 9, fill="#e5e7eb", stroke="#64748b", sw=2)
    lines(s, 80, 220, ["1. Lay the wire flat across every hole in the list.",
                       "2. Tack each end with solder so it can't move.",
                       "3. Solder EVERY hole in between.",
                       "Each hole is its own island of copper. Holes only", "connect where wire and solder join them."], 13)
    ox = 470
    s.text(ox, 60, "Made a bridge?", 15, weight="800", color=RED)
    lines(s, ox, 88, ["Two holes joined by accident, where", "the plan does not join them.", "",
                      "*Fix it:", "1. Clean iron tip, touch the bridge:", "   the extra solder often follows the tip.",
                      "2. Still there? Lay solder wick on it,", "   press the iron on top for 2 seconds.",
                      "3. Or scrape between the holes with a", "   craft knife (board cold, power off).",
                      "4. Beep test the two holes: no beep now."], 13)
    return s.markup()


def pic_shrink():
    s = new_svg(790, 380)
    s.text(10, 24, "Heat shrink: insulates a joint. It must go on BEFORE you solder", 16, weight="800")
    rows = (("1. Slide it on, far from the joint", False, 40), ("2. Solder the joint", False, 150),
            ("3. Slide it over, then heat it", True, 260))
    for i, (t, shrunk, y) in enumerate(rows):
        s.text(30, y + 30, t, 14, weight="800")
        wy = y + 70
        s.rect(330, wy - 6, 170, 12, fill=RED, rx=6)
        s.rect(500, wy - 4, 40, 8, fill="#cbd5e1")
        s.rect(540, wy - 6, 170, 12, fill=RED, rx=6)
        if i == 0:
            heatshrink(s, 360, wy, 70, h=22, shrunk=False)
        elif i == 1:
            heatshrink(s, 360, wy, 70, h=22, shrunk=False)
            iron(s, 520, wy - 6, -60, 90)
        else:
            heatshrink(s, 485, wy, 70, h=16)
            for k in range(3):
                wire(s, [(500 + k * 20, wy + 40), (505 + k * 20, wy + 25)], "#f97316", 3)
            s.text(330, wy + 48, "Heat gun, or a lighter flame held a finger-width below. Keep it moving.", 12, weight="700", color=GREY)
    return s.markup()


def pic_meter():
    s = new_svg(790, 400)
    s.text(10, 24, "Two meter settings do almost all the testing", 16, weight="800")
    r, k = meter(s, 40, 60, "0.01", "beep / Ω")
    s.circle(370, 190, 8, fill="#cbd5e1", stroke=BLK)
    s.circle(470, 190, 8, fill="#cbd5e1", stroke=BLK)
    wire(s, [(378, 190), (462, 190)], "#cbd5e1", 4)
    probe(s, [r, (r[0], 300), (300, 300), (300, 190), (370, 190)], RED)
    probe(s, [k, (k[0], 330), (540, 330), (540, 190), (470, 190)], BLK)
    s.text(420, 170, "joined: BEEP", 14, "middle", "800", GRN)
    lines(s, 200, 70, ["*Beep test (continuity)", "Dial to the sound-wave symbol.", "Touch the probe tips together: it beeps.",
                       "Beep = connected. Silence = not connected.", "*Always with the power OFF."], 13)
    r2, k2 = meter(s, 600, 60, "12.1", "DC volts")
    lines(s, 600, 270, ["*DC volts (V with a straight line)", "Red on +, black on −.",
                        "A minus sign means the", "probes are swapped."], 12.5)
    return s.markup()


def pic_crimp():
    s = new_svg(790, 420)
    s.text(10, 24, "Crimping a Dupont or JST-XH contact", 16, weight="800")
    steps = [("1. Strip 2 to 2.5 mm", 40), ("2. Two sets of tabs", 230), ("3. Crimp in the jaw", 420), ("4. Click into the housing", 610)]
    for i, (t, x) in enumerate(steps):
        s.text(x + 70, 64, t, 13, "middle", "800")
        if i == 0:
            s.rect(x, 150, 100, 12, fill=BLUE, rx=6)
            s.rect(x + 100, 152, 30, 8, fill="#d97706", rx=3)
        if i in (1, 2):
            s.rect(x, 140, 140, 30, fill="#e5e7eb", stroke="#64748b", rx=3)
            s.rect(x + 10, 132, 30, 46, fill="#cbd5e1", stroke="#475569")
            s.rect(x + 55, 136, 26, 38, fill="#cbd5e1", stroke="#475569")
            s.text(x + 25, 196, "grips", 11, "middle", "700", GREY)
            s.text(x + 25, 210, "insulation", 11, "middle", "700", GREY)
            s.text(x + 68, 196, "grips", 11, "middle", "700", GREY)
            s.text(x + 68, 210, "copper", 11, "middle", "700", GREY)
            if i == 2:
                s.rect(x - 4, 100, 150, 26, fill="#334155", rx=4)
                s.rect(x - 4, 184 + 40, 150, 26, fill="#334155", rx=4)
                arrow(s, (x + 70, 92), (x + 70, 112), RED)
                arrow(s, (x + 70, 262), (x + 70, 242), RED)
                s.text(x + 70, 290, "squeeze until the", 11.5, "middle", "700")
                s.text(x + 70, 305, "ratchet lets go", 11.5, "middle", "700")
        if i == 3:
            s.rect(x + 20, 110, 80, 90, fill="#1f2937", rx=4)
            for k in range(3):
                s.rect(x + 30 + k * 22, 120, 16, 70, fill="#374151", stroke="#4b5563")
            arrow(s, (x + 60, 290), (x + 60, 210), GRN, 3)
            s.text(x + 60, 310, "tab side up, push", 11.5, "middle", "700")
            s.text(x + 60, 325, "until it clicks", 11.5, "middle", "700")
    lines(s, 40, 370, ["*Tug test every crimp: a firm pull must not move the wire. If it moves, cut it off and crimp a new contact.",
                       "Jaws stuck halfway? Use the crimper's release lever. Don't force it open."], 13)
    return s.markup()


def pic_practice():
    s = new_svg(790, 300)
    P = 26
    for c in range(14):
        for r in range(8):
            s.circle(60 + c * P, 50 + r * P, 8, fill="#e9dcb8", stroke="#c9b78a")
    for c in (1, 3, 5, 7):
        resistor(s, 60 + (c + 1.5) * P, 50 + P, "10k", L=1.5 * P)
    s.line([(60 + P, 50 + 4 * P), (60 + 12 * P, 50 + 4 * P)], "#cbd5e1", w=5)
    s.circle(60 + 6 * P, 50 + 6 * P, 9, fill="#cbd5e1")
    s.circle(60 + 7 * P, 50 + 6 * P, 9, fill="#cbd5e1")
    s.rect(60 + 6 * P, 50 + 6 * P - 5, P, 10, fill="#cbd5e1")
    callout(s, (60 + 4.5 * P, 50 + P), (470, 60), ["1. Resistor legs", "aim for cones"])
    callout(s, (60 + 10 * P, 50 + 4 * P), (470, 140), ["2. A bare-wire run", "beep it end to end"])
    callout(s, (60 + 6.5 * P, 50 + 6 * P), (470, 220), ["3. A bridge on purpose", "then remove it"])
    return s.markup()


def sections():
    rows = "".join(f"<tr><td><b>{n}</b></td><td><b>{t}</b></td><td>{d}</td></tr>" for n, t, d in ORDER)
    intro = f"""<section><header><span class='letter'>&#9733;</span><div><h1>Thirst-O-Matic build tutorials</h1>
<p>Every soldering, crimping, wiring and assembly job, one step per page, in the order to do them.</p></div></header>
<h2>The set</h2><table class='plain'>{rows}</table>
<h2>How to use these sheets</h2><ul>
<li>Print them. Work one page at a time and tick each box as you go.</li>
<li><b>Yellow glow</b> in a picture = what this step adds. Things without a glow were done on an earlier page.</li>
<li><b>Red bars</b> at the top of a page are safety rules for that step. Read them before you start.</li>
<li><b>Green dashed boxes</b> explain a technique the first time you need it.</li>
<li>Stuck or something looks different from the picture? Stop and ask before you solder. Undoing a joint is harder than waiting.</li></ul>
<h2>Tools for the whole build</h2><ul>
<li>Soldering iron with a fine tip, plus a heat-set insert tip. Damp sponge or brass wool.</li>
<li>Solder (Sn63/Pb37, 0.8 mm), flux pen, solder wick if you have it.</li>
<li>Multimeter, wire stripper, flush cutters, small flat and Phillips screwdrivers.</li>
<li>Qibaok crimper with the Dupont and JST-XH contacts and housings.</li>
<li>Heat shrink assortment, lighter or heat gun, zip ties, fine marker, masking tape.</li>
<li>Safety glasses (clipped legs fly), a fan or open window for flux smoke. Wash hands after touching leaded solder.</li></ul></section>"""
    return [
        intro,
        page(1, "Strip a wire", "Remove just enough insulation. Too much leaves bare copper that can touch something.", pic_strip(),
             ["Practise on 5 scrap ends of the 22 AWG wire: 7 mm, 2 mm and 4 mm.",
              "Check each end: no cut strands, no nicked copper."], h="3.7in",
             learn=("AWG", "is the wire size. Bigger number = thinner wire. 22 AWG is the thinner one, for signals, sensors and the power wiring inside the box. 20 AWG is a little thicker, for the pump and speaker.")),
        page(2, "Tin a wire end", "Tinned ends don't fray under a screw and solder to a cup in a second.", pic_tin(),
             ["Iron on, about 330 °C. Wipe the tip on the sponge, then melt a little solder on the tip: it should look shiny.",
              "Tin 5 of your practice ends. Each one silver, not a blob."],
             learn=("Flux", "cleans the metal as it heats so solder flows instead of balling up. The flux pen is the easy way: one stroke on the wire or pad just before you heat it."),
             h="4.0in"),
        page(3, "Solder a part leg", "The joint you'll make most often.", pic_joint(),
             ["Push a resistor through a spare perfboard. Bend the legs out a little so it can't fall out.",
              "Flip the board. Solder both legs.",
              "Compare with the pictures: a shiny cone on each leg?",
              "Clip the legs just above the solder. Hold the leg end so it doesn't fly. Safety glasses on."], h="4.4in"),
        page(4, "Bare-wire runs and bridges", "On these boards the copper paths are wires you lay yourself.", pic_runs(),
             ["Bare wire: resistor-leg offcuts, or solid wire with all the insulation stripped.",
              "Lay one 8-hole run. Solder every hole.",
              "Beep the two ends (page 6). It must beep."], h="4.0in"),
        page(5, "Heat shrink", "Covers every joint that isn't on a board.", pic_shrink(),
             ["Pick a size that slides over the joint easily but not over the insulation loosely.",
              "Cut about 15 mm. Slide it on before soldering, well away from the heat.",
              "After the joint has cooled, slide it over and shrink it. It should grip tight."], h="4.0in"),
        page(6, "Use the meter", "Beep tests before power, volts after.", pic_meter(),
             ["Black lead in COM, red lead in the V socket. (The A socket is only for current: never use it here.)",
              "Beep setting: touch the tips together, hear the beep.",
              "DC volts: measure a AA battery. About 1.5 V. Swap the probes: −1.5 V."], h="4.2in"),
        page(7, "Crimp a contact", "Dupont plugs go on the S3 and screen, JST-XH on some signal wires.", pic_crimp(),
             ["Strip 2 to 2.5 mm. Don't tin crimp ends: the crimp holds bare strands best.",
              "Put the contact in the jaw slot that matches its size, wire in from behind.",
              "Squeeze fully. Tug test.",
              "Make 5 practice crimps. Push each into a housing until it clicks. Pull gently: it stays."], h="4.4in"),
        page(8, "Practice board", "Twenty minutes on a spare board saves the real ones.", pic_practice(),
             ["Solder 4 resistors (8 legs). Every joint a shiny cone.",
              "One bare-wire run along a row. Beep end to end.",
              "Make a bridge between two holes on purpose. Remove it. Beep: no beep.",
              "Done? You're ready for tutorial 1, the main board."], h="3.3in"),
    ]
