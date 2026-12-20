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
    gbox(-0.42, -0.42, 0.42, 0.42, 0.0, 0.04, M("#8a6236", 0.75))       # pallet board
    straw(-0.4, -0.4, 0.4, 0.4, 0.04)
    shell = M("#7a6a3a", 0.7)
    gsph(-0.03, 0.0, 0.12, 0.3, shell, (1.1, 0.95, 0.75))
    for k in range(6):                                                  # shell plates
        a = k * math.tau / 6
        gsph(-0.03 + math.cos(a) * 0.17, math.sin(a) * 0.15, 0.27, 0.075, M("#9a8448", 0.7), (1, 1, 0.45))
    gsph(-0.03, 0.0, 0.34, 0.09, M("#9a8448", 0.7), (1, 1, 0.45))
    gtorus(-0.03, 0.0, 0.14, 0.31, 0.03, M("#5a4a2a", 0.7))             # shell rim
    skin = M("#8a8a6a", 0.8)
    for x, y in ((0.18, 0.2), (0.18, -0.2), (-0.24, 0.2), (-0.24, -0.2)):
        gsph(x, y, 0.08, 0.07, skin, (1, 1, 0.8))
    gcyl_x(0.22, 0.34, 0.0, 0.14, 0.05, skin, 12)                       # neck
    gsph(0.37, 0.0, 0.17, 0.07, skin, (1.2, 0.9, 0.8))                  # head
    for s in (-1, 1):
        gsph(0.41, s * 0.045, 0.2, 0.012, M(BLACK))
    gcyl(0.3, 0.28, 0.06, 0.04, 0.07, M("#c8ccd2", 0.3))                # lettuce dish
    gsph(0.3, 0.28, 0.09, 0.05, M("#7ab04a"), (1, 1, 0.5))
    gbox(-0.4, 0.35, -0.1, 0.41, 0.04, 0.16, M(WHITE, 0.9))             # name tag "Gerald"


def penguins():
    tray = M("#3f6f9a", 0.4, 0.3)
    gprism(rounded_rect(-0.45, -0.4, 1.45, 0.4, 0.1), 0.0, 0.12, tray)
    gprism(rounded_rect(-0.4, -0.35, 1.4, 0.35, 0.08), 0.12, 0.13, M("#e8f4f8", 0.2))   # ice
    for x, y in ((-0.2, 0.2), (0.6, -0.2), (1.2, 0.15), (0.2, -0.15)):
        o = gbox(x - 0.1, y - 0.08, x + 0.1, y + 0.08, 0.13, 0.2, M("#cfeaf2", 0.1), 0.02)
        rot_z(o, x * 40)
    for i, (x, y, h) in enumerate(((0.0, 0.05, 1.0), (0.5, 0.1, 0.9), (1.0, -0.05, 1.05))):
        body = M(BLACK, 0.5)
        gsph(x, y, 0.13 + 0.2 * h, 0.13, body, (1, 1, 1.6 * h))
        gsph(x + 0.06, y, 0.13 + 0.18 * h, 0.1, M(WHITE, 0.5), (0.7, 0.85, 1.5 * h))   # white front
        gsph(x, y, 0.13 + 0.42 * h, 0.085, body)                         # head
        for s in (-1, 1):
            gsph(x + 0.06, y + s * 0.035, 0.13 + 0.44 * h, 0.022, M(WHITE, 0.3))
            gsph(x + 0.075, y + s * 0.035, 0.13 + 0.44 * h, 0.011, M(BLACK))
            o = gbox(x - 0.03, y + s * 0.13 - 0.015, x + 0.05, y + s * 0.13 + 0.015, 0.13 + 0.12 * h, 0.13 + 0.3 * h, body)
            spin(o, (s * 0.25, 0, 0))                                    # flippers
            gsph(x + 0.06, y + s * 0.05, 0.14, 0.035, M("#f2a83b", 0.5), (1.4, 1, 0.4))   # feet
        gcone(x + 0.08, y, 0.025, 0.0, 0.13 + 0.38 * h, 0.13 + 0.42 * h, M("#f2a83b", 0.4), 8)  # beak
    gbox(1.15, -0.1, 1.35, 0.05, 0.13, 0.18, M("#c0c8d0", 0.3, 0.5))     # fish bucket
    for k in range(3):
        gsph(1.2 + k * 0.05, -0.03, 0.19, 0.025, M("#9aa3ab", 0.3, 0.6), (2, 1, 0.6))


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
    pts = [(-0.45, -0.45), (1.45, -0.45), (1.45, 0.45), (0.45, 0.45), (0.45, 1.45), (-0.45, 1.45)]
    gprism(pts, 0.0, 0.1, M("#9aa3ab", 0.8))                            # paddling pool rim
    gprism([(-0.38, -0.38), (1.38, -0.38), (1.38, 0.38), (0.38, 0.38), (0.38, 1.38), (-0.38, 1.38)],
           0.1, 0.105, M(WATER, 0.05))
    pink = M("#f08aa8", 0.6)
    for x, y, a in ((0.0, 0.0, 0.0), (1.0, 0.05, 0.8), (0.0, 1.0, -0.6)):
        for s in (-1, 1):                                               # legs (one tucked)
            if s > 0:
                gcyl(x, y + 0.04, 0.01, 0.1, 0.42, M("#e06a88", 0.5), 8)
            else:
                gcyl(x, y - 0.04, 0.01, 0.3, 0.42, M("#e06a88", 0.5), 8)
        gsph(x, y, 0.47, 0.11, pink, (1.5, 0.9, 0.8))                   # body
        gsph(x - 0.12, y, 0.5, 0.06, M("#d86a8a", 0.6), (1.3, 0.8, 0.6))  # tail feathers
        gcyl(x + 0.1, y, 0.022, 0.5, 0.7, pink, 10)                     # neck
        gsph(x + 0.1, y, 0.72, 0.045, pink)
        o = gcone(x + 0.16, y, 0.02, 0.008, 0.7, 0.72, M(BLACK, 0.4), 8)
        spin(o, (0, math.pi / 2 + 0.6, 0))
        for s in (-1, 1):
            gsph(x + 0.12, y + s * 0.03, 0.735, 0.01, M(BLACK))
    for x, y in ((0.6, -0.2), (-0.2, 0.6), (1.2, -0.25)):              # lily pads
        gcyl(x, y, 0.08, 0.105, 0.11, M(LEAF, 0.6))
    gsph(1.25, 0.25, 0.12, 0.03, M("#f6f4ee"))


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
    """Tall crate on the long arm; the giraffe's neck and head out over the foot."""
    slat_crate(-0.45, -0.42, 2.45, 0.42, 0.55)
    straw(-0.4, -0.38, 2.4, 0.38, 0.05)
    spot = M("#e8a23a", 0.7)
    dark = M("#8a4a1a", 0.7)
    gsph(1.2, 0.0, 0.42, 0.3, spot, (2.6, 1.0, 0.7))                     # lying body
    for k in range(12):
        gsph(0.6 + (k % 6) * 0.25, -0.2 + (k // 6) * 0.4, 0.5, 0.07, dark, (1, 1, 0.3))
    for k in range(5):
        gsph(0.8 + k * 0.22, 0.0, 0.62, 0.06, dark, (1, 1, 0.3))
    # neck from the front of the body down toward cell (0, 1), resting on a cushion
    for k in range(9):
        t = k / 8
        gsph(0.35 - t * 0.35, 0.1 + t * 0.85, 0.55 - t * 0.2, 0.09 - t * 0.02, spot)
        if k % 2:
            gsph(0.35 - t * 0.35, 0.1 + t * 0.85, 0.62 - t * 0.2, 0.035, dark, (1, 1, 0.5))
    gbox(-0.35, 0.7, 0.35, 1.4, 0.0, 0.2, M("#d9473f", 0.9), 0.06)       # cushion
    gsph(0.0, 1.05, 0.33, 0.1, spot, (1, 1.6, 0.9))                       # head
    gsph(0.0, 1.22, 0.3, 0.07, M("#d8b07a", 0.7), (1, 1, 0.8))            # muzzle
    for s in (-1, 1):
        gcyl(s * 0.05, 0.98, 0.012, 0.38, 0.48, dark)                     # ossicones
        gsph(s * 0.05, 0.98, 0.49, 0.022, M("#3a2410"))
        gsph(s * 0.08, 1.1, 0.38, 0.016, M(BLACK))                        # eyes
        o = gsph(s * 0.12, 0.98, 0.42, 0.04, spot, (0.6, 1.5, 0.5))       # ears
    gcyl_x(-0.25, 0.25, 1.32, 0.25, 0.006, M("#3a2410"), 6)               # mouth
    label(1.7, -0.42, 2.3, 0.42, 0.3)


def meerkats():
    gprism([(-0.45, -0.45), (2.45, -0.45), (2.45, 0.45), (1.45, 0.45), (1.45, 1.45), (0.55, 1.45), (0.55, 0.45),
            (-0.45, 0.45)], 0.0, 0.14, M("#8a6236", 0.75))               # sand pit frame
    gprism([(-0.4, -0.4), (2.4, -0.4), (2.4, 0.4), (1.4, 0.4), (1.4, 1.4), (0.6, 1.4), (0.6, 0.4),
            (-0.4, 0.4)], 0.14, 0.16, M(SAND, 0.95))
    for x, y in ((0.2, -0.1), (1.6, 0.1), (1.0, 1.0)):                    # burrow mounds
        gsph(x, y, 0.16, 0.16, M("#c8a868", 0.95), (1, 1, 0.45))
        gcyl(x, y, 0.06, 0.16, 0.24, M("#3a2a1a", 0.95))
    fur = M("#c8a070", 0.8)
    for x, y, h in ((0.5, 0.15, 1.0), (0.75, -0.15, 0.9), (1.3, -0.2, 1.05), (2.1, 0.0, 0.95), (1.0, 0.65, 1.0)):
        gsph(x, y, 0.16 + 0.15 * h, 0.06, fur, (1, 1, 2.6 * h))           # standing body
        gsph(x + 0.02, y, 0.16 + 0.12 * h, 0.04, M("#e8d0a8", 0.8), (0.8, 1, 2.2 * h))
        gsph(x, y, 0.16 + 0.33 * h, 0.05, fur, (1.1, 1, 1))               # head
        gsph(x + 0.05, y, 0.16 + 0.32 * h, 0.025, fur, (1.4, 1, 0.8))      # snout
        for s in (-1, 1):
            gsph(x + 0.035, y + s * 0.025, 0.16 + 0.345 * h, 0.014, M("#2a1a0a"))   # eye patches
            gsph(x + 0.03, y + s * 0.04, 0.16 + 0.23 * h, 0.018, fur)               # paws
        gcyl(x - 0.06, y, 0.015, 0.16, 0.26, fur, 8)                        # tail
    o = gbox(2.0, 0.2, 2.35, 0.25, 0.16, 0.55, M(WOOD_L))                  # lookout post
    gbox(1.95, 0.15, 2.4, 0.3, 0.55, 0.58, M(WOOD_L))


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


def monkey_frame():
    bark = M("#7a5a3a", 0.9)
    cells = [(1, 0), (2, 0), (0, 1), (1, 1)]
    for x, y in cells:
        gbox(x - 0.45, y - 0.45, x + 0.45, y + 0.45, 0.0, 0.04, M("#6a8a4a", 0.95))   # turf base
    for x, y in ((2.3, -0.3), (0.7, -0.3), (-0.3, 1.3), (1.3, 1.3)):
        gcyl(x, y, 0.05, 0.04, 0.72, bark)                                 # posts
    gcyl_x(0.7, 2.3, -0.3, 0.7, 0.04, bark)                                # branches
    gcyl_x(-0.3, 1.3, 1.3, 0.7, 0.04, bark)
    gcyl_y(-0.3, 1.3, 1.0, 0.6, 0.04, bark)
    gcyl_y(-0.3, 1.3, 0.7, 0.58, 0.03, bark)
    for x, y in ((1.5, -0.3), (0.3, 1.3)):                                 # hanging ropes
        gcyl(x, y, 0.012, 0.3, 0.7, M("#c9a26b", 0.9), 8)
        gtorus(x, y, 0.3, 0.06, 0.015, M("#c9a26b", 0.9))
    for x, y in ((0.7, -0.3), (2.3, -0.3), (-0.3, 1.3), (1.3, 1.3)):        # leaves on posts
        for k in range(4):
            gsph(x + math.cos(k * 1.6) * 0.1, y + math.sin(k * 1.6) * 0.1, 0.75, 0.09, M(LEAF, 0.8))
    fur = M("#8a5a3a", 0.8)
    face = M("#e8c8a0", 0.7)
    for x, y, z in ((1.6, -0.3, 0.55), (1.0, 0.6, 0.44)):                  # two monkeys hanging
        gsph(x, y, z, 0.08, fur, (1, 1, 1.3))
        gsph(x, y, z + 0.13, 0.06, fur)
        gsph(x + 0.04, y, z + 0.12, 0.04, face, (0.6, 1, 0.9))
        for s in (-1, 1):
            gsph(x + 0.065, y + s * 0.02, z + 0.14, 0.01, M(BLACK))
            gsph(x, y + s * 0.065, z + 0.14, 0.022, face)                  # ears
            gcyl(x, y + s * 0.05, 0.015, z + 0.05, 0.7, fur, 8)            # arms up to the branch
        o = gcyl(x - 0.08, y, 0.012, z - 0.15, z, fur, 8)                  # tail
    for k in range(3):                                                     # bananas
        o = gbox(0.2 + k * 0.06, 0.95, 0.3 + k * 0.06, 0.99, 0.04, 0.07, M("#f2d84b", 0.5))
        rot_z(o, 20)


# ---------------------------------------------------------------------------
# Boatyard
# ---------------------------------------------------------------------------

def outboard():
    gbox(-0.4, -0.15, 0.4, 0.15, 0.0, 0.04, M("#3a3d44", 0.5, 0.5))         # stand feet
    gbox(-0.05, -0.38, 0.05, 0.38, 0.0, 0.04, M("#3a3d44", 0.5, 0.5))
    gbox(-0.04, -0.04, 0.04, 0.04, 0.04, 0.45, M("#3a3d44", 0.5, 0.5))      # stand post
    gbox(-0.25, -0.05, 0.1, 0.05, 0.42, 0.47, M("#3a3d44", 0.5, 0.5))       # transom board
    cowl = M("#2a2d33", 0.3)
    gprism(rounded_rect(-0.35, -0.16, 0.1, 0.16, 0.12), 0.47, 0.72, cowl)   # engine cowl
    gsph(-0.12, 0.0, 0.72, 0.18, cowl, (1.3, 0.9, 0.35))
    gbox(-0.34, -0.165, 0.09, 0.165, 0.58, 0.61, M("#d9473f", 0.4))        # red stripe
    gbox(-0.25, 0.165, -0.05, 0.17, 0.64, 0.68, M(WHITE))                   # badge
    gbox(-0.1, -0.06, 0.04, 0.06, 0.1, 0.47, M("#4a4d55", 0.4, 0.5))        # leg
    gsph(-0.03, 0.0, 0.12, 0.07, M("#4a4d55", 0.4, 0.5), (1.6, 0.9, 0.8))  # gearcase
    gcyl_x(0.08, 0.14, 0.0, 0.12, 0.02, chrome(), 8)
    for k in range(3):                                                    # propeller
        a = k * math.tau / 3
        o = gbox(0.13, -0.015, 0.15, 0.015, 0.0, 0.11, M(BRASS, 0.3, 0.8))
        spin(o, (a, 0, 0), (0.14, 0.0, 0.12))
    gcyl_x(0.1, 0.42, 0.0, 0.6, 0.02, M("#c8ccd2", 0.3, 0.7))              # tiller
    gcyl_x(0.36, 0.44, 0.0, 0.6, 0.03, M(BLACK, 0.6))
    gcyl(0.28, 0.25, 0.08, 0.04, 0.24, M("#d9473f", 0.4))                   # fuel can
    gcyl(0.28, 0.25, 0.02, 0.24, 0.27, M(BLACK))


def anchor():
    gbox(-0.42, -0.42, 0.42, 0.42, 0.0, 0.04, M(WOOD_D, 0.8))
    iron = M("#3a3d44", 0.45, 0.7)
    gbox(-0.05, -0.3, 0.05, 0.3, 0.04, 0.12, iron)                         # shank (lying)
    gtorus(0.0, -0.34, 0.08, 0.06, 0.018, iron)                            # ring
    gbox(-0.25, -0.22, 0.25, -0.18, 0.04, 0.1, iron)                       # stock
    for s in (-1, 1):                                                     # flukes
        o = gbox(0.0, 0.18, s * 0.22, 0.24, 0.04, 0.1, iron)
        rot_z(o, -s * 25)
        gcone(s * 0.24, 0.12, 0.05, 0.0, 0.04, 0.1, iron, 3)
    gcyl_y(0.22, 0.32, 0.0, 0.08, 0.05, iron, 12)                          # crown
    for k in range(14):                                                   # coiled chain
        a = k * math.tau / 7
        r = 0.12 + 0.012 * (k // 7)
        gtorus(0.2 + math.cos(a) * r, -0.05 + math.sin(a) * r, 0.06 + 0.035 * (k // 7), 0.03, 0.01, iron, 12)
    gtorus(-0.22, 0.2, 0.08, 0.13, 0.035, M(WHITE, 0.5))                   # rope coil
    gtorus(-0.22, 0.2, 0.14, 0.11, 0.035, M(WHITE, 0.5))
    gsph(-0.22, 0.2, 0.12, 0.08, M("#e5584f", 0.4), (1, 1, 0.5))           # fender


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
    gcyl(x, y, r, z, z + w, M("#1c1d21", 0.75), 32)
    gcyl(x, y, r * 0.62, z + w - 0.005, z + w + 0.005, M("#3a3d44", 0.4, 0.6), 24)
    gcyl(x, y, r * 0.2, z + w, z + w + 0.02, M(BRASS, 0.3, 0.8), 12)
    gtorus(x, y, z + w, r * 0.82, 0.012, M(band, 0.4), 32)
    for k in range(5):
        a = k * math.tau / 5
        gcyl(x + math.cos(a) * r * 0.38, y + math.sin(a) * r * 0.38, 0.015, z + w, z + w + 0.012, chrome(), 8)


def tyre_stack():
    for i, band in enumerate(("#f2c84b", "#d9473f", "#f2c84b")):
        _tyre(0.0, 0.0, i * 0.24, 0.36, 0.23, band)
    gbox(-0.38, -0.02, -0.34, 0.02, 0.1, 0.72, M("#3a3d44", 0.4))           # strap
    gbox(0.15, -0.3, 0.35, -0.24, 0.72, 0.74, M(WHITE, 0.9))                # set label


def fuel_rig():
    gbox(-0.42, -0.42, 0.42, 0.42, 0.0, 0.05, M("#3a3d44", 0.5, 0.5))
    gcyl(-0.1, 0.0, 0.28, 0.05, 0.62, M("#d9473f", 0.35, 0.3), 32)          # tank
    for z in (0.15, 0.5):
        gtorus(-0.1, 0.0, z, 0.285, 0.015, M("#3a3d44", 0.4, 0.6))
    gcyl(-0.1, 0.0, 0.1, 0.62, 0.66, M("#3a3d44", 0.4, 0.6))
    gbox(-0.3, 0.27, 0.1, 0.29, 0.3, 0.45, M("#f2c84b", 0.4))              # hazard label
    gbox(-0.2, 0.285, 0.0, 0.295, 0.34, 0.41, M(BLACK))
    gcyl(0.3, -0.25, 0.02, 0.05, 0.6, chrome())                             # hose hanger
    gbox(0.25, -0.3, 0.36, -0.2, 0.58, 0.64, chrome())
    for k in range(8):                                                     # coiled hose
        a = k * 0.8
        gsph(0.25 + math.cos(a) * 0.08, 0.0 + math.sin(a) * 0.08, 0.2 + k * 0.05, 0.035, M(BLACK, 0.6))
    gbox(0.15, 0.15, 0.35, 0.35, 0.05, 0.2, M("#3a3d44", 0.5), 0.02)        # nozzle
    gcyl_x(0.2, 0.42, 0.25, 0.22, 0.03, M(BRASS, 0.3, 0.8), 12)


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
    carbon = M("#1c1d21", 0.25, 0.2)
    gbox(-0.4, -0.25, 2.4, 0.25, 0.0, 0.06, M("#3a3d44", 0.6))              # foam stand
    for x in (0.0, 1.0, 2.0):
        gbox(x - 0.1, -0.2, x + 0.1, 0.2, 0.06, 0.12, M("#f2c84b", 0.8))
    for k, (z, w) in enumerate(((0.14, 0.34), (0.19, 0.26), (0.24, 0.18))):  # wing elements
        y0 = -0.3 + k * 0.1
        gbox(-0.38, y0, 2.38, y0 + w, z, z + 0.035, carbon if k else M("#d9473f", 0.3))
    for x in (-0.42, 2.38):                                                # endplates
        gbox(x, -0.35, x + 0.04, 0.3, 0.12, 0.42, M("#d9473f", 0.3))
        gbox(x - 0.002, -0.2, x + 0.042, 0.1, 0.25, 0.32, M(WHITE))         # sponsor
    gbox(0.75, -0.1, 1.25, 0.25, 0.17, 0.4, carbon)                         # nose mount pylons
    gbox(0.8, -0.05, 1.2, 0.2, 0.4, 0.46, M("#d9473f", 0.3))
    gbox(0.3, -0.36, 0.6, -0.33, 0.15, 0.19, M(WHITE))                      # number 1
    gbox(1.4, -0.36, 1.7, -0.33, 0.15, 0.19, M(WHITE))


def engine():
    """V8 with gearbox off one bank, on the L."""
    block = M("#9aa3ab", 0.35, 0.7)
    gbox(-0.4, -0.4, 1.4, 0.4, 0.0, 0.06, M("#3a3d44", 0.5))                # engine stand
    gbox(-0.4, 0.4, 0.4, 1.4, 0.0, 0.06, M("#3a3d44", 0.5))
    gbox(-0.3, -0.25, 1.2, 0.25, 0.06, 0.35, block, 0.03)                   # sump/block
    for s in (-1, 1):                                                     # cylinder banks
        o = gbox(-0.25, s * 0.12 - 0.13, 1.15, s * 0.12 + 0.13, 0.3, 0.52, block, 0.03)
        spin(o, (s * 0.45, 0, 0))
        o = gbox(-0.25, s * 0.22 - 0.1, 1.15, s * 0.22 + 0.1, 0.5, 0.58, M("#d9473f", 0.3), 0.02)   # cam covers
        spin(o, (s * 0.45, 0, 0))
        for k in range(4):                                                # exhaust primaries
            x = -0.1 + k * 0.35
            gcyl_y(s * 0.28, s * 0.42, x, 0.36, 0.035, M("#b07a40", 0.3, 0.8), 12)
    for k in range(8):                                                    # trumpets
        x = -0.15 + (k % 4) * 0.35
        y = -0.06 if k < 4 else 0.06
        gcyl(x, y, 0.045, 0.52, 0.7, chrome(), 12)
    gcyl_y(-0.3, 0.3, -0.38, 0.25, 0.14, M("#3a3d44", 0.4, 0.6), 24)       # bellhousing / flywheel
    # gearbox down the foot cell
    gbox(-0.18, 0.3, 0.18, 1.35, 0.1, 0.38, M("#7a828a", 0.4, 0.6), 0.03)
    for k in range(5):
        gbox(-0.2, 0.45 + k * 0.18, 0.2, 0.5 + k * 0.18, 0.1, 0.4, M("#5a626a", 0.4, 0.6))
    gcyl_x(-0.3, 0.3, 1.25, 0.2, 0.06, chrome(), 12)                        # driveshaft stubs
    gbox(0.22, 0.95, 0.42, 1.4, 0.06, 0.07, M(WHITE, 0.9))                  # oil mat
    gcyl(0.32, 1.2, 0.06, 0.07, 0.2, M("#3f7fd0", 0.3))                     # oil can


def chassis():
    """Rolling chassis: monocoque, nose, front wheels off, on trestles."""
    red = M("#d9473f", 0.25, 0.2)
    carbon = M("#1c1d21", 0.25, 0.2)
    for x in (0.0, 1.5, 2.8):                                              # trestles
        gbox(x - 0.1, -0.35, x + 0.1, 0.35, 0.0, 0.12, M("#f2c84b", 0.6))
    gprism([(-0.4, -0.32), (1.6, -0.32), (3.1, -0.1), (3.45, 0.0), (3.1, 0.1), (1.6, 0.32), (-0.4, 0.32)],
           0.12, 0.3, red)                                                  # floor + nose
    gprism([(0.2, -0.26), (1.5, -0.24), (2.6, -0.1), (2.6, 0.1), (1.5, 0.24), (0.2, 0.26)], 0.3, 0.48, red)   # tub
    gprism(rounded_rect(0.55, -0.15, 1.15, 0.15, 0.12), 0.47, 0.49, M(BLACK, 0.8))   # cockpit
    gbox(0.65, -0.12, 0.8, 0.12, 0.42, 0.6, M("#2a2d33", 0.5))             # seat back
    gcyl_x(1.05, 1.08, 0.0, 0.55, 0.08, carbon, 16)                         # steering wheel
    gbox(1.07, -0.04, 1.09, 0.04, 0.53, 0.57, M("#5cc8d8", 0.1, 0, 1.0))
    o = gbox(0.3, -0.02, 1.2, 0.02, 0.62, 0.64, M("#9aa3ab", 0.3, 0.7))     # halo
    for y in (-0.15, 0.15):
        gbox(0.32, y - 0.015, 0.36, y + 0.015, 0.48, 0.63, M("#9aa3ab", 0.3, 0.7))
    gbox(1.15, -0.02, 1.2, 0.02, 0.48, 0.63, M("#9aa3ab", 0.3, 0.7))
    for s in (-1, 1):                                                     # sidepods
        gprism(rounded_rect(-0.35, s * 0.25 - 0.08 if s > 0 else -0.4, 0.6, 0.4 if s > 0 else -0.17, 0.06),
               0.3, 0.45, red)
        gbox(0.45, s * 0.33 - 0.06, 0.6, s * 0.33 + 0.06, 0.32, 0.43, M(BLACK, 0.8))   # radiator inlet
        for x in (2.1, 2.5):                                              # suspension arms
            gcyl_y(s * 0.08, s * 0.42, x, 0.3, 0.015, carbon, 8)
        gcyl_y(s * 0.38, s * 0.44, 2.3, 0.3, 0.06, M("#9aa3ab", 0.3, 0.8), 12)   # hub (wheels off)
    gbox(1.6, -0.22, 2.0, -0.2, 0.32, 0.42, M(WHITE))                       # number 1 on the side
    gbox(1.6, 0.2, 2.0, 0.22, 0.32, 0.42, M(WHITE))
    gbox(2.9, -0.06, 3.2, 0.06, 0.29, 0.31, M("#f2c84b", 0.5))              # nose tip stripe


def tyre_warmers():
    """Rack of tyres in electric blankets, pit board on the foot cell."""
    gbox(-0.42, -0.35, 2.42, 0.35, 0.0, 0.05, M("#3a3d44", 0.5, 0.5))      # rack base
    for x in (-0.4, 2.36):
        gbox(x, -0.35, x + 0.04, 0.35, 0.05, 0.62, M("#3a3d44", 0.5, 0.5))
    for k in range(3):
        x = k * 1.0
        gcyl_y(-0.13, 0.13, x, 0.33, 0.29, M("#d9473f", 0.85), 28)           # blanket
        gcyl_y(-0.135, 0.135, x, 0.33, 0.12, M("#3a3d44", 0.4, 0.6), 20)    # rim showing
        gcyl_y(-0.14, 0.14, x, 0.33, 0.05, M(BRASS, 0.3, 0.8), 12)
        gbox(x - 0.1, 0.13, x + 0.1, 0.14, 0.5, 0.56, M("#5cd88a", 0.2, 0, 1.5))   # temp display
        for y in (-0.2, 0.2):
            gtorus(x, y, 0.06, 0.06, 0.012, M(BLACK, 0.6), 12)              # cables
    gbox(-0.42, -0.02, 2.42, 0.02, 0.6, 0.64, M("#3a3d44", 0.5, 0.5))
    # pit board on the foot
    gcyl(0.0, 1.2, 0.02, 0.05, 0.4, chrome())
    gbox(-0.3, 0.7, 0.3, 1.35, 0.0, 0.05, M("#3a3d44", 0.5, 0.5))
    gbox(-0.32, 0.75, 0.32, 1.3, 0.4, 0.43, M(BLACK, 0.5))
    gbox(-0.25, 0.8, 0.25, 0.95, 0.43, 0.44, M("#f2c84b", 0.4))            # "P1"
    gbox(-0.25, 1.0, 0.1, 1.1, 0.43, 0.44, M(WHITE, 0.4))                  # "+0.4"
    gbox(-0.25, 1.15, 0.2, 1.25, 0.43, 0.44, M("#d9473f", 0.4))            # "BOX"


def podium():
    """1-2-3 podium across the bar, champagne crate on the stem cell."""
    for x, h, c in ((0.0, 0.3, "#c8ccd2"), (1.0, 0.45, "#f2c84b"), (2.0, 0.22, "#c97a3c")):
        gbox(x - 0.45, -0.42, x + 0.45, 0.42, 0.0, h, M(WHITE, 0.4), 0.02)
        gbox(x - 0.46, -0.43, x + 0.46, 0.43, h - 0.04, h, M(c, 0.4, 0.4))
        gbox(x - 0.15, 0.42, x + 0.15, 0.44, h * 0.3, h * 0.8, M(c, 0.4, 0.5))   # medal number plaque
    gcyl(1.0, 0.0, 0.08, 0.45, 0.5, M("#3a3d44", 0.4))                       # trophy base
    gcyl(1.0, 0.0, 0.02, 0.5, 0.6, M(BRASS, 0.25, 0.9))
    gcone(1.0, 0.0, 0.05, 0.13, 0.6, 0.78, M(BRASS, 0.25, 0.9))
    for s in (-1, 1):
        o = gtorus(1.0, s * 0.13, 0.7, 0.05, 0.012, M(BRASS, 0.25, 0.9))
        spin(o, (math.pi / 2, 0, 0))
    gcyl(0.0, 0.0, 0.05, 0.3, 0.38, M("#c8ccd2", 0.25, 0.9))                 # small cups
    gcone(0.0, 0.0, 0.03, 0.07, 0.38, 0.5, M("#c8ccd2", 0.25, 0.9))
    gcyl(2.0, 0.0, 0.05, 0.22, 0.3, M("#c97a3c", 0.25, 0.9))
    gcone(2.0, 0.0, 0.03, 0.07, 0.3, 0.42, M("#c97a3c", 0.25, 0.9))
    # champagne crate
    slat_crate(0.6, 0.6, 1.4, 1.4, 0.3)
    for k in range(6):
        x = 0.75 + (k % 3) * 0.25
        y = 0.8 + (k // 3) * 0.4
        gcyl(x, y, 0.06, 0.05, 0.45, M("#2f5a3a", 0.2, 0.2))
        gcyl(x, y, 0.025, 0.45, 0.55, M("#2f5a3a", 0.2, 0.2))
        gcyl(x, y, 0.03, 0.5, 0.57, M(BRASS, 0.3, 0.8))
    gbox(0.6, 1.38, 1.0, 1.41, 0.1, 0.22, M(WHITE, 0.9))


def kart():
    frame = M("#c8ccd2", 0.3, 0.7)
    for s in (0.05, 0.95):                                                 # chassis rails
        gcyl_x(-0.25, 1.25, s, 0.12, 0.02, frame, 8)
    gcyl_y(0.05, 0.95, -0.25, 0.12, 0.02, frame, 8)
    gcyl_y(0.05, 0.95, 1.25, 0.12, 0.02, frame, 8)
    for x, y in ((-0.2, -0.2), (-0.2, 1.2), (1.2, -0.2), (1.2, 1.2)):      # wheels
        w = 0.24 if x < 0 else 0.18
        gcyl_y(y - w / 2, y + w / 2, x, 0.14, 0.14, M("#1c1d21", 0.75), 24)
        gcyl_y(y - w / 2 - 0.005, y + w / 2 + 0.005, x, 0.14, 0.08, M("#f2c84b", 0.4, 0.4), 16)
    gcyl_y(-0.2, 1.2, -0.2, 0.14, 0.02, frame, 8)                           # rear axle
    gprism([(0.9, 0.1), (1.42, 0.25), (1.42, 0.75), (0.9, 0.9)], 0.06, 0.16, M("#3f7fd0", 0.35))   # nose
    for y0, y1 in ((-0.08, 0.15), (0.85, 1.08)):                           # side pods
        gbox(0.0, y0, 0.9, y1, 0.08, 0.2, M("#3f7fd0", 0.35), 0.03)
    gbox(-0.05, 0.25, 0.1, 0.75, 0.08, 0.22, M("#3f7fd0", 0.35))           # rear bumper
    gprism(rounded_rect(0.25, 0.3, 0.6, 0.7, 0.1), 0.1, 0.22, M(BLACK, 0.6))   # seat
    gbox(0.22, 0.32, 0.32, 0.68, 0.2, 0.45, M(BLACK, 0.6))
    gcyl(0.85, 0.5, 0.015, 0.15, 0.4, frame)                                # steering column
    gcyl_x(0.84, 0.86, 0.5, 0.42, 0.1, M(BLACK, 0.5), 16)
    gbox(0.15, 0.82, 0.5, 1.0, 0.12, 0.4, M("#4a4d55", 0.4, 0.6))           # engine
    gcyl(0.3, 0.92, 0.05, 0.4, 0.45, M("#3a3d44", 0.4))
    gcyl_x(0.0, 0.2, 0.95, 0.3, 0.035, M("#b07a40", 0.3, 0.8))              # exhaust
    gbox(1.1, 0.42, 1.4, 0.58, 0.16, 0.17, M(WHITE))                        # number plate
    gsph(0.42, 0.5, 0.52, 0.12, M("#d9473f", 0.2))                          # helmet on the seat
    gbox(0.48, 0.42, 0.56, 0.58, 0.5, 0.56, M("#2a2d33", 0.1, 0.3))


def kerbs():
    cells = [(1, 0), (2, 0), (0, 1), (1, 1)]
    for x, y in cells:
        gbox(x - 0.45, y - 0.45, x + 0.45, y + 0.45, 0.0, 0.05, M("#4a4d55", 0.8))   # tarmac pallet
    # kerb strips running along the S
    runs = [((0.55, -0.15), (2.45, 0.15), "x"), ((0.85, 0.0), (1.15, 1.0), "y"), ((-0.45, 0.85), (1.15, 1.15), "x")]
    for (x0, y0), (x1, y1), ax in runs:
        n = int(round(((x1 - x0) if ax == "x" else (y1 - y0)) / 0.2))
        for k in range(n):
            c = M("#d9473f" if k % 2 else WHITE, 0.5)
            if ax == "x":
                gbox(x0 + k * 0.2, y0, x0 + (k + 1) * 0.2, y1, 0.05, 0.16, c)
            else:
                gbox(x0, y0 + k * 0.2, x1, y0 + (k + 1) * 0.2, 0.05, 0.16, c)
    for x, y in ((2.2, -0.35), (-0.2, 1.35), (0.65, 1.35)):                 # bollard markers
        gcone(x, y, 0.06, 0.04, 0.05, 0.35, M("#f2a83b", 0.5), 12)
        gcyl(x, y, 0.05, 0.25, 0.3, M(WHITE, 0.4))
    gbox(1.6, 0.25, 2.3, 0.4, 0.05, 0.07, M(WHITE, 0.6))                    # painted white line
    gbox(-0.3, 0.55, 0.4, 0.62, 0.05, 0.07, M(WHITE, 0.6))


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
