#!/usr/bin/env python3
"""Assembly guide: box-layout.svg (top-down map) + assembly.html, rendered to assembly.png.

Run from the enclosure project so Params (the single source of sizes) can be imported:
    cd enclosure && uv run python ../docs/assembly/build_assembly.py
"""
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "enclosure"))
from enclosure import Params  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

C = {"12v": "#b91c1c", "5v": "#ef4444", "5vp": "#f97316", "gnd": "#334155", "sig": "#2563eb",
     "i2s": "#db2777", "spk": "#7c3aed", "lid": "#0d9488"}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# --------------------------------------------------------------------------- box layout map

def box_layout(p: Params) -> str:
    S = 4.2                              # px per mm
    L, W = p.inner_l, p.inner_w
    ox, oy = 70, 60
    w_px, h_px = max(ox * 2 + L * S, ox + 7 * 140 + 40), oy + W * S + 170

    def X(x):
        return ox + x * S

    def Y(y):                            # connector wall (y = 0) at the bottom
        return oy + (W - y) * S

    el = []
    a = el.append
    a(f"<rect x='{X(-p.wall)}' y='{Y(W + p.wall)}' width='{(L + 2 * p.wall) * S}' height='{(W + 2 * p.wall) * S}' "
      f"rx='{p.corner_r * S}' fill='#4ade80' stroke='#166534' stroke-width='2'/>")
    a(f"<rect x='{X(0)}' y='{Y(W)}' width='{L * S}' height='{W * S}' rx='{(p.corner_r - p.wall) * S}' fill='#ecfdf5' "
      f"stroke='#166534' stroke-width='1.5'/>")

    def board(x, y, l, w, title, sub, fill, holes=None):
        a(f"<rect x='{X(x)}' y='{Y(y + w)}' width='{l * S}' height='{w * S}' rx='4' fill='{fill}' "
          f"stroke='#0f172a' stroke-width='1.5' opacity='0.92'/>")
        a(f"<text x='{X(x + l / 2)}' y='{Y(y + w / 2) - 4}' text-anchor='middle' font-size='15' font-weight='800' "
          f"fill='#0f172a'>{esc(title)}</text>")
        a(f"<text x='{X(x + l / 2)}' y='{Y(y + w / 2) + 14}' text-anchor='middle' font-size='11.5' "
          f"fill='#334155'>{esc(sub)}</text>")
        for hx, hy in holes or []:
            a(f"<circle cx='{X(hx)}' cy='{Y(hy)}' r='5' fill='#fbbf24' stroke='#92400e' stroke-width='1.5'/>")

    def holes(b):
        (l, w), i, (x, y) = b
        return [(x + dx, y + dy) for dx in (i, l - i) for dy in (i, w - i)]

    (l, w), _, (x, y) = p.esp_board
    board(x, y, l, w, "U1  ESP32-S3", "on its terminal breakout · 4× M3×6", "#bfdbfe", holes(p.esp_board))
    (l, w), _, (x, y) = p.aux_board
    board(x, y, l, w, "MAIN BOARD", "5×7 perfboard · 4× M2×6", "#fde68a")
    (l, w), _, (x, y) = p.relay
    board(x, y, l, w, "K1  relay", "jumper on H · 4× M2×6", "#e9d5ff")
    (l, w), _, (x, y) = p.buck_board
    a(f"<rect x='{X(x)}' y='{Y(y + w)}' width='{l * S}' height='{w * S}' rx='4' fill='#fde68a' "
      f"stroke='#0f172a' stroke-width='1.5' opacity='0.92'/>")
    a(f"<text x='{X(x + l / 2)}' y='{Y(y) - 22}' text-anchor='middle' font-size='11.5' font-weight='700' "
      f"fill='#334155'>4×6 carrier · 4× M2×6</text>")
    bl, bw = p.buck_size
    for label, (mx, my) in p.bucks():
        name = {"U2 PUMP": ("U2", "5V_P"), "U3 LOGIC": ("U3", "5V")}[label]
        board(mx, my, bl, bw, name[0], name[1], "#fecaca" if "U2" in label else "#fee2e2")
    for b in (p.aux_board, p.relay, p.buck_board):
        for hx, hy in holes(b):
            a(f"<circle cx='{X(hx)}' cy='{Y(hy)}' r='4' fill='#e2e8f0' stroke='#334155' stroke-width='1.5'/>")
    # U4 amp: own 2 holes on the terminal (+X) edge, rest post under the header edge
    (u4l, u4w), _, (u4x, u4y) = p.amp_board
    board(u4x, u4y, u4l, u4w, "U4", "amp", "#fee2e2")
    for hx, hy in p.amp_holes():
        a(f"<circle cx='{X(hx - p.wall)}' cy='{Y(hy - p.wall)}' r='4' fill='#e2e8f0' stroke='#334155' stroke-width='1.5'/>")
    rx, ry = p.amp_rest()
    a(f"<circle cx='{X(rx - p.wall)}' cy='{Y(ry - p.wall)}' r='{p.amp_rest_d / 2 * S}' fill='#cbd5e1' stroke='#475569'/>")
    # perfboard terminal hints (board's row A faces away from the connector wall)
    (bl, bw), _, (bx, by) = p.aux_board
    a(f"<text x='{X(bx + 4)}' y='{Y(by + bw) + 16}' font-size='11' font-weight='700' fill='#92400e'>"
      f"▲ T1–T4: power + GPIO</text>")
    a(f"<text x='{X(bx + 4)}' y='{Y(by) - 8}' font-size='11' font-weight='700' fill='#92400e'>"
      f"▼ T5 STAND · T6 BUCKET</text>")

    # connectors on the bottom wall
    names = {"PUMP": "J1 PUMP", "LEAK": "J5 LEAK", "BUCKET": "J3 BUCKET", "STAND": "J2 STAND", "SPKR": "J4 SPKR",
             "12V": "J0 12V"}
    conn_inner = [x - p.wall for x in p.connector_x()]
    cpos = {}
    for (label, hole), cx in zip(p.connectors, conn_inner):
        d = getattr(p, hole)[0]
        cpos[label] = cx
        a(f"<circle cx='{X(cx)}' cy='{Y(-p.wall / 2)}' r='{d / 2 * S}' fill='#1e293b' stroke='#0f172a'/>")
        a(f"<circle cx='{X(cx)}' cy='{Y(-p.wall / 2)}' r='{d / 2 * S - 7}' fill='#64748b'/>")
        a(f"<text x='{X(cx)}' y='{Y(-p.wall) + 52}' text-anchor='middle' font-size='14' font-weight='800' "
          f"fill='#0f172a'>{names[label]}</text>")
        hw = {"PUMP": "GX12 2-pin", "LEAK": "GX12 3-pin", "BUCKET": "GX12 3-pin", "STAND": "GX12 3-pin", "SPKR": "GX12 2-pin",
              "12V": "5.5×2.1 jack"}[label]
        a(f"<text x='{X(cx)}' y='{Y(-p.wall) + 68}' text-anchor='middle' font-size='11.5' fill='#475569'>{hw}</text>")

    # lid bosses
    for bx_, by_ in p.boss_xy:
        a(f"<circle cx='{ox + (bx_ - p.wall) * S}' cy='{Y(by_ - p.wall)}' r='9' fill='#fbbf24' stroke='#92400e' "
          f"stroke-width='1.5'/>")

    # indicative wire routes
    def route(pts, net, label=None, dx=0, dy=0):
        d = " ".join(f"{X(px)},{Y(py)}" for px, py in pts)
        a(f"<polyline points='{d}' fill='none' stroke='{C[net]}' stroke-width='4' stroke-linecap='round' "
          f"stroke-linejoin='round' opacity='0.85'/>")
        if label:
            px, py = pts[len(pts) // 2]
            a(f"<text x='{X(px) + dx}' y='{Y(py) + dy}' font-size='11' font-weight='700' fill='{C[net]}'>"
              f"{esc(label)}</text>")

    bk = dict(p.bucks())
    (u2x, u2y), (u3x, u3y) = bk["U2 PUMP"], bk["U3 LOGIC"]
    (u2l, u2w) = (u3l, u3w) = p.buck_size
    j0 = cpos["12V"]
    route([(j0, 2), (j0, 16), (u2x + u2l / 2, 16), (u2x + u2l / 2, u2y)], "12v", "12 V via F1 (2 A)", -120, 16)
    route([(u2x + u2l / 2, 16), (u3x + u3l / 2, 16), (u3x + u3l / 2, u3y)], "12v")
    route([(u3x + u3l / 2, u3y + u3w), (u3x + u3l / 2, 88), (bx + bl - 6, 88), (bx + bl - 6, by + bw - 8)],
          "5v", "+5V", -40, -6)
    route([(u2x + u2l / 2, u2y + u2w), (u2x + u2l / 2, p.relay[2][1])], "5vp", "+5V_P", 6, 50)
    route([(p.relay[2][0] + 3, 90), (77, 90), (77, 18), (cpos["PUMP"] + 6, 18), (cpos["PUMP"] + 6, 2)], "5vp")
    a(f"<text x='{X(cpos['PUMP']) - 8}' y='{Y(18) - 6}' font-size='11' font-weight='700' fill='{C['5vp']}'>"
      f"relay NO → J1 (D1 at J1)</text>")
    t5, t6 = bx + 28, bx + 57                                  # T5 / T6 along the board's wall-side edge
    route([(cpos["STAND"], 2), (cpos["STAND"], 12), (t5, 12), (t5, by + 2)], "sig")
    route([(cpos["BUCKET"], 2), (cpos["BUCKET"], 6), (t6, 6), (t6, by + 2)], "sig")
    ex0, ey0 = p.esp_board[2]
    route([(cpos["LEAK"], 2), (cpos["LEAK"], 34), (cpos["LEAK"], ey0)], "sig", "J5 → S3 3V3 · GPIO7 · GND", -160, 0)
    route([(cpos["SPKR"], 2), (cpos["SPKR"], 22), (150, 22), (150, 86), (u4x + u4l / 2, 86),
           (u4x + u4l / 2, u4y)], "spk", "J4 → amp terminal", 6, 14)
    ex, ey = p.esp_board[2]
    route([(ex + p.esp_board[0][0] - 4, ey + p.esp_board[0][1] - 1), (ex + p.esp_board[0][0] - 4, 123),
           (p.relay[2][0] + 10, 123), (p.relay[2][0] + 10, p.relay[2][1] + p.relay[0][1])], "sig", "GPIO4 → relay IN", 30, -6)
    el_ = p.esp_board[0]
    route([(ex + el_[0], ey + 30), (u4x - 9, ey + 30), (u4x - 9, u4y + u4w / 2), (u4x, u4y + u4w / 2)], "i2s",
          "I²S 38/39/40", -96, -8)
    route([(bx + 20, by + bw), (bx + 20, 82), (ex + el_[0], 82)], "sig", "GPIO5/6", -70, -6)
    route([(ex + 30, ey + el_[1]), (ex + 30, W - 4)], "lid", "→ lid: display + LED board", 8, 18)

    # legend + compass
    ly = Y(-p.wall) + 100
    legend = [("12v", "12 V in"), ("5v", "+5V logic"), ("5vp", "+5V_P pump rail"), ("sig", "sensor signals"),
              ("i2s", "I²S audio"), ("spk", "speaker"), ("lid", "lid cable")]
    for i, (n, t) in enumerate(legend):
        lx = ox + i * 140
        a(f"<line x1='{lx}' y1='{ly}' x2='{lx + 26}' y2='{ly}' stroke='{C[n]}' stroke-width='6' stroke-linecap='round'/>")
        a(f"<text x='{lx + 32}' y='{ly + 4}' font-size='12' font-weight='600' fill='#0f172a'>{t}</text>")
    a(f"<circle cx='{ox + 10}' cy='{ly + 30}' r='6' fill='#fbbf24' stroke='#92400e' stroke-width='1.5'/>"
      f"<text x='{ox + 24}' y='{ly + 34}' font-size='12' font-weight='600'>M3 insert (20 total incl. speaker box)</text>")
    a(f"<circle cx='{ox + 410}' cy='{ly + 30}' r='5' fill='#e2e8f0' stroke='#334155' stroke-width='1.5'/>"
      f"<text x='{ox + 424}' y='{ly + 34}' font-size='12' font-weight='600'>M2 insert (20 total incl. lid)</text>")
    a(f"<text x='{X(L / 2)}' y='{oy - 22}' text-anchor='middle' font-size='13' font-weight='700' fill='#475569'>"
      f"Looking down into the box · connector wall at the bottom · wires are routes, not exact paths</text>")
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w_px:.0f} {h_px:.0f}' width='{w_px:.0f}' "
           f"height='{h_px:.0f}' font-family='Helvetica, Arial, sans-serif'>"
           f"<rect width='100%' height='100%' fill='#ffffff'/>{''.join(el)}</svg>")
    (HERE / "box-layout.svg").write_text(svg)
    return "box-layout.svg"


# --------------------------------------------------------------------------- guide page

HARDWARE = [
    # (part, size, qty, where)
    ("Heat-set insert", "M3 × 4 × 5 (4 mm long, 5 mm OD)", "20",
     "Box: 4 lid bosses + 4 S3 standoffs · Speaker box rim: 8 · Speaker baffle: 4, from the back"),
    ("Heat-set insert", "M2 × 4 × 3.2 (4 mm long, 3.2 mm OD)", "20",
     "Box: relay 4, main board 4, U4 amp 2, buck carrier 4 · Lid: display 4, lid board 2"),
    ("Screw", "M3 × 6", "8", "Lid → box (4) · S3 breakout (4, with washers: its holes are 4.8 mm)"),
    ("Screw", "M2 × 6", "14", "Relay (4, with M2 washers: its holes are 3 mm) · main board (4) · U4 amp (2) · buck carrier (4)"),
    ("Screw", "M2 × 6", "4", "Display PCB → lid posts, with M2 washers (its holes are 3 mm). Not longer: it bottoms out before it clamps"),
    ("Screw", "M2 × 8", "2", "Lid board → lid posts (2 mm holes)"),
    ("Screw", "M3 × 8", "8", "Speaker baffle → speaker box: 4 corners + the middle of each side"),
    ("Screw", "M3 × 16", "4", "Grille + driver → baffle. Heads sit in the grille recesses"),
    ("Screw", "#8 or M4 countersunk", "2", "Mounting ears → wall / shelf (4.5 mm holes)"),
    ("Panel connector", "GX12 2-pin / 3-pin (nut included)", "2 + 3", "J1 PUMP, J4 SPKR / J2 STAND, J3 BUCKET, J5 LEAK"),
    ("Resistor", "100k (brown-black-yellow)", "1", "R5: S3 GPIO7 → GND, so an unplugged leak probe reads 'leak'"),
    ("Resistor", "10k (brown-black-orange)", "2", "R8 S3 5V → GPIO1, R9 GPIO1 → GND: 5 V rail monitor"),
    ("Panel connector", "GX12 2-pin socket", "1", "Speaker box back"),
    ("DC jack", "5.5 × 2.1 mm panel jack (nut included)", "1", "J0 12V"),
    ("Fuse", "ATC blade 2 A + inline holder", "1", "F1, first thing after J0. Keep spares"),
    ("Diode", "1N5822 (3 A Schottky)", "1", "D2 crowbar across the 12 V input, after F1"),
    ("Spade receptacle", "Insulated female, 4.8 mm + 2.8 mm", "1 + 1", "Speaker tabs (larger tab = +)"),
    ("Wire", "22 AWG", "—", "12 V and 5 V power runs inside the box"),
    ("Wire", "22–26 AWG / Dupont / JST-XH", "—", "Signals"),
    ("Wire", "22 AWG 3-core", "—", "Sensors and leak probe (J2, J3, J5)"),
    ("Wire", "20 AWG 2-core", "—", "Pump (J1) and speaker (box → J4)"),
    ("Foam cord", "3 mm round, closed-cell (sponge)", "47 cm", "Speaker box seal: in the groove around the rim. Buy 1 m"),
    ("Polyfill", "Polyester pillow stuffing", "—", "Loose behind the driver, so the wires can't rattle"),
    ("Zip ties", "2.5 mm wide", "~10", "Anchors behind each connector"),
]

STEPS = [
    ("Measure and test-print first", "enclosure/previews/colorway/hero.png", [
        "Print <b>fit_test</b> (GX12, DC jack, LED) and <b>fit_test_screws</b> (M2 inserts). Set the best sizes in Params.",
        "Print <b>fit_test_joint</b> before the speaker box and baffle: one M3 insert, a bit of foam cord, one <b>M3 × 8</b>. It must close with no gap; if not, change <b>spk_groove_w</b>.",
        "Print <b>paper-template.pdf</b> at 100 % and lay every board and the display on it.",
        "Bench-test everything on the breadboard before soldering anything (step 4).",
    ]),
    ("Print the parts", "enclosure/previews/colorway/family.png", [
        "<b>Grass Green:</b> box, speaker grille.",
        "<b>Ivory:</b> lid, speaker baffle.  <b>Scarlet:</b> speaker box.",
        "Bambu A1 · PLA Matte · 0.2 mm layers · 4 walls · 25 % gyroid. Open faces up, no supports.",
        "Optional: lid gasket in TPU. Paint-fill the engraved name and snowflake Scarlet.",
    ]),
    ("Heat-set inserts (20 × M3, 20 × M2)", "enclosure/previews/box-interior.png", [
        "<b>M3 × 4 × 5</b> and <b>M2 × 4 × 3.2</b>: the 4 mm long ones. Longer ones leave no room for melted plastic.",
        "<b>M3:</b> 4 lid bosses, 4 S3 standoffs, 8 in the speaker box rim (corners and the middle of each side), and the 4 wide holes in the <b>back</b> of the speaker baffle.",
        "<b>M2:</b> every other standoff in the box, the 4 display posts and the 2 lid board posts. The flat side of a display post is thin: go gently there and keep the glass side free of bulges.",
        "Iron at ~220 °C with an insert tip. Press straight down until flush; don't twist. Let cool before screwing.",
    ]),
    ("Bench test on the breadboard", "docs/diagrams/breadboard.svg", [
        "Follow <b>breadboard.svg</b>: sensors, LED, relay, then pump, one at a time.",
        "Wet hand on a sensor face → HA shows 'Wet'. Divider output ≈ 3.4 V.",
    ]),
    ("Set the bucks to 5.1 V — before connecting anything", None, [
        "12 V into each MP1584. Turn the brass screw until the meter reads <b>5.1 V</b> at OUT.",
        "Label them: <b>U2 = pump rail</b>, <b>U3 = logic rail</b>. A buck straight out of the bag can be at 20 V+.",
    ]),
    ("Solder the perfboards", "docs/diagrams/perfboard-main.svg", [
        "Follow <b>wiring-guide.md</b> with <b>perfboard-main.svg</b> and <b>perfboard-lid.svg</b>, hole by hole.",
        "Buck carrier (4×6): U2 and U3 on pins, IN ends one edge, 4 green 2-pin terminals, C2 across U2's OUT pins. Nothing joins the two bucks.",
        "Beep-test: +5V to GND must <b>not</b> beep.",
    ]),
    ("Panel connectors", "enclosure/previews/box-connectors.png", [
        "Left → right: <b>J1 PUMP · J5 LEAK · J2 STAND · J3 BUCKET · J4 SPKR · J0 12V</b> (engraved on the wall).",
        "Solder 15 cm leads to the GX12 cups first: heat shrink on, flux, tin both. Then mount from outside, nut inside.",
        "3-pin J2 / J3: 1 = +5V, 2 = GND, 3 = OUT. <b>J5 LEAK pin 1 = 3V3, never 5V.</b> 2-pin PUMP: 1 = +5V_P, 2 = GND. 2-pin SPKR: 1 = +, 2 = −.",
        "<b>D1 1N4007 across J1</b>: stripe to pin 1 (+5V_P).",
    ]),
    ("Mount the boards", "docs/assembly/box-layout.svg", [
        "Map: <b>box-layout.svg</b>. S3: <b>M3 × 6</b> + washer into the inserts.",
        "Relay, main board and buck carrier: <b>M2 × 6</b> into the M2 inserts, with M2 washers on the relay.",
        "Buck carrier: U2 and U3 ~2.5 mm up on header pieces, IN ends toward J0. Own 2-pin terminal per IN and OUT: no shared nets.",
        "U4 amp: header pins up, then <b>2 × M2 × 6</b> through its terminal-side holes; the header edge rests on the post.",
        "Main board: T1–T4 face away from the connector wall, T5/T6 face it.",
    ]),
    ("Power wiring", "docs/diagrams/wiring-schematic.svg", [
        "J0 + → <b>F1 2 A</b> → U2 IN+ and U3 IN+.  J0 − → U2 IN− and U3 IN−.",
        "<b>D2 1N5822</b> across the input right after F1: <b>stripe to +12 V</b>, other leg to GND. It clamps a reversed plug and protects the bucks. Nothing powers up? Unplug, check polarity, then F1.",
        "U2 OUT → <b>C2 1000 µF</b> (stripe to −) → relay DC+ and COM.  U3 OUT → main board T1.",
        "<b>Star ground:</b> each ground runs back to J0 −. Never daisy-chain pump ground through the logic side.",
        "22 AWG for power (it has to fit the green 2.54 mm terminals on the buck carrier). Ferrules or tinned ends.",
    ]),
    ("Signal wiring", None, [
        "Main board T2 → S3 5V / GND.  T3 → amp VIN / GND.  T4 → <b>GPIO5</b> (left), <b>GPIO6</b> (right). Every wire: <b>wiring-guide.md</b>.",
        "J2 STAND → T5, J3 BUCKET → T6 (adapter lead: red +5V, black GND, green OUT).",
        "J5 LEAK straight to the S3: pin 1 → <b>3V3</b> (not 5V), 2 → GND, 3 → <b>GPIO7</b>. <b>R5 100k</b> from GPIO7 to GND at the S3 terminal.",
        "5 V monitor at the S3 terminal: <b>R8 10k</b> from 5V to <b>GPIO1</b>, <b>R9 10k</b> from GPIO1 to GND.",
        "Relay IN ← <b>GPIO4</b>. Relay NO → J1 pin 1. J1 pin 2 → pump-rail GND.",
        "Amp BCLK / LRC / DIN ← <b>GPIO38 / 39 / 40</b>. Amp green terminal → J4. SD and GAIN empty.",
        "Zip-tie each cable to the anchor behind its connector.",
    ]),
    ("Lid", "enclosure/previews/lid-underside.png", [
        "Lid board on its 2 posts: <b>M2 × 8</b>, LED dome through its hole.",
        "Display glass into the 1 mm recess, PCB on 4 posts: <b>M2 × 6 + M2 washers</b>, no longer.",
        "14-pin Dupont: signals to the S3, VCC / GND to main board T2 (pin table in README). Lid board T7 GND → main board T3 −, LED → GPIO15.",
        "Leave a loop of slack so the lid opens. Close with <b>4 × M3 × 6</b>.",
    ]),
    ("Speaker box", "enclosure/previews/speaker.png", [
        "GX12 2-pin socket in the back wall. Leads inside: red to the <b>4.8 mm</b> (+) tab, black to the 2.8 mm tab.",
        "<b>Foam cord</b> into the bottom of the rim groove, all the way round, ends butted together.",
        "Baffle on, tongue into the groove: <b>8 × M3 × 8</b>. Start all 8 by hand, then tighten in a cross pattern until the faces close with no gap.",
        "Tape the two leads to the wall or wrap them in foam. Fill the space behind the driver loosely with <b>polyfill</b>, pulled apart, not packed. Keep it off the back of the cone.",
        "Driver into the 98.5 mm hole, foam gasket down. Grille on top: <b>4 × M3 × 16</b> through grille + frame into the baffle's inserts.",
        "Snug, not tight: the inserts sit in PLA.",
    ]),
    ("First power-up", None, [
        "Nothing on J1–J5. Plug in 12 V. Meter <b>5.1 V</b> at main board T1 and at the relay. HA <b>5V rail</b> should agree (±0.1 V).",
        "Splash screen, then Wi-Fi + HA. Then plug sensors, then speaker, pump last.",
        "Fill the bucket, put the tube in a measuring jug, then <b>Settings → Calibrate pump</b> on the screen.",
        "Leak probe: read <b>Leak sensor</b> in HA dry, then with the tip in a cup of water. Set the leak thresholds between.",
    ]),
    ("At the tree", "enclosure/previews/colorway/hero.png", [
        "S1 on the <b>outside</b> of the stand bowl at the 'full' line; S2 on the outside of the bucket near the bottom.",
        "<b>Anti-siphon hole</b> (~1.5 mm) in the tube just under the bucket lip, above the water.",
        "Tube outlet <b>above</b> the stand's water line, velcro-strapped to an eye bolt.",
        "Leak probe <b>flat on the floor</b> (or tray) under the stand, at the low side, tip toward the stand. Cable taped down.",
        "Fill the stand by hand, then press <b>New tree (start season)</b> in HA.",
    ]),
]


def guide(layout_svg):
    rows = "".join(f"<tr><td>{esc(a)}</td><td><b>{esc(b)}</b></td><td class='q'>{esc(c)}</td><td>{esc(d)}</td></tr>"
                   for a, b, c, d in HARDWARE)
    cards = []
    for i, (title, img, bullets) in enumerate(STEPS, 1):
        pic = f"<div class='pic'><img src='{os.path.relpath(ROOT / img, HERE)}'/></div>" if img else ""
        lis = "".join(f"<li>{b}</li>" for b in bullets)
        cards.append(f"<section class='card{' wide' if img is None else ''}'><div class='num'>{i}</div>"
                     f"<h2>{esc(title)}</h2>{pic}<ul>{lis}</ul></section>")
    html = f"""<!doctype html><html><head><meta charset='utf-8'><title>Thirst-O-Matic assembly</title>
<style>
body{{margin:0;background:#f8fafc;font-family:Helvetica,Arial,sans-serif;color:#0f172a}}
.page{{width:1500px;margin:0 auto;padding:36px 40px 48px}}
header{{display:flex;align-items:flex-end;gap:24px;border-bottom:6px solid #16a34a;padding-bottom:14px;margin-bottom:22px}}
header h1{{font-size:46px;margin:0;color:#b91c1c;letter-spacing:1px}} header p{{margin:0 0 6px;color:#475569;font-size:16px}}
h3{{font-size:22px;margin:26px 0 10px;color:#166534}}
table{{border-collapse:collapse;width:100%;background:#fff;font-size:14px}}
td,th{{border:1px solid #cbd5e1;padding:6px 9px;text-align:left;vertical-align:top}} th{{background:#dcfce7}}
td.q{{text-align:center;font-weight:700}}
.map{{background:#fff;border:1px solid #cbd5e1;border-radius:12px;padding:10px;text-align:center}}
.map img{{max-width:100%}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
.card{{background:#fff;border:1px solid #cbd5e1;border-radius:12px;padding:16px 18px;position:relative}}
.num{{position:absolute;top:-14px;left:-10px;width:40px;height:40px;border-radius:50%;background:#b91c1c;color:#fff;
  font-weight:800;font-size:20px;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 4px #0003}}
.card h2{{margin:2px 0 10px 26px;font-size:19px}}
.pic{{height:230px;display:flex;align-items:center;justify-content:center;background:#f1f5f9;border-radius:8px;margin-bottom:10px;overflow:hidden}}
.pic img{{max-height:226px;max-width:100%}}
ul{{margin:0;padding-left:20px;font-size:14.5px;line-height:1.45}} li{{margin:3px 0}}
code{{background:#f1f5f9;padding:0 4px;border-radius:3px}}
.warn{{background:#fef2f2;border:2px solid #fca5a5;border-radius:10px;padding:10px 14px;font-size:14.5px;margin-top:14px}}
</style></head><body><div class='page'>
<header><h1>THIRST-O-MATIC</h1><p>Assembly guide · rev 3.2 · controller box + speaker box</p></header>
<h3>Hardware — exact sizes</h3>
<table><tr><th>Part</th><th>Size</th><th>Qty</th><th>Where</th></tr>{rows}</table>
<div class='warn'><b>Screw lengths matter.</b> M3 insert holes are 6 mm deep: M3 × 8 in a lid or S3 insert bottoms out before it clamps (the speaker baffle is thicker, so it takes M3 × 8).
Display posts only take M2 × 6 with a washer. When in doubt, go shorter.</div>
<h3>Inside the box</h3>
<div class='map'><img src='{layout_svg}'/></div>
<h3>Steps</h3>
<div class='grid'>{''.join(cards)}</div>
</div></body></html>"""
    out = HERE / "assembly.html"
    out.write_text(html)
    return out


def page_height(html):
    """Full height of the rendered page, so the screenshot never cuts off the last steps."""
    probe = HERE / "_height.html"
    probe.write_text(html.read_text().replace("</body>", "<script>addEventListener('load', () => "
                     "{ document.title = 'H' + Math.ceil(document.documentElement.scrollHeight); })</script></body>"))
    try:
        dom = subprocess.run([CHROME, "--headless", "--disable-gpu", "--allow-file-access-from-files",
                              "--virtual-time-budget=5000", "--window-size=1580,1000", "--dump-dom", probe.as_uri()],
                             check=True, capture_output=True, text=True).stdout
    finally:
        probe.unlink()
    return int(re.search(r"<title>H(\d+)</title>", dom).group(1))


def main():
    p = Params()
    svg = box_layout(p)
    html = guide(svg)
    png = HERE / "assembly.png"
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                    "--virtual-time-budget=5000", f"--window-size=1580,{page_height(html)}", f"--screenshot={png}",
                    f"file://{html}"], check=True, capture_output=True)
    print("wrote", HERE / svg, html, png)


if __name__ == "__main__":
    main()
