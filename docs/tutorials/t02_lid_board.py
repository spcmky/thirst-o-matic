"""02 Lid board: the 4x6 cm perfboard with the status LED, R6 and T7."""
from build_boards import lid_board_layout
from kit import BLK, GREY, RED, Step, callout, cover, free, lines, new_svg, one_side, page, resistor, ticks, two_sides

NAME, TITLE = "02-lid-board", "Thirst-O-Matic tutorial 2: lid board"

B, LABELS = lid_board_layout()
WHAT = {0: "T7 GND across, down and over to the LED − leg", 1: "T7 LED pin down to R6", 2: "R6 to the LED + leg"}


def hole(c, r):
    return f"{chr(65 + r)}{c + 1}"


def leads(name):
    for _, kw in B.parts:
        if kw.get("label", "").split()[0] == name:
            return [hole(c, r) for c, r, _ in kw["leads"]]


def pic_led():
    s = new_svg(790, 300)
    # LED from the side, standing above the board
    by = 230
    s.rect(60, by, 300, 14, fill="#f1e6c8", stroke="#a88b4a", sw=2)
    s.rect(165, by - 32, 50, 6, fill="#16a34a")
    s.add(f"<path d='M168,{by - 32} L168,{by - 95} A22,22 0 0 1 212,{by - 95} L212,{by - 32} Z' fill='#86efac' stroke='#15803d' stroke-width='2'/>")
    s.line([(180, by - 26), (180, by + 30)], "#94a3b8", w=3)
    s.line([(200, by - 26), (200, by + 30)], "#94a3b8", w=3)
    s.rect(140, by - 26, 100, 26, fill="none", stroke=RED, sw=2, rx=3)
    callout(s, (240, by - 13), (262, by - 50), ["about 3 mm gap", "(folded card under the rim)"], RED, 13)
    callout(s, (212, by - 40), (262, by - 120), ["flat edge on the rim", "= − leg"], BLK, 13)
    s.text(60, by + 40, "Legs from the parts side, soldered on the copper side", 12, weight="700", color=GREY)
    lines(s, 500, 50, ["*Which leg is which", "Long leg = + (anode)", "Short leg, by the flat", "edge of the rim = −", "",
                       "*Why the gap", "The board hangs 8 mm under the", "lid. 3 mm of leg lifts the dome", "into the lid's LED hole.",
                       "Tutorial 7 checks the height."], 13)
    return s.markup()


def pic_terminal():
    s = new_svg(790, 160)
    resistor(s, 140, 60, "220", "R6: 220 Ω", L=80)
    s.text(140, 110, "red  red  brown  gold", 13, "middle", "700", GREY)
    s.rect(430, 30, 46, 70, fill="#22c55e", stroke="#14532d", sw=1.5, rx=3)
    for y in (48, 82):
        s.circle(453, y, 9, fill="#f1f5f9", stroke="#1e293b")
    s.text(500, 52, "T7: green 2-pin 2.54 mm terminal", 13, weight="800")
    s.text(500, 72, "wire openings face the left edge", 13, weight="700", color=GREY)
    return s.markup()


def sections():
    full = Step(B, LABELS, ["T7", "LED1", "R6"], runs_done=range(3))
    return [
        cover("Lid board: what you are building", "A small board under the lid that holds the status LED. The S3 turns it on through T7.",
              two_sides(full),
              [("1", "4×6 cm perfboard, 20 × 14 holes"), ("1", "LED1: 5 mm LED"), ("1", "R6: 220 Ω resistor (red, red, brown)"),
               ("1", "T7: green 2-pin 2.54 mm screw terminal"), ("", "Bare wire, a scrap of card, iron, solder, flux, cutters, marker, meter")],
              ["Hole names are read from the parts side.", "LED1 has a + and a − leg.",
               "Trim the copper side to under 3 mm.", "No power until tutorial 9."], h="3.6in",
              before="tutorial 1, the main board."),
        page(1, "Mark the board", "Same as the main board: names on the edges first.", one_side(Step(B, LABELS), False, w=560),
             ["Long edge at the top: <b>20 holes across, 14 down</b>. Count them.",
              "Write <b>1 to 20</b> along the top and <b>A to N</b> down the left of the parts side.",
              "Write <b>PARTS</b> on this side and <b>COPPER</b> on the other."], h="4.6in"),
        page(2, "T7 and R6", "The terminal brings the LED signal in. R6 limits the LED current.",
             [(pic_terminal(), "1.5in"), (two_sides(Step(B, LABELS, parts_new=["T7", "R6"])), "3.4in")],
             [f"T7 in <b>{leads('T7')[0]}</b> (GND) and <b>{leads('T7')[1]}</b> (LED), wire openings facing the <b>left</b> edge. Solder one pin, check it's flat, solder the other.",
              f"R6 lying flat in <b>{leads('R6')[0]}</b> and <b>{leads('R6')[1]}</b>, either way round. Solder, clip."]),
        page(3, "LED1", "The status light. It stands a little off the board so it reaches the lid hole.",
             [(pic_led(), "2.9in"), (two_sides(Step(B, LABELS, ["T7", "R6"], ["LED1"])), "3.2in")],
             [f"Long leg (+) into <b>{leads('LED1')[0]}</b>, short leg (−) into <b>{leads('LED1')[1]}</b>.",
              "Fold a strip of card to about 3 mm thick. Slip it between the LED rim and the board.",
              "Solder one leg. Check the LED stands straight up. Solder the other. Pull out the card, clip the legs."]),
        page(4, "Copper runs", "Three short runs join it all up.", one_side(Step(B, LABELS, ["T7", "R6", "LED1"], runs_new=range(3)), True, w=600),
             ["One piece of bare wire per run, soldered at every hole it crosses.",
              "Clip everything on the copper side to under 3 mm."],
             extra=ticks([(f"<b>{' → '.join(hole(*p) for p in pts)}</b>", WHAT[i]) for i, (_, pts) in enumerate(B.traces)], cls="small"),
             h="4.6in"),
        free(5, "Beep and light test", "Check the wiring, then light the LED with the meter.",
             f"<div class='off'>No power on the board</div>"
             + ticks([("T7 GND screw", f"LED − leg ({leads('LED1')[1]})", "<b>Beep</b>"),
                      ("T7 LED screw", f"R6 leg in {leads('R6')[0]}", "<b>Beep</b>"),
                      (f"R6 leg in {leads('R6')[1]}", f"LED + leg ({leads('LED1')[0]})", "<b>Beep</b>"),
                      ("T7 GND screw", "T7 LED screw", "<b>No beep</b>")], head=["Probe 1", "Probe 2", "Expect"])
             + "<h2>Light test</h2><ul class='todo'>"
             + "".join(f"<li><span class='box'></span> {t}</li>" for t in [
                 "Meter on the <b>diode</b> setting (the arrow-and-bar symbol). Many meters share it with the beep setting.",
                 "Red probe on <b>LED1 + leg</b>, black probe on the <b>T7 GND screw</b>. The LED should glow faintly.",
                 "No glow? Swap the probes. If it glows only that way round, the LED is in backwards: fix it now.",
                 "Write <b>LID</b> on the parts side. Done. It's mounted in tutorial 7."]) + "</ul>"
             + "<p class='tip'>The faint glow through R6 is normal and may be hard to see in a bright room: cup a hand around it. Some meters can't light a blue or white LED at all. No glow either way round? Check the flat edge is on the − hole and trust the beep tests.</p>"),
    ]
