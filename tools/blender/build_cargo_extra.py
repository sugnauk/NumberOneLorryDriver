"""Extra cargo: ski chalet, auction-house curiosities, fun fair, plus a few for
the boatyard and garden. Highly detailed, kept low so it reads from above.

Same conventions as build_cargo.py (canonical footprints, grid cell (x, y) at
Blender (x, -y), floor at z = 0).

    python tools/blender/build_cargo_extra.py            # every object here
    python tools/blender/build_cargo_extra.py -- igloo   # just some
"""
import math
import os
import sys

import bpy  # noqa: I001  (bpy must load before bmesh)
import bmesh

sys.path.insert(0, os.path.dirname(__file__))
from build_cargo import (  # noqa: E402
    BLACK, BRASS, CHROME, WHITE, WOOD, WOOD_D, WOOD_L, LEAF, LEAF_D, SOIL,
    M, ba, brass, chrome, ellipse, gbox, gcone, gcyl, gcyl_x, gcyl_y, gprism, gsph, gtorus, hull,
    move, rot_z, rounded_rect, spin, _mats, OUT,
)
from build_cargo_more import slat_crate, straw, eye  # noqa: E402
from build_assets import sweep, rect_prof, trough_prof, circle_prof, smooth_path, tube  # noqa: E402

RED = "#d9473f"
BLUE = "#3f7fd0"
NAVY = "#2f4f9a"
YELLOW = "#f2c84b"
ORANGE = "#f28a2a"
GREEN = "#3f9a4a"
TEAL = "#2fb5a8"
PINK = "#f08aa8"
PURPLE = "#7a4aa8"
SNOW = "#f4f8fb"
ICE = "#cfeaf2"
STEEL = "#3a3d44"
GREY = "#8a9098"
BONE = "#e8dfc6"
GOLD = "#e0b040"
VELVET = "#9a2030"


def chock(x, y0, y1, w=0.08, h=0.05):
    """Little wooden packing block."""
    gbox(x - w, y0, x + w, y1, 0.0, h, M(WOOD_L, 0.85))
    gbox(x - w - 0.002, y0, x - w + 0.01, y1, 0.0, h, M(WOOD_D, 0.85))


def snow_lump(x, y, z, r, k=0):
    gsph(x, y, z, r, M(SNOW, 0.5), (1.2 + 0.2 * (k % 2), 1.0, 0.45))


def lerp3(a, b, t):
    return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))


def cone_to(a, b, r, mat, ring=8):
    """Tapered spike from a (radius r) to a point at b."""
    return tube([a, lerp3(a, b, 0.5), b], [r, r * 0.55, 0.0008], mat, ring)


def rivets(x0, x1, y, z, n, mat=None):
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        gsph(x, y, z, 0.012, mat or chrome())


def tag(x, y, z, col="#f1efe8", rot=0):
    """Paper luggage tag with a string."""
    o = gbox(x - 0.05, y - 0.03, x + 0.05, y + 0.03, z, z + 0.006, M(col, 0.9))
    gsph(x - 0.035, y, z + 0.008, 0.008, M(RED))
    gbox(x - 0.03, y - 0.015, x + 0.03, y - 0.01, z + 0.006, z + 0.008, M(STEEL))
    gbox(x - 0.03, y + 0.0, x + 0.02, y + 0.005, z + 0.006, z + 0.008, M(STEEL))
    if rot:
        rot_z(o, rot)


def bulb_row(x0, y0, x1, y1, z, n, cols=(YELLOW, RED, BLUE, GREEN)):
    for i in range(n):
        t = (i + 0.5) / n
        gsph(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z, 0.022, M(cols[i % len(cols)], 0.2, 0, 1.2))


# ---------------------------------------------------------------------------
# Ski chalet
# ---------------------------------------------------------------------------

def ski_boots():
    """Pair of buckled ski boots, helmet and goggles, on a rubber mat."""
    gprism(rounded_rect(-0.42, -0.42, 0.42, 0.42, 0.06), 0.0, 0.02, M(STEEL, 0.9))
    for k in range(7):
        gbox(-0.4, -0.4 + k * 0.12, 0.4, -0.38 + k * 0.12, 0.02, 0.026, M("#2a2d33", 0.9))
    for y in (-0.19, 0.19):
        shell = M(BLUE, 0.3)
        gbox(-0.34, y - 0.13, 0.3, y + 0.13, 0.02, 0.07, M(BLACK, 0.7), 0.02)          # sole
        gbox(-0.36, y - 0.1, -0.24, y + 0.1, 0.02, 0.05, M(BLACK, 0.7))                 # heel lug
        gbox(0.22, y - 0.1, 0.34, y + 0.1, 0.02, 0.05, M(BLACK, 0.7))                   # toe lug
        gbox(-0.32, y - 0.12, 0.05, y + 0.12, 0.07, 0.46, shell, 0.04)                # shaft
        gbox(0.03, y - 0.115, 0.3, y + 0.115, 0.07, 0.2, shell, 0.04)                 # toe box
        gbox(-0.3, y - 0.105, 0.0, y + 0.105, 0.44, 0.5, M(BLACK, 0.5), 0.02)          # padded cuff
        gbox(-0.25, y - 0.08, -0.05, y + 0.08, 0.49, 0.51, M("#5a5d64", 0.8))         # liner
        gbox(-0.335, y - 0.07, -0.31, y + 0.07, 0.15, 0.44, M(BLACK, 0.5))              # spine strap
        for z in (0.15, 0.25, 0.35, 0.42):                                              # buckles
            gbox(0.04, y - 0.125, 0.08, y + 0.125, z, z + 0.035, chrome())
            gbox(0.0, y - 0.128, 0.04, y + 0.128, z + 0.005, z + 0.03, M(BLACK, 0.4))
        gbox(-0.2, y - 0.125, 0.0, y + 0.125, 0.3, 0.33, M(RED, 0.4))                  # power strap
        gbox(0.1, y - 0.11, 0.25, y + 0.11, 0.2, 0.205, M(WHITE, 0.5))                 # logo flash
    # helmet perched on the cuffs, goggles round it
    gsph(-0.15, 0.0, 0.56, 0.21, M(WHITE, 0.2), (1.1, 1.05, 0.75))
    for k in range(4):
        gbox(-0.32 + k * 0.08, -0.012, -0.28 + k * 0.08, 0.012, 0.7, 0.72, M(STEEL, 0.6))   # vents
    gcyl_y(-0.23, 0.23, -0.15, 0.55, 0.11, M(BLACK, 0.6), 24)                          # ear pads band
    gbox(0.02, -0.17, 0.1, 0.17, 0.5, 0.62, M(ORANGE, 0.05, 0.6), 0.03)               # goggle lens
    gbox(0.0, -0.19, 0.05, 0.19, 0.48, 0.64, M(BLACK, 0.4), 0.02)                      # goggle frame
    gbox(-0.02, -0.21, 0.02, 0.21, 0.54, 0.58, M(TEAL, 0.6))                           # strap
    tag(0.28, 0.3, 0.026, YELLOW, 20)


def snowboard():
    """Board on packing chocks with bindings, leash and a bobble hat."""
    chock(0.0, -0.22, 0.22)
    chock(1.0, -0.22, 0.22)
    gprism(rounded_rect(-0.43, -0.21, 1.43, 0.21, 0.2, 10), 0.05, 0.065, M(BLACK, 0.5))     # base / edge
    gprism(rounded_rect(-0.42, -0.2, 1.42, 0.2, 0.19, 10), 0.065, 0.09, M(TEAL, 0.25))
    gprism(rounded_rect(-0.36, -0.14, 1.36, 0.14, 0.13, 8), 0.09, 0.093, M(YELLOW, 0.3))  # topsheet stripe
    for x in (0.25, 0.5, 0.75):                                                          # chevrons
        o = gbox(x - 0.03, -0.12, x + 0.03, 0.12, 0.093, 0.096, M(RED, 0.3))
        rot_z(o, 30)
    gbox(-0.38, -0.2, -0.3, 0.2, 0.09, 0.095, M(WHITE, 0.4))                             # tail logo
    gbox(1.3, -0.2, 1.38, 0.2, 0.09, 0.095, M(WHITE, 0.4))
    for x, ang in ((0.08, 12), (0.92, -12)):
        base = gbox(x - 0.1, -0.12, x + 0.1, 0.12, 0.095, 0.13, M(BLACK, 0.5), 0.02)    # base plate
        rot_z(base, ang)
        gcyl(x, 0.0, 0.07, 0.13, 0.14, M(GREY, 0.3, 0.7), 20)                            # disc
        for s in (-1, 1):
            gbox(x - 0.1, s * 0.13 - 0.02, x + 0.1, s * 0.13 + 0.02, 0.1, 0.24, M(BLACK, 0.5))  # side walls
        hb = gbox(x - 0.14, -0.12, x - 0.1, 0.12, 0.13, 0.4, M(BLACK, 0.45), 0.02)       # highback
        spin(hb, (0, 0.3, 0), (x - 0.12, 0.0, 0.13))
        gbox(x - 0.03, -0.145, x + 0.03, 0.145, 0.2, 0.24, M(RED, 0.5))                  # ankle strap
        gbox(x + 0.06, -0.145, x + 0.09, 0.145, 0.15, 0.18, M(RED, 0.5))                 # toe strap
        gbox(x - 0.01, 0.13, x + 0.02, 0.15, 0.22, 0.26, chrome())                       # ratchet
    gtorus(0.5, 0.1, 0.1, 0.06, 0.008, M(ORANGE), 16)                                   # leash coil
    # bobble hat on the nose
    gsph(1.25, 0.0, 0.14, 0.11, M(RED, 0.9), (1, 1, 0.75))
    gcyl(1.25, 0.0, 0.115, 0.09, 0.13, M(WHITE, 0.9), 20)                                # turn-up
    gsph(1.25, 0.0, 0.25, 0.045, M(WHITE, 0.95))                                        # bobble
    tag(-0.2, 0.0, 0.096, WHITE, -15)


def skis():
    """Pair of skis strapped together with poles, chocks underneath."""
    for x in (0.1, 1.7):
        chock(x, -0.35, 0.35)
    for y in (-0.12, 0.12):
        body = M(RED, 0.3)
        gbox(-0.42, y - 0.075, 2.15, y + 0.075, 0.05, 0.065, M(BLACK, 0.5), 0.005)       # base + edges
        gbox(-0.42, y - 0.07, 2.15, y + 0.07, 0.065, 0.085, body, 0.008)
        tip = gbox(2.15, y - 0.07, 2.42, y + 0.07, 0.05, 0.08, body, 0.008)              # upturned tip
        spin(tip, (0, -0.45, 0), (2.15, -y, 0.065))
        tail = gbox(-0.45, y - 0.07, -0.38, y + 0.07, 0.05, 0.08, body, 0.008)
        spin(tail, (0, 0.3, 0), (-0.38, -y, 0.065))
        gbox(0.0, y - 0.071, 1.95, y - 0.05, 0.085, 0.087, M(WHITE, 0.4))               # pinstripes
        gbox(0.0, y + 0.05, 1.95, y + 0.071, 0.085, 0.087, M(WHITE, 0.4))
        gbox(1.4, y - 0.045, 1.9, y + 0.045, 0.085, 0.087, M(YELLOW, 0.3))              # logo
        # binding: heel piece, toe piece, brake arms
        gbox(0.55, y - 0.055, 0.75, y + 0.055, 0.085, 0.13, M(BLACK, 0.4), 0.01)
        gbox(0.55, y - 0.05, 0.62, y + 0.05, 0.13, 0.17, M(STEEL, 0.35, 0.6), 0.01)
        gbox(1.05, y - 0.055, 1.2, y + 0.055, 0.085, 0.14, M(BLACK, 0.4), 0.01)
        gbox(1.12, y - 0.05, 1.2, y + 0.05, 0.14, 0.16, M(RED, 0.3))
        gbox(0.75, y - 0.06, 1.05, y + 0.06, 0.085, 0.095, M(GREY, 0.3, 0.6))           # plate
        for s in (-1, 1):
            gbox(0.72, y + s * 0.07 - 0.01, 0.82, y + s * 0.07 + 0.01, 0.06, 0.1, M(STEEL, 0.3, 0.7))
    for x in (-0.05, 1.95):                                                              # rubber ski straps
        gbox(x - 0.035, -0.22, x + 0.035, 0.22, 0.04, 0.1, M(BLACK, 0.7))
        gbox(x - 0.025, 0.2, x + 0.025, 0.24, 0.07, 0.1, M(YELLOW, 0.4))
    for y in (-0.33, 0.33):                                                              # poles
        gcyl_x(-0.25, 2.05, y, 0.08, 0.016, chrome(), 10)
        gcyl_x(-0.42, -0.22, y, 0.08, 0.03, M(BLACK, 0.6), 12)                            # grip
        gtorus(-0.32, y, 0.08, 0.035, 0.006, M(RED), 12)
        disc = gcyl_x(1.8, 1.82, y, 0.08, 0.07, M(BLACK, 0.5), 20)                        # basket
        gcone(2.1, y, 0.016, 0.003, 0.075, 0.085, chrome(), 8)
        o = gcyl_x(2.05, 2.15, y, 0.08, 0.01, chrome(), 8)


def bobsleigh():
    """Four-man bob on its runners with helmets inside and push bars."""
    body = M(RED, 0.15, 0.2)
    hull(1.55, 0.0, 3.5, 0.78, 0.36, 0.48, body, M(BLACK, 0.6), sections=24)
    gsph(3.2, 0.0, 0.3, 0.22, body, (1.2, 1.6, 0.85))                                    # nose cowl
    gbox(2.4, -0.36, 3.3, 0.36, 0.38, 0.5, body, 0.06)                                   # front deck
    gbox(2.4, -0.2, 2.45, 0.2, 0.5, 0.56, M(ICE, 0.05, 0.3))                             # windscreen
    for y in (-0.39, 0.39):                                                              # flag livery
        gbox(0.0, y - 0.005, 3.0, y + 0.005, 0.3, 0.36, M(WHITE, 0.4))
        gbox(0.0, y - 0.006, 3.0, y + 0.006, 0.32, 0.34, M(NAVY, 0.4))
        gcyl_y(y - 0.01, y + 0.01, 1.6, 0.22, 0.07, M(WHITE, 0.4), 20)                    # number roundel
        gcyl_y(y - 0.012, y + 0.012, 1.6, 0.22, 0.045, M(BLACK, 0.4), 16)
    for y in (-0.24, 0.24):                                                              # runners
        gbox(-0.35, y - 0.02, 3.2, y + 0.02, 0.0, 0.03, M(CHROME, 0.15, 0.9))
        r = gbox(3.2, y - 0.02, 3.42, y + 0.02, 0.0, 0.03, M(CHROME, 0.15, 0.9))
        spin(r, (0, -0.5, 0), (3.2, -y, 0.015))
        for x in (0.2, 1.4, 2.6):
            gbox(x - 0.04, y - 0.03, x + 0.04, y + 0.03, 0.03, 0.15, M(STEEL, 0.4, 0.6))
    for k, x in enumerate((0.35, 1.05, 1.75, 2.35)):                                     # crew helmets
        gsph(x, 0.0, 0.42, 0.15, M((WHITE, NAVY, WHITE, YELLOW)[k], 0.15, 0.2), (1, 1, 0.9))
        gbox(x + 0.08, -0.09, x + 0.15, 0.09, 0.4, 0.48, M(BLACK, 0.05, 0.6))             # visors
    for y in (-0.42, 0.42):                                                              # push handles
        gcyl_x(-0.45, 0.1, y, 0.48, 0.02, chrome(), 10)
        gcyl(0.1, y, 0.02, 0.3, 0.48, chrome(), 10)
    gcyl_x(2.6, 3.0, 0.42, 0.42, 0.018, chrome(), 10)
    gcyl_x(2.6, 3.0, -0.42, 0.42, 0.018, chrome(), 10)
    gbox(-0.4, -0.3, -0.25, 0.3, 0.05, 0.42, M(BLACK, 0.5))                              # brake lever housing
    gbox(-0.44, -0.06, -0.4, 0.06, 0.05, 0.55, M(YELLOW, 0.4))


def igloo():
    """Ice-block igloo with an entrance tunnel, on a snowy pallet."""
    gprism(rounded_rect(-0.44, -0.44, 1.44, 1.44, 0.15), 0.0, 0.06, M(SNOW, 0.6))
    for k in range(9):
        snow_lump(-0.3 + (k * 0.37) % 1.6, -0.3 + (k * 0.61) % 1.6, 0.06, 0.06, k)
    cx, cy = 0.55, 0.45
    rows = 6
    for r in range(rows):                                                                # block courses
        z0 = 0.06 + r * 0.1
        phi0 = math.asin(min(1.0, r / rows))
        phi1 = math.asin(min(1.0, (r + 1) / rows))
        rad = 0.75 * math.cos(phi0)
        n = max(4, int(rad * 14))
        for j in range(n):
            if r < 3 and abs(((j + 0.5 * (r % 2)) / n) - 0.25) < 0.08:
                continue                                                                 # doorway gap
            a = (j + 0.5 * (r % 2)) * math.tau / n
            bx = cx + math.cos(a) * rad * 0.92
            by = cy + math.sin(a) * rad * 0.92
            w = rad * math.tau / n * 0.94
            o = gbox(bx - 0.06, by - w / 2, bx + 0.06, by + w / 2, z0, z0 + 0.095,
                     M((ICE, SNOW, "#e2f0f6")[(r + j) % 3], 0.35), 0.012)
            spin(o, (0, 0, -a), (bx, -by, z0))
    gsph(cx, cy, 0.62, 0.2, M(SNOW, 0.4), (1, 1, 0.5))                                   # cap block
    # tunnel toward +y
    for k in range(3):
        y = cy + 0.65 + k * 0.12
        for a in range(5):
            t = math.pi * (a + 0.5) / 5
            bx = cx + math.cos(t) * 0.2
            bz = 0.06 + math.sin(t) * 0.2
            o = gbox(bx - 0.05, y - 0.055, bx + 0.05, y + 0.055, bz - 0.04, bz + 0.04, M(ICE, 0.35), 0.01)
            spin(o, (0, t - math.pi / 2, 0), (bx, -y, bz))
    gbox(cx - 0.15, cy + 0.55, cx + 0.15, cy + 1.0, 0.06, 0.08, M("#6a8aa0", 0.5))       # dark doorway floor
    # fishing hole, rod and a fish on the snow
    gcyl(1.25, -0.2, 0.1, 0.06, 0.065, M("#2a5a7a", 0.1, 0.3))
    gtorus(1.25, -0.2, 0.065, 0.1, 0.02, M(ICE, 0.3))
    o = gcyl_x(0.9, 1.4, -0.1, 0.1, 0.01, M(WOOD_D), 8)
    gsph(1.25, 1.25, 0.09, 0.05, M("#7a9ab0", 0.2, 0.5), (2.0, 0.7, 0.6))
    gcone(1.35, 1.25, 0.04, 0.0, 0.08, 0.1, M("#7a9ab0", 0.2, 0.5), 8)
    # husky lying by the door
    gsph(-0.15, 1.2, 0.14, 0.12, M(GREY, 0.8), (1.6, 0.9, 0.8))
    gsph(-0.15, 1.24, 0.11, 0.09, M(WHITE, 0.8), (1.4, 0.8, 0.7))
    gsph(0.08, 1.2, 0.18, 0.08, M(GREY, 0.8))
    gsph(0.14, 1.2, 0.16, 0.045, M(WHITE, 0.8), (1.2, 0.8, 0.7))
    for s in (-1, 1):
        gcone(0.06, 1.2 + s * 0.045, 0.025, 0.0, 0.24, 0.3, M(GREY, 0.8), 8)
        eye(0.13, 1.2 + s * 0.03, 0.21, 0.012)
    gsph(0.19, 1.2, 0.17, 0.015, M(BLACK))


def ski_jump():
    """Model ski jump: one smooth snowy in-run snaking down the S on trestles to the take-off lip."""
    ctrl = [(2.25, 0.0, 0.62), (1.6, 0.0, 0.52), (1.12, 0.25, 0.36), (0.92, 0.8, 0.2), (0.45, 1.02, 0.11),
            (0.0, 1.0, 0.13), (-0.36, 1.0, 0.2)]
    path = smooth_path(ctrl, 90)
    flat = [p[:2] for p in path]
    sweep(path, rect_prof(-0.2, 0.2, -0.05, 0.0), M(SNOW, 0.4))                         # snow deck
    sweep(path, rect_prof(-0.225, 0.225, -0.085, -0.05), M(WOOD, 0.7))                  # timber bed
    for s in (-1, 1):
        sweep(path, rect_prof(s * 0.21 - 0.02, s * 0.21 + 0.02, -0.06, 0.06), M(BLUE, 0.4))   # side boards
        sweep(path, circle_prof(s * 0.21, 0.07, 0.016, 8), M(RED, 0.4))                # padded top rail
        sweep(path, rect_prof(s * 0.08 - 0.014, s * 0.08 + 0.014, -0.004, 0.003), M("#a8c8d8", 0.15))   # ski tracks
    for i in range(4, len(path) - 2, 9):                                                 # trestles
        z = path[i][2] - 0.085
        pts = [_lateral(flat, i, s * 0.17) for s in (-1, 1)]
        for x, y in pts:
            gbox(x - 0.022, y - 0.022, x + 0.022, y + 0.022, 0.04, z, M(WOOD_D, 0.8), 0.006)
        if z > 0.16:
            (x0, y0), (x1, y1) = pts
            o = gbox(-0.2, -0.012, 0.2, 0.012, -0.012, 0.012, M(WOOD_D, 0.8))
            rot_z(o, math.degrees(math.atan2(y1 - y0, x1 - x0)))
            move(o, ((x0 + x1) / 2, -(y0 + y1) / 2, z * 0.5))
    for x, y in ((1, 0), (2, 0), (0, 1), (1, 1)):
        gbox(x - 0.45, y - 0.45, x + 0.45, y + 0.45, 0.0, 0.04, M(WOOD_L, 0.85), 0.01)   # base boards
        for k in range(3):
            snow_lump(x - 0.3 + k * 0.3, y + (0.33 if (x + y) % 2 else -0.33), 0.04, 0.06, k)
    # start hut at the top
    gbox(2.28, -0.35, 2.44, 0.35, 0.04, 0.68, M(WOOD, 0.7), 0.02)
    for k in range(6):
        gbox(2.275, -0.35, 2.445, 0.35, 0.08 + k * 0.1, 0.09 + k * 0.1, M(WOOD_D, 0.8))   # log courses
    gprism([(2.2, -0.42), (2.46, -0.42), (2.46, 0.42), (2.2, 0.42)], 0.68, 0.72, M(RED, 0.5))
    gprism([(2.2, -0.42), (2.46, -0.42), (2.46, 0.42), (2.2, 0.42)], 0.72, 0.735, M(SNOW, 0.5))
    gcyl_y(-0.2, 0.2, 2.25, 0.66, 0.012, chrome(), 8)                                     # start bar
    gsph(2.12, 0.0, 0.66, 0.05, M(RED, 0.4), (1.3, 1, 0.8))                               # crouched skier
    gsph(2.17, 0.0, 0.72, 0.035, M(WHITE, 0.2))
    gbox(2.17, -0.03, 2.2, 0.03, 0.71, 0.73, M("#ffb020", 0.1, 0.4))                         # goggles
    for s in (-0.04, 0.04):
        gbox(1.95, s - 0.01, 2.25, s + 0.01, 0.6, 0.61, M(YELLOW, 0.3))
    # flags along the in-run, distance boards at the lip
    for i, c in ((14, RED), (30, BLUE), (46, YELLOW), (62, RED)):
        x, y = _lateral(flat, i, 0.27)
        gcyl(x, y, 0.008, path[i][2] - 0.05, path[i][2] + 0.22, M(WHITE, 0.4), 6)
        gbox(x, y - 0.004, x + 0.1, y + 0.004, path[i][2] + 0.14, path[i][2] + 0.22, M(c, 0.5))
    for k in range(4):
        gbox(-0.3 + k * 0.18, 1.3, -0.2 + k * 0.18, 1.36, 0.04, 0.14, M((RED, WHITE)[k % 2], 0.5))


# ---------------------------------------------------------------------------
# Auction-house curiosities
# ---------------------------------------------------------------------------

def diving_helmet():
    """Brass diving helmet with portholes on a weighted corselet and box."""
    gbox(-0.42, -0.42, 0.42, 0.42, 0.0, 0.08, M(WOOD_D, 0.7), 0.02)                      # display plinth
    gbox(-0.4, -0.4, 0.4, 0.4, 0.08, 0.1, M(VELVET, 0.9))
    b = M(BRASS, 0.3, 0.85)
    c = M("#b87333", 0.35, 0.85)                                                         # copper
    gprism(rounded_rect(-0.34, -0.3, 0.34, 0.3, 0.12), 0.1, 0.22, c)                     # corselet
    for x, y in ((-0.28, -0.24), (0.28, -0.24), (-0.28, 0.24), (0.28, 0.24), (0.0, -0.28), (0.0, 0.28)):
        gcyl(x, y, 0.03, 0.22, 0.25, b, 8)                                               # wing nuts
        gbox(x - 0.04, y - 0.008, x + 0.04, y + 0.008, 0.25, 0.27, b)
    gsph(0.0, 0.0, 0.42, 0.26, c, (1, 1, 1.05))                                          # bonnet
    gtorus(0.0, 0.0, 0.25, 0.22, 0.025, b, 32)                                           # neck ring
    for a, r in ((0.0, 0.09), (math.pi / 2, 0.06), (-math.pi / 2, 0.06)):
        x, y = math.cos(a) * 0.24, math.sin(a) * 0.24
        o = gcyl_x(-0.04, 0.04, 0.0, 0.0, r + 0.025, b, 24)                              # porthole rim
        spin(o, (0, 0, -a))
        move(o, (x, -y, 0.42))
        o = gcyl_x(-0.045, 0.045, 0.0, 0.0, r, M("#5a8aa0", 0.05, 0.3), 24)                # glass
        spin(o, (0, 0, -a))
        move(o, (x, -y, 0.42))
        for k in range(3):                                                               # grille bars
            o = gbox(-0.05, -r, 0.05, r, -0.006, 0.006, b)
            spin(o, (0, 0, -a))
            move(o, (x * 1.06, -y * 1.06, 0.42 - r * 0.6 + k * r * 0.6))
    gsph(0.0, 0.0, 0.66, 0.05, b)                                                        # top valve
    gcyl_x(-0.3, -0.18, 0.0, 0.55, 0.035, b, 12)                                         # air inlet
    gtorus(-0.33, 0.0, 0.55, 0.05, 0.012, b, 12)
    gcyl(0.2, 0.2, 0.012, 0.4, 0.62, b, 8)
    # boots of lead and a coil of air hose beside
    gbox(0.15, 0.28, 0.38, 0.4, 0.1, 0.16, M(STEEL, 0.4, 0.6))
    gtorus(-0.25, 0.3, 0.13, 0.09, 0.025, M(BLACK, 0.7), 20)
    gtorus(-0.25, 0.3, 0.17, 0.08, 0.025, M(BLACK, 0.7), 20)
    gbox(0.2, -0.42, 0.4, -0.41, 0.02, 0.07, M(BONE, 0.9))                               # lot card
    gbox(0.24, -0.43, 0.36, -0.42, 0.035, 0.055, M(STEEL))


def armour():
    """Suit-of-armour helmet, breastplate and gauntlets laid on a straw pallet."""
    gbox(-0.42, -0.42, 0.42, 0.42, 0.0, 0.05, M(WOOD, 0.8))
    straw(-0.4, -0.4, 0.4, 0.4, 0.05)
    steel = M("#b8bec6", 0.2, 0.9)
    dark = M("#7a828c", 0.3, 0.9)
    gsph(-0.05, 0.05, 0.2, 0.22, steel, (1.0, 1.15, 0.55))                                # breastplate
    gbox(-0.07, -0.18, -0.03, 0.28, 0.25, 0.32, dark)                                    # ridge
    for k in range(4):
        gsph(-0.05, 0.32 + k * 0.025, 0.12, 0.17 - k * 0.02, steel, (1.1, 0.5, 0.4))     # tassets
    # great helm with visor slit and plume
    gsph(0.12, -0.22, 0.34, 0.16, steel, (1.05, 1, 1.15))
    gcyl(0.12, -0.22, 0.155, 0.22, 0.38, steel, 24)
    gbox(0.25, -0.33, 0.3, -0.11, 0.38, 0.4, M(BLACK, 0.3))                               # eye slit
    for k in range(5):
        gcyl(0.28, -0.3 + k * 0.04, 0.008, 0.26, 0.33, M(BLACK, 0.3), 6)                  # breaths
    gtorus(0.12, -0.22, 0.22, 0.155, 0.012, M(BRASS, 0.3, 0.8), 24)
    for k in range(5):                                                                   # plume
        gsph(0.05 - k * 0.04, -0.22, 0.52 - k * 0.025, 0.05, M((RED, WHITE)[k % 2], 0.8), (1.4, 0.8, 0.8))
    for y in (-0.3, 0.32):                                                               # gauntlets
        gbox(-0.38, y - 0.05, -0.2, y + 0.05, 0.05, 0.12, steel, 0.02)
        for k in range(4):
            gbox(-0.2 + k * 0.0, y - 0.045 + k * 0.025, -0.08, y - 0.035 + k * 0.025, 0.06, 0.1, dark)
    o = gbox(0.05, 0.25, 0.42, 0.3, 0.06, 0.08, M("#c8ccd2", 0.15, 0.95))                 # sword blade
    gbox(0.0, 0.18, 0.04, 0.37, 0.06, 0.1, M(BRASS, 0.3, 0.8))                            # crossguard
    gcyl_x(-0.15, 0.0, 0.275, 0.08, 0.02, M(WOOD_D), 8)
    gsph(-0.17, 0.275, 0.08, 0.03, M(BRASS, 0.3, 0.8))
    tag(0.3, 0.38, 0.06, BONE, 10)


def telescope():
    """Brass telescope on a tripod, folded down, with a star chart."""
    gbox(-0.42, -0.42, 0.42, 0.42, 0.0, 0.05, M(WOOD_D, 0.7))
    gbox(-0.38, -0.38, 0.38, 0.38, 0.05, 0.06, M("#1f2a4a", 0.9))                        # star chart
    for k in range(14):
        gsph(-0.32 + (k * 0.47) % 0.64, -0.32 + (k * 0.29) % 0.64, 0.062, 0.008, M(YELLOW, 0.3, 0, 1.5))
    gtorus(0.0, 0.0, 0.062, 0.25, 0.004, M(BONE, 0.6), 32)
    leg = M(WOOD, 0.5)
    for a in (0.3, 2.4, 4.4):                                                            # tripod legs
        x1, y1 = math.cos(a) * 0.34, math.sin(a) * 0.34
        L = math.hypot(x1, y1)
        o = gbox(0.0, -0.015, L, 0.015, 0.0, 0.03, leg)
        spin(o, (0, math.atan2(0.3, L) * -1, 0), (0, 0, 0.0))
        move(o, (0, 0, 0.3))
        spin(o, (0, 0, -a), (0, 0, 0))
        gsph(x1, y1, 0.07, 0.02, M(BRASS, 0.3, 0.85))
    gcyl(0.0, 0.0, 0.05, 0.28, 0.34, M(BRASS, 0.3, 0.85), 16)                            # mount head
    b = M(BRASS, 0.25, 0.9)
    tube = [(-0.4, 0.06), (-0.12, 0.05), (0.12, 0.04), (0.32, 0.03)]
    for (x0, r), (x1, _) in zip(tube, tube[1:] + [(0.42, 0)]):
        o = gcyl_x(x0, x1, 0.0, 0.0, r, b, 24)
        spin(o, (0, -0.35, 0), (0, 0, 0))
        move(o, (0, 0, 0.42))
        o = gcyl_x(x0 - 0.01, x0 + 0.02, 0.0, 0.0, r + 0.008, M(BRASS, 0.4, 0.7), 24)
        spin(o, (0, -0.35, 0), (0, 0, 0))
        move(o, (0, 0, 0.42))
    o = gcyl_x(-0.44, -0.4, 0.0, 0.0, 0.065, M(BLACK, 0.3), 24)                          # lens cap
    spin(o, (0, -0.35, 0), (0, 0, 0))
    move(o, (0, 0, 0.42))
    o = gcyl_x(-0.1, 0.1, 0.0, 0.0, 0.018, b, 12)                                        # finder scope
    spin(o, (0, -0.35, 0), (0, 0, 0))
    move(o, (0, 0, 0.5))
    gbox(0.15, 0.2, 0.35, 0.35, 0.06, 0.1, M(WOOD, 0.6), 0.01)                            # eyepiece box
    for k in range(3):
        gcyl(0.19 + k * 0.06, 0.27, 0.02, 0.1, 0.13, b, 12)


def phone_box():
    """Red telephone box lying on its back in a packing frame."""
    for x in (-0.38, 0.38):
        chock(x, -0.42, 0.42, 0.04, 0.06)
    red = M("#c8201e", 0.3)
    gbox(-0.42, -0.3, 0.42, 0.3, 0.06, 0.5, red, 0.02)                                    # body (length along x)
    gbox(-0.44, -0.33, -0.36, 0.33, 0.05, 0.53, red, 0.02)                                # base
    gbox(0.34, -0.33, 0.44, 0.33, 0.05, 0.53, red, 0.02)                                  # roof crown
    gsph(0.43, 0.0, 0.29, 0.05, red)
    for k in range(3):                                                                   # door glazing 3x6
        for j in range(6):
            x = -0.3 + j * 0.105
            y = -0.2 + k * 0.14
            gbox(x, y, x + 0.09, y + 0.12, 0.5, 0.505, M("#c8dce6", 0.05, 0.3))
    gbox(0.3, -0.27, 0.36, 0.27, 0.5, 0.51, M(WHITE, 0.4))                                 # "TELEPHONE" panel
    for k in range(6):
        gbox(0.315, -0.22 + k * 0.08, 0.345, -0.18 + k * 0.08, 0.51, 0.512, M(BLACK, 0.4))
    gbox(-0.42, 0.25, 0.3, 0.27, 0.5, 0.52, M(STEEL, 0.4, 0.6))                            # handle side
    gbox(0.0, 0.22, 0.06, 0.25, 0.5, 0.53, M(BRASS, 0.3, 0.8))
    gbox(0.2, -0.32, 0.22, 0.32, 0.06, 0.5, M(BLACK, 0.3))                                 # ratchet strap
    gbox(0.2, -0.33, 0.24, 0.33, 0.5, 0.53, M(YELLOW, 0.4))
    gbox(-0.25, -0.33, -0.21, 0.33, 0.5, 0.53, M(YELLOW, 0.4))


def traffic_light():
    """Old traffic light head on its side in a crate of shredded paper."""
    slat_crate(-0.42, -0.42, 0.42, 0.42, 0.22)
    for k in range(30):
        gbox(-0.38 + (k * 0.27) % 0.76, -0.38 + (k * 0.41) % 0.76, 0.2, -0.36 + (k * 0.27) % 0.76,
             -0.34 + (k * 0.41) % 0.76, 0.24, M((BONE, WHITE)[k % 2], 0.9))
    head = M(STEEL, 0.4)
    gbox(-0.4, -0.18, 0.4, 0.18, 0.12, 0.38, M("#2a2d33", 0.4), 0.03)
    for k, col in enumerate((RED, "#f2a83b", GREEN)):
        x = -0.26 + k * 0.26
        gcyl(x, 0.0, 0.1, 0.38, 0.4, M(BLACK, 0.4), 24)
        gcyl(x, 0.0, 0.08, 0.4, 0.41, M(col, 0.1, 0, 1.4 if k == 0 else 0.2), 24)
        o = gcyl(x, 0.0, 0.1, 0.4, 0.43, head, 24)                                        # visor
        gbox(x - 0.1, -0.12, x + 0.1, -0.08, 0.41, 0.5, M("#2a2d33", 0.4))
    gbox(-0.42, -0.2, 0.42, 0.2, 0.37, 0.38, M(WHITE, 0.4))                                # backboard border
    gcyl_x(0.4, 0.42, 0.0, 0.25, 0.04, M(GREY, 0.3, 0.7), 12)                              # pole stub
    gbox(-0.3, 0.25, 0.1, 0.38, 0.25, 0.26, M(YELLOW, 0.6))                                # "FRAGILE"
    gbox(-0.28, 0.29, 0.08, 0.33, 0.26, 0.262, M(RED, 0.5))


def grandfather_clock():
    """Grandfather clock laid on its back in a padded cradle, face up."""
    gbox(-0.42, -0.36, 1.42, 0.36, 0.0, 0.08, M("#3f6f9a", 0.95), 0.03)                   # moving blanket
    for k in range(9):
        gbox(-0.42 + k * 0.2, -0.36, -0.4 + k * 0.2, 0.36, 0.08, 0.085, M("#2f5a82", 0.95))
    case = M("#6a3a1f", 0.35)
    gbox(-0.4, -0.22, 1.1, 0.22, 0.08, 0.36, case, 0.02)                                  # trunk
    gbox(-0.42, -0.26, -0.25, 0.26, 0.08, 0.4, case, 0.02)                                # plinth
    gbox(1.0, -0.28, 1.42, 0.28, 0.08, 0.44, case, 0.02)                                  # hood
    gprism([(1.38, -0.28), (1.44, -0.2), (1.44, 0.2), (1.38, 0.28)], 0.08, 0.46, case)   # bonnet top
    gsph(1.42, 0.0, 0.47, 0.04, M(BRASS, 0.3, 0.85))
    for y in (-0.2, 0.2):                                                                # hood columns
        gcyl_x(1.03, 1.4, y, 0.42, 0.025, M(BRASS, 0.3, 0.85), 12)
    gcyl(1.2, 0.0, 0.16, 0.44, 0.45, M(BRASS, 0.3, 0.85), 32)                             # dial
    gcyl(1.2, 0.0, 0.135, 0.45, 0.455, M(BONE, 0.5), 32)
    for k in range(12):
        a = k * math.tau / 12
        gbox(1.2 + math.cos(a) * 0.11 - 0.008, math.sin(a) * 0.11 - 0.008, 1.2 + math.cos(a) * 0.11 + 0.008,
             math.sin(a) * 0.11 + 0.008, 0.455, 0.46, M(BLACK))
    o = gbox(1.2, -0.006, 1.29, 0.006, 0.46, 0.465, M(BLACK)); rot_z(o, -50)
    o = gbox(1.2, -0.005, 1.31, 0.005, 0.465, 0.47, M(BLACK)); rot_z(o, 30)
    gbox(0.0, -0.13, 0.95, 0.13, 0.36, 0.365, M("#c8dce6", 0.05, 0.3))                     # trunk window
    gcyl_x(0.15, 0.85, 0.0, 0.37, 0.006, M(BRASS, 0.3, 0.9), 8)                            # pendulum rod
    gcyl(0.25, 0.0, 0.07, 0.36, 0.38, M(BRASS, 0.25, 0.95), 24)                            # bob
    for y in (-0.06, 0.06):
        gcyl_x(0.4, 0.9, y, 0.375, 0.008, M(BRASS, 0.3, 0.9), 8)                           # weight chains
        gcyl_x(0.5, 0.65, y, 0.38, 0.025, M(BRASS, 0.25, 0.95), 12)                         # weights
    gbox(-0.38, -0.2, -0.3, 0.2, 0.4, 0.41, M("#8a5a2f", 0.4))                             # inlay
    for x in (0.4, 1.3):                                                                 # tie-down straps
        gbox(x - 0.03, -0.37, x + 0.03, 0.37, 0.08, 0.47 if x > 1 else 0.38, M(ORANGE, 0.6))


def coffin():
    """Polished coffin with brass handles and a wreath."""
    pts = [(-0.42, -0.14), (-0.1, -0.28), (1.42, -0.2), (1.42, 0.2), (-0.1, 0.28), (-0.42, 0.14)]
    gprism(pts, 0.0, 0.04, M("#2a1a10", 0.5))
    wood = M("#5a2f18", 0.2)
    gprism([(x * 0.98 + 0.01, y * 0.95) for x, y in pts], 0.04, 0.3, wood)
    gprism([(x * 0.99, y * 1.02) for x, y in pts], 0.3, 0.34, M("#4a2614", 0.25))          # lid lip
    gprism([(x * 0.94 + 0.03, y * 0.85) for x, y in pts], 0.34, 0.4, wood)                 # raised lid
    gprism([(x * 0.86 + 0.07, y * 0.7) for x, y in pts], 0.4, 0.405, M("#6a3a20", 0.15))
    for x in (0.1, 0.6, 1.1):                                                            # handles
        for s in (-1, 1):
            y = s * (0.27 - (x + 0.1) * 0.05)
            gbox(x - 0.1, y - 0.01, x + 0.1, y + 0.01, 0.15, 0.17, M(BRASS, 0.25, 0.9))
            for dx in (-0.09, 0.09):
                gbox(x + dx - 0.012, y - 0.01 * s - 0.01, x + dx + 0.012, y + 0.01, 0.14, 0.18, M(BRASS, 0.25, 0.9))
    gbox(0.75, -0.06, 1.0, 0.06, 0.405, 0.41, M(BRASS, 0.25, 0.9))                         # name plate
    gbox(0.78, -0.03, 0.97, -0.02, 0.41, 0.412, M(BLACK))
    gbox(0.78, 0.01, 0.92, 0.02, 0.41, 0.412, M(BLACK))
    gtorus(0.2, 0.0, 0.43, 0.12, 0.04, M(LEAF_D, 0.8), 20)                                 # wreath
    for k in range(10):
        a = k * math.tau / 10
        gsph(0.2 + math.cos(a) * 0.12, math.sin(a) * 0.12, 0.46, 0.03, M((RED, WHITE, "#f2d84b")[k % 3], 0.7))
    o = gbox(0.13, 0.08, 0.27, 0.12, 0.42, 0.43, M(VELVET, 0.6)); rot_z(o, 20)            # ribbon
    gsph(1.25, 0.12, 0.415, 0.03, M(RED, 0.6))                                            # single rose
    gcyl_x(1.0, 1.23, 0.12, 0.41, 0.006, M(LEAF_D), 6)


def torpedo():
    """Decommissioned torpedo on a cradle, 'INERT' stencil."""
    for x in (0.05, 0.95):
        gbox(x - 0.08, -0.32, x + 0.08, 0.32, 0.0, 0.14, M("#5a6a4a", 0.6), 0.01)          # cradle
        gcyl_y(-0.32, 0.32, x, 0.3, 0.17, M("#5a6a4a", 0.6), 24)
        gbox(x - 0.09, -0.33, x + 0.09, 0.33, 0.14, 0.17, M(BLACK, 0.7))                    # rubber pad
    body = M("#5a6470", 0.35, 0.6)
    gcyl_x(-0.25, 1.1, 0.0, 0.3, 0.16, body, 32)
    gsph(1.1, 0.0, 0.3, 0.16, M("#c8a040", 0.3, 0.7), (1.9, 1, 1))                        # warhead
    gcone(-0.25, 0.0, 0.16, 0.07, 0.3, 0.3, body, 32)
    o = gcone(0.0, 0.0, 0.16, 0.07, -0.15, 0.15, body, 32)
    spin(o, (0, -math.pi / 2, 0), (0, 0, 0)); move(o, (-0.32, 0, 0.3))
    for a in range(4):                                                                   # fins
        o = gbox(-0.44, -0.005, -0.3, 0.005, 0.3, 0.44, M("#4a525c", 0.4, 0.6))
        spin(o, (a * math.pi / 2, 0, 0), (0, 0, 0.3))
    o = gcyl_x(-0.47, -0.43, 0.0, 0.3, 0.08, M(BRASS, 0.3, 0.85), 24)                       # propeller hub
    for a in range(4):
        o = gbox(-0.46, -0.012, -0.44, 0.012, 0.3, 0.42, M(BRASS, 0.3, 0.85))
        spin(o, (a * math.pi / 2 + 0.4, 0, 0), (0, 0, 0.3))
    for x in (0.2, 0.55, 0.9):                                                           # band seams
        gcyl_x(x, x + 0.015, 0.0, 0.3, 0.163, M(STEEL, 0.4, 0.7), 32)
    gbox(0.25, -0.08, 0.7, 0.08, 0.455, 0.462, M(YELLOW, 0.4))                             # stencil band
    for k in range(5):
        gbox(0.28 + k * 0.085, -0.05, 0.33 + k * 0.085, 0.05, 0.462, 0.464, M(BLACK))
    gcyl(0.75, 0.0, 0.025, 0.44, 0.48, M(STEEL, 0.3, 0.8), 12)                             # lifting eye
    gtorus(0.75, 0.0, 0.5, 0.03, 0.008, M(STEEL, 0.3, 0.8), 12)


def stuffed_shark():
    """Taxidermy shark mounted on a varnished board, mouth open."""
    gprism(rounded_rect(-0.42, -0.36, 2.42, 0.36, 0.1), 0.0, 0.06, M("#5a3420", 0.2))    # board
    gprism(rounded_rect(-0.38, -0.32, 2.38, 0.32, 0.08), 0.06, 0.07, M("#7a4a28", 0.2))
    gbox(0.9, 0.24, 1.5, 0.34, 0.07, 0.075, M(BRASS, 0.25, 0.9))                           # plaque
    for x in (0.4, 1.6):
        gcyl(x, 0.0, 0.025, 0.07, 0.2, M(BRASS, 0.3, 0.85), 10)                            # mounting rods
    top = M("#6a7a88", 0.35)
    belly = M("#e8e6e0", 0.4)
    gsph(1.0, 0.0, 0.3, 0.22, top, (4.6, 1, 0.75))                                        # body
    gsph(1.0, 0.0, 0.25, 0.2, belly, (4.4, 0.9, 0.55))
    o = gbox(0.85, -0.01, 1.3, 0.01, 0.42, 0.62, top)                                       # dorsal fin
    gprism([(0.85, -0.012), (1.3, -0.012), (1.3, 0.012), (0.85, 0.012)], 0.42, 0.43, top)
    spin(o, (0, 0.5, 0), (1.3, 0, 0.42))
    for s in (-1, 1):                                                                    # pectoral fins
        o = gbox(1.3, s * 0.2 - 0.12, 1.65, s * 0.2 + 0.12, 0.2, 0.22, top)
        rot_z(o, s * 25)
    tail = M("#5a6a78", 0.35)                                                            # tail fin
    o = gbox(-0.45, -0.01, -0.1, 0.01, 0.3, 0.62, tail)
    spin(o, (0, -0.5, 0), (-0.1, 0, 0.3))
    o = gbox(-0.35, -0.01, -0.1, 0.01, 0.1, 0.3, tail)
    spin(o, (0, 0.4, 0), (-0.1, 0, 0.3))
    gsph(1.95, 0.0, 0.28, 0.17, top, (1.8, 1, 0.7))                                       # snout
    gsph(2.05, 0.0, 0.2, 0.12, M("#7a2a2a", 0.5), (1.6, 0.85, 0.35))                      # open mouth
    for k in range(9):                                                                   # teeth
        a = math.pi * (k + 0.5) / 9
        gcone(1.92 + math.sin(a) * 0.2, math.cos(a) * 0.1, 0.015, 0.0, 0.22, 0.27, M(WHITE, 0.3), 6)
    for s in (-1, 1):
        gsph(2.0, s * 0.11, 0.32, 0.022, M(BLACK, 0.05))
        for k in range(4):                                                               # gill slits
            gbox(1.55 - k * 0.05, s * 0.2 - 0.01, 1.565 - k * 0.05, s * 0.2 + 0.01, 0.22, 0.36, M("#4a5a68"))


def pew():
    """Church pew with hymn-book shelf and kneelers."""
    oak = M("#7a4a28", 0.35)
    for x in (-0.42, 2.36):                                                              # bench ends
        gprism([(x, -0.38), (x + 0.06, -0.38), (x + 0.06, 0.38), (x, 0.38)], 0.0, 0.6, oak)
        gsph(x + 0.03, -0.3, 0.62, 0.05, oak, (0.6, 1, 1))                                 # finials
        gbox(x - 0.005, -0.2, x + 0.065, 0.2, 0.25, 0.5, M("#5a3420", 0.35))               # carved panel
        gcyl_x(x - 0.01, x + 0.07, 0.0, 0.42, 0.06, M("#5a3420", 0.35), 16)
    gbox(-0.36, -0.1, 2.36, 0.3, 0.26, 0.3, oak, 0.01)                                     # seat
    gbox(-0.36, -0.3, 2.36, -0.24, 0.26, 0.62, oak, 0.01)                                  # back
    for k in range(8):
        gbox(-0.3 + k * 0.33, -0.31, -0.28 + k * 0.33, -0.23, 0.3, 0.6, M("#5a3420", 0.35))
    gbox(-0.36, -0.38, 2.36, -0.3, 0.45, 0.48, oak)                                        # book shelf
    for k in range(7):                                                                   # hymn books
        x = -0.25 + k * 0.38
        gbox(x, -0.37, x + 0.14, -0.31, 0.48, 0.62, M(("#1f3a6a", VELVET, "#2f5a3a")[k % 3], 0.6))
        gbox(x + 0.02, -0.372, x + 0.12, -0.368, 0.55, 0.58, M(GOLD, 0.3, 0.8))
    for k in range(3):                                                                   # kneelers
        x = 0.05 + k * 0.8
        gbox(x, 0.3, x + 0.5, 0.42, 0.0, 0.08, M(VELVET, 0.9), 0.02)
        gbox(x + 0.1, 0.33, x + 0.4, 0.39, 0.08, 0.082, M(GOLD, 0.6))
    gbox(1.6, 0.05, 1.8, 0.2, 0.3, 0.34, M(BONE, 0.7))                                    # order of service
    gbox(1.62, 0.07, 1.78, 0.18, 0.34, 0.342, M(BLACK, 0.7))


def pommel_horse():
    """Leather pommel horse with handles, and a springboard alongside."""
    leg = M(GREY, 0.3, 0.7)
    for x in (0.0, 2.0):
        gbox(x - 0.25, -0.3, x + 0.25, 0.3, 0.0, 0.04, M(STEEL, 0.5), 0.01)                # base feet
        gcyl(x, 0.0, 0.06, 0.04, 0.38, leg, 16)
        gcyl(x, 0.0, 0.075, 0.25, 0.3, M(BLACK, 0.5), 16)                                   # height collar
        gcyl_x(x - 0.05, x + 0.05, 0.0, 0.28, 0.02, M(RED), 8)                              # pin
    gcyl_x(-0.35, 2.35, 0.0, 0.5, 0.17, M("#7a4a28", 0.35), 32)                             # leather body
    gsph(-0.35, 0.0, 0.5, 0.17, M("#7a4a28", 0.35), (0.5, 1, 1))
    gsph(2.35, 0.0, 0.5, 0.17, M("#7a4a28", 0.35), (0.5, 1, 1))
    for x in (0.3, 1.0, 1.7):
        gcyl_x(x - 0.01, x + 0.01, 0.0, 0.5, 0.172, M("#5a3420", 0.4), 32)                  # seams
    for x in (0.75, 1.25):                                                               # pommels
        for s in (-1, 1):
            gcyl(x + s * 0.1, 0.0, 0.025, 0.62, 0.74, M(WOOD_L, 0.3), 12)
        gcyl_x(x - 0.12, x + 0.12, 0.0, 0.76, 0.03, M(WOOD_L, 0.3), 16)
    gbox(0.8, -0.18, 1.2, -0.17, 0.42, 0.5, M(GOLD, 0.3, 0.8))                              # badge
    # chalk bowl and springboard
    gcyl(2.2, 0.33, 0.08, 0.0, 0.12, M(WHITE, 0.5), 16)
    gsph(2.2, 0.33, 0.12, 0.06, M(WHITE, 0.95), (1, 1, 0.4))
    o = gbox(-0.4, 0.22, 0.4, 0.42, 0.0, 0.06, M(BLUE, 0.6), 0.02)
    spin(o, (0, -0.12, 0), (-0.4, -0.32, 0))
    gbox(0.3, 0.22, 0.42, 0.42, 0.0, 0.1, M(STEEL, 0.4))


def totem_pole():
    """Carved totem pole lying along the bar on chocks, wings at the top."""
    for x in (0.1, 2.0):
        chock(x, -0.38, 0.38, 0.06, 0.08)
    cols = [("#b8622a", RED), (TEAL, YELLOW), ("#2a2d33", WHITE), (GREEN, RED)]
    for k, (base, accent) in enumerate(cols):
        x0 = -0.42 + k * 0.62
        gcyl_x(x0, x0 + 0.6, 0.0, 0.3, 0.22, M(base, 0.5), 24)                              # segment
        for s in (-1, 1):
            gsph(x0 + 0.25, s * 0.08, 0.5, 0.05, M(WHITE, 0.4))                             # eyes
            gsph(x0 + 0.26, s * 0.08, 0.53, 0.028, M(BLACK, 0.2))
            gbox(x0 + 0.15, s * 0.08 - 0.06, x0 + 0.35, s * 0.08 + 0.06, 0.505, 0.52, M(accent, 0.4))  # brows
        gbox(x0 + 0.38, -0.1, x0 + 0.5, 0.1, 0.48, 0.53, M(accent, 0.4))                    # mouth
        for j in range(4):
            gbox(x0 + 0.385, -0.08 + j * 0.05, x0 + 0.41, -0.05 + j * 0.05, 0.53, 0.535, M(WHITE, 0.4))
        if k == 1:
            gcone(x0 + 0.3, 0.0, 0.07, 0.0, 0.52, 0.66, M(YELLOW, 0.4), 12)                   # beak
        if k == 3:
            for s in (-1, 1):
                gsph(x0 + 0.3, s * 0.26, 0.4, 0.07, M(base, 0.5), (1.3, 0.7, 0.5))           # ears
        gcyl_x(x0 + 0.59, x0 + 0.62, 0.0, 0.3, 0.225, M("#5a3420", 0.7), 24)                  # joins
    # thunderbird wings at the head end
    for s in (-1, 1):
        o = gprism([(2.05, s * 0.2), (2.42, s * 0.2), (2.35, s * 0.44), (2.1, s * 0.44)], 0.25, 0.32, M(BLUE, 0.4))
        for j in range(3):
            gbox(2.1 + j * 0.1, s * 0.25, 2.16 + j * 0.1, s * 0.42, 0.32, 0.33, M(RED, 0.4))
    tag(1.0, -0.33, 0.08, BONE, -10)


def lamppost():
    """Victorian cast-iron lamppost lying down, lantern swaddled in bubble wrap."""
    iron = M("#2a3a2f", 0.35, 0.5)
    for x in (0.0, 1.2, 2.2):
        chock(x, -0.3, 0.3, 0.05, 0.12)
    gbox(-0.42, -0.25, -0.1, 0.25, 0.04, 0.4, iron, 0.03)                                  # base plinth
    for k in range(3):
        gbox(-0.4 + k * 0.1, -0.26, -0.36 + k * 0.1, 0.26, 0.06, 0.38, M("#3a4a3f", 0.35, 0.5))
    o = gcone(0, 0, 0.14, 0.07, -0.15, 0.15, iron, 24)
    spin(o, (0, math.pi / 2, 0), (0, 0, 0)); move(o, (0.05, 0, 0.22))
    gcyl_x(0.2, 2.6, 0.0, 0.22, 0.055, iron, 20)                                            # column
    for x in (0.6, 1.3, 2.0):
        gcyl_x(x, x + 0.05, 0.0, 0.22, 0.075, M(GOLD, 0.3, 0.8), 20)                         # collars
    for s in (-1, 1):                                                                    # ladder bar
        gcyl_y(0.0 if s > 0 else -0.25, 0.25 if s > 0 else 0.0, 2.4, 0.22, 0.02, iron, 8)
        gsph(2.4, s * 0.25, 0.22, 0.03, iron)
    # lantern (pointing +x) wrapped in bubble wrap
    gcyl_x(2.6, 3.0, 0.0, 0.22, 0.18, M("#d8eef4", 0.1, 0, 0.0), 6)
    for k in range(30):
        a = k * 2.4
        gsph(2.62 + (k % 6) * 0.065, math.cos(a) * 0.17, 0.22 + math.sin(a) * 0.17, 0.02, M("#eaf6fa", 0.1))
    o = gcone(0, 0, 0.15, 0.02, -0.06, 0.06, iron, 6)
    spin(o, (0, math.pi / 2, 0), (0, 0, 0)); move(o, (3.06, 0, 0.22))
    gbox(2.62, -0.19, 2.98, 0.19, 0.39, 0.4, M(YELLOW, 0.5))                                # tape
    o = gbox(2.65, -0.2, 2.7, 0.2, 0.03, 0.41, M(YELLOW, 0.5))
    o = gbox(2.9, -0.2, 2.95, 0.2, 0.03, 0.41, M(YELLOW, 0.5))



def biplane():
    """Vintage biplane, wings across the bar, fuselage and tail down the stem."""
    canvas = M("#c8401e", 0.5)
    cream = M("#efe6cf", 0.55)
    strut = M(WOOD, 0.5)
    for z in (0.22, 0.6):                                                                # wings
        gprism(rounded_rect(-0.42, -0.4, 2.42, -0.05, 0.08), z, z + 0.04, canvas)
        for k in range(9):
            x = -0.3 + k * 0.33
            gbox(x, -0.4, x + 0.02, -0.05, z + 0.04, z + 0.045, M("#a8301a", 0.5))        # ribs
        for x in (0.0, 2.0):
            gcyl(x, -0.22, 0.08, z + 0.04, z + 0.042, M(WHITE, 0.5), 20)                    # roundel
            gcyl(x, -0.22, 0.05, z + 0.042, z + 0.044, M(BLUE, 0.5), 20)
            gcyl(x, -0.22, 0.025, z + 0.044, z + 0.046, M(RED, 0.5), 16)
    for x in (0.2, 1.8, -0.25, 2.25):                                                    # struts
        for y in (-0.35, -0.1):
            gcyl(x, y, 0.015, 0.26, 0.6, strut, 8)
    for x0, x1 in ((-0.25, 0.2), (1.8, 2.25)):                                          # bracing wires
        o = gcyl_x(x0, x1, -0.23, 0.42, 0.004, M(STEEL, 0.3, 0.8), 6)
        spin(o, (0, 0.6, 0))
        o = gcyl_x(x0, x1, -0.23, 0.42, 0.004, M(STEEL, 0.3, 0.8), 6)
        spin(o, (0, -0.6, 0))
    # fuselage along +y through the centre cell and stem
    gcyl_y(-0.45, 1.3, 1.0, 0.35, 0.16, cream, 20)
    o = gcone(0, 0, 0.16, 0.04, -0.12, 0.12, cream, 20)
    spin(o, (-math.pi / 2, 0, 0), (0, 0, 0)); move(o, (1.0, -1.42, 0.35))
    gcyl_y(-0.47, -0.4, 1.0, 0.35, 0.17, M(STEEL, 0.3, 0.8), 24)                            # cowling
    gcyl_y(-0.5, -0.47, 1.0, 0.35, 0.04, M(STEEL, 0.3, 0.8), 12)                            # spinner
    o = gbox(0.65, -0.505, 1.35, -0.49, 0.32, 0.38, M(WOOD_D, 0.4))                          # propeller
    spin(o, (0, 0.5, 0), (1.0, 0.5, 0.35))
    gbox(0.88, 0.35, 1.12, 0.6, 0.48, 0.5, M(BLACK, 0.5))                                   # cockpit
    gtorus(1.0, 0.48, 0.5, 0.11, 0.02, M("#5a3420", 0.5), 16)
    gbox(0.9, 0.25, 1.1, 0.3, 0.5, 0.58, M(ICE, 0.05, 0.3))                                 # windscreen
    gsph(1.0, 0.5, 0.56, 0.06, M("#6a4428", 0.6))                                          # pilot's cap
    gbox(0.95, 0.42, 1.05, 0.46, 0.55, 0.58, M(ICE, 0.05, 0.3))                             # goggles
    for s in (-1, 1):                                                                    # tailplane
        gprism([(1.0, 1.15), (1.0 + s * 0.4, 1.2), (1.0 + s * 0.38, 1.4), (1.0, 1.42)], 0.36, 0.39, canvas)
    gprism([(0.99, 1.1), (1.01, 1.1), (1.01, 1.42), (0.99, 1.42)], 0.4, 0.62, canvas)    # fin (thin)
    gbox(0.985, 1.15, 1.015, 1.42, 0.4, 0.62, canvas)
    for y in (1.2, 1.3):
        gbox(0.98, y, 1.02, y + 0.06, 0.45, 0.58, M(WHITE, 0.5))
    for s in (-1, 1):                                                                    # undercarriage
        gcyl(1.0 + s * 0.2, -0.2, 0.015, 0.06, 0.25, strut, 8)
        gcyl_x(1.0 + s * 0.2 - 0.03, 1.0 + s * 0.2 + 0.03, -0.2, 0.08, 0.08, M(BLACK, 0.7), 20)
        gcyl_x(1.0 + s * 0.2 - 0.035, 1.0 + s * 0.2 + 0.035, -0.2, 0.08, 0.03, M(GREY, 0.3, 0.7), 12)
    gsph(1.0, 1.38, 0.05, 0.03, M(BLACK, 0.7))                                             # tail skid
    for k in range(6):                                                                   # exhaust stubs
        gcyl_x(0.82, 0.86, -0.35 + k * 0.025, 0.42, 0.008, M(STEEL, 0.3, 0.8), 6)


def balloon_basket():
    """Wicker hot-air balloon basket with burner frame and folded envelope."""
    wick = M("#c8a060", 0.85)
    wick_d = M("#9a7440", 0.85)
    gbox(-0.42, -0.42, 1.42, 1.42, 0.0, 0.06, wick_d, 0.03)
    for k in range(4):
        x0, y0, x1, y1 = [(-0.42, -0.42, 1.42, -0.36), (-0.42, 1.36, 1.42, 1.42),
                          (-0.42, -0.42, -0.36, 1.42), (1.36, -0.42, 1.42, 1.42)][k]
        gbox(x0, y0, x1, y1, 0.06, 0.52, wick, 0.01)
    for k in range(10):                                                                  # weave rows
        z = 0.08 + k * 0.045
        for x0, y0, x1, y1 in ((-0.43, -0.43, 1.43, -0.42), (-0.43, 1.42, 1.43, 1.43),
                               (-0.43, -0.43, -0.42, 1.43), (1.42, -0.43, 1.43, 1.43)):
            gbox(x0, y0, x1, y1, z, z + 0.02, wick_d)
    for x0, y0, x1, y1 in ((-0.45, -0.45, 1.45, -0.36), (-0.45, 1.36, 1.45, 1.45),
                           (-0.45, -0.45, -0.36, 1.45), (1.36, -0.45, 1.45, 1.45)):
        gbox(x0, y0, x1, y1, 0.5, 0.56, M("#5a3420", 0.5), 0.02)                            # suede rim
    gbox(0.47, -0.36, 0.53, 1.36, 0.06, 0.5, wick)                                          # partitions
    gbox(-0.36, 0.47, 1.36, 0.53, 0.06, 0.5, wick)
    for x, y in ((0.0, 0.0), (1.0, 0.0), (0.0, 1.0)):                                     # gas cylinders
        gcyl(x, y, 0.16, 0.06, 0.48, M(STEEL, 0.4, 0.6), 20)
        gcyl(x, y, 0.06, 0.48, 0.52, M(BRASS, 0.3, 0.8), 12)
        gtorus(x, y, 0.4, 0.16, 0.015, M(BLACK, 0.6), 20)
    # folded envelope in the last compartment
    for k, col in enumerate((RED, YELLOW, BLUE, RED)):
        gbox(0.65, 0.62 + k * 0.17, 1.35, 0.78 + k * 0.17, 0.06 + k * 0.04, 0.5 + k * 0.03, M(col, 0.7), 0.05)
    for x, y in ((-0.38, -0.38), (1.38, -0.38), (-0.38, 1.38), (1.38, 1.38)):             # burner frame poles
        gcyl(x, y, 0.02, 0.5, 0.74, M(GREY, 0.3, 0.7), 8)
    gbox(0.2, 0.2, 0.8, 0.8, 0.66, 0.72, M(STEEL, 0.3, 0.8), 0.02)                          # burner unit
    for s in (-1, 1):
        gcyl(0.5 + s * 0.13, 0.5, 0.09, 0.62, 0.7, M(STEEL, 0.25, 0.9), 16)
        gtorus(0.5 + s * 0.13, 0.5, 0.7, 0.08, 0.012, chrome(), 16)
    for x0, y0 in ((-0.38, -0.38), (1.38, -0.38), (-0.38, 1.38), (1.38, 1.38)):         # frame stays
        o = gcyl(0, 0, 0.012, 0.0, 0.1, M(GREY, 0.3, 0.7), 6)
    gcyl_x(-0.38, 1.38, -0.38, 0.74, 0.015, M(GREY, 0.3, 0.7), 8)
    gcyl_x(-0.38, 1.38, 1.38, 0.74, 0.015, M(GREY, 0.3, 0.7), 8)
    gcyl_y(-0.38, 1.38, -0.38, 0.74, 0.015, M(GREY, 0.3, 0.7), 8)
    gcyl_y(-0.38, 1.38, 1.38, 0.74, 0.015, M(GREY, 0.3, 0.7), 8)
    for x, y in ((-0.2, 1.43), (1.2, -0.43)):                                             # sandbags
        gsph(x, y, 0.3, 0.07, M("#b89a6a", 0.9), (1.2, 0.6, 1.3))
        gtorus(x, y, 0.38, 0.025, 0.006, M(STEEL), 8)


def submarine():
    """Yellow mini submarine with conning tower, portholes and propeller."""
    yel = M(YELLOW, 0.3, 0.2)
    for x in (0.0, 1.0):
        gbox(x - 0.1, -0.35, x + 0.1, 1.35, 0.0, 0.12, M(STEEL, 0.5, 0.5))                  # skids
    gsph(0.5, 0.5, 0.38, 0.3, yel, (2.45, 3.0, 1.15))                                        # hull (along y)
    gsph(0.5, -0.36, 0.4, 0.26, M("#7ac8e0", 0.05, 0.3), (1.7, 0.8, 0.95))                 # bubble nose
    gtorus(0.5, -0.28, 0.4, 0.3, 0.03, M(STEEL, 0.4, 0.6), 24)
    gbox(0.3, 0.3, 0.7, 0.75, 0.6, 0.74, yel, 0.06)                                       # conning tower
    gcyl(0.5, 0.5, 0.1, 0.74, 0.77, M(STEEL, 0.3, 0.8), 20)                                 # hatch
    gtorus(0.5, 0.5, 0.78, 0.06, 0.012, M(RED, 0.4), 16)
    gcyl(0.62, 0.35, 0.015, 0.74, 0.8, M(STEEL, 0.3, 0.8), 8)                               # periscope
    for s in (-1, 1):                                                                    # portholes
        for k in range(3):
            y = 0.15 + k * 0.32
            o = gcyl_x(0.5 + s * 0.68, 0.5 + s * 0.71, y, 0.45, 0.07, M(BRASS, 0.3, 0.85), 20)
            gcyl_x(0.5 + s * 0.705, 0.5 + s * 0.715, y, 0.45, 0.05, M("#2a5a7a", 0.05, 0.3), 20)
        gbox(0.5 + s * 0.78 - 0.12, 1.0, 0.5 + s * 0.78 + 0.12, 1.2, 0.36, 0.4, yel)          # dive planes
        gbox(0.5 + s * 0.88 - 0.05, 1.05, 0.5 + s * 0.88 + 0.05, 1.15, 0.36, 0.42, M(STEEL, 0.4, 0.6))
        gsph(0.5 + s * 0.55, -0.2, 0.25, 0.05, M(WHITE, 0.1, 0, 2))                         # lamps
    gcyl_y(1.25, 1.35, 0.5, 0.36, 0.08, M(STEEL, 0.3, 0.8), 16)                             # prop shaft
    for a in range(3):
        o = gbox(0.47, 1.36, 0.53, 1.39, 0.36, 0.56, M(BRASS, 0.3, 0.85))
        spin(o, (0, a * math.tau / 3 + 0.3, 0), (0.5, -1.375, 0.36))
    gtorus(0.5, 1.37, 0.36, 0.2, 0.025, M(STEEL, 0.4, 0.6), 24)                             # prop guard
    o = gtorus(0, 0, 0, 0.2, 0.025, M(STEEL, 0.4, 0.6), 24)
    spin(o, (math.pi / 2, 0, 0), (0, 0, 0)); move(o, (0.5, -1.37, 0.36))
    gbox(0.48, 1.05, 0.52, 1.3, 0.6, 0.72, yel)                                             # tail fin
    # manipulator arm and grab bag on the nose skid
    gcyl_x(0.0, 0.3, -0.3, 0.2, 0.025, M(STEEL, 0.3, 0.8), 10)
    gsph(0.0, -0.3, 0.2, 0.04, M(STEEL, 0.3, 0.8))
    gbox(-0.1, -0.38, 0.0, -0.32, 0.12, 0.2, M(STEEL, 0.3, 0.8))
    gbox(1.15, 1.2, 1.4, 1.42, 0.0, 0.12, M("#5a6a4a", 0.8), 0.03)                          # sample crate
    gsph(-0.2, 1.3, 0.08, 0.08, M(ORANGE, 0.6))                                             # buoy
    gtorus(-0.2, 1.3, 0.12, 0.05, 0.01, M(WHITE), 10)




# ---------------------------------------------------------------------------
# Objects whose own form is an L, T or S
# ---------------------------------------------------------------------------

def corner_path(straight_from, corner, r, end, step=0.12):
    """Points along a straight run into a quarter turn and a second straight.

    straight_from -> (corner arc of radius r) -> end. Axis-aligned runs only."""
    (ax, ay), (cx, cy), (ex, ey) = straight_from, corner, end
    d1 = ((cx - ax) / max(1e-6, abs(cx - ax)) if cx != ax else 0, (cy - ay) / max(1e-6, abs(cy - ay)) if cy != ay else 0)
    d2 = ((ex - cx) / max(1e-6, abs(ex - cx)) if ex != cx else 0, (ey - cy) / max(1e-6, abs(ey - cy)) if ey != cy else 0)
    p0 = (cx - d1[0] * r, cy - d1[1] * r)                 # arc start
    p1 = (cx + d2[0] * r, cy + d2[1] * r)                 # arc end
    centre = (p0[0] + d2[0] * r, p0[1] + d2[1] * r)
    pts = []
    L = math.hypot(p0[0] - ax, p0[1] - ay)
    n = max(1, int(L / step))
    for i in range(n):
        t = i / n
        pts.append((ax + (p0[0] - ax) * t, ay + (p0[1] - ay) * t))
    a0 = math.atan2(p0[1] - centre[1], p0[0] - centre[0])
    a1 = math.atan2(p1[1] - centre[1], p1[0] - centre[0])
    da = (a1 - a0 + math.pi) % math.tau - math.pi
    m = max(3, int(abs(da) * r / step) + 2)
    for i in range(m):
        a = a0 + da * i / m
        pts.append((centre[0] + math.cos(a) * r, centre[1] + math.sin(a) * r))
    L = math.hypot(ex - p1[0], ey - p1[1])
    n = max(1, int(L / step))
    for i in range(n + 1):
        t = i / n
        pts.append((p1[0] + (ex - p1[0]) * t, p1[1] + (ey - p1[1]) * t))
    return pts


def along(pts, off0, off1, z0, z1, mat, every=1, shrink=0.0, bevel=0.0):
    """Boxes following a path, between lateral offsets off0..off1 (left of travel)."""
    out = []
    for i in range(0, len(pts) - 1, every):
        (x0, y0), (x1, y1) = pts[i][:2], pts[min(len(pts) - 1, i + every)][:2]
        L = math.hypot(x1 - x0, y1 - y0)
        if L < 1e-6:
            continue
        a = math.atan2(y1 - y0, x1 - x0)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        o = gbox(mx - L / 2 - 0.012 + shrink, my + off0, mx + L / 2 + 0.012 - shrink, my + off1, z0, z1, mat, bevel)
        spin(o, (0, 0, -a), (mx, -my, 0))
        out.append(o)
    return out


def _lateral(pts, i, off):
    j = min(len(pts) - 1, i + 1)
    k = max(0, i - 1)
    dx, dy = pts[j][0] - pts[k][0], pts[j][1] - pts[k][1]
    L = math.hypot(dx, dy) or 1
    return pts[i][0] - dy / L * off, pts[i][1] + dx / L * off


def rink_corner():
    """Ice-rink corner: L of ice inside curved boards and glass, goal in the corner."""
    ice = M("#e8f4fa", 0.15)
    gprism([(-0.45, -0.45), (1.45, -0.45), (1.45, 0.45), (0.45, 0.45), (0.45, 1.45), (-0.45, 1.45)], 0.0, 0.05, ice)
    path = corner_path((1.45, -0.36), (-0.36, -0.36), 0.5, (-0.36, 1.45), 0.08)
    along(path, -0.06, 0.0, 0.0, 0.3, M(WHITE, 0.3))                                     # boards
    along(path, -0.07, 0.005, 0.0, 0.07, M(YELLOW, 0.4))                                 # kick plate
    along(path, -0.065, -0.055, 0.31, 0.62, M("#bfe4f0", 0.05, 0.2))                      # glass
    along(path, -0.08, 0.02, 0.29, 0.32, M(BLUE, 0.4))                                   # top rail
    for i in range(0, len(path), 6):                                                     # glass posts
        x, y = _lateral(path, i, -0.06)
        gcyl(x, y, 0.012, 0.3, 0.63, M(GREY, 0.3, 0.7), 8)
    for i, col in ((3, RED), (13, NAVY), (24, GREEN), (34, ORANGE)):                     # ad panels
        if i + 3 < len(path):
            along(path[i:i + 4], 0.0, 0.006, 0.1, 0.25, M(col, 0.4))
    # painted lines: red goal line arc, blue line across the leg
    along(corner_path((1.45, 0.05), (0.05, 0.05), 0.3, (0.05, 1.45), 0.08), -0.012, 0.012, 0.05, 0.052, M(RED, 0.4))
    gbox(1.15, -0.3, 1.21, 0.45, 0.05, 0.052, M(BLUE, 0.4))
    gbox(-0.3, 1.15, 0.45, 1.21, 0.05, 0.052, M(BLUE, 0.4))
    gsph(0.32, 0.32, 0.05, 0.13, M("#7fb8e8", 0.2), (1, 1, 0.02))                          # crease
    # goal facing out of the corner
    for s in (-1, 1):
        x, y = 0.18 + s * 0.12, 0.18 - s * 0.12
        gcyl(x, y, 0.015, 0.05, 0.28, M(RED, 0.3, 0.3), 8)
    o = gcyl_x(-0.17, 0.17, 0.0, 0.0, 0.015, M(RED, 0.3, 0.3), 8)
    spin(o, (0, 0, math.pi / 4)); move(o, (0.18, -0.18, 0.28))
    o = gbox(-0.17, -0.12, 0.17, 0.0, 0.05, 0.27, M(WHITE, 0.9))                          # net
    spin(o, (0, 0, math.pi / 4), (0, 0, 0)); move(o, (0.1, -0.1, 0))
    gcyl(0.65, 0.7, 0.035, 0.05, 0.065, M(BLACK, 0.3))                                     # puck
    o = gbox(0.8, -0.12, 1.3, -0.09, 0.05, 0.07, M(WOOD_L, 0.4))                           # stick
    rot_z(o, 15)
    gbox(1.28, -0.18, 1.4, -0.06, 0.05, 0.07, M(BLACK, 0.4))
    o = gbox(-0.15, 0.85, -0.12, 1.35, 0.05, 0.07, M(WOOD_L, 0.4))
    gbox(-0.2, 1.33, -0.05, 1.42, 0.05, 0.07, M(BLACK, 0.4))
    gsph(0.9, 0.25, 0.08, 0.07, M(NAVY, 0.5), (1.2, 0.9, 0.6))                              # dropped glove


def toboggan_bend():
    """Section of toboggan run: one smooth ice channel along the bar, banking round the corner."""
    flat = corner_path((2.45, 0.0), (0.0, 0.0), 0.5, (0.0, 1.45), 0.05)
    n = len(flat)
    path = [(x, y, 0.2) for x, y in flat]
    banks = [max(0.0, 1 - abs(i - n * 0.47) / (n * 0.28)) for i in range(n)]
    base = trough_prof(0.25, 0.2, 0.05, 12)
    inner = trough_prof(0.25, 0.2, 0.0, 12)[:13]

    def raised(pts, i):
        b = banks[i]
        return [(u, v * (1 + 0.9 * b * max(0.0, u) / 0.25) if v > 0 else v) for u, v in pts]

    sweep(path, lambda i, t: raised(base, i), M(WHITE, 0.3))                             # concrete channel
    ice = [(u * 0.97, v + 0.004) for u, v in inner] + [(u * 0.95, v + 0.014) for u, v in reversed(inner)]
    sweep(path, lambda i, t: raised(ice, i), M(ICE, 0.05, 0.1))                          # glazed ice
    for s in (-1, 1):                                                                    # painted lip rails
        sweep(path, lambda i, t, s=s: raised([(s * 0.275 + math.cos(a) * 0.03, 0.2 + math.sin(a) * 0.03)
                                               for a in [k * math.tau / 8 for k in range(8)]], i), M(BLUE, 0.4))
    sweep(path, rect_prof(-0.34, 0.34, -0.1, -0.05), M(WOOD, 0.8))                       # timber deck
    for i in range(2, n, 7):                                                             # trestles
        x, y = flat[i]
        j = min(n - 1, i + 1)
        a = math.degrees(math.atan2(flat[j][1] - flat[i - 1][1], flat[j][0] - flat[i - 1][0]))
        o = gbox(-0.04, -0.3, 0.04, 0.3, 0.0, 0.1, M(WOOD_D, 0.8), 0.01)
        rot_z(o, a)
        move(o, (x, -y, 0))
    for i in range(6, n - 4, 10):                                                        # sponsor boards
        x, y = _lateral(flat, i, 0.34 if banks[i] < 0.3 else 0.36)
        gcyl(x, y, 0.008, 0.1, 0.3 + 0.2 * banks[i], M(GREY, 0.3, 0.6), 6)
    # toboggan with two riders on the straight
    gbox(1.4, -0.14, 2.05, 0.14, 0.21, 0.25, M(WOOD_L, 0.4), 0.02)
    for k in range(5):
        gbox(1.44 + k * 0.12, -0.13, 1.5 + k * 0.12, 0.13, 0.25, 0.255, M(WOOD, 0.5))
    o = gbox(2.05, -0.14, 2.18, 0.14, 0.21, 0.25, M(WOOD_L, 0.4), 0.02)
    spin(o, (0, -0.8, 0), (2.05, 0, 0.23))
    for s in (-1, 1):
        gbox(1.4, s * 0.13 - 0.012, 2.1, s * 0.13 + 0.012, 0.2, 0.215, chrome())
        gcyl_x(1.45, 2.05, s * 0.15, 0.29, 0.01, M(YELLOW, 0.4), 6)                       # rope
    for x, c in ((1.62, RED), (1.88, BLUE)):
        gsph(x, 0.0, 0.33, 0.08, M(c, 0.5), (1.0, 1.1, 1.1))
        gsph(x + 0.02, 0.0, 0.44, 0.055, M(WHITE, 0.3))
        gsph(x + 0.0, 0.0, 0.48, 0.03, M(c, 0.8))
        gbox(x + 0.06, -0.035, x + 0.075, 0.035, 0.43, 0.455, M("#ffb020", 0.1, 0.4))     # goggles
    # finish gantry and flags
    for y in (-0.4, 0.4):
        gcyl(2.3, y, 0.02, 0.0, 0.7, M(GREY, 0.3, 0.7), 8)
    gbox(2.25, -0.42, 2.35, 0.42, 0.62, 0.72, M(BLACK, 0.4), 0.01)
    gbox(2.24, -0.25, 2.25, 0.25, 0.64, 0.7, M("#ff5a3a", 0.2, 0, 1.4))                    # timer digits
    for i in (8, 22, 34):
        x, y = _lateral(flat, min(i, n - 1), -0.38)
        gcyl(x, y, 0.008, 0.0, 0.5, M(WHITE), 6)
        gbox(x, y - 0.004, x + 0.1, y + 0.004, 0.4, 0.5, M((RED, YELLOW, BLUE)[i % 3], 0.5))


def snowplough():
    """Compact plough tractor on the stem with a wing plough sweeping across the bar."""
    orange = M("#f28a2a", 0.35, 0.2)
    # V wing blade: centre on (1,0), wings swept back through (0,0) and (2,0)
    blade = [(-0.42, 0.25), (0.2, -0.15), (1.0, -0.38), (1.8, -0.15), (2.42, 0.25)]
    for (x0, y0), (x1, y1) in zip(blade, blade[1:]):
        pts = [(x0, y0), (x1, y1)]
        along(pts, -0.05, 0.04, 0.04, 0.4, orange)                                       # mouldboard
        along(pts, -0.07, -0.05, 0.02, 0.07, M(STEEL, 0.3, 0.8))                          # cutting edge
        along(pts, 0.04, 0.06, 0.15, 0.18, M("#c86a1a", 0.4))                                # back ribs
        along(pts, -0.06, 0.05, 0.4, 0.42, M("#c86a1a", 0.4))                             # top lip
        along(pts, -0.052, -0.048, 0.22, 0.3, M(WHITE, 0.4))                             # reflective band
        for t in (0.25, 0.75):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            gbox(x - 0.03, y - 0.06, x + 0.03, y + 0.06, 0.1, 0.32, M(STEEL, 0.4, 0.6))
    for x in (-0.3, 0.4, 1.6, 2.3):                                                      # hazard markers
        y = 0.18 if x < 0 or x > 2 else -0.15
        gcyl(x, y - 0.03, 0.01, 0.4, 0.62, M(RED, 0.4), 6)
        gsph(x, y - 0.03, 0.62, 0.02, M(RED, 0.2, 0, 1.5))
    for k in range(10):                                                                  # snow on the face
        x = -0.3 + k * 0.28
        y = 0.18 - (1 - abs(x - 1.0)) * 0.5 - 0.12
        snow_lump(x, y, 0.08, 0.1, k)
    # push frame from the blade back to the tractor
    for s in (-1, 1):
        gcyl_y(-0.3, 0.55, 1.0 + s * 0.22, 0.2, 0.03, M(STEEL, 0.4, 0.6), 10)
    gcyl(1.0, 0.1, 0.04, 0.2, 0.42, M("#c8ccd2", 0.2, 0.8), 12)                            # ram
    # tractor on the stem
    for y in (0.62, 1.25):
        for s in (-1, 1):
            r = 0.17 if y > 1 else 0.13
            gcyl_x(1.0 + s * 0.38 - 0.06, 1.0 + s * 0.38 + 0.06, y, r, r, M(BLACK, 0.8), 24)
            gcyl_x(1.0 + s * 0.38 - 0.065, 1.0 + s * 0.38 + 0.065, y, r, r * 0.5, M(ORANGE, 0.4), 16)
            for k in range(6):                                                           # tread lugs
                a = k * math.tau / 6
                gbox(1.0 + s * 0.38 - 0.065, y + math.cos(a) * r - 0.015, 1.0 + s * 0.38 + 0.065,
                     y + math.cos(a) * r + 0.015, r + math.sin(a) * r - 0.01, r + math.sin(a) * r + 0.01, M(BLACK, 0.8))
    gbox(0.72, 0.45, 1.28, 1.4, 0.12, 0.3, M(STEEL, 0.5, 0.4), 0.03)                       # chassis
    gbox(0.76, 0.45, 1.24, 0.85, 0.3, 0.46, orange, 0.04)                                  # bonnet
    for k in range(4):
        gbox(0.8, 0.48 + k * 0.08, 1.2, 0.5 + k * 0.08, 0.46, 0.47, M(BLACK, 0.5))          # grille vents
    gcyl(1.15, 0.6, 0.025, 0.46, 0.66, M(BLACK, 0.4), 10)                                  # exhaust
    gbox(0.74, 0.88, 1.26, 1.42, 0.3, 0.74, orange, 0.03)                                  # cab
    gbox(0.76, 0.86, 1.24, 0.9, 0.38, 0.7, M("#bfe4f0", 0.05, 0.2))                        # windscreen
    for s in (-1, 1):
        gbox(1.0 + s * 0.26 - 0.005, 0.95, 1.0 + s * 0.26 + 0.005, 1.35, 0.4, 0.68, M("#bfe4f0", 0.05, 0.2))
    gbox(0.74, 0.86, 1.26, 1.42, 0.74, 0.77, M(BLACK, 0.5))                                 # roof
    gbox(0.88, 1.05, 1.12, 1.15, 0.77, 0.8, M(BLACK, 0.4))                                  # light bar
    for s in (-1, 1):
        gsph(1.0 + s * 0.09, 1.1, 0.81, 0.03, M(ORANGE, 0.2, 0, 2))
        gbox(1.0 + s * 0.25 - 0.03, 0.5, 1.0 + s * 0.25 + 0.03, 0.53, 0.38, 0.44, M(WHITE, 0.1, 0, 1.5))
    gbox(0.8, 1.3, 1.2, 1.44, 0.15, 0.35, M(GREY, 0.4, 0.6))                                 # grit spreader
    gcyl(1.0, 1.37, 0.08, 0.1, 0.13, M(BLACK, 0.6), 16)


def shop_counter():
    """Victorian shop counter round the corner: till, scales, sweet jars, glass case."""
    maho = M("#6a2f1a", 0.3)
    path = corner_path((1.45, 0.0), (0.0, 0.0), 0.3, (0.0, 1.45), 0.08)
    along(path, -0.3, 0.3, 0.0, 0.05, M("#3a1a10", 0.5))                                 # plinth
    along(path, -0.28, 0.28, 0.05, 0.42, maho)                                           # body
    along(path, -0.33, 0.33, 0.42, 0.47, M("#4a2010", 0.25))                              # top
    for i in range(0, len(path) - 1, 4):                                                 # raised panels
        along(path[i:i + 3], 0.28, 0.3, 0.1, 0.36, M("#8a4a2a", 0.3), shrink=0.03)
    along(path, 0.33, 0.335, 0.43, 0.46, M(BRASS, 0.3, 0.85))                             # brass edge
    # glass display case on the bar
    gbox(0.75, -0.26, 1.4, 0.26, 0.47, 0.67, M("#cfe8f0", 0.05, 0.2))
    gbox(0.75, -0.27, 1.41, 0.27, 0.67, 0.69, maho)
    for x in (0.75, 1.4):
        gbox(x - 0.01, -0.27, x + 0.01, 0.27, 0.47, 0.67, maho)
    for k in range(6):                                                                   # sweets inside
        gsph(0.85 + (k % 3) * 0.2, -0.1 + (k // 3) * 0.2, 0.52, 0.05, M((PINK, YELLOW, GREEN, ORANGE, RED, BLUE)[k], 0.3), (1, 1, 0.5))
    # brass till on the corner
    gbox(-0.2, -0.2, 0.2, 0.15, 0.47, 0.62, M(BRASS, 0.3, 0.85), 0.02)
    gbox(-0.18, -0.25, 0.18, -0.12, 0.62, 0.72, M(BRASS, 0.3, 0.85))                       # top sign
    gbox(-0.12, -0.255, 0.12, -0.25, 0.65, 0.7, M(WHITE, 0.4))
    for k in range(12):                                                                  # keys
        gcyl(-0.14 + (k % 4) * 0.09, 0.0 + (k // 4) * 0.05, 0.015, 0.62, 0.64, M(WHITE, 0.3), 8)
    gcyl_x(0.2, 0.3, -0.05, 0.56, 0.015, M(BRASS, 0.3, 0.85), 8)                           # crank
    gsph(0.3, -0.05, 0.56, 0.03, M(BLACK, 0.4))
    # scales and jars on the leg
    gbox(-0.15, 0.55, 0.15, 0.75, 0.47, 0.5, M(BRASS, 0.3, 0.85))
    gcyl(0.0, 0.62, 0.015, 0.5, 0.62, M(BRASS, 0.3, 0.85), 8)
    gcyl_y(0.5, 0.75, 0.0, 0.62, 0.012, M(BRASS, 0.3, 0.85), 8)
    gcyl(0.0, 0.52, 0.08, 0.6, 0.62, M(BRASS, 0.3, 0.85), 16)
    gcyl(0.0, 0.78, 0.06, 0.6, 0.64, M(BRASS, 0.3, 0.85), 16)
    for k, c in enumerate((RED, YELLOW, PINK)):
        y = 0.95 + k * 0.17
        gcyl(0.0, y, 0.07, 0.47, 0.66, M("#e8f4f8", 0.05, 0.1), 16)
        gcyl(0.0, y, 0.06, 0.48, 0.6, M(c, 0.4), 16)
        gcyl(0.0, y, 0.05, 0.66, 0.7, M("#4a2010", 0.3), 16)
    gsph(-0.2, 1.35, 0.49, 0.03, M(BRASS, 0.2, 0.9), (1, 1, 0.6))                          # bell
    gbox(0.15, 1.2, 0.28, 1.4, 0.47, 0.5, M("#2a4a2a", 0.6))                                # ledger


def dinosaur():
    """Long-necked dinosaur skeleton on a museum base, neck curving round the corner."""
    path = corner_path((2.42, 0.0), (0.0, 0.0), 0.45, (0.0, 1.2), 0.06)
    base = M("#4a4d55", 0.6)
    along(path + [(0.0, 1.45)], -0.3, 0.3, 0.0, 0.05, base)
    gbox(-0.3, 1.2, 0.3, 1.44, 0.0, 0.05, base)
    bone = M(BONE, 0.7)
    old = M("#cdbf98", 0.75)
    n = len(path)
    body0 = int(n * 0.18)
    body1 = int(n * 0.45)
    for i in range(n):
        x, y = path[i]
        t = i / (n - 1)                                                                  # 0 tail .. 1 head
        if t < 0.45:
            z = 0.12 + 0.3 * math.sin(t / 0.45 * math.pi / 2)
            r = 0.02 + 0.05 * t / 0.45
        else:
            z = 0.42 - (t - 0.45) * 0.3
            r = 0.07 - (t - 0.45) * 0.08
        gsph(x, y, z, r, bone if i % 2 else old, (1, 1, 0.9))
        if i % 2 == 0:
            gbox(x - 0.01, y - 0.01, x + 0.01, y + 0.01, z, z + r * 2.5, bone)               # neural spines
        if body0 <= i <= body1 and i % 2 == 0:                                            # ribs
            for s in (-1, 1):
                xx, yy = _lateral(path, i, s * 0.18)
                gcyl(xx, yy, 0.012, 0.08, z, bone, 6)
                o = along(path[max(0, i - 1):i + 2], s * 0.02 if s > 0 else -0.18, 0.18 if s > 0 else -0.02,
                          z - 0.012, z + 0.012, bone)
    # hips, pelvis and four legs folded under
    for i, legs in ((body0, True), (body1, False)):
        x, y = path[i]
        gsph(x, y, 0.36 if legs else 0.38, 0.09, old, (1.3, 1.3, 0.7))
        for s in (-1, 1):
            fx, fy = _lateral(path, i, s * 0.24)
            gsph(fx, fy, 0.18, 0.04, old)
            gcyl(fx, fy, 0.025, 0.05, 0.3, bone, 8)
            gbox(fx - 0.06, fy - 0.06, fx + 0.06, fy + 0.06, 0.05, 0.07, old)
    # skull at the end of the neck
    gsph(0.0, 1.3, 0.24, 0.09, M(BONE, 0.65), (1.0, 1.5, 0.8))
    for s in (-1, 1):
        gsph(s * 0.045, 1.27, 0.29, 0.025, M("#3a3024", 0.8))
    gbox(-0.05, 1.32, 0.05, 1.42, 0.17, 0.2, old)
    for j in range(4):
        gcone(-0.04 + j * 0.027, 1.4, 0.008, 0.0, 0.17, 0.22, M(WHITE, 0.4), 6)
    for i in (int(n * 0.1), int(n * 0.33), int(n * 0.7)):                                 # armature stands
        x, y = path[i]
        gcyl(x, y, 0.014, 0.05, 0.35, M(STEEL, 0.3, 0.8), 8)
    gbox(1.6, 0.22, 2.2, 0.3, 0.05, 0.09, M(BRASS, 0.3, 0.85))                              # plaque
    gbox(1.65, 0.23, 2.15, 0.25, 0.09, 0.092, M(BLACK))


def pipe_organ():
    """Church organ: pipe case across the bar, console and bench on the stem."""
    oak = M("#7a4a28", 0.35)
    gold = M(GOLD, 0.25, 0.9)
    gbox(-0.42, -0.42, 2.42, 0.1, 0.0, 0.22, oak, 0.02)                                   # case base
    for k in range(3):
        gbox(-0.38 + k * 0.95, 0.1, 0.5 + k * 0.95, 0.11, 0.04, 0.2, M("#5a3420", 0.35))    # panels
    gbox(-0.44, -0.44, 2.44, 0.12, 0.2, 0.24, M("#5a3420", 0.35))                          # moulding
    n = 23
    for i in range(n):                                                                   # front pipes
        x = -0.35 + i * 2.7 / (n - 1)
        d = abs(i - (n - 1) / 2) / ((n - 1) / 2)
        h = 0.78 - 0.32 * (1 - abs(1 - 2 * ((i % 8) / 7))) * 0.5 - 0.15 * d
        r = 0.045 - 0.012 * d
        gcyl(x, -0.05, r, 0.24, h, M("#d8dce2", 0.15, 0.95), 16)
        gcone(x, -0.05, r, r * 0.4, 0.24, 0.3, M("#d8dce2", 0.15, 0.95), 16)
        gbox(x - r * 0.6, -0.05 + r - 0.002, x + r * 0.6, -0.05 + r + 0.002, 0.33, 0.36, M(BLACK, 0.4))   # mouths
    for i in range(9):                                                                   # back rank
        x = -0.3 + i * 0.33
        gcyl(x, -0.3, 0.035, 0.24, 0.6, M(WOOD_L, 0.4), 12)
    for x in (-0.42, 0.9, 2.38):                                                         # case towers
        gbox(x, -0.42, x + 0.04 if x != 0.9 else x + 0.2, 0.1, 0.24, 0.78, oak)
        gcone(x + (0.1 if x == 0.9 else 0.02), -0.16, 0.06, 0.0, 0.78, 0.86, gold, 4)
    gbox(-0.42, -0.42, 2.42, -0.38, 0.24, 0.78, M("#5a3420", 0.35))                        # back board
    for k in range(5):
        gsph(0.1 + k * 0.45, 0.08, 0.23, 0.02, gold)
    # console on the stem: three manuals, stops, music desk; bench and pedals behind
    gbox(0.6, 0.1, 1.4, 0.55, 0.0, 0.38, oak, 0.02)
    for k in range(3):
        z = 0.38 + k * 0.05
        y = 0.45 - k * 0.07
        gbox(0.66, y - 0.07, 1.34, y, z, z + 0.025, M(WHITE, 0.3))
        for j in range(14):
            gbox(0.68 + j * 0.047, y - 0.07, 0.69 + j * 0.047 + 0.02, y - 0.03, z + 0.025, z + 0.04, M(BLACK, 0.3))
    for s in (-1, 1):                                                                    # stop jambs
        for j in range(8):
            x = 1.0 + s * (0.31 + (j % 2) * 0.04)
            gcyl(x, 0.2 + (j // 2) * 0.07, 0.014, 0.5, 0.56, M((WHITE, RED, BLACK)[j % 3], 0.3), 8)
        gbox(1.0 + s * 0.33 - 0.04, 0.12, 1.0 + s * 0.33 + 0.04, 0.5, 0.38, 0.5, oak)
    gbox(0.75, 0.14, 1.25, 0.18, 0.55, 0.7, oak)                                            # music desk
    gbox(0.8, 0.15, 1.2, 0.2, 0.57, 0.68, M(BONE, 0.7))                                     # sheet music
    gbox(0.6, 0.85, 1.4, 1.42, 0.0, 0.03, M("#5a3420", 0.4))                                 # pedalboard
    for j in range(12):
        gbox(0.65 + j * 0.06, 0.9, 0.69 + j * 0.06, 1.4, 0.03, 0.06, M(WOOD_L if j % 3 else BLACK, 0.3))
    gbox(0.62, 0.65, 1.38, 0.95, 0.32, 0.38, oak, 0.02)                                     # bench
    for x in (0.65, 1.35):
        gbox(x - 0.03, 0.65, x + 0.03, 0.95, 0.0, 0.32, oak)


def _frame2(pts, i):
    """Tangent, horizontal side and up at a 3D path point (grid space)."""
    n = len(pts)
    a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
    T = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    L = math.sqrt(sum(c * c for c in T)) or 1
    T = (T[0] / L, T[1] / L, T[2] / L)
    S = (-T[1], T[0], 0.0)
    Ls = math.hypot(S[0], S[1]) or 1
    S = (S[0] / Ls, S[1] / Ls, 0.0)
    U = (S[1] * T[2] - S[2] * T[1], S[2] * T[0] - S[0] * T[2], S[0] * T[1] - S[1] * T[0])
    if U[2] < 0:
        U = (-U[0], -U[1], -U[2])
    return T, S, U


def _off(p, *terms):
    x, y, z = p
    for v, s in terms:
        x, y, z = x + v[0] * s, y + v[1] * s, z + v[2] * s
    return (x, y, z)


def sea_serpent():
    """Fairground sea serpent arching through a carved S of sea: scales, fin, horned head."""
    ctrl = [(2.4, 0.0), (1.7, 0.02), (1.15, 0.18), (0.95, 0.72), (0.55, 1.0), (-0.4, 1.0)]
    flat = [p[:2] for p in smooth_path([(x, y, 0) for x, y in ctrl], 90)]
    # carved wooden sea: deep blue base, lighter swell, white crests along both edges
    along(flat, -0.38, 0.38, 0.0, 0.05, M("#1f4f80", 0.5))
    along(flat, -0.34, 0.34, 0.05, 0.085, M("#2f6fb0", 0.25))
    for s in (-1, 1):
        crest = [(_lateral(flat, i, s * (0.33 + 0.03 * math.sin(i * 0.9)))) for i in range(len(flat))]
        tube([(x, y, 0.08) for x, y in crest], 0.028, M("#e8f4fa", 0.35), ring=8)
        for i in range(2, len(flat) - 2, 5):
            x, y = _lateral(flat, i, s * 0.3)
            gsph(x, y, 0.09, 0.035, M(WHITE, 0.4), (1.4, 1.4, 0.6))                         # foam curls
    for i in range(4, len(flat) - 4, 9):                                                 # swell ridges
        x, y = flat[i]
        tube([(*_lateral(flat, i, -0.25), 0.085), (x, y, 0.1), (*_lateral(flat, i, 0.25), 0.085)], 0.018,
             M("#4a8ac8", 0.25), ring=8)
    # body: continuous humps; under-water stretches sink into the sea block
    n = 90
    path = []
    for i, (x, y) in enumerate(flat):
        t = i / (len(flat) - 1)
        hump = math.sin(t * math.pi * 3.2 + 0.3)
        z = 0.02 + 0.3 * max(-0.15, hump) if t < 0.92 else 0.12
        path.append((x, y, z))
    rad = [0.035 + 0.06 * min(1.0, (1 - i / (len(path) - 1)) * 3.5) * (0.85 + 0.15 * math.sin(i * 0.3)) for i in range(len(path))]
    rad = [r if i > 4 else r * (0.6 + 0.1 * i) for i, r in enumerate(rad)]
    tube(path[3:], rad[3:], M("#2f9a5a", 0.3), ring=18)
    belly = [_off(p, (_frame2(path, i)[2], -rad[i] * 0.35)) for i, p in enumerate(path)]
    tube(belly[3:], [r * 0.82 for r in rad[3:]], M("#f2d04b", 0.35), ring=14)
    for i in range(4, len(path) - 3):                                                    # scales
        T, S, U = _frame2(path, i)
        if path[i][2] < 0.06:
            continue
        for k, a in enumerate((-0.9, -0.45, 0.0, 0.45, 0.9)):
            if (i + k) % 2:
                continue
            q = _off(path[i], (S, math.sin(a) * rad[i] * 0.98), (U, math.cos(a) * rad[i] * 0.98))
            gsph(q[0], q[1], q[2], rad[i] * 0.28, M(("#258a4c", "#3ab06a")[(i // 2 + k) % 2], 0.3), (1, 1, 0.45))
    for i in range(6, len(path) - 6, 3):                                                 # dorsal fin with webbing
        T, S, U = _frame2(path, i)
        if path[i][2] < 0.1:
            continue
        base = _off(path[i], (U, rad[i] * 0.9))
        tip = _off(base, (U, 0.09 + rad[i] * 0.5), (T, -0.03))
        cone_to(base, tip, 0.012, M(RED, 0.35))
        j = i + 3
        if j < len(path) - 6 and path[j][2] >= 0.1:
            T2, S2, U2 = _frame2(path, j)
            b2 = _off(path[j], (U2, rad[j] * 0.9))
            tube([lerp3(base, tip, 0.55), lerp3(b2, _off(b2, (U2, 0.09 + rad[j] * 0.5)), 0.55)], 0.006,
                 M("#e86a3a", 0.4), ring=6, sz=4.0)
    for i in range(10, len(path) - 10, 1):                                               # foam where it dives
        z0, z1 = path[i - 1][2], path[i][2]
        if (z0 - 0.085) * (z1 - 0.085) < 0:
            o = gtorus(path[i][0], path[i][1], 0.085, rad[i] * 1.25, 0.025, M(WHITE, 0.4), 20)
    # head at the start of the path, rearing up out of the water
    h0 = path[3]
    hx, hy = 2.12, 0.0
    neck = [(h0[0], h0[1], h0[2]), (2.2, 0.0, 0.3), (2.25, 0.0, 0.42)]
    tube(neck, [rad[3], 0.08, 0.075], M("#2f9a5a", 0.3), ring=16)
    head = [(2.2, 0.0, 0.44), (2.28, 0.0, 0.46), (2.36, 0.0, 0.45), (2.42, 0.0, 0.42)]
    tube(head, [0.085, 0.08, 0.06, 0.035], M("#2f9a5a", 0.3), ring=16, sz=0.85)
    jaw = [(2.2, 0.0, 0.39), (2.3, 0.0, 0.35), (2.4, 0.0, 0.33)]
    tube(jaw, [0.06, 0.045, 0.025], M("#f2d04b", 0.35), ring=12, sz=0.6)
    gsph(2.32, 0.0, 0.38, 0.045, M("#a01e2a", 0.5), (1.6, 0.9, 0.5))                       # mouth interior
    for k in range(5):
        for s in (-1, 1):
            x = 2.26 + k * 0.03
            cone_to((x, s * 0.04, 0.42), (x, s * 0.04, 0.38), 0.008, M(WHITE, 0.3))
            cone_to((x, s * 0.03, 0.34), (x, s * 0.03, 0.37), 0.006, M(WHITE, 0.3))
    for s in (-1, 1):
        gsph(2.26, s * 0.065, 0.5, 0.032, M(YELLOW, 0.15, 0, 0.4))                         # eyes
        gsph(2.28, s * 0.07, 0.5, 0.012, M(BLACK, 0.1), (0.5, 1, 1.5))
        gsph(2.255, s * 0.06, 0.525, 0.026, M("#2f9a5a", 0.3), (1.2, 1.1, 0.5))             # brow ridge
        tube([(2.17, s * 0.05, 0.52), (2.08, s * 0.08, 0.6), (2.02, s * 0.12, 0.64), (2.0, s * 0.16, 0.62)],
             [0.022, 0.016, 0.01, 0.002], M(YELLOW, 0.35), ring=8)                           # swept horns
        tube([(2.4, s * 0.025, 0.42), (2.44, s * 0.09, 0.4), (2.4, s * 0.18, 0.33), (2.34, s * 0.24, 0.3)],
             0.005, M("#e86a3a", 0.4), ring=5)                                               # barbels
        for k in range(3):                                                               # cheek frills
            cone_to((2.18, s * 0.06, 0.43 - k * 0.03), (2.08, s * (0.15 + k * 0.02), 0.44 - k * 0.05), 0.012,
                    M(RED, 0.35))
        gsph(2.43, s * 0.018, 0.45, 0.008, M(BLACK))                                        # nostrils
    tube([(2.33, 0.0, 0.36), (2.42, 0.01, 0.35), (2.47, 0.02, 0.33)], 0.007, M(PINK, 0.3), ring=6)   # tongue
    for s in (-1, 1):
        cone_to((2.47, 0.02, 0.33), (2.49, 0.02 + s * 0.025, 0.31), 0.005, M(PINK, 0.3))
    # tail fluke at the far end
    t0 = path[-1]
    for s in (-1, 1):
        o = gprism([(t0[0], t0[1]), (t0[0] - 0.12, t0[1] + s * 0.18), (t0[0] - 0.02, t0[1] + s * 0.08),
                    (t0[0] + 0.02, t0[1])], t0[2] - 0.01, t0[2] + 0.01, M(RED, 0.35))
        for k in range(3):
            tube([(t0[0], t0[1], t0[2] + 0.012), (t0[0] - 0.04 - k * 0.03, t0[1] + s * (0.06 + k * 0.04), t0[2] + 0.012)],
                 0.004, M("#a01e2a", 0.4), ring=5)



def gumball():
    """Gumball machine on a cast stand, globe full of colours."""
    gcyl(0.0, 0.0, 0.3, 0.0, 0.05, M(RED, 0.3, 0.3), 24)
    gcyl(0.0, 0.0, 0.05, 0.05, 0.2, M(RED, 0.3, 0.3), 16)
    for a in range(4):                                                                   # stand feet
        o = gbox(0.0, -0.025, 0.32, 0.025, 0.0, 0.06, M(RED, 0.3, 0.3))
        rot_z(o, a * 90 + 45)
    gbox(-0.15, -0.15, 0.15, 0.15, 0.2, 0.34, M(RED, 0.25, 0.3), 0.03)                      # body
    gcyl_x(0.15, 0.18, 0.0, 0.27, 0.05, chrome(), 20)                                       # coin mech
    o = gbox(0.18, -0.06, 0.2, 0.06, 0.26, 0.28, chrome())
    gbox(0.1, -0.05, 0.16, 0.05, 0.2, 0.24, chrome())                                       # chute flap
    gsph(0.0, 0.0, 0.5, 0.2, M("#e8f6fb", 0.02, 0.1), (1, 1, 1))                            # globe
    for k in range(40):
        a = k * 2.399
        r = 0.16 * math.sqrt((k + 0.5) / 40)
        z = 0.38 + (k % 5) * 0.045
        gsph(math.cos(a) * r, math.sin(a) * r, z, 0.032,
             M((RED, YELLOW, BLUE, GREEN, PINK, ORANGE, WHITE)[k % 7], 0.2))
    gcyl(0.0, 0.0, 0.08, 0.68, 0.72, M(RED, 0.25, 0.3), 20)                                 # lid
    gsph(0.0, 0.0, 0.74, 0.03, chrome())
    gbox(-0.15, 0.15, 0.15, 0.16, 0.23, 0.31, M(WHITE, 0.4))                                # "1p" label
    gsph(0.3, 0.28, 0.03, 0.03, M(BLUE, 0.2))                                               # spilled gumballs
    gsph(0.26, 0.33, 0.03, 0.03, M(YELLOW, 0.2))


def candyfloss():
    """Candy-floss machine: steel bowl, pink cloud, sticks and paper bags."""
    gbox(-0.4, -0.4, 0.4, 0.4, 0.0, 0.3, M(PINK, 0.35), 0.03)                               # cart
    for k in range(4):
        gbox(-0.41, -0.4 + k * 0.2, -0.4, -0.3 + k * 0.2, 0.02, 0.28, M(WHITE, 0.4))         # stripes
    gbox(-0.42, -0.42, 0.42, 0.42, 0.3, 0.33, M(WHITE, 0.3))
    gcyl(0.0, 0.0, 0.28, 0.33, 0.5, M("#c8ccd2", 0.15, 0.9), 32)                            # bowl
    gcyl(0.0, 0.0, 0.25, 0.4, 0.501, M("#9aa0a8", 0.3, 0.8), 32)
    gcyl(0.0, 0.0, 0.06, 0.4, 0.46, M(STEEL, 0.3, 0.8), 16)                                 # spinner head
    for k in range(9):                                                                   # floss cloud
        a = k * 0.7
        gsph(math.cos(a) * 0.12, math.sin(a) * 0.12, 0.5 + (k % 3) * 0.04, 0.12, M("#f8b8d0", 0.95))
    gsph(0.0, 0.0, 0.62, 0.15, M("#f8c8dc", 0.95))
    gcyl(0.25, 0.25, 0.008, 0.5, 0.75, M(WHITE, 0.6), 6)                                    # stick in it
    for k in range(6):                                                                   # stick bundle
        gcyl(-0.3 + k * 0.015, 0.32, 0.006, 0.33, 0.55, M(WHITE, 0.6), 6)
    for k in range(3):                                                                   # bagged floss
        x = 0.28
        y = -0.3 + k * 0.1
        gbox(x - 0.05, y - 0.04, x + 0.05, y + 0.04, 0.33, 0.5, M("#e8f6fb", 0.1, 0, 0.0))
        gsph(x, y, 0.42, 0.04, M(("#f8b8d0", "#b8d8f8", "#f8b8d0")[k], 0.9))
    gbox(-0.42, -0.2, -0.41, 0.2, 0.15, 0.28, M(YELLOW, 0.4))                               # sign


def arcade():
    """Upright arcade cabinet lying on its back: screen, joysticks, marquee."""
    for x in (0.0, 1.0):
        chock(x, -0.36, 0.36)
    body = M(PURPLE, 0.35)
    gbox(-0.42, -0.3, 1.42, 0.3, 0.05, 0.42, body, 0.02)                                    # cabinet
    for y in (-0.31, 0.31):                                                              # side art
        gbox(-0.3, y - 0.005, 1.3, y + 0.005, 0.12, 0.36, M(BLACK, 0.4))
        for k in range(5):
            gsph(-0.1 + k * 0.3, y, 0.24, 0.04, M((YELLOW, PINK, TEAL)[k % 3], 0.3, 0, 0.5), (1, 0.2, 1))
    gbox(1.1, -0.28, 1.4, 0.28, 0.42, 0.46, M(BLACK, 0.3))                                  # marquee
    gbox(1.13, -0.25, 1.37, 0.25, 0.46, 0.47, M(YELLOW, 0.2, 0, 1.0))
    for k in range(5):
        gbox(1.18 + k * 0.0, -0.2 + k * 0.09, 1.32, -0.15 + k * 0.09, 0.47, 0.475, M(RED, 0.3))
    gbox(0.45, -0.27, 1.08, 0.27, 0.42, 0.44, M(BLACK, 0.2))                                # screen bezel
    gbox(0.5, -0.22, 1.03, 0.22, 0.44, 0.445, M("#1a3a5a", 0.1, 0, 0.6))                    # screen glow
    for k in range(8):                                                                   # space invaders
        gbox(0.6 + (k % 4) * 0.11, -0.15 + (k // 4) * 0.12, 0.65 + (k % 4) * 0.11, -0.1 + (k // 4) * 0.12,
             0.445, 0.45, M((GREEN, PINK)[k // 4], 0.3, 0, 1.5))
    gbox(0.1, -0.29, 0.45, 0.29, 0.42, 0.5, M(BLACK, 0.4))                                  # control deck
    for y in (-0.15, 0.15):
        gcyl(0.28, y, 0.012, 0.5, 0.6, M(BLACK, 0.3), 8)                                    # joysticks
        gsph(0.28, y, 0.61, 0.03, M(RED, 0.2))
        for k in range(3):
            gcyl(0.17, y - 0.08 + k * 0.08, 0.022, 0.5, 0.52, M((YELLOW, BLUE, GREEN)[k], 0.2), 12)
    gbox(-0.4, -0.12, 0.05, 0.12, 0.42, 0.43, M(BLACK, 0.3))                                # coin door
    for y in (-0.05, 0.05):
        gbox(-0.2, y - 0.02, -0.15, y + 0.02, 0.43, 0.435, M(ORANGE, 0.2, 0, 1.5))


def dodgem():
    """Dodgem car with rubber bumper, number disc and collector pole."""
    body = M(RED, 0.15, 0.3)
    gprism(rounded_rect(-0.42, -0.38, 0.5, 0.38, 0.2), 0.0, 0.12, M(BLACK, 0.7))           # rubber bumper
    gprism(rounded_rect(-0.38, -0.34, 0.46, 0.34, 0.18), 0.12, 0.34, body)
    gprism(rounded_rect(-0.3, -0.26, 0.2, 0.26, 0.1), 0.25, 0.36, M(BLACK, 0.6))          # seat well
    gbox(-0.3, -0.24, -0.15, 0.24, 0.3, 0.5, M(BLACK, 0.6), 0.03)                           # seat back
    gcyl(0.2, 0.0, 0.02, 0.34, 0.44, M(BLACK, 0.4))                                         # steering column
    gtorus(0.22, 0.0, 0.45, 0.09, 0.015, M(BLACK, 0.4), 20)
    for y in (-0.35, 0.35):                                                              # chrome trims
        gbox(-0.2, y - 0.01, 0.35, y + 0.01, 0.26, 0.3, chrome())
    gcyl(0.35, 0.0, 0.08, 0.34, 0.36, M(YELLOW, 0.3, 0, 0.6), 20)                           # number disc
    gbox(0.3, -0.02, 0.4, 0.02, 0.36, 0.365, M(BLACK))
    gsph(0.45, 0.0, 0.25, 0.04, M(WHITE, 0.1, 0, 1.5))                                      # headlamp
    # collector pole and spark brush, upright behind the seat
    gcyl(-0.33, 0.0, 0.022, 0.3, 0.76, M(GREY, 0.3, 0.7), 10)
    gtorus(-0.33, 0.0, 0.45, 0.04, 0.012, M(RED, 0.4), 12)
    gtorus(-0.33, 0.0, 0.5, 0.04, 0.012, M(RED, 0.4), 12)
    gbox(-0.4, -0.06, -0.26, 0.06, 0.72, 0.78, M(STEEL, 0.3, 0.8))
    for k in range(5):
        gcyl(-0.38 + k * 0.03, 0.0, 0.005, 0.78, 0.8, M(BRASS, 0.3, 0.8), 6)


def bowling_lane():
    """Section of bowling lane: maple boards, arrows, gutters, pins and a ball."""
    gbox(-0.42, -0.42, 2.42, 0.42, 0.0, 0.05, M(STEEL, 0.6))                                # base
    for k in range(14):                                                                  # boards
        y = -0.3 + k * 0.6 / 14
        gbox(-0.42, y, 2.42, y + 0.6 / 14 - 0.003, 0.05, 0.08, M(("#d8b47a", "#e0c08a", "#cca870")[k % 3], 0.15))
    for s in (-1, 1):                                                                    # gutters
        gcyl_x(-0.42, 2.42, s * 0.36, 0.1, 0.06, M(BLACK, 0.4), 16)
        gbox(-0.42, s * 0.42 - 0.01, 2.42, s * 0.42 + 0.01, 0.05, 0.16, M(GREY, 0.3, 0.6))
    for k in range(5):                                                                   # arrows
        y = -0.24 + k * 0.12
        gprism([(0.5, y), (0.62, y - 0.025), (0.62, y + 0.025)], 0.08, 0.082, M("#6a3a1a", 0.3))
        gsph(0.0, y, 0.08, 0.012, M("#6a3a1a", 0.3), (1, 1, 0.2))
    gbox(-0.42, -0.3, -0.38, 0.3, 0.08, 0.082, M(BLACK))                                    # foul line
    rows = [(1.7, [0.0]), (1.85, [-0.07, 0.07]), (2.0, [-0.14, 0.0, 0.14]), (2.15, [-0.21, -0.07, 0.07, 0.21])]
    for x, ys in rows:                                                                   # pins
        for y in ys:
            gsph(x, y, 0.12, 0.035, M(WHITE, 0.2), (1, 1, 1.3))
            gcyl(x, y, 0.02, 0.15, 0.2, M(WHITE, 0.2), 12)
            gsph(x, y, 0.22, 0.025, M(WHITE, 0.2))
            gcyl(x, y, 0.022, 0.17, 0.185, M(RED, 0.3), 12)
    gbox(2.3, -0.42, 2.42, 0.42, 0.05, 0.4, M(BLACK, 0.6))                                  # pit curtain
    gsph(0.9, 0.05, 0.16, 0.08, M(PURPLE, 0.05, 0.3))                                       # ball
    for k in range(3):
        gsph(0.93 + k * 0.0, 0.02 + k * 0.025, 0.235, 0.012, M(BLACK))
    gbox(-0.3, 0.42, 0.2, 0.44, 0.05, 0.3, M(NAVY, 0.4))                                    # score sign


def rocket_ride():
    """Coin-operated rocket ride on its side: fins, porthole seat, chequered nose."""
    body = M(WHITE, 0.25)
    for x in (0.1, 1.8):
        chock(x, -0.35, 0.35)
    gcyl_x(-0.25, 1.85, 0.0, 0.32, 0.27, body, 32)
    o = gcone(0, 0, 0.27, 0.02, -0.28, 0.28, M(RED, 0.25), 32)
    spin(o, (0, math.pi / 2, 0), (0, 0, 0)); move(o, (2.13, 0, 0.32))
    for k in range(8):                                                                   # chequers on nose
        gbox(1.9 + (k % 2) * 0.07, -0.18 + (k // 2) * 0.09, 1.95 + (k % 2) * 0.07, -0.12 + (k // 2) * 0.09,
             0.56, 0.57, M(WHITE if k % 2 else BLACK, 0.3))
    for x in (0.2, 0.9, 1.6):
        gcyl_x(x, x + 0.03, 0.0, 0.32, 0.275, M(BLUE, 0.3), 32)                             # bands
    for a in range(3):                                                                   # fins
        o = gprism([(-0.42, -0.01), (0.25, -0.01), (0.25, 0.01), (-0.42, 0.01)], 0.32, 0.72, M(RED, 0.25))
        spin(o, (a * math.tau / 3 + 0.2, 0, 0), (0, 0, 0.32))
    gcyl_x(-0.42, -0.25, 0.0, 0.32, 0.12, M(STEEL, 0.3, 0.8), 20)                           # nozzle
    gcyl_x(-0.44, -0.42, 0.0, 0.32, 0.08, M(ORANGE, 0.2, 0, 1.5), 20)
    gbox(0.6, -0.2, 1.2, 0.2, 0.56, 0.6, M(BLACK, 0.5))                                     # cockpit opening
    gbox(0.65, -0.16, 0.9, 0.16, 0.5, 0.58, M(RED, 0.6), 0.02)                               # seat
    gtorus(1.05, 0.0, 0.62, 0.06, 0.012, M(YELLOW, 0.4), 16)                                 # wheel
    for x in (0.4, 1.4):
        gcyl(x, 0.0, 0.07, 0.58, 0.6, M(BRASS, 0.3, 0.8), 20)                                # portholes
        gcyl(x, 0.0, 0.05, 0.6, 0.605, M("#5a8aa0", 0.05, 0.3), 20)
    gbox(0.0, 0.26, 0.3, 0.3, 0.2, 0.36, M(YELLOW, 0.4))                                    # coin box
    gbox(0.1, 0.3, 0.2, 0.305, 0.27, 0.3, M(BLACK))


def corner_bar():
    """Corner bar round the L: padded front, beer pumps, optics, stools tucked in."""
    path = corner_path((1.45, -0.1), (-0.1, -0.1), 0.3, (-0.1, 1.45), 0.08)
    along(path, -0.22, 0.22, 0.0, 0.42, M("#3a2a20", 0.4))                                # bar body
    along(path, 0.2, 0.24, 0.05, 0.4, M(VELVET, 0.6))                                    # padded front
    for i in range(0, len(path) - 1, 3):
        along(path[i:i + 2], 0.235, 0.245, 0.08, 0.38, M("#6a1a22", 0.6))                  # buttons
    along(path, -0.26, 0.28, 0.42, 0.47, M("#5a2a14", 0.15))                              # top
    along(path, 0.24, 0.3, 0.1, 0.13, M(BRASS, 0.25, 0.9))                                # foot rail
    # behind the bar: back shelf with bottles along the outside edge
    back = corner_path((1.45, -0.38), (-0.38, -0.38), 0.15, (-0.38, 1.45), 0.08)
    along(back, -0.05, 0.05, 0.0, 0.62, M("#3a2a20", 0.4))
    cols = ["#2f5a3a", "#8a4a1a", "#c8a040", "#3a3d6a", "#e8e6e0", "#8a1a2a"]
    for i in range(1, len(back) - 1, 2):
        x, y = _lateral(back, i, 0.1)
        gcyl(x, y, 0.03, 0.62 - 0.17, 0.62, M(cols[i % 6], 0.1, 0.2), 10)
        gcyl(x, y, 0.012, 0.62, 0.68, M(cols[i % 6], 0.1, 0.2), 8)
    # pumps and taps along the bar top
    for i in range(3, len(path) - 2, 6):
        x, y = path[i]
        gcyl(x, y, 0.025, 0.47, 0.6, M(BRASS, 0.25, 0.9), 12)
        gcyl(x, y, 0.018, 0.6, 0.72, M((BLACK, "#e8dcc0", RED)[i % 3], 0.3), 10)
    for i in (6, 20):                                                                    # pint glasses
        x, y = _lateral(path, i, 0.12)
        gcyl(x, y, 0.035, 0.47, 0.58, M("#c87a2a", 0.05, 0.1), 12)
        gcyl(x, y, 0.036, 0.56, 0.58, M(WHITE, 0.6), 12)
    gbox(0.15, -0.05, 0.35, 0.05, 0.47, 0.49, M("#e8e0d0", 0.6))                             # bar towel
    for i in (5, 15, 26):                                                                # stools
        x, y = _lateral(path, i, 0.38)
        gcyl(x, y, 0.015, 0.0, 0.3, chrome(), 8)
        gcyl(x, y, 0.08, 0.3, 0.34, M(VELVET, 0.6), 16)
        gtorus(x, y, 0.12, 0.05, 0.008, chrome(), 12)


def quarter_pipe():
    """Corner quarter-pipe skate ramp: one smooth curved transition wrapping the L, coping and deck."""
    R = 0.58
    deck = [(x, y, 0.0) for x, y in corner_path((1.45, -0.3), (-0.3, -0.3), 0.72, (-0.3, 1.45), 0.04)]
    curve = [(-R + R * math.cos(a), R - R * math.sin(a)) for a in [k * (math.pi / 2) / 14 for k in range(15)]]
    sweep(deck, [(0.0, 0.0)] + list(reversed(curve)), M("#3a6ab0", 0.45), sharp=50)   # transition
    sweep(deck, rect_prof(-0.002, 0.15, 0.0, R + 0.03), M(WOOD, 0.7))                    # deck block
    sweep(deck, rect_prof(-0.002, 0.16, R + 0.03, R + 0.05), M(WOOD_L, 0.6))             # deck top
    sweep(deck, circle_prof(-0.004, R + 0.03, 0.018, 8), M("#c8ccd2", 0.2, 0.6))          # coping pipe
    sweep(deck, rect_prof(-R - 0.08, -R + 0.06, 0.0, 0.006), M(GREY, 0.3, 0.6))           # kicker plate
    for i in range(10, len(deck) - 5, 12):                                              # ply seams
        pts = []
        for u, v in curve[::2]:
            x, y = _lateral([p[:2] for p in deck], i, u - 0.003)
            pts.append((x, y, v + 0.004))
        if len(pts) > 2:
            sweep(pts, rect_prof(-0.006, 0.006, -0.002, 0.002), M("#2f5690", 0.5), caps=False)
    # fill the outer corner of the deck
    cx, cy, r2 = -0.3 + 0.72, -0.3 + 0.72, 0.72 + 0.15
    arc = [(cx - math.cos(a) * r2, cy - math.sin(a) * r2) for a in [k * (math.pi / 2) / 10 for k in range(11)]]
    corner = [(-0.45, -0.45), (cx, -0.45)] + [arc[k] for k in range(10, -1, -1)][1:-1] + [(-0.45, cy)]
    gprism(list(reversed(corner)), 0.0, R + 0.03, M(WOOD, 0.7))
    gprism(list(reversed(corner)), R + 0.03, R + 0.05, M(WOOD_L, 0.6))
    for i, c in ((6, YELLOW), (18, PINK), (40, GREEN)):                                 # stickers on the back
        x, y = _lateral([p[:2] for p in deck], i, 0.155)
        gbox(x - 0.06, y - 0.005, x + 0.06, y + 0.005, 0.25, 0.38, M(c, 0.4))
    # skateboard and helmet on the flat
    gprism(rounded_rect(0.95, 0.75, 1.4, 0.9, 0.07), 0.05, 0.065, M(BLACK, 0.5))
    gprism(rounded_rect(0.97, 0.77, 1.38, 0.88, 0.06), 0.065, 0.068, M("#e05a3a", 0.4))
    for x in (1.03, 1.32):
        gbox(x - 0.015, 0.77, x + 0.015, 0.88, 0.035, 0.05, M("#c8ccd2", 0.3, 0.6))      # trucks
        for y in (0.76, 0.89):
            gcyl(x, y, 0.024, 0.0, 0.048, M(YELLOW, 0.4), 12)
    gsph(0.75, 1.15, 0.0, 0.1, M(RED, 0.2), (1, 1.1, 0.9))
    gbox(0.73, 1.08, 0.77, 1.22, 0.0, 0.03, M(BLACK, 0.5))


def inflatable_snake():
    """Giant vinyl pool snake: banded, seamed, big cartoon eyes, forked tongue, pump."""
    ctrl = [(-0.38, -0.08, 0), (0.5, 0.16, 0), (1.5, -0.15, 0), (2.45, 0.14, 0), (3.0, 0.0, 0)]
    path2 = [p[:2] for p in smooth_path(ctrl, 80)]
    n = len(path2)
    rad = [0.03 + 0.14 * math.sin(min(1.0, (i / (n - 1)) * 1.8) * math.pi / 2) for i in range(n)]
    rad = [r * (1 - 0.15 * max(0.0, (i / (n - 1) - 0.88) / 0.12)) for i, r in enumerate(rad)]
    sz = 0.82
    path = [(x, y, rad[i] * sz) for i, (x, y) in enumerate(path2)]
    band = 8
    for b in range(0, n - 1, band):                                                     # vinyl bands
        seg = slice(b, min(n, b + band + 1))
        col = (GREEN, "#f2d04b")[(b // band) % 2]
        tube(path[seg], rad[seg], M(col, 0.12, 0.05), ring=20, sz=sz, cap=False)
        if b:
            T, S, U = _frame2(path, b)
    tube([(p[0], p[1], p[2] + rad[i] * sz * 0.99) for i, p in enumerate(path)][2:-2], 0.006, M("#f8f6ee", 0.3), ring=6)  # top seam
    for i in range(4, n - 6, 4):                                                         # printed diamonds
        T, S, U = _frame2(path, i)
        for s in (-1, 1):
            q = _off(path[i], (S, s * rad[i] * 0.55), (U, rad[i] * sz * 0.78))
            o = gsph(q[0], q[1], q[2], rad[i] * 0.22, M(("#1f6a3a", "#d07a1a")[(i // band) % 2], 0.15), (1.3, 1.3, 0.4))
        q = _off(path[i + 2], (U, rad[i] * sz * 0.98))
        gsph(q[0], q[1], q[2], rad[i] * 0.12, M(WHITE, 0.2, 0, 0.0), (1.6, 1, 0.3))      # shine spots
    hl = [_off(p, (_frame2(path, i)[1], rad[i] * 0.45), (_frame2(path, i)[2], rad[i] * sz * 0.86))
          for i, p in enumerate(path)][6:-4]
    tube(hl, [0.012] * len(hl), M(WHITE, 0.05, 0, 0.3), ring=6)
    # head: lofted, smiling
    h = path[-1]
    head = [(h[0] - 0.05, h[1], 0.15), (h[0] + 0.08, h[1], 0.17), (h[0] + 0.22, h[1], 0.165),
            (h[0] + 0.34, h[1], 0.14), (h[0] + 0.41, h[1], 0.1)]
    tube(head, [0.17, 0.2, 0.19, 0.14, 0.05], M(GREEN, 0.12, 0.05), ring=24, sz=0.72)
    for s in (-1, 1):
        ex, ey, ez = h[0] + 0.12, h[1] + s * 0.11, 0.3
        gsph(ex, ey, ez, 0.075, M(WHITE, 0.1))                                            # eye bulbs
        gsph(ex + 0.05, ey + s * 0.01, ez + 0.005, 0.04, M(BLACK, 0.05))
        gsph(ex + 0.075, ey - s * 0.005, ez + 0.03, 0.014, M(WHITE, 0.05, 0, 0.5))
        tube([(ex - 0.04, ey - s * 0.05, ez + 0.07), (ex + 0.02, ey, ez + 0.085), (ex + 0.07, ey + s * 0.04, ez + 0.06)],
             0.008, M("#1f6a3a", 0.2), ring=6)                                            # eyebrows
        gsph(h[0] + 0.39, h[1] + s * 0.03, 0.15, 0.012, M("#1f6a3a", 0.2))                 # nostrils
        gsph(h[0] + 0.25, h[1] + s * 0.14, 0.15, 0.035, M(PINK, 0.3), (1.3, 0.5, 0.8))      # cheeks
    smile = [(h[0] + 0.14, h[1] - 0.15, 0.1), (h[0] + 0.3, h[1] - 0.1, 0.08), (h[0] + 0.38, h[1], 0.075),
             (h[0] + 0.3, h[1] + 0.1, 0.08), (h[0] + 0.14, h[1] + 0.15, 0.1)]
    tube(smile, 0.008, M("#1f4a2a", 0.3), ring=6)
    tongue = [(h[0] + 0.38, h[1], 0.07), (h[0] + 0.45, h[1] + 0.01, 0.045), (h[0] + 0.5, h[1] + 0.0, 0.02)]
    tube(tongue, 0.014, M(RED, 0.2), ring=8, sz=0.4)
    for s in (-1, 1):
        cone_to((h[0] + 0.5, h[1], 0.02), (h[0] + 0.55, h[1] + s * 0.035, 0.012), 0.012, M(RED, 0.2))
    # valve, pump and hose
    v = path[3]
    gcyl(v[0], v[1] - 0.02, 0.02, v[2], v[2] + 0.05, M(WHITE, 0.2), 12)
    gcyl(v[0], v[1] - 0.02, 0.026, v[2] + 0.05, v[2] + 0.06, M("#3a6ab0", 0.3), 12)
    gbox(1.05, 0.3, 1.35, 0.42, 0.0, 0.03, M(BLACK, 0.6), 0.01)                               # foot pump
    gprism(rounded_rect(1.08, 0.31, 1.32, 0.41, 0.04), 0.03, 0.09, M(BLUE, 0.3))
    for k in range(3):
        gbox(1.1 + k * 0.08, 0.31, 1.13 + k * 0.08, 0.41, 0.09, 0.095, M(BLACK, 0.6))
    tube([(1.05, 0.36, 0.04), (0.6, 0.38, 0.02), (0.1, 0.36, 0.03), (v[0], v[1] + 0.05, 0.04)], 0.012,
         M(BLACK, 0.4), ring=6)



def coaster_car():
    """Roller-coaster cars on a curved section of track along the L."""
    path = corner_path((2.42, 0.0), (0.0, 0.0), 0.5, (0.0, 1.42), 0.06)
    n = len(path)
    for s in (-1, 1):
        along(path, s * 0.22 - 0.03, s * 0.22 + 0.03, 0.12, 0.17, M(RED, 0.3, 0.5))          # rails
    for i in range(0, n, 4):                                                             # sleepers
        along(path[i:i + 2], -0.3, 0.3, 0.08, 0.12, M(GREY, 0.4, 0.6), shrink=0.0)
        x, y = path[i]
        gcyl(x, y, 0.03, 0.0, 0.08, M(GREY, 0.4, 0.6), 8)
    along(path, -0.05, 0.05, 0.06, 0.1, M(STEEL, 0.4, 0.6))                              # spine
    # three cars following the bend
    for c, (i0, col) in enumerate(((2, BLUE), (int(n * 0.45), YELLOW), (n - 12, RED))):
        seg = path[i0:i0 + 10]
        along(seg, -0.26, 0.26, 0.17, 0.34, M(col, 0.2, 0.2), bevel=0.0)
        along(seg, -0.2, 0.2, 0.34, 0.36, M(BLACK, 0.6))
        x, y = seg[0]
        x2, y2 = seg[-1]
        for k, (xx, yy) in enumerate(((x, y), (x2, y2))):
            gsph(xx, yy, 0.3, 0.1, M(col, 0.2, 0.2), (1, 1, 0.6))
        for kk in (2, 6):                                                                # seats, lap bars
            xx, yy = seg[kk]
            gsph(xx, yy, 0.38, 0.09, M(BLACK, 0.5), (1, 1.6, 0.5))
            gcyl(xx, yy, 0.012, 0.36, 0.48, M(YELLOW, 0.3, 0.5), 8)
        for s in (-1, 1):                                                                # wheels
            for kk in (1, 8):
                xx, yy = _lateral(seg, kk, s * 0.22)
                gsph(xx, yy, 0.15, 0.05, M(GREY, 0.3, 0.8))
    gsph(2.35, 0.0, 0.45, 0.06, M(WHITE, 0.2, 0, 1.5))                                     # headlamp


def kiddie_jet():
    """Kiddie-ride jet: wings across the bar, nose into the stem, swivel base."""
    body = M(TEAL, 0.25, 0.2)
    gcyl(1.0, 0.1, 0.3, 0.0, 0.06, M(STEEL, 0.4, 0.6), 32)                                  # base
    gcyl(1.0, 0.1, 0.06, 0.06, 0.22, chrome(), 16)
    gsph(1.0, 0.15, 0.34, 0.2, body, (1.0, 4.0, 0.75))                                       # fuselage along y
    gsph(1.0, 0.62, 0.42, 0.12, M("#bfe4f0", 0.05, 0.3), (1.0, 1.8, 0.7))                   # nose glass
    o = gcone(0, 0, 0.13, 0.02, -0.2, 0.2, M(RED, 0.3), 20)
    spin(o, (math.pi / 2, 0, 0), (0, 0, 0)); move(o, (1.0, -1.08, 0.34))
    for s in (-1, 1):                                                                    # wings across the bar
        gprism([(1.0, -0.1), (1.0 + s * 1.42, -0.25), (1.0 + s * 1.42, -0.05), (1.0, 0.3)], 0.28, 0.34, M(YELLOW, 0.3))
        gbox(1.0 + s * 1.3 - 0.08, -0.26, 1.0 + s * 1.3 + 0.08, -0.04, 0.34, 0.4, M(RED, 0.3))   # wingtip pods
        gsph(1.0 + s * 1.3, -0.15, 0.37, 0.04, M((RED, GREEN)[s > 0], 0.2, 0, 1.5))         # nav lights
        gcyl(1.0 + s * 0.7, -0.12, 0.08, 0.34, 0.36, M(WHITE, 0.4), 20)                      # star roundel
        gcyl(1.0 + s * 0.7, -0.12, 0.05, 0.36, 0.37, M(BLUE, 0.4), 20)
        gcyl_y(-0.05, 0.3, 1.0 + s * 0.4, 0.3, 0.06, M(GREY, 0.3, 0.7), 16)                  # engines
        gcyl_y(-0.1, -0.05, 1.0 + s * 0.4, 0.3, 0.045, M(ORANGE, 0.2, 0, 1.2), 16)
    gprism([(0.98, -0.45), (1.02, -0.45), (1.02, -0.15), (0.98, -0.15)], 0.4, 0.7, body)   # tail fin
    gbox(0.98, -0.45, 1.02, -0.15, 0.4, 0.7, body)
    for s in (-1, 1):
        gprism([(1.0, -0.45), (1.0 + s * 0.35, -0.45), (1.0 + s * 0.3, -0.3), (1.0, -0.25)], 0.36, 0.4, body)
    gbox(0.88, 0.2, 1.12, 0.55, 0.48, 0.52, M(BLACK, 0.5))                                  # cockpit
    gbox(0.9, 0.25, 1.1, 0.4, 0.4, 0.56, M(RED, 0.5), 0.02)                                 # seat
    gtorus(1.0, 0.55, 0.58, 0.06, 0.012, M(BLACK, 0.4), 16)                                 # yoke
    gbox(0.88, 0.15, 1.12, 0.2, 0.48, 0.56, M(YELLOW, 0.4))                                 # coin slot
    gcyl(1.0, 1.4, 0.03, 0.0, 0.06, M(BLACK, 0.6))


def bouncy_castle():
    """Deflated-ish bouncy castle: turrets, crenellations, bouncing floor."""
    floor = M(BLUE, 0.2)
    gprism(rounded_rect(-0.44, -0.44, 1.44, 1.44, 0.1), 0.0, 0.14, floor)
    for k in range(5):
        gcyl_x(-0.38, 1.38, -0.3 + k * 0.4, 0.14, 0.04, M("#4a8ae0", 0.2), 12)              # air cells
    wall = M(RED, 0.2)
    for x0, y0, x1, y1 in ((-0.44, -0.44, 1.44, -0.3), (-0.44, -0.44, -0.3, 1.44), (1.3, -0.44, 1.44, 1.44)):
        gbox(x0, y0, x1, y1, 0.14, 0.45, wall, 0.06)
        n = int(max(x1 - x0, y1 - y0) / 0.2)
        for k in range(n):                                                               # crenellations
            if x1 - x0 > y1 - y0:
                gbox(x0 + k * 0.2 + 0.03, y0, x0 + k * 0.2 + 0.13, y1, 0.45, 0.53, M(YELLOW, 0.2), 0.03)
            else:
                gbox(x0, y0 + k * 0.2 + 0.03, x1, y0 + k * 0.2 + 0.13, 0.45, 0.53, M(YELLOW, 0.2), 0.03)
    for x, y in ((-0.35, -0.35), (1.35, -0.35), (-0.35, 1.35), (1.35, 1.35)):             # turrets
        gcyl(x, y, 0.13, 0.14, 0.62, M(YELLOW, 0.2), 20)
        gsph(x, y, 0.62, 0.13, M(RED, 0.2), (1, 1, 0.4))
        gcone(x, y, 0.1, 0.0, 0.62, 0.8, M(GREEN, 0.2), 16)
        gsph(x, y, 0.8, 0.025, M(YELLOW, 0.2))
    gbox(0.2, 1.3, 0.8, 1.44, 0.14, 0.2, M(RED, 0.2), 0.04)                                 # front step
    gbox(0.25, -0.31, 0.75, -0.29, 0.25, 0.42, M(WHITE, 0.3))                               # "BOUNCE" panel
    for k in range(5):
        gsph(0.3 + k * 0.1, -0.28, 0.33, 0.03, M((RED, BLUE, GREEN, YELLOW, PINK)[k], 0.2))
    gcyl(1.25, 1.25, 0.1, 0.0, 0.18, M(STEEL, 0.4, 0.6), 16)                                # blower
    for k in range(3):                                                                   # balls
        gsph(0.3 + k * 0.3, 0.5 + (k % 2) * 0.3, 0.2, 0.06, M((PINK, GREEN, ORANGE)[k], 0.2))


def teacup():
    """Giant spinning teacup ride car with saucer, bench and wheel."""
    gcyl(0.5, 0.5, 0.9, 0.0, 0.08, M(WHITE, 0.2), 48)                                       # saucer
    gtorus(0.5, 0.5, 0.08, 0.86, 0.04, M(PINK, 0.25), 48)
    for k in range(12):
        a = k * math.tau / 12
        gsph(0.5 + math.cos(a) * 0.82, 0.5 + math.sin(a) * 0.82, 0.1, 0.03, M(GOLD, 0.3, 0.8))
    cup = M(PINK, 0.2)
    gcone(0.5, 0.5, 0.48, 0.66, 0.08, 0.62, cup, 48)                                        # cup wall
    gtorus(0.5, 0.5, 0.62, 0.66, 0.035, M(GOLD, 0.25, 0.9), 48)                             # gold rim
    gcyl(0.5, 0.5, 0.6, 0.3, 0.32, M("#c85a8a", 0.3), 48)                                   # floor inside
    for k in range(10):                                                                  # painted flowers
        a = k * math.tau / 10
        x, y = 0.5 + math.cos(a) * 0.59, 0.5 + math.sin(a) * 0.59
        gsph(x, y, 0.38, 0.05, M((WHITE, YELLOW)[k % 2], 0.4), (1, 1, 1))
    o = gtorus(0, 0, 0, 0.15, 0.04, cup, 20)                                               # handle
    spin(o, (math.pi / 2, 0, 0), (0, 0, 0)); move(o, (1.2, -0.5, 0.38))
    gcyl(0.5, 0.5, 0.06, 0.32, 0.42, M(STEEL, 0.3, 0.8), 16)                                # wheel column
    gtorus(0.5, 0.5, 0.46, 0.18, 0.02, M(GOLD, 0.3, 0.8), 24)                               # spin wheel
    for a in range(4):
        o = gbox(0.5 - 0.17, 0.49, 0.5 + 0.17, 0.51, 0.45, 0.47, M(GOLD, 0.3, 0.8))
        rot_z(o, a * 45)
    path = [(0.5 + math.cos(a) * 0.48, 0.5 + math.sin(a) * 0.48) for a in [math.pi * 0.2 + i * 0.2 for i in range(9)]]
    along(path, -0.06, 0.12, 0.32, 0.45, M(VELVET, 0.6))                                   # curved bench
    along(path, -0.13, -0.06, 0.32, 0.58, M(VELVET, 0.6))


def water_slide():
    """S-bend water-slide flume on legs, one smooth trough down to the splash pool."""
    ctrl = [(2.15, 0.0, 0.66), (1.6, 0.0, 0.58), (1.12, 0.22, 0.46), (0.95, 0.75, 0.33), (0.5, 1.0, 0.22),
            (0.05, 1.0, 0.17), (-0.15, 1.0, 0.16)]
    path = smooth_path(ctrl, 90)
    flat = [p[:2] for p in path]
    lift = [(x, y, z - 0.05) for x, y, z in path]
    sweep(lift, trough_prof(0.17, 0.15, 0.03, 12), M(YELLOW, 0.2))                       # flume
    sweep(lift, rect_prof(-0.13, 0.13, 0.012, 0.03), M("#7fd0f0", 0.05, 0.1))            # running water
    for s in (-1, 1):
        sweep(lift, circle_prof(s * 0.185, 0.15, 0.022, 10), M(ORANGE, 0.2))              # rolled rims
    for i in range(6, len(path) - 6, 12):                                                # flange joints
        sweep(lift[i:i + 2], trough_prof(0.205, 0.17, 0.012, 12), M(WHITE, 0.3))
    for i in range(5, len(path) - 4, 11):                                                # legs and cross bars
        z = path[i][2] - 0.09
        pts = [_lateral(flat, i, s * 0.15) for s in (-1, 1)]
        for x, y in pts:
            gcyl(x, y, 0.018, 0.0, z, M(WHITE, 0.3, 0.3), 8)
            gcyl(x, y, 0.03, 0.0, 0.015, M(GREY, 0.3, 0.6), 10)
        (x0, y0), (x1, y1) = pts
        o = gcyl_x(-0.15, 0.15, 0.0, 0.0, 0.012, M(WHITE, 0.3, 0.3), 6)
        rot_z(o, math.degrees(math.atan2(y1 - y0, x1 - x0)))
        move(o, ((x0 + x1) / 2, -(y0 + y1) / 2, z))
    gprism(rounded_rect(-0.44, 0.58, 0.32, 1.44, 0.2), 0.0, 0.14, M(BLUE, 0.25))           # splash pool
    gprism(rounded_rect(-0.38, 0.64, 0.26, 1.38, 0.16), 0.13, 0.135, M("#5fc4d8", 0.05, 0.1))
    gtorus(-0.06, 1.01, 0.14, 0.24, 0.03, M(WHITE, 0.3), 40)                               # pool rim lip
    for k in range(5):
        gsph(-0.22 + k * 0.05, 1.0 + (k % 2) * 0.06 - 0.03, 0.14, 0.035, M(WHITE, 0.4), (1.4, 1.4, 0.4))   # splash
    # platform and ladder at the top
    gbox(2.12, -0.42, 2.45, 0.42, 0.6, 0.64, M(WHITE, 0.3), 0.01)
    for x, y in ((2.16, -0.4), (2.42, -0.4), (2.16, 0.4), (2.42, 0.4)):
        gcyl(x, y, 0.02, 0.0, 0.78, M(WHITE, 0.3, 0.3), 8)
    for y in (-0.4, 0.4):
        gcyl_x(2.16, 2.42, y, 0.76, 0.015, M(RED, 0.3), 8)
    gcyl_y(-0.4, 0.4, 2.42, 0.76, 0.015, M(RED, 0.3), 8)
    for k in range(6):
        gcyl_y(-0.12, 0.12, 2.44, 0.08 + k * 0.1, 0.01, M(WHITE, 0.3, 0.3), 6)
    gtorus(1.35, 0.06, 0.6, 0.07, 0.025, M(PINK, 0.3), 20)                                 # rubber ring


def dragon_costume():
    """Lion-dance dragon costume on its poles, swagged fabric snaking through the S."""
    ctrl = [(2.15, 0.0, 0.0), (1.6, 0.03, 0.0), (1.1, 0.2, 0.0), (0.95, 0.72, 0.0), (0.5, 1.0, 0.0), (-0.38, 1.0, 0.0)]
    flat = [p[:2] for p in smooth_path(ctrl, 96)]
    n = len(flat)
    poles = list(range(6, n - 4, 15))
    # fabric sags between the poles
    path = []
    for i, (x, y) in enumerate(flat):
        d = min(abs(i - p) for p in poles)
        path.append((x, y, 0.36 - 0.045 * math.sin(min(1.0, d / 7.5) * math.pi / 2) - 0.08 * max(0, (i / n - 0.85) / 0.15)))
    rad = [0.15 * (1 - 0.55 * max(0.0, (i / (n - 1) - 0.75) / 0.25)) for i in range(n)]
    tube(path, rad, M(RED, 0.65), ring=20, sz=1.15)
    for i in range(0, n, 2):                                                              # gold scale rows
        T, S, U = _frame2(path, i)
        for k, a in enumerate((-1.2, -0.75, -0.3, 0.15, 0.6, 1.05)):
            if (i // 2 + k) % 2:
                continue
            for s in (-1, 1):
                q = _off(path[i], (S, s * math.cos(a) * rad[i] * 1.01), (U, math.sin(a) * rad[i] * 1.16))
                gsph(q[0], q[1], q[2], rad[i] * 0.16, M(GOLD, 0.3, 0.7), (1, 1, 0.5))
    for i in range(0, n - 1, 6):                                                          # hoop bands
        T, S, U = _frame2(path, i)
        tube([path[i], _off(path[i], (T, 0.015))], rad[i] * 1.04, M("#e8b030", 0.3, 0.6), ring=20, sz=1.15)
    for i in range(1, n - 1):                                                             # fringe skirt
        T, S, U = _frame2(path, i)
        for s in (-1, 1):
            if (i + (s > 0)) % 2:
                continue
            q = _off(path[i], (S, s * rad[i] * 0.95), (U, -rad[i] * 0.5))
            cone_to(q, _off(q, (U, -0.09 - 0.02 * math.sin(i)), (S, s * 0.015)), 0.008, M(("#f2f0e0", "#f28a2a")[i % 4 < 2], 0.8))
    for i in range(1, n - 3, 2):                                                          # fur crest
        T, S, U = _frame2(path, i)
        q = _off(path[i], (U, rad[i] * 1.12))
        gsph(q[0], q[1], q[2], 0.035 * (rad[i] / 0.15), M(("#3aa86a", "#f2f0e0")[(i // 4) % 2], 0.95), (1.2, 1, 1))
    for p in poles:                                                                       # carrying poles
        x, y, z = path[p]
        gcyl(x, y, 0.05, 0.0, 0.03, M(BLACK, 0.6), 16)
        gcyl(x, y, 0.014, 0.03, z, M(WOOD_L, 0.4), 10)
        gtorus(x, y, z - rad[p] * 0.95, 0.03, 0.008, M(GOLD, 0.3, 0.7), 12)
    # head
    hx, hy = 2.22, 0.0
    head = M(RED, 0.45)
    tube([(2.02, 0.0, 0.36), (2.12, 0.0, 0.42), (2.26, 0.0, 0.43), (2.38, 0.0, 0.38), (2.44, 0.0, 0.32)],
         [0.16, 0.2, 0.19, 0.15, 0.08], head, ring=24, sz=1.0)
    tube([(2.12, 0.0, 0.27), (2.28, 0.0, 0.24), (2.4, 0.0, 0.25)], [0.15, 0.12, 0.07], M(GOLD, 0.35, 0.5), ring=16, sz=0.5)  # jaw
    gsph(2.3, 0.0, 0.31, 0.08, M("#7a1020", 0.6), (1.4, 1.2, 0.5))                          # mouth
    for k in range(6):
        for s in (-1, 1):
            x = 2.22 + k * 0.035
            cone_to((x, s * (0.12 - k * 0.012), 0.35), (x, s * (0.12 - k * 0.012), 0.3), 0.01, M(WHITE, 0.3))
    tube([(2.25, 0.0, 0.29), (2.4, 0.0, 0.27), (2.48, 0.0, 0.2), (2.47, 0.0, 0.14)], 0.02, M(PINK, 0.4), ring=8, sz=0.4)
    gsph(2.2, 0.0, 0.6, 0.045, M("#dfe6ee", 0.05, 1.0), (1, 1, 0.3))                         # forehead mirror
    gtorus(2.2, 0.0, 0.6, 0.048, 0.01, M(GOLD, 0.3, 0.8), 20)
    for s in (-1, 1):
        ex, ey, ez = 2.32, s * 0.11, 0.5
        gsph(ex, ey, ez, 0.06, M(WHITE, 0.2))                                              # big eyes
        gsph(ex + 0.04, ey, ez, 0.032, M(BLACK, 0.1))
        gsph(ex + 0.055, ey - s * 0.005, ez + 0.015, 0.01, M(WHITE, 0.1, 0, 0.6))
        tube([(ex - 0.04, ey + s * 0.03, ez + 0.05), (ex + 0.02, ey, ez + 0.07), (ex + 0.07, ey - s * 0.02, ez + 0.05)],
             0.016, M(GOLD, 0.3, 0.7), ring=8)                                             # eyelids
        for k in range(4):                                                               # eyelashes
            cone_to((ex - 0.02 + k * 0.025, ey + s * 0.02, ez + 0.07), (ex - 0.03 + k * 0.03, ey + s * 0.03, ez + 0.11), 0.004,
                    M(BLACK, 0.5))
        tube([(2.12, s * 0.1, 0.55), (2.06, s * 0.14, 0.64), (2.0, s * 0.18, 0.7), (1.96, s * 0.24, 0.7)],
             [0.025, 0.02, 0.012, 0.002], M(GOLD, 0.3, 0.7), ring=8)                         # antlers
        cone_to((2.04, s * 0.15, 0.65), (2.08, s * 0.24, 0.7), 0.008, M(GOLD, 0.3, 0.7))
        for k in range(3):                                                               # pompoms
            gsph(2.18 - k * 0.06, s * (0.18 + k * 0.03), 0.5 - k * 0.04, 0.03, M((GREEN, YELLOW, PINK)[k], 0.95))
        tube([(2.44, s * 0.06, 0.33), (2.48, s * 0.15, 0.36), (2.44, s * 0.25, 0.32), (2.4, s * 0.3, 0.26)], 0.006,
             M(GOLD, 0.3, 0.7), ring=6)                                                     # whiskers
    gsph(2.45, 0.0, 0.36, 0.04, M(PINK, 0.5))                                               # nose pompom
    for k in range(9):                                                                   # white beard
        a = (k - 4) * 0.15
        gsph(2.32 - abs(a) * 0.1, a * 0.6, 0.18 - abs(a) * 0.05, 0.04, M("#f2f0e0", 0.95), (1, 1, 1.4))
    for k in range(7):                                                                   # mane
        a = (k - 3) * 0.35
        gsph(2.05, math.sin(a) * 0.18, 0.42 + math.cos(a) * 0.15, 0.05, M(("#3aa86a", "#f2f0e0")[k % 2], 0.95))
    # tail fan
    tx, ty, tz = path[-1]
    for k in range(5):
        a = (k - 2) * 0.35
        tip = (tx - 0.14 * math.cos(a) - 0.05, ty + 0.18 * math.sin(a), tz + 0.04 * math.cos(a))
        tube([(tx, ty, tz), lerp3((tx, ty, tz), tip, 0.6), tip], [0.03, 0.025, 0.004], M((GOLD, RED)[k % 2], 0.4, 0.3), ring=8, sz=0.35)



def kayak():
    """Sea kayak with spray deck, paddle and deck lines."""
    for x in (0.2, 1.8):
        gbox(x - 0.06, -0.3, x + 0.06, 0.3, 0.0, 0.1, M(BLACK, 0.7), 0.02)
    hull(1.0, 0.0, 2.84, 0.52, 0.22, 0.32, M(ORANGE, 0.2), M("#c86a1a", 0.4), sections=24)
    gprism(ellipse(1.0, 0.0, 1.38, 0.24, 40), 0.29, 0.33, M(ORANGE, 0.2))                  # deck
    gprism(ellipse(1.0, 0.0, 0.3, 0.17, 24), 0.33, 0.35, M(BLACK, 0.4))                     # cockpit rim
    gprism(ellipse(1.0, 0.0, 0.26, 0.14, 24), 0.35, 0.36, M(BLUE, 0.6))                     # spray deck
    gtorus(1.25, 0.0, 0.36, 0.03, 0.008, M(RED), 10)                                        # grab loop
    for x0, x1 in ((0.0, 0.65), (1.35, 2.0)):                                            # deck lines
        for y in (-0.12, 0.12):
            gcyl_x(x0, x1, y, 0.335, 0.008, M(BLACK, 0.5), 6)
    for x in (0.1, 1.9):
        gcyl(x, 0.0, 0.07, 0.33, 0.35, M(BLACK, 0.4), 16)                                    # hatches
    gcyl_x(-0.25, 2.25, 0.33, 0.38, 0.015, M(GREY, 0.3, 0.7), 8)                             # paddle shaft
    for x in (-0.3, 2.3):
        gprism(ellipse(x, 0.33, 0.14, 0.07, 16), 0.37, 0.385, M(YELLOW, 0.3))
    gbox(0.3, -0.2, 0.55, -0.15, 0.32, 0.34, M(WHITE, 0.3))                                 # name decal


def longboard():
    """Classic surf longboard on carry straps, wood stringer and nose rider decal."""
    for x in (0.3, 2.4):
        gbox(x - 0.06, -0.33, x + 0.06, 0.33, 0.0, 0.08, M(BLACK, 0.7), 0.02)
    pts = ellipse(1.5, 0.0, 1.92, 0.3, 48)
    gprism(pts, 0.08, 0.14, M("#e8dcc0", 0.2))
    gprism(ellipse(1.5, 0.0, 1.85, 0.26, 48), 0.14, 0.145, M(TEAL, 0.2))
    gprism(ellipse(1.5, 0.0, 1.7, 0.2, 48), 0.145, 0.15, M("#e8dcc0", 0.2))
    for y in (-0.03, 0.0, 0.03):
        gbox(-0.38, y - 0.006, 3.38, y + 0.006, 0.15, 0.152, M(("#6a4428", "#c9a26b", "#6a4428")[int(y * 33 + 1)], 0.4))
    gcyl(2.8, 0.0, 0.08, 0.15, 0.152, M(RED, 0.3), 24)                                       # nose logo
    gcyl(2.8, 0.0, 0.05, 0.152, 0.154, M(WHITE, 0.3), 24)
    gbox(0.0, -0.005, 0.3, 0.005, 0.0, 0.08, M(BLUE, 0.3))                                   # fin
    for x in (0.6, 2.0):                                                                 # straps
        gbox(x - 0.03, -0.31, x + 0.03, 0.31, 0.07, 0.16, M(BLACK, 0.6))
        gbox(x - 0.04, 0.26, x + 0.04, 0.33, 0.12, 0.17, chrome())


def beehive():
    """National beehive: stacked boxes, roof, frames peeking, bees on the landing."""
    gbox(-0.38, -0.38, 0.38, 0.38, 0.0, 0.12, M(WOOD_D, 0.8))                                # stand
    gbox(-0.42, -0.42, 0.42, 0.42, 0.12, 0.15, M(WOOD, 0.7))                                 # floor
    gbox(-0.42, 0.3, 0.42, 0.46, 0.12, 0.14, M(WOOD, 0.7))                                    # landing board
    for k, (z0, z1, c) in enumerate(((0.15, 0.36, "#f2e6c8"), (0.36, 0.5, "#e8d8b0"), (0.5, 0.64, "#f2e6c8"))):
        gbox(-0.38, -0.38, 0.38, 0.38, z0, z1, M(c, 0.7), 0.01)
        for s in (-1, 1):
            gbox(-0.2, s * 0.385 - 0.01, 0.2, s * 0.385 + 0.01, (z0 + z1) / 2 - 0.02, (z0 + z1) / 2 + 0.02, M(WOOD_D, 0.7))
    gbox(-0.15, 0.38, 0.15, 0.39, 0.15, 0.18, M(BLACK, 0.5))                                 # entrance
    gprism([(-0.44, -0.44), (0.44, -0.44), (0.44, 0.44), (-0.44, 0.44)], 0.64, 0.68, M(STEEL, 0.4, 0.6))
    gprism([(-0.4, -0.4), (0.4, -0.4), (0.4, 0.4), (-0.4, 0.4)], 0.68, 0.72, M("#c8ccd2", 0.3, 0.7))
    gsph(0.0, 0.0, 0.73, 0.08, M(BRASS, 0.3, 0.8), (1, 1, 0.3))
    for k in range(9):                                                                   # bees
        x = -0.3 + (k * 0.37) % 0.6
        y = 0.35 + (k % 3) * 0.04
        z = 0.15 + (k % 4) * 0.12
        gsph(x, y + 0.08, z, 0.018, M(YELLOW, 0.4), (1.4, 1, 1))
        gsph(x + 0.012, y + 0.08, z, 0.008, M(BLACK), (1, 1.2, 1.2))
        gsph(x, y + 0.08, z + 0.015, 0.012, M(WHITE, 0.1), (1, 1.5, 0.3))
    gcyl(0.3, -0.28, 0.06, 0.15, 0.24, M(STEEL, 0.4, 0.6), 16)                                # smoker
    gcone(0.3, -0.28, 0.06, 0.02, 0.24, 0.32, M(STEEL, 0.4, 0.6), 16)
    gbox(-0.42, -0.2, -0.38, 0.0, 0.3, 0.45, M(YELLOW, 0.4))                                 # honey label
    gcyl(-0.25, 0.42, 0.04, 0.0, 0.1, M("#e8a020", 0.1, 0, 0.2), 12)                          # honey jar


def golf_buggy():
    """Golf buggy with canopy, bag of clubs on the back."""
    body = M(WHITE, 0.25)
    for x in (0.1, 1.85):
        for y in (-0.36, 0.36):
            gcyl_y(y - 0.06, y + 0.06, x, 0.13, 0.13, M(BLACK, 0.7), 24)
            gcyl_y(y - 0.065, y + 0.065, x, 0.13, 0.07, chrome(), 16)
    gbox(-0.35, -0.34, 2.2, 0.34, 0.12, 0.3, body, 0.05)
    gbox(1.6, -0.34, 2.35, 0.34, 0.12, 0.38, body, 0.08)                                    # nose
    gbox(2.3, -0.2, 2.36, 0.2, 0.25, 0.32, M(GREEN, 0.4))
    gbox(0.65, -0.32, 1.25, 0.32, 0.3, 0.38, M(GREEN, 0.4), 0.03)                            # bench
    gbox(0.6, -0.32, 0.7, 0.32, 0.38, 0.6, M(GREEN, 0.4), 0.03)
    gcyl(1.45, 0.15, 0.015, 0.3, 0.5, M(BLACK, 0.4))
    gtorus(1.42, 0.15, 0.5, 0.09, 0.015, M(BLACK, 0.4), 16)
    for x in (0.6, 1.55):                                                                # canopy posts
        for y in (-0.32, 0.32):
            gcyl(x, y, 0.015, 0.3, 0.74, chrome(), 8)
    gbox(0.52, -0.36, 1.62, 0.36, 0.74, 0.77, M(GREEN, 0.5), 0.02)
    gbox(-0.35, -0.3, 0.55, 0.3, 0.3, 0.34, M(STEEL, 0.4, 0.6))                               # rear deck
    gcyl(0.1, 0.0, 0.14, 0.34, 0.62, M(RED, 0.5), 20)                                       # golf bag
    for k in range(7):
        a = k * 0.9
        gcyl(0.1 + math.cos(a) * 0.07, math.sin(a) * 0.07, 0.012, 0.62, 0.72, chrome(), 6)
        gsph(0.1 + math.cos(a) * 0.07, math.sin(a) * 0.07, 0.73, 0.025, M((BLACK, WHITE)[k % 2], 0.4))
    gbox(0.25, -0.05, 0.3, 0.05, 0.4, 0.55, M(BLACK, 0.5))
    for k in range(4):
        gsph(-0.2 + k * 0.06, 0.2, 0.35, 0.02, M(WHITE, 0.3))                                 # golf balls
    gcyl(2.0, -0.15, 0.03, 0.38, 0.4, M(YELLOW, 0.2, 0, 1.2))                                 # headlights
    gcyl(2.0, 0.15, 0.03, 0.38, 0.4, M(YELLOW, 0.2, 0, 1.2))


def jukebox():
    """Chrome-and-neon jukebox laid on its back, arched top toward +x."""
    gbox(-0.42, -0.36, 0.42, 0.36, 0.0, 0.06, M("#3a2a1a", 0.6))                          # skid
    body = M("#8a2a1a", 0.25)
    gbox(-0.4, -0.32, 0.15, 0.32, 0.06, 0.42, body, 0.03)
    gcyl_y(-0.32, 0.32, 0.15, 0.24, 0.18, body, 32)                                        # arched top
    gbox(0.15, -0.32, 0.33, 0.32, 0.06, 0.24, body)
    for k, c in enumerate((YELLOW, ORANGE, PINK, BLUE)):
        y = -0.24 + k * 0.16
        gbox(-0.38, y - 0.03, 0.12, y + 0.03, 0.42, 0.44, M(c, 0.2, 0, 1.2))               # light pipes
    gbox(-0.05, -0.25, 0.28, 0.25, 0.42, 0.45, M("#bfe4f0", 0.05, 0.3))                    # record window
    gcyl(0.1, 0.0, 0.14, 0.43, 0.44, M(BLACK, 0.15), 32)                                    # record
    gcyl(0.1, 0.0, 0.04, 0.44, 0.445, M(RED, 0.4), 16)
    gcyl_x(-0.05, 0.25, 0.1, 0.45, 0.01, chrome(), 8)                                       # tone arm
    gbox(-0.3, -0.26, -0.08, 0.26, 0.42, 0.45, chrome())                                    # selector panel
    for k in range(16):
        gbox(-0.28 + (k % 4) * 0.05, -0.22 + (k // 4) * 0.12, -0.25 + (k % 4) * 0.05, -0.14 + (k // 4) * 0.12,
             0.45, 0.455, M(WHITE, 0.3))
    for y in (-0.33, 0.33):
        gbox(-0.4, y - 0.01, 0.33, y + 0.01, 0.1, 0.38, M(GOLD, 0.25, 0.9))                 # chrome side trim
    gbox(-0.42, -0.2, -0.4, 0.2, 0.12, 0.36, M(BLACK, 0.4))                                 # speaker grille
    for k in range(4):
        gbox(-0.425, -0.18, -0.41, 0.18, 0.15 + k * 0.05, 0.17 + k * 0.05, chrome())
    gcyl(0.3, 0.28, 0.02, 0.0, 0.08, M(WHITE, 0.4))                                         # coin


def surfboard():
    """Retro surfboard with fins and wax, on padded racks."""
    for x in (0.1, 0.9):
        gbox(x - 0.06, -0.3, x + 0.06, 0.3, 0.0, 0.08, M(BLACK, 0.7), 0.02)
    pts = ellipse(0.5, 0.0, 0.93, 0.27, 40)
    gprism(pts, 0.08, 0.13, M(WHITE, 0.2))
    gprism(ellipse(0.5, 0.0, 0.88, 0.23, 40), 0.13, 0.135, M(ORANGE, 0.2))
    gprism(ellipse(0.5, 0.0, 0.75, 0.14, 40), 0.135, 0.14, M(YELLOW, 0.2))
    gbox(-0.42, -0.006, 1.42, 0.006, 0.14, 0.142, M("#6a4428", 0.4))                        # stringer
    for k in range(5):                                                                   # hibiscus print
        x = -0.1 + k * 0.28
        for a in range(5):
            gsph(x + math.cos(a * 1.26) * 0.03, math.sin(a * 1.26) * 0.03, 0.142, 0.025, M(RED, 0.4), (1, 1, 0.2))
        gsph(x, 0.0, 0.143, 0.012, M(YELLOW, 0.4))
    for y in (-0.1, 0.0, 0.1):                                                           # fins (underneath at tail)
        gbox(-0.32, y - 0.005, -0.2, y + 0.005, 0.02, 0.08, M(BLUE, 0.3))
    gtorus(-0.25, 0.18, 0.15, 0.05, 0.01, M(BLACK, 0.5), 12)                                # leash
    gbox(1.05, -0.15, 1.2, -0.05, 0.14, 0.17, M("#f2e6c8", 0.7))                              # wax block


# @@MORE@@

OBJECTS = [ski_boots, snowboard, skis, rink_corner, bobsleigh, toboggan_bend, snowplough, igloo, ski_jump,
           diving_helmet, armour, telescope, phone_box, traffic_light, grandfather_clock, coffin, torpedo,
           stuffed_shark, pew, pommel_horse, shop_counter, totem_pole, lamppost, dinosaur, pipe_organ, biplane,
           balloon_basket, submarine, sea_serpent,
           jukebox, gumball, candyfloss, arcade, dodgem, bowling_lane, rocket_ride, corner_bar, quarter_pipe,
           inflatable_snake, coaster_car, kiddie_jet, bouncy_castle, teacup, water_slide, dragon_costume,
           surfboard, kayak, longboard, beehive, golf_buggy]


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
