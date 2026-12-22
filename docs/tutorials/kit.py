"""Shared parts for the step-by-step tutorials: page layout, PDF output and the drawings used on many pages.

The look follows the buck carrier bench sheet: one step per US Letter page, a picture, then tick boxes.
"""
import base64
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent
ROOT = DOCS.parent
sys.path.insert(0, str(DOCS / "diagrams"))
from build_boards import COL, Perf, Svg  # noqa: E402,F401

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

RED, BLK, ORG, GRN, GREY, BLUE, PURP, YEL = "#dc2626", "#111827", "#c2570c", "#16a34a", "#64748b", "#2563eb", "#7c3aed", "#ca8a04"
TEAL, PINK, BRN = "#0891b2", "#db2777", "#92400e"
HL = "#facc15"                       # highlight: what this step adds

BOX = "<span class='box'></span>"


# ------------------------------------------------------------------ svg basics

def new_svg(w, h):
    s = Svg(w, h)
    s.markup = lambda: f"<svg viewBox='0 0 {w} {h}' xmlns='http://www.w3.org/2000/svg'>" + "".join(s.el) + "</svg>"
    return s


def wire(s, pts, color, w=5):
    s.line(pts, "#ffffff", w=w + 4)
    s.line(pts, color, w=w)


def lines(s, x, y, rows, size=13, anchor="start", weight="400", color=BLK, gap=None):
    """Several lines of text. A row starting with '*' is bold."""
    gap = gap or size + 4
    for i, r in enumerate(rows):
        bold = r.startswith("*")
        s.text(x, y + i * gap, r.lstrip("*"), size, anchor, "800" if bold else weight, color)


def arrow(s, a, b, color=GREY, w=2.5):
    (x1, y1), (x2, y2) = a, b
    s.line([a, b], color, w=w)
    n = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5 or 1
    ux, uy = (x2 - x1) / n, (y2 - y1) / n
    px, py = -uy, ux
    tip = [(x2, y2), (x2 - ux * 13 + px * 7, y2 - uy * 13 + py * 7), (x2 - ux * 13 - px * 7, y2 - uy * 13 - py * 7)]
    s.add("<polygon points='" + " ".join(f"{x},{y}" for x, y in tip) + f"' fill='{color}'/>")


def callout(s, at, to, text, color=BLK, size=13, anchor="start"):
    """A leader line from a point on the picture to a label."""
    s.line([at, to], GREY, w=1.5)
    s.circle(*at, 3, fill=BLK)
    rows = text if isinstance(text, (list, tuple)) else [text]
    dx = 6 if anchor == "start" else -6
    lines(s, to[0] + dx, to[1] + 4, rows, size, anchor, "700", color)


def block(s, x, y, w, h, title, sub=None, fill="#e2e8f0", stroke="#334155", tc=BLK, size=15):
    s.rect(x, y, w, h, fill=fill, stroke=stroke, sw=2, rx=8)
    s.text(x + w / 2, y + h / 2 + (-3 if sub else 5), title, size, "middle", "800", tc)
    if sub:
        s.text(x + w / 2, y + h / 2 + 15, sub, 11.5, "middle", "600", GREY if tc == BLK else tc)


def screws(s, x, y, names, vertical=False, pitch=32, body="#3b82f6", side=None, colors=None, size=11.5):
    """A row of screw terminals. Returns {name: (x, y)} of each screw head. side: where the names go."""
    n = len(names)
    pts = {}
    if vertical:
        s.rect(x - 15, y - pitch / 2, 30, n * pitch, fill=body, stroke="#1e3a8a", sw=1.5, rx=4)
    else:
        s.rect(x - pitch / 2, y - 15, n * pitch, 30, fill=body, stroke="#1e3a8a", sw=1.5, rx=4)
    side = side or ("left" if vertical else "up")
    for i, nm in enumerate(names):
        cx, cy = (x, y + i * pitch) if vertical else (x + i * pitch, y)
        s.circle(cx, cy, 9.5, fill="#f1f5f9", stroke="#1e293b", sw=1.5)
        s.line([(cx - 5, cy - 5), (cx + 5, cy + 5)], "#1e293b", w=2)
        c = (colors or {}).get(nm, BLK)
        if side == "up":
            s.text(cx, cy - 21, nm, size, "middle", "800", c)
        elif side == "down":
            s.text(cx, cy + 31, nm, size, "middle", "800", c)
        elif side == "left":
            s.text(cx - 21, cy + 4, nm, size, "end", "800", c)
        else:
            s.text(cx + 21, cy + 4, nm, size, "start", "800", c)
        key = nm
        while key in pts:
            key += "'"
        pts[key] = (cx, cy)
    return pts


def meter(s, x, y, reading, mode="DC volts"):
    s.rect(x, y, 130, 180, fill="#facc15", stroke="#713f12", sw=2, rx=14)
    s.rect(x + 14, y + 14, 102, 50, fill="#d9f99d", stroke="#365314", sw=1.5, rx=4)
    s.text(x + 65, y + 48, reading, 25 if len(reading) < 7 else 18, "middle", "700", mono=True)
    s.text(x + 65, y + 82, mode, 12.5, "middle", "700")
    s.circle(x + 65, y + 112, 22, fill="#1f2937")
    s.line([(x + 65, y + 112), (x + 65, y + 95)], "#ffffff", w=4)
    for dx, c, n in ((38, BLK, "COM"), (92, RED, "V")):
        s.circle(x + dx, y + 158, 8, fill=c, stroke="#ffffff", sw=2)
        s.text(x + dx, y + 146, n, 10, "middle", "700")
    return (x + 92, y + 158), (x + 38, y + 158)       # red, black sockets


def probe(s, pts, color):
    """A meter lead; its last point is where the tip touches."""
    wire(s, pts, color, 4)
    (x1, y1), (x2, y2) = pts[-2:]
    n = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5
    ux, uy = (x2 - x1) / n, (y2 - y1) / n
    s.line([(x2 - ux * 44, y2 - uy * 44), (x2 - ux * 13, y2 - uy * 13)], color, w=11)
    s.line([(x2 - ux * 12, y2 - uy * 12), (x2, y2)], "#94a3b8", w=4)


BANDS = {"4.7k": ["#eab308", "#7c3aed", "#dc2626", "#b8860b"], "10k": ["#78350f", "#111827", "#f97316", "#b8860b"],
         "100k": ["#78350f", "#111827", "#eab308", "#b8860b"], "220": ["#dc2626", "#dc2626", "#78350f", "#b8860b"]}


def resistor(s, x, y, value, label=None, vertical=False, L=56):
    """A through-hole resistor with legs, centred on (x, y). Returns its two leg ends."""
    bands = BANDS[value]
    if vertical:
        s.line([(x, y - L), (x, y + L)], "#94a3b8", w=3)
        s.rect(x - 9, y - 22, 18, 44, fill="#e7d3a6", stroke="#8a6a2c", sw=1.2, rx=8)
        for i, b in enumerate(bands):
            s.rect(x - 9, y - 16 + i * 8, 18, 4, fill=b)
        if label:
            s.text(x + 16, y + 4, label, 13, "start", "800")
        return (x, y - L), (x, y + L)
    s.line([(x - L, y), (x + L, y)], "#94a3b8", w=3)
    s.rect(x - 22, y - 9, 44, 18, fill="#e7d3a6", stroke="#8a6a2c", sw=1.2, rx=8)
    for i, b in enumerate(bands):
        s.rect(x - 16 + i * 8, y - 9, 4, 18, fill=b)
    if label:
        s.text(x, y - 16, label, 13, "middle", "800")
    return (x - L, y), (x + L, y)


def heatshrink(s, x, y, w, color="#1f2937", h=16, shrunk=True):
    s.rect(x, y - h / 2, w, h, fill=color, stroke="#020617", sw=1, rx=h / 2 if shrunk else 3, op=0.9)


def gx12_back(s, cx, cy, labels, r=58, title=None, mirror=False):
    """Back of a GX12 socket (or plug): the solder cups. mirror swaps left and right. Returns {pin: (x, y)}."""
    n = len(labels)
    s.circle(cx, cy, r + 14, fill="#cbd5e1", stroke="#475569", sw=2)
    s.circle(cx, cy, r, fill="#1f2937", stroke="#0f172a", sw=2)
    s.rect(cx - 6, cy - r - 2, 12, 12, fill="#cbd5e1")          # key
    pos = {2: [(-0.45, 0.1), (0.45, 0.1)], 3: [(-0.45, 0.25), (0.45, 0.25), (0, -0.4)]}[n]
    pts = {}
    for i, ((dx, dy), lab) in enumerate(zip(pos, labels)):
        x, y = cx + (-dx if mirror else dx) * r, cy + dy * r
        s.circle(x, y, 13, fill="#fbbf24", stroke="#78350f", sw=2)
        s.text(x, y + 5, str(i + 1), 14, "middle", "800", BLK)
        pts[i + 1] = (x, y)
    if title:
        s.text(cx, cy + r + 38, title, 14, "middle", "800")
    return pts


def image(path, w, h, x=0, y=0, fit="xMidYMid meet"):
    """A PNG or JPEG as an SVG <image> element."""
    p = Path(path)
    mime = "image/png" if p.suffix == ".png" else "image/jpeg"
    data = base64.b64encode(p.read_bytes()).decode()
    return f"<image href='data:{mime};base64,{data}' x='{x}' y='{y}' width='{w}' height='{h}' preserveAspectRatio='{fit}'/>"


def picture(path, w=790, h=440):
    s = new_svg(w, h)
    s.add(image(path, w, h))
    return s.markup()


def inline_svg(path):
    """An existing SVG file, ready to drop into a page."""
    t = Path(path).read_text()
    t = re.sub(r"<\?xml.*?\?>", "", t)
    return re.sub(r"\s(width|height)='[^']*'", "", t, count=2)


# ------------------------------------------------------------------ perfboard step views

class Step(Perf):
    """A perfboard drawn for one step. Parts and runs from earlier steps are drawn plainly,
    the ones this step adds get a yellow glow. Runs are picked by their index in layout.traces."""

    def __init__(self, layout, labels, parts_done=(), parts_new=(), runs_done=(), runs_new=(), P=24):
        super().__init__(layout.cols, layout.rows, P)
        self.pin_labels = tuple(labels.items())
        name = lambda kw: kw.get("label", "").split()[0]
        self.new_parts = [kw for _, kw in layout.parts if name(kw) in parts_new]
        for k, kw in layout.parts:
            if name(kw) in parts_done or name(kw) in parts_new:
                self.part(k, **kw)
        self.new_runs = [layout.traces[i] for i in runs_new]
        for i in sorted(set(runs_done) | set(runs_new)):
            self.trace(*layout.traces[i])

    def view(self, s, ox, oy, mirror, title=None):
        P, C = self.P, self.cols
        xy = lambda c, r: (ox + P + (C - 1 - c if mirror else c) * P, oy + P + r * P)
        if title:
            s.text(ox + (C + 1) * P / 2, oy - 26, title, 15, "middle", "800", BRN if mirror else BLK)
        s.rect(ox, oy, (C + 1) * P, (self.rows + 1) * P, fill=COL["board"], rx=8)
        self.draw(s, ox, oy, mirror)
        # glow on top, translucent, so the new things stand out without hiding hole names
        if mirror:
            for net, pts in self.new_runs:
                s.line([xy(c, r) for c, r in pts], HL, w=P * 0.95, op=0.6)
                s.line([xy(c, r) for c, r in pts], COL[net], w=P * 0.32)
        for kw in self.new_parts:
            for c, r, _ in kw.get("leads", []):
                s.circle(*xy(c, r), P * 0.55, stroke="#eab308", sw=4)

    def size(self):
        return (self.cols + 1) * self.P, (self.rows + 1) * self.P


def two_sides(step, w=790):
    """Parts side on the left, copper side (mirrored) on the right."""
    bw, bh = step.size()
    gap = 70
    k = w / (2 * bw + gap + 40)
    s = new_svg(w, (bh + 60) * k)
    inner = new_svg(1, 1)
    step.view(inner, 20, 46, False, "PARTS SIDE")
    step.view(inner, 20 + bw + gap, 46, True, "COPPER SIDE (flipped over)")
    s.add(f"<g transform='scale({k})'>" + "".join(inner.el) + "</g>")
    return s.markup()


def one_side(step, mirror, w=790, title=None):
    bw, bh = step.size()
    k = w / (bw + 40)
    s = new_svg(w, (bh + 60) * k)
    inner = new_svg(1, 1)
    step.view(inner, 20, 46, mirror, title or ("COPPER SIDE (flipped over left to right)" if mirror else "PARTS SIDE"))
    s.add(f"<g transform='scale({k})'>" + "".join(inner.el) + "</g>")
    return s.markup()


# ------------------------------------------------------------------ pages

def page(n, title, why, pic, todo, warn=None, extra="", h="4.9in", learn=None):
    """One step. pic is markup (height h) or a list of (markup, height). todo items become tick boxes.
    learn is an optional (heading, text) box that explains a technique the first time it is needed."""
    w = f"<div class='off'>{warn}</div>" if warn else ""
    steps = "".join(f"<li>{BOX} {t}</li>" for t in todo)
    lrn = "".join(f"<div class='learn'><b>{a}</b> {b}</div>" for a, b in ([learn] if isinstance(learn, tuple) else learn or []))
    pics = pic if isinstance(pic, list) else [(pic, h)]
    body = "".join(f"<div class='pic' style='height:{ph}'>{p}</div>" for p, ph in pics if p)
    return (f"<section><header><span class='letter'>{n}</span><div><h1>{title}</h1><p>{why}</p></div></header>{w}"
            f"{body}<ul class='todo'>{steps}</ul>{lrn}{extra}</section>")


def cover(title, sub, pic, parts, rules, h="3.4in", note=None, before=None):
    plist = "".join(f"<tr><td>{BOX}</td><td>{q}</td><td>{t}</td></tr>" for q, t in parts)
    rl = "".join(f"<li>{r}</li>" for r in rules)
    k = f"<p class='key'>{note}</p>" if note else ""
    b = f"<p class='tip'><b>Finish these first:</b> {before}</p>" if before else ""
    p = f"<div class='pic' style='height:{h}'>{pic}</div>" if pic else ""
    return (f"<section><header><span class='letter'>&#9733;</span><div><h1>{title}</h1><p>{sub}</p></div></header>"
            f"{b}{p}{k}<h2>Get these</h2><table>{plist}</table><h2>Rules for this job</h2><ol>{rl}</ol></section>")


def free(n, title, why, html):
    return f"<section><header><span class='letter'>{n}</span><div><h1>{title}</h1><p>{why}</p></div></header>{html}</section>"


def ticks(rows, head=None, cls=""):
    """A table with a tick box at the start of each row."""
    th = "<tr><th></th>" + "".join(f"<th>{c}</th>" for c in head) + "</tr>" if head else ""
    return f"<table class='{cls}'>{th}" + "".join(
        f"<tr><td>{BOX}</td>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"


CSS = """
@page{size:letter;margin:0}*{box-sizing:border-box}body{margin:0;font:13px/1.4 Arial,Helvetica,sans-serif;color:#111827;-webkit-print-color-adjust:exact;print-color-adjust:exact}
section{width:8.5in;height:11in;padding:.4in .5in;page-break-after:always;overflow:hidden}section:last-child{page-break-after:auto}
header{display:flex;gap:14px;align-items:center;border-bottom:3px solid #15803d;padding-bottom:8px}header p{margin:2px 0 0;color:#475569}h1{margin:0;font-size:23px}
.letter{flex:none;width:46px;height:46px;border-radius:50%;background:#15803d;color:#fff;font-size:27px;font-weight:700;display:flex;align-items:center;justify-content:center}
h2{font-size:15px;margin:10px 0 4px;color:#14532d}p{margin:4px 0}
.off{margin:8px 0 6px;background:#b91c1c;color:#fff;font-weight:700;text-align:center;padding:5px;border-radius:6px;font-size:14px}
.pic{margin-top:8px}svg{width:100%;height:100%;display:block}.key{font-size:11.5px;color:#475569}
.todo{list-style:none;padding:0;margin:8px 0}.todo li{margin:5px 0;padding-left:22px;text-indent:-22px}ol{margin:4px 0;padding-left:20px}ol li{margin:3px 0}
.box{display:inline-block;width:13px;height:13px;border:1.8px solid #111827;border-radius:3px;vertical-align:-2px;margin-right:5px;text-indent:0}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:18px}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #e2e8f0;padding:4px 6px;text-align:left;vertical-align:top}td:first-child{width:26px}th{font-size:12px;color:#475569}
.small{font-size:11.5px}.tip{background:#eff6ff;border-left:4px solid #2563eb;padding:6px 10px;margin:8px 0}.warn{background:#fef3c7;border-color:#f59e0b}
.learn{background:#f0fdf4;border:1.5px dashed #16a34a;border-radius:6px;padding:6px 10px;margin:8px 0}.learn b{color:#15803d}
"""


def write_pdf(name, title, sections):
    """Render the sections to <name>.pdf next to this file. Needs Google Chrome."""
    pdf = HERE / f"{name}.pdf"
    doc = ("<!doctype html><html lang='en'><meta charset='utf-8'><title>" + title + "</title><style>" + CSS + "</style><body>"
           + "".join(sections) + "</body></html>")
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "page.html"
        f.write_text(doc)
        subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", f.as_uri()],
                       check=True, capture_output=True)
    print("wrote", pdf)
    return pdf


# ------------------------------------------------------------------ box map with one board picked out

def _layout_rects():
    t = (DOCS / "assembly/box-layout.svg").read_text()
    rects = re.findall(r"<rect x='([\d.]+)' y='([\d.]+)' width='([\d.]+)' height='([\d.]+)'[^>]*fill='(#[0-9a-f]+)'", t)
    by_fill = {}
    for x, y, w, h, f in rects:
        by_fill.setdefault(f, []).append(tuple(float(v) for v in (x, y, w, h)))
    yellow = sorted(by_fill["#fde68a"], key=lambda r: r[0])
    amp = [r for r in by_fill["#fee2e2"] if r[2] > r[3] * 0.8 and r[1] < 250]
    return {"s3": by_fill["#bfdbfe"][0], "main": yellow[0], "carrier": yellow[1], "relay": by_fill["#e9d5ff"][0], "amp": amp[0]}


def box_map(*pick, note=None):
    """The box layout map, with the named boards ringed in yellow."""
    t = inline_svg(DOCS / "assembly/box-layout.svg")
    t = re.sub(r"viewBox='[^']*'", "x='0' y='0' width='1090' height='776' viewBox='0 0 1090 776'", t, count=1)
    s = new_svg(1010, 770)
    s.add(f"<g transform='translate(-30 -6)'>{t}")
    rects = _layout_rects()
    for name in pick:
        x, y, w, h = rects[name]
        s.rect(x - 9, y - 9, w + 18, h + 18, stroke=HL, sw=9, rx=10, op=0.95)
    s.add("</g>")
    if note:
        s.text(505, 762, note, 15, "middle", "800")
    return s.markup()
