"""01 Main board: the 5x7 cm perfboard with T1-T6, the two sensor dividers and C3."""
from build_boards import main_board_layout
from kit import (BLK, GREY, GRN, RED, BOX, Step, callout, cover, free, lines, meter, new_svg, one_side, page, probe,
                 resistor, ticks, two_sides)

NAME, TITLE = "01-main-board", "Thirst-O-Matic tutorial 1: main board"

B, LABELS = main_board_layout()
TERMS = ["T1", "T2", "T3", "T4", "T5", "T6"]
RES = ["R1", "R2", "R3", "R4"]
PLUS, GND, SIG = range(0, 6), range(6, 16), range(16, 22)
WHAT = {0: "row A, the +5V rail along the top", 1: "drop to T1 +", 2: "drop to T2 +", 3: "drop to T3 +",
        4: "down column 2 to T5 +5V, past C3 +", 5: "down column 24 to T6 +5V",
        6: "row E, GND under the power terminals", 7: "drop to T1 GND", 8: "drop to T2 GND", 9: "drop to T3 GND",
        10: "to C3 −", 11: "column 12, the GND spine", 12: "row R, GND along the bottom", 13: "T5 GND down to row R",
        14: "R4 bottom leg and T6 GND to row R", 15: "R2 bottom leg to the spine",
        16: "T5 OUT up to R1", 17: "R1/R2 joint across and up to T4 left", 18: "R1/R2 joint to R2 top leg",
        19: "T6 OUT up to R3", 20: "R3/R4 joint", 21: "R3/R4 joint up to T4 right"}


def hole(c, r):
    return f"{chr(65 + r)}{c + 1}"


def runs(idx):
    rows = []
    for i in idx:
        net, pts = B.traces[i]
        rows.append((f"<b>{' → '.join(hole(*p) for p in pts)}</b>", WHAT[i]))
    return ticks(rows, cls="small")


def leads(name):
    for _, kw in B.parts:
        if kw.get("label", "").split()[0] == name:
            return [hole(c, r) for c, r, _ in kw["leads"]]


def pic_cap():
    s = new_svg(790, 250)
    s.rect(80, 40, 70, 120, fill="#1e293b", rx=10)
    s.rect(130, 40, 20, 120, fill="#cbd5e1")
    for i in range(4):
        s.text(140, 70 + i * 24, "−", 18, "middle", "800")
    s.line([(100, 160), (100, 235)], "#94a3b8", w=4)
    s.line([(135, 160), (135, 210)], "#94a3b8", w=4)
    callout(s, (100, 225), (230, 225), ["Long leg = +  →  hole " + leads("C3")[0]], RED, 14)
    callout(s, (140, 100), (230, 100), ["Stripe with − signs = −  →  hole " + leads("C3")[1]], BLK, 14)
    lines(s, 230, 150, ["Legs already cut the same length? Go by the stripe."], 13, color=GREY)
    s.rect(560, 40, 200, 180, fill="#fef2f2", stroke=RED, sw=2, rx=8)
    lines(s, 575, 70, ["*Backwards C3", "can get hot, bulge", "or burst when power", "goes on. Check the", "stripe twice."], 14, color=RED)
    return s.markup()


def pic_bands():
    s = new_svg(790, 200)
    for i, (v, name, bands) in enumerate((("4.7k", "R1 and R3: 4.7k", "yellow  violet  red  gold"),
                                          ("10k", "R2 and R4: 10k", "brown  black  orange  gold"))):
        x = 60 + i * 380
        resistor(s, x + 90, 60, v, L=80)
        s.text(x + 90, 120, name, 15, "middle", "800")
        s.text(x + 90, 142, bands, 13, "middle", "700", GREY)
    lines(s, 60, 180, ["Not sure of the bands? Meter on Ω: 4.7k reads 4.5 to 4.9 kΩ, 10k reads 9.5 to 10.5 kΩ."], 13)
    return s.markup()


def pic_beep():
    s = new_svg(790, 330)
    st = Step(B, LABELS, TERMS + RES + ["C3"], runs_done=range(22), P=12)
    s.add(one_side(st, False, w=430).replace("<svg ", "<svg x='0' y='0' width='430' height='330' ", 1))
    r, k = meter(s, 560, 40, "0.00", "beep")
    lines(s, 470, 260, ["*Brick unplugged and no wires on", "*any screw while you test."], 13, color=RED)
    return s.markup()


def sections():
    full = Step(B, LABELS, TERMS + RES + ["C3"], runs_done=range(22))
    tlist = [("4", "2-pin blue 5.08 mm screw terminals: T1, T2, T3, T4 (that's 4)"), ("2", "3-pin blue 5.08 mm screw terminals: T5, T6"),
             ("2", "4.7k resistors (yellow, violet, red): R1, R3"), ("2", "10k resistors (brown, black, orange): R2, R4"),
             ("1", "C3: 470 µF 25 V capacitor"), ("1", "5×7 cm perfboard, 24 × 18 holes"),
             ("", "Bare wire: resistor-leg offcuts, or solid wire stripped bare"),
             ("", "Iron, solder, flux pen, flush cutters, fine marker, multimeter")]
    return [
        cover("Main board: what you are building",
              "The 5×7 cm board that shares out the logic 5 V and turns the two 5 V sensor signals into 3.4 V the S3 can read.",
              two_sides(full), tlist,
              ["Read hole names from the <b>parts side</b> only. The copper side is a mirror image.",
               "Parts go in from the parts side, solder goes on the copper side.",
               "<b>C3 has a + and a − leg.</b> Check the stripe before you solder.",
               "Trim every leg and wire end on the copper side to <b>under 3 mm</b>: that's all the room under the board in the box.",
               "No power touches this board until tutorial 9."],
              h="3.7in", note="Finished board. Left: parts side. Right: the same board turned over. Coloured lines are bare wires you lay on the copper side.",
              before="tutorial 0 (skills) and the practice board."),
        page(1, "Mark the board", "Write the hole names on the edges once, and every later step is easy.",
             one_side(Step(B, LABELS), False, w=560),
             ["Pick one side to be the <b>parts side</b>. Either side works: these boards have copper on both.",
              "Turn it so the long edge is at the top: <b>24 holes across, 18 down</b>. Count them to be sure.",
              "Fine marker: write <b>1 to 24</b> along the top edge (every 4th number is enough: 1, 4, 8, 12, 16, 20, 24) and <b>A to R</b> down the left.",
              "Write <b>PARTS</b> in a corner of this side, and <b>COPPER</b> on the other side."],
             h="4.6in", learn=("Hole names", "are row letter + column number, like a map: <b>C2</b> is row C, column 2. On the copper side column 1 is on the right, because the board is turned over.")),
        page(2, "Six blue terminals", "They go first because they set where everything else goes.",
             two_sides(Step(B, LABELS, parts_new=TERMS)),
             ["<b>Test-fit one terminal first.</b> Its pins should drop into the holes. Too tight? Stop and ask: don't force or drill.",
              f"T1 {leads('T1')[0]} {leads('T1')[1]}, T2 {leads('T2')[0]} {leads('T2')[1]}, T3 {leads('T3')[0]} {leads('T3')[1]}, T4 {leads('T4')[0]} {leads('T4')[1]}: wire openings face the <b>top</b> edge. Two-pin blocks can slide together side by side.",
              f"T5 {' '.join(leads('T5'))} and T6 {' '.join(leads('T6'))}: wire openings face the <b>bottom</b> edge.",
              "Hold each terminal flat with tape or a finger. Solder <b>one</b> pin, check it sits flat, then solder the other pins.",
              "Clip the pins to under 3 mm."], h="3.5in",
             learn=("Why a pin first?", "With one pin soldered you can still reheat it and push the part flat. With all pins soldered you can't.")),
        page(3, "Four resistors", "Two dividers: each turns a 5 V sensor signal into about 3.4 V.",
             [(pic_bands(), "1.9in"), (two_sides(Step(B, LABELS, TERMS, RES)), "3.3in")],
             [f"R1 (4.7k) lying flat: {leads('R1')[0]} and {leads('R1')[1]}. Its body crosses over column 12. That's fine: only the legs connect.",
              f"R2 (10k) standing in a column: {leads('R2')[0]} and {leads('R2')[1]}.",
              f"R4 (10k): {leads('R4')[0]} and {leads('R4')[1]}. R3 (4.7k): {leads('R3')[0]} and {leads('R3')[1]}.",
              "Resistors work either way round. Bend the legs out on the copper side so they stay put, solder, clip."]),
        page(4, "C3, the 470 µF capacitor", "A small tank of power for the logic side. This one has a + and a −.",
             [(pic_cap(), "2.4in"), (two_sides(Step(B, LABELS, TERMS + RES, ["C3"])), "3.3in")],
             [f"Long leg (+) into <b>{leads('C3')[0]}</b>, striped side (−) into <b>{leads('C3')[1]}</b>.",
              "Push it down flat against the board.",
              "<b>Look at the stripe again.</b> Then solder and clip."]),
        page(5, "+5V runs", "Red lines: bare wire on the copper side joining every +5V hole.",
             one_side(Step(B, LABELS, TERMS + RES + ["C3"], runs_new=PLUS), True),
             ["Turn the board over. Lay each run as one piece of bare wire, flat on the copper side.",
              "Solder at <b>every hole</b> the run crosses, not just the ends.",
              "Long run first: row A. Then the three short drops, then the two long columns."],
             extra=runs(PLUS), h="4.3in"),
        page(6, "GND runs", "Grey lines: every ground hole joined together.",
             one_side(Step(B, LABELS, TERMS + RES + ["C3"], runs_done=PLUS, runs_new=GND), True),
             ["Row E first, then the three drops, then column 12 and row R. Short ones last.",
              "Where a run ends on a resistor leg or terminal pin, solder the wire and the pin together."],
             extra=runs(GND), h="4.1in"),
        page(7, "Signal runs", "The sensor signals, from T5 and T6 through the resistors to T4.",
             one_side(Step(B, LABELS, TERMS + RES + ["C3"], runs_done=list(PLUS) + list(GND), runs_new=SIG), True),
             ["These sit close to GND and +5V holes. Keep each one straight and solder neatly: no bridges.",
              "Clip everything on the copper side to under 3 mm."],
             extra=runs(SIG), h="4.5in"),
        free(8, "Beep tests", "Find mistakes now, while nothing is connected. Meter on the beep setting.",
             f"<div class='off'>No power and no wires on this board while you test</div><div class='pic' style='height:3.6in'>{pic_beep()}</div>"
             + ticks([("T1 + screw", "T2 +, T3 +, T5 +5V, T6 +5V", "<b>Beep</b> on each"),
                      ("T1 GND screw", "T2, T3, T5 and T6 GND screws", "<b>Beep</b> on each"),
                      ("Any +5V screw", "Any GND screw", "<b>No steady beep.</b> A short chirp is C3 charging: fine"),
                      ("T5 OUT screw", f"R1 leg in {leads('R1')[0]}", "<b>Beep</b>"),
                      ("T6 OUT screw", f"R3 leg in {leads('R3')[1]}", "<b>Beep</b>"),
                      ("T4 left screw", f"R2 top leg {leads('R2')[0]}", "<b>Beep</b>"),
                      ("T4 right screw", f"R4 top leg {leads('R4')[0]}", "<b>Beep</b>"),
                      ("T4 left screw", "T4 right screw", "<b>No beep</b>"),
                      ("T5 OUT, T6 OUT", "any +5V or GND screw", "<b>No beep</b>")],
                     head=["Probe 1", "Probe 2", "Expect"])
             + "<p class='tip'>Wrong result? Look at the copper side under a bright light for a bridge or a hole that wasn't soldered. Fix it, then test again from the top.</p>"),
        page(9, "Last look", "A minute now saves a fault hunt later.", one_side(full, True, w=560),
             ["Bright light, copper side: every joint shiny, no solder joining two runs that shouldn't touch. Look hard between T5's and T6's pins.",
              "Nothing on the copper side sticks up more than 3 mm.",
              "Write <b>MAIN</b> on the parts side, and an arrow pointing to the T1–T4 edge.",
              "Done. It gets mounted in tutorial 4. Next: tutorial 2, the lid board."], h="4.8in"),
    ]
