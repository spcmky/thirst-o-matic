#!/usr/bin/env python3
"""1:1 paper templates: box floor and lid underside, for test-fitting boards before printing.

Writes paper-template.pdf (2 pages, US Letter landscape) next to this file.
Print at 100 % / "Actual size", then check the 100 mm scale bar with a ruler.

Run from the enclosure project so Params (the single source of sizes) can be imported:
    cd enclosure && uv run python ../docs/assembly/build_templates.py
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "enclosure"))
from enclosure import Params  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PAGE_W, PAGE_H = 279.4, 215.9            # US Letter landscape, mm
BX, BY = 12, 40                          # page position of the box's outer corner, mm
INK, GUESS, HOLE, DIM = "#0f172a", "#d97706", "#dc2626", "#2563eb"

# Params fields still marked MEASURE in enclosure.py: drawn in orange
GUESSED = {"lcd_pcb", "lcd_holes", "lcd_bezel"}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Page:
    """One template page. Part coordinates are box-outer mm, Y = 0 at the connector wall."""

    def __init__(self, p: Params, mirror: bool):
        self.p, self.mirror, self.el = p, mirror, []

    def X(self, x):
        return BX + ((self.p.outer_l - x) if self.mirror else x)

    def Y(self, y):
        return BY + (self.p.outer_w - y)

    def add(self, s):
        self.el.append(s)

    def rect(self, x, y, l, w, stroke=INK, sw=0.3, dash=None, rx=0, fill="none"):
        x0 = min(self.X(x), self.X(x + l))
        d = f" stroke-dasharray='{dash}'" if dash else ""
        self.add(f"<rect x='{x0:.2f}' y='{self.Y(y + w):.2f}' width='{l:.2f}' height='{w:.2f}' rx='{rx}' "
                 f"fill='{fill}' stroke='{stroke}' stroke-width='{sw}'{d}/>")

    def circle(self, x, y, d, stroke=INK, sw=0.3, dash=None):
        dd = f" stroke-dasharray='{dash}'" if dash else ""
        self.add(f"<circle cx='{self.X(x):.2f}' cy='{self.Y(y):.2f}' r='{d / 2:.2f}' fill='none' "
                 f"stroke='{stroke}' stroke-width='{sw}'{dd}/>")

    def hole(self, x, y, d_outer, color=HOLE):
        """Post / standoff outline plus a crosshair on the hole centre."""
        self.circle(x, y, d_outer, color, 0.3)
        cx, cy = self.X(x), self.Y(y)
        self.add(f"<path d='M{cx - 2.5:.2f},{cy:.2f}h5M{cx:.2f},{cy - 2.5:.2f}v5' stroke='{color}' stroke-width='0.25'/>")

    def text(self, x, y, s, size=2.6, color=INK, weight="600", anchor="middle", page=False):
        px, py = (x, y) if page else (self.X(x), self.Y(y))
        self.add(f"<text x='{px:.2f}' y='{py:.2f}' font-size='{size}' font-weight='{weight}' fill='{color}' "
                 f"text-anchor='{anchor}' font-family='Helvetica, Arial, sans-serif'>{esc(s)}</text>")

    def dim(self, x1, y1, x2, y2, off=0.0, side=1, label=None):
        """Dimension line in mm between two points on one axis, shifted `off` mm sideways.
        side=1 puts the number above / left of the line, -1 below / right."""
        horiz = y1 == y2
        ax1, ay1, ax2, ay2 = (x1, y1 + off, x2, y2 + off) if horiz else (x1 + off, y1, x2 + off, y2)
        n = label or f"{round(abs((x2 - x1) if horiz else (y2 - y1)), 1):g}"
        if off:
            for (px, py), (qx, qy) in (((x1, y1), (ax1, ay1)), ((x2, y2), (ax2, ay2))):
                self.add(f"<path d='M{self.X(px):.2f},{self.Y(py):.2f}L{self.X(qx):.2f},{self.Y(qy):.2f}' "
                         f"stroke='{DIM}' stroke-width='0.15'/>")
        X1, Y1, X2, Y2 = self.X(ax1), self.Y(ay1), self.X(ax2), self.Y(ay2)
        t = "v-1.6m0,3.2v-1.6" if horiz else "h-1.6m3.2,0h-1.6"
        self.add(f"<path d='M{X1:.2f},{Y1:.2f}L{X2:.2f},{Y2:.2f}M{X1:.2f},{Y1:.2f}{t}"
                 f"M{X2:.2f},{Y2:.2f}{t}' stroke='{DIM}' stroke-width='0.25'/>")
        mx, my = (X1 + X2) / 2, (Y1 + Y2) / 2
        if horiz:
            self.text(mx, my - 0.8 if side == 1 else my + 3.0, n, 2.6, DIM, "700", page=True)
        else:
            tx = mx - 0.8 if side == 1 else mx + 2.6
            self.add(f"<text x='{tx:.2f}' y='{my:.2f}' font-size='2.6' font-weight='700' fill='{DIM}' "
                     f"text-anchor='middle' transform='rotate(-90 {tx:.2f} {my:.2f})' "
                     f"font-family='Helvetica, Arial, sans-serif'>{esc(n)}</text>")

    def svg(self):
        return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{PAGE_W}mm' height='{PAGE_H}mm' "
                f"viewBox='0 0 {PAGE_W} {PAGE_H}'>{''.join(self.el)}</svg>")


def header(pg: Page, title, lines):
    pg.text(BX, 12, title, 5, weight="800", anchor="start", page=True)
    for i, line in enumerate(lines):
        pg.text(BX, 18 + i * 4.2, line, 3, weight="500", anchor="start", page=True)


def legend(pg: Page, extra):
    lx, ly = BX + pg.p.outer_l + 8, BY + 4
    rows = [(HOLE, "+ = screw hole centre; circle = standoff / post"),
            (INK, "dashed = board outline"),
            (GUESS, "orange = size still MEASURE: check yours"),
            (DIM, "blue = dimension in mm; hole spacing is centre to centre")] + extra
    for i, (c, t) in enumerate(rows):
        y = ly + i * 9
        pg.add(f"<rect x='{lx}' y='{y - 2.6}' width='3' height='3' fill='{c}'/>")
        for j, part in enumerate(t.split("; ")):
            pg.text(lx + 5, y + j * 3.4, part, 2.5, weight="500", anchor="start", page=True)
    # scale check: 100 mm bar, ticks every 10 mm
    sx, sy = BX, PAGE_H - 12
    pg.add(f"<path d='M{sx},{sy}h100' stroke='{INK}' stroke-width='0.5'/>")
    for i in range(11):
        h = 3 if i % 5 == 0 else 1.6
        pg.add(f"<path d='M{sx + i * 10},{sy}v{-h}' stroke='{INK}' stroke-width='0.3'/>")
    pg.text(sx + 104, sy, "← must measure exactly 100 mm. If not, reprint at 100 % / Actual size.", 3,
            weight="700", anchor="start", page=True)


def board_with_holes(pg: Page, key, label, board, post_d, screw):
    p = pg.p
    (l, w), inset, at = board
    x0, y0 = p.inner(*at)
    col = GUESS if key in GUESSED else INK
    pg.rect(x0, y0, l, w, col, 0.35, "2 1")
    for hx, hy in p.board_holes(board):
        pg.hole(hx, hy, post_d)
    if label:
        pg.text(x0 + l / 2, y0 + w / 2 + 1, label, 3.2, col, "800")
        pg.text(x0 + l / 2, y0 + w / 2 - 3, f"{l:g} × {w:g} mm · {screw}", 2.4, col, "500")
    else:   # carrier: parts drawn on it, so the size goes along the top
        pg.text(x0 + l / 2, y0 + w - 9, f"4×6 carrier {l:g} × {w:g}", 2.4, col, "700")
        pg.text(x0 + l / 2, y0 + w - 12, screw, 2.2, col, "500")
    edge = f"edge {at[0]:g} from left wall · {at[1]:g} from connector wall"
    if x0 + l / 2 + 25 > p.wall + p.inner_l:    # keep the text inside the box near the right wall
        pg.text(x0 + l, y0 - 3.2, edge, 2.2, DIM, "600", anchor="end")
    else:
        pg.text(x0 + l / 2, y0 - 3.2, edge, 2.2, DIM, "600")
    top, left = y0 + w - inset, x0 + inset
    pg.dim(x0 + inset, top, x0 + l - inset, top, side=-1)        # hole spacing, along the top row
    pg.dim(left, y0 + inset, left, y0 + w - inset, side=-1)     # hole spacing, down the left column


def floor_page(p: Params) -> str:
    pg = Page(p, mirror=False)
    header(pg, "Box floor: 1:1 template, looking down into the box",
           ["Lay each board face up on its outline. Every hole should sit on a red +.",
            "Orange sizes are guesses: if a board is off, measure it and update enclosure.py before printing."])
    pg.rect(0, 0, p.outer_l, p.outer_w, "#94a3b8", 0.3, rx=p.corner_r)
    pg.rect(p.wall, p.wall, p.inner_l, p.inner_w, INK, 0.5, rx=p.corner_r - p.wall)
    pg.dim(p.wall, p.outer_w, p.wall + p.inner_l, p.outer_w, off=3)      # inside length
    pg.dim(0, p.wall, 0, p.wall + p.inner_w, off=-3)                     # inside width
    for x, y in p.boss_xy:
        pg.circle(x, y, p.boss_d, "#64748b", 0.3)
    screws = {id(p.esp_board): "M3 into inserts", id(p.relay): "M2.5 self-tap",
              id(p.aux_board): "M2.5 self-tap", id(p.buck_board): "M2 self-tap"}
    names = {id(p.esp_board): ("esp_board", "U1 S3 breakout"), id(p.relay): ("relay", "K1 relay"),
             id(p.aux_board): ("aux_board", "Main perfboard"), id(p.buck_board): ("buck_board", "")}
    for board, _, post_d in p.holed_boards(p.insert_d):
        key, label = names[id(board)]
        board_with_holes(pg, key, label, board, post_d, screws[id(board)])
    bl, bw = p.buck_size
    for label, at in p.bucks():
        x0, y0 = p.inner(*at)
        pg.rect(x0, y0, bl, bw, INK, 0.3)
        pg.text(x0 + bl / 2, y0 + bw / 2 + 1, label.split()[0], 3.0, INK, "800")
        pg.text(x0 + bl / 2, y0 + bw / 2 - 2.5, label.split()[1].lower(), 2.2, INK, "500")
        pg.text(x0 + bl / 2, y0 - 2.2, "IN", 2.2, DIM, "700")
        pg.text(x0 + bl / 2, y0 + bw + 4, "OUT", 2.2, DIM, "700")
    (al, aw), (ix, iy), aat = p.amp_board
    ax0, ay0 = p.inner(*aat)
    col = GUESS if "amp_board" in GUESSED else INK
    pg.rect(ax0, ay0, al, aw, col, 0.35, "2 1")
    (h1x, h1y), (_, h2y) = p.amp_holes()
    for hx, hy in p.amp_holes():
        pg.hole(hx, hy, p.amp_standoff_d)
    pg.circle(*p.amp_rest(), p.amp_rest_d, "#64748b", 0.3)
    pg.dim(h1x, h1y, h1x, h2y, side=1)                                         # amp hole spacing
    pg.text(ax0 + 5, ay0 + aw - 4, "header", 2.0, col, "600")
    pg.text(ax0 + al / 2, ay0 - 3.2, f"U4 AMP {al:g} × {aw:g}", 2.4, col, "800")
    pg.text(ax0 + al / 2, ay0 - 6.4, f"edge {aat[0]:g} from left wall · {aat[1]:g} from connector wall", 2.2, DIM, "600")
    for x in p.connector_x():
        pg.rect(x - 6, p.wall + 10, 12, 6, "#94a3b8", 0.25)                   # zip-tie anchor
    for (name, d), x in zip(p.connectors, p.connector_x()):
        pg.add(f"<path d='M{pg.X(x) - d / 2:.2f},{pg.Y(0) + 1.5:.2f}h{d}' stroke='{INK}' stroke-width='0.8'/>")
        pg.text(x, -5.5, name, 2.6)
    pg.text(p.outer_l / 2, -10.5, "CONNECTOR WALL (bottom of the box, cables enter here)", 2.8, "#475569", "700")
    legend(pg, [("#64748b", "grey = lid boss, zip-tie anchor; grey circle under U4 = rest post, no screw"),
                (INK, "U2 / U3 on pins on the 4×6 carrier, IN to the wall")])
    return pg.svg()


def lid_page(p: Params) -> str:
    pg = Page(p, mirror=True)
    header(pg, "Lid underside: 1:1 template, lid turned over",
           ["Mirrored so it matches the lid upside down. Lay the display glass-down in its outline,",
            "and the lid board parts-side down: LED and button over their circles, holes on the red +."])
    pg.rect(0, 0, p.outer_l, p.outer_w, INK, 0.5, rx=p.corner_r)
    lip = p.wall + p.fit
    pg.rect(lip, lip, p.inner_l - 2 * p.fit, p.inner_w - 2 * p.fit, "#94a3b8", 0.3, "1.5 1",
            rx=p.corner_r - p.wall - p.fit)
    for x, y in p.boss_xy:
        pg.circle(x, y, p.screw_clear, "#64748b", 0.3)

    lx, ly = p.inner(*p.lcd_at)
    pl, pw = p.lcd_pcb
    pg.rect(lx - pl / 2, ly - pw / 2, pl, pw, GUESS, 0.35, "2 1")
    bw, bh = p.lcd_bezel
    wx, wy = lx + p.lcd_win_dx, ly + p.lcd_win_dy
    pg.rect(wx - bw / 2, wy - bh / 2, bw, bh, GUESS, 0.3)
    ww, wh = p.lcd_window
    pg.rect(wx - ww / 2, wy - wh / 2, ww, wh, "#94a3b8", 0.25, "1 1")
    hx, hy = p.lcd_holes
    for sx in (-1, 1):
        for sy in (-1, 1):
            pg.hole(lx + sx * hx / 2, ly + sy * hy / 2, p.lcd_post_d, GUESS)
    pg.dim(lx - hx / 2, ly + hy / 2, lx + hx / 2, ly + hy / 2, side=-1)   # post spacing, top row
    pg.dim(lx + hx / 2, ly - hy / 2, lx + hx / 2, ly + hy / 2, side=-1)   # post spacing, header side
    pg.dim(lx - pl / 2, ly - pw / 2, lx + pl / 2, ly - pw / 2, off=-3, side=-1)   # PCB width
    pg.text(wx, wy + 2, "DSP1 display, glass down", 3.2, INK, "800")
    pg.text(wx, wy - 2, f"PCB {pl:g} × {pw:g} · glass {bw:g} × {bh:g} · holes {hx:g} × {hy:g}", 2.4, GUESS, "500")
    pg.text(lx + pl / 2 + 2, ly + 12, "pin header", 2.4, INK, "700", anchor="end")

    (ll, lw), li = p.lid_board
    lbx, lby = p.inner(*p.lid_board_at)
    pg.rect(lbx, lby, ll, lw, INK, 0.35, "2 1")
    for hx, hy in ((lbx + li, lby + li), (lbx + ll - li, lby + li), (lbx + li, lby + lw - li), (lbx + ll - li, lby + lw - li)):
        pg.circle(hx, hy, 2.0, "#94a3b8", 0.25)
    for px, py in p.panel_posts:
        pg.hole(*p.inner(px, py), 6)
    led, btn = p.inner(*p.led_at), p.inner(*p.button_at)
    pg.circle(*led, p.led_d, HOLE, 0.4)
    pg.circle(*btn, p.button_d, HOLE, 0.4)
    pg.text(led[0], led[1] - p.led_d / 2 - 3.5, "LED1", 2.6)
    pg.text(btn[0], btn[1] + p.button_d / 2 + 1.5, "SW1 button", 2.6)
    (ax, ay), (bx, by) = (p.inner(*pp) for pp in p.panel_posts)
    pg.text(lbx + ll / 2, lby - 9.5, f"lid board 4×6 ({ll:g} × {lw:g}) · M2 × 8 in 2 corners", 2.4, INK, "700")
    pg.dim(ax, ay, bx, ay, off=-6.2)                                       # lid board post spacing, across
    pg.dim(bx, ay, bx, by, side=-1)                                        # and up
    pg.dim(btn[0], btn[1], led[0], led[1], off=-21, side=-1)               # button to LED, centres
    pg.text(p.outer_l / 2, -5.5, "CONNECTOR WALL SIDE", 2.8, "#475569", "700")
    legend(pg, [("#94a3b8", "grey dashed = lid lip (drops into the box); grey dotted = screen window")])
    return pg.svg()


def main():
    p = Params()
    html = ("<!doctype html><html><head><meta charset='utf-8'><title>Thirst-O-Matic paper template</title>"
            "<style>@page{size:279.4mm 215.9mm;margin:0}body{margin:0}"
            ".pg{width:279.4mm;height:215.9mm;page-break-after:always;overflow:hidden}</style></head><body>"
            f"<div class='pg'>{floor_page(p)}</div><div class='pg'>{lid_page(p)}</div></body></html>")
    out_html = HERE / "paper-template.html"
    out_html.write_text(html)
    out_pdf = HERE / "paper-template.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out_pdf}", out_html.as_uri()], check=True, capture_output=True)
    out_html.unlink()
    print("wrote", out_pdf)


if __name__ == "__main__":
    main()
