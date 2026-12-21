"""Cargo that reads at a glance from straight above, replacing objects whose
top-down silhouette was hard to recognise (sausages, eel, python tank...).

    python tools/blender/build_cargo_clear.py            # everything
    python tools/blender/build_cargo_clear.py -- zebra   # just some

Same conventions as build_cargo.py: grid cell (x, y) is centred on (x, y) in
grid space (y down the screen), floor at z = 0, everything under 0.8 high.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from build_cargo import (  # noqa: E402
    BLACK, WHITE, WOOD, WOOD_D, WOOD_L, M, ba, chrome, gbox, gcyl, gcyl_x, gcyl_y, gprism, gsph,
    gtorus, rot_z, spin, ellipse, rounded_rect, _mats, OUT,
)
from build_cargo_extra import tube, cone_to  # noqa: E402
from build_food import rnd, wood_crate, price_tag  # noqa: E402

RED = "#d9473f"
YELLOW = "#f2d43b"


def poly(points, z0, z1, mat):
    """Prism from grid-space points in either winding (keeps the top face up)."""
    area = sum(points[i][0] * points[(i + 1) % len(points)][1] - points[(i + 1) % len(points)][0] * points[i][1]
               for i in range(len(points)))
    if area > 0:            # clockwise on screen once y is flipped: reverse
        points = list(reversed(points))
    return gprism(points, z0, z1, mat)


# ---------------------------------------------------------------------------
# Food market
# ---------------------------------------------------------------------------

def banana(x, y, z, ang, L=0.2, col="#f2d43b"):
    c, s = math.cos(ang), math.sin(ang)
    n_x, n_y = -s, c
    pts = []
    for k in range(6):
        t = k / 5
        bend = math.sin(t * math.pi) * 0.035
        pts.append((x + c * L * t + n_x * bend, y + s * L * t + n_y * bend, z + 0.02 + math.sin(t * math.pi) * 0.012))
    tube(pts, [0.01, 0.026, 0.032, 0.03, 0.024, 0.008], M(col, 0.45), ring=8, sz=0.8)
    gsph(*pts[-1], 0.008, M("#3a2a1a"))
    return pts[0]


def banana_hand(x, y, z, ang, n=5, seed=0):
    """A hand of bananas fanned from a green crown."""
    for k in range(n):
        a = ang + (k - (n - 1) / 2) * 0.16
        col = ("#f2d43b", "#efcf33", "#f5da4a")[(k + seed) % 3]
        banana(x, y, z + (k % 2) * 0.012, a, 0.27 + 0.03 * rnd(k, seed), col)
    gcyl(x, y, 0.02, z + 0.02, z + 0.06, M("#7a8a3a", 0.6), 8)
    if seed % 3 == 0:
        o = gbox(x + 0.06, y - 0.015, x + 0.1, y + 0.015, z + 0.07, z + 0.075, M("#2a6ac0", 0.4))  # sticker
        rot_z(o, -math.degrees(ang))


def banana_boxes():
    """Two open banana boxes, staggered, packed with hands of bright bananas."""
    for (x0, y0, x1, y1) in ((0.56, -0.44, 2.44, 0.44), (-0.44, 0.56, 1.44, 1.44)):
        gbox(x0, y0, x1, y1, 0.0, 0.06, M("#c8a070", 0.85))
        for (a, b, c, d) in ((x0, y0, x1, y0 + 0.04), (x0, y1 - 0.04, x1, y1), (x0, y0, x0 + 0.04, y1), (x1 - 0.04, y0, x1, y1)):
            gbox(a, b, c, d, 0.0, 0.3, M("#d4ae7a", 0.85))
        for x in (x0 + 0.02, x1 - 0.02):                                                # printed blue band
            gbox(x - 0.025, y0 + 0.1, x + 0.025, y1 - 0.1, 0.12, 0.2, M("#2a6ac0", 0.5))
        gbox(x0 + 0.04, y0 + 0.04, x1 - 0.04, y1 - 0.04, 0.06, 0.09, M("#5aa0d8", 0.6))  # blue liner
        k = 0
        for row in range(2):
            for col in range(4):
                cx = x0 + 0.2 + col * (x1 - x0 - 0.62) / 3
                cy = y0 + 0.26 + row * 0.38
                banana_hand(cx, cy, 0.09 + 0.03 * ((row + col) % 2), (0.2 if row == 0 else -0.2) + (col % 2) * 0.15,
                            n=5, seed=k)
                k += 1
    price_tag(2.25, 0.32, 0.3)


def doughnut(x, y, z, icing, sprinkles=True, seed=0):
    gtorus(x, y, z + 0.035, 0.1, 0.05, M("#d39a5a", 0.6), 24)                         # dough
    gtorus(x, y, z + 0.058, 0.1, 0.042, M(icing, 0.25), 24)                              # icing
    if sprinkles:
        cols = ("#ff5a7a", "#ffd23a", "#3ac0e8", "#7ad04a", WHITE)
        for k in range(14):
            a = k * 2.39996 + seed
            r = 0.07 + 0.06 * rnd(k, seed)
            o = gbox(x + math.cos(a) * r - 0.012, y + math.sin(a) * r - 0.004, x + math.cos(a) * r + 0.012,
                     y + math.sin(a) * r + 0.004, z + 0.095, z + 0.1, M(cols[k % 5], 0.4))
            rot_z(o, rnd(k, seed + 3) * 180)


def doughnuts():
    """Two staggered bakery trays of iced doughnuts with sprinkles."""
    icings = ("#f29ab8", "#5a3424", WHITE, "#f2d43b", "#f29ab8", "#8ad0f0")
    k = 0
    for (x0, y0, x1, y1) in ((0.56, -0.44, 2.44, 0.44), (-0.44, 0.56, 1.44, 1.44)):
        gbox(x0, y0, x1, y1, 0.0, 0.04, M("#e8e2d6", 0.5))                              # tray
        for (a, b, c, d) in ((x0, y0, x1, y0 + 0.03), (x0, y1 - 0.03, x1, y1), (x0, y0, x0 + 0.03, y1), (x1 - 0.03, y0, x1, y1)):
            gbox(a, b, c, d, 0.0, 0.08, M("#d8d0c2", 0.5))
        gbox(x0 + 0.03, y0 + 0.03, x1 - 0.03, y1 - 0.03, 0.04, 0.045, M("#f4f0e6", 0.9))  # baking paper
        for row in range(2):
            for col in range(5):
                cx = x0 + 0.2 + col * (x1 - x0 - 0.4) / 4
                cy = y0 + 0.23 + row * 0.42
                ic = icings[k % len(icings)]
                doughnut(cx, cy, 0.045, ic, sprinkles=ic != "#5a3424" or k % 2 == 0, seed=k)
                if ic == "#5a3424":                                                      # white drizzle
                    for j in range(3):
                        tube([(cx - 0.11, cy - 0.06 + j * 0.06, 0.1), (cx, cy - 0.04 + j * 0.06, 0.11),
                              (cx + 0.11, cy - 0.07 + j * 0.06, 0.1)], 0.006, M(WHITE, 0.3), ring=5)
                k += 1
    price_tag(-0.3, 1.3, 0.04)


# ---------------------------------------------------------------------------
# Exotic animals
# ---------------------------------------------------------------------------

def _striped_tube(pts, radii, sz, stripes, black="#1c1d21", white="#f4f1e8", ring=16):
    """A tube cut into alternating white and black bands."""
    n = len(pts)
    for s in range(stripes):
        a = int(s * (n - 1) / stripes)
        b = int((s + 1) * (n - 1) / stripes)
        if b <= a:
            continue
        tube(pts[a:b + 1], radii[a:b + 1], M(black if s % 2 else white, 0.55), ring=ring, sz=sz, cap=(s in (0, stripes - 1)))


def zebra():
    """A zebra lying down in a straw-lined crate, legs folded, head up front."""
    gbox(-0.46, -0.46, 3.46, 0.46, 0.0, 0.05, M(WOOD_D, 0.8))
    for y0, y1 in ((-0.46, -0.4), (0.4, 0.46)):
        for k in range(3):
            gbox(-0.46, y0, 3.46, y1, 0.08 + k * 0.1, 0.15 + k * 0.1, M(WOOD_L, 0.8), 0.005)
    for x0, x1 in ((-0.46, -0.4), (3.4, 3.46)):
        gbox(x0, -0.46, x1, 0.46, 0.0, 0.36, M(WOOD, 0.8))
    for k in range(70):                                                                  # straw
        x = -0.35 + 3.7 * rnd(k, 1)
        y = -0.34 + 0.68 * rnd(k, 2)
        o = gbox(x - 0.07, y - 0.006, x + 0.07, y + 0.006, 0.05, 0.062, M(("#e8c860", "#d4b04a")[k % 2], 0.8))
        rot_z(o, rnd(k, 3) * 180)
    # body: a long ellipsoid sliced into stripes
    n = 29
    body, br = [], []
    for i in range(n):
        t = i / (n - 1)
        body.append((0.25 + t * 2.0, 0.02 * math.sin(t * 3), 0.24))
        br.append(0.05 + 0.33 * math.sin(math.pi * min(1.0, t * 1.05)) ** 0.6)
    _striped_tube(body, br, 0.78, 15)
    # rump stripes run the other way: a white haunch with black chevrons
    for s in (-1, 1):
        for k in range(3):
            tube([(0.5 + k * 0.1, s * 0.08, 0.43), (0.42 + k * 0.1, s * 0.22, 0.37), (0.36 + k * 0.1, s * 0.28, 0.24)],
                 0.022, M(BLACK, 0.55), ring=6)
    gsph(0.38, 0.0, 0.42, 0.04, M("#f4f1e8", 0.55))
    # neck up and forward, striped, with a bristly black-and-white mane
    neck = [(2.1, 0.0, 0.3), (2.4, 0.0, 0.4), (2.65, 0.0, 0.47), (2.85, 0.0, 0.5)]
    _striped_tube(neck, [0.18, 0.15, 0.12, 0.1], 0.9, 6)
    for k in range(12):
        t = k / 11
        x = 2.15 + t * 0.7
        z = 0.42 + t * 0.15
        gbox(x - 0.02, -0.025, x + 0.02, 0.025, z, z + 0.08, M(BLACK if k % 2 else "#f4f1e8", 0.7))
    # head: long, with a dark muzzle, ears and eyes
    head = [(2.85, 0.0, 0.5), (3.0, 0.0, 0.47), (3.15, 0.0, 0.42), (3.3, 0.0, 0.38)]
    _striped_tube(head, [0.1, 0.095, 0.08, 0.07], 0.9, 5)
    gsph(3.31, 0.0, 0.37, 0.075, M("#2a2622", 0.5), (1.1, 1.0, 0.85))                  # muzzle
    for s in (-1, 1):
        gsph(3.37, s * 0.03, 0.4, 0.012, M(BLACK, 0.3))                                 # nostrils
        gsph(3.0, s * 0.075, 0.53, 0.02, M(BLACK, 0.1))                                  # eyes
        cone_to((2.9, s * 0.05, 0.56), (2.84, s * 0.12, 0.7), 0.035, M("#f4f1e8", 0.6))  # ears
        cone_to((2.86, s * 0.1, 0.66), (2.84, s * 0.12, 0.71), 0.018, M(BLACK, 0.6))
    # folded legs, striped, hooves tucked
    for (x, s) in ((0.55, 1), (0.85, -1), (1.85, 1), (2.05, -1)):
        leg = [(x, s * 0.25, 0.1), (x + 0.15, s * 0.34, 0.07), (x + 0.32, s * 0.36, 0.06), (x + 0.45, s * 0.3, 0.06)]
        _striped_tube(leg, [0.06, 0.05, 0.045, 0.04], 0.9, 4, ring=8)
        gsph(x + 0.48, s * 0.29, 0.06, 0.045, M(BLACK, 0.4))
    # tail with a black tuft
    tube([(0.25, 0.0, 0.26), (0.08, 0.05, 0.16), (-0.08, 0.12, 0.08)], 0.018, M("#f4f1e8", 0.6), ring=6)
    gsph(-0.13, 0.15, 0.07, 0.05, M(BLACK, 0.7), (1.5, 0.9, 0.6))
    gbox(-0.3, -0.3, 0.0, -0.18, 0.06, 0.07, M(WHITE, 0.6))                              # crate label


# ---------------------------------------------------------------------------
# House move
# ---------------------------------------------------------------------------

def home_office():
    """A desk across the top row with a monitor and lamp; a swivel chair tucked in below."""
    gbox(-0.45, -0.42, 2.45, 0.38, 0.52, 0.57, M("#c9a26b", 0.5), 0.01)               # desk top
    for x, y in ((-0.38, -0.36), (2.38, -0.36), (-0.38, 0.32), (2.38, 0.32)):
        gbox(x - 0.03, y - 0.03, x + 0.03, y + 0.03, 0.0, 0.52, M("#2a2c30", 0.4, 0.4))
    gbox(1.6, -0.38, 2.38, 0.34, 0.12, 0.52, M("#e8e2d6", 0.6))                         # drawer pedestal
    for k in range(3):
        gbox(1.64, 0.34, 2.34, 0.35, 0.16 + k * 0.12, 0.25 + k * 0.12, M("#d8d0c2", 0.5))
    # monitor: wide black panel facing the chair
    gbox(0.45, -0.3, 1.55, -0.24, 0.6, 0.78, M(GL := "#16171a", 0.3))
    gbox(0.5, -0.24, 1.5, -0.235, 0.62, 0.76, M("#2a5a8a", 0.2, 0, 0.6))
    gbox(0.92, -0.36, 1.08, -0.2, 0.57, 0.59, M(GL, 0.3))
    gbox(0.55, -0.05, 1.45, 0.12, 0.57, 0.59, M("#2a2c30", 0.4))                         # keyboard
    for r in range(3):
        for c in range(12):
            gbox(0.58 + c * 0.072, -0.03 + r * 0.05, 0.63 + c * 0.072, 0.0 + r * 0.05, 0.59, 0.6, M("#d8dce0", 0.4))
    gsph(1.62, 0.05, 0.59, 0.035, M("#2a2c30", 0.3), (0.8, 1.2, 0.5))                   # mouse
    gbox(1.52, -0.04, 1.75, 0.16, 0.57, 0.575, M("#3a6ab0", 0.6))                         # mouse mat
    gcyl(-0.15, 0.1, 0.045, 0.57, 0.67, M(WHITE, 0.3))                                   # mug of tea
    gcyl(-0.15, 0.1, 0.038, 0.66, 0.665, M("#8a5a3a", 0.2))
    for k in range(3):                                                                   # papers
        o = gbox(1.9, -0.25, 2.2, 0.15, 0.57 + k * 0.004, 0.574 + k * 0.004, M(WHITE, 0.8))
        rot_z(o, k * 8)
    gcyl(-0.25, -0.25, 0.07, 0.57, 0.59, M("#2a2c30", 0.3))                              # desk lamp
    tube([(-0.25, -0.25, 0.59), (-0.2, -0.2, 0.72), (-0.05, -0.12, 0.74)], 0.012, M("#2a2c30", 0.3), ring=6)
    gsph(-0.02, -0.1, 0.72, 0.06, M("#f2b33d", 0.4), (1.2, 1.0, 0.6))
    # chair in the stem cell, seat towards the desk
    cx, cy = 1.0, 1.0
    for k in range(5):
        a = k * math.tau / 5 + 0.3
        tube([(cx, cy, 0.1), (cx + math.cos(a) * 0.32, cy + math.sin(a) * 0.32, 0.06)], 0.025, M("#2a2c30", 0.3), ring=6)
        gsph(cx + math.cos(a) * 0.32, cy + math.sin(a) * 0.32, 0.035, 0.035, M(BLACK, 0.4))
    gcyl(cx, cy, 0.03, 0.08, 0.36, chrome())
    poly(rounded_rect(cx - 0.32, cy - 0.36, cx + 0.32, cy + 0.22, 0.12), 0.36, 0.44, M("#2a2c30", 0.5))
    poly(rounded_rect(cx - 0.29, cy - 0.33, cx + 0.29, cy + 0.19, 0.1), 0.44, 0.47, M("#3a6ab0", 0.6))
    for s in (-1, 1):                                                                    # armrests
        gbox(cx + s * 0.37 - 0.04, cy - 0.2, cx + s * 0.37 + 0.04, cy + 0.16, 0.55, 0.58, M(BLACK, 0.5))
        gbox(cx + s * 0.37 - 0.015, cy - 0.02, cx + s * 0.37 + 0.015, cy + 0.02, 0.44, 0.55, M("#2a2c30", 0.4))
    gbox(cx - 0.34, cy + 0.24, cx + 0.34, cy + 0.42, 0.45, 0.78, M("#2a2c30", 0.5), 0.04)  # backrest
    gbox(cx - 0.3, cy + 0.22, cx + 0.3, cy + 0.25, 0.5, 0.74, M("#3a6ab0", 0.6))


# ---------------------------------------------------------------------------
# Garden & leisure
# ---------------------------------------------------------------------------

def bbq():
    """A gas barbecue, lid up: burgers, sausages and corn on the grate, side
    shelves with sauces and a gas bottle in the stem cell."""
    D = M("#2a2c30", 0.35, 0.5)
    gbox(-0.42, -0.4, 2.42, 0.36, 0.38, 0.42, M("#3a3d44", 0.4, 0.5))                   # frame top
    for x, y in ((-0.38, -0.36), (2.38, -0.36), (-0.38, 0.32), (2.38, 0.32)):
        gbox(x - 0.03, y - 0.03, x + 0.03, y + 0.03, 0.0, 0.38, D)
    gbox(0.38, -0.38, 1.62, 0.34, 0.25, 0.5, M("#1c1d21", 0.3, 0.6), 0.03)               # firebox
    gbox(0.38, -0.46, 1.62, -0.36, 0.5, 0.78, M("#1c1d21", 0.3, 0.6), 0.03)               # lid raised at the back
    gbox(0.7, -0.47, 1.3, -0.44, 0.7, 0.72, chrome())                                    # thermometer
    gcyl(1.0, -0.47, 0.04, 0.62, 0.66, M(WHITE, 0.3))
    gbox(0.42, -0.32, 1.58, 0.3, 0.5, 0.505, M("#3a2a20", 0.9))                          # coals glow
    for k in range(12):                                                                  # grate bars
        x = 0.45 + k * 0.1
        gbox(x - 0.008, -0.31, x + 0.008, 0.29, 0.52, 0.53, M("#9aa3ab", 0.3, 0.8))
    for x, y in ((0.62, -0.12), (0.95, -0.15), (1.3, -0.1)):                            # burgers with grill marks
        gcyl(x, y, 0.1, 0.53, 0.56, M("#6a3a22", 0.7), 20)
        for j in range(3):
            gbox(x - 0.08, y - 0.04 + j * 0.04, x + 0.08, y - 0.03 + j * 0.04, 0.56, 0.562, M("#2a1a10", 0.8))
        if x > 1.0:
            gbox(x - 0.08, y - 0.08, x + 0.08, y + 0.08, 0.56, 0.565, M("#f2b33d", 0.4))  # cheese slice
    for k in range(4):                                                                   # sausages
        y = 0.12 + (k % 2) * 0.1
        x = 0.55 + k * 0.22
        tube([(x, y, 0.56), (x + 0.16, y + 0.01, 0.56)], 0.032, M("#a85a30", 0.3), ring=10)
    tube([(1.32, 0.18, 0.57), (1.55, 0.18, 0.57)], 0.05, M("#f2c84a", 0.5), ring=10)     # corn cob
    for j in range(5):
        gbox(1.34 + j * 0.045, 0.14, 1.36 + j * 0.045, 0.22, 0.6, 0.605, M("#8a5a20", 0.6))
    # side shelves: sauces and tongs; a plate of buns
    gbox(-0.4, -0.3, 0.32, 0.3, 0.42, 0.45, M(WOOD_L, 0.6))
    gbox(1.68, -0.3, 2.4, 0.3, 0.42, 0.45, M(WOOD_L, 0.6))
    gcyl(-0.15, -0.1, 0.045, 0.45, 0.65, M(RED, 0.3))                                    # ketchup
    gcyl(-0.15, -0.1, 0.02, 0.65, 0.7, M(WHITE, 0.3))
    gcyl(0.05, -0.1, 0.045, 0.45, 0.65, M(YELLOW, 0.3))                                  # mustard
    gcyl(0.05, -0.1, 0.02, 0.65, 0.7, M(RED, 0.3))
    gcyl(2.05, 0.0, 0.2, 0.45, 0.47, M(WHITE, 0.3), 24)                                  # plate of buns
    for x, y in ((1.95, -0.06), (2.12, -0.06), (2.03, 0.1)):
        gsph(x, y, 0.5, 0.075, M("#d8a060", 0.5), (1, 1, 0.6))
    tube([(-0.3, 0.18, 0.46), (0.25, 0.22, 0.47)], 0.01, chrome(), ring=6)                # tongs
    tube([(-0.3, 0.2, 0.46), (0.25, 0.26, 0.47)], 0.01, chrome(), ring=6)
    # gas bottle and hose in the stem cell
    gcyl(1.0, 1.0, 0.24, 0.0, 0.5, M("#2a6ac0", 0.35, 0.2), 24)
    gsph(1.0, 1.0, 0.5, 0.24, M("#2a6ac0", 0.35, 0.2), (1, 1, 0.4))
    gtorus(1.0, 1.0, 0.62, 0.12, 0.02, M("#2a6ac0", 0.35, 0.2), 20)
    gcyl(1.0, 1.0, 0.04, 0.55, 0.64, chrome())
    tube([(1.0, 1.0, 0.64), (1.1, 0.7, 0.4), (1.05, 0.38, 0.4)], 0.015, M(BLACK, 0.5), ring=6)
    gbox(0.82, 0.86, 1.18, 0.96, 0.25, 0.34, M(WHITE, 0.5))                              # PROPANE label band


def paddling_pool():
    """An inflatable paddling pool: striped rings, water, a duck and a beach ball."""
    for k, col in enumerate(("#3a8ad8", WHITE, "#3a8ad8")):
        gtorus(0, 0, 0.07 + k * 0.1, 0.38, 0.075, M(col, 0.2), 36)
    gcyl(0, 0, 0.4, 0.0, 0.03, M("#3a8ad8", 0.3), 36)
    gcyl(0, 0, 0.36, 0.03, 0.2, M("#6ad0f0", 0.05, 0.1), 36)                             # water
    for k in range(5):                                                                   # ripples
        gtorus(0.02 * k, -0.02 * k, 0.205, 0.06 + k * 0.05, 0.004, M("#bfeefa", 0.1), 24)
    # rubber duck
    gsph(-0.12, 0.08, 0.25, 0.075, M(YELLOW, 0.3), (1.25, 1.0, 0.8))
    gsph(-0.06, 0.06, 0.32, 0.05, M(YELLOW, 0.3))
    gsph(-0.01, 0.05, 0.32, 0.025, M("#f28a1a", 0.3), (1.3, 0.8, 0.5))
    for s in (-1, 1):
        gsph(-0.06, 0.06 + s * 0.035, 0.345, 0.01, M(BLACK, 0.1))
    # beach ball: six coloured gores
    cols = (RED, WHITE, "#2a6ac0", YELLOW, "#3aa84a", WHITE)
    for k in range(6):
        a0 = k * math.tau / 6
        pts = [(0.14, -0.12)] + [(0.14 + math.cos(a0 + j * math.tau / 30) * 0.11, -0.12 + math.sin(a0 + j * math.tau / 30) * 0.11)
                                 for j in range(6)]
        poly(pts, 0.2, 0.36 - 0.02 * (k % 2), M(cols[k], 0.3))
    gcyl(0.14, -0.12, 0.02, 0.36, 0.37, M(WHITE, 0.3))
    gcyl(0.34, 0.24, 0.025, 0.3, 0.35, M(WHITE, 0.4))                                    # valve


# ---------------------------------------------------------------------------
# Band on tour
# ---------------------------------------------------------------------------

def tshirt(x, y, z, col, print_col, ang=0.0, s=1.0):
    pts = [(-0.11, -0.14), (-0.05, -0.15), (0.0, -0.12), (0.05, -0.15), (0.11, -0.14), (0.17, -0.06), (0.11, -0.02),
           (0.1, 0.15), (-0.1, 0.15), (-0.11, -0.02), (-0.17, -0.06)]
    c, sn = math.cos(ang), math.sin(ang)
    P = [(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in pts]
    poly(P, z, z + 0.025, M(col, 0.8))
    o = gbox(x - 0.05 * s, y - 0.06 * s, x + 0.05 * s, y + 0.05 * s, z + 0.025, z + 0.03, M(print_col, 0.6))
    rot_z(o, -math.degrees(ang))


def merch_table():
    """A band's merch stall: shirts laid out, records and a cash tin; a box of stock below."""
    gbox(-0.45, -0.4, 2.45, 0.38, 0.5, 0.54, M("#e8e2d6", 0.7))                         # trestle top
    gbox(-0.45, 0.34, 2.45, 0.38, 0.32, 0.54, M("#1c1d21", 0.7))                         # black cloth front
    for x in (-0.35, 2.35):
        for y in (-0.34, 0.3):
            gbox(x - 0.02, y - 0.02, x + 0.02, y + 0.02, 0.0, 0.5, M("#5a5e66", 0.4, 0.6))
    shirts = (("#1c1d21", "#f2b33d"), (RED, WHITE), ("#f1efe8", "#1c1d21"), ("#2a6ac0", WHITE), ("#1c1d21", "#e84a8a"),
              ("#3aa84a", "#f1efe8"))
    for k, (col, pc) in enumerate(shirts):
        x = -0.22 + (k % 3) * 0.42 if k < 3 else 1.42 + (k - 3) * 0.33
        y = -0.15 if k < 3 else -0.15 + 0.0
        if k >= 3:
            x = 1.4 + (k - 3) * 0.36
        tshirt(x, y, 0.54, col, pc, 0.0, 1.35)
    for k in range(4):                                                                   # vinyl records fanned
        x = 0.2 + k * 0.22
        gbox(x - 0.15, 0.04, x + 0.15, 0.34, 0.54 + k * 0.01, 0.55 + k * 0.01, M(("#d9473f", "#f2b33d", "#2a6ac0", WHITE)[k], 0.5))
        gcyl(x, 0.19, 0.1, 0.55 + k * 0.01, 0.552 + k * 0.01, M(BLACK, 0.2), 24)
    gbox(1.4, 0.06, 1.68, 0.3, 0.54, 0.62, M("#3a6a4a", 0.4, 0.5))                       # cash tin
    gbox(1.75, 0.05, 2.35, 0.32, 0.54, 0.56, M("#f1efe8", 0.7))                          # price list
    for k in range(4):
        gbox(1.8, 0.09 + k * 0.055, 2.3 - (k % 2) * 0.1, 0.11 + k * 0.055, 0.56, 0.565, M(BLACK, 0.7))
    # stem cell: an open box of folded shirts
    gbox(0.58, 0.6, 1.42, 1.42, 0.0, 0.04, M("#a8865a", 0.8))
    for (a, b, c, d) in ((0.58, 0.6, 1.42, 0.64), (0.58, 1.38, 1.42, 1.42), (0.58, 0.6, 0.62, 1.42), (1.38, 0.6, 1.42, 1.42)):
        gbox(a, b, c, d, 0.0, 0.38, M("#c8a070", 0.8))
    for k in range(4):
        x, y = 0.8 + (k % 2) * 0.4, 0.82 + (k // 2) * 0.38
        for j in range(3):
            gbox(x - 0.17, y - 0.15, x + 0.17, y + 0.15, 0.1 + j * 0.06, 0.15 + j * 0.06,
                 M(shirts[(k + j) % 6][0], 0.8), 0.01)
        gbox(x - 0.06, y - 0.06, x + 0.06, y + 0.06, 0.27, 0.275, M(shirts[k % 6][1], 0.6))


# ---------------------------------------------------------------------------
# Fun fair
# ---------------------------------------------------------------------------

def hook_a_duck():
    """An L-shaped hook-a-duck trough: running water, bobbing yellow ducks,
    striped red and white sides and a pole of hooks."""
    outer = [(-0.46, -0.46), (1.46, -0.46), (1.46, 0.46), (0.46, 0.46), (0.46, 1.46), (-0.46, 1.46)]
    inner = [(-0.3, -0.3), (1.3, -0.3), (1.3, 0.3), (0.3, 0.3), (0.3, 1.3), (-0.3, 1.3)]
    poly(outer, 0.0, 0.32, M(RED, 0.4))
    # white stripes painted round the sides
    for k in range(10):
        x = -0.4 + k * 0.2
        if x < 1.4:
            gbox(x, -0.47, x + 0.1, -0.45, 0.04, 0.3, M(WHITE, 0.4))
    for k in range(10):
        y = -0.4 + k * 0.2
        if y < 1.4:
            gbox(-0.47, y, -0.45, y + 0.1, 0.04, 0.3, M(WHITE, 0.4))
    poly(outer, 0.32, 0.36, M(WHITE, 0.4))                                               # rim cap
    poly(inner, 0.33, 0.37, M("#3ab0e0", 0.05, 0.1))                                      # water
    for k in range(8):                                                                   # flow ripples
        t = k / 8
        if t < 0.5:
            x, y = -0.2 + t * 2 * 1.4, 0.0
            gbox(x, y - 0.12, x + 0.08, y - 0.1, 0.37, 0.372, M("#bfeefa", 0.1))
        else:
            x, y = 0.0, 0.2 + (t - 0.5) * 2 * 1.0
            gbox(x - 0.12, y, x - 0.1, y + 0.08, 0.37, 0.372, M("#bfeefa", 0.1))
    ducks = [(-0.15, -0.05), (0.2, 0.08), (0.55, -0.1), (0.9, 0.06), (1.18, -0.08), (0.05, 0.45), (-0.12, 0.8),
             (0.1, 1.15)]
    for k, (x, y) in enumerate(ducks):
        gsph(x, y, 0.4, 0.085, M(YELLOW, 0.3), (1.25, 1.0, 0.75))
        gsph(x + 0.06, y, 0.47, 0.05, M(YELLOW, 0.3))
        gsph(x + 0.11, y, 0.47, 0.025, M("#f28a1a", 0.3), (1.3, 0.8, 0.5))
        for s in (-1, 1):
            gsph(x + 0.07, y + s * 0.035, 0.49, 0.009, M(BLACK, 0.1))
        gtorus(x - 0.02, y, 0.5, 0.02, 0.006, M(RED if k % 3 else "#2a6ac0", 0.3), 10)    # hook loop
    # corner post with a pole of hooks lying across
    gcyl(1.3, 0.3, 0.035, 0.36, 0.7, M(WHITE, 0.4))
    gsph(1.3, 0.3, 0.72, 0.05, M(RED, 0.3))
    tube([(1.35, 0.3, 0.38), (0.4, 1.25, 0.38)], 0.018, M("#c8a070", 0.6), ring=6)
    gbox(-0.4, 1.25, 0.1, 1.42, 0.36, 0.38, M(YELLOW, 0.4))                              # PRIZE EVERY TIME sign
    gbox(-0.35, 1.29, 0.05, 1.38, 0.38, 0.385, M(RED, 0.4))


# ---------------------------------------------------------------------------
# Race team
# ---------------------------------------------------------------------------

def _flag(x0, y0, x1, y1, z, ang, n=8, m=6, wave=0.02):
    """A chequered flag lying flat with a gentle ripple, pole along its left edge."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = (x1 - x0) / n, (y1 - y0) / m
    for i in range(n):
        for j in range(m):
            zz = z + wave * math.sin(i * 0.9)
            o = gbox(x0 + i * w, y0 + j * h, x0 + (i + 1) * w, y0 + (j + 1) * h, zz, zz + 0.012,
                     M(BLACK if (i + j) % 2 else WHITE, 0.6))
            spin(o, (0, 0, -math.radians(ang)), (cx, -cy, zz))
    pole = gcyl_y(y0 - 0.06, y1 + 0.12, x0 - 0.02, z + 0.02, 0.018, M("#c8ccd2", 0.2, 0.9))
    spin(pole, (0, 0, -math.radians(ang)), (cx, -cy, z))
    knob = gsph(x0 - 0.02, y1 + 0.13, z + 0.02, 0.03, M(RED, 0.3))
    spin(knob, (0, 0, -math.radians(ang)), (cx, -cy, z))


def chequered_flags():
    """Two chequered flags crossed in an open flight case."""
    gbox(-0.46, -0.44, 1.46, 0.44, 0.0, 0.05, M("#2a2c30", 0.4, 0.4))
    for (a, b, c, d) in ((-0.46, -0.44, 1.46, -0.38), (-0.46, 0.38, 1.46, 0.44), (-0.46, -0.44, -0.4, 0.44),
                         (1.4, -0.44, 1.46, 0.44)):
        gbox(a, b, c, d, 0.0, 0.22, M("#2a2c30", 0.4, 0.4))
    for x, y in ((-0.46, -0.44), (1.4, -0.44), (-0.46, 0.38), (1.4, 0.38)):
        gbox(x, y, x + 0.06, y + 0.06, 0.0, 0.23, chrome())                              # corner caps
    gbox(-0.4, -0.38, 1.4, 0.38, 0.05, 0.09, M("#c83a3a", 0.9))                          # red foam
    _flag(-0.05, -0.3, 0.95, 0.3, 0.12, 22)
    _flag(0.05, -0.3, 1.05, 0.3, 0.16, -22)


OBJECTS = [banana_boxes, doughnuts, zebra, home_office, bbq, paddling_pool, merch_table, hook_a_duck, chequered_flags]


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
