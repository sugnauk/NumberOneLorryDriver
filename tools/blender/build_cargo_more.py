"""More themed cargo: exotic animals, boatyard and race team.

Same conventions as build_cargo.py (canonical footprints, grid cell (x, y) at
Blender (x, -y), floor at z = 0, kept low so it reads from above).

    python tools/blender/build_cargo_more.py            # every object here
    python tools/blender/build_cargo_more.py -- kart    # just some
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from build_cargo import (  # noqa: E402
    BLACK, BRASS, CHROME, WHITE, WOOD, WOOD_D, WOOD_L, LEAF, LEAF_D, SOIL,
    M, ba, brass, chrome, ellipse, gbox, gcone, gcyl, gcyl_x, gcyl_y, gprism, gsph, gtorus, hull,
    move, rot_z, rounded_rect, spin, _mats, OUT,
)

from build_assets import sweep, rect_prof, circle_prof, trough_prof, smooth_path, tube  # noqa: E402

STRAW = "#e2c76a"
SAND = "#e6cf96"
WATER = "#5fc4d8"
CRATE = "#b8894e"


# ---------------------------------------------------------------------------
# Shared bits
# ---------------------------------------------------------------------------

def straw(x0, y0, x1, y1, z):
    gbox(x0, y0, x1, y1, z, z + 0.03, M(STRAW, 0.95))
    n = int((x1 - x0) * 6) + 2
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        y = y0 + (y1 - y0) * ((i * 37) % 10) / 10.0
        o = gbox(x - 0.06, y - 0.006, x + 0.06, y + 0.006, z + 0.03, z + 0.04, M("#c9a84a", 0.95))
        rot_z(o, (i * 53) % 180)


def slat_crate(x0, y0, x1, y1, h, mat=None, open_top=True, bars=None):
    """Open-topped transport crate with corner posts and side slats."""
    w = mat or M(CRATE, 0.75)
    d = M("#8a6236", 0.75)
    gbox(x0, y0, x1, y1, 0.0, 0.05, d)                                   # base
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        gbox(x - 0.04 if x == x1 else x, y - 0.04 if y == y1 else y,
             x + 0.04 if x == x0 else x, y + 0.04 if y == y0 else y, 0.0, h, d)
    for z in (0.12, h * 0.55, h - 0.06):
        gbox(x0, y0, x1, y0 + 0.03, z, z + 0.06, w)
        gbox(x0, y1 - 0.03, x1, y1, z, z + 0.06, w)
        gbox(x0, y0, x0 + 0.03, y1, z, z + 0.06, w)
        gbox(x1 - 0.03, y0, x1, y1, z, z + 0.06, w)
    if bars:
        for k in range(1, bars):
            x = x0 + (x1 - x0) * k / bars
            gbox(x - 0.012, y0 - 0.005, x + 0.012, y0 + 0.02, 0.05, h, M("#3a3d44", 0.4, 0.6))
            gbox(x - 0.012, y1 - 0.02, x + 0.012, y1 + 0.005, 0.05, h, M("#3a3d44", 0.4, 0.6))
    if not open_top:
        gbox(x0, y0, x1, y1, h, h + 0.03, w)


def label(x0, y0, x1, y1, z, text_col="#d9473f"):
    """Stencilled 'THIS WAY UP' style label on a crate side (facing +y)."""
    gbox(x0, y1, x1, y1 + 0.004, z, z + 0.08, M(WHITE, 0.9))
    gbox(x0 + 0.02, y1 + 0.003, x1 - 0.02, y1 + 0.006, z + 0.03, z + 0.05, M(text_col))


def eye(x, y, z, r=0.022):
    gsph(x, y, z, r, M(WHITE, 0.3))
    gsph(x + r * 0.35, y, z + r * 0.1, r * 0.55, M(BLACK, 0.2))


# ---------------------------------------------------------------------------
# Exotic animals
# ---------------------------------------------------------------------------

def parrot_cage():
    gcyl(0.0, 0.0, 0.34, 0.0, 0.06, M(BRASS, 0.35, 0.8), 32)            # tray
    gcyl(0.0, 0.0, 0.32, 0.06, 0.08, M(SAND, 0.9), 32)
    for k in range(20):                                                 # bars
        a = k * math.tau / 20
        gcyl(math.cos(a) * 0.32, math.sin(a) * 0.32, 0.008, 0.06, 0.62, M(BRASS, 0.35, 0.8), 8)
    for z in (0.3, 0.62):
        gtorus(0.0, 0.0, z, 0.32, 0.012, M(BRASS, 0.35, 0.8))
    gsph(0.0, 0.0, 0.62, 0.32, M(BRASS, 0.35, 0.8), (1, 1, 0.35))      # domed top
    gtorus(0.0, 0.0, 0.8, 0.05, 0.015, M(BRASS, 0.35, 0.8))             # hanging ring
    gcyl_x(-0.25, 0.25, 0.0, 0.3, 0.015, M(WOOD_D), 8)                   # perch
    # parrot: red body, blue and yellow wings, curved beak
    gsph(0.0, 0.0, 0.42, 0.09, M("#d9473f", 0.5), (0.9, 0.8, 1.3))
    gsph(0.0, 0.0, 0.54, 0.07, M("#d9473f", 0.5))
    for s in (-1, 1):
        gsph(-0.01, s * 0.07, 0.42, 0.06, M("#3f7fd0", 0.5), (0.8, 0.5, 1.3))
        gsph(-0.01, s * 0.075, 0.38, 0.04, M("#f2c84b", 0.5), (0.8, 0.5, 1.0))
        eye(0.04, s * 0.05, 0.56, 0.015)
    gcone(0.08, 0.0, 0.03, 0.0, 0.5, 0.56, M("#2a2622", 0.4), 12)       # beak
    gsph(0.065, 0.0, 0.535, 0.03, M(WHITE, 0.6))
    gbox(-0.12, -0.03, -0.02, 0.03, 0.22, 0.38, M("#3f7fd0", 0.5))      # tail
    gcyl(0.2, 0.18, 0.04, 0.08, 0.12, M("#c8ccd2", 0.3))                # seed bowl
    gcyl(0.2, 0.18, 0.035, 0.12, 0.125, M("#c9a84a", 0.9))


def tortoise():
    """Giant tortoise on straw: domed shell with raised scutes, scaly legs, lettuce lunch."""
    gbox(-0.42, -0.42, 0.42, 0.42, 0.0, 0.04, M(WOOD, 0.8), 0.01)
    straw(-0.4, -0.4, 0.4, 0.4, 0.04)
    shell, scute = M("#6a5a2a", 0.6), M("#8a7a3a", 0.55)
    skin = M("#8a8a72", 0.85)
    for x, y in ((-0.18, -0.2), (0.18, -0.2), (-0.18, 0.2), (0.18, 0.2)):                # legs
        gsph(x * 1.1, y * 1.15, 0.12, 0.07, skin, (1.0, 1.0, 1.2))
        for k in range(3):
            gsph(x * 1.15 + (k - 1) * 0.025, y * 1.25, 0.08, 0.014, M("#d8d0b0", 0.6))       # claws
    gsph(0.0, -0.02, 0.18, 0.31, shell, (1.0, 1.15, 0.85))                                # carapace
    gtorus(0.0, -0.02, 0.14, 0.3, 0.03, M("#5a4a22", 0.6), 40)                            # marginal rim
    for k in range(11):                                                                 # marginal scutes
        a = k * math.tau / 11
        gsph(math.cos(a) * 0.3, -0.02 + math.sin(a) * 0.34, 0.16, 0.05, scute, (1, 1, 0.5))
    for x, y, z in ((0.0, -0.02, 0.44), (0.0, -0.22, 0.38), (0.0, 0.18, 0.38), (-0.16, -0.1, 0.36), (0.16, -0.1, 0.36),
                    (-0.16, 0.08, 0.36), (0.16, 0.08, 0.36)):
        gsph(x, y, z, 0.085, scute, (1.0, 1.0, 0.35))                                      # vertebral and costal
        gtorus(x, y, z + 0.005, 0.07, 0.008, M("#4a3a18", 0.6), 16)                          # growth rings
    tube([(0.0, -0.3, 0.16), (0.0, -0.4, 0.2), (0.0, -0.44, 0.22)], [0.055, 0.05, 0.045], skin, 12)   # neck
    gsph(0.0, -0.46, 0.23, 0.06, skin, (0.9, 1.2, 0.8))                                    # head
    for s in (-1, 1):
        gsph(s * 0.04, -0.47, 0.25, 0.012, M(BLACK, 0.2))
    tube([(-0.03, -0.51, 0.21), (0.0, -0.52, 0.205), (0.03, -0.51, 0.21)], 0.004, M("#3a3a2a", 0.5), 4)
    gsph(0.0, 0.36, 0.12, 0.03, skin, (1, 1.6, 0.8))                                       # tail
    for k in range(4):                                                                  # lettuce
        gsph(0.25 + (k % 2) * 0.06, -0.3 + (k // 2) * 0.05, 0.06, 0.06, M("#8fc85a", 0.7), (1.2, 1.0, 0.35))
    gsph(-0.3, -0.32, 0.07, 0.04, M("#e5584f", 0.5))                                       # strawberry
    gcyl(-0.3, 0.3, 0.07, 0.04, 0.08, M("#c0c4c8", 0.3, 0.6), 18)                           # water bowl
    gcyl(-0.3, 0.3, 0.06, 0.07, 0.075, M("#7fc8e0", 0.05), 18)


def penguins():
    """Ice floe with a huddle of emperor penguins, a chick on dad's feet, and a fish bucket."""
    tray = M("#3f6f9a", 0.4, 0.3)
    gprism(rounded_rect(-0.45, -0.42, 1.45, 0.42, 0.12), 0.0, 0.08, tray)
    gprism(rounded_rect(-0.42, -0.39, 1.42, 0.39, 0.1), 0.08, 0.1, M("#5fb4d8", 0.05, 0.1))   # water
    floe = [(-0.32, -0.3), (0.4, -0.34), (1.1, -0.28), (1.36, 0.0), (1.2, 0.3), (0.5, 0.34), (-0.2, 0.3), (-0.38, 0.05)]
    gprism(floe, 0.06, 0.16, M("#e8f4f8", 0.2))
    gprism([(x * 0.97 + 0.015, y * 0.92) for x, y in floe], 0.16, 0.18, M(WHITE, 0.4))
    for x, y in ((1.3, 0.3), (-0.35, -0.32), (0.9, 0.36)):                                # small bergs
        gsph(x, y, 0.1, 0.06, M("#d8eef6", 0.15), (1.3, 1, 0.8))
    def penguin(x, y, h, rot=0.0, chick=False):
        body = M("#1c1d21", 0.4)
        sz = 0.55 if chick else 1.0
        if chick:
            gsph(x, y, 0.18 + 0.08 * sz, 0.07, M("#a8a8a8", 0.9), (1, 1, 1.3))
            gsph(x, y, 0.18 + 0.19 * sz, 0.05, M(BLACK, 0.5))
            gsph(x + 0.03, y, 0.18 + 0.18 * sz, 0.035, M(WHITE, 0.5), (0.7, 1, 0.8))
            return
        gsph(x, y, 0.18 + 0.17 * h, 0.12, body, (1, 1, 1.6 * h))
        gsph(x + 0.055, y, 0.18 + 0.15 * h, 0.1, M(WHITE, 0.45), (0.7, 0.85, 1.5 * h))       # white front
        gsph(x + 0.06, y, 0.18 + 0.27 * h, 0.06, M("#f2c84b", 0.4), (0.5, 0.8, 0.8))          # neck blush
        gsph(x, y, 0.18 + 0.38 * h, 0.075, body)                                           # head
        for s in (-1, 1):
            gsph(x + 0.02, y + s * 0.06, 0.18 + 0.38 * h, 0.022, M("#f2a83b", 0.4), (0.8, 0.4, 1))   # ear patch
            gsph(x + 0.05, y + s * 0.03, 0.18 + 0.4 * h, 0.01, M(WHITE, 0.2))
            o = gsph(x - 0.02, y + s * 0.12, 0.18 + 0.15 * h, 0.06, body, (0.5, 0.25, 1.4))    # flippers
            gsph(x + 0.05, y + s * 0.04, 0.185, 0.03, M("#3a3a3a", 0.6), (1.4, 0.8, 0.4))     # feet
        tube([(x + 0.05, y, 0.18 + 0.37 * h), (x + 0.1, y, 0.18 + 0.35 * h), (x + 0.13, y, 0.18 + 0.33 * h)],
             [0.018, 0.012, 0.005], M("#2a2a2a", 0.4), 6)                                  # beak
        gbox(x + 0.08, y - 0.006, x + 0.11, y + 0.006, 0.18 + 0.34 * h, 0.18 + 0.345 * h, M("#f28a2a", 0.4))
    penguin(-0.05, 0.05, 1.05)
    penguin(0.45, -0.12, 0.95)
    penguin(0.95, 0.08, 1.1)
    penguin(0.56, 0.12, 1.0, chick=True)
    gcyl(1.2, -0.18, 0.08, 0.18, 0.32, M("#c8ccd2", 0.3, 0.6), 18)                           # fish bucket
    gtorus(1.2, -0.18, 0.32, 0.08, 0.008, M("#8a9098", 0.3, 0.6), 18)
    for k in range(3):
        gsph(1.18 + k * 0.03, -0.18 + (k - 1) * 0.03, 0.33, 0.03, M("#a8b8c8", 0.2, 0.5), (1.8, 0.6, 0.6))
    gsph(0.2, -0.22, 0.19, 0.03, M("#a8b8c8", 0.2, 0.5), (2.0, 0.7, 0.5))                   # dropped fish


def crocodile():
    gbox(-0.45, -0.38, 2.45, 0.38, 0.0, 0.14, M("#5f6f78", 0.4, 0.4))    # steel trough
    gbox(-0.4, -0.33, 2.4, 0.33, 0.14, 0.15, M(WATER, 0.05))            # a little water
    for x in (-0.45, 2.42):
        gbox(x, -0.38, x + 0.03, 0.38, 0.14, 0.32, M("#5f6f78", 0.4, 0.4))
    croc = M("#4a6a3a", 0.6)
    belly = M("#a8b878", 0.7)
    gsph(1.0, 0.0, 0.2, 0.24, croc, (2.6, 0.9, 0.42))                   # body
    gsph(1.0, 0.0, 0.16, 0.22, belly, (2.4, 0.85, 0.3))
    for k in range(10):                                                 # back scutes
        x = 0.4 + k * 0.13
        gcone(x, -0.06, 0.03, 0.0, 0.26, 0.31, M("#3a5a2a", 0.6), 6)
        gcone(x, 0.06, 0.03, 0.0, 0.26, 0.31, M("#3a5a2a", 0.6), 6)
    for k in range(6):                                                  # tail, tapering
        x = 1.6 + k * 0.14
        r = 0.13 - k * 0.018
        gsph(x, math.sin(k * 0.7) * 0.06, 0.2, r, croc, (1.4, 1, 0.7))
    gsph(0.25, 0.0, 0.22, 0.14, croc, (1.2, 0.9, 0.6))                  # head
    gbox(-0.35, -0.09, 0.2, 0.09, 0.15, 0.24, croc, 0.04)               # snout
    gbox(-0.35, -0.08, 0.2, 0.08, 0.18, 0.19, M("#7a2a2a"))             # mouth line
    for k in range(6):
        gcone(-0.3 + k * 0.09, 0.085, 0.012, 0.0, 0.17, 0.2, M(WHITE, 0.3), 6)
        gcone(-0.3 + k * 0.09, -0.085, 0.012, 0.0, 0.17, 0.2, M(WHITE, 0.3), 6)
    for s in (-1, 1):
        gsph(0.25, s * 0.08, 0.3, 0.04, croc)
        gsph(0.26, s * 0.09, 0.32, 0.022, M("#f2c84b", 0.2))
        gsph(0.27, s * 0.095, 0.32, 0.01, M(BLACK))
        for x in (0.6, 1.4):                                            # stubby legs
            gsph(x, s * 0.24, 0.12, 0.07, croc, (1.3, 1, 0.6))
    gbox(1.8, 0.36, 2.3, 0.39, 0.16, 0.28, M(WHITE, 0.9))               # DO NOT TAP sign
    gbox(1.84, 0.389, 2.26, 0.392, 0.2, 0.24, M("#d9473f"))


def flamingos():
    """L-shaped lagoon with a smooth rim: three flamingos on reed legs, lilies, rushes."""
    pond = [(-0.45, -0.45), (1.45, -0.45), (1.45, 0.45), (0.45, 0.45), (0.45, 1.45), (-0.45, 1.45)]
    gprism(pond, 0.0, 0.08, M("#8a8f96", 0.85))
    rim_path = [(-0.4, -0.4), (1.4, -0.4), (1.4, 0.4), (0.4, 0.4), (0.4, 1.4), (-0.4, 1.4)]
    pts = []
    for (ax, ay), (bx, by) in zip(rim_path, rim_path[1:] + rim_path[:1]):
        for k in range(8):
            pts.append((ax + (bx - ax) * k / 8, ay + (by - ay) * k / 8, 0.08))
    pts += pts[:2]
    sweep(pts, circle_prof(0.0, 0.0, 0.05, 10), M("#a8a49a", 0.9), caps=False, sharp=60)   # rounded stone rim
    gprism([(-0.36, -0.36), (1.36, -0.36), (1.36, 0.36), (0.36, 0.36), (0.36, 1.36), (-0.36, 1.36)], 0.08, 0.1,
           M("#5fc4d8", 0.05, 0.1))                                                     # water
    for x, y, r in ((1.1, 0.15, 0.07), (0.05, 1.1, 0.08), (0.25, 0.7, 0.06), (-0.2, -0.2, 0.06)):   # lily pads
        gcyl(x, y, r, 0.1, 0.106, M("#4f9a46", 0.6), 16)
    gsph(0.05, 1.1, 0.12, 0.025, M("#f08aa8", 0.4), (1, 1, 0.6))
    for x, y in ((1.32, -0.3), (1.28, -0.22), (-0.3, 1.3), (-0.22, 1.33), (0.3, 1.3)):         # rushes
        for k in range(3):
            tube([(x + k * 0.02, y, 0.08), (x + k * 0.03 - 0.02, y + 0.01, 0.4 + k * 0.05)], [0.008, 0.004], M(LEAF_D, 0.7), 5)
        gcyl(x + 0.02, y, 0.012, 0.32, 0.4, M("#6a4428", 0.8), 6)
    pink, pd = M("#f08aa8", 0.6), M("#d85a80", 0.6)
    for x, y, flip, head_down in ((0.0, -0.05, 1, False), (0.9, 0.0, -1, True), (0.0, 0.9, 1, False)):
        z = 0.42
        tube([(x, y, 0.1), (x, y, z - 0.05)], 0.008, pd, 5)                                # standing leg
        tube([(x + 0.02, y, 0.1 + 0.25), (x + 0.07, y, 0.24), (x + 0.0, y, z - 0.05)], 0.007, pd, 5)   # tucked leg
        gsph(x, y, z, 0.09, pink, (1.4, 0.9, 0.85))                                        # body
        gsph(x - 0.1 * flip, y, z + 0.03, 0.05, pd, (1.4, 0.8, 0.6))                        # tail feathers
        if head_down:                                                                   # feeding: neck dips to water
            neck = [(x + 0.08 * flip, y, z + 0.02), (x + 0.14 * flip, y, z + 0.12), (x + 0.2 * flip, y, z),
                    (x + 0.22 * flip, y, 0.16)]
            hx, hz = x + 0.22 * flip, 0.14
        else:                                                                           # classic S neck
            neck = [(x + 0.08 * flip, y, z + 0.02), (x + 0.13 * flip, y, z + 0.12), (x + 0.06 * flip, y, z + 0.22),
                    (x + 0.1 * flip, y, z + 0.32)]
            hx, hz = x + 0.12 * flip, z + 0.33
        tube(smooth_path(neck, 14), [0.026 - k * 0.0008 for k in range(15)], pink, 10)
        gsph(hx, y, hz, 0.035, pink)
        tube([(hx + 0.02 * flip, y, hz), (hx + 0.06 * flip, y, hz - 0.01), (hx + 0.07 * flip, y, hz - 0.04)],
             [0.016, 0.012, 0.006], M("#1c1d21", 0.4), 6)                                    # bent beak
        gsph(hx + 0.035 * flip, y, hz - 0.005, 0.014, M("#f2e6c8", 0.5))
        for s in (-1, 1):
            gsph(hx + 0.01 * flip, y + s * 0.026, hz + 0.01, 0.007, M(BLACK, 0.2))
            gsph(x, y + s * 0.07, z + 0.03, 0.05, pd, (1.4, 0.3, 0.6))                       # folded wings


def python_tank():
    gbox(-0.45, -0.38, 3.45, 0.38, 0.0, 0.08, M("#2a2d33", 0.5))        # base
    for y in (-0.38, 0.35):                                              # lid frame rails only
        gbox(-0.45, y, 3.45, y + 0.03, 0.5, 0.54, M("#2a2d33", 0.5))
    for k in range(9):                                                   # a few lid bars
        x = -0.4 + k * 0.475
        gbox(x - 0.01, -0.38, x + 0.01, 0.38, 0.52, 0.54, M("#5a5e66", 0.5, 0.4))
    for y in (-0.38, 0.35):
        gbox(-0.45, y, 3.45, y + 0.03, 0.08, 0.12, M("#2a2d33", 0.5))
    for x in (-0.45, 3.42):
        gbox(x, -0.38, x + 0.03, 0.38, 0.08, 0.5, M("#2a2d33", 0.5))
    for x in (0.55, 1.5, 2.45):                                          # frame posts on the glass edges only
        for y in (-0.38, 0.35):
            gbox(x - 0.015, y, x + 0.015, y + 0.03, 0.08, 0.5, M("#2a2d33", 0.5))
    gbox(-0.42, -0.36, 3.42, 0.36, 0.08, 0.1, M(SAND, 0.9))              # sand
    for x in (0.3, 1.7, 3.0):                                            # glass glints on the corners
        gbox(x, 0.365, x + 0.25, 0.37, 0.38, 0.4, M("#e8f8ff", 0.05, 0, 0.6))
    # snake: big S-curves of spheres, yellow with brown blotches
    pts = []
    for k in range(46):
        t = k / 45
        pts.append((-0.2 + t * 3.4, math.sin(t * math.tau * 1.6) * 0.18))
    for k, (x, y) in enumerate(pts):
        r = 0.08 if 4 < k < 40 else 0.08 * (min(k, 45 - k) / 5 + 0.3)
        gsph(x, y, 0.17, r, M("#e8c860" if k % 4 else "#8a6236", 0.4), (1.3, 1, 0.9))
    hx, hy = pts[-1]
    gsph(hx + 0.08, hy, 0.18, 0.07, M("#e8c860", 0.4), (1.5, 1, 0.8))
    for s in (-1, 1):
        gsph(hx + 0.12, hy + s * 0.04, 0.22, 0.012, M(BLACK))
    gbox(hx + 0.16, hy - 0.005, hx + 0.24, hy + 0.005, 0.17, 0.175, M("#d9473f"))   # tongue
    gbox(1.0, -0.3, 1.4, 0.0, 0.1, 0.24, M("#8a6a4a", 0.9), 0.04)        # log
    gcyl_x(2.0, 2.4, -0.15, 0.15, 0.06, M("#6a4a30", 0.9), 12)
    gbox(0.0, 0.37, 0.4, 0.38, 0.3, 0.45, M(WHITE, 0.9))                 # "MONTY" tag
    gcyl(3.2, -0.2, 0.06, 0.1, 0.16, M("#3f7fd0", 0.3))                  # water bowl


def giraffe_crate():
    """Giraffe lying in a straw-lined crate, long neck curving out over the foot to a cushion."""
    slat_crate(-0.45, -0.42, 2.45, 0.42, 0.34)
    straw(-0.4, -0.38, 2.4, 0.38, 0.05)
    coat, spot = M("#e8a23a", 0.7), M("#8a4a1a", 0.7)
    cream = M("#f2dcb0", 0.7)
    xs = [2.25 - k * 0.05 for k in range(38)]                                          # rump -> chest

    def body(i, t):
        e = max(0.0, math.sin(t * math.pi)) ** 0.35
        w = (0.05 + 0.2 * math.sin(t * math.pi) ** 0.6) * e + 0.005
        h = (0.06 + 0.16 * math.sin(t * math.pi) ** 0.6 + 0.03 * t) * e + 0.005
        return [(math.cos(a) * w, 0.22 + math.sin(a) * h) for a in [k * math.tau / 20 for k in range(20)]]

    sweep([(x, 0.0, 0.0) for x in xs], body, coat)
    for k in range(16):                                                                 # patches
        x = 0.6 + (k % 8) * 0.2 + (k // 8) * 0.1
        y = -0.12 + (k // 8) * 0.24
        gsph(x, y, 0.4 - abs(y) * 0.3, 0.06 + (k % 3) * 0.01, spot, (1.2, 1.0, 0.35))
    for x in (0.7, 1.9):                                                                # folded legs
        for s in (-1, 1):
            tube([(x, s * 0.16, 0.16), (x + 0.15, s * 0.26, 0.1), (x - 0.12, s * 0.3, 0.08)], 0.04, coat, 10)
            gsph(x - 0.14, s * 0.3, 0.08, 0.035, M("#3a2410", 0.6), (1.2, 1, 0.8))           # hooves
    tube([(2.25, 0.0, 0.32), (2.38, 0.05, 0.25), (2.36, 0.15, 0.12)], [0.025, 0.018, 0.012], coat, 8)   # tail
    gsph(2.36, 0.17, 0.1, 0.035, M("#3a2410", 0.9), (1, 1, 1.4))
    # long neck curving over the crate wall to the foot cell
    neck = [(0.4, 0.0, 0.42), (0.15, 0.05, 0.55), (0.0, 0.25, 0.58), (-0.02, 0.55, 0.48), (0.0, 0.85, 0.34)]
    tube(neck, [0.13, 0.1, 0.085, 0.075, 0.065], coat, 16)
    for k, (x, y, z) in enumerate(smooth_path(neck, 10)[1:-1]):                         # mane and patches
        gsph(x, y, z + 0.075 - k * 0.003, 0.03, spot, (1, 1.4, 0.5))
        if k % 2:
            gsph(x + 0.07, y, z, 0.035, spot, (0.4, 1.2, 1))
    gbox(-0.38, 0.62, 0.38, 1.42, 0.0, 0.16, M("#d9473f", 0.9), 0.06)                   # cushion
    gbox(-0.3, 0.7, 0.3, 1.34, 0.16, 0.17, M("#b83a32", 0.9))
    gsph(0.0, 1.0, 0.3, 0.1, coat, (1, 1.7, 0.85))                                       # head
    gsph(0.0, 1.2, 0.27, 0.075, cream, (1, 1.1, 0.8))                                    # muzzle
    for s in (-1, 1):
        gsph(s * 0.02, 1.27, 0.29, 0.012, M(BLACK, 0.4))                                 # nostrils
        gcyl(s * 0.05, 0.93, 0.013, 0.36, 0.46, coat, 8)                                 # ossicones
        gsph(s * 0.05, 0.93, 0.47, 0.024, M("#3a2410", 0.8))
        gsph(s * 0.08, 1.06, 0.34, 0.018, M(BLACK, 0.2))                                 # eyes
        gsph(s * 0.083, 1.065, 0.355, 0.012, M(BLACK, 0.4), (1.5, 1, 0.3))               # lashes
        gsph(s * 0.13, 0.94, 0.36, 0.045, coat, (1.6, 0.5, 0.45))                        # ears
    tube([(-0.05, 1.27, 0.23), (0.0, 1.29, 0.22), (0.05, 1.27, 0.23)], 0.005, M("#3a2410", 0.6), 4)   # smile
    label(1.7, -0.42, 2.3, 0.42, 0.2)


def meerkats():
    """Meerkat enclosure on the T: sandy mounds, burrows, sentry rock, log and a heat lamp."""
    shape = [(-0.45, -0.45), (2.45, -0.45), (2.45, 0.45), (1.45, 0.45), (1.45, 1.45), (0.55, 1.45), (0.55, 0.45),
             (-0.45, 0.45)]
    gprism(shape, 0.0, 0.08, M("#8a6236", 0.75))
    inner = [(-0.4, -0.4), (2.4, -0.4), (2.4, 0.4), (1.4, 0.4), (1.4, 1.4), (0.6, 1.4), (0.6, 0.4), (-0.4, 0.4)]
    gprism(inner, 0.08, 0.1, M("#e6cf96", 0.95))
    for x, y, r in ((0.0, 0.0, 0.3), (1.9, 0.05, 0.28), (1.0, 1.0, 0.26)):                 # mounds with burrows
        gsph(x, y, 0.1, r, M("#d8bc80", 0.95), (1, 1, 0.35))
        gsph(x + 0.08, y + 0.05, 0.17, 0.07, M("#3a2a1a", 0.95), (1.2, 1, 0.5))
        gtorus(x + 0.08, y + 0.05, 0.17, 0.08, 0.02, M("#c8a870", 0.95), 16)
    gsph(1.05, -0.1, 0.1, 0.22, M("#9a948a", 0.85), (1.3, 1, 0.9))                            # sentry rock
    gsph(1.2, -0.2, 0.12, 0.12, M("#8a847a", 0.85), (1.2, 1, 0.8))
    tube([(2.3, -0.3, 0.14), (1.6, -0.32, 0.14)], [0.07, 0.06], M("#7a5a3a", 0.9), 14)          # hollow log
    gcyl_x(2.3, 2.32, -0.3, 0.14, 0.05, M("#3a2a1a", 0.9), 14)
    for x, y in ((0.6, 1.3), (1.38, 0.55)):                                                # tufts
        for k in range(4):
            tube([(x + k * 0.02, y, 0.1), (x + k * 0.03 - 0.03, y + 0.01, 0.25)], [0.007, 0.003], M("#a8a050", 0.8), 4)
    gcyl(-0.3, 0.3, 0.012, 0.1, 0.62, M("#3a3d44", 0.4, 0.6), 8)                              # heat lamp
    tube([(-0.3, 0.3, 0.62), (-0.2, 0.2, 0.68), (-0.1, 0.1, 0.62)], 0.01, M("#3a3d44", 0.4, 0.6), 6)
    gcone(-0.1, 0.1, 0.03, 0.08, 0.5, 0.6, M("#3a3d44", 0.4, 0.6), 18)
    gcyl(-0.1, 0.1, 0.06, 0.5, 0.505, M("#ff8a3a", 0.2, 0, 1.6), 18)
    fur, dark = M("#c8a070", 0.85), M("#3a2a1a", 0.7)
    for x, y, h, look in ((1.05, -0.1, 0.32, 0.0), (0.1, 0.05, 0.18, 1.0), (-0.12, -0.08, 0.15, 2.0), (1.95, 0.1, 0.16, -0.5),
                          (1.0, 1.05, 0.16, 1.6), (1.1, 0.75, 0.1, 0.8)):
        gsph(x, y, h + 0.1, 0.045, fur, (1, 1, 2.2))                                        # body standing up
        gsph(x + 0.015, y, h + 0.09, 0.03, M("#e8d0a8", 0.85), (0.8, 1, 2.0))                 # belly
        gsph(x, y, h + 0.22, 0.035, fur, (1, 1, 1.1))                                       # head
        dx, dy = math.cos(look), math.sin(look)
        gsph(x + dx * 0.035, y + dy * 0.035, h + 0.21, 0.014, dark)                          # nose
        for s in (-1, 1):
            gsph(x + dx * 0.02 - dy * s * 0.018, y + dy * 0.02 + dx * s * 0.018, h + 0.23, 0.011, dark, (1, 1, 1.4))   # eye patches
            gsph(x - dx * 0.01 - dy * s * 0.032, y - dy * 0.01 + dx * s * 0.032, h + 0.235, 0.01, dark)                # ears
            tube([(x + dx * 0.02 - dy * s * 0.03, y + dy * 0.02 + dx * s * 0.03, h + 0.14),
                  (x + dx * 0.045 - dy * s * 0.025, y + dy * 0.045 + dx * s * 0.025, h + 0.1)], 0.008, fur, 5)          # paws
        tube([(x - dx * 0.04, y - dy * 0.04, h + 0.03), (x - dx * 0.1, y - dy * 0.1, h + 0.0), (x - dx * 0.16, y - dy * 0.14, h + 0.01)],
             [0.012, 0.009, 0.004], fur, 5)                                                 # tail


def elephant():
    slat_crate(-0.45, -0.45, 1.45, 1.45, 0.42, bars=4)
    straw(-0.4, -0.4, 1.4, 1.4, 0.05)
    skin = M("#9aa0a8", 0.8)
    gsph(0.55, 0.45, 0.42, 0.42, skin, (1.15, 0.95, 0.8))                 # body
    for x, y in ((0.25, 0.15), (0.25, 0.75), (0.85, 0.15), (0.85, 0.75)):
        gcyl(x, y, 0.11, 0.05, 0.3, skin)                                  # legs
        gcyl(x, y, 0.115, 0.05, 0.08, M("#d8d0c0", 0.7))                   # toenails
    gsph(1.05, 0.45, 0.62, 0.25, skin)                                     # head
    for s in (-1, 1):
        o = gsph(0.95, 0.45 + s * 0.28, 0.62, 0.22, M("#8a9098", 0.8), (0.35, 1, 1.1))   # ears
        gsph(0.97, 0.45 + s * 0.28, 0.62, 0.15, M("#d8a0a0", 0.8), (0.3, 1, 1.0))
        gsph(1.22, 0.45 + s * 0.1, 0.7, 0.022, M(BLACK))
        o = gcone(1.28, 0.45 + s * 0.1, 0.03, 0.008, 0.38, 0.5, M("#f4efe2", 0.4), 10)   # tusks
        spin(o, (0, -0.5, 0))
    for k in range(6):                                                    # trunk curling up
        t = k / 5
        gsph(1.28 + t * 0.12, 0.45, 0.55 - t * 0.2 + (t ** 3) * 0.25, 0.07 - t * 0.03, skin)
    gcyl(0.05, 0.45, 0.012, 0.42, 0.5, skin, 8)                            # tail
    gsph(0.04, 0.45, 0.4, 0.025, M("#4a4a50"))
    for x in (0.0, 0.5, 1.0):                                              # peanuts
        gsph(x + 0.2, 1.3, 0.08, 0.025, M("#c9a26b"), (1.5, 1, 1))
    gbox(1.1, -0.48, 1.42, -0.45, 0.15, 0.35, M("#f2c84b", 0.9))           # yellow FRAGILE sign


def _monkey(x, y, z, grip, fur, face, k=0):
    """Small monkey hanging from (grip x, y, z) by both arms, tail curling."""
    gsph(x, y, z, 0.075, fur, (1.0, 0.9, 1.3))                                         # body
    gsph(x + 0.02, y, z - 0.01, 0.05, face, (0.6, 0.8, 1.0))                            # belly
    gsph(x, y, z + 0.13, 0.06, fur)                                                     # head
    gsph(x + 0.045, y, z + 0.12, 0.038, face, (0.6, 1.0, 0.85))                         # face
    gsph(x + 0.075, y, z + 0.105, 0.02, face, (1, 1.2, 0.7))                            # muzzle
    for s in (-1, 1):
        gsph(x + 0.07, y + s * 0.018, z + 0.14, 0.009, M(BLACK, 0.3))
        gsph(x, y + s * 0.062, z + 0.14, 0.022, face, (0.5, 1, 1))                       # ears
        tube([(x, y + s * 0.05, z + 0.06), (x - 0.01, y + s * 0.07, z + 0.2), (grip[0], grip[1] + s * 0.04, grip[2] - 0.03)],
             0.014, fur, 8)                                                             # arms
        tube([(x, y + s * 0.04, z - 0.07), (x + 0.06, y + s * 0.05, z - 0.13), (x + 0.03, y + s * 0.05, z - 0.2)],
             0.016, fur, 8)                                                             # legs
    tube([(x - 0.06, y, z - 0.05), (x - 0.14, y, z - 0.12), (x - 0.18, y + 0.04, z - 0.02), (x - 0.13, y + 0.05, z + 0.02)],
         [0.012, 0.01, 0.008, 0.006], fur, 6)                                           # tail


def monkey_frame():
    """Jungle climbing frame along the S: log posts, sagging rope bridge, nets, tyre swing, monkeys."""
    bark, bark_d = M("#7a5a3a", 0.9), M("#5a3e26", 0.9)
    rope = M("#c9a26b", 0.9)
    for x, y in ((1, 0), (2, 0), (0, 1), (1, 1)):
        gbox(x - 0.45, y - 0.45, x + 0.45, y + 0.45, 0.0, 0.04, M("#6a8a4a", 0.95), 0.01)   # turf
        for k in range(6):
            gcone(x - 0.35 + (k * 0.13), y + (0.35 if k % 2 else -0.36), 0.03, 0.0, 0.04, 0.1, M(LEAF_D, 0.8), 5)
    posts = [(2.3, 0.0), (1.2, 0.0), (0.95, 0.95), (-0.3, 1.0)]
    for x, y in posts:                                                                 # log posts with platforms
        gcyl(x, y, 0.055, 0.04, 0.7, bark, 16)
        for k in range(4):
            gtorus(x, y, 0.12 + k * 0.15, 0.056, 0.006, bark_d, 16)
        gcyl(x, y, 0.07, 0.04, 0.08, bark_d, 16)
    for (x, y), r in (((2.3, 0.0), 0.2), ((-0.3, 1.0), 0.2)):                            # look-out platforms
        gcyl(x, y, r, 0.5, 0.54, M(WOOD, 0.8), 6)
        for k in range(6):
            a = k * math.tau / 6
            gcyl(x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9, 0.01, 0.54, 0.66, bark_d, 6)
        gtorus(x, y, 0.66, r * 0.9, 0.012, rope, 12)
    # sagging rope bridge along the S, handrails above
    path = smooth_path([(2.3, 0.0, 0.62), (1.75, 0.0, 0.5), (1.2, 0.0, 0.62), (1.08, 0.5, 0.52), (0.95, 0.95, 0.62),
                        (0.35, 1.0, 0.5), (-0.3, 1.0, 0.62)], 90)
    for s in (-1, 1):
        sweep(path, circle_prof(s * 0.09, 0.0, 0.012, 6), rope)                         # foot ropes
        sweep([(x, y, z + 0.14) for x, y, z in path], circle_prof(s * 0.12, 0.0, 0.01, 6), rope)   # hand ropes
    for i in range(2, len(path) - 2, 3):                                                # planks
        j = min(len(path) - 1, i + 1)
        x, y, z = path[i]
        a = math.degrees(math.atan2(path[j][1] - path[i - 1][1], path[j][0] - path[i - 1][0]))
        o = gbox(-0.025, -0.1, 0.025, 0.1, -0.012, 0.004, M(WOOD_L, 0.8))
        rot_z(o, a)
        move(o, (x, -y, z))
    # cargo net climbing up to one platform, tyre swing from the bridge
    for k in range(5):
        tube([(2.05 + k * 0.05, 0.35, 0.04), (2.12 + k * 0.04, 0.2, 0.3), (2.15 + k * 0.03, 0.08, 0.52)], 0.007, rope, 4)
    for k in range(4):
        z = 0.1 + k * 0.12
        tube([(2.05 + k * 0.02, 0.35 - k * 0.07, z), (2.27 + k * 0.01, 0.35 - k * 0.07, z)], 0.006, rope, 4)
    for s in (-1, 1):
        tube([(1.08, 0.5 + s * 0.06, 0.52), (1.0, 0.5 + s * 0.05, 0.3)], 0.006, rope, 4)
    gtorus(1.0, 0.5, 0.22, 0.09, 0.035, M(BLACK, 0.85), 20)
    o = gtorus(0.0, 0.0, 0.0, 0.09, 0.035, M(BLACK, 0.85), 20)
    spin(o, (math.pi / 2, 0, 0), (0, 0, 0))
    move(o, (1.0, -0.5, 0.24))
    # foliage crowning each post
    for x, y in posts:
        for k in range(5):
            a = k * 1.3
            gsph(x + math.cos(a) * 0.12, y + math.sin(a) * 0.1, 0.72 + (k % 2) * 0.03, 0.08, M(LEAF if k % 2 else LEAF_D, 0.8),
                 (1.3, 1.0, 0.6))
    fur, face = M("#8a5a3a", 0.8), M("#e8c8a0", 0.7)
    _monkey(1.65, 0.0, 0.32, (1.65, 0.0, 0.5), fur, face)
    _monkey(0.5, 1.0, 0.34, (0.5, 1.0, 0.52), fur, face)
    gsph(-0.3, 1.0, 0.62, 0.06, fur, (1, 1, 1.1))                                       # one sitting on the look-out
    gsph(-0.3, 1.0, 0.72, 0.045, fur)
    gsph(-0.27, 1.0, 0.71, 0.03, face, (0.6, 1, 0.9))
    for k in range(4):                                                                  # banana bunch
        tube([(0.15, 1.3, 0.06), (0.2 + k * 0.02, 1.25 + k * 0.03, 0.08), (0.26 + k * 0.02, 1.2 + k * 0.03, 0.1)],
             [0.016, 0.018, 0.01], M("#f2d84b", 0.5), 8)
    tube([(1.75, 0.25, 0.04), (1.6, 0.3, 0.04), (1.45, 0.25, 0.04)], 0.012, rope, 6)


# ---------------------------------------------------------------------------
# Boatyard
# ---------------------------------------------------------------------------

def outboard():
    """Outboard motor on a workshop stand: domed cowl, decals, leg, prop, tiller and fuel tank."""
    st = M("#3a3d44", 0.5, 0.5)
    gbox(-0.4, -0.14, 0.4, 0.14, 0.0, 0.035, st, 0.008)                                # stand feet
    gbox(-0.05, -0.38, 0.05, 0.38, 0.0, 0.035, st, 0.008)
    for s in (-1, 1):
        gcyl(0.0, s * 0.38, 0.03, 0.0, 0.02, M(BLACK, 0.6), 10)
    gbox(-0.035, -0.035, 0.035, 0.035, 0.035, 0.44, st, 0.006)                          # stand post
    gbox(-0.24, -0.06, 0.12, 0.06, 0.4, 0.46, M(WOOD, 0.7), 0.01)                        # transom board
    for s in (-1, 1):                                                                  # clamp screws
        gcyl(-0.08, s * 0.05, 0.012, 0.3, 0.46, M(CHROME, 0.2, 0.8), 8)
        gcyl_y(s * 0.05 - 0.04, s * 0.05 + 0.04, -0.08, 0.32, 0.01, M(CHROME, 0.2, 0.8), 6)
    cowl = M("#2a2d33", 0.25, 0.2)
    sweep([(x, 0.0, 0.0) for x in [-0.36 + k * 0.03 for k in range(16)]],
          lambda i, t: [(math.cos(a) * (0.13 + 0.03 * math.sin(t * math.pi)), 0.6 + math.sin(a) * 0.13 * (0.8 + 0.4 * math.sin(t * math.pi)))
                        for a in [k * math.tau / 20 for k in range(20)]], cowl)          # cowl
    gbox(-0.36, -0.15, 0.1, 0.15, 0.46, 0.52, M("#4a4d55", 0.4, 0.4), 0.02)               # lower pan
    sweep([(x, 0.0, 0.0) for x in [-0.34 + k * 0.03 for k in range(15)]], [(0.152, 0.58), (0.162, 0.58), (0.162, 0.61), (0.152, 0.61)],
          M("#d9473f", 0.4))
    sweep([(x, 0.0, 0.0) for x in [-0.34 + k * 0.03 for k in range(15)]], [(-0.152, 0.61), (-0.162, 0.61), (-0.162, 0.58), (-0.152, 0.58)],
          M("#d9473f", 0.4))
    gbox(-0.22, 0.158, -0.02, 0.166, 0.64, 0.68, M(WHITE, 0.4))                         # badge
    gbox(-0.2, 0.166, -0.06, 0.168, 0.65, 0.67, M("#d9473f", 0.4))
    gbox(-0.3, -0.06, -0.24, 0.06, 0.72, 0.74, M(BLACK, 0.5))                           # cowl latch
    sweep([(-0.03, 0.0, z) for z in [0.1 + k * 0.03 for k in range(13)]],
          lambda i, t: [(math.cos(a) * 0.035, math.sin(a) * 0.07) for a in [k * math.tau / 12 for k in range(12)]],
          M("#4a4d55", 0.35, 0.5))                                                      # streamlined leg
    gbox(-0.12, -0.1, 0.06, 0.1, 0.22, 0.24, M("#4a4d55", 0.35, 0.5), 0.01)               # cavitation plate
    tube([(-0.12, 0.0, 0.12), (-0.03, 0.0, 0.12), (0.08, 0.0, 0.12)], [0.03, 0.045, 0.03], M("#4a4d55", 0.35, 0.5), 14)   # torpedo
    gbox(-0.05, -0.006, 0.0, 0.006, 0.02, 0.1, M("#4a4d55", 0.35, 0.5))                  # skeg
    gcyl_x(0.08, 0.13, 0.0, 0.12, 0.022, M(CHROME, 0.2, 0.8), 10)
    for k in range(3):                                                                  # propeller
        a = k * math.tau / 3
        o = gsph(0.12, 0.0, 0.0, 0.05, M(BRASS, 0.3, 0.8), (0.25, 0.6, 1.4))
        move(o, (0, 0, 0.07))
        spin(o, (a, 0, 0), (0.12, 0.0, 0.12))
    tube([(0.1, 0.0, 0.52), (0.25, 0.0, 0.56), (0.36, 0.0, 0.58)], 0.018, M(CHROME, 0.3, 0.7), 8)   # tiller
    gcyl_x(0.32, 0.44, 0.0, 0.58, 0.028, M(BLACK, 0.7), 12)
    gbox(0.12, -0.03, 0.2, 0.03, 0.5, 0.54, M("#d9473f", 0.4))                           # kill cord
    # fuel tank with primer bulb line
    gprism(rounded_rect(0.12, 0.16, 0.42, 0.4, 0.04), 0.0, 0.18, M("#d9473f", 0.35))
    gprism(rounded_rect(0.14, 0.18, 0.4, 0.38, 0.03), 0.18, 0.19, M("#b83a32", 0.4))
    gcyl(0.2, 0.22, 0.025, 0.19, 0.22, M(BLACK, 0.5), 12)
    gcyl(0.35, 0.33, 0.03, 0.19, 0.21, M("#f2c84b", 0.4), 12)                              # gauge
    tube([(0.2, 0.22, 0.22), (0.1, 0.3, 0.25), (-0.05, 0.25, 0.2), (-0.15, 0.17, 0.5)], 0.008, M(BLACK, 0.5), 6)
    gsph(0.02, 0.29, 0.24, 0.022, M(BLACK, 0.6), (1.6, 1, 1))                               # primer bulb


def anchor():
    """Fisherman's anchor on a pallet: curved arms and flukes, ringed stock, coiled chain and rope."""
    gbox(-0.42, -0.42, 0.42, 0.42, 0.0, 0.03, M(WOOD_D, 0.8), 0.005)
    for k in range(5):
        gbox(-0.42, -0.4 + k * 0.18, 0.42, -0.3 + k * 0.18, 0.03, 0.05, M(WOOD, 0.8))
    iron = M("#3a3d44", 0.45, 0.6)
    tube([(0.0, -0.3, 0.09), (0.0, 0.0, 0.09), (0.0, 0.2, 0.09)], [0.03, 0.032, 0.04], iron, 12)      # shank
    tube([(-0.28, 0.05, 0.09), (-0.2, 0.22, 0.09), (0.0, 0.26, 0.09), (0.2, 0.22, 0.09), (0.28, 0.05, 0.09)],
         [0.018, 0.03, 0.04, 0.03, 0.018], iron, 12)                                     # curved arms
    for s in (-1, 1):                                                                   # spade flukes
        gprism([(s * 0.2, 0.12), (s * 0.34, 0.08), (s * 0.31, -0.06), (s * 0.24, -0.02)][::s], 0.07, 0.11, iron)
        gsph(s * 0.3, -0.03, 0.09, 0.02, iron)
    tube([(-0.26, -0.24, 0.1), (0.26, -0.24, 0.1)], [0.018, 0.018], M(WOOD_D, 0.6), 10)        # stock
    for s in (-1, 1):
        gsph(s * 0.27, -0.24, 0.1, 0.026, iron)
        gtorus(s * 0.08, -0.24, 0.1, 0.022, 0.006, iron, 10)
    o = gtorus(0.0, 0.0, 0.0, 0.06, 0.014, iron, 20)                                    # shackle ring
    spin(o, (0, math.pi / 2, 0), (0, 0, 0))
    move(o, (0.0, 0.36, 0.1))
    # chain coil and rope coil
    for k in range(22):
        a = k * math.tau / 11
        r = 0.1 + 0.02 * (k // 11)
        o = gtorus(0.0, 0.0, 0.0, 0.028, 0.008, iron, 10)
        spin(o, (0 if k % 2 else math.pi / 2, 0, -a), (0, 0, 0))
        move(o, (0.22 + math.cos(a) * r, -(0.22 + math.sin(a) * r), 0.07 + 0.03 * (k // 11)))
    pts = [(-0.22 + math.cos(k * 0.45) * (0.1 + k * 0.0012), 0.22 + math.sin(k * 0.45) * (0.1 + k * 0.0012), 0.08 + k * 0.0018)
           for k in range(60)]
    tube(pts, 0.022, M("#e8dcc0", 0.8), 8)                                              # rope coil
    tube([pts[-1][:2] + (pts[-1][2],), (-0.1, 0.36, 0.12), (0.0, 0.36, 0.1)], 0.02, M("#e8dcc0", 0.8), 8)
    gsph(-0.25, -0.15, 0.1, 0.07, M("#e5584f", 0.4), (1, 1.6, 0.6))                      # fender
    gtorus(-0.25, -0.15, 0.14, 0.04, 0.008, M(WHITE, 0.5), 10)


def jet_ski():
    hull_m = M(WHITE, 0.25)
    gprism([(-0.35, -0.32), (1.1, -0.3), (1.45, 0.0), (1.1, 0.3), (-0.35, 0.32), (-0.42, 0.0)], 0.08, 0.3, hull_m)
    gprism([(-0.3, -0.28), (1.05, -0.26), (1.35, 0.0), (1.05, 0.26), (-0.3, 0.28)], 0.0, 0.08, M("#2a2d33", 0.4))
    gprism([(0.6, -0.27), (1.1, -0.25), (1.38, 0.0), (1.1, 0.25), (0.6, 0.27)], 0.3, 0.4, M("#3fb0d8", 0.3))   # nose
    gbox(0.65, -0.29, 1.25, -0.25, 0.18, 0.28, M("#f2c84b", 0.4))          # stripe
    gbox(0.65, 0.25, 1.25, 0.29, 0.18, 0.28, M("#f2c84b", 0.4))
    gprism(rounded_rect(-0.25, -0.12, 0.55, 0.12, 0.1), 0.3, 0.42, M(BLACK, 0.7))   # seat
    gbox(0.55, -0.1, 0.7, 0.1, 0.3, 0.52, M("#2a2d33", 0.4))               # steering column
    gcyl_y(-0.24, 0.24, 0.68, 0.53, 0.02, M(BLACK, 0.5))                   # bars
    for s in (-1, 1):
        gcyl_y(s * 0.2 - 0.04, s * 0.2 + 0.04, 0.68, 0.53, 0.03, M(BLACK, 0.7))
        gbox(-0.1, s * 0.3 - 0.06, 0.5, s * 0.3, 0.29, 0.31, M("#3a3d44", 0.6))   # footwells
    gbox(0.58, -0.05, 0.64, 0.05, 0.47, 0.53, M("#5cc8d8", 0.1, 0, 1.0))   # display
    gcyl_x(-0.42, -0.32, 0.0, 0.12, 0.06, M("#3a3d44", 0.4, 0.5))          # jet nozzle
    gbox(1.2, -0.08, 1.3, 0.08, 0.4, 0.42, M(WHITE))                       # number


def dinghy():
    hull(1.0, 0.0, 2.85, 0.82, 0.32, 0.38, M("#3f6f9a", 0.35), M("#f1efe8", 0.6))
    gbox(-0.38, -0.34, -0.3, 0.34, 0.06, 0.4, M("#3f6f9a", 0.35))           # transom
    for x in (0.3, 1.2):                                                    # thwarts
        gbox(x - 0.1, -0.36, x + 0.1, 0.36, 0.28, 0.31, M(WOOD_L))
    gbox(-0.25, -0.33, 0.0, 0.33, 0.28, 0.31, M(WOOD_L))                   # stern seat
    for s in (-1, 1):                                                     # oars
        o = gbox(-0.1, s * 0.16 - 0.02, 2.0, s * 0.16 + 0.02, 0.33, 0.36, M(WOOD_L))
        gprism(rounded_rect(1.7, s * 0.16 - 0.07, 2.1, s * 0.16 + 0.07, 0.06), 0.33, 0.35, M(WOOD_L))
        gtorus(0.75, s * 0.4, 0.4, 0.04, 0.012, M(BRASS, 0.3, 0.8))       # rowlocks
    gtorus(1.9, 0.0, 0.3, 0.1, 0.03, M("#e8e2d0", 0.6))                    # bow line coil
    gsph(0.8, -0.1, 0.32, 0.08, M("#f2a83b", 0.6), (1.5, 1, 0.7))          # life jacket
    gbox(2.0, -0.04, 2.3, 0.04, 0.36, 0.4, M(WHITE))                       # name board


def buoys():
    for (x, y), c in (((0, 0), "#d9473f"), ((1, 0), "#4f9a46"), ((0, 1), "#f2c84b")):
        m = M(c, 0.35)
        gcyl(x, y, 0.3, 0.0, 0.06, M("#3a3d44", 0.5, 0.5), 24)              # sinker base
        gsph(x, y, 0.3, 0.3, m, (1, 1, 0.85))
        gtorus(x, y, 0.3, 0.3, 0.025, M(WHITE, 0.4))                       # white band
        gcyl(x, y, 0.06, 0.5, 0.7, m)
        if c == "#4f9a46":
            gcone(x, y, 0.1, 0.0, 0.7, 0.82, m)                            # starboard cone
        elif c == "#d9473f":
            gcyl(x, y, 0.09, 0.7, 0.82, m)                                 # port can
        else:
            for s in (-1, 1):
                o = gbox(x - 0.1, y - 0.01, x + 0.1, y + 0.01, 0.73, 0.75, m)
                rot_z(o, 45 * s)                                           # special mark X
        gsph(x, y, 0.84, 0.03, M("#f2c84b", 0.2, 0, 2.0))                  # lamp
        gtorus(x, y, 0.5, 0.07, 0.012, M("#3a3d44", 0.5, 0.5))
    gtorus(0.6, 0.6, 0.04, 0.14, 0.03, M("#e8e2d0", 0.7))                  # rope coil


def speedboat():
    hull(1.55, 0.0, 3.85, 0.84, 0.36, 0.42, M(WHITE, 0.2), M("#3a3d44", 0.6))
    gbox(-0.38, -0.36, -0.32, 0.36, 0.1, 0.44, M(WHITE, 0.2))               # transom
    for s in (-1, 1):                                                     # red go-faster stripes
        o = gbox(0.0, s * 0.395 - 0.01, 2.6, s * 0.395 + 0.01, 0.3, 0.36, M("#d9473f", 0.3))
    gprism([(1.8, -0.32), (2.6, -0.2), (3.0, 0.0), (2.6, 0.2), (1.8, 0.32)], 0.38, 0.44, M(WHITE, 0.2))   # foredeck
    gprism([(1.55, -0.34), (1.8, -0.32), (1.8, 0.32), (1.55, 0.34)], 0.38, 0.62, M("#9fd0e8", 0.05, 0.2))   # windscreen
    for x in (0.4, 1.1):                                                  # seats
        gbox(x - 0.2, -0.28, x + 0.2, 0.28, 0.2, 0.34, M("#3f7fd0", 0.8), 0.04)
        gbox(x - 0.22, -0.28, x - 0.12, 0.28, 0.34, 0.5, M("#3f7fd0", 0.8), 0.03)
    gcyl_x(1.42, 1.45, 0.15, 0.48, 0.07, M(BLACK, 0.4), 16)                # steering wheel
    gbox(1.4, 0.05, 1.55, 0.3, 0.3, 0.46, M("#2a2d33", 0.4))               # dash
    o = gbox(-0.42, -0.12, -0.2, 0.12, 0.3, 0.6, M("#2a2d33", 0.3))        # outboard
    gbox(-0.4, -0.05, -0.3, 0.05, 0.05, 0.3, M("#4a4d55", 0.4))
    gcyl(2.9, 0.0, 0.02, 0.42, 0.5, chrome())                              # bow cleat / light
    gsph(2.9, 0.0, 0.52, 0.03, M("#5cd88a", 0.2, 0, 1.5))
    for s in (-1, 1):
        gsph(1.7, s * 0.42, 0.25, 0.08, M("#3f7fd0", 0.4), (1.6, 0.6, 0.7))   # fenders


def sail_dinghy():
    """Dinghy on the long arm, rolled sail and mast lying beside it on the foot."""
    hull(1.0, 0.0, 2.85, 0.8, 0.3, 0.36, M("#e8b030", 0.3), M(WHITE, 0.6))
    gbox(-0.38, -0.34, -0.32, 0.34, 0.06, 0.38, M("#e8b030", 0.3))
    gbox(0.4, -0.08, 1.5, 0.08, 0.1, 0.3, M(WHITE, 0.5))                    # centreboard case
    gbox(-0.4, -0.03, -0.3, 0.03, 0.05, 0.4, M(WOOD_L))                    # rudder
    gbox(-0.3, -0.02, 0.4, 0.02, 0.38, 0.41, M(WOOD_L))                    # tiller
    gbox(1.4, -0.35, 1.6, 0.35, 0.28, 0.32, M(WOOD_L))                     # thwart
    gcyl(1.8, 0.0, 0.04, 0.2, 0.38, M("#9aa3ab", 0.3, 0.8))                # mast step
    # mast and boom lying along the foot cell and over the hull
    gcyl_y(-0.3, 1.4, 0.0, 0.5, 0.035, M("#c8ccd2", 0.3, 0.8), 12)
    gcyl_y(0.4, 1.4, 0.15, 0.48, 0.03, M("#c8ccd2", 0.3, 0.8), 12)
    gcyl_y(0.55, 1.35, -0.05, 0.08, 0.13, M(WHITE, 0.8), 20)               # rolled sail bag
    gcyl_y(0.55, 1.35, -0.05, 0.08, 0.135, M("#3f7fd0", 0.8), 20)
    for y in (0.7, 1.0, 1.25):
        gcyl_y(y - 0.02, y + 0.02, -0.05, 0.08, 0.14, M(BLACK, 0.6), 20)
    gbox(0.15, 0.6, 0.4, 0.9, 0.0, 0.12, M("#d9473f", 0.7), 0.03)          # buoyancy aid
    gbox(2.0, -0.04, 2.2, 0.04, 0.34, 0.37, M(WHITE))                      # sail number


def swan_pedalo():
    """Swan pedalo: hull across the bar, the swan's neck over the stem cell."""
    white = M(WHITE, 0.35)
    gprism(rounded_rect(-0.42, -0.4, 2.42, 0.4, 0.35), 0.0, 0.3, white)
    gprism(rounded_rect(-0.36, -0.34, 2.36, 0.34, 0.3), 0.3, 0.31, M("#3f7fd0", 0.4))   # deck
    for x in (0.4, 1.6):                                                  # bench seats
        gbox(x - 0.25, -0.25, x + 0.25, 0.1, 0.31, 0.42, M("#3f7fd0", 0.5), 0.03)
        gbox(x - 0.25, -0.3, x + 0.25, -0.2, 0.42, 0.6, M("#3f7fd0", 0.5), 0.03)
        for s in (-1, 1):
            gcyl_y(0.15, 0.3, x + s * 0.1, 0.36, 0.05, M("#2a2d33", 0.4), 12)   # pedals
    gcyl_x(0.9, 1.1, 0.0, 0.4, 0.02, M("#2a2d33", 0.4))                     # steering lever
    # wings on the sides
    for s in (-1, 1):
        o = gsph(0.6, s * 0.38, 0.35, 0.3, white, (2.2, 0.3, 0.7))
        o = gsph(1.6, s * 0.38, 0.35, 0.3, white, (2.2, 0.3, 0.7))
    # tail at x = -0.4, neck forward over cell (1, 1)
    gcone(-0.4, 0.0, 0.12, 0.0, 0.3, 0.6, white, 12)
    gsph(1.0, 0.55, 0.3, 0.25, white, (1.2, 1.4, 1.0))                     # chest
    for k in range(8):
        t = k / 7
        gsph(1.0, 0.65 + t * 0.4, 0.4 + math.sin(t * math.pi) * 0.3 + t * 0.05, 0.08, white)
    gsph(1.0, 1.15, 0.58, 0.09, white, (1, 1.2, 0.9))                       # head
    gcone(1.0, 1.28, 0.05, 0.01, 0.56, 0.58, M("#f2a83b", 0.4), 10)
    spin(gcone(1.0, 1.32, 0.045, 0.0, 0.55, 0.6, M("#f2a83b", 0.4), 10), (-math.pi / 2, 0, 0))   # beak
    gsph(1.0, 1.22, 0.62, 0.04, M(BLACK, 0.4), (1, 0.8, 0.6))
    for s in (-1, 1):
        gsph(1.0 + s * 0.06, 1.17, 0.62, 0.015, M(BLACK))
    gbox(2.0, -0.42, 2.3, -0.39, 0.12, 0.24, M(WHITE))                      # number plate
    gbox(2.03, -0.43, 2.27, -0.42, 0.15, 0.21, M("#3f7fd0"))


def hovercraft():
    skirt = M(BLACK, 0.8)
    gprism(rounded_rect(-0.45, -0.45, 1.45, 1.45, 0.4), 0.0, 0.18, skirt)   # inflated skirt
    gtorus(0.5, 0.5, 0.18, 0.7, 0.05, M("#2a2d33", 0.7), 48)
    body = M("#d9473f", 0.35)
    gprism(rounded_rect(-0.35, -0.35, 1.35, 1.35, 0.32), 0.18, 0.34, body)
    gprism(rounded_rect(-0.1, -0.1, 0.85, 1.1, 0.2), 0.34, 0.45, M(WHITE, 0.3))   # cockpit tub
    gbox(0.0, 0.0, 0.5, 1.0, 0.36, 0.5, M("#3a3d44", 0.7), 0.05)            # bench seat
    gprism([(0.75, 0.05), (0.85, 0.05), (0.85, 0.95), (0.75, 0.95)], 0.45, 0.65, M("#9fd0e8", 0.05, 0.2))   # screen
    # rear duct fan at x low
    gcyl_y(0.1, 0.9, -0.25, 0.55, 0.06, M("#3a3d44", 0.4, 0.5), 12)
    o = gtorus(-0.25, 0.5, 0.55, 0.32, 0.05, M(WHITE, 0.4), 40)
    spin(o, (0, math.pi / 2, 0))
    for k in range(5):                                                    # duct grille
        o = gbox(-0.27, 0.2 + k * 0.15, -0.23, 0.22 + k * 0.15, 0.25, 0.85, M("#9aa3ab", 0.4, 0.6))
    gcyl_x(-0.3, -0.2, 0.5, 0.55, 0.08, M("#2a2d33", 0.4))                 # hub
    for s in (0.0, 1.0):                                                  # rudders
        gbox(-0.42, s * 0.6 + 0.15, -0.38, s * 0.6 + 0.25, 0.3, 0.85, M("#d9473f", 0.35))
    gbox(1.2, 0.3, 1.35, 0.7, 0.34, 0.38, M(WHITE))                         # number
    for s in (0.05, 0.95):
        gsph(1.3, s, 0.36, 0.03, M("#f2c84b", 0.2, 0, 1.5))                 # lights


def jetty():
    deck = M("#a07a50", 0.8)
    path = [(2.45, 0.0), (1.0, 0.0), (1.0, 1.0), (-0.45, 1.0)]
    cells = [(1, 0), (2, 0), (0, 1), (1, 1)]
    for x, y in cells:                                                    # planks
        for k in range(6):
            gbox(x - 0.45 + k * 0.15, y - 0.4, x - 0.32 + k * 0.15, y + 0.4, 0.22, 0.26, deck)
        gbox(x - 0.45, y - 0.42, x + 0.45, y - 0.36, 0.14, 0.22, M("#7a5a3a", 0.8))
        gbox(x - 0.45, y + 0.36, x + 0.45, y + 0.42, 0.14, 0.22, M("#7a5a3a", 0.8))
    for x, y in ((0.55, -0.4), (2.4, -0.4), (2.4, 0.4), (1.45, 0.4), (-0.4, 0.6), (-0.4, 1.4), (1.45, 1.4)):
        gcyl(x, y, 0.06, 0.0, 0.45, M("#5a4028", 0.9))                      # piles
        gcyl(x, y, 0.065, 0.42, 0.45, M("#3a2a18", 0.9))
    for x, y in ((2.2, 0.38), (-0.2, 1.38)):                               # cleats
        gbox(x - 0.08, y - 0.02, x + 0.08, y + 0.02, 0.26, 0.3, M("#3a3d44", 0.4, 0.6))
    gtorus(1.9, -0.2, 0.28, 0.1, 0.025, M(WHITE, 0.6))                      # rope
    gcyl(1.45, 1.4, 0.02, 0.45, 0.8, M("#2a2d33", 0.4))                     # lamp post
    gsph(1.45, 1.4, 0.82, 0.05, M("#f2c84b", 0.2, 0, 2.0))
    gtorus(0.2, 1.38, 0.38, 0.16, 0.04, M("#e5584f", 0.4))                  # lifebuoy
    spin(gtorus(0.2, 1.4, 0.38, 0.16, 0.04, M(WHITE, 0.4)), (math.pi / 2, 0, 0))


# ---------------------------------------------------------------------------
# Race team
# ---------------------------------------------------------------------------

def _tyre(x, y, z, r=0.3, w=0.24, band="#f2c84b"):
    """Slick lying flat: rounded shoulders, sidewall lettering band, rim, wheel nut."""
    gcyl(x, y, r - 0.02, z, z + w, M("#1c1d21", 0.75), 36)
    gtorus(x, y, z + 0.02, r - 0.02, 0.02, M("#1c1d21", 0.75), 36)                     # rounded shoulders
    gtorus(x, y, z + w - 0.02, r - 0.02, 0.02, M("#1c1d21", 0.75), 36)
    gcyl(x, y, r * 0.62, z + w - 0.005, z + w + 0.005, M("#3a3d44", 0.4, 0.6), 28)
    gcyl(x, y, r * 0.5, z + w, z + w + 0.012, M("#c8ccd2", 0.25, 0.7), 24)                # rim
    gcyl(x, y, r * 0.16, z + w, z + w + 0.03, M(BLACK, 0.3, 0.6), 12)                     # wheel nut
    gtorus(x, y, z + w, r * 0.8, 0.012, M(band, 0.4), 36)
    for k in range(10):                                                                 # spokes
        a = k * math.tau / 10
        o = gbox(r * 0.17, -0.008, r * 0.5, 0.008, z + w + 0.006, z + w + 0.018, M("#8a9098", 0.3, 0.7))
        rot_z(o, math.degrees(a))
        move(o, (x, -y, 0))
    for k in range(6):                                                                  # sidewall lettering
        a = k * math.tau / 6 + 0.3
        o = gbox(r * 0.86, -0.03, r * 0.94, 0.03, z + w, z + w + 0.004, M(WHITE, 0.4))
        rot_z(o, math.degrees(a))
        move(o, (x, -y, 0))


def tyre_stack():
    """Set of slicks stacked and strapped on a trolley, wheel gun and tyre-pressure gauge on top."""
    gbox(-0.42, -0.42, 0.42, 0.42, 0.0, 0.03, M("#3a3d44", 0.5, 0.4), 0.008)            # trolley
    for x, y in ((-0.36, -0.36), (0.36, -0.36), (-0.36, 0.36), (0.36, 0.36)):
        gcyl(x, y, 0.03, -0.0, 0.02, M(BLACK, 0.6), 10)
    for i, band in enumerate(("#f2c84b", "#d9473f", "#f2c84b")):
        _tyre(0.0, 0.0, 0.03 + i * 0.22, 0.38, 0.21, band)
    for s in (-1, 1):                                                                   # ratchet strap over the stack
        tube([(s * 0.39, 0.0, 0.04), (s * 0.4, 0.0, 0.66), (s * 0.3, 0.0, 0.7), (s * 0.12, 0.0, 0.72)], 0.012,
             M("#3f7fd0", 0.7), 6)
    gbox(-0.12, -0.03, 0.12, 0.03, 0.715, 0.73, M("#3f7fd0", 0.7))
    gbox(0.37, -0.05, 0.43, 0.05, 0.3, 0.4, M("#8a9098", 0.3, 0.7), 0.006)               # ratchet
    gcyl_x(-0.05, 0.25, 0.18, 0.74, 0.035, M("#2a2b30", 0.4, 0.3), 14)                    # wheel gun
    gcyl_x(0.25, 0.3, 0.18, 0.74, 0.025, M("#c8ccd2", 0.2, 0.8), 10)
    gbox(-0.02, 0.15, 0.04, 0.21, 0.66, 0.74, M("#2a2b30", 0.4, 0.3), 0.01)
    tube([(-0.05, 0.18, 0.74), (-0.2, 0.25, 0.73), (-0.36, 0.1, 0.5), (-0.4, 0.3, 0.1)], 0.008, M("#f2c84b", 0.5), 6)   # air line
    gcyl(-0.15, -0.2, 0.04, 0.68, 0.7, M(WHITE, 0.4), 16)                                 # gauge
    gcyl(-0.15, -0.2, 0.032, 0.7, 0.702, M("#f2f2ea", 0.3), 16)
    gbox(-0.2, -0.32, -0.02, -0.26, 0.68, 0.69, M(WHITE, 0.9))                             # set label


def fuel_rig():
    """Pit fuel rig: pressurised churn on a wheeled frame, gauges, coiled hose, dry-break nozzle."""
    frame = M("#3a3d44", 0.5, 0.5)
    gbox(-0.42, -0.42, 0.42, 0.42, 0.0, 0.04, frame, 0.01)
    for x, y in ((-0.36, -0.36), (0.36, -0.36), (-0.36, 0.36), (0.36, 0.36)):
        gcyl(x, y, 0.03, 0.0, 0.02, M(BLACK, 0.6), 10)
    tank = M("#d9473f", 0.3, 0.2)
    gcyl(-0.1, 0.0, 0.27, 0.06, 0.56, tank, 40)
    gsph(-0.1, 0.0, 0.56, 0.27, tank, (1, 1, 0.3))                                       # domed top
    gsph(-0.1, 0.0, 0.06, 0.27, tank, (1, 1, 0.15))
    for z in (0.15, 0.45):
        gtorus(-0.1, 0.0, z, 0.275, 0.014, frame, 40)                                     # hoops
    for a in (0.6, 2.2, 3.8, 5.4):                                                      # frame uprights
        gcyl(-0.1 + math.cos(a) * 0.3, math.sin(a) * 0.3, 0.014, 0.04, 0.62, frame, 8)
    gtorus(-0.1, 0.0, 0.62, 0.3, 0.014, frame, 40)
    gbox(-0.3, 0.26, 0.1, 0.285, 0.28, 0.42, M("#f2c84b", 0.4), 0.004)                    # hazard diamond
    o = gbox(-0.05, -0.002, 0.05, 0.002, -0.05, 0.05, M(BLACK, 0.4))
    spin(o, (0, math.pi / 4, 0), (0, 0, 0))
    move(o, (-0.1, -0.29, 0.35))
    for k, (x, y) in enumerate(((-0.2, -0.1), (0.0, 0.08))):                              # gauges and valve
        gcyl(x, y, 0.04, 0.64, 0.68, M(WHITE, 0.4), 16)
        gcyl(x, y, 0.033, 0.68, 0.682, M("#f2f2ea", 0.3), 16)
        gbox(x - 0.002, y - 0.025, x + 0.002, y, 0.682, 0.684, M("#d9473f", 0.3))
    gcyl(-0.1, 0.0, 0.03, 0.62, 0.72, M("#c8ccd2", 0.2, 0.8), 12)
    gtorus(-0.1, 0.0, 0.73, 0.05, 0.01, M("#d9473f", 0.4), 16)                             # valve wheel
    pts = [(0.28 + math.cos(k * 0.5) * 0.11, 0.1 + math.sin(k * 0.5) * 0.11, 0.08 + k * 0.012) for k in range(34)]
    tube([(-0.1, 0.25, 0.5), (0.15, 0.3, 0.5), (0.36, 0.2, 0.35)] + [p for p in pts[::-1]], 0.022, M(BLACK, 0.6), 10)   # hose coil
    gbox(0.16, -0.36, 0.42, -0.16, 0.04, 0.16, M("#2a2b30", 0.4, 0.3), 0.02)              # nozzle cradle
    tube([(0.18, -0.26, 0.2), (0.3, -0.26, 0.22), (0.42, -0.26, 0.2)], [0.045, 0.05, 0.04], M("#c8ccd2", 0.2, 0.8), 14)   # dry-break nozzle
    gcyl_y(-0.32, -0.2, 0.26, 0.28, 0.02, M(BLACK, 0.4), 8)                                # handle
    gbox(-0.38, 0.28, -0.22, 0.4, 0.04, 0.3, M("#3f7fd0", 0.3), 0.01)                      # fire extinguisher stand
    gcyl(-0.3, 0.34, 0.045, 0.04, 0.34, M("#d9473f", 0.3, 0.2), 16)
    gcyl(-0.3, 0.34, 0.015, 0.34, 0.4, M(BLACK, 0.4), 8)


def tool_chest():
    red = M("#d9473f", 0.3, 0.3)
    gbox(-0.42, -0.38, 1.42, 0.38, 0.1, 0.74, red, 0.03)
    for k in range(6):                                                    # drawers
        z = 0.14 + k * 0.1
        gbox(-0.38, 0.38, 1.38, 0.39, z, z + 0.08, M("#c0392b", 0.3, 0.3))
        gbox(-0.3, 0.39, 1.3, 0.41, z + 0.055, z + 0.07, chrome())
    gbox(-0.44, -0.4, 1.44, 0.4, 0.74, 0.76, M("#3a3d44", 0.6))             # rubber top
    for x, y in ((-0.35, -0.3), (-0.35, 0.3), (1.35, -0.3), (1.35, 0.3)):   # castors
        gcyl_y(y - 0.025, y + 0.025, x, 0.05, 0.05, M(BLACK, 0.6), 12)
        gbox(x - 0.03, y - 0.04, x + 0.03, y + 0.04, 0.07, 0.1, chrome())
    gcyl_y(-0.3, 0.3, 1.5, 0.55, 0.02, chrome())                            # side handle
    # tools left on top
    gbox(0.0, -0.2, 0.4, -0.15, 0.76, 0.78, chrome())                       # spanner
    gcyl(0.42, -0.175, 0.04, 0.76, 0.78, chrome())
    gbox(0.6, 0.0, 0.9, 0.06, 0.76, 0.8, M("#f2c84b", 0.4))                 # screwdriver
    gbox(0.9, 0.02, 1.05, 0.04, 0.77, 0.79, chrome())
    gbox(1.1, -0.25, 1.35, 0.1, 0.76, 0.84, M("#3f7fd0", 0.4), 0.02)        # wheel gun case
    gbox(-0.3, 0.1, -0.05, 0.3, 0.76, 0.77, M(WHITE, 0.9))                  # setup sheet


def front_wing():
    """Spare front wing on a padded stand: curved multi-element planes, endplates, nose stub."""
    red, carbon = M("#d9473f", 0.3, 0.15), M("#1c1d21", 0.4, 0.2)
    span = [-0.42 + k * 0.08 for k in range(37)]                                        # x across the bar

    def lift(x, k):
        e = abs(x - 1.0) / 1.42
        return 0.2 + k * 0.05 + 0.12 * max(0.0, e - 0.35) ** 1.6 * (1 + k)

    airfoil = [(-0.1, 0.0), (0.0, 0.016), (0.1, 0.006), (0.12, 0.0), (0.06, -0.008), (-0.06, -0.008)]
    for k, (off, mat, scale) in enumerate(((-0.12, red, 1.8), (0.12, carbon, 1.2), (0.28, red, 0.9))):
        prof = [(u * scale, v * scale) for u, v in airfoil]
        sweep([(x, off, lift(x, k)) for x in span], prof, mat, bank=0.12 + k * 0.22, sharp=60)
    for x in (-0.43, 2.43):                                                             # endplates
        gprism([(x - 0.008, -0.3), (x + 0.008, -0.3), (x + 0.008, 0.3), (x - 0.008, 0.3)], 0.14, 0.44, red)
        gbox(x - 0.01, -0.3, x + 0.01, 0.3, 0.14, 0.16, M(WHITE, 0.3))
        gbox(x - 0.012, 0.1, x + 0.012, 0.24, 0.36, 0.42, M("#f2c84b", 0.4))               # sponsor patch
    # nose cone stub in the middle, pointing out of the bar
    sweep([(1.0, y, 0.0) for y in [-0.42 + k * 0.04 for k in range(18)]],
          lambda i, t: _superellipse(0.16 - 0.1 * t, 0.07 - 0.03 * t, 0.3 - 0.06 * t, 16, 0.6), red)
    gbox(0.9, -0.43, 1.1, -0.42, 0.24, 0.36, M("#8a9098", 0.3, 0.6))                      # mounting flange
    for x in (0.55, 1.45):                                                              # pylons
        gbox(x - 0.012, -0.12, x + 0.012, 0.0, 0.2, 0.28, carbon)
    # padded trestles under it
    for x in (0.2, 1.8):
        for s in (-1, 1):
            o = gbox(-0.015, -0.015, 0.015, 0.015, 0.0, 0.22, M("#8a9098", 0.3, 0.6))
            spin(o, (s * 0.35, 0, 0))
            move(o, (x, 0, 0))
        gbox(x - 0.18, -0.25, x + 0.18, 0.25, 0.17, 0.2, M("#3a3d44", 0.6))
        gbox(x - 0.16, -0.23, x + 0.16, 0.23, 0.0, 0.025, M("#8a9098", 0.3, 0.6), 0.005)
    gbox(1.7, 0.28, 2.1, 0.42, 0.0, 0.01, M(WHITE, 0.9))                                  # parts docket


def engine():
    """Race V8 on an engine stand: ribbed block, cam covers, trumpets, swept headers, gearbox down the foot."""
    block = M("#9aa3ab", 0.35, 0.5)
    dark = M("#5a626a", 0.4, 0.5)
    stand = M("#d9473f", 0.4, 0.2)
    for x0, y0, x1, y1 in ((-0.4, -0.06, 1.4, 0.06), (-0.06, -0.06, 0.06, 1.42)):       # stand rails
        gbox(x0, y0, x1, y1, 0.0, 0.05, stand, 0.01)
    for x, y in ((-0.38, -0.38), (1.38, -0.38), (-0.38, 0.38), (1.38, 0.38), (0.0, 1.38)):
        gcyl(x, y, 0.035, 0.0, 0.03, M(BLACK, 0.6), 10)                                 # castors
    gbox(-0.4, -0.38, 1.4, -0.32, 0.0, 0.04, stand, 0.008)
    gbox(-0.4, 0.32, 1.4, 0.38, 0.0, 0.04, stand, 0.008)
    for x in (0.1, 0.9):
        gbox(x - 0.03, -0.03, x + 0.03, 0.03, 0.05, 0.14, stand)
    # block, sump, ribs
    gprism(rounded_rect(-0.25, -0.2, 1.15, 0.2, 0.05), 0.12, 0.34, block)
    gprism(rounded_rect(-0.15, -0.14, 1.05, 0.14, 0.04), 0.06, 0.13, dark)                # sump
    for k in range(7):
        gbox(-0.15 + k * 0.19, -0.205, -0.13 + k * 0.19, 0.205, 0.14, 0.32, block)
    for s in (-1, 1):                                                                   # cylinder banks
        o = gprism(rounded_rect(-0.22, -0.12, 1.12, 0.12, 0.04), 0.0, 0.2, block)
        spin(o, (s * 0.5, 0, 0), (0, 0, 0))
        move(o, (0, -s * 0.13, 0.33))
        o = gprism(rounded_rect(-0.22, -0.11, 1.12, 0.11, 0.06), 0.2, 0.26, M("#d9473f", 0.3, 0.2))    # cam covers
        spin(o, (s * 0.5, 0, 0), (0, 0, 0))
        move(o, (0, -s * 0.13, 0.33))
        o = gbox(0.2, -0.05, 0.8, 0.05, 0.26, 0.265, M(BLACK, 0.4))                     # cover badge
        spin(o, (s * 0.5, 0, 0), (0, 0, 0))
        move(o, (0, -s * 0.13, 0.33))
        for k in range(4):                                                              # plug leads
            x = -0.08 + k * 0.33
            tube([(x, s * 0.3, 0.5), (x + 0.05, s * 0.2, 0.58), (x + 0.1, 0.0, 0.62)], 0.008, M("#f2c84b", 0.5), 6)
            # headers sweeping out, down and back to a collector
            tube([(x, s * 0.3, 0.36), (x, s * 0.4, 0.32), (x + 0.05, s * 0.43, 0.2), (0.6, s * 0.42, 0.12),
                  (1.0, s * 0.4, 0.12)], 0.028, M("#b07a40", 0.3, 0.6), 12)
        tube([(1.0, s * 0.4, 0.12), (1.25, s * 0.38, 0.12), (1.4, s * 0.35, 0.14)], [0.05, 0.045, 0.035],
             M("#8a6a40", 0.3, 0.6), 14)                                                # collector
    for k in range(8):                                                                  # intake trumpets
        x = -0.05 + (k % 4) * 0.33
        y = -0.07 if k < 4 else 0.07
        gcyl(x, y, 0.035, 0.5, 0.66, M(CHROME, 0.15, 0.85), 14)
        gtorus(x, y, 0.66, 0.042, 0.01, M(CHROME, 0.15, 0.85), 14)
        gcyl(x, y, 0.028, 0.6, 0.662, M(BLACK, 0.9), 12)
    gprism(rounded_rect(-0.15, -0.14, 1.12, 0.14, 0.03), 0.48, 0.52, dark)                 # plenum base
    tube([(-0.1, -0.12, 0.55), (0.4, -0.12, 0.56), (1.05, -0.12, 0.55)], 0.012, M("#3f7fd0", 0.3, 0.4), 8)   # fuel rail
    tube([(-0.1, 0.12, 0.55), (0.4, 0.12, 0.56), (1.05, 0.12, 0.55)], 0.012, M("#3f7fd0", 0.3, 0.4), 8)
    # front: pulleys and belt
    for y, z, r in ((0.0, 0.2, 0.09), (0.15, 0.42, 0.055), (-0.15, 0.42, 0.055), (0.0, 0.48, 0.05)):
        gcyl_x(1.15, 1.22, y, z, r, M("#3a3d44", 0.3, 0.6), 24)
        gcyl_x(1.22, 1.23, y, z, r * 0.4, M(CHROME, 0.2, 0.8), 12)
    tube([(1.19, 0.0, 0.11), (1.19, 0.2, 0.42), (1.19, 0.0, 0.53), (1.19, -0.2, 0.42), (1.19, 0.0, 0.11)], 0.012, M(BLACK, 0.7), 6)
    gcyl_y(0.17, 0.33, 0.95, 0.3, 0.06, M("#7a828a", 0.3, 0.6), 18)                       # alternator
    gcyl_y(-0.3, -0.18, 0.2, 0.2, 0.045, M("#3f7fd0", 0.3), 14)                           # oil filter
    # bellhousing and gearbox down the foot
    gcyl_x(-0.34, -0.25, 0.0, 0.27, 0.22, dark, 32)
    sweep([(-0.1 + 0.0 * k, 0.15 + k * 0.08, 0.0) for k in range(16)],
          lambda i, t: [(math.cos(a) * (0.17 - 0.05 * t), 0.26 + math.sin(a) * (0.16 - 0.06 * t))
                        for a in [k * math.tau / 18 for k in range(18)]], M("#7a828a", 0.35, 0.5))   # gearbox
    for k in range(5):
        y = 0.4 + k * 0.18
        tube([(-0.1 - 0.17, y, 0.26), (-0.1, y, 0.44), (-0.1 + 0.17, y, 0.26)], 0.012, M("#6a727a", 0.4, 0.5), 6)   # casing ribs
    gcyl_y(1.3, 1.4, -0.1, 0.25, 0.06, M(CHROME, 0.2, 0.8), 14)                           # output flange
    gcyl(-0.1, 0.9, 0.012, 0.42, 0.55, M(BLACK, 0.4), 8)                                   # gear selector
    gsph(-0.1, 0.9, 0.56, 0.025, M(BLACK, 0.4))
    gbox(0.22, 0.95, 0.42, 1.4, 0.0, 0.01, M(WHITE, 0.9))                                  # oil mat
    gcyl(0.32, 1.2, 0.05, 0.01, 0.17, M("#3f7fd0", 0.3), 16)                               # oil can
    gcyl(0.32, 1.2, 0.015, 0.17, 0.22, M(BLACK, 0.4), 8)


def _chunks(path, step):
    """Split a path into consecutive pieces of about `step` length (sharing end points)."""
    out, cur, acc = [], [path[0]], 0.0
    for a, b in zip(path, path[1:]):
        acc += math.dist(a, b)
        cur.append(b)
        if acc >= step:
            out.append(cur)
            cur, acc = [b], 0.0
    if len(cur) > 1:
        out.append(cur)
    return out


def _superellipse(w, h, zc, n=18, p=0.55):
    pts = []
    for k in range(n):
        a = k * math.tau / n
        c, s = math.cos(a), math.sin(a)
        pts.append((w * math.copysign(abs(c) ** p, c), zc + h * math.copysign(abs(s) ** p, s)))
    return pts


def _race_wheel(x, y, r, w, rim="#c8ccd2", dolly=True):
    side = 1 if y > 0 else -1
    gcyl_y(y - w / 2, y + w / 2, x, r, r, M(BLACK, 0.85), 32)                           # tyre
    gcyl_y(y - w / 2 - 0.004, y + w / 2 + 0.004, x, r, r * 0.66, M("#2a2b30", 0.6), 28)  # sidewall
    o = gtorus(x, y + side * (w / 2 + 0.005), r, r * 0.8, 0.007, M("#f2c84b", 0.4), 28)        # tyre stripe
    spin(o, (math.pi / 2, 0, 0), (0, 0, 0))
    gcyl_y(y - w / 2 - 0.008, y + w / 2 + 0.008, x, r, r * 0.55, M(rim, 0.25, 0.7), 24)  # rim
    gcyl_y(y - w / 2 - 0.016, y + w / 2 + 0.016, x, r, r * 0.16, M(BLACK, 0.3, 0.6), 12)  # wheel nut
    for k in range(10):                                                                 # spokes
        a = k * math.tau / 10
        o = gbox(-0.008, -0.004, 0.008, 0.004, 0.0, r * 0.5, M("#8a9098", 0.3, 0.7))
        spin(o, (0, a, 0))
        move(o, (x, -(y + side * (w / 2 + 0.009)), r))
    if dolly:
        gbox(x - r * 0.8, y - w / 2 - 0.02, x + r * 0.8, y + w / 2 + 0.02, 0.0, 0.03, M("#f2c84b", 0.4), 0.01)
        for dx in (-r * 0.6, r * 0.6):
            gcyl_y(y - w / 2, y + w / 2, x + dx, 0.03, 0.02, M(BLACK, 0.5), 10)


def chassis():
    """Open-wheel race car on wheel dollies: one lofted body from nose cone to gearbox."""
    red, white, carbon = M("#d9473f", 0.3, 0.15), M(WHITE, 0.3), M("#1c1d21", 0.4, 0.2)
    xs = [-0.32 + k * 0.05 for k in range(76)]                                          # rear -> nose tip

    def body(i, t):
        x = xs[i]
        if x < 0.55:                                                                    # gearbox / coke bottle
            w, h, zc = 0.11 + (x + 0.32) * 0.25, 0.1 + (x + 0.32) * 0.12, 0.22
        elif x < 1.45:                                                                  # sidepods
            k = (x - 0.55) / 0.9
            w, h, zc = 0.33 + 0.07 * math.sin(k * math.pi * 0.85), 0.2 + 0.03 * k, 0.24
        elif x < 2.05:                                                                  # cockpit
            k = (x - 1.45) / 0.6
            w, h, zc = 0.4 - 0.2 * k, 0.23 - 0.02 * k, 0.24 + 0.02 * k
        else:                                                                           # nose, dropping to the tip
            k = (x - 2.05) / (xs[-1] - 2.05)
            w, h, zc = 0.2 - 0.14 * k ** 0.8, 0.21 - 0.13 * k ** 0.7, 0.26 - 0.08 * k
        return _superellipse(w, h * 0.55, zc, 18, 0.5)

    path = [(x, 0.0, 0.0) for x in xs]
    sweep(path, body, red)
    sweep([(x, 0.0, 0.0) for x in xs[2:30]], lambda i, t: [(0.04 * (1 - t) + 0.01, 0.32 + 0.2 * (1 - abs(t - 0.6))),
                                                       (-0.04 * (1 - t) - 0.01, 0.32 + 0.2 * (1 - abs(t - 0.6))),
                                                       (-0.04 * (1 - t) - 0.01, 0.28), (0.04 * (1 - t) + 0.01, 0.28)][::-1],
          red)                                                                         # shark-fin engine cover
    gsph(1.03, 0.0, 0.42, 0.09, carbon, (1.6, 0.75, 0.6))                              # airbox intake
    gsph(1.06, 0.0, 0.42, 0.06, M(BLACK, 0.9), (1.2, 0.6, 0.6))
    sweep([(x, 0.0, 0.0) for x in xs[48:73]], lambda i, t: _superellipse(0.03, 0.006, 0.32 - 0.12 * t ** 1.4, 10),
          white)                                                                       # nose stripe
    gsph(1.72, 0.0, 0.36, 0.13, M(BLACK, 0.5), (1.8, 0.9, 0.3))                         # cockpit opening
    gsph(1.66, 0.0, 0.39, 0.06, M("#f2c84b", 0.3), (1, 1, 1))                           # driver's helmet
    gbox(1.6, -0.05, 1.62, 0.05, 0.37, 0.41, M("#1c2a40", 0.1, 0.4))
    tube([(1.38, 0.0, 0.48), (1.6, 0.0, 0.5), (1.82, 0.12, 0.44), (1.96, 0.18, 0.36)], 0.018, carbon, 10)   # halo
    tube([(1.6, 0.0, 0.5), (1.82, -0.12, 0.44), (1.96, -0.18, 0.36)], 0.018, carbon, 10)
    tube([(2.0, 0.0, 0.34), (1.9, 0.0, 0.48), (1.76, 0.0, 0.5)], 0.014, carbon, 8)
    gprism(rounded_rect(-0.3, -0.36, 3.25, 0.36, 0.08), 0.06, 0.08, carbon)              # floor
    for s in (-1, 1):                                                                 # bargeboards and sidepod inlets
        gbox(1.32, s * 0.36 - 0.01, 1.42, s * 0.36 + 0.01, 0.1, 0.32, M(BLACK, 0.5))
        gsph(1.44, s * 0.3, 0.3, 0.07, M(BLACK, 0.8), (0.5, 0.9, 0.7))
        gbox(0.7, s * 0.37 - 0.004, 1.2, s * 0.37 + 0.004, 0.27, 0.3, white)          # livery stripe
    # wings
    for z, d in ((0.12, 0.0), (0.16, 0.06)):                                            # front wing elements
        sweep([(3.28 - d, y, z + 0.06 * abs(y) ** 2) for y in [-0.44 + k * 0.04 for k in range(23)]],
              [(-0.05, 0.0), (0.06, 0.012), (0.08, 0.0), (0.05, -0.005), (0.0, -0.006)], carbon if d else red, sharp=60)
    for s in (-1, 1):
        gprism([(3.12, s * 0.43), (3.42, s * 0.43), (3.42, s * 0.445), (3.12, s * 0.445)], 0.08, 0.24, red)
        gprism([(-0.3, s * 0.3), (0.05, s * 0.3), (0.05, s * 0.32), (-0.3, s * 0.32)], 0.25, 0.6, carbon)
    for z in (0.5, 0.56):                                                               # rear wing
        sweep([(-0.18 + (z - 0.5) * 0.8, y, z) for y in [-0.3 + k * 0.05 for k in range(13)]],
              [(-0.08, 0.0), (0.06, 0.02), (0.09, 0.0), (0.05, -0.008), (0.0, -0.01)], red if z > 0.52 else carbon, sharp=60)
    gbox(-0.14, -0.012, -0.1, 0.012, 0.25, 0.5, carbon)                                 # wing pillar
    gcyl_x(-0.38, -0.3, 0.0, 0.2, 0.025, M("#ff4040", 0.2, 0, 1.5), 10)                 # rain light
    # wheels and wishbones
    for x, r, w in ((2.55, 0.17, 0.15), (0.25, 0.2, 0.19)):
        for s in (-1, 1):
            _race_wheel(x, s * (0.45 - w / 2 - 0.02), r, w)
            for dz in (-0.04, 0.05):
                tube([(x - 0.12, s * 0.12, 0.22 + dz), (x, s * (0.25 - w * 0.3), r + dz * 0.7)], 0.008, carbon, 6)
                tube([(x + 0.12, s * 0.12, 0.22 + dz), (x, s * (0.25 - w * 0.3), r + dz * 0.7)], 0.008, carbon, 6)
    gbox(2.3, -0.06, 2.42, 0.06, 0.29, 0.3, M(WHITE, 0.3))                               # race number roundel
    gbox(2.33, -0.035, 2.39, 0.035, 0.3, 0.302, M(BLACK, 0.4))


def tyre_warmers():
    """L-shaped steel rack of tyres in electric warming blankets, control unit in the corner."""
    steel, dark = M("#8a9098", 0.3, 0.6), M("#3a3d44", 0.5, 0.4)
    bar = [(2.42 - k * 0.1, 0.0) for k in range(20)]
    arc = [(0.42 - math.sin(a) * 0.42, 0.42 - math.cos(a) * 0.42) for a in [k * (math.pi / 2) / 8 for k in range(1, 8)]]
    leg = [(0.0, 0.42 + k * 0.1) for k in range(11)]
    flat = bar + arc + leg
    for s in (-1, 1):
        sweep([(x, y, 0.0) for x, y in flat], rect_prof(s * 0.3 - 0.025, s * 0.3 + 0.025, 0.0, 0.05), dark)   # base rails
        sweep([(x, y, 0.0) for x, y in flat], circle_prof(s * 0.3, 0.6, 0.018, 8), steel)                       # top rails
    for i in range(0, len(flat), 6):
        for s in (-1, 1):
            j = min(len(flat) - 1, i + 1)
            k = max(0, i - 1)
            dx, dy = flat[j][0] - flat[k][0], flat[j][1] - flat[k][1]
            L = math.hypot(dx, dy) or 1
            x, y = flat[i][0] - dy / L * s * 0.3, flat[i][1] + dx / L * s * 0.3
            gcyl(x, y, 0.016, 0.05, 0.6, steel, 8)
            gcyl(x, y, 0.03, 0.0, 0.02, dark, 10)
    # tyres standing like books, each in a red blanket with a status display
    def tyre(x, y, axis):
        cyl = gcyl_x if axis == "x" else gcyl_y
        a, b = (x, y) if axis == "x" else (y, x)
        cyl(a - 0.125, a + 0.125, b, 0.3, 0.27, M("#d9473f", 0.85), 30)                 # blanket
        cyl(a - 0.13, a + 0.13, b, 0.3, 0.13, M(BLACK, 0.6), 24)                         # cuff
        cyl(a - 0.135, a + 0.135, b, 0.3, 0.09, M("#c8ccd2", 0.3, 0.6), 16)              # rim
        cyl(a - 0.14, a + 0.14, b, 0.3, 0.03, M(BLACK, 0.3, 0.6), 8)                     # wheel nut
        if axis == "x":
            gbox(x - 0.06, y - 0.15, x + 0.06, y - 0.14, 0.46, 0.53, M("#5cd88a", 0.2, 0, 1.5))
        else:
            gbox(x + 0.14, y - 0.06, x + 0.15, y + 0.06, 0.46, 0.53, M("#5cd88a", 0.2, 0, 1.5))
    for k in range(6):
        tyre(2.24 - k * 0.27, 0.0, "x")
    for k in range(3):
        tyre(0.0, 0.85 + k * 0.27, "y")
    # control unit in the corner, cables looping to each blanket
    gbox(-0.38, -0.38, 0.2, 0.2, 0.05, 0.42, M("#2a2b30", 0.4, 0.2), 0.02)
    gbox(-0.36, 0.2, 0.18, 0.21, 0.24, 0.38, M(BLACK, 0.3))
    for k in range(4):
        gbox(-0.32 + k * 0.12, 0.21, -0.26 + k * 0.12, 0.215, 0.3, 0.34, M(("#5cd88a", "#f2c84b", "#5cd88a", "#d9473f")[k], 0.2, 0, 1.4))
    gcyl(-0.25, -0.25, 0.03, 0.42, 0.47, M("#d9473f", 0.3))                                   # e-stop
    for k in range(6):
        x = 2.24 - k * 0.27
        tube([(0.15, 0.1, 0.4), (0.4 + k * 0.1, 0.25, 0.62), (x, 0.12, 0.58)], 0.008, M(BLACK, 0.5), 6)
    for k in range(3):
        y = 0.85 + k * 0.27
        tube([(0.1, 0.15, 0.38), (0.25, 0.4 + k * 0.1, 0.6), (0.12, y, 0.58)], 0.008, M(BLACK, 0.5), 6)


def podium():
    """Winners' podium: 2-1-3 blocks across the bar, carpeted steps up the stem to the top spot."""
    carpet = M("#b02a2a", 0.95)
    for x, h, c, n in ((0.0, 0.32, "#c8ccd2", 2), (1.0, 0.46, "#f2c84b", 1), (2.0, 0.24, "#c97a3c", 3)):
        gbox(x - 0.45, -0.45, x + 0.45, 0.45, 0.0, h, M(WHITE, 0.35), 0.015)
        gbox(x - 0.455, -0.455, x + 0.455, 0.455, h - 0.03, h, M(c, 0.3, 0.4), 0.01)     # trim
        gbox(x - 0.38, -0.38, x + 0.38, 0.38, h, h + 0.008, carpet)
        gbox(x - 0.12, -0.46, x + 0.12, -0.455, h * 0.25, h * 0.75, M(c, 0.3, 0.5))      # number plate
        for k in range(n):
            gbox(x - 0.03 + (k - (n - 1) / 2) * 0.05, -0.462, x + 0.01 + (k - (n - 1) / 2) * 0.05, -0.46,
                 h * 0.35, h * 0.65, M(BLACK, 0.4))
        gbox(x - 0.46, -0.46, x + 0.46, 0.46, 0.0, 0.02, M("#3a3d44", 0.6))             # plinth kick
    # steps up the stem to the winner's block
    for k in range(5):
        y0 = 1.45 - k * 0.19
        z1 = 0.08 + k * 0.08
        gbox(0.6, y0 - 0.19, 1.4, y0, 0.0, z1, M(WHITE, 0.35), 0.01)
        gbox(0.65, y0 - 0.19, 1.35, y0 - 0.02, z1, z1 + 0.008, carpet)
        gbox(0.6, y0 - 0.025, 1.4, y0, z1 - 0.02, z1, M("#f2c84b", 0.3, 0.4))           # brass nosing
    for s in (-1, 1):                                                                  # handrail posts and ropes
        for y in (1.4, 0.75):
            gcyl(1.0 + s * 0.38, y, 0.018, 0.0, 0.45 + (1.4 - y) * 0.4, M(BRASS, 0.25, 0.8), 10)
            gsph(1.0 + s * 0.38, y, 0.45 + (1.4 - y) * 0.4, 0.03, M(BRASS, 0.25, 0.8))
        tube([(1.0 + s * 0.38, 1.4, 0.42), (1.0 + s * 0.38, 1.08, 0.48), (1.0 + s * 0.38, 0.75, 0.67)], 0.012, M("#b02a2a", 0.8), 8)
    # trophies
    def cup(x, y, z, s, col):
        g = M(col, 0.2, 0.85)
        gcyl(x, y, 0.06 * s, z, z + 0.04 * s, M("#2a2b30", 0.4), 16)
        gcyl(x, y, 0.045 * s, z + 0.04 * s, z + 0.06 * s, M(WHITE, 0.3), 16)
        gcyl(x, y, 0.014 * s, z + 0.06 * s, z + 0.12 * s, g, 10)
        gcone(x, y, 0.025 * s, 0.085 * s, z + 0.12 * s, z + 0.25 * s, g)
        for d in (-1, 1):
            o = gtorus(x, y + d * 0.085 * s, z + 0.2 * s, 0.035 * s, 0.008 * s, g, 14)
            spin(o, (0, math.pi / 2, 0), (0, 0, 0))
    cup(1.0, 0.0, 0.468, 1.25, BRASS)
    cup(0.0, 0.0, 0.328, 0.9, "#c8ccd2")
    cup(2.0, 0.0, 0.248, 0.9, "#c97a3c")
    for x, y, z in ((0.25, 0.25, 0.33), (1.3, 0.25, 0.47)):                              # champagne bottles
        gcyl(x, y, 0.035, z, z + 0.14, M("#2f5a3a", 0.15, 0.2), 14)
        gcone(x, y, 0.035, 0.014, z + 0.14, z + 0.18, M("#2f5a3a", 0.15, 0.2), 12)
        gcyl(x, y, 0.016, z + 0.18, z + 0.22, M(BRASS, 0.3, 0.7), 10)
        gcyl(x, y, 0.036, z + 0.05, z + 0.1, M(WHITE, 0.4), 14)
    gtorus(0.7, -0.25, 0.475, 0.09, 0.02, M("#3f7a3a", 0.6), 18)                            # laurel wreath


def kart():
    """Racing kart: tube chassis, side pods, nose cone, seat, steering, engine, chain and four slicks."""
    cx, cy = 0.5, 0.5
    blue, steel = M("#3f7fd0", 0.3, 0.15), M("#c8ccd2", 0.25, 0.7)
    frame = [(cx - 0.75, cy - 0.28), (cx + 0.55, cy - 0.28), (cx + 0.78, cy - 0.12), (cx + 0.78, cy + 0.12),
             (cx + 0.55, cy + 0.28), (cx - 0.75, cy + 0.28)]
    tube([(x, y, 0.1) for x, y in frame + frame[:1]], 0.016, steel, 8)                  # main rails
    for x in (cx - 0.5, cx - 0.1, cx + 0.35):
        tube([(x, cy - 0.28, 0.1), (x, cy + 0.28, 0.1)], 0.014, steel, 8)
    gprism(rounded_rect(cx - 0.6, cy - 0.22, cx + 0.5, cy + 0.22, 0.06), 0.085, 0.095, M("#3a3d44", 0.4, 0.3))   # floor tray
    # nose cone and front bumper
    sweep([(x, cy, 0.0) for x in [cx + 0.45 + k * 0.05 for k in range(11)]],
          lambda i, t: [(math.cos(a) * (0.32 - 0.12 * t), 0.17 + math.sin(a) * (0.07 - 0.03 * t) + 0.02 * t)
                        for a in [k * math.tau / 18 for k in range(18)]], blue)
    gbox(cx + 0.55, cy - 0.15, cx + 0.8, cy + 0.15, 0.21, 0.215, M(WHITE, 0.4))           # number panel
    gbox(cx + 0.62, cy - 0.04, cx + 0.72, cy + 0.04, 0.215, 0.218, M(BLACK, 0.4))
    tube([(cx + 0.95, cy - 0.3, 0.12), (cx + 0.97, cy, 0.12), (cx + 0.95, cy + 0.3, 0.12)], 0.016, steel, 8)
    # side pods
    for s in (-1, 1):
        sweep([(x, cy + s * 0.5, 0.0) for x in [cx - 0.35 + k * 0.06 for k in range(12)]],
              lambda i, t: [(math.cos(a) * 0.12, 0.17 + math.sin(a) * 0.06) for a in [k * math.tau / 16 for k in range(16)]],
              blue)
        tube([(cx - 0.35, cy + s * 0.28, 0.1), (cx - 0.3, cy + s * 0.48, 0.15)], 0.012, steel, 6)
        tube([(cx + 0.3, cy + s * 0.28, 0.1), (cx + 0.3, cy + s * 0.48, 0.15)], 0.012, steel, 6)
    # wheels
    for x, w in ((cx + 0.68, 0.14), (cx - 0.65, 0.2)):
        for s in (-1, 1):
            _race_wheel(x, cy + s * (0.88 - w / 2), 0.15, w, rim="#f2c84b", dolly=False)
    tube([(cx - 0.65, cy - 0.85, 0.15), (cx - 0.65, cy + 0.85, 0.15)], 0.02, steel, 10)       # rear axle
    for s in (-1, 1):
        tube([(cx + 0.68, cy + s * 0.28, 0.12), (cx + 0.68, cy + s * 0.74, 0.13)], 0.012, steel, 8)   # stub axles
        gcyl(cx + 0.68, cy + s * 0.68, 0.025, 0.08, 0.18, steel, 10)                        # kingpins
    tube([(cx - 0.9, cy - 0.6, 0.12), (cx - 0.97, cy, 0.12), (cx - 0.9, cy + 0.6, 0.12)], 0.02, steel, 8)   # rear bumper
    # seat, steering, pedals
    sweep([(cx - 0.42 + k * 0.04, cy, 0.0) for k in range(10)],
          lambda i, t: [(math.cos(a) * (0.17 - 0.03 * t), 0.24 + math.sin(a) * (0.14 - 0.1 * t))
                        for a in [math.pi + k * math.pi / 10 for k in range(11)]] +
                       [(math.cos(a) * (0.15 - 0.03 * t), 0.26 + math.sin(a) * (0.12 - 0.1 * t))
                        for a in [2 * math.pi - k * math.pi / 10 for k in range(11)]],
          M("#1c1d21", 0.5))                                                            # moulded seat shell
    o = gbox(cx - 0.46, cy - 0.16, cx - 0.42, cy + 0.16, 0.12, 0.5, M("#1c1d21", 0.5), 0.03)
    spin(o, (0, -0.35, 0), (cx - 0.44, -cy, 0.12))                                       # seat back
    tube([(cx + 0.45, cy, 0.12), (cx + 0.2, cy, 0.3)], 0.012, steel, 6)                  # steering column
    o = gtorus(0.0, 0.0, 0.0, 0.1, 0.014, M("#1c1d21", 0.6), 24)
    spin(o, (0, -0.9, 0), (0, 0, 0))
    move(o, (cx + 0.2, -cy, 0.31))
    gbox(cx + 0.15, cy - 0.04, cx + 0.25, cy + 0.04, 0.3, 0.33, M("#3a3d44", 0.4), 0.005)   # data display
    gbox(cx + 0.17, cy - 0.03, cx + 0.23, cy + 0.03, 0.33, 0.332, M("#5cd88a", 0.2, 0, 1.4))
    for s in (-1, 1):
        gbox(cx + 0.4, cy + s * 0.08 - 0.03, cx + 0.48, cy + s * 0.08 + 0.03, 0.1, 0.2, M("#c8ccd2", 0.3, 0.6))   # pedals
    gsph(cx - 0.15, cy, 0.44, 0.1, M("#d9473f", 0.3), (1, 0.9, 0.95))                         # helmet on the seat
    gbox(cx - 0.08, cy - 0.06, cx - 0.06, cy + 0.06, 0.44, 0.48, M("#1c2a40", 0.1, 0.4))
    # engine beside the seat with chain to the axle
    ex, ey = cx - 0.45, cy + 0.42
    gbox(ex - 0.12, ey - 0.1, ex + 0.12, ey + 0.1, 0.12, 0.3, M("#8a9098", 0.35, 0.6), 0.02)
    for k in range(6):
        gbox(ex - 0.12, ey - 0.1, ex + 0.12, ey + 0.1, 0.3 + k * 0.02, 0.31 + k * 0.02, M("#7a828a", 0.35, 0.6))
    gcyl(ex, ey, 0.04, 0.42, 0.48, M("#3a3d44", 0.4), 12)                                    # spark plug cap
    gcyl_y(ey - 0.12, ey + 0.12, ex + 0.12, 0.24, 0.05, M("#1c1d21", 0.6), 14)               # air box
    tube([(ex - 0.05, ey + 0.1, 0.22), (ex - 0.25, ey + 0.2, 0.25), (ex - 0.45, ey + 0.25, 0.25)], [0.035, 0.04, 0.03],
         M("#b07a40", 0.3, 0.6), 12)                                                     # exhaust
    tube([(ex, ey - 0.12, 0.2), (cx - 0.65, ey - 0.12, 0.13)], 0.006, M("#3a3d44", 0.4, 0.6), 4)
    gcyl_y(ey - 0.14, ey - 0.1, cx - 0.65, 0.13, 0.08, M("#c8ccd2", 0.25, 0.7), 20)           # sprocket
    gcyl(cx - 0.45, cy - 0.38, 0.06, 0.12, 0.3, M("#d9473f", 0.35), 16)                       # fuel tank
    gcyl(cx - 0.45, cy - 0.38, 0.02, 0.3, 0.33, M(BLACK, 0.5), 8)


def kerbs():
    """Chicane section: smooth S of red-and-white rumble kerb on tarmac, grass verge and line."""
    tar = M("#4a4d55", 0.85)
    for x, y in ((1, 0), (2, 0), (0, 1), (1, 1)):
        gbox(x - 0.45, y - 0.45, x + 0.45, y + 0.45, 0.0, 0.04, tar, 0.01)                # tarmac pallet
        for k in range(5):                                                               # aggregate flecks
            gsph(x - 0.3 + ((k * 37 + x * 11) % 60) / 100, y - 0.3 + ((k * 53 + y * 7) % 60) / 100, 0.04,
                 0.012, M("#6a6d75", 0.9), (1, 1, 0.3))
    path = [(x, y, 0.04) for x, y in smooth_path([(2.45, -0.12), (1.75, -0.12), (1.3, -0.05), (1.05, 0.3),
                                                  (0.9, 0.75), (0.65, 1.05), (0.25, 1.12), (-0.45, 1.12)], 120)]
    kerb = [(-0.16, 0.0), (0.16, 0.0), (0.16, 0.012), (0.07, 0.07), (-0.07, 0.07), (-0.16, 0.012)]
    for k, part in enumerate(_chunks(path, 0.17)):
        sweep(part, kerb, M("#d9473f" if k % 2 else WHITE, 0.45), sharp=35)
        if len(part) > 3:                                                                # rumble ridges
            sweep(part[1:-1], [(-0.13, 0.068), (0.13, 0.068), (0.13, 0.078), (-0.13, 0.078)],
                  M("#b83a32" if k % 2 else "#dcdcdc", 0.5))
    sweep(path, rect_prof(0.16, 0.2, 0.0, 0.006), M(WHITE, 0.5))                         # painted edge line
    verge = [(x, y, 0.04) for x, y in smooth_path([(2.45, 0.32), (1.62, 0.32), (1.42, 0.5), (1.38, 0.9),
                                                   (1.4, 1.42)], 60)]
    sweep(verge, rect_prof(-0.08, 0.08, 0.0, 0.03), M("#4f9a46", 0.9))                   # grass on the inside
    for i in range(3, len(verge) - 2, 8):
        x, y, _ = verge[i]
        gsph(x, y, 0.07, 0.03, M("#3f8a3a", 0.9), (1.2, 1.0, 0.6))
    verge2 = [(x, y, 0.04) for x, y in smooth_path([(-0.45, 0.65), (0.35, 0.65), (0.52, 0.45), (0.58, -0.45)], 50)]
    sweep(verge2, rect_prof(-0.08, 0.08, 0.0, 0.03), M("#4f9a46", 0.9))
    for x, y in ((2.25, -0.36), (-0.25, 1.38), (0.55, 1.38), (1.3, 0.78)):               # bollards
        gcone(x, y, 0.05, 0.035, 0.04, 0.3, M("#f2a83b", 0.5), 14)
        gcyl(x, y, 0.047, 0.2, 0.25, M(WHITE, 0.4), 14)
        gcyl(x, y, 0.07, 0.04, 0.06, M(BLACK, 0.6), 14)
    for k in range(4):                                                                   # skid marks
        o = gbox(-0.3, -0.012, 0.3, 0.012, 0.04, 0.042, M("#26272b", 0.9))
        rot_z(o, -25 + k * 6)
        move(o, (1.65 + k * 0.03, -0.3 - k * 0.06, 0))


OBJECTS = [parrot_cage, tortoise, penguins, crocodile, flamingos, python_tank, giraffe_crate, meerkats,
           elephant, monkey_frame,
           outboard, anchor, jet_ski, dinghy, buoys, speedboat, sail_dinghy, swan_pedalo, hovercraft, jetty,
           tyre_stack, fuel_rig, tool_chest, front_wing, engine, chassis, tyre_warmers, podium, kart, kerbs]


def main(only):
    ba.OUT = OUT
    for f in OBJECTS:
        if only and f.__name__ not in only:
            continue
        ba.reset(fine=True)
        _mats.clear()
        f()
        ba.export(f.__name__, smooth=None)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
