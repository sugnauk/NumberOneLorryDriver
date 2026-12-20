"""Special cargo in the recognisable-object style: one model per grid cell.

Each special kind (arrow, phase, toggle, wheel, parcel, crystal, clock, tall,
magnet, contraband) gets a detailed unit that fills one cell (centred on the
origin, floor at z = 0). Multi-cell pieces repeat the unit per cell, and the
game draws the glowing footprint under them so the shape still reads.
Materials whose name starts with "panel" are recoloured in game (the piece's
colour, e.g. a toggle crate's group colour).

    python tools/blender/build_specials.py            # all
    python tools/blender/build_specials.py -- sp_clock
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bpy  # noqa: E402
from build_cargo import (  # noqa: E402
    BLACK, BRASS, CHROME, WHITE, WOOD, WOOD_D, WOOD_L,
    M, ba, brass, chrome, gbox, gcone, gcyl, gcyl_x, gcyl_y, gprism, gsph, gtorus, rot_z, spin, _mats, OUT,
)

H = 0.78        # one layer of cargo
S = 0.42        # half the usable cell width


def PM(hex_, rough=0.55):
    """A material the game recolours: named panel_<hex>."""
    key = ("panel", hex_, rough)
    if key not in _mats:
        m = M(hex_, rough).copy()
        m.name = "panel_" + hex_.lstrip("#")
        _mats[key] = m
    return _mats[key]


def flight_case(z0, z1, colour, s=S):
    """Aluminium-cornered road case with a coloured skin."""
    gbox(-s, -s, s, s, z0, z1, PM(colour), 0.02)
    al = M(CHROME, 0.3, 0.8)
    for x in (-s, s):
        for y in (-s, s):
            gbox(x - 0.035, y - 0.035, x + 0.035, y + 0.035, z0, z1, al)          # corner extrusions
            gsph(x, y, z1 - 0.01, 0.045, al)                                     # ball corners
            gsph(x, y, z0 + 0.01, 0.045, al)
    for z in (z0 + 0.02, z1 - 0.02):
        gbox(-s - 0.005, -s - 0.005, s + 0.005, s + 0.005, z - 0.012, z + 0.012, al)   # edge rails
    gbox(-s - 0.006, -0.1, -s, 0.1, (z0 + z1) / 2 - 0.03, (z0 + z1) / 2 + 0.03, M(BLACK, 0.5))   # handle
    for y in (-0.22, 0.22):                                                          # butterfly latches
        gbox(s, y - 0.04, s + 0.008, y + 0.04, z1 - 0.12, z1 - 0.06, al)


def hazard_band(z0, z1, s=S + 0.004, w=0.06):
    """Black-and-yellow striped rim round the top edge (an open frame, not a lid)."""
    n = 8
    for k in range(n):
        c = M("#f2c230" if k % 2 == 0 else BLACK, 0.5)
        a0, a1 = -s + k * (2 * s / n), -s + (k + 1) * (2 * s / n)
        gbox(a0, -s, a1, -s + w, z0, z1, c)
        gbox(a0, s - w, a1, s, z0, z1, c)
        gbox(-s, a0, -s + w, a1, z0, z1, c)
        gbox(s - w, a0, s, a1, z0, z1, c)


# --------------------------------------------------------------------------

def sp_arrow():
    """Road-works sign crate: chevron-striped base; the roundel is separate (it turns)."""
    gbox(-S, -S, S, S, 0.0, 0.08, M("#3a3d42", 0.7))
    gbox(-S + 0.02, -S + 0.02, S - 0.02, S - 0.02, 0.08, H - 0.1, PM("#3f7fd0"), 0.02)
    for k in range(4):                                                            # white diagonal stripes
        c = -0.27 + k * 0.18
        for s_ in (-1, 1):
            o = gbox(c - 0.035, s_ * (S - 0.01) - 0.006, c + 0.035, s_ * (S - 0.01) + 0.006, 0.12, H - 0.14, M(WHITE, 0.4))
            spin(o, (0, 0.6, 0))
            o = gbox(s_ * (S - 0.01) - 0.006, c - 0.035, s_ * (S - 0.01) + 0.006, c + 0.035, 0.12, H - 0.14, M(WHITE, 0.4))
            spin(o, (0.6, 0, 0))
    gbox(-S, -S, S, S, H - 0.1, H - 0.06, M("#f2c230", 0.5))                    # yellow lid rim
    gbox(-S + 0.04, -S + 0.04, S - 0.04, S - 0.04, H - 0.06, H - 0.05, M("#2b2e31", 0.6))


def sp_arrow_sign():
    """Blue keep-ahead roundel lying on the lid, arrow pointing +X."""
    gcyl(0, 0, 0.36, 0.0, 0.04, M(WHITE, 0.4), 40)
    gcyl(0, 0, 0.33, 0.04, 0.05, M("#1f5fb8", 0.35), 40)
    pts = [(-0.22, -0.06), (0.04, -0.06), (0.04, -0.16), (0.24, 0.0), (0.04, 0.16), (0.04, 0.06), (-0.22, 0.06)]
    gprism(pts, 0.05, 0.075, M(WHITE, 0.3))


def sp_phase():
    """A magician's vanishing cabinet: starry panels, gold trim, curtained front."""
    gbox(-S, -S, S, S, 0.0, 0.06, M("#2a1f33", 0.6))
    gbox(-S + 0.02, -S + 0.02, S - 0.02, S - 0.02, 0.06, H - 0.08, PM("#6b3fa8"), 0.02)
    gold = M(BRASS, 0.3, 0.8)
    for x in (-S + 0.02, S - 0.02):
        for y in (-S + 0.02, S - 0.02):
            gcyl(x, y, 0.03, 0.06, H - 0.06, gold, 12)                            # gilded pillars
    for k in range(5):                                                            # curtain folds on +X
        gcyl(S - 0.005, -0.3 + k * 0.15, 0.05, 0.12, H - 0.14, M("#a8243f", 0.7), 12)
    for (y, z) in ((-0.22, 0.5), (0.2, 0.32), (0.05, 0.6), (-0.1, 0.24)):          # stars on the -Y side
        gsph(0.0 + y * 0.6, -S + 0.0, z, 0.03, gold)
        gsph(-S, y, z, 0.03, gold)
    gbox(-S - 0.01, -S - 0.01, S + 0.01, S + 0.01, H - 0.08, H - 0.04, gold)
    gbox(-S + 0.03, -S + 0.03, S - 0.03, S - 0.03, H - 0.04, H - 0.035, M("#2a1f33", 0.6))


def sp_phase_disc():
    """Moon-phase disc for the lid: lit half toward +X. Turned 180 degrees for phase 1."""
    gcyl(0, 0, 0.3, 0.0, 0.03, M(BRASS, 0.3, 0.8), 40)
    gcyl(0, 0, 0.26, 0.03, 0.04, M("#1c1530", 0.5), 40)
    pts = [(math.cos(a) * 0.24, math.sin(a) * 0.24) for a in [(-math.pi / 2 + i * math.pi / 20) for i in range(21)]]
    gprism(pts, 0.04, 0.05, M("#f4ecc8", 0.3, 0.0, 0.6))
    for (x, y) in ((-0.12, -0.1), (-0.16, 0.08), (-0.06, 0.14)):
        gsph(x, y, 0.045, 0.015, M("#f4ecc8", 0.3, 0.0, 0.8))


def sp_toggle():
    """Industrial switch box: steel crate, group-coloured panel and a big throw lever."""
    flight_case(0.0, H - 0.08, "#e07a3f")
    gbox(-0.3, -0.3, 0.3, 0.3, H - 0.08, H - 0.04, M("#5a6068", 0.4, 0.6))       # switch plate
    gbox(-0.08, -0.22, 0.08, 0.22, H - 0.04, H + 0.02, M("#2b2e31", 0.5))         # lever slot
    o = gbox(-0.025, -0.025, 0.025, 0.025, H, H + 0.3, M(CHROME, 0.25, 0.8))
    spin(o, (0.45, 0, 0), pivot=(0, 0, H))
    gsph(0, -0.13, H + 0.27, 0.06, M("#d0281f", 0.3))                             # knob
    for y in (-0.18, 0.18):                                                       # ON / OFF lamps
        gcyl(0.2, y, 0.04, H - 0.04, H, M("#64c08a" if y < 0 else "#d0281f", 0.2, 0, 1.2), 16)


def sp_wheel():
    """Road case on four chunky castors (it rides the belts)."""
    for x in (-0.3, 0.3):
        for y in (-0.3, 0.3):
            gbox(x - 0.06, y - 0.06, x + 0.06, y + 0.06, 0.13, 0.15, M(CHROME, 0.3, 0.8))
            gbox(x - 0.015, y - 0.05, x + 0.015, y + 0.05, 0.07, 0.13, M(CHROME, 0.3, 0.8))
            gcyl_y(y - 0.035, y + 0.035, x, 0.07, 0.07, M(BLACK, 0.8), 20)
            gcyl_y(y - 0.04, y + 0.04, x, 0.07, 0.03, M("#d0281f", 0.4), 12)
    flight_case(0.15, H, "#56a874")


def sp_parcel():
    """Priority parcels: a stack of brown-paper packages tied with string, red-and-yellow band."""
    paper = M("#c49a64", 0.85)
    gbox(-S, -S, S, S, 0.0, 0.5, paper, 0.02)
    gbox(-0.3, -0.34, 0.26, 0.2, 0.5, 0.72, M("#b88a55", 0.85), 0.02)
    gbox(-0.1, -0.1, 0.24, 0.3, 0.72, 0.84, M("#d4ab76", 0.85), 0.015)
    tw = M("#efe4c8", 0.9)
    for (x0, y0, x1, y1, z0, z1) in ((-S, -S, S, S, 0.0, 0.5), (-0.3, -0.34, 0.26, 0.2, 0.5, 0.72)):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        gbox(cx - 0.012, y0 - 0.004, cx + 0.012, y1 + 0.004, z1 - 0.001, z1 + 0.006, tw)    # string over the top
        gbox(x0 - 0.004, cy - 0.012, x1 + 0.004, cy + 0.012, z1 - 0.001, z1 + 0.006, tw)
        gbox(cx - 0.012, y1, cx + 0.012, y1 + 0.006, z0, z1, tw)
        gbox(x1, cy - 0.012, x1 + 0.006, cy + 0.012, z0, z1, tw)
    gsph(-0.04, -0.07, 0.725, 0.035, tw)                                          # bow
    gbox(-S - 0.004, -S - 0.004, S + 0.004, S + 0.004, 0.08, 0.16, M("#d0281f", 0.5))     # priority band
    for k in range(6):
        gbox(-S - 0.006, -S + k * 0.15, -S - 0.002, -S + k * 0.15 + 0.07, 0.08, 0.16, M("#f2c230", 0.5))
    gbox(0.1, S, 0.36, S + 0.005, 0.22, 0.4, M(WHITE, 0.4))                     # address label + barcode
    for k in range(9):
        gbox(0.13 + k * 0.024, S + 0.004, 0.13 + k * 0.024 + (0.012 if k % 3 else 0.006), S + 0.008, 0.25, 0.33, M(BLACK))
    gbox(0.26, -0.3, 0.36, -0.2, 0.5, 0.505, M("#d0281f", 0.5))                 # stamp


def sp_crystal():
    """Wobblium in a padded cradle: open slatted crate, straw, glowing crystal cluster."""
    wood = M(WOOD_L, 0.8)
    gbox(-S, -S, S, S, 0.0, 0.06, M(WOOD, 0.8))
    for x in (-S, S - 0.05):
        for z in (0.1, 0.26):
            gbox(x, -S, x + 0.05, S, z, z + 0.08, wood)
    for y in (-S, S - 0.05):
        for z in (0.1, 0.26):
            gbox(-S, y, S, y + 0.05, z, z + 0.08, wood)
    for x in (-S, S - 0.06):
        for y in (-S, S - 0.06):
            gbox(x, y, x + 0.06, y + 0.06, 0.0, 0.36, M(WOOD_D, 0.8))
    gbox(-S + 0.05, -S + 0.05, S - 0.05, S - 0.05, 0.06, 0.24, M("#e2c76a", 0.95))   # straw bed
    glow = M("#6fe0d8", 0.1, 0.0, 0.9)
    deep = M("#2fa8c0", 0.1, 0.0, 0.7)
    for (x, y, r, h, lean, m) in ((0, 0, 0.1, 0.62, (0, 0), glow), (0.14, 0.08, 0.06, 0.4, (0.3, 0.2), deep),
                                  (-0.12, 0.1, 0.07, 0.46, (-0.3, 0.25), glow), (0.05, -0.15, 0.05, 0.34, (0.2, -0.35), deep),
                                  (-0.1, -0.1, 0.05, 0.3, (-0.25, -0.3), deep)):
        o = gcyl(x, y, r, 0.2, 0.2 + h, m, 6)
        tip = gcone(x, y, r, 0.0, 0.2 + h, 0.3 + h, m, 6)
        for part in (o, tip):
            spin(part, (lean[1], lean[0], 0), pivot=(x, -y, 0.2))
    hazard_band(0.36, 0.4)


def sp_clock():
    """Carriage clock crate: brass-cornered case, the dial facing up, a carrying handle."""
    gbox(-S, -S, S, S, 0.0, 0.07, M(WOOD_D, 0.6))
    gbox(-S + 0.02, -S + 0.02, S - 0.02, S - 0.02, 0.07, H - 0.12, PM("#8a5a2a", 0.4), 0.02)
    gold = M(BRASS, 0.25, 0.85)
    for x in (-S + 0.02, S - 0.02):
        for y in (-S + 0.02, S - 0.02):
            gbox(x - 0.04, y - 0.04, x + 0.04, y + 0.04, 0.07, H - 0.08, gold)
            gsph(x, y, 0.04, 0.05, gold)                                           # bun feet
    gbox(-S, -S, S, S, H - 0.12, H - 0.06, gold)
    gcyl(0, 0, 0.34, H - 0.06, H - 0.02, gold, 40)
    gcyl(0, 0, 0.3, H - 0.02, H - 0.01, M(WHITE, 0.3), 40)                       # dial
    for k in range(12):
        a = k * math.tau / 12
        o = gbox(0.24, -0.008, 0.28 if k % 3 else 0.29, 0.008, H - 0.01, H, M(BLACK))
        spin(o, (0, 0, a), pivot=(0, 0, 0))
    gbox(-0.015, -0.2, 0.015, 0.0, H, H + 0.012, M(BLACK))                      # hands
    gbox(0.0, -0.015, 0.14, 0.015, H, H + 0.014, M(BLACK))
    gcyl(0, 0, 0.025, H, H + 0.02, gold, 12)
    o = gtorus(0, 0.32, H + 0.02, 0.12, 0.018, gold)                              # handle loop (upright)
    spin(o, (0, math.pi / 2, 0))
    for s_ in (-1, 1):                                                            # bells either side
        gsph(s_ * 0.36, 0.36, H - 0.02, 0.06, gold, (1, 1, 0.7))


def sp_tall():
    """One layer of a tall load: a stacked equipment case (two per cell)."""
    flight_case(0.0, H, "#a9825a")
    for y in (-0.2, 0.2):                                                         # stencilled stripe bands
        gbox(-S - 0.004, y - 0.03, S + 0.004, y + 0.03, H * 0.45, H * 0.55, M("#f1efe8", 0.5))


def sp_magnet():
    """Steel scrap bin with a giant red horseshoe magnet on top."""
    steel = M("#7a828c", 0.45, 0.7)
    gbox(-S, -S, S, S, 0.0, H - 0.22, steel, 0.02)
    for x in (-0.3, -0.1, 0.1, 0.3):                                              # ribs
        gbox(x - 0.02, -S - 0.01, x + 0.02, S + 0.01, 0.04, H - 0.26, M("#5a6068", 0.4, 0.7))
    gbox(-S + 0.03, -S + 0.03, S - 0.03, S - 0.03, H - 0.22, H - 0.18, M("#3a3d42", 0.6))
    for (x, y) in ((-0.2, -0.15), (0.15, 0.1), (0.0, 0.25), (-0.25, 0.2)):        # scrap poking out
        o = gbox(x - 0.1, y - 0.02, x + 0.1, y + 0.02, H - 0.2, H - 0.14, M("#9aa2ab", 0.4, 0.8))
        rot_z(o, (x * 300) % 90)
    red = PM("#c23b35", 0.4)
    r0, r1 = 0.18, 0.3                                                            # horseshoe on its back
    pts = []
    for i in range(19):
        a = math.pi + i * math.pi / 18
        pts.append((math.cos(a) * r1, math.sin(a) * r1))
    for i in range(19):
        a = 2 * math.pi - i * math.pi / 18
        pts.append((math.cos(a) * r0, math.sin(a) * r0))
    o = gprism([(x, y - 0.0) for x, y in pts], H - 0.18, H - 0.04, red)
    gbox(-r1, -0.18, -r0, 0.02, H - 0.18, H - 0.04, red)
    gbox(r0, -0.18, r1, 0.02, H - 0.18, H - 0.04, red)
    for x in (-(r0 + r1) / 2, (r0 + r1) / 2):
        gbox(x - 0.06, 0.02, x + 0.06, 0.12, H - 0.18, H - 0.04, M("#d5d9dd", 0.25, 0.9))   # silver poles


def sp_contraband():
    """Something under a tarp: lumpy, roped down, with rubber ducks and a gnome hat poking out."""
    gbox(-S, -S, S, S, 0.0, 0.08, M(WOOD, 0.8))
    tarp = PM("#4a5a3a", 0.85)
    gbox(-S + 0.01, -S + 0.01, S - 0.01, S - 0.01, 0.08, 0.38, tarp, 0.05)
    for (x, y, r, sz) in ((-0.18, -0.15, 0.22, (1, 1, 0.75)), (0.16, -0.12, 0.2, (1.1, 1, 0.7)),
                          (-0.12, 0.18, 0.2, (1, 1.1, 0.8)), (0.18, 0.18, 0.17, (1, 1, 0.9))):
        gsph(x, y, 0.4, r, tarp, sz)
    rope = M("#d8c49a", 0.9)
    for y in (-0.22, 0.22):                                                       # ropes over the lumps
        for k in range(9):
            x = -S + k * (2 * S / 8)
            z = 0.36 + 0.2 * math.sin(math.pi * k / 8)
            gbox(x - 0.06, y - 0.015, x + 0.06, y + 0.015, z, z + 0.03, rope)
        for x in (-S - 0.01, S - 0.01):
            gbox(x, y - 0.015, x + 0.02, y + 0.015, 0.08, 0.4, rope)
    yellow = M("#f2c230", 0.35)
    for (x, y, a) in ((0.3, -0.3, 30), (0.34, -0.08, -20)):                        # rubber ducks escaping
        gsph(x, y, 0.42, 0.07, yellow, (1.2, 1, 0.9))
        gsph(x + 0.06, y, 0.5, 0.045, yellow)
        gbox(x + 0.09, y - 0.02, x + 0.13, y + 0.02, 0.49, 0.51, M("#e07a1b", 0.4))
        gsph(x + 0.08, y - 0.025, 0.52, 0.009, M(BLACK))
    gcone(-0.3, 0.3, 0.07, 0.0, 0.48, 0.72, M("#d0281f", 0.5), 16)               # a gnome's hat
    gcyl(-0.3, 0.3, 0.075, 0.46, 0.5, M(WHITE, 0.7), 16)
    gsph(-0.36, -0.3, 0.45, 0.06, M("#f0d26a", 0.4, 0.1), (1.4, 1, 0.5))          # a cheese wheel's edge
    gbox(-S, -S - 0.004, -0.12, -S, 0.12, 0.3, M("#e8e2d0", 0.6))                # FRAGILE-ish tag, no text
    gbox(-0.38, -S - 0.008, -0.3, -S - 0.004, 0.18, 0.24, M("#d0281f", 0.5))


SPECIALS = [sp_arrow, sp_arrow_sign, sp_phase, sp_phase_disc, sp_toggle, sp_wheel, sp_parcel, sp_crystal,
            sp_clock, sp_tall, sp_magnet, sp_contraband]


def main(only):
    ba.OUT = OUT
    for f in SPECIALS:
        if only and f.__name__ not in only:
            continue
        ba.reset(fine=True)
        _mats.clear()
        f()
        ba.export(f.__name__, smooth=None)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    main(argv)
