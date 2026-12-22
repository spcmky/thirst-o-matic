"""09 Outside cables and first power: plugs on the sensors, pump and leak probe, then power up one thing at a time."""
from kit import (BLK, GREY, GRN, ORG, RED, YEL, block, cover, free, gx12_back, heatshrink, lines, meter, new_svg, page,
                 probe, ticks, wire)
from t10_gx12 import pic_adapter

NAME, TITLE = "09-cables-and-first-power", "Thirst-O-Matic tutorial 9: outside cables and first power"


def pic_plug(name, pins, cols):
    s = new_svg(790, 290)
    p = gx12_back(s, 150, 130, pins, r=62, mirror=True)
    s.text(150, 262, f"{name} plug, cup side", 14, "middle", "800")
    # each wire leaves its cup on the side facing away from the others, so no wire covers a cup or its number
    for (n, (x, y)), (lab, col) in zip(p.items(), zip(pins, cols)):
        way = {1: [(x + 14, y), (420, y)], 2: [(x, y + 14), (x, 218), (420, 218)], 3: [(x, y - 14), (x, 38), (420, 38)]}[n]
        wire(s, way, col, 6)
        s.text(430, way[-1][1] + 5, f"pin {n}: {lab}", 14, "start", "800", col if col != YEL else BLK)
    lines(s, 430, 246, ["Go by the tiny number beside each cup.", "Shell and nut onto the cable first,", "then solder, shrink, reassemble."], 12.5, color=GREY)
    return s.markup()


def pic_order():
    s = new_svg(790, 260)
    steps = [("1", "Nothing plugged in", "check volts"), ("2", "Screen", "Wi-Fi, HA"), ("3", "Sensors", "one at a time"),
             ("4", "Speaker", "test phrase"), ("5", "Pump", "last, in water")]
    for i, (n, t, sub) in enumerate(steps):
        x = 20 + i * 155
        s.rect(x, 60, 135, 110, fill="#f0fdf4" if i < 4 else "#fef2f2", stroke=GRN if i < 4 else RED, sw=2, rx=10)
        s.circle(x + 67, 40, 18, fill=GRN if i < 4 else RED)
        s.text(x + 67, 46, n, 16, "middle", "800", "#ffffff")
        s.text(x + 67, 108, t, 14, "middle", "800")
        s.text(x + 67, 130, sub, 12, "middle", "700", GREY)
    lines(s, 20, 210, ["Add one thing at a time. If something goes wrong, the last thing you added is the suspect."], 13.5, weight="700")
    return s.markup()


def pic_volts():
    s = new_svg(790, 300)
    block(s, 30, 40, 220, 120, "Main board T1", "+ and − screws", fill="#fde68a")
    r, k = meter(s, 560, 40, "5.10")
    probe(s, [r, (r[0], 260), (120, 260), (120, 160)], RED)
    probe(s, [k, (k[0], 280), (200, 280), (200, 160)], BLK)
    lines(s, 290, 60, ["5.05 to 5.15 V at main board T1,", "and at the relay's DC+ to DC−.", "",
                       "HA's '5V rail' reading should", "agree within 0.1 V."], 13)
    return s.markup()


def sections():
    return [
        cover("Outside cables and first power",
              "Plugs on everything that lives outside the box, then the first power-up of the whole thing, one piece at a time.",
              pic_order(),
              [("2", "GX12 3-pin plugs: S1 stand sensor, S2 bucket sensor"), ("1", "GX12 3-pin plug: LK1 leak probe"),
               ("1", "GX12 2-pin plug: pump"), ("", "22 AWG 3-core cable (sensors, leak probe) and 20 AWG 2-core (pump), long enough to reach the tree"),
               ("", "Both CQRobot sensors with their adapter boards, the leak probe, a pump, the speaker box"),
               ("", "Heat shrink, solder, flux, meter, a cup of water, a measuring jug, clear nail polish")],
              ["Slide each plug's shell and nut onto the cable <b>before</b> soldering.",
               "Never run the pump dry: it goes in water before it's plugged in.",
               "Smoke, smell or heat: unplug the brick first, then look."], h="2.7in",
              before="tutorials 3 to 8."),
        page(1, "Sensor cables: S1 and S2", "Each CQRobot sensor, with its adapter board, gets a 3-pin plug that matches J2 and J3.",
             [(pic_adapter(), "2.6in"), (pic_plug("S1 / S2", ["+5V (red)", "GND (black)", "OUT (green)"], [RED, BLK, GRN]), "2.8in")],
             ["Plug the sensor's black cable into its adapter board. Set <b>both switches up</b>.",
              "Cut the end sockets off the adapter's red, black and green lead. Splice on enough 22 AWG 3-core to reach the box: one heat-shrunk joint per wire, staggered so the joints don't sit side by side (tutorial 10, page 6).",
              "Plug: the adapter's <b>red</b> (VCC) to pin 1, <b>black</b> (GND) to pin 2, <b>green</b> (OUT) to pin 3. Your 3-core may use other colours: follow each wire from its splice.",
              "Tape labels: <b>STAND</b> on S1's plug, <b>BUCKET</b> on S2's."]),
        page(2, "Pump cable", "Two wires, a 2-pin plug that matches J1.", pic_plug("Pump", ["+5V_P (red)", "GND (black)"], [RED, BLK]),
             ["Extend the pump's leads with 20 AWG 2-core if needed: red to red, black to black, heat shrink each joint.",
              "Plug: pump <b>red</b> to pin 1, <b>black</b> to pin 2."], h="3.0in"),
        page(3, "Leak probe", "The soil probe gets a 3-pin plug that matches J5, then a waterproof coat.",
             pic_plug("Leak probe", ["VCC", "GND", "AOUT"], [ORG, BLK, YEL]),
             ["Probe's <b>VCC</b> to pin 1, <b>GND</b> to pin 2, <b>AOUT</b> to pin 3, with 22 AWG 3-core.",
              "Paint clear nail polish over the electronics at the top of the probe and the cable joints, everything above the probe's white line. Two coats, let them dry.",
              "Leave the long flat part bare: that's what senses water."], h="3.0in"),
        free(4, "Beep test every cable", "Each front hole of a plug to its wire at the far end.",
             ticks([("S1 plug", "Holes 1, 2, 3 to the adapter's VCC, GND, OUT", "<b>Beep</b> each, and no beep between holes"),
                    ("S2 plug", "Same", "Same"),
                    ("Leak plug", "Holes 1, 2, 3 to VCC, GND, AOUT on the probe", "<b>Beep</b> each"),
                    ("Pump plug", "Hole 1 to hole 2, meter on Ω", "A few Ω or more, or OL, is fine: the pump has electronics inside. <b>Under 1 Ω</b> is a short")],
                   head=["Cable", "Probes", "Expect"])
             + "<p class='tip'>Plug holes are small: push a male Dupont pin into the hole and touch the probe to that.</p>"),
        page(5, "Power, nothing plugged in", "The S3 and screen run for the first time.", pic_volts(),
             ["Nothing in J1–J5. Brick into J0.",
              "Meter: <b>5.05 to 5.15 V</b> at main board T1 and at relay DC+ to DC−.",
              "The screen shows the splash, then the main page. The S3 joins Wi-Fi and Home Assistant.",
              "In HA, the 5V rail sensor reads within 0.1 V of your meter."],
             warn="Smoke, smell or a hot part: unplug the brick first.", h="3.1in"),
        page(6, "Sensors, one at a time", "Plug each one in with the power on is fine: they're 5 V and 3.3 V signals.", None,
             ["<b>S1 into J2.</b> Hold a wet hand flat on the sensor's face: HA's stand sensor shows <b>Wet</b>. Take it away: <b>Dry</b>.",
              "<b>S2 into J3.</b> Same test: HA's bucket sensor shows water, then empty.",
              "<b>Leak probe into J5.</b> Note HA's <b>Leak sensor</b> voltage dry: ______ V. Tip in a cup of water: ______ V. Dry should be above 2.0 V and wet below 1.6 V.",
              "Readings odd? Unplug that one sensor and check its cable before going on."],
             extra="<p class='tip'>Write the leak readings down. The thresholds between them are set in the firmware (<b>leak_dry_v</b> and <b>leak_wet_v</b>, see the README's Firmware settings) when you next flash it.</p>"),
        page(7, "Speaker, then pump", "The pump goes last, and only into water.", None,
             ["<b>Speaker cable into J4.</b> Make it speak from HA (any of the tree's voice lines). Clear sound, no buzz.",
              "<b>Pump in a bucket of water first.</b> Then pump plug into J1.",
              "Tube outlet over a measuring jug. On the screen: <b>Settings › Calibrate pump</b>, run it 2 or 3 times, set the mL, <b>Save</b>.",
              "The relay clicks on each run and the pump runs only then.",
              "Unplug the brick. Every part has now worked once, in the box. Next: the README's tree setup (siphon breaks, strapping the tube) and reflashing with the bucket sensor and leak thresholds set."],
             warn="Never run the pump dry"),
    ]
