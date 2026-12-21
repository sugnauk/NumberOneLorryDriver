"""Gym fit-out: weights, machines and a boxing ring for the gym-themed lorry.

    python tools/blender/build_gym.py            # everything
    python tools/blender/build_gym.py -- barbell  # just some

Conventions as in build_cargo.py: grid cell (x, y) centred on (x, y) in grid
space (y down the screen), floor at z = 0, everything under 0.8 high, and
every object reads clearly from straight above.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from build_cargo import (  # noqa: E402
    BLACK, WHITE, M, ba, chrome, gbox, gcyl, gcyl_x, gcyl_y, gsph, gtorus, spin, rounded_rect, _mats, OUT,
)
from build_cargo_extra import tube  # noqa: E402
from build_cargo_clear import poly  # noqa: E402

RUBBER = "#1f2124"
RUBBER_L = "#2e3135"
STEEL = "#9aa3ab"
RED = "#d9372d"
BLUE = "#2a6ac0"
YELLOW = "#f2c22e"
GREEN = "#3aa84a"
PAD = "#2a2c30"
PLATE = {25: RED, 20: BLUE, 15: YELLOW, 10: GREEN, 5: WHITE}


def floor_mat(x0, y0, x1, y1, col=RUBBER, h=0.03):
    gbox(x0, y0, x1, y1, 0.0, h, M(col, 0.9))


def plate_x(x, y, z, kg, t=0.05):
    """A bumper plate standing on edge, face across x (bar along x)."""
    r = {25: 0.22, 20: 0.22, 15: 0.2, 10: 0.17, 5: 0.12}[kg]
    gcyl_x(x - t / 2, x + t / 2, y, z, r, M(PLATE[kg], 0.6), 28)
    gcyl_x(x - t / 2 - 0.004, x + t / 2 + 0.004, y, z, 0.05, chrome(), 16)
    return r


def barbell_x(x0, x1, y, z, plates=(25, 20)):
    """An Olympic bar along x with collars and plates loaded on both ends."""
    gcyl_x(x0, x1, y, z, 0.016, chrome(), 12)
    for s, xe in ((1, x0), (-1, x1)):
        sleeve0 = xe + s * 0.02
        gcyl_x(min(sleeve0, sleeve0 + s * 0.38), max(sleeve0, sleeve0 + s * 0.38), y, z, 0.026, chrome(), 12)
        xc = sleeve0 + s * 0.38
        gcyl_x(min(xc, xc + s * 0.04), max(xc, xc + s * 0.04), y, z, 0.04, M(STEEL, 0.3, 0.8), 14)  # collar
        p = sleeve0 + s * 0.05
        for kg in plates:
            plate_x(p, y, z, kg)
            p += s * 0.06


def dumbbell(x, y, z, kg_col, size=1.0, along_x=True):
    L = 0.3 * size
    r = 0.065 * size
    if along_x:
        gcyl_x(x - L / 2, x + L / 2, y, z, 0.018 * size, chrome(), 10)
        for s in (-1, 1):
            gcyl_x(x + s * L / 2 - 0.045 * size, x + s * L / 2 + 0.045 * size, y, z, r, M(kg_col, 0.5), 8)  # hex heads
            gcyl_x(x + s * (L / 2 + 0.046 * size) - 0.004, x + s * (L / 2 + 0.046 * size) + 0.004, y, z, r * 0.5,
                   M(BLACK, 0.4), 8)
    else:
        gcyl_y(y - L / 2, y + L / 2, x, z, 0.018 * size, chrome(), 10)
        for s in (-1, 1):
            gcyl_y(y + s * L / 2 - 0.045 * size, y + s * L / 2 + 0.045 * size, x, z, r, M(kg_col, 0.5), 8)
            gcyl_y(y + s * (L / 2 + 0.046 * size) - 0.004, y + s * (L / 2 + 0.046 * size) + 0.004, x, z, r * 0.5,
                   M(BLACK, 0.4), 8)


def kettlebell(x, y, r, col):
    gsph(x, y, r * 0.95, r, M(col, 0.45), (1, 1, 0.92))
    gcyl(x, y, r * 0.75, 0.0, r * 0.25, M(col, 0.45))
    tube([(x - r * 0.55, y, r * 1.6), (x - r * 0.5, y, r * 2.3), (x, y, r * 2.55), (x + r * 0.5, y, r * 2.3),
          (x + r * 0.55, y, r * 1.6)], r * 0.16, M(RUBBER, 0.4), ring=8)
    gcyl(x, y, r * 0.35, r * 1.85, r * 1.9, M(WHITE, 0.5), 12)                          # weight disc on top


# ---------------------------------------------------------------------------
# 1 cell
# ---------------------------------------------------------------------------

def kettlebells():
    """A set of kettlebells on a rubber tile, smallest to biggest."""
    floor_mat(-0.45, -0.45, 0.45, 0.45)
    for x, y, r, c in ((-0.2, -0.2, 0.15, RED), (0.2, -0.18, 0.13, BLUE), (-0.18, 0.22, 0.12, YELLOW),
                       (0.2, 0.22, 0.1, GREEN)):
        kettlebell(x, y, r, c)


def swiss_ball():
    """A big inflated exercise ball in a ring stand, with a skipping rope."""
    floor_mat(-0.45, -0.45, 0.45, 0.45, RUBBER_L)
    gtorus(0, 0, 0.04, 0.26, 0.035, M(RUBBER, 0.5))
    gsph(0, 0, 0.4, 0.38, M("#3fa0e0", 0.25), (1, 1, 0.98))
    for k in range(6):                                                                   # moulding seams
        a = k * math.pi / 6
        pts = [(math.cos(a) * 0.38 * math.sin(t * math.pi / 8), math.sin(a) * 0.38 * math.sin(t * math.pi / 8),
                0.4 + 0.38 * math.cos(t * math.pi / 8)) for t in range(0, 9)]
        tube(pts, 0.004, M("#2a80c0", 0.3), ring=4, cap=False)
    gsph(-0.12, -0.12, 0.72, 0.07, M("#9fd8ff", 0.05), (1.4, 1.0, 0.4))                 # highlight
    tube([(-0.4, 0.35, 0.02), (-0.2, 0.42, 0.02), (0.1, 0.38, 0.02), (0.35, 0.42, 0.02)], 0.008, M(RED, 0.4), ring=5)
    for x in (-0.4, 0.35):
        gcyl_x(x - 0.04, x + 0.04, 0.38 if x < 0 else 0.42, 0.03, 0.018, M(BLACK, 0.4), 8)


# ---------------------------------------------------------------------------
# I2
# ---------------------------------------------------------------------------

def spin_bike():
    """Indoor cycling bike: heavy flywheel at the front, saddle, bars and a console."""
    D = M(RUBBER, 0.4)
    R = M(RED, 0.35)
    for x in (-0.3, 1.25):                                                               # feet
        gbox(x - 0.06, -0.3, x + 0.06, 0.3, 0.0, 0.06, D, 0.02)
    tube([(-0.3, 0.0, 0.06), (0.2, 0.0, 0.3), (0.55, 0.0, 0.32), (1.25, 0.0, 0.06)], 0.045, R, ring=10)   # frame
    gcyl_y(-0.06, 0.06, 1.0, 0.3, 0.26, chrome(), 32)                                     # flywheel
    gcyl_y(-0.065, 0.065, 1.0, 0.3, 0.1, M(RED, 0.3), 20)
    gbox(0.75, -0.08, 1.25, 0.08, 0.3, 0.58, R, 0.03)                                    # wheel guard
    tube([(0.3, 0.0, 0.3), (0.2, 0.0, 0.62)], 0.03, R, ring=8)                            # seat post
    poly([(0.04, 0.0), (0.12, -0.1), (0.3, -0.06), (0.36, 0.0), (0.3, 0.06), (0.12, 0.1)], 0.62, 0.7, M(BLACK, 0.5))
    tube([(0.95, 0.0, 0.45), (0.92, 0.0, 0.7)], 0.03, R, ring=8)                           # bar stem
    tube([(0.95, -0.26, 0.72), (1.05, -0.22, 0.74), (1.1, 0.0, 0.74), (1.05, 0.22, 0.74), (0.95, 0.26, 0.72)],
         0.022, M(BLACK, 0.5), ring=8)
    gbox(1.08, -0.07, 1.2, 0.07, 0.72, 0.77, M(BLACK, 0.3))                               # console
    gbox(1.1, -0.05, 1.18, 0.05, 0.77, 0.775, M("#7ad0ff", 0.2, 0, 0.6))
    for s in (-1, 1):                                                                    # pedals and cranks
        gbox(0.52, s * 0.2 - 0.04, 0.68, s * 0.2 + 0.04, 0.2 + s * 0.08, 0.23 + s * 0.08, M(BLACK, 0.5))
    gcyl(1.2, -0.25, 0.04, 0.6, 0.72, M("#7ad0ff", 0.2))                                  # water bottle
    gcyl(1.2, -0.25, 0.02, 0.72, 0.75, M(WHITE, 0.3))


def punch_bag():
    """A heavy punch bag laid down with its chains and a pair of gloves."""
    floor_mat(-0.45, -0.42, 1.45, 0.42, RUBBER_L)
    gcyl_x(-0.25, 1.05, 0.0, 0.2, 0.19, M("#b8261e", 0.45), 28)
    gsph(-0.25, 0.0, 0.2, 0.19, M("#b8261e", 0.45), (0.25, 1, 1))
    gsph(1.05, 0.0, 0.2, 0.19, M("#b8261e", 0.45), (0.25, 1, 1))
    for x in (0.05, 0.75):
        gcyl_x(x - 0.02, x + 0.02, 0.0, 0.2, 0.195, M(BLACK, 0.5), 28)                   # straps
    gbox(0.25, -0.07, 0.55, 0.07, 0.38, 0.4, M(WHITE, 0.5))                              # logo patch
    for k in range(4):                                                                   # chains
        a = k * math.pi / 2 + 0.6
        tube([(1.1, 0.0, 0.2), (1.25, math.cos(a) * 0.12, 0.2 + math.sin(a) * 0.1), (1.38, 0.0, 0.2)], 0.008, chrome(),
             ring=5)
    gtorus(1.39, 0.0, 0.2, 0.04, 0.01, chrome(), 12)
    for x, y, c in ((0.2, 0.33, RED), (0.48, 0.33, RED)):                                # gloves
        gsph(x, y, 0.06, 0.09, M(c, 0.3), (1.2, 0.85, 0.6))
        gsph(x - 0.07, y - 0.03, 0.06, 0.04, M(c, 0.3))
        gbox(x + 0.05, y - 0.05, x + 0.12, y + 0.05, 0.02, 0.09, M(WHITE, 0.4))


# ---------------------------------------------------------------------------
# I3
# ---------------------------------------------------------------------------

def barbell():
    """An Olympic barbell loaded with red and blue bumper plates on a lifting platform."""
    gbox(-0.46, -0.46, 2.46, 0.46, 0.0, 0.04, M("#a87a4a", 0.7))                          # wooden platform
    for x0, x1 in ((-0.46, 0.4), (1.6, 2.46)):
        gbox(x0, -0.46, x1, 0.46, 0.04, 0.05, M(RUBBER, 0.9))                              # rubber wings
    for k in range(6):
        gbox(0.4, -0.46 + k * 0.155, 1.6, -0.455 + k * 0.155, 0.04, 0.042, M("#8a5a30", 0.8))
    barbell_x(-0.28, 2.28, 0.0, 0.27, plates=(25, 20, 10))
    gbox(0.8, -0.4, 1.2, -0.3, 0.05, 0.09, M(WHITE, 0.5))                                # chalk block
    gsph(1.35, 0.34, 0.06, 0.05, M(WHITE, 0.9))


def weight_bench():
    """Flat bench with a pair of dumbbells and a towel."""
    floor_mat(-0.46, -0.46, 2.46, 0.46, RUBBER_L)
    for x in (0.05, 1.95):
        gbox(x - 0.06, -0.26, x + 0.06, 0.26, 0.0, 0.05, M(BLACK, 0.4), 0.02)
        gbox(x - 0.04, -0.04, x + 0.04, 0.04, 0.05, 0.4, M(BLACK, 0.4))
    gbox(0.0, -0.04, 2.0, 0.04, 0.38, 0.42, M(STEEL, 0.3, 0.7))
    poly(rounded_rect(-0.1, -0.17, 2.1, 0.17, 0.07), 0.42, 0.52, M("#c0392b", 0.5))       # padded top
    gbox(0.25, -0.17, 1.0, 0.17, 0.52, 0.525, M("#a82f24", 0.5))                         # seam
    gbox(1.2, -0.12, 1.6, 0.12, 0.52, 0.55, M(WHITE, 0.85))                              # towel
    gbox(1.2, -0.12, 1.6, -0.09, 0.55, 0.552, M("#3a6ab0", 0.85))
    dumbbell(0.5, 0.33, 0.07, RED, 1.2)
    dumbbell(1.5, 0.33, 0.07, RED, 1.2)
    gcyl(2.3, -0.3, 0.045, 0.03, 0.25, M("#3fa0e0", 0.2))                                # shaker bottle
    gcyl(2.3, -0.3, 0.048, 0.25, 0.3, M(BLACK, 0.4))


# ---------------------------------------------------------------------------
# L3
# ---------------------------------------------------------------------------

def dumbbell_rack():
    """A corner rack of rubber hex dumbbells, light to heavy, colour-coded ends."""
    S = M(STEEL, 0.35, 0.6)
    for (x0, y0, x1, y1, along) in ((-0.42, -0.38, 1.42, 0.3, True), (-0.38, 0.3, 0.3, 1.42, False)):
        gbox(x0, y0, x1, y1, 0.28, 0.32, S)                                              # shelf
        for x, y in ((x0 + 0.03, y0 + 0.03), (x1 - 0.03, y0 + 0.03), (x0 + 0.03, y1 - 0.03), (x1 - 0.03, y1 - 0.03)):
            gbox(x - 0.03, y - 0.03, x + 0.03, y + 0.03, 0.0, 0.32, S)
    cols = [GREEN, YELLOW, BLUE, RED, BLACK]
    k = 0
    for i in range(5):                                                                    # top row, bells across
        x = -0.26 + i * 0.36
        for row, y in enumerate((-0.18, 0.12)):
            dumbbell(x, y, 0.4, cols[(i + row) % 5], 0.8 + 0.1 * (i % 3), along_x=False)
            k += 1
    for i in range(3):                                                                   # down the side
        y = 0.55 + i * 0.3
        for col_, x in enumerate((-0.2, 0.12)):
            dumbbell(x, y, 0.4, cols[(i + col_ + 2) % 5], 0.9 + 0.1 * i, along_x=True)
    gbox(1.15, -0.36, 1.4, -0.24, 0.32, 0.36, M(WHITE, 0.5))                              # kg label


# ---------------------------------------------------------------------------
# I4
# ---------------------------------------------------------------------------

def treadmill():
    """A treadmill: long running belt, side rails, handlebars and a lit console."""
    gbox(-0.42, -0.4, 3.0, 0.4, 0.0, 0.14, M(RUBBER_L, 0.4), 0.03)                        # deck
    gbox(-0.38, -0.3, 2.9, 0.3, 0.14, 0.17, M("#111214", 0.95))                           # belt
    for k in range(26):                                                                  # belt slats
        x = -0.3 + k * 0.123
        gbox(x, -0.29, x + 0.012, 0.29, 0.17, 0.172, M("#1d1e21", 0.9))
    for s in (-1, 1):
        gbox(-0.42, s * 0.35 - 0.05, 2.95, s * 0.35 + 0.05, 0.14, 0.19, M(STEEL, 0.4, 0.5))   # foot rails
        tube([(2.95, s * 0.34, 0.15), (3.1, s * 0.32, 0.5), (3.2, s * 0.3, 0.72)], 0.03, M(STEEL, 0.3, 0.7), ring=8)
        tube([(3.2, s * 0.3, 0.72), (2.75, s * 0.3, 0.72)], 0.026, M(BLACK, 0.5), ring=8)  # side handles
    gbox(3.05, -0.36, 3.42, 0.36, 0.6, 0.78, M(RUBBER_L, 0.3), 0.04)                       # console
    gbox(3.1, -0.26, 3.36, 0.1, 0.78, 0.785, M("#1a3a4a", 0.2, 0, 0.4))
    for k in range(6):                                                                   # pace graph bars
        gbox(3.13 + k * 0.035, -0.2, 3.155 + k * 0.035, -0.2 + 0.04 * (1 + k % 4), 0.785, 0.79, M("#3fc8ff", 0.2, 0, 1.0))
    gsph(3.25, 0.22, 0.79, 0.045, M(RED, 0.3), (1, 1, 0.4))                               # stop button
    gcyl(3.32, -0.3, 0.035, 0.75, 0.79, M("#3fa0e0", 0.2))
    gbox(-0.4, -0.12, -0.3, 0.12, 0.14, 0.2, M(RED, 0.4))                                # rear roller cap


def rowing_machine():
    """An air rower: fan cage at the front, monorail, sliding seat and footplates."""
    gbox(-0.3, -0.07, 3.0, 0.07, 0.18, 0.26, M(STEEL, 0.25, 0.8))                         # monorail
    for x in (-0.3, 2.95):
        gbox(x - 0.04, -0.28, x + 0.08, 0.28, 0.0, 0.06, M(BLACK, 0.5), 0.02)
    gbox(-0.32, -0.05, -0.24, 0.05, 0.06, 0.2, M(BLACK, 0.5))
    gcyl_y(-0.2, 0.2, 3.05, 0.32, 0.3, M(BLACK, 0.4), 32)                                 # fan cage
    for k in range(12):
        a = k * math.tau / 12
        gbox(3.04, -0.19, 3.06, 0.19, 0.32 + math.sin(a) * 0.26, 0.33 + math.sin(a) * 0.26, M(RUBBER_L, 0.5))
    gcyl_y(-0.21, 0.21, 3.05, 0.32, 0.08, chrome(), 16)
    poly(rounded_rect(0.6, -0.16, 0.95, 0.16, 0.06), 0.26, 0.34, M(BLACK, 0.5))          # seat
    for s in (-1, 1):                                                                    # footplates with straps
        o = gbox(2.25, s * 0.16 - 0.08, 2.55, s * 0.16 + 0.08, 0.2, 0.24, M(RUBBER_L, 0.5))
        spin(o, (0, math.radians(-35), 0))
        gbox(2.35, s * 0.16 - 0.085, 2.42, s * 0.16 + 0.085, 0.26, 0.28, M(RED, 0.4))
    tube([(2.75, 0.0, 0.45), (2.62, 0.0, 0.62)], 0.022, M(BLACK, 0.4), ring=6)            # monitor arm
    gbox(2.5, -0.12, 2.66, 0.12, 0.6, 0.72, M(BLACK, 0.3))
    gbox(2.52, -0.09, 2.64, 0.09, 0.72, 0.725, M("#9ad04a", 0.2, 0, 0.5))
    gcyl_y(-0.26, 0.26, 2.75, 0.36, 0.025, M(BLACK, 0.5), 10)                             # handle
    for s in (-1, 1):
        gcyl_y(s * 0.26 - 0.06 if s > 0 else -0.32, s * 0.32 if s > 0 else -0.26, 2.75, 0.36, 0.03, M(RUBBER, 0.6), 10)


# ---------------------------------------------------------------------------
# L4, T4, O4, S4
# ---------------------------------------------------------------------------

def squat_rack():
    """A power rack across the top row with a loaded bar racked, plate storage
    pegs, and a bench in the corner cell."""
    floor_mat(-0.46, -0.46, 2.46, 0.46, RUBBER)
    S = M("#1c1d21", 0.35, 0.5)
    for x in (0.2, 1.8):
        for y in (-0.34, 0.34):
            gbox(x - 0.05, y - 0.05, x + 0.05, y + 0.05, 0.03, 0.78, S)                  # uprights
        gbox(x - 0.05, -0.34, x + 0.05, 0.34, 0.74, 0.78, S)                             # top crossmember
        for k in range(9):                                                               # hole pattern
            gcyl_y(-0.4, -0.29, x, 0.12 + k * 0.07, 0.01, M("#d8dce0", 0.4), 6)
    for y in (-0.34, 0.34):
        gbox(0.2, y - 0.04, 1.8, y + 0.04, 0.74, 0.78, S)                                 # pull-up bar rails
    gcyl_x(0.2, 1.8, 0.0, 0.76, 0.02, chrome(), 10)
    for x in (0.2, 1.8):
        gbox(x - 0.07, -0.37, x + 0.07, -0.3, 0.5, 0.56, M(RED, 0.4))                     # J-hooks
    barbell_x(-0.36, 2.36, -0.33, 0.58, plates=(20, 15))
    for x in (0.0, 2.0):                                                                 # plate pegs at the back
        gcyl_x(x - 0.12, x + 0.12, 0.38, 0.22, 0.025, chrome(), 10)
        for k, kg in enumerate((25, 25, 10)):
            plate_x(x - 0.05 + k * 0.05 if x < 1 else x + 0.05 - k * 0.05, 0.38, 0.22, kg)
    # bench in the corner cell
    for y in (0.65, 1.35):
        gbox(-0.25, y - 0.05, 0.25, y + 0.05, 0.0, 0.05, M(BLACK, 0.4))
        gbox(-0.03, y - 0.03, 0.03, y + 0.03, 0.05, 0.38, M(BLACK, 0.4))
    poly(rounded_rect(-0.17, 0.55, 0.17, 1.42, 0.07), 0.38, 0.48, M("#c0392b", 0.5))


def cable_machine():
    """A cable crossover: two pulley towers with weight stacks, a cross bar
    overhead and an adjustable bench in the stem cell."""
    floor_mat(-0.46, -0.46, 2.46, 0.46, RUBBER_L)
    S = M("#1c1d21", 0.35, 0.5)
    for x in (0.0, 2.0):
        gbox(x - 0.3, -0.35, x + 0.3, 0.35, 0.03, 0.08, S)                               # tower feet
        for s in (-1, 1):
            gbox(x + s * 0.2 - 0.04, -0.04, x + s * 0.2 + 0.04, 0.04, 0.08, 0.78, S)     # guide posts
        for k in range(12):                                                              # weight stack
            gbox(x - 0.15, -0.12, x + 0.15, 0.12, 0.1 + k * 0.035, 0.13 + k * 0.035, M("#2e3135" if k % 2 else "#3a3d42", 0.4, 0.4))
        gbox(x - 0.16, -0.13, x + 0.16, 0.13, 0.52, 0.56, M(RED, 0.35))                   # top plate
        gcyl_y(-0.3, -0.24, x, 0.7, 0.07, chrome(), 16)                                   # pulley
        tube([(x, -0.3, 0.7), (x + (0.35 if x < 1 else -0.35), -0.42, 0.45)], 0.008, M(BLACK, 0.4), ring=4)  # cable
        gcyl_x(x + (0.28 if x < 1 else -0.42), x + (0.42 if x < 1 else -0.28), -0.42, 0.45, 0.025, M(BLACK, 0.5), 8)
        gbox(x - 0.08, 0.2, x + 0.08, 0.33, 0.6, 0.64, M(WHITE, 0.5))                     # stack pin label
    gbox(0.0, -0.05, 2.0, 0.05, 0.74, 0.78, S)                                            # crossbar
    for k in range(5):
        gcyl_y(-0.06, 0.06, 0.6 + k * 0.2, 0.76, 0.028, chrome(), 10)                       # chin-up grips
    # adjustable bench in the stem cell, back raised
    gbox(0.75, 0.62, 1.25, 0.72, 0.0, 0.05, M(BLACK, 0.4))
    gbox(0.75, 1.32, 1.25, 1.42, 0.0, 0.05, M(BLACK, 0.4))
    gbox(0.97, 0.62, 1.03, 1.42, 0.05, 0.3, M(STEEL, 0.3, 0.6))
    poly(rounded_rect(0.84, 0.95, 1.16, 1.38, 0.06), 0.3, 0.4, M("#2a6ac0", 0.5))          # seat
    o = poly(rounded_rect(0.84, 0.55, 1.16, 0.94, 0.06), 0.3, 0.4, M("#2a6ac0", 0.5))       # back pad
    spin(o, (math.radians(30), 0, 0), (1.0, -0.95, 0.35))


def boxing_ring():
    """A training boxing ring: canvas, red and blue corner posts, three ropes."""
    gbox(-0.46, -0.46, 1.46, 1.46, 0.0, 0.22, M("#3a3d44", 0.7))                           # platform skirt
    gbox(-0.44, -0.44, 1.44, 1.44, 0.22, 0.26, M("#e8e2d2", 0.85))                         # canvas
    gbox(0.15, 0.15, 0.85, 0.85, 0.26, 0.262, M("#d8d0be", 0.85))
    poly([(0.5 + 0.18 * math.cos(a * math.tau / 32), 0.5 + 0.18 * math.sin(a * math.tau / 32)) for a in range(32)],
         0.262, 0.265, M(BLUE, 0.6))                                                     # centre logo
    posts = [(-0.38, -0.38, RED), (1.38, -0.38, WHITE), (1.38, 1.38, BLUE), (-0.38, 1.38, WHITE)]
    for x, y, c in posts:
        gcyl(x, y, 0.045, 0.26, 0.78, M(c if c != WHITE else "#c8ccd2", 0.4, 0.3 if c == WHITE else 0.0), 14)
        gcyl(x, y, 0.1, 0.6, 0.78, M(c, 0.5), 14)                                       # corner pad
    for k, z in enumerate((0.42, 0.55, 0.68)):
        col = M((RED, WHITE, BLUE)[k], 0.35)
        for i in range(4):
            a = posts[i]
            b = posts[(i + 1) % 4]
            tube([(a[0], a[1], z), (b[0], b[1], z)], 0.024, col, ring=8)
    for x, y, c in ((0.15, 1.15, RED), (0.85, -0.15, BLUE)):                              # gloves on the canvas
        gsph(x, y, 0.3, 0.07, M(c, 0.3), (1.2, 0.85, 0.6))
        gsph(x + 0.1, y, 0.3, 0.07, M(c, 0.3), (1.2, 0.85, 0.6))
    gbox(1.2, 0.3, 1.42, 0.7, 0.26, 0.3, M(WHITE, 0.8))                                    # towel over the apron


def gym_mats():
    """Interlocking foam floor tiles, staggered, with a skipping rope,
    a foam roller and a pair of dumbbells on top."""
    tiles = [(1, 0), (2, 0), (0, 1), (1, 1)]
    for k, (cx, cy) in enumerate(tiles):
        col = ("#1f2124", "#2a6ac0")[(cx + cy) % 2]
        pts = []
        for side in range(4):
            for t in range(6):
                u = -0.46 + 0.92 * t / 6
                bump = 0.05 if t in (2, 3) and side % 2 == 0 else (-0.05 if t in (2, 3) else 0.0)
                if side == 0:
                    pts.append((cx + u, cy - 0.46 - bump))
                elif side == 1:
                    pts.append((cx + 0.46 + bump, cy + u))
                elif side == 2:
                    pts.append((cx - u, cy + 0.46 + bump))
                else:
                    pts.append((cx - 0.46 - bump, cy - u))
        poly(pts, 0.0, 0.05, M(col, 0.85))
        for j in range(3):                                                               # texture ridges
            gbox(cx - 0.35, cy - 0.3 + j * 0.3, cx + 0.35, cy - 0.29 + j * 0.3, 0.05, 0.053, M(col, 0.6))
    gcyl_x(1.65, 2.35, 0.0, 0.13, 0.08, M("#3fa0e0", 0.6), 20)                            # foam roller
    for k in range(7):
        gcyl_x(1.7 + k * 0.095, 1.73 + k * 0.095, 0.0, 0.13, 0.085, M("#2a80c0", 0.6), 20)
    tube([(0.65, -0.1, 0.06), (0.9, -0.3, 0.06), (1.25, -0.15, 0.06), (1.1, 0.2, 0.06), (0.8, 0.25, 0.06)],
         0.008, M(RED, 0.4), ring=5)                                                     # skipping rope
    for x, y in ((0.62, -0.1), (0.78, 0.26)):
        gcyl_x(x - 0.06, x + 0.06, y, 0.07, 0.02, M(BLACK, 0.4), 8)
    dumbbell(0.0, 0.9, 0.12, YELLOW, 1.1)
    dumbbell(0.0, 1.15, 0.12, YELLOW, 1.1)
    gbox(1.1, 0.75, 1.4, 1.35, 0.05, 0.065, M("#8a5ac8", 0.85))                           # rolled-out yoga strip


OBJECTS = [kettlebells, swiss_ball, spin_bike, punch_bag, barbell, weight_bench, dumbbell_rack, treadmill,
           rowing_machine, squat_rack, cable_machine, boxing_ring, gym_mats]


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
