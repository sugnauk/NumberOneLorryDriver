"""Food market: sacks of coffee, rice and flour, veg, fish on ice, groceries.

Maximum-detail models on the canonical footprints (see build_cargo.py).

    python tools/blender/build_food.py            # everything
    python tools/blender/build_food.py -- tuna    # just some
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from build_cargo import (  # noqa: E402
    BLACK, WHITE, WOOD, WOOD_D, WOOD_L, M, ba, chrome, gbox, gcone, gcyl, gcyl_x, gcyl_y, gprism, gsph,
    gtorus, rot_z, rounded_rect, spin, move, ellipse, _mats, OUT,
)
from build_cargo_extra import (  # noqa: E402
    tube, cone_to, lerp3, along, corner_path, smooth_path, _lateral, _frame2, _off, chock,
)

BURLAP = "#b8925a"
BURLAP_D = "#8a6a3a"
ICE = "#dff2f8"
STEEL = "#9aa3ab"
RED = "#d9473f"


def rnd(i, k=1.0):
    """Deterministic pseudo-random in [0, 1)."""
    return ((math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0 + 1.0) % 1.0


# ---------------------------------------------------------------------------
# Shared produce and fish
# ---------------------------------------------------------------------------

def ice_bed(x0, y0, x1, y1, z, n=60, seed=0):
    gbox(x0, y0, x1, y1, z - 0.01, z + 0.02, M("#e8f6fb", 0.3))
    for i in range(n):
        x = x0 + 0.03 + (x1 - x0 - 0.06) * rnd(i, seed)
        y = y0 + 0.03 + (y1 - y0 - 0.06) * rnd(i, seed + 3)
        s = 0.022 + 0.02 * rnd(i, seed + 5)
        o = gbox(x - s, y - s, x + s, y + s, z + 0.005, z + 0.005 + s * 1.4, M(("#e8f6fb", ICE, "#c8e8f2")[i % 3], 0.05, 0.1), 0.006)
        rot_z(o, rnd(i, seed + 7) * 90)


def steel_tray(x0, y0, x1, y1, z0=0.0, h=0.1):
    gprism(rounded_rect(x0, y0, x1, y1, 0.04), z0, z0 + 0.02, M(STEEL, 0.25, 0.85))
    for a, b, c, d in ((x0, y0, x1, y0 + 0.025), (x0, y1 - 0.025, x1, y1), (x0, y0, x0 + 0.025, y1), (x1 - 0.025, y0, x1, y1)):
        gbox(a, b, c, d, z0, z0 + h, M(STEEL, 0.25, 0.85), 0.006)
    for a, b, c, d in ((x0 - 0.005, y0 - 0.005, x1 + 0.005, y0 + 0.01), (x0 - 0.005, y1 - 0.01, x1 + 0.005, y1 + 0.005)):
        gbox(a, b, c, d, z0 + h - 0.01, z0 + h + 0.004, M("#c8ccd2", 0.15, 0.9))


def fish(x, y, z, L, ang, body="#8aa0b0", back="#3a5a7a", belly="#eef2f4", stripes=False, spots=False,
         fin="#6a7a8a", deep=0.24):
    """Whole fish lying on its side on ice: lofted body, fins, gill, eye, scales."""
    c, s = math.cos(ang), math.sin(ang)

    def P(u, v, w=0.0):
        return (x + c * u - s * v, y + s * u + c * v, z + w)

    D = L * deep
    prof = [(-0.5, 0.02), (-0.42, 0.18), (-0.3, 0.42), (-0.1, 0.5), (0.1, 0.48), (0.28, 0.4), (0.4, 0.28), (0.48, 0.12), (0.5, 0.03)]
    tube([P(u * L, 0, D * 0.32) for u, _ in prof], [D * r for _, r in prof], M(body, 0.2, 0.5), ring=18, sz=0.32)
    tube([P(u * L, -D * 0.12, D * 0.36) for u, _ in prof[1:-1]], [D * r * 0.7 for _, r in prof[1:-1]], M(back, 0.25, 0.4),
         ring=14, sz=0.25)                                                                # dark back
    tube([P(u * L, D * 0.18, D * 0.3) for u, _ in prof[2:-2]], [D * r * 0.55 for _, r in prof[2:-2]], M(belly, 0.2, 0.4),
         ring=12, sz=0.25)                                                                # pale belly
    if stripes:                                                                          # mackerel bars
        for k in range(9):
            u = -0.3 + k * 0.07
            tube([P(u * L, -D * 0.45, D * 0.46), P((u + 0.03) * L, -D * 0.2, D * 0.47), P((u - 0.01) * L, 0.0, D * 0.46)],
                 0.004 + L * 0.004, M("#1a2a3a", 0.3), ring=5)
    if spots:
        for k in range(14):
            u = -0.3 + 0.6 * rnd(k, 2)
            v = -0.3 + 0.5 * rnd(k, 4)
            gsph(*P(u * L, v * D, D * 0.48), D * 0.06, M("#2a2a2a", 0.4), (1, 1, 0.3))
    for k in range(10):                                                                  # scale glints
        u = -0.25 + 0.5 * rnd(k, 9)
        gsph(*P(u * L, (rnd(k, 11) - 0.5) * D * 0.6, D * 0.47), D * 0.05, M("#e8f0f4", 0.05, 0.9), (1.4, 1, 0.2))
    # head: gill cover, eye, mouth
    tube([P(0.3 * L, -D * 0.4, D * 0.45), P(0.27 * L, 0.0, D * 0.48), P(0.3 * L, D * 0.38, D * 0.42)], D * 0.03,
         M(back, 0.3), ring=5)
    gsph(*P(0.4 * L, -D * 0.08, D * 0.44), D * 0.1, M("#f2e8c8", 0.1))
    gsph(*P(0.41 * L, -D * 0.08, D * 0.47), D * 0.06, M(BLACK, 0.05))
    gsph(*P(0.42 * L, -D * 0.1, D * 0.5), D * 0.02, M(WHITE, 0.05, 0, 0.5))
    tube([P(0.47 * L, -D * 0.05, D * 0.34), P(0.5 * L, D * 0.02, D * 0.33), P(0.47 * L, D * 0.08, D * 0.33)], D * 0.025,
         M("#5a3a3a", 0.4), ring=5)
    # tail fin, dorsal and pectoral fins (flat)
    fm = M(fin, 0.35, 0.2)
    gprism([P(-0.48 * L, 0)[:2], P(-0.68 * L, -D * 0.55)[:2], P(-0.6 * L, 0)[:2], P(-0.68 * L, D * 0.55)[:2]],
           z + D * 0.28, z + D * 0.32, fm)
    gprism([P(-0.1 * L, -D * 0.45)[:2], P(0.12 * L, -D * 0.48)[:2], P(-0.05 * L, -D * 0.78)[:2]], z + D * 0.32,
           z + D * 0.35, fm)
    gprism([P(0.2 * L, D * 0.1)[:2], P(0.05 * L, D * 0.3)[:2], P(0.12 * L, D * 0.05)[:2]], z + D * 0.5, z + D * 0.52, fm)
    for k in range(5):                                                                   # fin rays
        tube([P(-0.5 * L, 0, D * 0.33), P((-0.66 + 0.0 * k) * L, (k - 2) * D * 0.25, D * 0.33)], D * 0.012,
             M(back, 0.3), ring=4)


def lemon(x, y, z, r=0.04, ang=0.0):
    gsph(x, y, z, r, M("#f2d43b", 0.35), (1.35, 1, 1))
    for s in (-1, 1):
        gsph(x + math.cos(ang) * r * 1.3 * s, y + math.sin(ang) * r * 1.3 * s, z, r * 0.25, M("#e8c030", 0.4))


def lemon_half(x, y, z, r=0.04):
    gcyl(x, y, r, z, z + r * 0.9, M("#f2d43b", 0.4), 20)
    gcyl(x, y, r * 0.88, z + r * 0.9, z + r * 0.92, M("#f8f0a0", 0.3), 20)
    for k in range(8):
        a = k * math.tau / 8
        o = gbox(x, y - 0.002, x + r * 0.8, y + 0.002, z + r * 0.92, z + r * 0.93, M(WHITE, 0.4))
        spin(o, (0, 0, -a), (x, -y, 0))


def parsley(x, y, z, n=7):
    for k in range(n):
        a = k * 2.4
        gsph(x + math.cos(a) * 0.03, y + math.sin(a) * 0.03, z + 0.01 * (k % 2), 0.025, M("#3a8a3a", 0.8), (1, 1, 0.6))


def carrot(x, y, z, L=0.18, ang=0.0):
    c, s = math.cos(ang), math.sin(ang)
    tube([(x, y, z), (x + c * L * 0.5, y + s * L * 0.5, z - 0.005), (x + c * L, y + s * L, z - 0.012)],
         [0.028, 0.02, 0.002], M("#f07a1a", 0.5), ring=10)
    for k in range(4):                                                                   # rings
        u = 0.2 + k * 0.17
        tube([(x + c * L * u - s * 0.022, y + s * L * u + c * 0.022, z), (x + c * L * u + s * 0.022, y + s * L * u - c * 0.022, z)],
             0.003, M("#c85a10", 0.6), ring=4)
    for k in range(4):                                                                   # leafy top
        a = ang + math.pi + (k - 1.5) * 0.35
        tube([(x, y, z), (x + math.cos(a) * 0.07, y + math.sin(a) * 0.07, z + 0.03), (x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, z + 0.02)],
             0.006, M("#4a9a3a", 0.7), ring=5)
        gsph(x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, z + 0.025, 0.018, M("#5aaa44", 0.8), (1, 1, 0.5))


def cabbage(x, y, z, r=0.09):
    gsph(x, y, z + r * 0.8, r, M("#7ab84a", 0.7))
    for k in range(7):                                                                   # outer leaves
        a = k * math.tau / 7
        gsph(x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, z + r * 0.75, r * 0.65, M("#5a9a3a", 0.75),
             (1.0, 1.0, 0.8))
        tube([(x, y, z + r * 1.5), (x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9, z + r * 0.9)], r * 0.05,
             M("#c8e0a0", 0.6), ring=4)                                                  # leaf veins
    gsph(x, y, z + r * 1.25, r * 0.6, M("#a8d070", 0.6))


def tomato(x, y, z, r=0.04):
    gsph(x, y, z + r * 0.85, r, M("#d82a20", 0.15), (1, 1, 0.85))
    for k in range(5):
        a = k * math.tau / 5
        tube([(x, y, z + r * 1.7), (x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5, z + r * 1.6)], r * 0.1,
             M("#3a7a2a", 0.6), ring=4)
    gcyl(x, y, r * 0.08, z + r * 1.65, z + r * 1.95, M("#3a7a2a", 0.6), 6)


def potato(x, y, z, r=0.045, k=0):
    gsph(x, y, z + r * 0.6, r, M("#b8905a", 0.9), (1.4, 1.0, 0.7))
    for j in range(3):
        gsph(x + (rnd(k, j) - 0.5) * r * 1.6, y + (rnd(k, j + 4) - 0.5) * r, z + r * 1.05, r * 0.08, M("#7a5a30", 0.9))


def onion(x, y, z, r=0.045):
    gsph(x, y, z + r * 0.9, r, M("#c87a3a", 0.4))
    cone_to((x, y, z + r * 1.6), (x, y, z + r * 2.4), r * 0.25, M("#a86a2a", 0.6))
    for k in range(6):
        a = k * math.tau / 6
        tube([(x, y, z + r * 1.8), (x + math.cos(a) * r * 0.97, y + math.sin(a) * r * 0.97, z + r * 0.9), (x, y, z + 0.005)],
             0.0025, M("#8a4a1a", 0.5), ring=4)


def apple(x, y, z, r=0.04, col="#c8201e"):
    gsph(x, y, z + r * 0.9, r, M(col, 0.25))
    gcyl(x, y, r * 0.08, z + r * 1.7, z + r * 2.1, M("#5a3a1a"), 6)
    gsph(x + r * 0.3, y, z + r * 1.9, r * 0.3, M("#4a9a3a", 0.6), (1.6, 0.6, 0.3))


def orange(x, y, z, r=0.042):
    gsph(x, y, z + r * 0.9, r, M("#f28a1a", 0.55))
    gsph(x, y, z + r * 1.85, r * 0.12, M("#5a7a2a"))


def banana_bunch(x, y, z, ang=0.0, n=5):
    for k in range(n):
        a = ang + (k - n / 2) * 0.12
        c, s = math.cos(a), math.sin(a)
        pts = [(x, y, z + 0.06), (x + c * 0.08 - s * 0.03, y + s * 0.08 + c * 0.03, z + 0.03),
               (x + c * 0.16 - s * 0.02, y + s * 0.16 + c * 0.02, z + 0.025), (x + c * 0.22, y + s * 0.22, z + 0.04)]
        tube(pts, [0.012, 0.022, 0.02, 0.006], M("#f2d43b", 0.45), ring=8)
        gsph(*pts[-1], 0.008, M("#3a2a1a"))
    gcyl(x, y, 0.012, z + 0.04, z + 0.08, M("#6a8a3a", 0.6), 8)


def grapes(x, y, z):
    for k in range(14):
        a = k * 2.3
        r = 0.012 + 0.004 * (k % 3)
        gsph(x + math.cos(a) * 0.04 * (1 - k / 20), y + math.sin(a) * 0.03 + k * 0.006, z + 0.02 + (k % 3) * 0.015, 0.022,
             M("#6a2a6a", 0.2))
    tube([(x, y - 0.02, z + 0.06), (x + 0.01, y - 0.05, z + 0.08)], 0.004, M("#5a4a2a"), ring=4)


def price_tag(x, y, z, col="#f1efe8", ang=0.0):
    gcyl(x, y, 0.004, z, z + 0.09, M(WOOD_L, 0.5), 6)
    o = gbox(x - 0.04, y - 0.004, x + 0.04, y + 0.004, z + 0.07, z + 0.12, M(col, 0.6))
    rot_z(o, ang)
    o = gbox(x - 0.028, y - 0.005, x + 0.012, y + 0.005, z + 0.09, z + 0.1, M("#1c1d21"))
    rot_z(o, ang)


def wood_crate(x0, y0, x1, y1, h, col=WOOD_L):
    w = M(col, 0.8)
    d = M("#8a6236", 0.8)
    gbox(x0, y0, x1, y1, 0.0, 0.03, d)
    for (a, b, c, e) in ((x0, y0, x1, y0 + 0.025), (x0, y1 - 0.025, x1, y1)):
        for k in range(3):
            z = 0.03 + k * (h - 0.03) / 3
            gbox(a, b, c, e, z + 0.005, z + (h - 0.03) / 3 - 0.008, w, 0.004)
    for (a, b, c, e) in ((x0, y0, x0 + 0.025, y1), (x1 - 0.025, y0, x1, y1)):
        for k in range(3):
            z = 0.03 + k * (h - 0.03) / 3
            gbox(a, b, c, e, z + 0.005, z + (h - 0.03) / 3 - 0.008, w, 0.004)
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        gbox(x - (0.03 if x == x1 else 0), y - (0.03 if y == y1 else 0), x + (0.03 if x == x0 else 0),
             y + (0.03 if y == y0 else 0), 0.0, h, d)
    for x in (x0, x1):                                                                   # hand holes
        gbox(x - 0.003, (y0 + y1) / 2 - 0.05, x + 0.003, (y0 + y1) / 2 + 0.05, h - 0.07, h - 0.04, M("#3a2a1a"))


def sack_standing(x, y, h, r, cloth, cloth_d, fill, fill_kind, label=None, seed=0):
    """Open sack standing up: bulging body, rolled rim, weave, stencil, contents heaped."""
    zs = [0.0, 0.025, h * 0.12, h * 0.3, h * 0.55, h * 0.78, h * 0.9, h * 0.96]
    rs = [r * 0.95, r * 1.12, r * 1.2, r * 1.14, r * 1.0, r * 0.88, r * 0.86, r * 0.96]
    lean = [(x + 0.04 * (z / h) ** 2, y - 0.02 * (z / h) ** 2, z) for z in zs]
    tube(lean, rs, M(cloth, 0.95), ring=28, sz=0.85)
    for k in range(7):                                                                    # slumped lumps
        a = k * math.tau / 7 + 0.4
        zz = h * (0.15 + 0.25 * rnd(k, seed + 1))
        gsph(x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.85, zz, r * (0.42 + 0.12 * rnd(k, seed + 2)),
             M(cloth, 0.95), (1.0, 1.0, 0.8))
    for k in range(5):                                                                    # creases
        a = k * math.tau / 5 + 0.9
        tube([(x + math.cos(a) * r * 1.1, y + math.sin(a) * r * 1.22, h * 0.15),
              (x + math.cos(a + 0.15) * r * 1.0, y + math.sin(a + 0.15) * r * 1.12, h * 0.45),
              (x + math.cos(a + 0.05) * r * 0.82, y + math.sin(a + 0.05) * r * 0.95, h * 0.82)], 0.006,
             M(cloth_d, 0.95), ring=5)
    for k in range(1, 12):                                                               # weave rings
        z = h * k / 12
        rr = r * (1.0 + 0.05 * math.sin(k / 12 * math.pi))
        pts = [(x + math.cos(a) * rr * 0.86 * 1.005, y + math.sin(a) * rr * 1.005, z) for a in [j * math.tau / 32 for j in range(33)]]
        tube(pts, 0.003, M(cloth_d, 0.95), ring=4, cap=False)
    for k in range(10):                                                                  # vertical threads
        a = k * math.tau / 10 + 0.15
        tube([(x + math.cos(a) * r * 0.75, y + math.sin(a) * r * 0.86, 0.03),
              (x + math.cos(a) * r * 0.91, y + math.sin(a) * r * 1.07, h * 0.55),
              (x + math.cos(a) * r * 0.83, y + math.sin(a) * r * 0.97, h * 0.93)], 0.0025, M(cloth_d, 0.95), ring=4)
    gtorus(x + 0.04, y - 0.02, h * 0.97, r * 0.97, 0.038, M(cloth, 0.95), 32)            # rolled rim
    for k in range(8):                                                                   # rim folds
        a = k * math.tau / 8
        gsph(x + math.cos(a) * r * 0.97, y + math.sin(a) * r * 0.97, h * 0.97, 0.034, M(cloth_d, 0.95), (1, 1, 0.8))
    gsph(x, y, h * 0.92, r * 0.9, M(fill, 0.8), (1, 1, 0.35))                           # heap
    if fill_kind == "beans":
        for k in range(70):
            a, rr = k * 2.399, r * 0.85 * math.sqrt((k + 0.5) / 70)
            zz = h * 0.92 + r * 0.31 * math.sqrt(max(0.0, 1 - (rr / (r * 0.9)) ** 2))
            o = gsph(x + math.cos(a) * rr, y + math.sin(a) * rr, zz, 0.012, M(("#4a2a14", "#5a3418", "#3a2010")[k % 3], 0.4),
                     (1.3, 0.9, 0.7))
    elif fill_kind == "rice":
        for k in range(110):
            a, rr = k * 2.399, r * 0.85 * math.sqrt((k + 0.5) / 110)
            zz = h * 0.92 + r * 0.31 * math.sqrt(max(0.0, 1 - (rr / (r * 0.9)) ** 2))
            o = gsph(x + math.cos(a) * rr, y + math.sin(a) * rr, zz, 0.006, M("#f8f4e8", 0.3), (1.8, 0.8, 0.7))
            rot_z(o, k * 37)
    else:                                                                                # flour: soft mound + dusting
        gsph(x, y, h * 0.98, r * 0.6, M("#fbf8f0", 0.95), (1, 1, 0.45))
        for k in range(10):
            gsph(x + (rnd(k, seed) - 0.5) * r * 2.6, y + (rnd(k, seed + 2) - 0.5) * r * 2.6, 0.0, 0.03,
                 M("#f4f0e6", 0.95), (1.4, 1.4, 0.15))
    # scoop stuck in the heap
    sx, sy = x + r * 0.2, y - r * 0.1
    tube([(sx, sy, h * 1.02), (sx + 0.03, sy - 0.04, h * 1.08), (sx + 0.08, sy - 0.1, h * 1.12)], 0.012, M(WOOD_L, 0.4), ring=8)
    gcyl(sx - 0.02, sy + 0.02, 0.05, h * 0.96, h * 1.03, M("#c8ccd2", 0.2, 0.9), 16)
    if label:
        col, text_col = label
        ly = y + r * 1.03
        o = gbox(x - r * 0.55, ly - 0.004, x + r * 0.55, ly + 0.004, h * 0.3, h * 0.72, M(col, 0.9))
        for k in range(3):
            gbox(x - r * 0.45, ly + 0.003, x - r * 0.45 + r * (0.9 - 0.25 * k), ly + 0.006, h * (0.62 - k * 0.1),
                 h * (0.67 - k * 0.1), M(text_col, 0.7))
        gcyl_y(ly + 0.002, ly + 0.007, x + r * 0.3, h * 0.38, r * 0.15, M(text_col, 0.7), 20)
        gcyl_y(ly + 0.004, ly + 0.009, x + r * 0.3, h * 0.38, r * 0.1, M(col, 0.9), 20)


def sack_lying(x, y, z, L, W, H, cloth, cloth_d, ang=0.0, label=None):
    """Closed sack lying flat: pillowy body, stitched ends with ears, weave, stencil."""
    c, s = math.cos(ang), math.sin(ang)

    def P(u, v, w):
        return (x + c * u - s * v, y + s * u + c * v, z + w)

    pts = [P(-L / 2, 0, H * 0.45), P(-L * 0.42, 0, H * 0.5), P(-L * 0.25, 0, H * 0.52), P(0, 0, H * 0.53),
           P(L * 0.25, 0, H * 0.52), P(L * 0.42, 0, H * 0.5), P(L / 2, 0, H * 0.45)]
    tube(pts, [W * 0.3, W * 0.46, W * 0.5, W * 0.51, W * 0.5, W * 0.46, W * 0.3], M(cloth, 0.95), ring=22, sz=H / W)
    for e in (-1, 1):                                                                     # stitched ends and ears
        tube([P(e * L * 0.47, -W * 0.45, H * 0.5), P(e * L * 0.5, 0, H * 0.55), P(e * L * 0.47, W * 0.45, H * 0.5)], 0.008,
             M(cloth_d, 0.9), ring=6)
        for v in (-1, 1):
            gsph(*P(e * L * 0.48, v * W * 0.46, H * 0.45), W * 0.1, M(cloth, 0.95), (1, 1, 0.8))
        for k in range(6):
            gsph(*P(e * L * 0.47, (k - 2.5) * W * 0.15, H * 0.62), 0.006, M("#e8dcc0", 0.8))
    for k in range(1, 9):                                                                # weave across
        u = -L * 0.45 + L * 0.9 * k / 9
        tube([P(u, -W * 0.48, H * 0.35), P(u, -W * 0.3, H * 0.95), P(u, 0, H * 1.04), P(u, W * 0.3, H * 0.95), P(u, W * 0.48, H * 0.35)],
             0.0025, M(cloth_d, 0.95), ring=4)
    if label:
        col, text_col = label
        o = gbox(-L * 0.28, -W * 0.3, L * 0.28, W * 0.3, 0.0, 0.004, M(col, 0.9))
        spin(o, (0, 0, -ang), (0, 0, 0))
        move(o, (x, -y, z + H * 1.035))
        for k in range(3):
            o = gbox(-L * 0.22, -W * 0.22 + k * W * 0.16, L * (0.22 - 0.08 * k), -W * 0.15 + k * W * 0.16, 0.0, 0.006, M(text_col, 0.7))
            spin(o, (0, 0, -ang), (0, 0, 0))
            move(o, (x, -y, z + H * 1.035))


def pallet(x0, y0, x1, y1):
    for y in (y0 + 0.05, (y0 + y1) / 2, y1 - 0.05):
        gbox(x0, y - 0.04, x1, y + 0.04, 0.0, 0.04, M("#8a6236", 0.85))
    for k in range(int((x1 - x0) / 0.12)):
        x = x0 + 0.02 + k * 0.12
        gbox(x, y0, x + 0.1, y1, 0.04, 0.065, M(("#c9a26b", "#b8925a")[k % 2], 0.85))
    for x in (x0, (x0 + x1) / 2 - 0.05, x1 - 0.1):
        for y in (y0, (y0 + y1) / 2 - 0.05, y1 - 0.1):
            gbox(x, y, x + 0.1, y + 0.1, 0.0, 0.04, M("#7a5430", 0.85))


# ---------------------------------------------------------------------------
# One cell
# ---------------------------------------------------------------------------

def coffee_sack():
    """Burlap sack of coffee beans, rolled open, scoop in, beans spilled."""
    sack_standing(0.0, 0.0, 0.5, 0.3, BURLAP, BURLAP_D, "#4a2a14", "beans", label=("#e8dcc0", "#2a5a2a"))
    for k in range(18):
        a = k * 1.7
        rr = 0.33 + 0.08 * rnd(k)
        gsph(math.cos(a) * rr, math.sin(a) * rr, 0.008, 0.011, M(("#4a2a14", "#5a3418")[k % 2], 0.4), (1.3, 0.9, 0.7))
    gbox(-0.42, 0.3, -0.24, 0.42, 0.0, 0.004, M("#e8dcc0", 0.9))                             # shipping docket
    gbox(-0.4, 0.33, -0.28, 0.35, 0.004, 0.006, M(BLACK))


def rice_sack():
    """Woven poly rice sack with a printed brand band, open, rice heaped and scooped."""
    sack_standing(0.0, 0.0, 0.55, 0.3, "#f4f2ea", "#d8d4c8", "#f8f4e8", "rice", label=("#c82a2a", "#f2d04b"))
    for z in (0.1, 0.44):                                                                 # printed stripes
        pts = [(math.cos(a) * 0.3 * 0.88, math.sin(a) * 0.31, z) for a in [j * math.tau / 40 for j in range(41)]]
        tube(pts, 0.012, M("#2a5aa8", 0.6), ring=5, cap=False)
    for k in range(30):                                                                   # spilled grains
        a = k * 2.1
        rr = 0.33 + 0.08 * rnd(k, 3)
        o = gsph(math.cos(a) * rr, math.sin(a) * rr, 0.004, 0.006, M("#f8f4e8", 0.3), (1.8, 0.8, 0.6))


def flour_sack():
    """Paper flour sack, top folded back, flour mound and a dusting on the floor."""
    sack_standing(0.0, 0.0, 0.45, 0.28, "#ece4d0", "#d0c4a8", "#fbf8f0", "flour", label=("#2a5aa8", "#f1efe8"), seed=4)
    gbox(-0.32, -0.32, -0.12, -0.2, 0.0, 0.05, M("#d8c8a0", 0.6), 0.01)                     # wooden sieve
    gtorus(-0.22, -0.26, 0.05, 0.08, 0.008, M(WOOD_L, 0.5), 20)


def veg_crate():
    """Wooden crate of mixed veg: carrots, cabbage, tomatoes, onions, potatoes."""
    wood_crate(-0.42, -0.42, 0.42, 0.42, 0.26)
    gbox(-0.39, -0.39, 0.39, 0.39, 0.03, 0.2, M("#5a4a30", 0.9))                              # soil/straw bed
    cabbage(-0.18, -0.18, 0.18, 0.12)
    for k in range(5):
        carrot(0.02 + k * 0.035, -0.3 + k * 0.02, 0.23 + (k % 2) * 0.02, 0.24, 0.45 + k * 0.08)
    for k in range(4):
        tomato(-0.28 + (k % 2) * 0.09, 0.15 + (k // 2) * 0.09, 0.2)
    for k in range(3):
        onion(0.12 + k * 0.09, 0.22, 0.2)
    for k in range(4):
        potato(0.08 + (k % 2) * 0.1, 0.05 + (k // 2) * 0.08, 0.2, 0.045, k)
    price_tag(0.36, -0.36, 0.26, "#f2d04b")


def fish_box():
    """Polystyrene fish box on ice: sardines in rows, lemons, parsley, a label."""
    gbox(-0.42, -0.36, 0.42, 0.36, 0.0, 0.2, M("#f4f6f8", 0.85), 0.02)
    gbox(-0.38, -0.32, 0.38, 0.32, 0.16, 0.2, M("#e8eef2", 0.85))
    ice_bed(-0.38, -0.32, 0.38, 0.32, 0.17, 50, 2)
    for r in range(3):
        for k in range(5):
            fish(-0.24 + k * 0.12, -0.18 + r * 0.17, 0.2, 0.2, math.pi / 2 + (0.1 if k % 2 else -0.1),
                 body="#a8b8c8", back="#2a4a6a", fin="#7a8a9a", deep=0.22)
    lemon_half(0.3, 0.26, 0.2, 0.035)
    lemon(-0.3, 0.27, 0.2, 0.035, 0.4)
    parsley(0.0, 0.29, 0.22)
    gbox(-0.15, -0.37, 0.15, -0.36, 0.05, 0.15, M("#2a5aa8", 0.7))                            # stencilled label
    for k in range(3):
        gbox(-0.12, -0.372, 0.12 - k * 0.05, -0.37, 0.08 + k * 0.025, 0.09 + k * 0.025, M(WHITE, 0.7))


# ---------------------------------------------------------------------------
# Longer pieces
# ---------------------------------------------------------------------------

def fish_tray():
    """Fishmonger's tray: salmon, mackerel and bream on crushed ice with lemons."""
    steel_tray(-0.44, -0.4, 1.44, 0.4, 0.0, 0.12)
    ice_bed(-0.4, -0.36, 1.4, 0.36, 0.1, 120, 5)
    fish(0.5, -0.17, 0.13, 0.95, 0.0, body="#c8a8a0", back="#4a5a6a", belly="#f4e8e0", spots=True, fin="#6a6a7a", deep=0.25)
    for k in range(3):
        fish(0.05 + k * 0.42, 0.14, 0.13, 0.38, 0.05 * (k - 1), body="#a8c0c8", back="#2a5a6a", stripes=True, fin="#5a7a8a")
    fish(1.18, 0.0, 0.14, 0.3, math.pi / 2, body="#d8a8a0", back="#c85a4a", fin="#c86a5a", deep=0.36)
    for k, (x, y) in enumerate(((-0.3, 0.3), (0.9, 0.3), (1.3, -0.3))):
        lemon_half(x, y, 0.12, 0.035)
    for x, y in ((-0.25, -0.3), (0.3, 0.32), (1.05, -0.32)):
        parsley(x, y, 0.13)
    price_tag(-0.32, -0.05, 0.12, "#f1efe8")
    price_tag(1.32, 0.2, 0.12, "#f1efe8")


def tuna():
    """Whole bluefin tuna on ice: finlets, keel, crescent tail, steel hook and tag."""
    steel_tray(-0.44, -0.42, 2.44, 0.42, 0.0, 0.1)
    ice_bed(-0.4, -0.38, 2.4, 0.38, 0.08, 180, 9)
    L = 2.3
    x0 = 1.0
    prof = [(-0.5, 0.03), (-0.42, 0.12), (-0.3, 0.3), (-0.1, 0.44), (0.1, 0.46), (0.28, 0.4), (0.4, 0.28), (0.48, 0.12), (0.5, 0.03)]
    D = 0.62
    body = [(x0 + u * L, 0.0, 0.11 + D * 0.3) for u, _ in prof]
    tube(body, [D * r for _, r in prof], M("#8a9aa8", 0.15, 0.6), ring=24, sz=0.42)
    tube([(x0 + u * L, -D * 0.12, 0.11 + D * 0.34) for u, _ in prof[1:-1]], [D * r * 0.75 for _, r in prof[1:-1]],
         M("#1f3a6a", 0.2, 0.5), ring=18, sz=0.32)                                         # navy back
    tube([(x0 + u * L, D * 0.2, 0.11 + D * 0.27) for u, _ in prof[2:-2]], [D * r * 0.55 for _, r in prof[2:-2]],
         M("#eef2f4", 0.15, 0.6), ring=14, sz=0.3)                                         # silver belly
    tube([(x0 + u * L, 0.02, 0.11 + D * 0.42) for u in (-0.32, -0.1, 0.15, 0.3)], [0.015, 0.02, 0.02, 0.012],
         M("#7ab0c8", 0.1, 0.7), ring=6)                                                    # iridescent line
    for k in range(8):                                                                   # yellow finlets
        u = -0.42 + k * 0.035
        for s, h in ((-1, 0.26), (1, 0.2)):
            p = (x0 + u * L, s * D * (0.13 + 0.03 * k), 0.11 + D * 0.32)
            cone_to(p, (p[0] - 0.02, p[1] + s * 0.05, p[2]), 0.012, M("#f2c82a", 0.3))
    gprism([(x0 - 0.5 * L, 0.0), (x0 - 0.62 * L, -0.42), (x0 - 0.55 * L, 0.0), (x0 - 0.62 * L, 0.42)],
           0.11 + D * 0.27, 0.11 + D * 0.32, M("#1f3a6a", 0.3, 0.4))                        # crescent tail
    for s in (-1, 1):
        gprism([(x0 - 0.05 * L, s * 0.27), (x0 + 0.08 * L, s * 0.29), (x0 - 0.12 * L, s * 0.42)],
               0.11 + D * 0.3, 0.11 + D * 0.33, M("#1f3a6a", 0.3, 0.4))                     # dorsal/anal
        gprism([(x0 - 0.42 * L, s * 0.06), (x0 - 0.48 * L, s * 0.06), (x0 - 0.45 * L, s * 0.1)],
               0.11 + D * 0.35, 0.11 + D * 0.4, M("#3a4a5a", 0.4))                           # keels
    gprism([(x0 + 0.22 * L, 0.05), (x0 + 0.02 * L, 0.2), (x0 + 0.06 * L, 0.04)], 0.11 + D * 0.42, 0.11 + D * 0.44,
           M("#2a3a5a", 0.3, 0.4))                                                          # pectoral
    hx = x0 + 0.4 * L
    gsph(hx, -0.06, 0.11 + D * 0.42, 0.05, M("#f2e8c8", 0.1))
    gsph(hx + 0.01, -0.06, 0.11 + D * 0.45, 0.032, M(BLACK, 0.05))
    gsph(hx + 0.02, -0.07, 0.11 + D * 0.47, 0.01, M(WHITE, 0.05, 0, 0.5))
    tube([(hx - 0.12, -0.25, 0.11 + D * 0.4), (hx - 0.14, 0.0, 0.11 + D * 0.44), (hx - 0.12, 0.22, 0.11 + D * 0.38)], 0.012,
         M("#2a3a5a", 0.3), ring=6)                                                          # gill cover
    tube([(hx + 0.18, -0.04, 0.11 + D * 0.3), (hx + 0.22, 0.02, 0.11 + D * 0.3)], 0.012, M("#5a3a3a"), ring=6)
    tube([(hx + 0.25, 0.0, 0.2), (hx + 0.32, 0.0, 0.32), (hx + 0.36, -0.05, 0.38), (hx + 0.32, -0.1, 0.35)], 0.012,
         M("#c8ccd2", 0.15, 0.95), ring=8)                                                   # gaff hook
    gbox(x0 - 0.3, 0.28, x0 + 0.05, 0.36, 0.2, 0.205, M("#f1efe8", 0.6))                      # auction tag
    gbox(x0 - 0.28, 0.3, x0 - 0.05, 0.32, 0.205, 0.207, M("#c82a2a"))
    gcyl(x0 - 0.12, 0.33, 0.012, 0.2, 0.21, M("#c82a2a"), 8)
    lemon_half(2.3, 0.3, 0.09, 0.04)
    parsley(2.25, -0.3, 0.1)


def market_barrow():
    """Costermonger's barrow: big spoked wheels, tilted trays piled with fruit."""
    for x in (0.55,):
        for y in (-0.42, 0.42):
            o = gtorus(0, 0, 0, 0.3, 0.025, M("#3a2a1a", 0.6), 32)
            spin(o, (math.pi / 2, 0, 0), (0, 0, 0)); move(o, (x, -y, 0.32))
            o2 = gtorus(0, 0, 0, 0.27, 0.02, M("#c8201e", 0.5), 32)
            spin(o2, (math.pi / 2, 0, 0), (0, 0, 0)); move(o2, (x, -y, 0.32))
            for k in range(12):
                a = k * math.tau / 12
                tube([(x, y, 0.32), (x + math.cos(a) * 0.27, y, 0.32 + math.sin(a) * 0.27)], 0.008, M("#c8201e", 0.5), ring=5)
            gcyl_y(y - 0.03, y + 0.03, x, 0.32, 0.04, M("#3a2a1a", 0.5), 16)
    gcyl_y(-0.44, 0.44, 0.55, 0.32, 0.015, M("#3a3d44", 0.4, 0.7), 8)                        # axle
    body = M("#2f6f4a", 0.5)
    gbox(-0.42, -0.36, 2.3, 0.36, 0.38, 0.42, body, 0.01)                                    # bed
    for y in (-0.36, 0.33):
        gbox(-0.42, y, 2.3, y + 0.03, 0.38, 0.5, body)
    for x in (-0.42, 2.27):
        gbox(x, -0.36, x + 0.03, 0.36, 0.38, 0.5, body)
    for y0, y1 in ((-0.37, -0.33), (0.33, 0.37)):                                         # painted rim
        gbox(-0.42, y0, 2.3, y1, 0.5, 0.52, M("#f2d04b", 0.4))
    for x0, x1 in ((-0.42, -0.38), (2.26, 2.3)):
        gbox(x0, -0.37, x1, 0.37, 0.5, 0.52, M("#f2d04b", 0.4))
    for y in (-0.25, 0.25):                                                              # handles
        tube([(2.3, y, 0.45), (2.42, y, 0.43), (2.45, y, 0.4)], 0.02, M(WOOD, 0.4), ring=8)
        gcyl(-0.35, y, 0.02, 0.0, 0.38, M(WOOD_D, 0.5), 8)                                      # rest legs
    # produce in tilted trays, heaped
    gbox(-0.38, -0.32, 0.5, 0.32, 0.42, 0.46, M("#1e4a2a", 0.6))
    for k in range(20):
        apple(-0.32 + (k % 5) * 0.18, -0.26 + (k // 5) * 0.15, 0.47 + 0.03 * math.sin(k), 0.045,
              ("#c8201e", "#7ab84a")[k % 4 == 0])
    for k in range(16):
        orange(0.62 + (k % 4) * 0.17, -0.25 + (k // 4) * 0.16, 0.46 + 0.03 * math.sin(k * 1.3), 0.045)
    banana_bunch(1.4, -0.15, 0.46, 0.3)
    banana_bunch(1.5, 0.12, 0.46, -0.2)
    grapes(1.85, -0.15, 0.46)
    grapes(1.95, 0.12, 0.46)
    for k in range(6):
        gsph(2.15, -0.25 + k * 0.1, 0.48, 0.045, M("#c8d84a", 0.5), (1, 1, 1.25))           # pears
    for x, c in ((0.0, "#f2d04b"), (0.85, "#f1efe8"), (1.65, "#f2d04b")):
        price_tag(x, 0.3, 0.5, c)
    gbox(0.8, -0.37, 1.4, -0.365, 0.38, 0.47, M("#f1efe8", 0.7))                              # sign board
    for k in range(3):
        gbox(0.85, -0.372, 1.35 - k * 0.15, -0.368, 0.44 - k * 0.025, 0.452 - k * 0.025, M("#c8201e"))
    gcyl(2.0, 0.28, 0.06, 0.42, 0.5, M("#c8ccd2", 0.2, 0.9), 16)                              # weighing pan
    gcyl(2.0, 0.28, 0.01, 0.5, 0.56, M("#3a3d44", 0.4, 0.7), 8)


def rice_stack():
    """Pallet of rice sacks stacked round a corner, roped, top sacks printed."""
    pallet(-0.45, -0.45, 1.45, 0.45)
    pallet(-0.45, 0.45, 0.45, 1.45)
    cols = [("#f4f2ea", "#d8d4c8"), ("#f0ece0", "#d4ccb8")]
    for layer in range(3):
        z = 0.065 + layer * 0.17
        if layer % 2 == 0:
            spots = [(0.0, -0.2, 0.0), (0.0, 0.2, 0.0), (1.0, -0.2, 0.0), (1.0, 0.2, 0.0), (-0.2, 1.0, math.pi / 2), (0.2, 1.0, math.pi / 2)]
        else:
            spots = [(-0.2, 0.0, math.pi / 2), (0.2, 0.0, math.pi / 2), (0.8, 0.0, math.pi / 2), (1.2, 0.0, math.pi / 2),
                     (0.0, 0.8, 0.0), (0.0, 1.2, 0.0)]
        for k, (x, y, a) in enumerate(spots):
            lab = ("#c82a2a", "#f2d04b") if layer == 2 else None
            sack_lying(x, y, z, 0.82 if a == 0.0 else 0.82, 0.38, 0.17, *cols[(k + layer) % 2], ang=a, label=lab)
    tube([(-0.44, -0.44, 0.45), (1.44, -0.44, 0.45), (1.44, 0.44, 0.45), (0.44, 0.44, 0.45), (0.44, 1.44, 0.45),
          (-0.44, 1.44, 0.45), (-0.44, -0.44, 0.45)], 0.008, M("#c8a060", 0.9), ring=5)          # rope
    gbox(1.2, 0.44, 1.42, 0.45, 0.1, 0.3, M("#f1efe8", 0.7))                                  # manifest
    for k in range(4):
        gbox(1.22, 0.452, 1.4 - k * 0.03, 0.455, 0.25 - k * 0.04, 0.26 - k * 0.04, M(BLACK))


def swordfish():
    """Swordfish on a long ice tray: sail fin, sword bill, sickle tail."""
    steel_tray(-0.44, -0.4, 3.44, 0.4, 0.0, 0.1)
    ice_bed(-0.4, -0.36, 3.4, 0.36, 0.08, 220, 13)
    L = 2.3
    x0 = 1.0
    prof = [(-0.5, 0.03), (-0.4, 0.12), (-0.25, 0.3), (-0.05, 0.42), (0.15, 0.44), (0.32, 0.36), (0.45, 0.2), (0.5, 0.08)]
    D = 0.5
    tube([(x0 + u * L, 0.0, 0.1 + D * 0.3) for u, _ in prof], [D * r for _, r in prof], M("#6a7a9a", 0.15, 0.6), ring=22, sz=0.42)
    tube([(x0 + u * L, -D * 0.12, 0.1 + D * 0.34) for u, _ in prof[1:-1]], [D * r * 0.75 for _, r in prof[1:-1]],
         M("#3a3a6a", 0.2, 0.5), ring=16, sz=0.32)
    tube([(x0 + u * L, D * 0.18, 0.1 + D * 0.27) for u, _ in prof[2:-2]], [D * r * 0.5 for _, r in prof[2:-2]],
         M("#e8eaf0", 0.15, 0.6), ring=14, sz=0.3)
    tube([(x0 + 0.5 * L, 0.0, 0.1 + D * 0.3), (x0 + 0.75 * L, 0.0, 0.1 + D * 0.3), (3.4, 0.0, 0.1 + D * 0.3)], [0.035, 0.022, 0.003],
         M("#2a2a3a", 0.2, 0.4), ring=10, sz=0.5)                                            # sword
    gprism([(x0 + 0.28 * L, -0.15), (x0 + 0.38 * L, -0.12), (x0 + 0.3 * L, -0.42), (x0 + 0.2 * L, -0.38)],
           0.1 + D * 0.33, 0.1 + D * 0.36, M("#2a2a4a", 0.3, 0.3))                           # tall dorsal
    for k in range(5):
        tube([(x0 + (0.22 + k * 0.03) * L, -0.14, 0.1 + D * 0.365), (x0 + (0.2 + k * 0.03) * L, -0.38, 0.1 + D * 0.365)], 0.004,
             M("#1a1a3a", 0.4), ring=4)
    gprism([(x0 - 0.5 * L, 0.0), (x0 - 0.62 * L, -0.38), (x0 - 0.55 * L, 0.0), (x0 - 0.62 * L, 0.38)], 0.1 + D * 0.27,
           0.1 + D * 0.32, M("#2a2a4a", 0.3, 0.3))
    gprism([(x0 + 0.25 * L, 0.08), (x0 + 0.05 * L, 0.32), (x0 + 0.1 * L, 0.06)], 0.1 + D * 0.42, 0.1 + D * 0.44, M("#2a2a4a", 0.3, 0.3))
    hx = x0 + 0.42 * L
    gsph(hx, -0.05, 0.1 + D * 0.42, 0.05, M("#e8f0f8", 0.1))
    gsph(hx + 0.01, -0.05, 0.1 + D * 0.45, 0.034, M("#1a2a4a", 0.05))
    gsph(hx + 0.02, -0.06, 0.1 + D * 0.47, 0.01, M(WHITE, 0.05, 0, 0.5))
    tube([(hx - 0.1, -0.2, 0.1 + D * 0.4), (hx - 0.12, 0.0, 0.1 + D * 0.44), (hx - 0.1, 0.18, 0.1 + D * 0.38)], 0.01, M("#2a2a4a"), ring=6)
    for x in (0.0, 1.5, 3.1):
        lemon_half(x, 0.3, 0.09, 0.035)
        parsley(x + 0.15, -0.3, 0.1)
    price_tag(3.25, -0.25, 0.1)


def checkout():
    """Supermarket checkout: belt along the bar, scanner and till, bagging on the foot."""
    body = M("#e8e6e0", 0.4)
    gbox(-0.44, -0.4, 2.44, 0.4, 0.0, 0.38, body, 0.02)                                      # counter
    gbox(-0.44, 0.38, 2.44, 0.41, 0.05, 0.36, M("#2a5aa8", 0.4))                             # front panel stripe
    for k in range(6):
        gbox(-0.4 + k * 0.48, 0.405, -0.1 + k * 0.48, 0.41, 0.1, 0.3, M("#3a6ab8", 0.4))
    gbox(-0.44, -0.4, 2.44, 0.4, 0.38, 0.4, M("#c8ccd2", 0.2, 0.8))                          # steel top
    gbox(0.3, -0.3, 2.42, 0.3, 0.4, 0.42, M("#1c1d21", 0.7))                                  # belt
    for k in range(40):
        x = 0.32 + k * 0.052
        gbox(x, -0.29, x + 0.01, 0.29, 0.42, 0.423, M("#2a2d33", 0.7))
    for s in (-1, 1):
        gbox(0.3, s * 0.31 - 0.02, 2.42, s * 0.31 + 0.02, 0.4, 0.46, M("#c8ccd2", 0.2, 0.8))   # belt guards
    gcyl_y(-0.3, 0.3, 0.3, 0.41, 0.02, chrome(), 16)
    # groceries on the belt
    gbox(2.1, -0.2, 2.24, -0.06, 0.42, 0.62, M(WHITE, 0.4))                                   # milk carton
    gprism([(2.1, -0.2), (2.24, -0.2), (2.24, -0.06), (2.1, -0.06)], 0.62, 0.64, M("#2a5aa8", 0.4))
    gcyl(2.2, -0.13, 0.015, 0.64, 0.66, M(RED, 0.3))
    gbox(1.75, -0.25, 1.95, -0.18, 0.42, 0.7, M("#f2c82a", 0.4))                              # cereal box
    gbox(1.76, -0.26, 1.94, -0.255, 0.5, 0.66, M("#c8201e", 0.4))
    gsph(1.85, -0.262, 0.6, 0.04, M(WHITE, 0.3), (1, 0.2, 1))
    banana_bunch(1.45, 0.05, 0.42, 0.4)
    gbox(1.1, -0.2, 1.4, 0.0, 0.42, 0.53, M("#d8a868", 0.6), 0.04)                            # loaf
    for k in range(4):
        tube([(1.15 + k * 0.07, -0.21, 0.5), (1.15 + k * 0.07, -0.1, 0.535), (1.15 + k * 0.07, 0.01, 0.5)], 0.006,
             M("#b88848", 0.6), ring=4)
    gbox(0.75, 0.0, 0.98, 0.2, 0.42, 0.48, M("#b8a890", 0.8))                                 # egg box
    for k in range(6):
        gsph(0.79 + (k % 3) * 0.075, 0.05 + (k // 3) * 0.1, 0.49, 0.03, M("#c89a6a", 0.6), (1, 1, 0.6))
    gbox(0.66, -0.29, 0.7, 0.29, 0.42, 0.47, M("#e8e6e0", 0.3))                                # divider bar
    for k in range(3):
        tomato(1.0 + k * 0.08, 0.2, 0.42, 0.035)
    # scanner, till and card reader at the corner
    gbox(-0.2, -0.3, 0.25, 0.3, 0.4, 0.42, M("#1c1d21", 0.3))
    gbox(-0.1, -0.15, 0.15, 0.15, 0.42, 0.425, M("#6a1a1a", 0.05, 0, 0.9))                    # scanner glass
    gbox(-0.42, -0.4, -0.2, -0.05, 0.4, 0.62, M("#3a3d44", 0.4))                               # till
    gbox(-0.41, -0.38, -0.21, -0.36, 0.48, 0.6, M("#3aa8d8", 0.1, 0, 0.8))                      # screen
    for k in range(12):
        gbox(-0.4 + (k % 4) * 0.05, -0.32 + (k // 4) * 0.05, -0.37 + (k % 4) * 0.05, -0.29 + (k // 4) * 0.05, 0.62, 0.63,
             M((WHITE, "#f2c82a")[k == 11], 0.3))
    tube([(-0.3, -0.05, 0.62), (-0.3, 0.0, 0.66), (-0.3, 0.06, 0.6), (-0.3, 0.1, 0.41)], 0.008, M(WHITE, 0.5), ring=4, sz=4)  # receipt
    gbox(-0.15, 0.18, -0.05, 0.3, 0.4, 0.48, M("#1c1d21", 0.3), 0.01)                          # card reader
    gbox(-0.14, 0.19, -0.06, 0.25, 0.48, 0.485, M("#5ad88a", 0.1, 0, 1.2))
    gcyl(-0.35, 0.3, 0.025, 0.4, 0.78, chrome(), 10)                                            # lane light
    gbox(-0.42, 0.24, -0.28, 0.36, 0.7, 0.78, M("#2a5aa8", 0.3))
    gbox(-0.4, 0.235, -0.3, 0.24, 0.72, 0.76, M(WHITE, 0.3, 0, 1.0))
    # bagging area on the foot cell
    gbox(-0.44, 0.4, 0.44, 1.44, 0.0, 0.3, body, 0.02)
    gbox(-0.44, 0.4, 0.44, 1.44, 0.3, 0.32, M("#c8ccd2", 0.2, 0.8))
    for k, (x, y) in enumerate(((-0.15, 0.75), (0.15, 1.15))):                              # carrier bags
        gbox(x - 0.16, y - 0.1, x + 0.16, y + 0.1, 0.32, 0.6, M(("#f2c82a", "#f1efe8")[k], 0.5), 0.03)
        for s in (-1, 1):
            tube([(x + s * 0.1, y - 0.08, 0.6), (x + s * 0.1, y, 0.68), (x + s * 0.1, y + 0.08, 0.6)], 0.008,
                 M(("#f2c82a", "#f1efe8")[k], 0.5), ring=5)
        gsph(x, y, 0.62, 0.08, M("#7ab84a", 0.6), (1.4, 0.9, 0.6))                            # leafy veg poking out
        gcyl(x + 0.08, y + 0.02, 0.03, 0.55, 0.7, M(WHITE, 0.3))                               # bottle top
    gbox(0.25, 1.3, 0.42, 1.42, 0.32, 0.34, M("#2a5aa8", 0.4))                                  # bag dispenser


def manta_ray():
    """Manta ray on an ice bed: wide wings across the bar, whip tail down the stem."""
    steel_tray(-0.44, -0.44, 2.44, 0.44, 0.0, 0.08)
    steel_tray(0.56, 0.4, 1.44, 1.44, 0.0, 0.08)
    ice_bed(-0.4, -0.4, 2.4, 0.4, 0.06, 140, 17)
    ice_bed(0.6, 0.4, 1.4, 1.4, 0.06, 50, 19)
    top = M("#3a3a4a", 0.25, 0.3)
    wing = [(1.0, -0.38), (1.35, -0.3), (1.9, -0.15), (2.42, 0.05), (1.95, 0.15), (1.4, 0.3), (1.12, 0.38),
            (0.88, 0.38), (0.6, 0.3), (0.05, 0.15), (-0.42, 0.05), (0.1, -0.15), (0.65, -0.3)]
    gprism(wing, 0.09, 0.12, M("#f0eee8", 0.3))                                               # white belly edge
    gprism([(1.0 + (x - 1.0) * 0.97, y * 0.95 - 0.01) for x, y in wing], 0.12, 0.15, top)
    gsph(1.0, 0.0, 0.15, 0.3, top, (1.2, 1.2, 0.35))                                          # body hump
    for k in range(6):                                                                   # pale shoulder patches
        s = -1 if k < 3 else 1
        gsph(1.0 + s * (0.35 + (k % 3) * 0.18), -0.08 + (k % 3) * 0.03, 0.15, 0.07 - (k % 3) * 0.015, M("#d8d8d0", 0.3),
             (1.6, 0.8, 0.2))
    for k in range(12):                                                                  # spots
        gsph(0.4 + rnd(k, 3) * 1.2, -0.15 + rnd(k, 5) * 0.3, 0.155, 0.012, M("#1a1a24"), (1, 1, 0.3))
    for s in (-1, 1):                                                                    # cephalic fins
        tube([(1.0 + s * 0.12, -0.36, 0.16), (1.0 + s * 0.14, -0.43, 0.17), (1.0 + s * 0.1, -0.47, 0.17)], [0.035, 0.03, 0.01],
             top, ring=10, sz=0.6)
        gsph(1.0 + s * 0.2, -0.3, 0.19, 0.02, M(BLACK, 0.05))
        gsph(1.0 + s * 0.2, -0.305, 0.2, 0.007, M(WHITE, 0.05, 0, 0.4))
    gbox(0.9, -0.42, 1.1, -0.38, 0.12, 0.14, M("#1a1a24", 0.4))                                # mouth
    for k in range(5):                                                                   # gill slits (on top for read)
        for s in (-1, 1):
            tube([(1.0 + s * 0.15, -0.1 + k * 0.04, 0.17), (1.0 + s * 0.22, -0.1 + k * 0.04, 0.165)], 0.004, M("#2a2a3a"), ring=4)
    gprism([(0.97, 0.3), (1.03, 0.3), (1.0, 0.42)], 0.15, 0.2, top)                           # dorsal nub
    tube([(1.0, 0.32, 0.13), (1.02, 0.7, 0.11), (0.96, 1.05, 0.1), (1.04, 1.42, 0.09)], [0.035, 0.02, 0.01, 0.002], top, ring=10)
    for x in (-0.2, 2.2):
        lemon_half(x, -0.3, 0.07, 0.035)
    parsley(1.3, 1.2, 0.08)
    price_tag(0.7, 1.25, 0.08)


def prize_pumpkin():
    """Prize-winning giant pumpkin on a pallet: deep ribs, gnarled stalk, rosette."""
    pallet(-0.45, -0.45, 1.45, 1.45)
    cx, cy = 0.5, 0.5
    n = 14
    for k in range(n):                                                                   # ribs
        a = k * math.tau / n
        gsph(cx + math.cos(a) * 0.38, cy + math.sin(a) * 0.38, 0.36, 0.42, M(("#f28a1a", "#e87a10")[k % 2], 0.55),
             (0.75, 0.75, 0.68))
    gsph(cx, cy, 0.38, 0.62, M("#f09020", 0.55), (1, 1, 0.58))
    for k in range(n):                                                                   # rib grooves
        a = (k + 0.5) * math.tau / n
        pts = [(cx + math.cos(a) * r, cy + math.sin(a) * r, z) for r, z in ((0.12, 0.72), (0.45, 0.62), (0.66, 0.38), (0.6, 0.15))]
        tube(pts, 0.012, M("#c86a10", 0.6), ring=5)
    for k in range(20):                                                                  # warts and scars
        a = k * 2.4
        r = 0.3 + 0.3 * rnd(k)
        gsph(cx + math.cos(a) * r, cy + math.sin(a) * r, 0.72 - r * 0.45, 0.015, M("#d8a040", 0.6))
    tube([(cx, cy, 0.7), (cx + 0.02, cy - 0.03, 0.76), (cx + 0.08, cy - 0.05, 0.78), (cx + 0.13, cy - 0.02, 0.77)],
         [0.06, 0.05, 0.04, 0.03], M("#6a7a3a", 0.8), ring=12)                               # stalk
    for k in range(5):
        a = k * math.tau / 5
        tube([(cx, cy, 0.7), (cx + math.cos(a) * 0.08, cy + math.sin(a) * 0.08, 0.7)], 0.02, M("#5a6a2a", 0.8), ring=6)
    for k in range(3):                                                                   # leaves and tendrils
        a = 2.0 + k * 1.1
        lx, ly = cx + math.cos(a) * 0.35, cy + math.sin(a) * 0.35
        gsph(lx, ly, 0.66 - 0.05 * k, 0.12, M("#4a8a3a", 0.7), (1.3, 1.0, 0.15))
        for j in range(5):
            tube([(lx, ly, 0.68 - 0.05 * k), (lx + math.cos(a + j * 0.6) * 0.12, ly + math.sin(a + j * 0.6) * 0.1, 0.67 - 0.05 * k)],
                 0.004, M("#a8d080", 0.6), ring=4)
        coil = [(lx + math.cos(t * 4) * 0.04 + t * 0.1, ly + math.sin(t * 4) * 0.04, 0.68 - 0.05 * k + t * 0.03) for t in [i / 20 for i in range(21)]]
        tube(coil, 0.004, M("#6a9a3a", 0.6), ring=4)
    # prize rosette on a ribbon
    tube([(cx + 0.55, cy + 0.3, 0.5), (cx + 0.62, cy + 0.35, 0.35), (cx + 0.6, cy + 0.4, 0.2)], 0.015, M("#2a5aa8", 0.5), ring=5, sz=3)
    for k in range(12):
        a = k * math.tau / 12
        gsph(cx + 0.55 + math.cos(a) * 0.05, cy + 0.3, 0.5 + math.sin(a) * 0.05, 0.025, M("#2a5aa8", 0.5), (1, 0.3, 1))
    gsph(cx + 0.56, cy + 0.3, 0.5, 0.035, M("#e0b040", 0.3, 0.8), (1, 0.4, 1))
    gbox(1.15, 1.25, 1.44, 1.44, 0.065, 0.2, M("#1c1d21", 0.8))                                 # chalkboard weight
    for k in range(3):
        gbox(1.18, 1.27 + k * 0.05, 1.4 - k * 0.04, 1.29 + k * 0.05, 0.2, 0.202, M(WHITE, 0.9))


def coffee_pallet():
    """Pallet of burlap coffee sacks two layers high, one opened with a scoop."""
    pallet(-0.45, -0.45, 1.45, 1.45)
    origins = [("#2a5a2a", "#e8dcc0"), ("#8a2a1a", "#e8dcc0"), ("#2a3a7a", "#e8dcc0")]
    for layer in range(2):
        z = 0.065 + layer * 0.2
        if layer == 0:
            spots = [(0.5, -0.2, 0.0), (0.5, 0.2, 0.0), (0.5, 0.8, 0.0), (0.5, 1.2, 0.0)]
            L = 1.85
        else:
            spots = [(-0.2, 0.5, math.pi / 2), (0.2, 0.5, math.pi / 2), (0.8, 0.5, math.pi / 2), (1.2, 0.5, math.pi / 2)]
            L = 1.85
        for k, (x, y, a) in enumerate(spots):
            sack_lying(x, y, z, L, 0.4, 0.2, BURLAP, BURLAP_D, ang=a, label=origins[(k + layer) % 3])
    # an opened sack on top
    z = 0.47
    gsph(1.1, 0.0, z, 0.2, M(BURLAP, 0.95), (1.6, 1.2, 0.35))
    gtorus(1.1, 0.0, z + 0.05, 0.15, 0.025, M(BURLAP_D, 0.95), 24)
    for k in range(40):
        a, rr = k * 2.399, 0.14 * math.sqrt((k + 0.5) / 40)
        gsph(1.1 + math.cos(a) * rr, math.sin(a) * rr, z + 0.06 + 0.04 * (1 - rr / 0.15), 0.012,
             M(("#4a2a14", "#5a3418", "#3a2010")[k % 3], 0.4), (1.3, 0.9, 0.7))
    tube([(1.2, 0.05, z + 0.1), (1.3, 0.12, z + 0.18), (1.38, 0.18, z + 0.22)], 0.012, M(WOOD_L, 0.4), ring=8)
    gcyl(1.17, 0.03, 0.05, z + 0.05, z + 0.12, M("#c8ccd2", 0.2, 0.9), 16)
    gbox(1.15, 1.45, 1.42, 1.455, 0.1, 0.3, M("#f1efe8", 0.7))
    for k in range(4):
        gbox(1.17, 1.455, 1.4 - k * 0.04, 1.46, 0.25 - k * 0.035, 0.26 - k * 0.035, M(BLACK))


def sausages():
    """String of butcher's sausages snaking along an S of marble slab."""
    ctrl = [(2.38, 0.0, 0), (1.6, 0.05, 0), (1.1, 0.25, 0), (0.95, 0.75, 0), (0.45, 1.0, 0), (-0.38, 1.0, 0)]
    flat = [p[:2] for p in smooth_path(ctrl, 120)]
    along(flat, -0.38, 0.38, 0.0, 0.05, M("#e8e6e0", 0.15))                                 # marble slab
    for i in range(0, len(flat), 7):                                                     # veining
        x, y = flat[i]
        a, b = _lateral(flat, i, -0.3), _lateral(flat, i + 3 if i + 3 < len(flat) else i, 0.25)
        tube([(a[0], a[1], 0.05), (x, y, 0.051), (b[0], b[1], 0.05)], 0.003, M("#a8a8b0", 0.3), ring=4)
    along(flat, -0.3, 0.3, 0.05, 0.055, M("#f4ecdc", 0.8))                                   # butcher's paper
    n = len(flat)
    links = 10
    per = n // links
    for k in range(links):
        seg = flat[k * per + 1:(k + 1) * per]
        m = len(seg)
        if m < 3:
            continue
        rad = [0.015 + 0.06 * math.sin(math.pi * j / (m - 1)) ** 0.5 for j in range(m)]
        pts = [(x, y, 0.055 + rad[j] * 0.9) for j, (x, y) in enumerate(seg)]
        tube(pts, rad, M(("#b8603a", "#a8502a")[k % 2], 0.25), ring=14, sz=0.9)
        for j in range(2, m - 2, 3):                                                     # herb flecks
            T, S, U = _frame2(pts, j)
            q = _off(pts[j], (U, rad[j] * 0.85), (S, (rnd(j, k) - 0.5) * rad[j]))
            gsph(q[0], q[1], q[2], 0.005, M("#3a5a2a", 0.6))
        q = _off(pts[m // 2], (_frame2(pts, m // 2)[2], rad[m // 2] * 0.88), (_frame2(pts, m // 2)[1], rad[m // 2] * 0.3))
        gsph(q[0], q[1], q[2], rad[m // 2] * 0.35, M("#e8a080", 0.05, 0, 0.3), (2.2, 0.6, 0.2))     # glossy shine
        a = seg[-1]
        b = flat[min(n - 1, (k + 1) * per + 1)]
        tube([(a[0], a[1], 0.066), (b[0], b[1], 0.066)], 0.008, M("#c87a5a", 0.4), ring=6)       # twisted link
        gtorus((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.066, 0.01, 0.004, M("#f2e8d8", 0.8), 10)  # string tie
    for i in (20, 60, 100):                                                              # rosemary sprigs
        x, y = _lateral(flat, i, 0.22)
        tube([(x - 0.08, y, 0.06), (x + 0.08, y + 0.02, 0.06)], 0.004, M("#5a4a2a"), ring=4)
        for k in range(8):
            cone_to((x - 0.07 + k * 0.02, y + 0.01, 0.06), (x - 0.07 + k * 0.02 + 0.01, y + (0.04 if k % 2 else -0.03), 0.062), 0.006,
                    M("#3a6a3a", 0.7))
    gcyl(2.3, 0.3, 0.04, 0.05, 0.07, M("#c8ccd2", 0.2, 0.9), 16)                               # butcher's hook base
    tube([(2.3, 0.3, 0.07), (2.3, 0.3, 0.3), (2.34, 0.3, 0.36), (2.38, 0.3, 0.3)], 0.008, M("#c8ccd2", 0.15, 0.95), ring=8)
    price_tag(-0.3, 0.75, 0.05)


def eel():
    """Conger eel laid along an S of crushed ice: ribbon fin, gaping mouth."""
    ctrl = [(2.38, 0.0, 0), (1.6, 0.05, 0), (1.1, 0.25, 0), (0.95, 0.75, 0), (0.45, 1.0, 0), (-0.38, 1.0, 0)]
    flat = [p[:2] for p in smooth_path(ctrl, 100)]
    along(flat, -0.38, 0.38, 0.0, 0.05, M("#b8bec6", 0.3, 0.3))                             # steel tray
    along(flat, -0.35, 0.35, 0.05, 0.07, M("#eef8fb", 0.3))                                  # ice bed
    for s in (-1, 1):
        along(flat, s * 0.38 - 0.02, s * 0.38 + 0.02, 0.0, 0.11, M("#c8ccd2", 0.25, 0.3))
    for i in range(0, len(flat), 2):                                                     # crushed ice along it
        for k in range(3):
            x, y = _lateral(flat, i, (rnd(i, k) - 0.5) * 0.6)
            s = 0.02 + 0.015 * rnd(i, k + 2)
            o = gbox(x - s, y - s, x + s, y + s, 0.05, 0.05 + s * 1.3, M((ICE, "#e8f6fb")[k % 2], 0.05, 0.1), 0.005)
            rot_z(o, rnd(i, k + 4) * 90)
    n = len(flat)
    rad = [0.015 + 0.105 * math.sin(min(1.0, (i / (n - 1)) * 1.3) * math.pi / 2) for i in range(n)]
    pts = [(x, y, 0.08 + rad[i] * 0.6) for i, (x, y) in enumerate(flat)]
    tube(pts, rad, M("#3a4450", 0.2, 0.3), ring=18, sz=0.7)
    tube([_off(p, (_frame2(pts, i)[2], -rad[i] * 0.2), (_frame2(pts, i)[1], rad[i] * 0.2)) for i, p in enumerate(pts)][3:-3],
         [r * 0.75 for r in rad[3:-3]], M("#d8dce0", 0.2, 0.5), ring=12, sz=0.6)           # pale belly side
    fin = [_off(p, (_frame2(pts, i)[2], rad[i] * 0.68)) for i, p in enumerate(pts)][2:-12]
    tube(fin, 0.008, M("#3a4450", 0.3), ring=6, sz=3.0)                                    # ribbon dorsal fin
    tube([_off(p, (_frame2(pts, i)[1], -rad[i] * 0.7)) for i, p in enumerate(pts)][2:-30], 0.006, M("#3a4450", 0.3), ring=6, sz=2.5)
    for i in range(6, n - 10, 4):                                                        # lateral line pores
        q = _off(pts[i], (_frame2(pts, i)[2], rad[i] * 0.6), (_frame2(pts, i)[1], rad[i] * 0.4))
        gsph(q[0], q[1], q[2], 0.004, M(WHITE, 0.3))
    h = pts[-1]
    T, S, U = _frame2(pts, n - 1)
    R = rad[-1]
    head = [h, _off(h, (T, 0.06), (U, 0.005)), _off(h, (T, 0.12), (U, -0.005)), _off(h, (T, 0.16), (U, -0.012))]
    tube(head, [R, R * 0.9, R * 0.6, R * 0.2], M("#3a4450", 0.2, 0.3), ring=18, sz=0.7)
    for s_ in (-1, 1):
        e = _off(h, (T, 0.08), (S, s_ * R * 0.5), (U, R * 0.45))
        gsph(e[0], e[1], e[2], 0.022, M("#c8d0d8", 0.1))
        e2 = _off(e, (U, 0.008), (T, 0.006))
        gsph(e2[0], e2[1], e2[2], 0.012, M(BLACK, 0.05))
        f0 = _off(h, (T, -0.04), (S, s_ * R * 0.8))
        gprism([f0[:2], _off(f0, (T, -0.05), (S, s_ * 0.07))[:2], _off(f0, (T, 0.02), (S, s_ * 0.05))[:2]], h[2] - 0.01, h[2],
               M("#2a323c", 0.3))                                                           # pectoral fins
    m0 = _off(h, (T, 0.15), (U, -R * 0.3))
    gsph(m0[0], m0[1], m0[2], R * 0.35, M("#8a3a3a", 0.4), (1.2, 1.2, 0.5))                   # gaping mouth
    for k in range(5):
        for s_ in (-1, 1):
            q = _off(h, (T, 0.1 + k * 0.012), (S, s_ * R * 0.25), (U, -R * 0.1))
            cone_to(q, _off(q, (U, -0.018)), 0.003, M(WHITE, 0.3))
    lemon_half(-0.25, 0.75, 0.05, 0.035)
    parsley(-0.2, 1.25, 0.06)
    price_tag(2.25, 0.3, 0.05)


OBJECTS = [coffee_sack, rice_sack, flour_sack, veg_crate, fish_box, fish_tray, tuna, market_barrow, rice_stack,
           swordfish, checkout, manta_ray, prize_pumpkin, coffee_pallet, sausages, eel]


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
