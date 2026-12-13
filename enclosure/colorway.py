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


def shot(name, items, cam, zoom=1.0, size=(1800, 1200)):
    pl = pv.Plotter(off_screen=True, window_size=size)
    pl.set_background("#dfe6ee", top="#ffffff")
    for shp, color, *opt in items:
        kw = dict(specular=0.15, ambient=0.28, diffuse=0.8)
        if opt:
            kw.update(opt[0])
        pl.add_mesh(mesh(shp), color=color, smooth_shading=False, **kw)
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = cam
    pl.camera.zoom(zoom)
    pl.screenshot(str(OUT / f"{name}.png"))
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
    name_fill = inlay(lid, lx, ly - 34, z, 110, 12)
    flake_fill = inlay(lid, lx, ly + 36, z, 22, 22)
    label_fill = inlay(lid, led[0], led[1] + 7, z, 24, 5.5) + inlay(lid, btn[0] - 4, btn[1] - 10, z, 60, 5)
    back_fill = inlay(box, ol / 2, ow / 2, 0.05, 130, 10)

    # Button cap sits in its hole, LED dome peeks through
    cbb = cap.bounding_box()
    cap_at = Pos(btn[0] - (cbb.min.X + cbb.max.X) / 2, btn[1] - (cbb.min.Y + cbb.max.Y) / 2,
                 top - 1.5 - cbb.min.Z) * cap
    led_dome = Pos(*led, top - 1.2) * (Cylinder(2.5, 1.2, align=CBOT) + Pos(0, 0, 1.2) * Sphere(2.5))

    controller = [(box, CHARCOAL), (lid, IVORY), (name_fill, SCARLET), (flake_fill, GRASS),
                  (label_fill, CHARCOAL), (cap_at, SCARLET), (led_dome, LED_GREEN, dict(ambient=0.7))]

    c = (ol / 2, ow / 2, oh / 2)
    shot("hero", controller,
         [(c[0] - 170, c[1] - 290, c[2] + 250), (c[0], c[1], c[2] + 5), (0, 0, 1)], 1.25)
    shot("lid-top", controller,
         [(c[0], c[1] - 40, top + 330), (c[0], c[1], top), (0, 1, 0)], 1.3)

    lifted = [(box, CHARCOAL)] + [(Pos(0, 0, 55) * s, col, *o) for s, col, *o in controller[1:]]
    shot("exploded", lifted,
         [(c[0] - 160, c[1] - 300, c[2] + 300), (c[0], c[1], c[2] + 30), (0, 0, 1)], 1.15)

    shot("box-back", [(box, CHARCOAL), (back_fill, SCARLET)],
         [(c[0], c[1] - 40, -320), (c[0], c[1], 0), (0, 1, 0)], 1.3)

    W, H, D = p.spk_outer
    sc = (W / 2, H / 2, D / 2)
    shot("speaker", [(spk_box, GRASS), (baffle, IVORY), (grille, SCARLET)],
         [(sc[0] + 240, sc[1] - 330, sc[2] + 300), (sc[0], sc[1], sc[2]), (0, 0, 1)], 1.1)

    # Family photo: controller + speaker box side by side
    side = Pos(ol + 40, 0, 0)
    fam = controller + [(side * spk_box, GRASS), (side * baffle, IVORY), (side * grille, SCARLET)]
    shot("family", fam,
         [(ol - 60, -420, 330), (ol / 2 + 60, ow / 2, 40), (0, 0, 1)], 1.15, size=(2000, 1100))


if __name__ == "__main__":
    main()
