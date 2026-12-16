#!/usr/bin/env python3
"""Generate the wiring schematic and system overview SVGs.

Run: python3 docs/diagrams/build_diagrams.py
Outputs land next to this script.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent

NET = {
    "12v": "#d1453b",
    "5v": "#e08a00",
    "5vp": "#b4235a",
    "3v3": "#a07c00",
    "gnd": "#3d3d3d",
    "sig": "#2563eb",
    "wire": "#3d3d3d",
}
FONT = "font-family='Inter, Helvetica, Arial, sans-serif'"
MONO = "font-family='JetBrains Mono, Menlo, Consolas, monospace'"


class Svg:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.el = []

    def add(self, s):
        self.el.append(s)

    # ---------- primitives
    def line(self, x1, y1, x2, y2, c=NET["wire"], w=2, dash=None):
        d = f" stroke-dasharray='{dash}'" if dash else ""
        self.add(f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' stroke='{c}' stroke-width='{w}' stroke-linecap='round'{d}/>")

    def wire(self, pts, net="wire", w=2.2):
        p = " ".join(f"{x},{y}" for x, y in pts)
        self.add(f"<polyline points='{p}' fill='none' stroke='{NET[net]}' stroke-width='{w}' stroke-linejoin='round' stroke-linecap='round'/>")

    def dot(self, x, y, net="wire"):
        self.add(f"<circle cx='{x}' cy='{y}' r='4' fill='{NET[net]}'/>")

    def text(self, x, y, s, size=13, anchor="start", weight="400", color="#1f2937", mono=False, italic=False):
        f = MONO if mono else FONT
        st = " font-style='italic'" if italic else ""
        s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.add(f"<text xml:space='preserve' x='{x}' y='{y}' font-size='{size}' text-anchor='{anchor}' font-weight='{weight}' fill='{color}' {f}{st}>{s}</text>")

    def rect(self, x, y, w, h, fill="#fff", stroke="#3d3d3d", sw=2, rx=6, dash=None):
        d = f" stroke-dasharray='{dash}'" if dash else ""
        self.add(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{rx}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}'{d}/>")

    def block(self, x, y, w, h, title, tag):
        self.rect(x, y, w, h, fill="#fbfbfd", stroke="#cbd5e1", sw=1.5, rx=10)
        self.add(f"<rect x='{x}' y='{y}' width='{w}' height='34' rx='10' fill='#eef2f7'/>")
        self.add(f"<rect x='{x}' y='{y + 24}' width='{w}' height='10' fill='#eef2f7'/>")
        self.text(x + 14, y + 23, tag, 13, weight="700", color="#64748b", mono=True)
        self.text(x + 44, y + 23, title, 15, weight="700")

    # ---------- schematic symbols
    def gnd(self, x, y):
        self.line(x, y, x, y + 8, NET["gnd"])
        self.line(x - 12, y + 8, x + 12, y + 8, NET["gnd"], 2.2)
        self.line(x - 7, y + 13, x + 7, y + 13, NET["gnd"], 2)
        self.line(x - 3, y + 18, x + 3, y + 18, NET["gnd"], 2)

    def rail(self, x, y, label, net):
        """Power flag pointing up from (x, y)."""
        c = NET[net]
        self.line(x, y, x, y - 14, c, 2.2)
        self.line(x - 12, y - 14, x + 12, y - 14, c, 3)
        self.text(x, y - 21, label, 12, "middle", "700", c, mono=True)

    def netflag(self, x, y, label, side="left", net="sig"):
        """Net label flag whose tip touches (x, y)."""
        c = NET[net]
        w = 8 * len(label) + 16
        if side == "left":  # flag body extends to the left of the tip
            pts = [(x, y), (x - 10, y - 11), (x - w, y - 11), (x - w, y + 11), (x - 10, y + 11)]
            tx = x - 10 - (w - 10) / 2
        else:
            pts = [(x, y), (x + 10, y - 11), (x + w, y - 11), (x + w, y + 11), (x + 10, y + 11)]
            tx = x + 10 + (w - 10) / 2
        p = " ".join(f"{a},{b}" for a, b in pts)
        self.add(f"<polygon points='{p}' fill='#eff6ff' stroke='{c}' stroke-width='1.5'/>")
        self.text(tx, y + 4.5, label, 11.5, "middle", "600", c, mono=True)

    def resistor(self, x, y, length=60, vertical=False, label="", value="", net="wire", label_side=1):
        c = NET[net]
        lead = (length - 36) / 2
        zig = []
        for i in range(7):
            t = lead + i * 6
            off = 0 if i in (0, 6) else (7 if i % 2 else -7)
            zig.append((t, off))
        zig.append((lead + 36, 0))
        if vertical:
            pts = [(x, y)] + [(x + o, y + t) for t, o in zig] + [(x, y + length)]
            self.wire(pts, net)
            self.text(x + 14 * label_side, y + length / 2 - 2, label, 12, "start" if label_side > 0 else "end", "700")
            self.text(x + 14 * label_side, y + length / 2 + 13, value, 12, "start" if label_side > 0 else "end", color="#475569")
        else:
            pts = [(x, y)] + [(x + t, y + o) for t, o in zig] + [(x + length, y)]
            self.wire(pts, net)
            self.text(x + length / 2, y - 14 * label_side if label_side > 0 else y + 24, f"{label} {value}".strip(), 12, "middle", "600")

    def capacitor(self, x, y, label, value, side=1, net="12v"):
        self.wire([(x, y), (x, y + 22)], net)
        self.line(x - 14, y + 22, x + 14, y + 22, NET["wire"], 3)
        self.line(x - 14, y + 30, x + 14, y + 30, NET["wire"], 3)
        self.wire([(x, y + 30), (x, y + 52)], "gnd")
        self.gnd(x, y + 52)
        a = "start" if side > 0 else "end"
        self.text(x + 20 * side, y + 24, label, 12, a, "700")
        self.text(x + 20 * side, y + 39, value, 12, a, color="#475569")

    def fuse(self, x, y, label):
        self.rect(x, y - 8, 50, 16, fill="#fff", stroke=NET["12v"], sw=2, rx=3)
        self.line(x, y, x + 50, y, NET["12v"], 1.5)
        self.text(x + 25, y - 15, label, 12, "middle", "600")

    def diode_vertical(self, x, y_anode, y_cathode, net="12v"):
        """Diode pointing up (anode bottom, cathode top)."""
        mid = (y_anode + y_cathode) / 2
        self.wire([(x, y_anode), (x, mid + 10)], "wire")
        self.wire([(x, mid - 10), (x, y_cathode)], net)
        self.add(f"<polygon points='{x - 11},{mid + 10} {x + 11},{mid + 10} {x},{mid - 9}' fill='#fff' stroke='{NET['wire']}' stroke-width='2'/>")
        self.line(x - 12, mid - 10, x + 12, mid - 10, NET["wire"], 2.5)

    def motor(self, x, y, r=26):
        self.add(f"<circle cx='{x}' cy='{y}' r='{r}' fill='#fff' stroke='{NET['wire']}' stroke-width='2.2'/>")
        self.text(x, y + 6, "M", 18, "middle", "700")

    def nmos(self, x, y_d, y_s, y_g, gate_x):
        """N-channel MOSFET, drain top at (x, y_d), source bottom (x, y_s), gate from gate_x."""
        ch = x - 12
        g = ch - 8
        self.wire([(gate_x, y_g), (g, y_g)], "sig")
        self.line(g, y_g - 20, g, y_g + 20, NET["wire"], 2.5)
        for a, b in ((y_g - 22, y_g - 10), (y_g - 6, y_g + 6), (y_g + 10, y_g + 22)):
            self.line(ch, a, ch, b, NET["wire"], 3)
        self.wire([(ch, y_g - 16), (x, y_g - 16), (x, y_d)], "wire")
        self.wire([(ch, y_g + 16), (x, y_g + 16), (x, y_s)], "gnd")
        self.wire([(ch, y_g), (x, y_g), (x, y_g + 16)], "wire")
        self.add(f"<polygon points='{ch + 1},{y_g} {ch + 9},{y_g - 5} {ch + 9},{y_g + 5}' fill='{NET['wire']}'/>")
        self.add(f"<circle cx='{x - 6}' cy='{y_g}' r='30' fill='none' stroke='{NET['wire']}' stroke-width='1.5'/>")

    def npn(self, bx, by):
        """NPN with base lead starting at (bx, by). Returns (collector_xy, emitter_xy)."""
        bar = bx + 22
        cx = bx + 44
        self.wire([(bx, by), (bar, by)], "sig")
        self.line(bar, by - 16, bar, by + 16, NET["wire"], 3)
        self.line(bar, by - 7, cx, by - 24, NET["wire"], 2.2)
        self.line(bar, by + 7, cx, by + 24, NET["wire"], 2.2)
        self.add(f"<polygon points='{cx},{by + 24} {cx - 11},{by + 22} {cx - 5},{by + 14}' fill='{NET['wire']}'/>")
        self.add(f"<circle cx='{bar + 8}' cy='{by}' r='26' fill='none' stroke='{NET['wire']}' stroke-width='1.5'/>")
        return (cx, by - 24), (cx, by + 24)

    def led(self, x, y):
        """LED pointing right, anode at x, cathode at x+40."""
        self.add(f"<polygon points='{x + 10},{y - 11} {x + 10},{y + 11} {x + 29},{y}' fill='#fef3c7' stroke='{NET['wire']}' stroke-width='2'/>")
        self.line(x + 30, y - 12, x + 30, y + 12, NET["wire"], 2.5)
        self.line(x, y, x + 10, y, NET["wire"])
        self.line(x + 30, y, x + 40, y, NET["gnd"])
        for dx in (0, 8):
            self.line(x + 18 + dx, y - 15, x + 26 + dx, y - 25, "#e08a00", 1.6)
            self.add(f"<polygon points='{x + 28 + dx},{y - 27} {x + 21 + dx},{y - 24} {x + 26 + dx},{y - 19}' fill='#e08a00'/>")

    def button(self, x, y):
        """Push button between x and x+60."""
        self.line(x, y, x + 15, y, NET["sig"], 2.2)
        self.line(x + 45, y, x + 60, y, NET["gnd"], 2.2)
        self.add(f"<circle cx='{x + 15}' cy='{y}' r='3' fill='#fff' stroke='{NET['wire']}' stroke-width='2'/>")
        self.add(f"<circle cx='{x + 45}' cy='{y}' r='3' fill='#fff' stroke='{NET['wire']}' stroke-width='2'/>")
        self.line(x + 10, y - 12, x + 50, y - 12, NET["wire"], 2.5)
        self.line(x + 30, y - 12, x + 30, y - 24, NET["wire"], 2)
        self.line(x + 22, y - 24, x + 38, y - 24, NET["wire"], 2)

    def pin(self, x, y, num, side="left"):
        self.add(f"<circle cx='{x}' cy='{y}' r='4.5' fill='#fff' stroke='{NET['wire']}' stroke-width='1.8'/>")
        dx = -10 if side == "left" else 10
        self.text(x + dx, y - 7, str(num), 10, "end" if side == "left" else "start", "700", "#64748b", mono=True)

    def save(self, name, title=""):
        body = "\n".join(self.el)
        svg = (
            f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {self.w} {self.h}' width='{self.w}' height='{self.h}'>\n"
            f"<title>{title}</title>\n<rect width='100%' height='100%' fill='#ffffff'/>\n{body}\n</svg>\n"
        )
        (OUT / name).write_text(svg)
        print(f"wrote {OUT / name}")


# =====================================================================================
def wiring_schematic():
    s = Svg(1640, 1250)
    s.text(20, 44, "Thirst-O-Matic - Wiring Schematic", 26, weight="800")
    s.text(20, 68, "ESP32-S3 + ESPHome  ·  isolated pump and logic 5 V rails  ·  4\" color touchscreen  ·  I2S speaker  ·  rev 3.2", 14, color="#64748b")

    def note(x, y, lines, size=12, color="#334155", gap=18):
        for i, n in enumerate(lines):
            s.text(x + (9 if n.startswith("  ") else 0), y + i * gap, n.strip(), size, color=color)

    # ---------------- A: Power
    s.block(20, 90, 500, 420, "Power (two isolated 5 V rails)", "A")
    s.rect(40, 150, 60, 110, fill="#f1f5f9")
    s.text(70, 142, "J0  DC IN", 12, "middle", "700")
    s.text(70, 200, "12 V", 12, "middle", "600")
    s.text(70, 215, "3 A", 12, "middle", "600")
    s.text(70, 276, "5.5×2.1 jack", 11, "middle", color="#64748b")
    s.pin(100, 170, "+", "right")
    s.pin(100, 240, "−", "right")
    s.wire([(105, 170), (125, 170)], "12v")
    s.fuse(125, 170, "F1 2 A")
    s.wire([(175, 170), (215, 170)], "12v")
    s.wire([(215, 165), (215, 285)], "12v")
    s.dot(215, 170, "12v")
    s.wire([(215, 165), (260, 165)], "12v")
    s.wire([(215, 285), (260, 285)], "12v")
    s.wire([(105, 240), (140, 240), (140, 330)], "gnd")
    s.dot(140, 330, "gnd")
    s.gnd(140, 330)
    s.text(150, 352, "star ground", 10.5, color="#64748b", italic=True)
    for y0, tag, sub, net, rail, cap in ((140, "U2 MP1584", "pump rail", "5vp", "+5V_P", "1000 µF 25 V"),
                                        (260, "U3 MP1584", "logic rail", "5v", "+5V", "470 µF 25 V")):
        s.rect(260, y0, 110, 70, fill="#fff7ed", stroke="#e08a00")
        s.text(315, y0 + 30, tag, 11.5, "middle", "800")
        s.text(315, y0 + 46, f"12→5.1 V · {sub}", 10, "middle", color="#64748b")
        s.wire([(260, y0 + 55), (240, y0 + 55), (240, 330), (140, 330)], "gnd")
        s.wire([(370, y0 + 25), (480, y0 + 25)], net)
        s.dot(425, y0 + 25, net)
        s.capacitor(425, y0 + 25, "C" + ("2" if net == "5vp" else "3"), cap, side=1, net=net)
        s.rail(480, y0 + 25, rail, net)
    s.dot(240, 330, "gnd")
    # D2 crowbar: reverse-biased across the input after F1; a reversed plug blows the fuse
    s.dot(193, 170, "12v")
    s.diode_vertical(193, 330, 170, net="12v")
    s.dot(193, 330, "gnd")
    s.text(179, 236, "D2", 11.5, "end", "800")
    s.text(179, 250, "1N5822", 10, "end", color="#64748b")
    s.text(179, 263, "crowbar", 10, "end", color="#64748b")
    note(40, 400, [
        "• The pump gets its own converter. Its start-up surge",
        "  can't sag the ESP32 rail (last year's failure).",
        "• Grounds join only at J0. Pump current never flows",
        "  through the logic ground wiring.",
        "• Set U2 and U3 to 5.1 V BEFORE connecting anything.",
        "• D2: a reversed plug shorts through D2 and blows F1",
        "  instead of the bucks. Does nothing when wired right.",
    ])

    # ---------------- B: Pump driver
    s.block(570, 90, 500, 420, "Pump driver (relay on the pump rail)", "B")
    s.rect(700, 150, 120, 180, fill="#eff6ff", stroke="#2563eb")
    s.text(760, 236, "K1", 14, "middle", "800")
    s.text(760, 252, "AEDIKO 5 V", 11, "middle", "600")
    s.text(760, 266, "opto relay", 11, "middle", color="#475569")
    s.text(760, 316, "jumper: H", 11, "middle", "700", "#b45309")
    for y, n in ((180, "VCC"), (230, "GND"), (290, "IN")):
        s.text(708, y + 4, n, 10, mono=True, color="#64748b")
    for y, n in ((180, "COM"), (230, "NO"), (290, "NC")):
        s.text(812, y + 4, n, 10, "end", mono=True, color="#64748b")
    s.wire([(700, 180), (660, 180)], "5vp")
    s.rail(660, 180, "+5V_P", "5vp")
    s.wire([(700, 230), (660, 230), (660, 238)], "gnd")
    s.gnd(660, 238)
    s.netflag(600, 290, "PUMP", "right")
    s.text(624, 316, "GPIO4", 10, "middle", "600", "#64748b", mono=True)
    s.wire([(648, 290), (700, 290)], "sig")
    s.wire([(820, 180), (900, 180)], "5vp")
    s.rail(900, 180, "+5V_P", "5vp")
    s.wire([(820, 230), (960, 230), (960, 254)], "5vp")
    s.dot(960, 240, "5vp")
    s.motor(960, 280)
    s.wire([(960, 306), (960, 342)], "gnd")
    s.dot(960, 330, "gnd")
    s.gnd(960, 342)
    s.wire([(960, 240), (1030, 240)], "5vp")
    s.wire([(960, 330), (1030, 330)], "gnd")
    s.diode_vertical(1030, 330, 240, net="5vp")
    s.text(850, 284, "M1 pump", 12, weight="700")
    s.text(850, 299, "via J1", 11, color="#475569")
    s.text(985, 378, "D1 1N4007", 11.5, weight="700")
    note(590, 410, [
        "• Coil and pump both run from +5V_P. The ESP32 only",
        "  lights the relay's opto LED (a few mA).",
        "• GPIO HIGH = pump ON. Reset/boot = LOW = OFF.",
        "• D1 at the box end of J1 soaks the motor's turn-off spike.",
    ])

    # ---------------- F: Display
    s.block(1120, 90, 500, 420, "Touchscreen (4.0\" ST7796S + FT6336U)", "F")
    bx0, bx1 = 1200, 1330
    s.rect(bx0, 146, bx1 - bx0, 322, fill="#eef2ff", stroke="#4f46e5")
    s.text((bx0 + bx1) / 2, 142, "DSP1", 12, "middle", "800")
    rows = [("VCC", "5v"), ("GND", "gnd"), ("LCD_CS", "CS"), ("LCD_RST", "RST"), ("LCD_RS", "DC"),
            ("SDI", "MOSI"), ("SCK", "SCK"), ("LED", "BL"), ("SDO", "nc"), ("CTP_SCL", "SCL"),
            ("CTP_RST", "TRST"), ("CTP_SDA", "SDA"), ("CTP_INT", "nc"), ("SD_CS", "nc")]
    for i, (pn, net) in enumerate(rows):
        y = 164 + i * 22
        s.text(bx0 + 6, y + 4, pn, 10, mono=True, color="#475569")
        if net == "gnd":
            s.wire([(bx0, y), (1180, y)], "gnd")
            s.text(1176, y + 4, "GND", 10, "end", "700", NET["gnd"], mono=True)
        elif net == "5v":
            s.wire([(bx0, y), (1180, y)], "5v")
            s.text(1176, y + 4, "+5V", 10, "end", "700", NET["5v"], mono=True)
        elif net == "nc":
            s.text(1192, y + 4, "nc", 10, "end", "600", "#94a3b8", mono=True)
        else:
            s.wire([(bx0, y), (1180, y)], "sig")
            s.netflag(1180, y, net, "left")
    note(1350, 176, [
        "SPI 80 MHz on the S3's native",
        "FSPI pins (GPIO 10-12).",
        "Touch: I2C 0x38, polled",
        "(CTP_INT not needed).",
        "Module has its own 3.3 V",
        "regulator, LVC245 level",
        "shifter and backlight",
        "transistor: no extra parts.",
        "LED = PWM dimming (GPIO14).",
        "SD slot unused.",
        "Best view: 12 o'clock",
        "(from above).",
    ], 11, "#475569", 16)

    # ---------------- C: ESP32-S3
    s.block(20, 540, 500, 600, "Controller", "C")
    # U1's screw-terminal breakout (dashed) around the S3: every pin wire ends at one of its screws
    s.rect(140, 578, 240, 520, fill="#eff6ff", stroke="#2563eb", sw=1.8, rx=10, dash="7 4")
    s.text(260, 1092, "screw-terminal breakout", 10.5, "middle", "700", "#1d4ed8")
    s.rect(165, 590, 190, 470, fill="#f8fafc", stroke="#334155", sw=2.5, rx=8)
    s.text(260, 620, "U1", 15, "middle", "800")
    s.text(260, 638, "ESP32-S3 N16R8", 13, "middle", "700")
    s.text(260, 654, "Lonely Binary", 11, "middle", color="#64748b")
    s.rect(235, 1040, 50, 20, fill="#cbd5e1", stroke="#334155", sw=1.5, rx=3)
    s.text(260, 1076, "USB-C", 10, "middle", "700", "#64748b", mono=True)
    left = [("5V", "+5V", "5v"), ("3V3", "+3V3", "5v"), ("GND", "GND", "gnd"), ("GPIO4", "PUMP", "sig"), ("GPIO15", "LED", "sig"),
            ("GPIO16", "BUTTON", "sig"), ("GPIO38", "BCLK", "sig"), ("GPIO39", "LRC", "sig"), ("GPIO40", "DIN", "sig")]
    for i, (name, net, col) in enumerate(left):
        y = 700 + i * 40
        s.wire([(125, y), (165, y)], col)
        s.add(f"<circle cx='140' cy='{y}' r='4.5' fill='#fff' stroke='#1d4ed8' stroke-width='1.6'/>")
        s.text(172, y + 4, name, 11.5, weight="700", mono=True, color="#334155")
        if col == "gnd":
            s.wire([(125, y), (110, y), (110, y + 6)], "gnd")
            s.gnd(110, y + 6)
        elif col == "5v":
            s.wire([(125, y), (110, y)], col)
            s.rail(110, y, net, col)
        else:
            s.netflag(125, y, net, "left")
    right = [("GPIO1", "VMON"), ("GPIO5", "STAND"), ("GPIO6", "BUCKET"), ("GPIO7", "LEAK"), ("GPIO8", "RST"), ("GPIO9", "DC"), ("GPIO10", "CS"),
             ("GPIO11", "MOSI"), ("GPIO12", "SCK"), ("GPIO14", "BL"), ("GPIO17", "SDA"), ("GPIO18", "SCL"),
             ("GPIO21", "TRST")]
    for i, (name, net) in enumerate(right):
        y = 672 + i * 30
        s.wire([(355, y), (390, y)], "sig")
        s.add(f"<circle cx='380' cy='{y}' r='4.5' fill='#fff' stroke='#1d4ed8' stroke-width='1.6'/>")
        s.text(348, y + 4, name, 11.5, "end", "700", mono=True, color="#334155")
        s.netflag(390, y, net, "right")
    note(40, 1114, ["Dashed box: the S3 plugs into its screw-terminal breakout; each ○ is a screw.",
                    "Every wire ends under a screw. No soldering on the S3. Mounting: s3-hookup.svg."], 11.5, "#475569", 17)

    # ---------------- D: Level sensors
    s.block(570, 540, 500, 600, "Sensors + 5 V monitor", "D")
    for y, name, conn, net, gpio, ra, rb in ((648, "S1 TREE STAND", "existing · J2", "STAND", "GPIO5", "R1", "R2"),
                                            (790, "S2 BUCKET", "2nd CQRobot · J3", "BUCKET", "GPIO6 (ADC)", "R3", "R4")):
        s.rect(590, y - 42, 150, 96, fill="#f0f9ff", stroke="#0284c7")
        s.text(600, y - 22, name, 11.5, weight="800")
        s.text(600, y - 6, conn, 11, color="#475569", mono=True)
        s.text(600, y + 10, "brn +5V", 10.5, color="#92400e", mono=True)
        s.text(600, y + 24, "yel OUT", 10.5, color="#a16207", mono=True)
        s.text(600, y + 38, "blu GND", 10.5, color="#1d4ed8", mono=True)
        s.wire([(740, y - 30), (765, y - 30), (765, y - 40)], "5v")
        s.rail(765, y - 40, "+5V", "5v")
        s.wire([(740, y), (790, y)], "sig")
        s.resistor(790, y, 54, label=ra, value="4.7k")
        s.wire([(844, y), (945, y)], "sig")
        s.dot(885, y, "sig")
        s.resistor(885, y, 44, vertical=True, label=rb, value="10k", label_side=1)
        s.wire([(885, y + 44), (885, y + 48)], "gnd")
        s.gnd(885, y + 48)
        s.netflag(945, y, net, "right")
        s.text(990, y + 26, gpio, 10, "middle", "600", "#64748b", mono=True)
        s.wire([(740, y + 30), (765, y + 30), (765, y + 48)], "gnd")
        s.gnd(765, y + 48)
    # Leak probe: kit capacitive soil probe on 3V3, straight to the S3 (no divider)
    y = 932
    s.rect(590, y - 42, 150, 96, fill="#fef2f2", stroke="#dc2626")
    s.text(600, y - 22, "LK1 LEAK PROBE", 11.5, weight="800")
    s.text(600, y - 6, "kit soil probe · J5", 11, color="#475569", mono=True)
    s.text(600, y + 10, "VCC  3V3", 10.5, color="#92400e", mono=True)
    s.text(600, y + 24, "AOUT", 10.5, color="#a16207", mono=True)
    s.text(600, y + 38, "GND", 10.5, color="#1d4ed8", mono=True)
    s.wire([(740, y - 30), (765, y - 30), (765, y - 40)], "5v")
    s.rail(765, y - 40, "+3V3", "5v")
    s.wire([(740, y), (945, y)], "sig")
    s.dot(885, y, "sig")
    s.resistor(885, y, 44, vertical=True, label="R5", value="100k", label_side=1)
    s.wire([(885, y + 44), (885, y + 48)], "gnd")
    s.gnd(885, y + 48)
    s.netflag(945, y, "LEAK", "right")
    s.text(990, y + 26, "GPIO7 (ADC)", 10, "middle", "600", "#64748b", mono=True)
    s.wire([(740, y + 30), (765, y + 30), (765, y + 48)], "gnd")
    s.gnd(765, y + 48)
    # 5 V logic-rail monitor: 10k/10k at the S3 terminal -> GPIO1
    y = 1030
    s.text(600, y - 14, "5 V RAIL MONITOR", 11.5, weight="800")
    s.text(600, y + 2, "at the S3 terminal", 11, color="#475569", mono=True)
    s.rail(815, y - 20, "+5V", "5v")
    s.wire([(815, y - 20), (815, y)], "5v")
    s.resistor(815, y, 44, label="R8", value="10k")
    s.wire([(859, y), (945, y)], "sig")
    s.dot(895, y, "sig")
    s.resistor(895, y, 22, vertical=True, label="R9", value="10k", label_side=1)
    s.wire([(895, y + 22), (895, y + 26)], "gnd")
    s.gnd(895, y + 26)
    s.netflag(945, y, "VMON", "right")
    s.text(990, y + 26, "GPIO1 (ADC)", 10, "middle", "600", "#64748b", mono=True)
    note(590, 1100, [
        "• S1/S2: 5 V → 3.4 V dividers. LK1 on 3V3; R5 = unplugged reads \"leak\".",
        "• R8/R9 halve +5V: rail voltage, noise, lowest dip at each pump",
        "  start (event below 4.6 V).",
    ], 11, gap=15)

    # ---------------- E: Audio + panel
    s.block(1120, 540, 500, 600, "Audio, LED, button", "E")
    ax0 = 1240
    s.rect(ax0, 600, 120, 150, fill="#fdf4ff", stroke="#a21caf")
    s.text(ax0 + 60, 592, "U4 MAX98357A", 12, "middle", "800")
    for i, (pn, net, col) in enumerate((("VIN", "+5V", "5v"), ("GND", "GND", "gnd"), ("BCLK", "BCLK", "sig"),
                                        ("LRC", "LRC", "sig"), ("DIN", "DIN", "sig"))):
        y = 620 + i * 27
        s.text(ax0 + 6, y + 4, pn, 10, mono=True, color="#475569")
        if col == "sig":
            s.wire([(ax0, y), (1215, y)], "sig")
            s.netflag(1215, y, net, "left")
        else:
            s.wire([(ax0, y), (1200, y)], col)
            s.text(1196, y + 4, net, 10, "end", "700", NET[col], mono=True)
    s.text(ax0 + 114, 660, "OUT+", 10, "end", mono=True, color="#475569")
    s.text(ax0 + 114, 700, "OUT−", 10, "end", mono=True, color="#475569")
    s.wire([(ax0 + 120, 656), (1440, 656)], "wire")
    s.wire([(ax0 + 120, 696), (1440, 696)], "wire")
    s.rect(1440, 640, 40, 72, fill="#f1f5f9")
    s.text(1460, 632, "J4", 11, "middle", "800", mono=True)
    s.wire([(1480, 656), (1510, 656)], "wire")
    s.wire([(1480, 696), (1510, 696)], "wire")
    s.add("<polygon points='1510,646 1524,646 1544,626 1544,726 1524,706 1510,706' fill='#fff' stroke='#3d3d3d' stroke-width='2'/>")
    s.text(1500, 750, "LS1 Dayton DMA105-8", 11.5, "middle", "700")
    s.text(1500, 765, "4\" 8 Ω · speaker box", 10.5, "middle", color="#64748b")
    s.text(1140, 790, "SD and GAIN unconnected: on, mono, 9 dB. ~1.4 W into 8 Ω.", 11, color="#475569")
    # LED
    s.netflag(1140, 850, "LED", "right")
    s.text(1162, 876, "GPIO15", 10, "middle", "600", "#64748b", mono=True)
    s.wire([(1188, 850), (1225, 850)], "sig")
    s.resistor(1225, 850, 50, label="R6", value="220Ω")
    s.led(1275, 850)
    s.wire([(1315, 850), (1330, 850), (1330, 856)], "gnd")
    s.gnd(1330, 856)
    s.text(1370, 846, "LED1 status (5 mm, lid)", 12, weight="600")
    s.text(1370, 861, "pulse OK · solid pumping · blink fault", 10.5, color="#64748b")
    # Button
    s.netflag(1140, 930, "BUTTON", "right")
    s.text(1172, 956, "GPIO16", 10, "middle", "600", "#64748b", mono=True)
    s.wire([(1204, 930), (1240, 930)], "sig")
    s.button(1240, 930)
    s.wire([(1300, 930), (1315, 930), (1315, 936)], "gnd")
    s.gnd(1315, 936)
    s.text(1370, 920, "SW1 6x6 tact + printed cap", 12, weight="600")
    s.text(1370, 935, "tap = next screen / wake", 10.5, color="#64748b")
    s.text(1370, 950, "hold 3 s = clear lockout", 10.5, color="#64748b")
    note(1140, 1010, [
        "• Safety logic runs on the ESP32: max run, no-progress",
        "  lockout, hourly/daily caps. Wi-Fi or HA down never",
        "  disables a check. Lockouts survive reboot.",
        "• Control + alerts: Home Assistant on the Beelink.",
    ], 11.5)

    # ---------------- Legend
    s.text(20, 1175, "Nets:", 13, weight="700")
    for i, (lab, n) in enumerate((("+12V", "12v"), ("+5V_P pump", "5vp"), ("+5V logic", "5v"), ("GND", "gnd"), ("Signal", "sig"))):
        x0 = 80 + i * 160
        s.line(x0, 1171, x0 + 40, 1171, NET[n], 3.5)
        s.text(x0 + 48, 1175, lab, 13, mono=True, color=NET[n], weight="700")
    s.netflag(900, 1171, "NET", "right")
    s.text(970, 1175, "= net label: same name connects", 12, color="#475569")
    s.text(20, 1205, "Bottom wall, left→right:  J1 PUMP (GX12-2) · J5 LEAK (GX12-3) · J2 STAND (GX12-3) · J3 BUCKET (GX12-3) · J4 SPEAKER (GX12-2) · J0 DC 12 V",
           12.5, color="#334155", mono=True)
    s.text(20, 1227, "J1: 1 +5V_P(switched) 2 GND  |  J2/J3: 1 +5V 2 GND 3 OUT  |  J5: 1 +3V3 2 GND 3 OUT  |  J4: 1 SPK+ 2 SPK−",
           12.5, color="#334155", mono=True)
    s.save("wiring-schematic.svg", "Thirst-O-Matic - Wiring Schematic")


# =====================================================================================
def system_overview():
    s = Svg(1400, 760)
    s.text(30, 46, "Thirst-O-Matic - System Overview", 26, weight="800")
    s.text(30, 70, "Reservoir pump keeps the tree stand topped up. Safety logic on-device; Home Assistant for alerts and history.", 14, color="#64748b")

    # Floor
    s.line(30, 690, 1370, 690, "#cbd5e1", 2)

    # ---- Tree + stand
    tx = 260
    for i, (w, y) in enumerate([(90, 175), (140, 255), (190, 340), (240, 435)]):
        s.add(f"<polygon points='{tx},{y - 70} {tx - w / 2},{y + 30} {tx + w / 2},{y + 30}' fill='{['#166534', '#15803d', '#16a34a', '#15803d'][i]}'/>")
    s.add(f"<polygon points='{tx},{84} {tx + 10},{108} {tx - 10},{108}' fill='#facc15'/>")
    for ox, oy, c in [(-30, 225, "#ef4444"), (35, 310, "#3b82f6"), (-60, 400, "#eab308"), (55, 430, "#ef4444"), (5, 360, "#eab308")]:
        s.add(f"<circle cx='{tx + ox}' cy='{oy}' r='8' fill='{c}'/>")
    s.rect(tx - 12, 465, 24, 105, fill="#78350f", stroke="#78350f", rx=2)
    # Stand bowl
    s.add(f"<path d='M {tx - 110} 520 L {tx + 110} 520 L {tx + 90} 640 L {tx - 90} 640 Z' fill='#e2e8f0' stroke='#475569' stroke-width='2.5'/>")
    s.add(f"<path d='M {tx - 104} 555 L {tx + 104} 555 L {tx + 90} 640 L {tx - 90} 640 Z' fill='#93c5fd' opacity='0.8'/>")
    s.rect(tx - 12, 520, 24, 115, fill="#78350f", stroke="#78350f", rx=2)
    s.text(tx + 20, 625, "TREE STAND", 12, weight="800", color="#1e3a8a")
    # Drip tray
    s.rect(tx - 150, 648, 300, 22, fill="#f1f5f9", stroke="#475569", sw=2, rx=4)
    s.text(tx + 160, 664, "drip tray", 12, color="#475569")
    # Sensors on stand wall (contactless, stuck to outside)
    for y, lab, sub in [(585, "S1 STAND LEVEL", "triggers refill")]:
        s.rect(tx - 140, y - 10, 30, 20, fill="#0284c7", stroke="#075985", sw=1.5, rx=3)
        s.text(tx - 150, y - 2, lab, 11.5, "end", "800", "#075985")
        s.text(tx - 150, y + 12, sub, 11, "end", color="#64748b")

    # ---- Reservoir
    rx0, ry0 = 560, 400
    s.add(f"<path d='M {rx0} {ry0} L {rx0 + 200} {ry0} L {rx0 + 185} 670 L {rx0 + 15} 670 Z' fill='#f8fafc' stroke='#475569' stroke-width='2.5'/>")
    s.add(f"<path d='M {rx0 + 6} 470 L {rx0 + 194} 470 L {rx0 + 185} 670 L {rx0 + 15} 670 Z' fill='#93c5fd' opacity='0.8'/>")
    s.text(rx0 + 118, 440, "RESERVOIR", 13, weight="800")
    s.text(rx0 + 118, 457, "5 gal bucket", 11.5, color="#475569")
    s.rect(rx0 + 80, 620, 50, 40, fill="#334155", stroke="#0f172a", rx=6)
    s.text(rx0 + 105, 645, "PUMP", 10, "middle", "800", "#fff")
    s.rect(rx0 + 198, 625, 30, 20, fill="#0284c7", stroke="#075985", sw=1.5, rx=3)
    s.text(rx0 + 236, 633, "S2 RESERVOIR", 11.5, weight="800", color="#075985")
    s.text(rx0 + 236, 647, "2nd CQRobot · refill alert", 11, color="#64748b")
    # Hose
    s.add(f"<path d='M {rx0 + 105} 620 L {rx0 + 105} 360 Q {rx0 + 105} 330 {rx0 + 75} 330 L {tx + 110} 330 Q {tx + 70} 330 {tx + 70} 380 L {tx + 70} 545' "
          f"fill='none' stroke='#2563eb' stroke-width='7' stroke-linecap='round' opacity='0.85'/>")
    s.text(470, 320, "kit vinyl tube, clipped into stand", 12, "middle", color="#1d4ed8", weight="600")

    # ---- Controller
    cx0, cy0 = 880, 380
    s.rect(cx0, cy0, 260, 175, fill="#f1f5f9", stroke="#0f172a", sw=2.5, rx=12)
    s.text(cx0 + 130, cy0 + 28, "CONTROLLER", 15, "middle", "800")
    s.text(cx0 + 130, cy0 + 46, "3D-printed PLA enclosure", 12, "middle", color="#64748b")
    for i, l in enumerate(["ESP32-S3 on screw-terminal board", "4\" color touchscreen", "isolated pump / logic 5 V", "relay pump driver"]):
        s.text(cx0 + 20, cy0 + 75 + i * 21, "• " + l, 13, color="#334155")
    # Connector stubs on bottom
    conns = [("J1", 920), ("J3", 980), ("J2", 1040), ("J4", 1070), ("J0", 1100)]
    for lab, x in conns:
        s.rect(x - 11, cy0 + 175, 22, 14, fill="#94a3b8", stroke="#334155", sw=1.5, rx=2)
        s.text(x, cy0 + 205, lab, 11, "middle", "800", mono=True)
    # Cables (dashed)
    def cable(pts, color="#475569"):
        p = " ".join(f"{x},{y}" for x, y in pts)
        s.add(f"<polyline points='{p}' fill='none' stroke='{color}' stroke-width='2.5' stroke-dasharray='7 5' stroke-linejoin='round'/>")
    cable([(920, 589), (920, 605), (rx0 + 130, 605), (rx0 + 130, 620)], "#d1453b")
    cable([(980, 589), (980, 705), (rx0 + 213, 705), (rx0 + 213, 645)])
    cable([(1040, 589), (1040, 725), (tx - 125, 725), (tx - 125, 595)])
    s.text(1125, 640, "J1 pump", 11.5, color="#b91c1c", weight="700")
    s.text(1125, 656, "J2 stand sensor", 11.5, color="#334155", weight="700")
    s.text(1125, 672, "J3 bucket sensor", 11.5, color="#334155", weight="700")
    s.text(1125, 688, "J4 speaker box", 11.5, color="#334155", weight="700")
    # PSU
    s.rect(1220, 470, 120, 60, fill="#1f2937", stroke="#0f172a", rx=8)
    s.text(1280, 497, "12 V 3 A", 13, "middle", "800", "#fff")
    s.text(1280, 515, "PSU brick", 11, "middle", color="#cbd5e1")
    cable([(1100, 589), (1100, 610), (1280, 610), (1280, 530)], "#d1453b")
    s.text(1288, 590, "J0", 11, weight="800", mono=True, color="#b91c1c")

    # ---- Wi-Fi / HA / phone
    for r in (18, 32, 46):
        s.add(f"<path d='M {1010 - r * 0.7} {340 - r * 0.7} A {r} {r} 0 0 1 {1010 + r * 0.7} {340 - r * 0.7}' fill='none' stroke='#2563eb' stroke-width='3' stroke-linecap='round'/>")
    s.add("<circle cx='1010' cy='342' r='4' fill='#2563eb'/>")
    s.text(965, 352, "Wi-Fi · ESPHome API (encrypted)", 12, "end", color="#1d4ed8", weight="600")
    s.rect(880, 110, 260, 150, fill="#eff6ff", stroke="#2563eb", sw=2, rx=12)
    s.text(1010, 140, "HOME ASSISTANT", 15, "middle", "800", "#1e3a8a")
    for i, l in enumerate(["Dashboard: level, runs, water used", "Tune limits from the UI", "Alerts: lockout, refill bucket",
                           "History + energy-style water stats"]):
        s.text(898, 168 + i * 22, "• " + l, 12.5, color="#1e3a8a")
    s.line(1010, 260, 1010, 290, "#2563eb", 2.5, "6 4")
    # Phone
    s.rect(1210, 100, 140, 250, fill="#0f172a", stroke="#0f172a", rx=22)
    s.rect(1220, 125, 120, 200, fill="#f8fafc", stroke="#f8fafc", rx=6)
    s.rect(1228, 140, 104, 70, fill="#fee2e2", stroke="#ef4444", sw=1.5, rx=8)
    s.text(1236, 160, "🎄 Thirst-O-Matic", 10.5, weight="800", color="#7f1d1d")
    s.text(1236, 178, "Reservoir empty -", 10.5, color="#7f1d1d")
    s.text(1236, 193, "refill the bucket", 10.5, color="#7f1d1d")
    s.rect(1228, 220, 104, 50, fill="#dcfce7", stroke="#16a34a", sw=1.5, rx=8)
    s.text(1236, 240, "Stand OK", 10.5, weight="800", color="#14532d")
    s.text(1236, 257, "1.2 L today", 10.5, color="#14532d")
    s.line(1140, 185, 1210, 185, "#2563eb", 2.5, "6 4")
    s.save("system-overview.svg", "Thirst-O-Matic - System Overview")


if __name__ == "__main__":
    wiring_schematic()
    system_overview()
