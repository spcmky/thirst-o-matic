"""08 Speaker box: socket and leads, baffle, driver and grille, then the speaker cable between the two boxes."""
from kit import (BLK, GREY, GRN, RED, ROOT, arrow, block, callout, cover, gx12_back, heatshrink, lines, meter, new_svg, page,
                 picture, probe, wire)

NAME, TITLE = "08-speaker-box", "Thirst-O-Matic tutorial 8: speaker box"
PREV = ROOT / "enclosure/previews"


def pic_tabs():
    s = new_svg(790, 330)
    p = gx12_back(s, 130, 150, ["+", "−"], r=60, title="Socket, back")
    wire(s, [p[1], (p[1][0], 260), (380, 260), (380, 110), (470, 110)], RED, 6)
    wire(s, [p[2], (p[2][0], 240), (360, 240), (360, 200), (470, 200)], BLK, 6)
    for y, w, lab in ((110, 34, "4.8 mm (wide) receptacle"), (200, 22, "2.8 mm (narrow) receptacle")):
        s.rect(470, y - 14, 40, 28, fill="#ef4444" if y == 110 else "#3b82f6", rx=6)
        s.rect(510, y - w / 4, 50, w / 2, fill="#cbd5e1", stroke="#64748b")
        s.text(575, y + 5, lab, 13, "start", "800")
    s.rect(470, 260, 280, 50, fill="#f8fafc", stroke="#cbd5e1", rx=6)
    lines(s, 480, 280, ["Driver: the wide tab is +, the narrow tab is −.", "Wide receptacle only fits the wide tab."], 12.5)
    return s.markup()


def pic_cable():
    s = new_svg(790, 300)
    for x, t in ((40, "Plug A: into J4 on the controller"), (560, "Plug B: into the speaker box")):
        s.rect(x, 90, 190, 60, fill="#94a3b8", stroke="#334155", sw=2, rx=10)
        s.text(x + 95, 125, "GX12 2-pin plug", 13, "middle", "800")
        s.text(x + 95, 75, t, 12.5, "middle", "800")
    wire(s, [(230, 110), (560, 110)], RED, 6)
    wire(s, [(230, 130), (560, 130)], BLK, 6)
    s.text(395, 100, "pin 1 ←→ pin 1 (red)", 13, "middle", "800", RED)
    s.text(395, 155, "pin 2 ←→ pin 2 (black)", 13, "middle", "800")
    lines(s, 40, 200, ["*Before soldering each plug:", "unscrew its back shell and strain-relief nut and slide them onto the cable,",
                       "open end facing the cups. You can't add them after."], 13)
    return s.markup()


def pic_test():
    s = new_svg(790, 260)
    s.rect(40, 70, 190, 60, fill="#94a3b8", stroke="#334155", sw=2, rx=10)
    s.text(135, 105, "free end of the cable", 12.5, "middle", "800")
    r, k = meter(s, 560, 30, "6.4", "Ω")
    probe(s, [r, (r[0], 230), (250, 230), (250, 95), (232, 95)], RED)
    probe(s, [k, (k[0], 250), (210, 250), (210, 130)], BLK)
    lines(s, 280, 60, ["Cable plugged into the speaker box,", "meter on Ω across the free plug's", "pins 1 and 2: about 6 to 8 Ω.", "",
                       "0 Ω: a short. OL: an open joint."], 13)
    return s.markup()


def sections():
    return [
        cover("Speaker box: what you are building",
              "A sealed box for the 4\" speaker, joined to the controller by one 2-pin cable.",
              picture(PREV / "speaker.png", 790, 380),
              [("1", "Printed speaker box, baffle and grille, inserts already in (tutorial 4)"), ("1", "Dayton DMA105-8 speaker"),
               ("1", "GX12 2-pin panel socket (the second 2-pin pair)"), ("2", "GX12 2-pin cable plugs"),
               ("1 + 1", "Insulated female quick-disconnects: one 4.8 mm, one 2.8 mm"),
               ("", "20 AWG 2-core cable, long enough to reach from the controller to where the speaker sits"),
               ("8", "M3 × 8 screws (baffle to box)"), ("4", "M3 × 16 screws (grille and speaker to baffle)"),
               ("47 cm", "3 mm round closed-cell foam (sponge) cord"), ("", "Polyester pillow stuffing (polyfill), tape"),
               ("", "Heat shrink, solder, flux, your spade crimper, meter")],
              ["Don't touch or press the speaker cone.", "The speaker's + is the <b>wide</b> tab.",
               "Snug, not tight: every screw goes into an insert in plastic."], h="3.6in",
              before="tutorial 4 (inserts in the speaker box and baffle)."),
        page(1, "Socket leads and tabs", "Two 10 cm leads from the socket to the speaker's tabs.", pic_tabs(),
             ["Two 10 cm leads, red and black 20 AWG. Solder red to socket <b>pin 1</b>, black to <b>pin 2</b>, like J4 (tutorial 3, page 2). Shrink.",
              "Strip 5 mm at the other ends. Crimp the <b>4.8 mm</b> receptacle on the red lead, the <b>2.8 mm</b> on the black.",
              "Tug test both. A loose spade buzzes."], h="3.4in",
             learn=("Insulated spades", "go in your spade crimper, not the Dupont one. Use the jaw that matches the spade's coloured sleeve, seam of the barrel facing the flat side of the jaw.")),
        page(2, "Socket into the box", "The socket goes in the back wall, nut inside.", picture(PREV / "speaker.png", 790, 420),
             ["Leads in through the back-wall hole from outside, then the socket. Line up its flat with the hole's flat.",
              "Nut on from inside: finger-tight plus a quarter turn."], h="4.4in"),
        page(3, "Baffle, speaker, grille", "Seal, baffle, stuffing, then the speaker from the front.", picture(PREV / "speaker.png", 790, 420),
             ["Lay the <b>foam cord</b> in the bottom of the groove in the box rim, all the way round. Cut it so the ends just touch. Nothing else in the groove.",
              "Baffle onto the box, tongue into the groove. Start all 8 <b>M3 × 8</b> by hand, then tighten in a cross pattern, a little at a time, until the faces close with no gap.",
              "Tape the two leads to the wall, or wrap them in foam. Leave the ends free to reach the speaker.",
              "Through the big hole, fill the box loosely with <b>polyfill</b>: pulled apart, not packed. Leave room for the back of the speaker.",
              "Reach through the big hole, push the red lead's wide receptacle onto the speaker's <b>wide (+)</b> tab and the black one onto the <b>narrow (−)</b> tab.",
              "Before you close it: no stuffing will touch the back of the cone, so it can move freely.",
              "Speaker into the 98.5 mm hole, foam gasket down against the baffle. Turn it so its 4 holes line up with the baffle's 4 inserts.",
              "Grille on top. 4 × <b>M3 × 16</b> through grille and speaker frame into the baffle's inserts. Go round in a cross pattern, a little at a time, until snug."], h="4.0in",
             learn=("Cord and stuffing:", "the squeezed cord seals the joint, and the stuffing stops the wires rattling when the speaker plays.")),
        page(4, "Speaker cable", "One cable, a 2-pin plug at each end, wired straight through.", pic_cable(),
             ["Cut the 20 AWG 2-core to length. Slide each plug's shell and nut on first (picture).",
              "Plug A: red to pin 1, black to pin 2. Plug B: <b>the same</b>, red to pin 1, black to pin 2. Go by the tiny number beside each cup.",
              "Solder like the cups in tutorial 3. Shrink, then screw each plug back together."], h="3.0in"),
        page(5, "Test it", "The meter can hear the speaker before the S3 does.", pic_test(),
             ["Plug B into the speaker box. Meter on Ω across plug A's pins: <b>about 6 to 8 Ω</b>.",
              "Touch the probes on and off: the speaker gives a tiny click. That's a good sign.",
              "Leave the cable unplugged from J4 until tutorial 9."], h="2.8in"),
    ]
