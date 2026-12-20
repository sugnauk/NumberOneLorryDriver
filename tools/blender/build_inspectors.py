"""Inspectors, Parcel Post style: British postal inspectors in tunics with red
piping, peaked caps and brass buttons, each on a clockwork wind-up base.
The Chief is the depot boss: white hard hat, gold-trimmed long coat, shades.

Run with the bpy venv:
    python tools/blender/build_inspectors.py [-- OUTDIR] [-- names...]
Writes inspector_<name>.glb (rookie, jobsworth, perfectionist, veteran,
manager, chief). Each figure faces +X, stands on the origin, ~1.05 tall.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import bpy  # noqa: E402,F401
import build_assets as ba  # noqa: E402
from build_assets import box, cyl, sphere, cone, mat, spin, smooth_sides, reset, export  # noqa: E402

ba.PALETTE.update({
    "post_red": (0.78, 0.12, 0.12),
    "post_navy": (0.10, 0.14, 0.30),
    "post_grey": (0.46, 0.50, 0.56),
    "post_blue": (0.18, 0.30, 0.62),
    "greatcoat": (0.42, 0.28, 0.17),
    "chief_coat": (0.93, 0.91, 0.85),
    "leather": (0.45, 0.26, 0.13),
    "leather_dark": (0.26, 0.15, 0.08),
    "moustache": (0.30, 0.20, 0.12),
    "ginger": (0.80, 0.42, 0.15),
    "brow_dark": (0.18, 0.12, 0.08),
    "white_hair": (0.90, 0.89, 0.86),
    "tablet": (0.12, 0.13, 0.15),
    "screen": (0.35, 0.85, 0.95),
    "tea": (0.45, 0.25, 0.10),
    "paper": (0.97, 0.96, 0.92),
    "ink_blue": (0.15, 0.25, 0.65),
    "lens": (0.08, 0.10, 0.14),
    "gold": (0.95, 0.75, 0.25),
    "ribbon_green": (0.15, 0.55, 0.30),
    "ribbon_blue": (0.20, 0.35, 0.75),
})


def brass():
    return mat("brass", metal=0.8, rough=0.3)


def gold():
    return mat("gold", metal=0.9, rough=0.22)


def T(pts, radii, m, ring=12, cap=True):
    """Tube through Blender-space points (build_assets.tube takes grid y-down points)."""
    return ba.tube([(p[0], -p[1], p[2]) for p in pts], radii, m, ring=ring, cap=cap)


def torus(loc, R, r, m, rot=(0, 0, 0), seg=24):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot,
                                     major_segments=seg, minor_segments=8)
    o = bpy.context.active_object
    for p in o.data.polygons:
        p.use_smooth = True
    return ba.assign(o, m)


def ball(r, loc, m, scale=(1, 1, 1), segs=16, rings=10):
    return sphere(r, loc, m, segs=segs, rings=rings, scale=scale, smooth=True)


# ---------------------------------------------------------------------------
# Shared parts
# ---------------------------------------------------------------------------

def windup_base():
    smooth_sides(cyl(0.215, 0.05, (0, 0, 0.025), mat("steel_dark", rough=0.4, metal=0.5), verts=32))
    smooth_sides(cone(0.215, 0.19, 0.025, (0, 0, 0.0625), mat("steel_dark", rough=0.4, metal=0.5), verts=32))
    smooth_sides(cyl(0.155, 0.12, (0, 0, 0.135), brass(), verts=28))
    for i in range(20):                                                   # knurled drum
        a = i * math.tau / 20
        spin(box((0.022, 0.018, 0.1), (math.cos(a) * 0.157, math.sin(a) * 0.157, 0.135), brass()), (0, 0, a))
    torus((0, 0, 0.075), 0.158, 0.008, mat("post_red", rough=0.4))
    torus((0, 0, 0.195), 0.15, 0.008, mat("post_red", rough=0.4))


def wind_key(z=0.46):
    T([(-0.13, 0, z), (-0.24, 0, z)], 0.018, brass())
    ball(0.028, (-0.2, 0, z), brass())                                    # collar
    for cy in (-1, 1):
        torus((-0.27, cy * 0.05, z), 0.042, 0.013, brass(), rot=(math.pi / 2, 0, 0))


def shoes(col="black"):
    for cy in (-1, 1):
        box((0.16, 0.09, 0.06), (0.03, cy * 0.075, 0.23), mat(col, rough=0.25), bevel=0.025)
        ball(0.046, (0.09, cy * 0.075, 0.235), mat(col, rough=0.25), scale=(1.1, 1, 0.75))
        smooth_sides(cyl(0.05, 0.08, (0, cy * 0.075, 0.29), mat("post_navy"), verts=16))   # trouser leg
        box((0.012, 0.012, 0.08), (0, cy * 0.125, 0.29), mat("post_red"))  # side stripe


def tunic(coat, trim, z0=0.27, h=0.40, w=0.34, d=0.26, belly=0.0, skirt=True, long=0.0, skin="skin"):
    """Tunic body with belt, piping, collar and epaulettes. Returns the shoulder height."""
    C, R = mat(coat, rough=0.6), mat(trim, rough=0.45)
    zc = z0 + h / 2
    box((d, w, h), (0, 0, zc), C, bevel=0.075)
    if belly:
        ball(0.15, (0.05, 0, z0 + 0.15), C, scale=(0.6 + belly, 1.05, 0.9))
    if skirt:                                                             # flared tail of the jacket
        smooth_sides(cone(0.2 + long * 0.2, 0.17, 0.1 + long, (0, 0, z0 + 0.02 - long / 2), C, verts=28))
        torus((0, 0, z0 - 0.03 - long), 0.2 + long * 0.2, 0.006, R)
    box((d + 0.012, w + 0.012, 0.045), (0, 0, z0 + 0.11), mat("black", rough=0.3), bevel=0.01)   # belt
    box((0.015, 0.06, 0.05), (d / 2 + 0.012, 0, z0 + 0.11), brass(), bevel=0.004)
    box((0.006, 0.035, 0.028), (d / 2 + 0.02, 0, z0 + 0.11), mat("black", rough=0.3))
    box((0.006, 0.012, h - 0.04), (d / 2 + 0.002, 0.015, zc + 0.01), R)  # placket piping
    top = z0 + h
    smooth_sides(cyl(0.085, 0.05, (0, 0, top + 0.01), C, verts=22))       # stand collar
    torus((0, 0, top + 0.035), 0.085, 0.006, R)
    smooth_sides(cyl(0.06, 0.06, (0, 0, top + 0.04), mat(skin), verts=16))
    for cy in (-1, 1):
        box((0.12, 0.085, 0.022), (0, cy * (w / 2 - 0.02), top - 0.002), C, bevel=0.01)       # epaulette
        box((0.122, 0.015, 0.024), (0, cy * (w / 2 + 0.02), top - 0.002), R)
        ball(0.012, (0.04, cy * (w / 2 - 0.03), top + 0.01), brass())
        box((0.006, 0.08, 0.05), (d / 2 + 0.002, cy * 0.08, top - 0.12), C, bevel=0.006)      # pocket
        box((0.01, 0.085, 0.018), (d / 2 + 0.006, cy * 0.08, top - 0.09), R)                   # flap
        ball(0.009, (d / 2 + 0.012, cy * 0.08, top - 0.095), brass())
    return top


def buttons(x, zs, ys=(0,)):
    for z in zs:
        for y in ys:
            ball(0.014, (x, y, z), brass(), scale=(0.6, 1, 1))


def arm(side, hand, coat, trim, top, w=0.34, glove=None, skin="skin"):
    """Sleeve from the shoulder to the hand position (x, |y|, z)."""
    sh = (0.0, side * (w / 2 + 0.035), top - 0.05)
    hx, hy, hz = hand
    hy *= side
    el = ((sh[0] + hx) / 2 - 0.04, (sh[1] + hy) / 2 + side * 0.03, (sh[2] + hz) / 2 + 0.01)
    ball(0.062, sh, mat(coat, rough=0.6))
    T([sh, el, (hx - 0.03, hy, hz + 0.03)], [0.056, 0.05, 0.046], mat(coat, rough=0.6), ring=14)
    torus((hx - 0.03, hy, hz + 0.03), 0.045, 0.012, mat(trim, rough=0.45))  # cuff (approx.)
    ball(0.045, (hx, hy, hz), mat(glove or skin, rough=0.5), scale=(1.1, 0.9, 1.0))


def head(hz, r=0.15, skin="skin", mood="smile", brow="brow_dark", brow_tilt=0.0, eye=1.0, cheeks=True):
    S = mat(skin, rough=0.55)
    ball(r, (0, 0, hz), S, scale=(0.96, 1, 1.02), segs=28, rings=18)
    for cy in (-1, 1):
        ball(r * 0.26, (-0.01, cy * r * 0.96, hz - 0.01), S, scale=(0.55, 0.4, 1))
        ex, ey, ez = r * 0.86, cy * r * 0.34, hz + r * 0.14
        ball(r * 0.17 * eye, (ex, ey, ez), mat("white", rough=0.3), scale=(0.6, 1, 1.15))
        ball(r * 0.1 * eye, (ex + r * 0.09, ey, ez - 0.003), mat("black", rough=0.2))
        ball(r * 0.035, (ex + r * 0.15, ey + 0.008, ez + 0.01), mat("white", emit=0.5))
        o = box((0.02, r * 0.34, 0.016), (r * 0.9, ey, ez + r * 0.27), mat(brow), bevel=0.006)
        spin(o, (cy * brow_tilt, 0, 0))
        if cheeks:
            ball(r * 0.15, (r * 0.84, cy * r * 0.58, hz - r * 0.22), mat("blush"), scale=(0.45, 1, 0.7))
    ball(r * 0.19, (r * 1.0, 0, hz - r * 0.06), S, scale=(1, 0.9, 1.0))  # nose
    mz = hz - r * 0.4
    curve = {"smile": 0.6, "frown": -0.45, "flat": 0.0, "grin": 0.9}[mood]
    pts = []
    for k in range(7):
        y = (k / 6 - 0.5) * r * 0.62
        z = mz + curve * (y * y) / (r * 0.31) * 0.9 - curve * 0.004
        x = math.sqrt(max(r * r - y * y - (z - hz) ** 2, 0.0)) * 0.96 + 0.006
        pts.append((x, y, z))
    T(pts, 0.008, mat("black", rough=0.4), ring=6)


def peaked_cap(z, r=0.15, col="post_navy", band="post_red", braid=False, tilt=0.0):
    C = mat(col, rough=0.55)
    smooth_sides(cone(r * 0.98, r * 1.16, 0.11, (0.0, 0, z + 0.055), C, verts=28))
    ball(r * 1.16, (0.01, 0, z + 0.11), C, scale=(1.02, 1, 0.2), segs=28, rings=10)
    smooth_sides(cyl(r * 1.0, 0.035, (0, 0, z + 0.02), mat(band, rough=0.45), verts=28))
    pk = ball(r, (r * 0.72, 0, z - 0.004), mat("black", rough=0.15), scale=(0.62, 0.88, 0.06), segs=24, rings=8)
    spin(pk, (0, 0.28, 0), pivot=(r * 0.2, 0, z))
    T([(r * 0.95, -r * 0.7, z + 0.01), (r * 1.07, 0, z + 0.008), (r * 0.95, r * 0.7, z + 0.01)],
      0.006, gold() if braid else brass(), ring=6)                        # chin cord
    if braid:                                                             # oak-leaf braid on the peak
        for k in range(5):
            y = (k - 2) * r * 0.22
            ball(0.012, (r * 1.18 - abs(k - 2) * 0.012, y, z - 0.012 - abs(k - 2) * 0.004), gold(),
                 scale=(1.4, 1, 0.5))
    ball(0.03, (r * 1.1, 0, z + 0.065), brass(), scale=(0.35, 0.9, 1.15))  # badge
    ball(0.012, (r * 1.13, 0, z + 0.068), mat("post_red", rough=0.3), scale=(0.4, 1, 1))
    for i in range(5):                                                    # crown points on the badge
        ball(0.007, (r * 1.11, (i - 2) * 0.01, z + 0.1), brass())


def clipboard(c, tilt=0.35):
    """Clipboard held up at chest height, facing forward-ish."""
    x, y, z = c
    o = box((0.016, 0.17, 0.22), (x, y, z), mat("wood_dark", rough=0.5), bevel=0.008)
    spin(o, (0, -tilt, 0))
    o = box((0.006, 0.145, 0.18), (x + 0.012, y, z - 0.01), mat("paper"))
    spin(o, (0, -tilt, 0), pivot=(x, y, z))
    for k in range(5):                                                    # lines and ticks
        o = box((0.003, 0.1, 0.006), (x + 0.017, y + 0.01, z + 0.04 - k * 0.028), mat("ink_blue"))
        spin(o, (0, -tilt, 0), pivot=(x, y, z))
        o = box((0.003, 0.016, 0.016), (x + 0.017, y - 0.055, z + 0.04 - k * 0.028), mat("post_red"))
        spin(o, (0, -tilt, 0), pivot=(x, y, z))
    o = box((0.02, 0.06, 0.03), (x + 0.012, y, z + 0.11), mat("chrome", metal=0.9, rough=0.2), bevel=0.006)
    spin(o, (0, -tilt, 0), pivot=(x, y, z))


def stamp(c):
    x, y, z = c
    box((0.075, 0.075, 0.026), (x, y, z - 0.06), mat("wood", rough=0.5), bevel=0.006)
    box((0.07, 0.07, 0.012), (x, y, z - 0.079), mat("post_red", rough=0.6))
    smooth_sides(cyl(0.016, 0.07, (x, y, z - 0.015), mat("wood_dark"), verts=12))
    ball(0.032, (x, y, z + 0.03), mat("wood_dark", rough=0.4))


def scanner(c, side=1):
    x, y, z = c
    box((0.045, 0.045, 0.11), (x - 0.01, y, z - 0.03), mat("tablet", rough=0.4), bevel=0.01)
    box((0.17, 0.075, 0.07), (x + 0.04, y, z + 0.04), mat("hivis", rough=0.4), bevel=0.018)
    box((0.1, 0.05, 0.006), (x + 0.03, y, z + 0.077), mat("screen", emit=1.4))
    box((0.012, 0.055, 0.04), (x + 0.127, y, z + 0.04), mat("seal_red", emit=2.5))
    box((0.03, 0.08, 0.075), (x + 0.11, y, z + 0.04), mat("tablet", rough=0.4), bevel=0.01)


def satchel(side=-1, z=0.4):
    L = mat("leather", rough=0.55)
    T([(0.1, -side * 0.14, 0.64), (0.14, 0, 0.53), (0.12, side * 0.17, 0.42)], 0.016, L, ring=6)
    T([(-0.1, -side * 0.14, 0.64), (-0.14, 0, 0.53), (-0.12, side * 0.17, 0.42)], 0.016, L, ring=6)
    box((0.17, 0.07, 0.15), (0.0, side * 0.24, z), L, bevel=0.02)
    o = box((0.175, 0.075, 0.09), (0.0, side * 0.244, z + 0.04), mat("leather_dark", rough=0.5), bevel=0.015)
    box((0.026, 0.02, 0.03), (0.0, side * 0.283, z + 0.0), brass(), bevel=0.004)
    for k, col in enumerate(("paper", "kraft", "paper")):                 # letters poking out
        o = box((0.012, 0.05, 0.07), (-0.04 + k * 0.035, side * 0.24, z + 0.1), mat(col))
        spin(o, (0, 0.2 * (k - 1), 0))


def open_vest(col, top, z0=0.27, w=0.34, d=0.26):
    """Hi-vis vest worn open over the tunic, with silver reflective bands."""
    V, S = mat(col, rough=0.45), mat("silver", metal=0.6, rough=0.25)
    h = top - z0 - 0.06
    zc = z0 + 0.06 + h / 2
    box((d + 0.024, w + 0.024, h), (0, 0, zc), V, bevel=0.07)
    for z in (zc - h * 0.22, zc + h * 0.12):
        box((d + 0.03, w + 0.03, 0.028), (0, 0, z), S, bevel=0.01)
    box((0.01, 0.09, h + 0.01), (d / 2 + 0.014, 0, zc), mat("post_navy", rough=0.6))   # open front



# ---------------------------------------------------------------------------
# Epic hats: one signature hat per inspector, big enough to read from above.
# z is the hat band height (just above the brow).
# ---------------------------------------------------------------------------

def _peak(z, r, m=None, size=1.0):
    pk = ball(r, (r * 0.72, 0, z - 0.004), m or mat("black", rough=0.15), scale=(0.62 * size, 0.88 * size, 0.06), segs=24)
    spin(pk, (0, 0.28, 0), pivot=(r * 0.2, 0, z))


def _chinstrap(z, r, m):
    T([(0.0, -r * 1.0, z + 0.01), (r * 0.8, -r * 0.75, z + 0.0), (r * 1.08, 0, z - 0.005),
       (r * 0.8, r * 0.75, z + 0.0), (0.0, r * 1.0, z + 0.01)], 0.007, m, ring=6)


def _star(c, R, m, n=8, depth=0.012):
    x, y, z = c
    for i in range(n // 2):
        o = box((depth, R * 2, R * 0.42), (x, y, z), m, bevel=0.003)
        spin(o, (i * math.pi / (n // 2), 0, 0))
    ball(R * 0.45, (x + depth * 0.6, y, z), m, scale=(0.4, 1, 1))


def shako(z, col="post_navy", band="post_red", pom="post_red"):
    """Rookie: a tall shako, a size too big, with a red pom-pom and a big brass plate."""
    C = mat(col, rough=0.5)
    smooth_sides(cone(0.165, 0.19, 0.27, (0, 0, z + 0.125), C, verts=32))
    smooth_sides(cyl(0.192, 0.02, (0, 0, z + 0.265), mat("black", rough=0.2), verts=32))   # glossy top rim
    smooth_sides(cyl(0.168, 0.04, (0, 0, z + 0.015), mat(band, rough=0.4), verts=32))
    torus((0, 0, z + 0.255), 0.19, 0.007, brass(), seg=32)
    _peak(z, 0.16)
    _chinstrap(z + 0.005, 0.165, brass())
    ball(0.06, (0.17, 0, z + 0.14), brass(), scale=(0.25, 0.9, 1.3))   # shield plate
    _star((0.185, 0, z + 0.14), 0.035, mat("post_red", rough=0.3, metal=0.2), n=8, depth=0.008)
    T([(0.16, 0, z + 0.26), (0.18, 0, z + 0.31)], 0.01, brass(), ring=6)
    ball(0.055, (0.18, 0, z + 0.345), mat(pom, rough=0.95), segs=14)   # pom-pom


def custodian(z):
    """Jobsworth: a towering British custodian helmet, comb, rose top and an enormous star."""
    C = mat("post_navy", rough=0.45)
    ball(0.17, (0.0, 0, z + 0.1), C, scale=(1.08, 0.98, 1.55), segs=30, rings=18)
    smooth_sides(cyl(0.2, 0.018, (0.0, 0, z - 0.01), C, verts=32))
    ball(0.2, (0.0, 0, z - 0.01), C, scale=(1.1, 1.0, 0.06), segs=30)  # brim lip
    T([(0.178 * math.cos(t), 0, z + 0.1 + 0.27 * math.sin(t)) for t in [0.5 + k * (math.pi - 1.0) / 10 for k in range(11)]],
      0.02, C, ring=8)                                                    # comb
    smooth_sides(cyl(0.035, 0.05, (0, 0, z + 0.37), mat("chrome", metal=0.9, rough=0.2), verts=16))
    ball(0.04, (0, 0, z + 0.405), mat("chrome", metal=0.9, rough=0.2))  # rose top
    _star((0.185, 0, z + 0.13), 0.085, mat("chrome", metal=0.9, rough=0.18), n=8, depth=0.014)
    ball(0.035, (0.2, 0, z + 0.13), mat("post_red", rough=0.3), scale=(0.35, 1, 1))
    _chinstrap(z + 0.0, 0.175, mat("black", rough=0.3))


def top_hat(z):
    """Perfectionist: an immaculate tall top hat with a spirit level in the band."""
    C = mat("post_grey", rough=0.35)
    smooth_sides(cone(0.13, 0.145, 0.33, (0, 0, z + 0.16), C, verts=32))
    smooth_sides(cyl(0.146, 0.012, (0, 0, z + 0.33), mat("post_grey", rough=0.25), verts=32))
    smooth_sides(cyl(0.134, 0.06, (0, 0, z + 0.035), mat("post_navy", rough=0.4), verts=32))
    br = ball(0.215, (0, 0, z + 0.0), C, scale=(1.0, 0.92, 0.05), segs=32)
    for cy in (-1, 1):                                                    # curled side brim
        T([(-0.12, cy * 0.19, z + 0.03), (0, cy * 0.2, z + 0.006), (0.12, cy * 0.19, z + 0.03)], 0.014, C, ring=8)
    box((0.025, 0.11, 0.035), (0.135, 0, z + 0.04), brass(), bevel=0.005)   # spirit level
    box((0.008, 0.08, 0.02), (0.148, 0, z + 0.04), mat("led", emit=0.6))
    ball(0.009, (0.152, 0.004, z + 0.042), mat("green", emit=1.0))
    for k in range(9):                                                    # ruler marks up the side
        box((0.004, 0.02 if k % 2 else 0.035, 0.004), (0.137 + k * 0.0015, -0.06, z + 0.1 + k * 0.025), mat("white"))


def bearskin(z):
    """Veteran: a huge old-guard bearskin, a red plume and a brass chin chain."""
    F = mat("black", rough=1.0)
    ball(0.19, (0, 0, z + 0.17), F, scale=(1.0, 0.98, 1.6), segs=28, rings=18)
    import random
    rnd = random.Random(7)
    for i in range(60):                                                   # shaggy fur tufts
        t = rnd.uniform(0, math.tau)
        u = rnd.uniform(-0.6, 1.0)
        rr = 0.19 * math.sqrt(max(0.0, 1 - u * u))
        ball(rnd.uniform(0.018, 0.028), (math.cos(t) * rr * 0.98, math.sin(t) * rr * 0.98, z + 0.17 + u * 0.3),
             mat("tablet", rough=1.0), segs=8, rings=6)
    T([(-0.05, -0.17, z + 0.06), (-0.06, -0.2, z + 0.2), (-0.04, -0.2, z + 0.4)], [0.02, 0.035, 0.03],
      mat("post_red", rough=0.9), ring=10)                                # plume
    ball(0.03, (-0.04, -0.195, z + 0.42), mat("post_red", rough=0.9))
    _chinstrap(z - 0.02, 0.17, brass())


def admiral_cap(z):
    """Manager: a high-fronted parade cap, dripping in gold braid, with a winged badge."""
    C = mat("post_navy", rough=0.5)
    smooth_sides(cyl(0.155, 0.06, (0, 0, z + 0.02), mat("gold", metal=0.85, rough=0.25), verts=32))
    crown = ball(0.21, (0.02, 0, z + 0.12), C, scale=(1.1, 1.02, 0.42), segs=32, rings=16)
    spin(crown, (0, -0.32, 0), pivot=(0, 0, z + 0.05))                    # front swept up high
    smooth_sides(cone(0.155, 0.2, 0.1, (0.0, 0, z + 0.08), C, verts=32))
    _peak(z, 0.16, mat("black", rough=0.1), size=1.15)
    for row in (0, 1):                                                    # two rows of oak-leaf braid
        for k in range(7):
            y = (k - 3) * 0.032
            ball(0.012, (0.2 - abs(k - 3) * 0.014 - row * 0.03, y, z - 0.012 - abs(k - 3) * 0.004 - row * 0.002), gold(),
                 scale=(1.5, 1, 0.5))
    _chinstrap(z + 0.035, 0.16, gold())
    for cy in (-1, 1):                                                    # wings
        w = ball(0.06, (0.2, cy * 0.06, z + 0.16), gold(), scale=(0.2, 1.3, 0.5))
        spin(w, (cy * 0.4, 0, 0))
    ball(0.035, (0.21, 0, z + 0.15), gold(), scale=(0.4, 1, 1.1))
    ball(0.016, (0.225, 0, z + 0.15), mat("post_red", rough=0.3), scale=(0.4, 1, 1))
    for i in range(5):
        ball(0.008, (0.215, (i - 2) * 0.012, z + 0.195), gold())


def chief_kepi(z):
    """Chief: the classic tall white braided hat, grown taller and golder."""
    Wt = mat("white", rough=0.3)
    smooth_sides(cone(0.155, 0.165, 0.27, (0, 0, z + 0.13), Wt, verts=32))
    ball(0.166, (0, 0, z + 0.265), Wt, scale=(1, 1, 0.12), segs=32)      # crown top
    smooth_sides(cyl(0.16, 0.06, (0, 0, z + 0.03), gold(), verts=32))    # broad gold band
    for zz in (z + 0.005, z + 0.058):
        torus((0, 0, zz), 0.161, 0.006, mat("gold", metal=0.9, rough=0.35), seg=32)
    for k in range(16):                                                   # braid weave on the band
        a = k * math.tau / 16
        o = box((0.012, 0.03, 0.012), (math.cos(a) * 0.162, math.sin(a) * 0.162, z + 0.03), mat("brass", metal=0.8, rough=0.45))
        spin(o, (0.6, 0, a))
    for zz in (z + 0.12, z + 0.19):                                       # gold rings up the side
        torus((0, 0, zz), 0.159 + (zz - z) * 0.035, 0.004, gold(), seg=32)
    torus((0, 0, z + 0.262), 0.165, 0.005, gold(), seg=32)
    ball(0.02, (0, 0, z + 0.285), gold())                                 # top button
    _peak(z, 0.16, mat("black", rough=0.08), size=1.1)
    for k in range(7):                                                    # oak leaves on the peak
        y = (k - 3) * 0.03
        ball(0.012, (0.2 - abs(k - 3) * 0.013, y, z - 0.014 - abs(k - 3) * 0.004), gold(), scale=(1.5, 1, 0.5))
    _chinstrap(z + 0.01, 0.165, gold())
    ball(0.055, (0.168, 0, z + 0.14), gold(), scale=(0.3, 1, 1.15))       # big badge
    _star((0.178, 0, z + 0.14), 0.04, mat("white", rough=0.2, metal=0.3), n=8, depth=0.008)
    ball(0.018, (0.186, 0, z + 0.14), mat("post_red", rough=0.3), scale=(0.4, 1, 1))
    for i in range(5):
        ball(0.009, (0.168, (i - 2) * 0.014, z + 0.205), gold())

# ---------------------------------------------------------------------------
# The cast
# ---------------------------------------------------------------------------

def build_rookie():
    """First week on the job: oversized cap, ginger tufts, open hi-vis vest, three lanyards."""
    reset(fine=True)
    windup_base()
    shoes()
    top = tunic("post_navy", "post_red")
    open_vest("hivis", top)
    buttons(0.145, (0.37, 0.45, 0.53, 0.61))
    head(top + 0.15, mood="grin", eye=1.12, brow="ginger", brow_tilt=-0.25)
    for cy in (-1, 1):
        ball(0.045, (-0.03, cy * 0.13, top + 0.16), mat("ginger", rough=0.7), scale=(1.4, 0.6, 0.9))
        ball(0.03, (0.05, cy * 0.13, top + 0.12), mat("ginger", rough=0.7), scale=(0.8, 0.5, 1.4))
    shako(top + 0.255)
    for i, (col, cy) in enumerate((("seal_red", -0.05), ("green", 0.0), ("lanyard_blue", 0.05))):
        T([(0.03, cy * 1.8, top + 0.03), (0.13, cy, top - 0.08 - i * 0.02), (0.15, cy, top - 0.14 - i * 0.03)],
          0.006, mat(col), ring=5)
        box((0.008, 0.045, 0.06), (0.152, cy, top - 0.18 - i * 0.03), mat("white"))
        box((0.009, 0.03, 0.02), (0.153, cy, top - 0.17 - i * 0.03), mat(col))
    satchel(-1)
    arm(-1, (0.06, 0.25, 0.42), "post_navy", "post_red", top)
    arm(1, (0.12, 0.24, 0.4), "post_navy", "post_red", top)
    scanner((0.14, 0.24, 0.39))
    wind_key()
    export("inspector_rookie", smooth=None)


def build_jobsworth():
    """Has read every regulation twice: walrus moustache, clipboard up, stamp at the ready."""
    reset(fine=True)
    windup_base()
    shoes()
    top = tunic("post_navy", "post_red", w=0.38, d=0.29)
    open_vest("hivis_orange", top, w=0.38, d=0.29)
    buttons(0.165, (0.37, 0.45, 0.53, 0.61), ys=(-0.03, 0.03))
    head(top + 0.15, mood="frown", brow="moustache", brow_tilt=0.45, eye=0.9)
    M = mat("moustache", rough=0.8)
    for cy in (-1, 1):                                                    # walrus moustache
        T([(0.155, 0, top + 0.125), (0.15, cy * 0.05, top + 0.12), (0.125, cy * 0.09, top + 0.08)],
          [0.022, 0.02, 0.012], M, ring=10)
        ball(0.04, (-0.02, cy * 0.13, top + 0.14), mat("moustache", rough=0.8), scale=(1.4, 0.5, 0.8))
    custodian(top + 0.25)
    T([(0.03, -0.06, top + 0.02), (0.15, -0.1, top - 0.1), (0.15, -0.12, top - 0.17)], 0.005,
      mat("chrome", metal=0.9, rough=0.2), ring=5)                        # whistle chain
    smooth_sides(cyl(0.014, 0.05, (0.165, -0.12, top - 0.18), mat("chrome", metal=0.9, rough=0.2), verts=10,
                     rot=(0, math.pi / 2, 0)))
    arm(-1, (0.17, 0.2, 0.47), "post_navy", "post_red", top, w=0.38)
    clipboard((0.21, -0.2, 0.5))
    arm(1, (0.08, 0.27, 0.4), "post_navy", "post_red", top, w=0.38)
    stamp((0.08, 0.27, 0.36))
    wind_key()
    export("inspector_jobsworth", smooth=None)


def build_perfectionist():
    """Measures twice, stamps once: grey tunic, round specs, slick parting, stopwatch and set square."""
    reset(fine=True)
    windup_base()
    shoes()
    top = tunic("post_grey", "post_navy", w=0.32, d=0.24)
    buttons(0.135, (0.36, 0.43, 0.5, 0.57, 0.63))
    for k in range(3):                                                    # pens lined up in the pocket
        smooth_sides(cyl(0.006, 0.06, (0.128, -0.06 - k * 0.015, top - 0.1), mat(("black", "seal_red", "ink_blue")[k]),
                         verts=6))
    head(top + 0.15, mood="flat", brow="black", brow_tilt=0.0, eye=0.95, cheeks=False)
    hz = top + 0.15
    H = mat("black", rough=0.25)
    ball(0.152, (-0.012, 0, hz + 0.035), H, scale=(0.96, 1.01, 0.92))     # slicked hair
    box((0.3, 0.006, 0.02), (0.0, 0.03, hz + 0.16), mat("skin"))           # razor-sharp parting
    for cy in (-1, 1):                                                    # round spectacles
        torus((0.152, cy * 0.051, hz + 0.02), 0.034, 0.005, mat("gold", metal=0.9, rough=0.2),
              rot=(0, math.pi / 2, 0))
        T([(0.15, cy * 0.085, hz + 0.022), (0.08, cy * 0.15, hz + 0.03), (0.0, cy * 0.152, hz + 0.02)], 0.004,
          gold(), ring=5)
    box((0.006, 0.03, 0.006), (0.158, 0, hz + 0.025), gold())
    box((0.012, 0.09, 0.008), (0.145, 0, hz - 0.035), mat("black", rough=0.5))   # pencil moustache
    top_hat(hz + 0.1)
    arm(-1, (0.14, 0.23, 0.44), "post_grey", "post_navy", top, w=0.32, glove="white")
    for k in range(4):                                                    # folding rule, half open
        o = box((0.012, 0.022, 0.09), (0.16, -0.23, 0.48 + k * 0.08), mat("hivis", rough=0.4), bevel=0.003)
        spin(o, (0.35 if k % 2 else -0.35, 0, 0))
        for j in range(4):
            box((0.014, 0.008, 0.003), (0.16, -0.233, 0.45 + k * 0.08 + j * 0.02), mat("black"))
    arm(1, (0.12, 0.23, 0.42), "post_grey", "post_navy", top, w=0.32, glove="white")
    smooth_sides(cyl(0.055, 0.026, (0.15, 0.23, 0.44), brass(), verts=20, rot=(0, math.pi / 2, 0)))   # stopwatch
    smooth_sides(cyl(0.046, 0.028, (0.152, 0.23, 0.44), mat("cream"), verts=20, rot=(0, math.pi / 2, 0)))
    box((0.004, 0.004, 0.036), (0.168, 0.23, 0.452), mat("black"))
    box((0.004, 0.024, 0.004), (0.168, 0.22, 0.44), mat("seal_red"))
    smooth_sides(cyl(0.012, 0.022, (0.15, 0.23, 0.505), brass(), verts=10))
    torus((0.15, 0.23, 0.53), 0.014, 0.004, brass(), rot=(0, math.pi / 2, 0))
    wind_key()
    export("inspector_perfectionist", smooth=None)


def build_veteran():
    """Thirty-one years on the dock: long brown greatcoat, white beard, battered cap, mug of tea."""
    reset(fine=True)
    windup_base()
    shoes("leather_dark")
    top = tunic("greatcoat", "leather_dark", w=0.37, d=0.29, long=0.05, skin="skin2")
    buttons(0.15, (0.34, 0.44, 0.54), ys=(-0.045, 0.045))
    for i, col in enumerate(("seal_red", "ribbon_green", "ribbon_blue", "gold")):   # long-service ribbons
        box((0.008, 0.026, 0.02), (0.135, 0.04 + i * 0.027, top - 0.07), mat(col))
    ball(0.014, (0.14, 0.05, top - 0.1), brass())
    ball(0.014, (0.14, 0.09, top - 0.1), mat("silver", metal=0.8, rough=0.25))
    hz = top + 0.15
    head(hz, skin="skin2", mood="smile", brow="white_hair", brow_tilt=-0.35, eye=0.85)
    W = mat("white_hair", rough=0.85)
    ball(0.12, (0.06, 0, hz - 0.08), W, scale=(0.85, 1.05, 0.9))          # big white beard
    ball(0.07, (0.11, 0, hz - 0.15), W, scale=(0.8, 1.0, 1.0))
    for cy in (-1, 1):
        ball(0.05, (0.13, cy * 0.045, hz - 0.035), W, scale=(0.7, 1.1, 0.55))   # moustache
        ball(0.045, (-0.03, cy * 0.135, hz + 0.02), W, scale=(1.4, 0.5, 1.0))
    ball(0.035, (0.153, 0, hz - 0.03), mat("skin2", rough=0.5))           # nose over the tash
    bearskin(hz + 0.1)
    arm(-1, (0.12, 0.25, 0.4), "greatcoat", "leather_dark", top, w=0.36, skin="skin2")
    smooth_sides(cyl(0.045, 0.085, (0.15, -0.25, 0.43), mat("white", rough=0.3), verts=20))   # mug of tea
    ball(0.042, (0.15, -0.25, 0.468), mat("tea", rough=0.1), scale=(1, 1, 0.08))
    torus((0.15, -0.31, 0.43), 0.024, 0.008, mat("white", rough=0.3), rot=(math.pi / 2, 0, 0))
    box((0.002, 0.05, 0.03), (0.196, -0.25, 0.43), mat("post_red"))       # mug stripe
    arm(1, (0.04, 0.27, 0.36), "greatcoat", "leather_dark", top, w=0.36, skin="skin2")
    wind_key()
    export("inspector_veteran", smooth=None)


def build_manager():
    """Manages departments in a loop: royal-blue tunic, gold-braided cap, red tie, scanner."""
    reset(fine=True)
    windup_base()
    shoes()
    top = tunic("post_blue", "gold", w=0.36)
    box((0.006, 0.09, 0.08), (0.133, 0, top - 0.04), mat("white"))         # shirt front
    T([(0.138, 0, top - 0.02), (0.142, 0, top - 0.12), (0.142, 0, top - 0.2)], [0.016, 0.022, 0.012],
      mat("seal_red", rough=0.4), ring=6)                                 # tie
    buttons(0.135, (0.33, 0.41), ys=(-0.07, 0.07))
    box((0.008, 0.06, 0.06), (0.135, 0.11, top - 0.16), mat("white"))      # name badge
    box((0.009, 0.06, 0.016), (0.136, 0.11, top - 0.14), mat("post_blue"))
    hz = top + 0.15
    head(hz, mood="smile", brow="grey_hair", eye=0.95)
    for cy in (-1, 1):
        ball(0.05, (-0.03, cy * 0.135, hz - 0.01), mat("grey_hair", rough=0.8), scale=(1.5, 0.5, 0.8))
    admiral_cap(hz + 0.105)
    arm(-1, (0.12, 0.24, 0.42), "post_blue", "gold", top, w=0.36)
    scanner((0.14, -0.24, 0.41))
    arm(1, (0.08, 0.26, 0.38), "post_blue", "gold", top, w=0.36)
    box((0.016, 0.05, 0.09), (0.11, 0.26, 0.42), mat("tablet", rough=0.3), bevel=0.008)   # phone
    box((0.003, 0.04, 0.07), (0.119, 0.26, 0.42), mat("screen", emit=1.0))
    wind_key()
    export("inspector_manager", smooth=None)


def build_chief():
    """The Chief: white hard hat with gold stripe, long cream coat, gold epaulettes, medals, shades."""
    reset(fine=True)
    windup_base()
    shoes()
    w = 0.38
    top = tunic("chief_coat", "gold", w=w, long=0.07)
    C = mat("chief_coat", rough=0.5)
    for cy in (-1, 1):                                                    # lapels
        o = box((0.008, 0.07, 0.16), (0.14, cy * 0.06, top - 0.09), mat("chief_coat", rough=0.35))
        spin(o, (cy * 0.35, 0, 0))
        box((0.13, 0.11, 0.03), (0, cy * (w / 2 - 0.01), top + 0.004), gold(), bevel=0.01)   # gold epaulettes
        for k in range(5):
            T([(-0.05 + k * 0.025, cy * (w / 2 + 0.045), top), (-0.05 + k * 0.025, cy * (w / 2 + 0.05), top - 0.05)],
              0.006, gold(), ring=5)
        T([(0.13, cy * 0.04, top - 0.02), (0.13, cy * (w / 2 + 0.02), top - 0.08)], 0.007, gold(), ring=5)   # aiguillette
    buttons(0.147, (0.34, 0.42, 0.5), ys=(-0.05, 0.05))
    for i, col in enumerate(("seal_red", "ribbon_blue", "ribbon_green", "gold", "post_red")):   # medal bar
        box((0.008, 0.024, 0.03), (0.14, -0.04 - i * 0.025, top - 0.1), mat(col))
        if i < 3:
            smooth_sides(cyl(0.014, 0.006, (0.143, -0.04 - i * 0.025, top - 0.14), gold(), verts=12,
                             rot=(0, math.pi / 2, 0)))
    box((0.006, 0.12, 0.024), (0.135, 0, 0.32), mat("silver", metal=0.6, rough=0.25))   # reflective hem
    hz = top + 0.15
    head(hz, mood="smile", brow="skin", brow_tilt=0.0, cheeks=False)
    for cy in (-1, 1):                                                    # aviator shades
        ball(0.04, (0.137, cy * 0.05, hz + 0.02), mat("lens", rough=0.05, metal=0.6), scale=(0.3, 1.0, 0.75))
        T([(0.135, cy * 0.09, hz + 0.035), (0.06, cy * 0.152, hz + 0.035), (-0.01, cy * 0.152, hz + 0.02)], 0.004,
          gold(), ring=5)
    T([(0.15, -0.018, hz + 0.05), (0.155, 0, hz + 0.046), (0.15, 0.018, hz + 0.05)], 0.004, gold(), ring=5)
    chief_kepi(hz + 0.1)
    # clipboard in the left hand, radio clipped on the right
    arm(-1, (0.17, 0.2, 0.47), "chief_coat", "gold", top, w=w, glove="white")
    clipboard((0.21, -0.2, 0.5))
    arm(1, (0.05, 0.27, 0.38), "chief_coat", "gold", top, w=w, glove="white")
    box((0.04, 0.05, 0.11), (0.08, 0.21, top - 0.08), mat("tablet", rough=0.4), bevel=0.01)
    smooth_sides(cyl(0.008, 0.08, (0.08, 0.22, top + 0.0), mat("tablet"), verts=6))
    ball(0.01, (0.101, 0.2, top - 0.05), mat("led", emit=2.0))
    wind_key()
    export("inspector_chief", smooth=None)


ALL = [build_rookie, build_jobsworth, build_perfectionist, build_veteran, build_manager, build_chief]

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if argv and ("/" in argv[0] or argv[0].startswith(".")):
        ba.OUT = argv.pop(0)
    for f in ALL:
        if not argv or f.__name__.replace("build_", "") in argv:
            f()
