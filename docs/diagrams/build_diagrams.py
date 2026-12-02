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

    def capacitor(self, x, y, label, value, side=1):
        self.wire([(x, y), (x, y + 22)], "12v")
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
    s = Svg(1640, 1200)
    s.text(20, 44, "Tree Watering Controller - Wiring Schematic", 26, weight="800")
    s.text(20, 68, "ESP32 DevKitC + ESPHome  ·  12 V pump, low-side MOSFET  ·  rev 3.0", 14, color="#64748b")

    # ---------------- A: Power input
    s.block(20, 90, 500, 390, "Power input", "A")
    s.rect(40, 150, 60, 110, fill="#f1f5f9")
    s.text(70, 142, "J0  DC IN", 12, "middle", "700")
    s.text(70, 200, "12 V", 12, "middle", "600")
    s.text(70, 215, "2 A", 12, "middle", "600")
    s.text(70, 275, "5.5×2.1 jack", 11, "middle", color="#64748b")
    s.pin(100, 170, "+", "right")
    s.pin(100, 240, "−", "right")
    s.wire([(105, 170), (140, 170)], "12v")
    s.fuse(140, 170, "F1  2 A")
    s.wire([(190, 170), (360, 170)], "12v")
    s.dot(240, 170, "12v")
    s.rail(240, 170, "+12V", "12v")
    s.dot(300, 170, "12v")
    s.capacitor(300, 170, "C1", "470 µF 25 V", side=-1)
    s.wire([(105, 240), (120, 240), (120, 250)], "gnd")
    s.gnd(120, 250)
    s.rect(360, 145, 120, 130, fill="#fff7ed", stroke="#e08a00")
    s.text(420, 190, "U1", 14, "middle", "800")
    s.text(420, 208, "Buck 12→5 V", 12, "middle", "600")
    s.text(420, 224, "MP1584 / LM2596", 11, "middle", color="#64748b")
    s.text(420, 240, "set 5.1 V", 11, "middle", "700", "#b45309")
    s.text(368, 166, "IN+", 10, mono=True, color="#64748b")
    s.text(368, 264, "IN−", 10, mono=True, color="#64748b")
    s.text(472, 166, "OUT+", 10, "end", mono=True, color="#64748b")
    s.text(472, 264, "OUT−", 10, "end", mono=True, color="#64748b")
    s.wire([(480, 170), (500, 170)], "5v")
    s.rail(500, 170, "+5V", "5v")
    s.wire([(360, 255), (345, 255), (345, 262)], "gnd")
    s.gnd(345, 262)
    s.wire([(480, 255), (500, 255), (500, 262)], "gnd")
    s.gnd(500, 262)
    notes = [
        "• F1 protects the wiring if the pump stalls or shorts.",
        "• Adjust U1 to 5.1 V BEFORE connecting the ESP32.",
        "• 5 V pump? Use a 5 V 3 A supply, omit U1 and",
        "  bridge +12V → +5V. Everything else is unchanged.",
        "• All grounds are common (star point at U1 OUT−).",
    ]
    for i, n in enumerate(notes):
        s.text(40 + (9 if n.startswith("  ") else 0), 330 + i * 22, n.strip(), 13, color="#334155")

    # ---------------- B: Pump driver
    s.block(570, 90, 500, 390, "Pump driver (low-side switch)", "B")
    x = 800
    s.rail(x, 150, "+12V", "12v")
    s.wire([(x, 150), (x, 182)], "12v")
    s.dot(x, 165, "12v")
    s.pin(x, 182, 1, "left")
    s.motor(x, 222)
    s.pin(x, 262, 2, "left")
    s.wire([(x, 248), (x, 300)], "wire")
    s.dot(x, 290)
    s.text(x + 38, 210, "PUMP", 13, weight="700")
    s.text(x + 38, 226, "12 V DC submersible", 12, color="#475569")
    s.text(x + 38, 242, "via J1 (GX12-2)", 12, color="#475569")
    s.wire([(x, 165), (960, 165)], "12v")
    s.wire([(x, 290), (960, 290)], "wire")
    s.diode_vertical(960, 290, 165)
    s.text(978, 222, "D1", 12, weight="700")
    s.text(978, 237, "1N5819", 12, color="#475569")
    s.text(978, 252, "flyback", 11, color="#64748b", italic=True)
    s.nmos(x, 300, 400, 350, 735)
    s.text(x + 30, 345, "Q1  IRLZ44N", 12, weight="700")
    s.text(x + 30, 360, "logic-level N-MOSFET", 11, color="#475569")
    s.gnd(x, 400)
    s.netflag(600, 350, "PUMP", "right")
    s.text(632, 378, "GPIO25", 10, "middle", "600", "#64748b", mono=True)
    s.wire([(664, 350), (680, 350)], "sig")
    s.resistor(680, 350, 55, label="R1", value="220Ω")
    s.dot(735, 350, "sig")
    s.resistor(735, 350, 50, vertical=True, label="R2", value="10k", label_side=-1)
    s.gnd(735, 400)
    s.text(590, 440, "R2 holds the gate low while the ESP32 boots → pump OFF.", 12, color="#334155")
    s.text(590, 460, "Q1 runs cool below 3 A; add a clip-on heatsink above that.", 12, color="#334155")

    # ---------------- F: Panel I/O
    s.block(1120, 90, 500, 390, "Panel I/O (buzzer, LED, button)", "F")
    # Buzzer
    bx, by = 1300, 275
    s.netflag(1140, by, "BUZZER", "right")
    s.text(1172, by + 26, "GPIO26", 10, "middle", "600", "#64748b", mono=True)
    s.wire([(1204, by), (1225, by)], "sig")
    s.resistor(1225, by, 50, label="R3", value="1k")
    (cx, cy), (ex, ey) = s.npn(1275, by)
    s.text(cx + 14, by + 4, "Q2  S8050", 12, weight="700")
    s.wire([(ex, ey), (ex, ey + 12)], "gnd")
    s.gnd(ex, ey + 12)
    s.rail(cx, 170, "+5V", "5v")
    s.wire([(cx, 170), (cx, 186)], "5v")
    s.rect(cx - 18, 186, 36, 34, fill="#fff", stroke=NET["wire"])
    s.text(cx, 208, "BZ", 12, "middle", "800")
    s.text(cx + 26, 201, "BZ1 active buzzer 5 V", 12, weight="600")
    s.wire([(cx, 220), (cx, cy)], "wire")
    # LED
    s.netflag(1140, 375, "LED", "right")
    s.text(1162, 401, "GPIO14", 10, "middle", "600", "#64748b", mono=True)
    s.wire([(1188, 375), (1225, 375)], "sig")
    s.resistor(1225, 375, 50, label="R4", value="330Ω")
    s.led(1275, 375)
    s.wire([(1315, 375), (1330, 375), (1330, 381)], "gnd")
    s.gnd(1330, 381)
    s.text(1360, 371, "LED1 status (5 mm)", 12, weight="600")
    s.text(1360, 386, "panel mount", 11, color="#64748b")
    # Button
    s.netflag(1140, 440, "BUTTON", "right")
    s.text(1172, 466, "GPIO13", 10, "middle", "600", "#64748b", mono=True)
    s.wire([(1204, 440), (1240, 440)], "sig")
    s.button(1240, 440)
    s.wire([(1300, 440), (1315, 440), (1315, 446)], "gnd")
    s.gnd(1315, 446)
    s.text(1360, 430, "SW1 panel button", 12, weight="600")
    s.text(1360, 445, "tap = mute · hold 3 s = clear", 11, color="#64748b")
    s.text(1360, 460, "internal pull-up", 11, color="#64748b")

    # ---------------- C: ESP32
    s.block(20, 510, 500, 560, "Controller", "C")
    s.rect(165, 570, 190, 430, fill="#f8fafc", stroke="#334155", sw=2.5, rx=8)
    s.text(260, 600, "U2", 15, "middle", "800")
    s.text(260, 618, "ESP32 DevKitC", 13, "middle", "700")
    s.text(260, 634, "WROOM-32", 11, "middle", color="#64748b")
    s.rect(235, 980, 50, 20, fill="#cbd5e1", stroke="#334155", sw=1.5, rx=3)
    s.text(260, 1016, "USB", 10, "middle", "700", "#64748b", mono=True)
    left = [("5V", 670, "+5V", "5v"), ("3V3", 715, "+3V3", "3v3"), ("GND", 760, "GND", "gnd"),
            ("GPIO25", 815, "PUMP", "sig"), ("GPIO26", 855, "BUZZER", "sig"), ("GPIO14", 895, "LED", "sig"), ("GPIO13", 935, "BUTTON", "sig")]
    for name, y, net, col in left:
        s.wire([(125, y), (165, y)], col)
        s.text(172, y + 4, name, 11.5, weight="700", mono=True, color="#334155")
        if col == "gnd":
            s.wire([(125, y), (110, y), (110, y + 6)], "gnd")
            s.gnd(110, y + 6)
        elif col in ("5v", "3v3"):
            s.wire([(125, y), (110, y)], col)
            s.rail(110, y, net, col)
        else:
            s.netflag(125, y, net, "left")
    right = [("GPIO32", 670, "STAND"), ("GPIO34", 715, "RESERVOIR")]
    for name, y, net in right:
        s.wire([(355, y), (395, y)], "sig")
        s.text(348, y + 4, name, 11.5, "end", "700", mono=True, color="#334155")
        s.netflag(395, y, net, "right")
    s.text(40, 1040, "Every pin used is on the LEFT header (USB down):", 12, weight="600", color="#334155")
    s.text(40, 1058, "3V3 EN 36 39 [34] 35 [32] 33 [25] [26] 27 [14] 12 [GND] [13] … [5V]", 11.5, mono=True, color="#475569")

    # ---------------- D: Level sensors
    s.block(570, 510, 500, 560, "Level sensors (CQRobot, 5 V)", "D")
    rows = [
        (640, "S1 TREE STAND", "J2 · existing", "STAND", "GPIO32"),
        (850, "S2 RESERVOIR", "J3 · optional", "RESERVOIR", "GPIO34"),
    ]
    for y, name, conn, net, gpio in rows:
        s.rect(590, y - 42, 150, 96, fill="#f0f9ff", stroke="#0284c7")
        s.text(600, y - 22, name, 11.5, weight="800")
        s.text(600, y - 6, conn, 11, color="#475569", mono=True)
        s.text(600, y + 10, "brn +5V", 10.5, color="#92400e", mono=True)
        s.text(600, y + 24, "yel OUT", 10.5, color="#a16207", mono=True)
        s.text(600, y + 38, "blu GND", 10.5, color="#1d4ed8", mono=True)
        # +5V
        s.wire([(740, y - 30), (765, y - 30), (765, y - 40)], "5v")
        s.rail(765, y - 40, "+5V", "5v")
        # OUT
        s.wire([(740, y), (790, y)], "sig")
        s.resistor(790, y, 54, label="10k", value="")
        s.wire([(844, y), (945, y)], "sig")
        s.dot(885, y, "sig")
        s.resistor(885, y, 44, vertical=True, label="20k", value="", label_side=1)
        s.wire([(885, y + 44), (885, y + 48)], "gnd")
        s.gnd(885, y + 48)
        s.netflag(945, y, net, "right")
        s.text(990, y + 26, gpio, 10, "middle", "600", "#64748b", mono=True)
        # GND
        s.wire([(740, y + 30), (765, y + 30), (765, y + 48)], "gnd")
        s.gnd(765, y + 48)
    s.text(590, 1030, "10k/20k divider: 5 V sensor output → 3.3 V for the ESP32.", 12, color="#334155")
    s.text(590, 1049, "J2/J3 (GX12-3): 1 +5V · 2 GND · 3 OUT", 11.5, mono=True, color="#475569")
    s.text(590, 960, "S2 is the same CQRobot sensor as S1. Without it, set", 12, color="#334155")
    s.text(590, 979, "reservoir_installed: \"false\" in the YAML.", 12, color="#334155")

    # ---------------- E: Notes
    s.block(1120, 510, 500, 560, "Safety without extra sensors", "E")
    prot = [
        "With only the stand sensor, the firmware bounds",
        "every failure mode in software:",
        "",
        "• Max pump run per cycle (default 5 s), stops the",
        "  instant the stand reads full.",
        "• 4 runs in a row without reaching full → LOCKOUT",
        "  (empty bucket, kinked tube, stuck sensor).",
        "• Hourly and daily pump-time caps → LOCKOUT.",
        "• Lockout survives reboot; clear from HA or hold",
        "  the panel button 3 s.",
    ]
    for i, n in enumerate(prot):
        s.text(1140 + (9 if n.startswith("  ") else 0), 575 + i * 21, n.strip(), 12.5, color="#334155")
    s.text(1140, 810, "Design notes", 14, weight="800")
    notes = [
        "• Safety logic runs on the ESP32. Wi-Fi or Home",
        "  Assistant going down never disables a check.",
        "• Set each sensor's MODE wire so OUT is LOW when",
        "  water is present, then set *_inverted: \"true\" in",
        "  the YAML. A cut cable then reads as a safe state.",
        "• Don't plug in USB with 12 V applied unless the",
        "  DevKit has a VBUS diode. Flash over OTA instead.",
        "• Wire: 18 AWG for 12 V and pump, 24 AWG signals.",
    ]
    for i, n in enumerate(notes):
        s.text(1140 + (9 if n.startswith("  ") else 0), 836 + i * 21, n.strip(), 12.5, color="#334155")

    # ---------------- Legend
    lx = 20
    s.text(lx, 1110, "Nets:", 13, weight="700")
    items = [("+12V", "12v"), ("+5V", "5v"), ("+3V3", "3v3"), ("GND", "gnd"), ("Signal", "sig")]
    for i, (lab, n) in enumerate(items):
        x0 = lx + 60 + i * 130
        s.line(x0, 1106, x0 + 40, 1106, NET[n], 3.5)
        s.text(x0 + 48, 1110, lab, 13, mono=True, color=NET[n], weight="700")
    s.netflag(800, 1106, "NET", "right")
    s.text(870, 1110, "= net label: same name connects", 12, color="#475569")
    s.text(20, 1150, "Enclosure bottom face, left→right:  J1 PUMP (GX12-2) · J3 RESERVOIR (GX12-3, optional) · J2 STAND (GX12-3) · J0 DC 12 V",
           12.5, color="#334155", mono=True)
    s.text(20, 1172, "J1 PUMP: 1 +12V · 2 PUMP− (switched)    |    J2 STAND / J3 RESERVOIR: 1 +5V · 2 GND · 3 OUT",
           12.5, color="#334155", mono=True)
    s.save("wiring-schematic.svg", "Tree Watering Controller - Wiring Schematic")


# =====================================================================================
def system_overview():
    s = Svg(1400, 760)
    s.text(30, 46, "Tree Watering System - Overview", 26, weight="800")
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
    s.text(rx0 + 118, 457, "2–5 gal bucket", 11.5, color="#475569")
    s.rect(rx0 + 80, 620, 50, 40, fill="#334155", stroke="#0f172a", rx=6)
    s.text(rx0 + 105, 645, "PUMP", 10, "middle", "800", "#fff")
    s.rect(rx0 + 198, 625, 30, 20, fill="#0284c7", stroke="#075985", sw=1.5, rx=3)
    s.text(rx0 + 236, 633, "S2 RESERVOIR", 11.5, weight="800", color="#075985")
    s.text(rx0 + 236, 647, "optional · refill alert", 11, color="#64748b")
    # Hose
    s.add(f"<path d='M {rx0 + 105} 620 L {rx0 + 105} 360 Q {rx0 + 105} 330 {rx0 + 75} 330 L {tx + 110} 330 Q {tx + 70} 330 {tx + 70} 380 L {tx + 70} 545' "
          f"fill='none' stroke='#2563eb' stroke-width='7' stroke-linecap='round' opacity='0.85'/>")
    s.text(470, 320, "1/4\" vinyl tube, clipped into stand", 12, "middle", color="#1d4ed8", weight="600")

    # ---- Controller
    cx0, cy0 = 880, 380
    s.rect(cx0, cy0, 260, 175, fill="#f1f5f9", stroke="#0f172a", sw=2.5, rx=12)
    s.text(cx0 + 130, cy0 + 28, "CONTROLLER", 15, "middle", "800")
    s.text(cx0 + 130, cy0 + 46, "3D-printed PETG enclosure", 12, "middle", color="#64748b")
    for i, l in enumerate(["ESP32 + ESPHome", "MOSFET pump driver", "12→5 V buck · fuse", "LED · buzzer · button"]):
        s.text(cx0 + 20, cy0 + 75 + i * 21, "• " + l, 13, color="#334155")
    # Connector stubs on bottom
    conns = [("J1", 920), ("J3", 980), ("J2", 1040), ("J0", 1100)]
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
    s.text(1125, 656, "J2 stand sensors", 11.5, color="#334155", weight="700")
    s.text(1125, 672, "J3 reservoir sensor", 11.5, color="#334155", weight="700")
    # PSU
    s.rect(1220, 470, 120, 60, fill="#1f2937", stroke="#0f172a", rx=8)
    s.text(1280, 497, "12 V 2 A", 13, "middle", "800", "#fff")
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
    s.text(1236, 160, "🎄 Tree Watering", 10.5, weight="800", color="#7f1d1d")
    s.text(1236, 178, "Reservoir empty -", 10.5, color="#7f1d1d")
    s.text(1236, 193, "refill the bucket", 10.5, color="#7f1d1d")
    s.rect(1228, 220, 104, 50, fill="#dcfce7", stroke="#16a34a", sw=1.5, rx=8)
    s.text(1236, 240, "Stand OK", 10.5, weight="800", color="#14532d")
    s.text(1236, 257, "1.2 L today", 10.5, color="#14532d")
    s.line(1140, 185, 1210, 185, "#2563eb", 2.5, "6 4")
    s.save("system-overview.svg", "Tree Watering System - Overview")


if __name__ == "__main__":
    wiring_schematic()
    system_overview()
