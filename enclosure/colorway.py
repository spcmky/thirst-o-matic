"""Colour renders of the enclosure in the ordered Bambu PLA Matte colours.

Engraved text is shown filled with paint (acrylic paint marker or wipe-in paint).
Writes previews/colorway/*.png. Run: uv run python colorway.py
"""
from pathlib import Path

import numpy as np
import pyvista as pv
from build123d import Box, Cylinder, Pos, Sphere, Align

import enclosure as e

HERE = Path(__file__).parent
OUT = HERE / "previews" / "colorway"

# Bambu PLA Matte, lightened slightly so detail reads on screen
CHARCOAL = "#3b3f44"
IVORY = "#ece5d3"
SCARLET = "#c42032"
GRASS = "#4f9a46"
LED_GREEN = "#7CFC8A"

CBOT = (Align.CENTER, Align.CENTER, Align.MIN)


def inlay(part, x, y, z0, lx, ly, depth=0.7):
    """Paint fill: the recess inside a box region, from z0 up by depth."""
    return (Pos(x, y, z0) * Box(lx, ly, depth, align=CBOT)) - part


def mesh(shape, tol=0.06):
    verts, tris = shape.tessellate(tol, 0.25)
    v = np.array([(q.X, q.Y, q.Z) for q in verts])
    f = np.hstack([[3, *t] for t in tris])
    return pv.PolyData(v, f)


def shot(name, items, cam, zoom=1.0, size=(1800, 1200), out=None, clear=False):
    pl = pv.Plotter(off_screen=True, window_size=size)
    if clear:
        pl.set_background("white")
    else:
        pl.set_background("#dfe6ee", top="#ffffff")
    for shp, color, *opt in items:
        if color == "screen":   # pre-built textured mesh: (mesh, "screen", texture)
            pl.add_mesh(shp, texture=opt[0], ambient=0.9, diffuse=0.2, specular=0.0)
            continue
        kw = dict(specular=0.15, ambient=0.28, diffuse=0.8)
        if opt:
            kw.update(opt[0])
        pl.add_mesh(mesh(shp), color=color, smooth_shading=False, **kw)
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = cam
    pl.camera.zoom(zoom)
    pl.screenshot(str((out or OUT) / f"{name}.png"), transparent_background=clear)
    pl.close()
    print(f"wrote previews/colorway/{name}.png")


def main():
    pv.OFF_SCREEN = True
    OUT.mkdir(parents=True, exist_ok=True)
    p = e.Params()
    box, lid = e.make_box(p), e.make_lid(p)
    cap = e.make_button_cap(p)
    spk_box, baffle, grille = e.make_speaker_box(p), e.make_speaker_baffle(p), e.make_speaker_grille(p)

    ol, ow, oh = p.outer_l, p.outer_w, p.outer_h
    top = oh + p.lid_t
    lx, ly = p.inner(*p.lcd_at)
    led, btn = p.inner(*p.led_at), p.inner(*p.button_at)

    # Paint fills
    z = top - 0.75
    wx, wy = lx + p.lcd_win_dx, ly + p.lcd_win_dy
    fx, fy = p.inner(*p.flake_at)
    name_fill = inlay(lid, wx, ly + p.name_dy, z, 110, 12)
    flake_fill = inlay(lid, fx, fy, z, 22, 22)
    label_fill = inlay(lid, led[0], led[1] + 7, z, 24, 5.5) + inlay(lid, btn[0] - 4, btn[1] - 10, z, 60, 5)
    back_fill = inlay(box, ol / 2, ow / 2, 0.05, 130, 10)

    # Button cap sits in its hole, LED dome peeks through
    cbb = cap.bounding_box()
    cap_at = Pos(btn[0] - (cbb.min.X + cbb.max.X) / 2, btn[1] - (cbb.min.Y + cbb.max.Y) / 2,
                 top - 1.5 - cbb.min.Z) * cap
    led_dome = Pos(*led, top - 1.2) * (Cylinder(2.5, 1.2, align=CBOT) + Pos(0, 0, 1.2) * Sphere(2.5))

    # 4" touchscreen: black glass in the lid recess, UI image on the active area
    gw, gh = p.lcd_bezel
    glass = Pos(wx, wy, oh + 0.4) * Box(gw, gh, 0.6, align=CBOT)
    aw, ah = 83.52, 55.68
    screen = pv.Plane(center=(wx, wy, oh + 1.02), direction=(0, 0, 1), i_size=aw, j_size=ah)
    screen.texture_map_to_plane(inplace=True)
    ui_tex = pv.read_texture(str(HERE.parent / "docs" / "marketing" / "screen-ui.png"))

    controller = [(box, GRASS), (lid, IVORY), (name_fill, SCARLET), (flake_fill, SCARLET),
                  (label_fill, CHARCOAL), (cap_at, SCARLET), (led_dome, LED_GREEN, dict(ambient=0.7)),
                  (glass, "#0b1220", dict(specular=0.6, ambient=0.1)), (screen, "screen", ui_tex)]

    c = (ol / 2, ow / 2, oh / 2)
    shot("hero", controller,
         [(c[0] - 170, c[1] - 290, c[2] + 250), (c[0], c[1], c[2] + 5), (0, 0, 1)], 1.25)
    shot("hero-transparent", controller,
         [(c[0] - 170, c[1] - 290, c[2] + 250), (c[0], c[1], c[2] + 5), (0, 0, 1)], 1.25,
         out=HERE.parent / "docs" / "marketing", clear=True)
    shot("lid-top", controller,
         [(c[0], c[1] - 40, top + 330), (c[0], c[1], top), (0, 1, 0)], 1.3)

    lifted = [(box, GRASS)] + [(s.translate((0, 0, 55)) if col == "screen" else Pos(0, 0, 55) * s, col, *o)
                               for s, col, *o in controller[1:]]
    shot("exploded", lifted,
         [(c[0] - 160, c[1] - 300, c[2] + 300), (c[0], c[1], c[2] + 30), (0, 0, 1)], 1.15)

    shot("box-back", [(box, GRASS), (back_fill, IVORY)],
         [(c[0], c[1] - 40, -320), (c[0], c[1], 0), (0, 1, 0)], 1.3)

    W, H, D = p.spk_outer
    sc = (W / 2, H / 2, D / 2)
    shot("speaker", [(spk_box, SCARLET), (baffle, IVORY), (grille, GRASS)],
         [(sc[0] + 240, sc[1] - 330, sc[2] + 300), (sc[0], sc[1], sc[2]), (0, 0, 1)], 1.1)

    # Family photo: controller + speaker box side by side
    side = Pos(ol + 40, 0, 0)
    fam = controller + [(side * spk_box, SCARLET), (side * baffle, IVORY), (side * grille, GRASS)]
    shot("family", fam,
         [(ol - 60, -420, 330), (ol / 2 + 60, ow / 2, 40), (0, 0, 1)], 1.15, size=(2000, 1100))
    shot("family-transparent", fam,
         [(ol - 20, -440, 360), (ol / 2 + 95, ow / 2 + 10, 40), (0, 0, 1)], 0.95, size=(2000, 1300),
         out=HERE.parent / "docs" / "marketing", clear=True)


if __name__ == "__main__":
    main()
