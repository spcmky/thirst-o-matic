#!/usr/bin/env python3
"""Screen wiring worksheet: one page per step, with a wiring picture, checklist and results table.

Writes two PDFs (US Letter), one for each way round the display's pin row can be:
screen-tests-vcc-left.pdf and screen-tests-vcc-right.pdf. Needs Google Chrome:
    python3 docs/screen-tests/build_worksheet.py
"""
import subprocess
import tempfile
from pathlib import Path

OUT = Path(__file__).resolve().parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
IP = "192.168.212.102"

# Display header, pin 1 first: (printed name, S3 pin or None, wire colour, colour name)
PINS = [
    ("VCC", "5V", "#dc2626", "red"),
    ("GND", "GND", "#111827", "black"),
    ("LCD_CS", "10", "#ea580c", "orange"),
    ("LCD_RST", "8", "#92400e", "brown"),
    ("LCD_RS", "9", "#ca8a04", "yellow"),
    ("SDI (MOSI)", "11", "#2563eb", "blue"),
    ("SCK", "12", "#16a34a", "green"),
    ("LED", "14", "#9333ea", "purple"),
    ("SDO (MISO)", None, None, None),
    ("CTP_SCL", "16", "#0891b2", "teal"),
    ("CTP_RST", "21", "#64748b", "grey"),
    ("CTP_SDA", "17", "#db2777", "pink"),
    ("CTP_INT", None, None, None),
    ("SD_CS", None, None, None),
]
# The bare S3 board (DevKitC-1 header order) turned so its USB end points left. Bench only: the
# screw terminal base in the box has its own order, see S3_LEFT / S3_RIGHT in build_boards.py.
S3_TOP = ["GND", "5V", "14", "13", "12", "11", "10", "9", "46", "3", "8", "18", "17", "16", "15", "7", "6", "5", "4", "RST", "3V3", "3V3"]
S3_BOTTOM = ["GND", "GND", "19", "20", "21", "47", "48", "45", "0", "35", "36", "37", "38", "39", "40", "41", "42", "2", "1", "RX", "TX", "GND"]

FIRST = 5                                  # Breadboard column of display pin 1
PITCH, BX = 23, 48                         # Hole spacing, x of column 1
ROWS = {"e": 150, "d": 173, "c": 196, "b": 219, "a": 242}
S3_Y, S3_H, S3_PITCH = 490, 92, 31
S3_X = 73                                  # Set by use_side()
VCC_RIGHT = False                          # Which end of the pin row VCC is at, screen up, pins towards you
NEW = "#f59e0b"


def col_x(col):
    return BX + (col - 1) * PITCH


def pin_col(i):
    """Breadboard column of display pin i (0 = VCC)."""
    return FIRST + (13 - i if VCC_RIGHT else i)


def use_side(vcc_right):
    """Pick the side, and slide the S3 to where no wire lies on top of another."""
    global VCC_RIGHT, S3_X
    VCC_RIGHT = vcc_right
    wired = [(i, p) for i, (_, p, _, _) in enumerate(PINS) if p]

    def gap(x0):
        land = {i: x0 + (4.5 if p == "21" else S3_TOP.index(p)) * S3_PITCH for i, p in wired}
        return min(abs(land[i] - col_x(pin_col(j))) for i, _ in wired for j, _ in wired if i != j)
    S3_X = max(range(40, 84), key=gap)


def s3_xy(name, bottom=False, nth=0):
    pins = S3_BOTTOM if bottom else S3_TOP
    i = [k for k, p in enumerate(pins) if p == name][nth]
    return S3_X + i * S3_PITCH, S3_Y + (S3_H - 13 if bottom else 13)


def text(x, y, s, size=11, color="#111827", anchor="middle", weight=400, extra=""):
    return f"<text x='{x}' y='{y}' font-size='{size}' fill='{color}' text-anchor='{anchor}' font-weight='{weight}' {extra}>{s}</text>"


def wire(x1, y1, x2, y2, lane, color, new, via=None):
    pts = f"M{x1},{y1} V{lane} H{x2} V{y2}" if via is None else f"M{x1},{y1} V{lane} H{via} V{y2 - 26} L{x2},{y2}"
    halo = f"<path d='{pts}' fill='none' stroke='{NEW}' stroke-width='11' stroke-opacity='.45' stroke-linejoin='round'/>" if new else ""
    return (halo + f"<path d='{pts}' fill='none' stroke='#fff' stroke-width='6' stroke-linejoin='round'/>"
            f"<path d='{pts}' fill='none' stroke='{color}' stroke-width='3.2' stroke-linejoin='round'/>"
            f"<circle cx='{x1}' cy='{y1}' r='5' fill='{color}'/><circle cx='{x2}' cy='{y2}' r='5' fill='{color}'/>")


def picture(step):
    """The whole bench for one step. Parts added in this step glow orange."""
    has = lambda s: step >= s
    s = [f"<svg viewBox='-14 0 790 612' xmlns='http://www.w3.org/2000/svg' font-family='Helvetica, Arial, sans-serif'>"]
    # Breadboard
    s.append("<rect x='20' y='20' width='720' height='270' rx='8' fill='#f8fafc' stroke='#94a3b8' stroke-width='1.5'/>")
    s.append("<rect x='20' y='128' width='720' height='8' fill='#e2e8f0'/>")
    for c in range(1, 31):
        x = col_x(c)
        for y in ROWS.values():
            s.append(f"<rect x='{x - 3.5}' y='{y - 3.5}' width='7' height='7' rx='1' fill='#cbd5e1'/>")
        wired = FIRST <= c < FIRST + 14
        if wired or c % 5 == 0 or c == 1:     # Beside the wire, not under it
            s.append(text(x - 3 if wired else x, 264, c, 10.5 if wired else 10, "#111827" if wired else "#64748b", "end" if wired else "middle", 700 if wired else 400))
    for r, y in ROWS.items():
        s.append(text(31, y + 4, r, 11, "#64748b", weight=700))
    s.append(text(725, 282, "BREADBOARD (leave the long red and blue edge strips empty)", 10, "#64748b", "end"))
    # One strip of joined holes, to show what "same column" means
    for i, (name, pin, color, _) in enumerate(PINS):
        x = col_x(pin_col(i))
        s.append(f"<rect x='{x - 8}' y='{ROWS['e'] - 9}' width='16' height='{ROWS['a'] - ROWS['e'] + 18}' rx='5' fill='{color or '#94a3b8'}' fill-opacity='.10' stroke='{color or '#cbd5e1'}' stroke-opacity='.55'/>")
    # Display
    left, right = col_x(FIRST) - 22, col_x(FIRST + 13) + 22
    s.append(f"<rect x='{left}' y='2' width='{right - left}' height='156' rx='7' fill='#0f172a' stroke='#334155' stroke-width='2'/>")
    s.append(text((left + right) / 2, 24, "DISPLAY, screen facing up (sits over the breadboard)", 13, "#e2e8f0", weight=700))
    for i, (name, pin, color, _) in enumerate(PINS):
        x = col_x(pin_col(i))
        s.append(text(0, 0, name, 11.5, "#f8fafc" if pin else "#64748b", "start", 700, f"transform='translate({x + 4},{ROWS['e'] - 14}) rotate(-90)'"))
        s.append(f"<circle cx='{x}' cy='{ROWS['e']}' r='5' fill='#fbbf24' stroke='#78350f'/>")
    # S3 board
    s.append(f"<rect x='{S3_X - 24}' y='{S3_Y - 8}' width='{21 * S3_PITCH + 48}' height='{S3_H + 16}' rx='8' fill='#14532d' stroke='#052e16' stroke-width='2'/>")
    s.append(f"<rect x='{S3_X - 62}' y='{S3_Y + 30}' width='44' height='30' rx='4' fill='#cbd5e1' stroke='#64748b'/>" + text(S3_X - 42, S3_Y + 49, "USB", 11, weight=700))
    s.append(text(S3_X + 13 * S3_PITCH, S3_Y + 50, "ESP32-S3 (go by the names printed on your board)", 12, "#dcfce7", weight=700))
    for bottom, pins in ((False, S3_TOP), (True, S3_BOTTOM)):
        for i, p in enumerate(pins):
            x = S3_X + i * S3_PITCH
            y = S3_Y + (S3_H - 13 if bottom else 13)
            s.append(f"<circle cx='{x}' cy='{y}' r='5.5' fill='#fde68a' stroke='#78350f'/>")
            s.append(text(x, y + (-10 if bottom else 18), p, 10, "#fff", weight=700))
    # Wires. Each has its own lane so none lie on top of each other.
    lanes = {"5V": 306, "GND": 322, "14": 338, "12": 354, "11": 370, "9": 402, "10": 386, "8": 418, "16": 434, "17": 450, "21": 466}
    for i, (name, pin, color, _) in enumerate(PINS):
        if not pin:
            continue
        tx, ty = s3_xy(pin, bottom=pin == "21")
        new = step == 0 or (step == 4 and pin in ("12", "11", "GND"))
        s.append(f"<g opacity='{1 if new else .38}'>" + wire(col_x(pin_col(i)), ROWS["a"], tx, ty, lanes[pin], color, new and step > 0, tx + S3_PITCH / 2 if pin == "21" else None) + "</g>")
    vcc, gnd = col_x(pin_col(0)), col_x(pin_col(1))
    if has(1):                             # Second ground
        tx, ty = s3_xy("GND", bottom=True, nth=2 if VCC_RIGHT else 0)
        side, edge = (col_x(22), S3_X + 21 * S3_PITCH + 36) if VCC_RIGHT else (col_x(2), -6)
        new = step == 1
        path = f"M{gnd},{ROWS['b']} H{side} V{290} H{edge} V{S3_Y + S3_H + 20} H{tx} V{ty}"
        if new:
            s.append(f"<path d='{path}' fill='none' stroke='{NEW}' stroke-width='11' stroke-opacity='.45' stroke-linejoin='round'/>")
        s.append(f"<g opacity='{1 if new else .45}'><path d='{path}' fill='none' stroke='#fff' stroke-width='6'/><path d='{path}' fill='none' stroke='#111827' stroke-width='3.2' stroke-dasharray='10 5' stroke-linejoin='round'/>"
                 f"<circle cx='{gnd}' cy='{ROWS['b']}' r='5' fill='#111827'/><circle cx='{tx}' cy='{ty}' r='5' fill='#111827'/></g>")
    if has(3):                             # 470 &#181;F, drawn lying to the left of its holes
        y = ROWS["c"]
        new = step == 3
        can = col_x(20) if VCC_RIGHT else col_x(1)
        lead = can + 2 if VCC_RIGHT else can + 58
        if new:
            s.append(f"<rect x='{can - 5}' y='{y - 22}' width='72' height='42' rx='10' fill='{NEW}' fill-opacity='.5'/>")
        s.append(f"<g opacity='{1 if new else .6}'><path d='M{lead},{y - 7} H{vcc} V{y}' fill='none' stroke='#475569' stroke-width='2.5'/><path d='M{lead},{y + 10} H{gnd} V{y}' fill='none' stroke='#475569' stroke-width='2.5'/>"
                 f"<rect x='{can}' y='{y - 17}' width='60' height='32' rx='6' fill='#1e3a8a'/><rect x='{can}' y='{y + 5}' width='60' height='8' fill='#e2e8f0'/>"
                 + text(can + 30, y - 2, "470 &#181;F", 11, "#fff", weight=700) + text(can + 30, y + 12.5, "&#8211;  &#8211;  &#8211;", 10, "#111827", weight=700) + "</g>")
        s += [f"<circle cx='{x}' cy='{y}' r='4' fill='#475569'/>" for x in (vcc, gnd)]
    if has(2):                             # 0.1 &#181;F
        y = ROWS["d"]
        new = step == 2
        if new:
            s.append(f"<circle cx='{(vcc + gnd) / 2}' cy='{y}' r='19' fill='{NEW}' fill-opacity='.5'/>")
        s.append(f"<g opacity='{1 if new else .75}'><path d='M{vcc},{y} H{gnd}' stroke='#475569' stroke-width='2.5'/><ellipse cx='{(vcc + gnd) / 2}' cy='{y}' rx='11' ry='8.5' fill='#d97706' stroke='#78350f'/>" + text((vcc + gnd) / 2, y + 3.5, "104", 9, "#fff", weight=700) + "</g>")
    s.append("</svg>")
    return "".join(s)


def zoom(step):
    """Close-up of the VCC and GND columns: what goes in every hole."""
    fills = {
        ("e", 0): ("display VCC pin", 0), ("e", 1): ("display GND pin", 0),
        ("a", 0): ("red wire to S3 5V", 0), ("a", 1): ("black wire to S3 GND", 0),
        ("b", 1): ("2nd black wire to another S3 GND", 1),
        ("d", 0): ("0.1 &#181;F, either leg", 2), ("d", 1): ("0.1 &#181;F, other leg", 2),
        ("c", 0): ("470 &#181;F LONG leg", 3), ("c", 1): ("470 &#181;F SHORT leg (striped side)", 3),
    }
    rows = ""
    order = (1, 0) if VCC_RIGHT else (0, 1)          # Left to right, as on the breadboard
    for r in "edcba":
        cells = ""
        for k in order:
            label, since = fills.get((r, k), ("empty", 99))
            cls = "empty" if step < since else "new" if since == step and step > 0 or (step == 4 and (r, k) == ("a", 1)) else "old"
            cells += f"<td class='{cls}'>{label if step >= since else 'empty'}</td>"
        rows += f"<tr><th>{r}</th>{cells}</tr>"
    heads = "".join(f"<th>Column {pin_col(k)}<br>{PINS[k][0]}</th>" for k in order)
    return (f"<table class='zoom'><caption>Close-up: what is in each hole</caption><tr><th></th>{heads}</tr>{rows}</table>")


BOX = "<span class='box'></span>"
def steps():
    v, g = pin_col(0), pin_col(1)
    return [
        ("A", "Move the display onto the breadboard", "Nothing new is added yet. This is the starting point you compare against.",
         ["Lay the display screen up with its pins towards you. Check that VCC is on the <b>" + ("right" if VCC_RIGHT else "left") + "</b>, as in the picture.",
          f"Push the 14 display pins into <b>row e</b>, with <b>VCC in column {v}</b>. The display body lies over the top half of the breadboard.",
          "Add the 11 wires in <b>row a</b>, one at a time. Tick each one on page 2.",
          "SDO, CTP_INT and SD_CS stay empty."]),
        ("B", "Add a second ground wire", "A second path home for the current, so the ground moves less when the backlight switches.",
         [f"Plug one end of a black wire into <b>row b, column {g}</b> (the GND column).",
          "Connect the other end to a <b>different</b> pin marked GND on the S3. There are four.",
          "Leave everything from step A in place."]),
        ("C", "Add the 0.1 &micro;F capacitor", "The small one. It soaks up very fast electrical noise.",
         ["Find the small disc or bead marked <b>104</b>. It has no plus or minus, so either way round works.",
          f"Put one leg in <b>row d, column {v}</b> and the other in <b>row d, column {g}</b>.",
          "Push it down until it sits close to the board. The bare legs must not touch each other."]),
        ("D", "Add the 470 &micro;F capacitor", "The big one. It is a small tank of power right next to the display.",
         ["Find the can marked <b>470 &micro;F 25 V</b>. It has a <b>long leg (plus)</b> and a <b>short leg (minus)</b>. The stripe is on the minus side.",
          f"Long leg: <b>row c, column {v}</b> (VCC).",
          f"Short leg, striped side: <b>row c, column {g}</b> (GND).",
          "<span class='danger'>Check it again before power. Backwards, this part can heat up and pop.</span>"]),
        ("E", "Shorten three wires", "Long wires blur fast signals. This is the step most likely to help 40 MHz.",
         ["Swap the <b>green (SCK)</b>, <b>blue (MOSI)</b> and <b>first black (GND)</b> wires for your shortest jumpers. 10 cm or less is ideal.",
          "Move the S3 close to the breadboard so they reach without pulling.",
          "Twist those three wires gently around each other.",
          "Keep them away from the purple backlight wire (LED)."]),
    ]


def step_page(i):
    letter, title, why, todo = steps()[i]
    tests = [("1", "Dimming on, 20 MHz", True), ("2", "Dimming off, 40 MHz", False), ("3", "Dimming on, 40 MHz", True)]
    rows = "".join(
        f"<tr><td><b>{letter}{n}</b></td><td>{what}</td>" + f"<td>{BOX} good</td><td>{BOX} garbled</td><td>{BOX} white</td><td class='note'></td></tr>" for n, what, _ in tests)
    nxt = "<b>Test 1 good?</b> Dimming is fixed: go to the last page. <b>Not good?</b> Go to the next step." if i < 4 else "<b>That was the last step.</b> Now fill in the last page."
    return f"""<section><header><span class='letter'>{letter}</span><div><h1>{title}</h1><p>{why}</p></div></header>
<div class='off'>Unplug the USB cable before you touch any wire.</div>
<div class='pic'>{picture(i)}</div>
<p class='key'>{"Every wire is shown in its own colour. Your colours can differ." if i == 0 else "<span class='glow'></span> Orange glow = what you change in this step. Faded = already there, leave it alone."}</p>
<div class='cols'><div><h2>Do this</h2><ol class='todo'>{"".join(f"<li>{t}</li>" for t in todo)}</ol></div><div>{zoom(i)}</div></div>
<h2>Test it <small>(steps are on page 2)</small></h2>
<table class='res'><tr><th>Test</th><th>Settings</th><th colspan='3'>What the screen did</th><th>Notes</th></tr>{rows}</table>
<p class='next'>{nxt}</p></section>"""


def flash(clock, dim):
    return f"esphome -s tft_data_rate {clock} -s backlight_dimming {dim} run tree-watering-sim.yaml --device {IP} --no-logs"


def html():
    wires = "".join(
        f"<tr><td>{BOX if p else ''}</td><td>{pin_col(i)}</td><td><b>{n}</b></td><td>{'<b>' + (p if p in ('5V', 'GND') else 'GPIO' + p) + '</b>' if p else 'leave empty'}</td><td>{f'<i style=background:{c}></i> {cn}' if p else ''}</td></tr>"
        for i, (n, p, c, cn) in enumerate(PINS))
    ceramic = "<svg viewBox='0 0 60 60'><path d='M22,30 V58 M38,30 V58' stroke='#64748b' stroke-width='3'/><ellipse cx='30' cy='22' rx='20' ry='17' fill='#d97706' stroke='#78350f' stroke-width='2'/><text x='30' y='27' font-size='14' font-weight='700' fill='#fff' text-anchor='middle' font-family='Helvetica'>104</text></svg>"
    can = "<svg viewBox='0 0 60 60'><path d='M22,36 V59 M38,36 V51' stroke='#64748b' stroke-width='3'/><rect x='12' y='2' width='36' height='36' rx='4' fill='#1e3a8a'/><rect x='38' y='2' width='10' height='36' fill='#e2e8f0'/><text x='43' y='24' font-size='16' font-weight='700' text-anchor='middle' font-family='Helvetica'>&#8211;</text></svg>"
    intro = f"""<section><header><span class='letter'>?</span><div><h1>Screen wiring tests</h1><p>Find the wiring that lets the screen dim without glitching.</p></div></header>
<p class='side'><b>Is this the right sheet?</b> Lay the display screen up with its pin row towards you. The names are printed on the back. This sheet is for <b>VCC at the {"right" if VCC_RIGHT else "left"} end</b>. If yours is at the other end, use <b>screen-tests-vcc-{"left" if VCC_RIGHT else "right"}.pdf</b> instead.</p>
<h2>Why we are doing this</h2>
<p>To dim the screen, the S3 switches its backlight on and off very fast. Over loose jumper wires that shakes the display's power and ground, so the picture garbles or turns white. Each step fixes one weak spot. You test after each one, so you know which fix mattered.</p>
<h2>Get these</h2>
<table class='get'><tr><td>{BOX}</td><td colspan='2'><b>Breadboard</b>, 30 columns or more</td></tr>
<tr><td>{BOX}</td><td colspan='2'><b>12 jumper wires</b> with a pin on the breadboard end and whatever fits your S3 on the other (a socket for its pins, or a bare end for a screw). Only have wires with sockets on both ends? Push a strip of header pins into the breadboard and plug them onto that.</td></tr>
<tr><td>{BOX}</td><td colspan='2'><b>3 short jumper wires</b>, 10 cm or less (step E)</td></tr>
<tr><td>{BOX}</td><td class='part'>{ceramic}</td><td><b>0.1 &micro;F ceramic capacitor</b> (step C). Small disc or bead marked <b>104</b>. It may also be labelled 100 nF: that is the same thing.</td></tr>
<tr><td>{BOX}</td><td class='part'>{can}</td><td><b>470 &micro;F 25 V capacitor</b> (step D), from the electrolytic kit. Long leg is plus. The stripe marks minus.</td></tr></table>
<h2>Four rules</h2>
<ol class='rules'><li><b>Unplug USB before touching a wire.</b> Every time.</li>
<li><b>Power from USB only.</b> Keep the 12 V supply unplugged for these tests.</li>
<li><b>Change one thing, then test.</b> Do the steps in order and leave earlier parts in place.</li>
<li><b>Red and black must never touch.</b> VCC and GND sit side by side, so look twice before plugging in.</li></ol>
<h2>How a breadboard works</h2>
<p>The five holes in one column, <b>a to e</b>, are joined inside. Anything plugged into the same column is connected, as if the parts were touching. Columns next to each other are <b>not</b> connected. The shaded strips in the pictures show the joined holes.</p>
<p class='tip'><b>Display won't sit flat, or its edge covers row d?</b> Use 14 short wires from the display to row e instead, in the same order. Everything else stays the same.</p></section>"""
    how = f"""<section><header><span class='letter'>&#10003;</span><div><h1>Wire table and test steps</h1><p>Keep this page next to you.</p></div></header>
<div class='cols'><div><h2>The wires (step A)</h2><table class='wires'><tr><th></th><th>Column</th><th>Display pin</th><th>S3 pin</th><th>Picture colour</th></tr>{wires}</table></div>
<div><h2>Before you plug in</h2><ol class='todo'><li>VCC goes to 5V and GND goes to GND.</li><li>No bare metal is touching between columns {min(pin_col(0), pin_col(1))} and {max(pin_col(0), pin_col(1))}.</li><li>From step D on: the stripe is on the GND side.</li></ol>
<h2>Each test</h2><ol class='todo'><li>Plug in USB and load the test's settings (below). That takes a few minutes.</li><li>Tap through all four tabs, three times.</li><li>On <b>Settings</b>, drag <b>Volume</b> back and forth for 30 seconds.</li><li>If <b>Brightness</b> is there, drag it slowly from end to end, twice. Then leave it near the middle.</li><li>Tap through all four tabs three more times.</li><li>Tick what you saw: <b>good</b>, <b>garbled</b> (torn, shifted, leftover bits) or <b>white</b>.</li></ol>
<p class='tip'><b>Screen went white?</b> You didn't break it. Tick <b>white</b>, then press the small <b>RST</b> button on the S3.</p>
<p class='tip'><b>Nothing at all, or something feels hot?</b> Unplug USB right away, then check the VCC and GND columns.</p></div></div>
<p class='tip'><b>Short on time?</b> At each step, do only test 1. It is the one that matters. Do tests 2 and 3 once, at the last step you reach.</p>
<h2>Loading the settings</h2><p>Run these in the <b>esphome</b> folder. Loading works over Wi-Fi, even if the screen is white.</p>
<table class='cmd'><tr><th>Test 1</th><td>{flash('20MHz', 'yes')}</td></tr><tr><th>Test 2</th><td>{flash('40MHz', 'no')}</td></tr><tr><th>Test 3</th><td>{flash('40MHz', 'yes')}</td></tr><tr><th>Back to safe</th><td>{flash('20MHz', 'no')}</td></tr></table></section>"""
    grid = "".join(f"<tr><th>{s[0]}</th><td class='l'>{s[1]}</td>" + "<td></td>" * 3 + "</tr>" for s in steps())
    end = f"""<section><header><span class='letter'>&#9733;</span><div><h1>Results</h1><p>Write G (good), X (garbled) or W (white) in each box.</p></div></header>
<table class='grid'><tr><th>Step</th><th>Wiring</th><th>Test 1<br>dimming, 20 MHz</th><th>Test 2<br>no dimming, 40 MHz</th><th>Test 3<br>dimming, 40 MHz</th></tr>{grid}</table>
<h2>What it means</h2><table class='mean'><tr><th>You saw</th><th>So</th></tr>
<tr><td>Test 1 is good from some step on</td><td>Dimming is safe with that wiring. Build the lid that way, then set <b>backlight_dimming: "yes"</b> in esphome/tree-watering.yaml.</td></tr>
<tr><td>Tests 2 and 3 are good too</td><td>The faster 40 MHz clock is safe as well, so the screen redraws quicker. A bonus, not a must.</td></tr>
<tr><td>Test 1 never becomes good</td><td>Keep dimming off. The screen still works, it is just always at full brightness.</td></tr>
<tr><td>A step made it worse</td><td>Likely a loose wire. Push everything in again and repeat the test.</td></tr></table>
<h2>Finish</h2><ol class='todo'><li>First step where test 1 was good: <span class='line'></span></li><li>First step where test 3 was good: <span class='line'></span></li><li>Load <b>Back to safe</b> from page 2 until the permanent wiring is done.</li></ol></section>"""
    return "<!doctype html><html lang='en'><meta charset='utf-8'><title>Screen wiring tests</title><style>" + CSS + "</style><body>" + intro + how + "".join(step_page(i) for i in range(5)) + end + "</body></html>"


CSS = """
@page{size:letter;margin:0}*{box-sizing:border-box}body{margin:0;font:12.5px/1.4 Arial,Helvetica,sans-serif;color:#111827;-webkit-print-color-adjust:exact;print-color-adjust:exact}
section{width:8.5in;height:11in;padding:.4in .5in;page-break-after:always;overflow:hidden}section:last-child{page-break-after:auto}
header{display:flex;gap:14px;align-items:center;border-bottom:3px solid #15803d;padding-bottom:8px}header p{margin:2px 0 0;color:#475569;font-size:13px}h1{margin:0;font-size:23px}
.letter{flex:none;width:46px;height:46px;border-radius:50%;background:#15803d;color:#fff;font-size:27px;font-weight:700;display:flex;align-items:center;justify-content:center}
h2{font-size:15px;margin:12px 0 4px;color:#14532d}h2 small{color:#64748b;font-weight:400}p{margin:4px 0}
.off{margin:8px 0 4px;background:#b91c1c;color:#fff;font-weight:700;text-align:center;padding:5px;border-radius:6px;font-size:14px}
.pic svg{width:100%;height:5.0in;display:block}.key{font-size:11.5px;color:#475569;margin:0}.glow{display:inline-block;width:26px;height:10px;background:#fbd38d;border-radius:5px}
.cols{display:grid;grid-template-columns:1.15fr 1fr;gap:20px}ol{margin:4px 0;padding-left:20px}li{margin:3px 0}
.danger{background:#fee2e2;color:#991b1b;font-weight:700;padding:1px 4px}.box{display:inline-block;width:13px;height:13px;border:1.8px solid #111827;border-radius:3px;vertical-align:-2px}
table{border-collapse:collapse;width:100%}td,th{border:1px solid #cbd5e1;padding:4px 7px;text-align:left}th{background:#f1f5f9}
.zoom{margin-top:10px;font-size:11.5px}.zoom caption{font-weight:700;color:#14532d;text-align:left;font-size:13px;padding-bottom:3px}.zoom .empty{color:#94a3b8}.zoom .new{background:#fde68a;font-weight:700}.zoom td{width:46%}
.res .note{width:30%}.res td{padding:6px 7px}.next{margin-top:6px}.rules li{font-size:13.5px;margin:5px 0}
.get td{border:0;border-bottom:1px solid #e2e8f0;vertical-align:middle;padding:6px}.get td:first-child{width:28px}.part{width:60px}.part svg{width:46px;height:46px;display:block}
.side{background:#fef3c7;border:2px solid #f59e0b;border-radius:6px;padding:8px 10px;margin-top:10px;font-size:13.5px}.tip{background:#eff6ff;border-left:4px solid #2563eb;padding:6px 10px;margin:8px 0}.wires td,.wires th{padding:4.5px 6px;font-size:12px}.wires i{display:inline-block;width:20px;height:8px;border-radius:4px}
.cmd td{font:10.5px Menlo,monospace}.cmd th{white-space:nowrap}.grid td{height:46px;width:19%}.grid .l{width:34%}.line{display:inline-block;width:120px;border-bottom:1.5px solid #111827}
"""

if __name__ == "__main__":
    for vcc_right in (False, True):
        use_side(vcc_right)
        pdf = OUT / f"screen-tests-vcc-{'right' if vcc_right else 'left'}.pdf"
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "page.html"
            page.write_text(html())
            subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", page.as_uri()], check=True, capture_output=True)
        print("wrote", pdf)
