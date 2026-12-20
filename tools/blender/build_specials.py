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
    """The crew's decoy sign: a trestle with traffic cones; the arrow board is separate (it turns)."""
    gbox(-S, -S, S, S, 0.0, 0.05, M("#3a3d42", 0.7))
    wood = M(WOOD_L, 0.8)
    for x in (-0.3, 0.3):                                                         # A-frame trestle legs
        for y in (-0.32, 0.32):
            o = gbox(x - 0.03, y - 0.03, x + 0.03, y + 0.03, 0.05, 0.62, wood)
            spin(o, (0, 0.18 if x < 0 else -0.18, 0))
        gbox(x - 0.04, -0.36, x + 0.04, 0.36, 0.55, 0.62, wood)
    for y in (-0.36, 0.36):                                                       # striped barrier boards
        for k in range(6):
            gbox(-0.4 + k * 0.133, y - 0.02, -0.4 + (k + 1) * 0.133, y + 0.02, 0.3, 0.42,
                 M("#d0281f" if k % 2 == 0 else WHITE, 0.5))
    for (x, y) in ((-0.34, 0.0), (0.34, 0.0)):                                    # cones at the ends
        gbox(x - 0.07, y - 0.07, x + 0.07, y + 0.07, 0.05, 0.07, M("#e2761b", 0.5))
        gcone(x, y, 0.06, 0.01, 0.07, 0.3, M("#e2761b", 0.5), 16)
        gcyl(x, y, 0.045, 0.16, 0.2, M(WHITE, 0.5), 16)
    gbox(-0.38, -0.38, 0.38, 0.38, 0.62, 0.66, PM("#3f7fd0"))                   # board the sign sits on


def sp_arrow_sign():
    """INSPECTION THIS WAY: a big yellow arrow board (pointing +X) with a hand-painted border."""
    pts = [(-0.36, -0.13), (0.06, -0.13), (0.06, -0.3), (0.4, 0.0), (0.06, 0.3), (0.06, 0.13), (-0.36, 0.13)]
    gprism(pts, 0.0, 0.05, M(BLACK, 0.5))
    inner = [(x * 0.86 + 0.01, y * 0.8) for x, y in pts]
    gprism(inner, 0.05, 0.075, M("#f2c230", 0.4))
    for k in range(3):                                                            # scrawled lettering strokes
        gbox(-0.28 + k * 0.1, -0.05, -0.22 + k * 0.1, 0.05, 0.075, 0.08, M(BLACK, 0.6))


def sp_phase():
    """The ghost crate: a crate wired to a dodgy, sparking cloaking gadget."""
    gbox(-S, -S, S, S, 0.0, 0.06, M("#2a2d33", 0.6))
    gbox(-S + 0.02, -S + 0.02, S - 0.02, S - 0.02, 0.06, H - 0.08, PM("#6b3fa8"), 0.02)
    cable = M(BLACK, 0.6)
    for k in range(4):                                                            # wrapped in cable and gaffer tape
        z = 0.16 + k * 0.14
        gbox(-S - 0.01, -S - 0.01, S + 0.01, S + 0.01, z, z + 0.025, cable)
    gbox(-S - 0.012, -0.05, S + 0.012, 0.05, 0.06, H - 0.08, M("#9aa2ab", 0.6))  # silver tape strap
    for (x, y) in ((-0.32, -0.32), (0.32, 0.32)):                                 # tesla coils on the corners
        gcyl(x, y, 0.05, H - 0.08, H + 0.08, M("#b87333", 0.35, 0.8), 16)
        for z in (H - 0.04, H, H + 0.04):
            gcyl(x, y, 0.065, z, z + 0.015, M("#b87333", 0.35, 0.8), 16)
        gsph(x, y, H + 0.12, 0.05, M("#c8a8ff", 0.2, 0.0, 2.0))
    gbox(0.22, -0.34, 0.4, -0.18, H - 0.08, H - 0.02, M("#3a3d42", 0.5))          # battery pack
    gbox(0.26, -0.3, 0.3, -0.22, H - 0.02, H, M("#d0281f", 0.4))


def sp_phase_disc():
    """The gadget's dial: lit half toward +X (turned 180 degrees for the other phase)."""
    gcyl(0, 0, 0.24, 0.0, 0.03, M("#5a6068", 0.4, 0.7), 40)
    gcyl(0, 0, 0.21, 0.03, 0.04, M("#1c1530", 0.5), 40)
    pts = [(math.cos(a) * 0.19, math.sin(a) * 0.19) for a in [(-math.pi / 2 + i * math.pi / 20) for i in range(21)]]
    gprism(pts, 0.04, 0.05, M("#c8a8ff", 0.3, 0.0, 1.2))


def sp_toggle():
    """False bottom: a crate whose secret drawer pops on a shared remote (aerial and coloured lamp)."""
    gbox(-S, -S, S, S, 0.0, H - 0.06, M(WOOD, 0.8), 0.02)
    for z in (0.1, 0.34, 0.58):                                                   # planking
        gbox(-S - 0.004, -S - 0.004, S + 0.004, S + 0.004, z, z + 0.015, M(WOOD_D, 0.8))
    gbox(-S + 0.03, -S + 0.03, S - 0.03, S - 0.03, H - 0.06, H - 0.03, PM("#e07a3f"))      # coloured lid
    gbox(-0.3, -S - 0.16, 0.3, -S + 0.02, 0.06, 0.24, M(WOOD_L, 0.8))             # drawer sliding out (-Y side)
    gbox(-0.26, -S - 0.14, 0.26, -S + 0.0, 0.2, 0.25, M("#2b2e31", 0.6))          # ...with something in it
    for k in range(3):
        gbox(-0.22 + k * 0.15, -S - 0.12, -0.12 + k * 0.15, -S - 0.04, 0.24, 0.29, M(WHITE, 0.6))
    gbox(0.18, 0.18, 0.36, 0.36, H - 0.03, H + 0.05, M("#3a3d42", 0.5))           # receiver box
    gcyl(0.27, 0.27, 0.006, H + 0.05, H + 0.4, M(CHROME, 0.3, 0.8), 6)           # aerial
    gsph(-0.25, -0.25, H, 0.07, PM("#e07a3f"))                                    # group lamp


def sp_wheel():
    """The getaway case: a hard-shell wheelie suitcase lying on its back, handle up."""
    for x in (-0.3, 0.3):
        for y in (-0.3, 0.3):
            gcyl_y(y - 0.035, y + 0.035, x, 0.06, 0.06, M(BLACK, 0.8), 20)
            gbox(x - 0.04, y - 0.05, x + 0.04, y + 0.05, 0.08, 0.12, M("#3a3d42", 0.5))
    gbox(-S, -S, S, S, 0.1, H - 0.2, PM("#56a874", 0.35), 0.06)                 # shell
    for x in (-0.25, 0.0, 0.25):                                                  # moulded ribs
        gbox(x - 0.03, -S - 0.005, x + 0.03, S + 0.005, H - 0.22, H - 0.19, PM("#56a874", 0.35))
    gbox(-S - 0.005, -S - 0.005, S + 0.005, S + 0.005, 0.32, 0.35, M("#2b2e31", 0.5))    # zip line
    gcyl_x(0.36, S + 0.08, -0.12, 0.3, 0.015, M(CHROME, 0.3, 0.8))              # telescopic handle
    gcyl_x(0.36, S + 0.08, 0.12, 0.3, 0.015, M(CHROME, 0.3, 0.8))
    gbox(S + 0.06, -0.15, S + 0.1, 0.15, 0.27, 0.33, M(BLACK, 0.6))
    gbox(-0.1, -0.12, 0.1, 0.12, H - 0.19, H - 0.16, M("#f2c230", 0.5))          # luggage tag


def sp_parcel():
    """The clean paperwork: registered parcels, wax seals, official stamps and a manifest."""
    paper = M("#c49a64", 0.85)
    gbox(-S, -S, S, S, 0.0, 0.5, paper, 0.02)
    gbox(-0.3, -0.34, 0.26, 0.2, 0.5, 0.72, M("#d8c49a", 0.85), 0.02)
    tw = M("#efe4c8", 0.9)
    for (x0, y0, x1, y1, z0, z1) in ((-S, -S, S, S, 0.0, 0.5), (-0.3, -0.34, 0.26, 0.2, 0.5, 0.72)):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        gbox(cx - 0.012, y0 - 0.004, cx + 0.012, y1 + 0.004, z1 - 0.001, z1 + 0.006, tw)
        gbox(x0 - 0.004, cy - 0.012, x1 + 0.004, cy + 0.012, z1 - 0.001, z1 + 0.006, tw)
        gbox(cx - 0.012, y1, cx + 0.012, y1 + 0.006, z0, z1, tw)
        gbox(x1, cy - 0.012, x1 + 0.006, cy + 0.012, z0, z1, tw)
    gcyl(-0.02, -0.07, 0.06, 0.72, 0.74, M("#a8243f", 0.4), 20)                   # wax seal
    gbox(-S - 0.004, -S - 0.004, S + 0.004, S + 0.004, 0.08, 0.16, M("#1f5fb8", 0.5))    # REGISTERED band
    for k in range(6):
        gbox(-S - 0.006, -S + k * 0.15, -S - 0.002, -S + k * 0.15 + 0.07, 0.08, 0.16, M(WHITE, 0.5))
    gbox(0.1, S, 0.36, S + 0.005, 0.22, 0.4, M(WHITE, 0.4))                     # address label + barcode
    for k in range(9):
        gbox(0.13 + k * 0.024, S + 0.004, 0.13 + k * 0.024 + (0.012 if k % 3 else 0.006), S + 0.008, 0.25, 0.33, M(BLACK))
    for (x, y) in ((0.26, -0.3), (0.3, -0.12)):                                   # postage stamps
        gbox(x - 0.05, y - 0.05, x + 0.05, y + 0.05, 0.5, 0.505, M("#d0281f", 0.5))
        gbox(x - 0.03, y - 0.03, x + 0.03, y + 0.03, 0.505, 0.508, M("#f2c230", 0.5))
    o = gbox(-0.4, 0.1, -0.12, 0.4, 0.5, 0.505, M(WHITE, 0.5))                   # manifest on a clip
    gbox(-0.3, 0.1, -0.22, 0.14, 0.505, 0.52, M(CHROME, 0.3, 0.8))
    for k in range(4):
        gbox(-0.37, 0.18 + k * 0.05, -0.16, 0.19 + k * 0.05, 0.505, 0.507, M("#6f7c86", 0.6))


def sp_crystal():
    """The home-brew lab: a padded case of bubbling flasks and glowing blue crystal. Do not knock."""
    gbox(-S, -S, S, S, 0.0, 0.3, M("#2b2e31", 0.5), 0.03)                       # case
    gbox(-S + 0.04, -S + 0.04, S - 0.04, S - 0.04, 0.3, 0.31, M("#5a3f6e", 0.9))  # foam
    # lid propped open behind
    gbox(-S, S - 0.04, S, S, 0.3, 0.75, M("#2b2e31", 0.5), 0.02)
    gbox(-S + 0.04, S - 0.05, S - 0.04, S - 0.04, 0.34, 0.71, M("#5a3f6e", 0.9))
    glass = M("#d8f4f8", 0.05, 0.1)
    for (x, y, r, h, liq) in ((-0.22, -0.18, 0.1, 0.34, "#2fa8c0"), (0.02, -0.2, 0.08, 0.42, "#7fd04a"),
                              (0.24, -0.16, 0.09, 0.3, "#2fa8c0")):
        gsph(x, y, 0.31 + r, r, glass)                                            # round-bottom flask
        gcyl(x, y, r * 0.35, 0.31 + r, 0.31 + h, glass, 12)
        gsph(x, y, 0.31 + r * 0.8, r * 0.85, M(liq, 0.1, 0.0, 0.9), (1, 1, 0.7))
        for k in range(3):                                                        # bubbles
            gsph(x + (k - 1) * 0.02, y, 0.31 + h + 0.03 + k * 0.04, 0.018, M(liq, 0.1, 0.0, 0.8))
    gl = M("#6fe0d8", 0.1, 0.0, 0.9)
    deep = M("#2f78c0", 0.1, 0.0, 0.6)
    for (x, y, r, h, m) in ((-0.15, 0.12, 0.07, 0.24, gl), (0.0, 0.16, 0.05, 0.18, deep), (0.16, 0.1, 0.06, 0.22, gl),
                            (0.28, 0.18, 0.04, 0.14, deep), (-0.3, 0.16, 0.04, 0.12, deep)):
        gcyl(x, y, r, 0.31, 0.31 + h, m, 6)
        gcone(x, y, r, 0.0, 0.31 + h, 0.37 + h, m, 6)
    hazard_band(0.24, 0.29)


def sp_clock():
    """The tea trolley: an urn, cups and biscuits, and the kitchen clock the break runs by."""
    steel = M(CHROME, 0.3, 0.8)
    for x in (-0.36, 0.36):
        for y in (-0.36, 0.36):
            gcyl(x, y, 0.02, 0.06, H - 0.12, steel, 10)
            gsph(x, y, 0.04, 0.04, M(BLACK, 0.6))                                 # castors
    gbox(-S, -S, S, S, 0.2, 0.23, PM("#8a5a2a", 0.5))                            # lower shelf
    gbox(-S, -S, S, S, H - 0.15, H - 0.12, PM("#8a5a2a", 0.5))                   # top tray
    gcyl(-0.16, 0.08, 0.16, H - 0.12, H + 0.22, steel, 24)                        # urn
    gcyl(-0.16, 0.08, 0.17, H + 0.2, H + 0.24, M(BLACK, 0.5), 24)
    gsph(-0.16, 0.08, H + 0.26, 0.03, M(BLACK, 0.5))
    gbox(-0.16, -0.12, -0.12, -0.06, H + 0.02, H + 0.05, M(BLACK, 0.5))           # tap
    for (x, y) in ((0.18, -0.26), (0.32, -0.12), (0.18, 0.02)):                   # cups and saucers
        gcyl(x, y, 0.06, H - 0.12, H - 0.11, M(WHITE, 0.4), 16)
        gcyl(x, y, 0.04, H - 0.11, H - 0.04, M(WHITE, 0.4), 16)
        gcyl(x, y, 0.034, H - 0.05, H - 0.045, M("#8a5a2a", 0.3), 12)
    gcyl(0.22, 0.26, 0.1, H - 0.12, H - 0.1, M(WHITE, 0.4), 20)                  # plate of biscuits
    for k in range(5):
        a = k * math.tau / 5
        gcyl(0.22 + math.cos(a) * 0.05, 0.26 + math.sin(a) * 0.05, 0.035, H - 0.1, H - 0.085, M("#c8955a", 0.8), 12)
    gold = M(BRASS, 0.25, 0.85)                                                   # the kitchen clock (lying on the lower shelf front)
    gcyl(0.0, -0.1, 0.17, 0.23, 0.27, gold, 32)
    gcyl(0.0, -0.1, 0.15, 0.27, 0.275, M(WHITE, 0.3), 32)
    gbox(-0.01, -0.22, 0.01, -0.1, 0.275, 0.285, M(BLACK))
    gbox(0.0, -0.11, 0.09, -0.09, 0.275, 0.285, M(BLACK))
    for k in range(4):                                                            # steam
        gsph(-0.16 + (k % 2) * 0.03, 0.08, H + 0.32 + k * 0.07, 0.04 + k * 0.01, M("#eef1f4", 0.9))


def sp_tall():
    """One layer of the wall: cartons stacked and shrink-wrapped on a pallet."""
    gbox(-S, -S, S, S, 0.0, 0.08, M(WOOD_L, 0.8))
    for (x0, y0, x1, y1) in ((-0.4, -0.4, 0.0, 0.0), (0.02, -0.4, 0.4, 0.0), (-0.4, 0.02, 0.4, 0.4)):
        gbox(x0, y0, x1, y1, 0.08, H - 0.02, M("#bf9563", 0.85), 0.01)
    gbox(-0.415, -0.415, 0.415, 0.415, 0.08, H, PM("#a9825a", 0.15))            # the wrap (tinted film)
    for z in (0.25, 0.5):
        gbox(-0.42, -0.42, 0.42, 0.42, z, z + 0.02, M("#e8eef2", 0.1))           # wrap bands


def sp_magnet():
    """The cash safe: heavy steel, combination dial, banknotes in the door; it creeps toward magnets."""
    steel = M("#5a6068", 0.4, 0.75)
    gbox(-S, -S, S, S, 0.0, H - 0.04, steel, 0.04)
    gbox(-S + 0.03, -S - 0.01, S - 0.03, -S + 0.02, 0.06, H - 0.1, M("#4a5058", 0.35, 0.8))   # door (-Y side)
    gcyl_y(-S - 0.04, -S, 0.08, 0.42, 0.1, M(CHROME, 0.25, 0.85))               # combination dial
    gcyl_y(-S - 0.05, -S - 0.03, 0.08, 0.42, 0.035, M(BLACK, 0.5))
    for z in (0.2, 0.6):
        gbox(-0.3, -S - 0.03, -0.24, -S, z - 0.06, z + 0.06, M(CHROME, 0.3, 0.8))   # hinges
    gbox(0.2, -S - 0.06, 0.3, -S, 0.25, 0.28, M(CHROME, 0.3, 0.8))               # handle
    cash = M("#7fb06a", 0.7)
    for k in range(4):                                                            # notes poking out of the door
        gbox(-0.1 + k * 0.08, -S - 0.08, -0.04 + k * 0.08, -S, 0.66 - k * 0.02, 0.67 - k * 0.02, cash)
    for (x, y, z) in ((-0.2, -0.15, H - 0.04), (0.05, 0.1, H - 0.04), (0.22, -0.2, H - 0.04)):   # bundles on top
        gbox(x - 0.11, y - 0.06, x + 0.11, y + 0.06, z, z + 0.05, cash)
        gbox(x - 0.02, y - 0.065, x + 0.02, y + 0.065, z, z + 0.055, M(WHITE, 0.6))
    red = PM("#c23b35", 0.4)                                                      # magnet badge on top
    for i in range(10):
        a = math.pi + i * math.pi / 9
        gcyl(0.25 + math.cos(a) * 0.1, 0.22 + math.sin(a) * 0.1, 0.03, H - 0.04, H + 0.03, red, 10)
    for x in (0.15, 0.35):
        gcyl(x, 0.28, 0.03, H - 0.04, H + 0.03, M(CHROME, 0.3, 0.8), 10)


def _brick(x0, y0, x1, y1, z0, z1, wrap="#efe9df", tape="#c8a86a"):
    gbox(x0, y0, x1, y1, z0, z1, M(wrap, 0.25), 0.015)                           # cling-filmed brick
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    gbox(x0 - 0.003, cy - 0.025, x1 + 0.003, cy + 0.025, z0, z1 + 0.004, M(tape, 0.5))   # parcel tape
    gbox(cx - 0.025, y0 - 0.003, cx + 0.025, y1 + 0.003, z0, z1 + 0.004, M(tape, 0.5))


def sp_contraband():
    """White powder: a sports bag split open on a stack of taped bricks, with a little spilled."""
    gbox(-S, -S, S, S, 0.0, 0.06, M(WOOD, 0.8))
    for (x0, y0) in ((-0.4, -0.4), (0.02, -0.4), (-0.4, 0.02), (0.02, 0.02)):
        _brick(x0, y0, x0 + 0.38, y0 + 0.38, 0.06, 0.2)
    _brick(-0.3, -0.3, 0.06, 0.06, 0.2, 0.34)
    _brick(0.04, -0.1, 0.36, 0.26, 0.2, 0.32)
    bag = M("#1f3f8a", 0.7)                                                       # the bag, unzipped
    gbox(-0.42, 0.1, 0.42, 0.42, 0.06, 0.44, bag, 0.08)
    gbox(-0.38, 0.12, 0.38, 0.4, 0.44, 0.46, M("#e8e2d0", 0.5))                  # powder at the mouth
    gcyl_x(-0.3, 0.3, 0.26, 0.47, 0.02, M(BLACK, 0.5))                           # strap
    gbox(-0.42, 0.24, 0.42, 0.28, 0.2, 0.24, M(WHITE, 0.6))                      # side stripe
    gcyl(0.3, -0.3, 0.1, 0.34, 0.36, M("#f6f4ee", 0.9), 20)                       # spilled heap
    gcone(0.3, -0.3, 0.08, 0.0, 0.36, 0.42, M("#f6f4ee", 0.9), 20)


def sp_contraband_weed():
    """Weed: a grow crate of leafy plants and fat zip bags of buds."""
    gbox(-S, -S, S, S, 0.0, 0.3, M("#2b2e31", 0.6), 0.02)                       # grow tray
    gbox(-S + 0.03, -S + 0.03, S - 0.03, S - 0.03, 0.28, 0.3, M("#4a3426", 0.95))   # soil
    leaf = M("#3f8a3a", 0.7)
    leaf_l = M("#5fae4a", 0.7)
    for (px, py) in ((-0.2, -0.2), (0.2, 0.2), (-0.22, 0.2)):
        gcyl(px, py, 0.015, 0.3, 0.62, M("#4f7a3a", 0.8), 8)
        for t in range(3):                                                        # tiers of seven-fingered leaves
            z = 0.42 + t * 0.09
            for k in range(7):
                a = k * math.tau / 7 + t * 0.4
                ln = 0.15 - t * 0.03
                o = gbox(px, py - 0.018, px + ln, py + 0.018, z, z + 0.01, leaf if k % 2 else leaf_l)
                spin(o, (0, -0.25, a), pivot=(px, -py, z))
        gsph(px, py, 0.66, 0.04, leaf_l, (1, 1, 1.6))                             # cola
    bag = M("#e8f0e8", 0.1)
    for (x, y) in ((0.2, -0.22), (0.3, -0.05)):                                   # zip bags of buds
        gbox(x - 0.1, y - 0.07, x + 0.1, y + 0.07, 0.3, 0.38, bag, 0.02)
        gbox(x - 0.1, y - 0.075, x - 0.08, y + 0.075, 0.3, 0.385, M("#d0281f", 0.5))
        for k in range(4):
            gsph(x - 0.05 + k * 0.035, y + (k % 2) * 0.02 - 0.01, 0.34, 0.03, M("#6a9a3a", 0.8))
    gbox(-S - 0.004, -S - 0.004, S + 0.004, -S + 0.004, 0.1, 0.18, M("#7fd04a", 0.4, 0.0, 0.4))   # grow-lamp glow strip


def sp_contraband_pills():
    """Party pills: jars and blister packs of brightly coloured tablets in a cool box."""
    gbox(-S, -S, S, S, 0.0, 0.3, M(WHITE, 0.4), 0.04)                           # cool box
    gbox(-S, -S, S, S, 0.3, 0.34, M("#3f7fd0", 0.4), 0.02)
    gbox(-0.08, -S - 0.02, 0.08, -S, 0.22, 0.28, M("#3f7fd0", 0.4))
    cols = ["#e85a9a", "#f2c230", "#5cc8d8", "#7fd04a", "#a86ad8"]
    for k, (x, y) in enumerate(((-0.25, -0.22), (0.0, -0.25), (0.25, -0.2), (-0.2, 0.12))):
        gcyl(x, y, 0.09, 0.34, 0.56, M("#e8f4f8", 0.05, 0.1), 20)               # jar
        gcyl(x, y, 0.095, 0.56, 0.6, M(cols[k], 0.4), 20)                        # lid
        for j in range(6):
            gsph(x + math.cos(j) * 0.04, y + math.sin(j) * 0.04, 0.38 + (j % 3) * 0.05, 0.03, M(cols[(k + j) % 5], 0.3), (1, 1, 0.5))
    for k in range(3):                                                            # blister packs
        y = 0.04 + k * 0.12
        gbox(0.08, y, 0.4, y + 0.1, 0.34 + k * 0.01, 0.35 + k * 0.01, M("#c8ccd2", 0.3, 0.6))
        for j in range(5):
            gsph(0.12 + j * 0.06, y + 0.05, 0.36 + k * 0.01, 0.022, M(cols[(k + j) % 5], 0.3), (1, 1, 0.6))


SPECIALS = [sp_arrow, sp_arrow_sign, sp_phase, sp_phase_disc, sp_toggle, sp_wheel, sp_parcel, sp_crystal,
            sp_clock, sp_tall, sp_magnet, sp_contraband, sp_contraband_weed, sp_contraband_pills]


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
