"""Inspector concept models: four style directions, two characters each.

Run with the bpy venv:
    python tools/blender/build_inspector_concepts.py -- OUTDIR
Writes concept_<style>_<who>.glb into OUTDIR (not into the game's assets).
Each figure faces +X, stands on the origin, roughly 1 cell tall like the
current inspectors.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import build_assets as ba  # noqa: E402
from build_assets import box, cyl, sphere, cone, mat, spin, smooth_sides, reset, export  # noqa: E402

ba.PALETTE.update({
    "post_red": (0.78, 0.12, 0.12),
    "post_navy": (0.10, 0.14, 0.30),
    "leather": (0.45, 0.26, 0.13),
    "porcelain": (0.95, 0.92, 0.86),
    "copper": (0.72, 0.42, 0.25),
    "gear_dark": (0.30, 0.24, 0.16),
    "tweed": (0.48, 0.42, 0.32),
    "beanie": (0.20, 0.45, 0.40),
    "tablet": (0.12, 0.13, 0.15),
    "screen": (0.35, 0.85, 0.95),
    "moustache": (0.30, 0.20, 0.12),
    "pink_tie": (0.85, 0.35, 0.50),
    "ginger": (0.80, 0.42, 0.15),
})

BR = None


def brass():
    return mat("brass", metal=0.8, rough=0.3)


def windup_base(scale=1.0):
    smooth_sides(cyl(0.2 * scale, 0.08, (0, 0, 0.04), mat("steel_dark"), verts=28))
    smooth_sides(cyl(0.15 * scale, 0.14, (0, 0, 0.13), brass(), verts=24))
    for i in range(14):
        a = i * math.tau / 14
        spin(box((0.03, 0.025, 0.12), (math.cos(a) * 0.155 * scale, math.sin(a) * 0.155 * scale, 0.13), brass()), (0, 0, a))


def key(z=0.45, big=1.0):
    smooth_sides(cyl(0.02, 0.12 * big, (-0.18 - 0.03 * (big - 1), 0, z), brass(), verts=8, rot=(0, math.pi / 2, 0)))
    for cy in (-1, 1):
        smooth_sides(cyl(0.045 * big, 0.02, (-0.25 - 0.06 * (big - 1), cy * 0.045 * big, z), brass(), verts=14,
                         rot=(0, math.pi / 2, 0)))


def face(z, r, skin="skin", mood="smile", eyes=1.0):
    sphere(r, (0, 0, z), mat(skin), segs=22, rings=14, smooth=True)
    for cy in (-1, 1):
        sphere(r * 0.27, (0, cy * r * 0.98, z), mat(skin), scale=(0.7, 0.45, 1), smooth=True)
        sphere(r * 0.17 * eyes, (r * 0.88, cy * r * 0.33, z + r * 0.17), mat("white"), smooth=True)
        sphere(r * 0.11 * eyes, (r * 1.0, cy * r * 0.33, z + r * 0.17), mat("black"), smooth=True)
        sphere(r * 0.16, (r * 0.86, cy * r * 0.57, z - r * 0.23), mat("blush"), scale=(0.5, 1, 0.7), smooth=True)
    sphere(r * 0.2, (r * 1.03, 0, z - r * 0.13), mat(skin), smooth=True)
    mz = z - r * 0.37
    box((0.02, r * 0.5, 0.018), (r * 0.97, 0, mz), mat("black"))
    if mood in ("smile", "frown"):
        dz = 0.012 if mood == "smile" else -0.012
        for cy in (-1, 1):
            box((0.02, 0.018, 0.022), (r * 0.96, cy * r * 0.3, mz + dz), mat("black"))


def torso(coat, trim, z0=0.22, h=0.42, w=0.34, d=0.26, skin="skin"):
    for cy in (-1, 1):
        box((0.15, 0.085, 0.05), (0.05, cy * 0.075, z0 + 0.005), mat("black", rough=0.3), bevel=0.02)
    zc = z0 + h / 2
    box((d, w, h), (0, 0, zc), mat(coat), bevel=0.06)
    box((d + 0.01, w + 0.02, 0.06), (0, 0, z0 + 0.05), mat(trim))
    for cy in (-1, 1):
        sphere(0.06, (0, cy * (w / 2 + 0.02), z0 + h - 0.02), mat(coat), smooth=True)
        box((0.1, 0.09, h * 0.7), (0.02, cy * (w / 2 + 0.05), zc), mat(coat), bevel=0.03)
        box((0.105, 0.095, 0.04), (0.02, cy * (w / 2 + 0.05), zc - h * 0.33), mat(trim), bevel=0.01)
        sphere(0.052, (0.04, cy * (w / 2 + 0.05), zc - h * 0.4), mat(skin), smooth=True)
    smooth_sides(cyl(0.06, 0.06, (0, 0, z0 + h + 0.025), mat(skin), verts=14))
    return z0 + h


# ---------------------------------------------------------------------------
# A. Parcel Post: classic British postal inspectors, navy with red piping,
#    peaked caps, satchels and parcel scanners, still on wind-up bases.
# ---------------------------------------------------------------------------

def peaked_cap(z, r, col="post_navy", band="post_red"):
    smooth_sides(cyl(r * 1.02, 0.07, (0, 0, z), mat(col), verts=20))
    smooth_sides(cyl(r * 1.06, 0.12, (0, 0, z + 0.07), mat(col), verts=20))
    smooth_sides(cyl(r * 1.03, 0.025, (0, 0, z + 0.015), mat(band), verts=20))
    o = box((0.13, r * 1.5, 0.018), (r * 0.95, 0, z - 0.02), mat("black", rough=0.2))
    spin(o, (0, 0.25, 0))
    sphere(0.025, (r * 1.04, 0, z + 0.06), brass(), scale=(0.4, 1, 1.2))


def satchel(side=-1):
    o = box((0.02, 0.05, 0.46), (0.14, 0, 0.47), mat("leather"))           # cross strap
    spin(o, (side * -0.75, 0, 0))
    box((0.14, 0.08, 0.16), (0.03, side * 0.24, 0.32), mat("leather"), bevel=0.02)
    box((0.145, 0.085, 0.06), (0.03, side * 0.24, 0.38), mat("leather", rough=0.5), bevel=0.01)
    box((0.03, 0.02, 0.03), (0.105, side * 0.24, 0.36), brass())


def parcel_post_rookie():
    reset(fine=True)
    windup_base()
    top = torso("post_navy", "post_red")
    for z in (0.35, 0.45, 0.55):
        sphere(0.014, (0.132, 0, z), brass())
    box((0.012, 0.3, 0.012), (0.132, 0, 0.6), mat("post_red"))         # collar piping
    face(top + 0.13, 0.15, mood="smile")
    for cy in (-1, 1):
        sphere(0.05, (-0.04, cy * 0.12, top + 0.18), mat("ginger"), scale=(1.2, 0.6, 0.8), smooth=True)
    peaked_cap(top + 0.24, 0.15)
    satchel(-1)
    # parcel scanner in the right hand
    box((0.16, 0.05, 0.07), (0.12, 0.27, 0.31), mat("tablet"), bevel=0.01)
    box((0.02, 0.04, 0.04), (0.205, 0.27, 0.31), mat("led", emit=2.0))
    box((0.04, 0.03, 0.08), (0.08, 0.27, 0.26), mat("tablet"))
    key()
    export("concept_parcelpost_rookie", smooth=None)


def parcel_post_jobsworth():
    reset(fine=True)
    windup_base()
    top = torso("post_navy", "post_red", h=0.44, w=0.38)
    for z in (0.36, 0.46, 0.56):
        for cy in (-1, 1):
            sphere(0.014, (0.142, cy * 0.06, z), brass())
    face(top + 0.13, 0.15, mood="frown")
    box((0.03, 0.14, 0.035), (0.155, 0, top + 0.1), mat("moustache"), bevel=0.01)   # walrus moustache
    for cy in (-1, 1):
        o = box((0.03, 0.06, 0.03), (0.15, cy * 0.08, top + 0.085), mat("moustache"), bevel=0.01)
        spin(o, (cy * 0.5, 0, 0))
    peaked_cap(top + 0.24, 0.15)
    box((0.02, 0.2, 0.16), (0.16, -0.25, 0.45), mat("wood_dark"))       # clipboard held up
    box((0.022, 0.17, 0.12), (0.17, -0.25, 0.44), mat("white"))
    smooth_sides(cyl(0.03, 0.05, (0.12, 0.28, 0.32), mat("wood_dark"), verts=10))   # rubber stamp
    box((0.07, 0.07, 0.03), (0.12, 0.28, 0.28), mat("post_red"))
    key()
    export("concept_parcelpost_jobsworth", smooth=None)


# ---------------------------------------------------------------------------
# B. Clockwork automatons: porcelain faces, brass bodies, a glass window on
#    the chest showing the gears, tall copper hats and big wind-up keys.
# ---------------------------------------------------------------------------

def gear(x, y, z, r, teeth=10, m="brass", axis="x"):
    rot = (0, math.pi / 2, 0) if axis == "x" else (0, 0, 0)
    smooth_sides(cyl(r, 0.02, (x, y, z), mat(m, metal=0.8, rough=0.3), verts=20, rot=rot))
    for i in range(teeth):
        a = i * math.tau / teeth
        o = box((0.02, r * 0.35, r * 0.35), (x, y + math.cos(a) * r, z + math.sin(a) * r), mat(m, metal=0.8, rough=0.3))
        spin(o, (a, 0, 0))


def automaton_body(coat):
    windup_base(1.1)
    top = torso(coat, "copper", skin="porcelain")
    box((0.02, 0.2, 0.2), (0.135, 0, 0.42), mat("gear_dark"))            # chest window
    gear(0.14, -0.04, 0.45, 0.06)
    gear(0.142, 0.05, 0.38, 0.045, 8, "copper")
    box((0.025, 0.22, 0.02), (0.14, 0, 0.53), brass())
    box((0.025, 0.22, 0.02), (0.14, 0, 0.31), brass())
    for cy in (-1, 1):                                                   # rivets on the shoulders
        for k in range(3):
            sphere(0.01, (0.05 - k * 0.05, cy * 0.19, top - 0.01), brass(), segs=6, rings=4)
    key(0.45, 1.5)
    return top


def automaton_rookie():
    reset(fine=True)
    top = automaton_body("copper")
    face(top + 0.13, 0.15, skin="porcelain", mood="smile", eyes=1.2)
    box((0.005, 0.005, 0.25), (0.15, 0, top + 0.14), mat("gear_dark"))   # mask seam
    smooth_sides(cyl(0.12, 0.05, (0, 0, top + 0.27), mat("copper", metal=0.7, rough=0.3), verts=20))
    smooth_sides(cyl(0.17, 0.015, (0, 0, top + 0.245), mat("copper", metal=0.7, rough=0.3), verts=20))
    gear(0.0, 0.12, top + 0.27, 0.04, 8, axis="y")
    cyl(0.006, 0.1, (0, 0, top + 0.34), brass(), verts=6)                 # antenna spring
    sphere(0.02, (0, 0, top + 0.4), mat("led", emit=2.0))
    box((0.1, 0.12, 0.08), (0.12, 0.26, 0.3), mat("kraft"), bevel=0.01)  # carries a parcel
    export("concept_automaton_rookie", smooth=None)


def automaton_jobsworth():
    reset(fine=True)
    top = automaton_body("steel")
    face(top + 0.13, 0.15, skin="porcelain", mood="frown", eyes=1.0)
    smooth_sides(cyl(0.035, 0.01, (0.15, 0.05, top + 0.155), brass(), verts=16, rot=(0, math.pi / 2, 0)))  # monocle
    cyl(0.003, 0.15, (0.14, 0.08, top + 0.08), brass(), verts=4)
    smooth_sides(cyl(0.11, 0.24, (0, 0, top + 0.36), mat("copper", metal=0.7, rough=0.35), verts=20))   # top hat
    smooth_sides(cyl(0.17, 0.015, (0, 0, top + 0.245), mat("copper", metal=0.7, rough=0.35), verts=20))
    smooth_sides(cyl(0.113, 0.03, (0, 0, top + 0.28), mat("gear_dark"), verts=20))
    gear(0.0, -0.115, top + 0.38, 0.045, 9, axis="y")
    smooth_sides(cyl(0.05, 0.3, (0.12, 0.27, 0.32), mat("gear_dark"), verts=10, rot=(0.3, 0, 0)))       # pocket-watch cane
    sphere(0.04, (0.12, 0.23, 0.47), brass())
    export("concept_automaton_jobsworth", smooth=None)


# ---------------------------------------------------------------------------
# C. Bobblehead bureaucrats: huge heads, little bodies, enormous glasses,
#    rubber stamps and ties. Big readable silhouettes from the isometric view.
# ---------------------------------------------------------------------------

def specs(z, r, round_=True, col="black"):
    for cy in (-1, 1):
        if round_:
            smooth_sides(cyl(r * 0.3, 0.015, (r * 0.92, cy * r * 0.36, z), mat(col), verts=18, rot=(0, math.pi / 2, 0)))
            smooth_sides(cyl(r * 0.24, 0.018, (r * 0.93, cy * r * 0.36, z), mat("glass", rough=0.05, metal=0.3), verts=18,
                             rot=(0, math.pi / 2, 0)))
        else:
            box((0.015, r * 0.58, r * 0.4), (r * 0.92, cy * r * 0.36, z), mat(col))
            box((0.018, r * 0.48, r * 0.3), (r * 0.93, cy * r * 0.36, z), mat("glass", rough=0.05, metal=0.3))
    box((0.015, r * 0.16, 0.015), (r * 0.94, 0, z), mat(col))


def bobble_rookie():
    reset(fine=True)
    windup_base(0.85)
    top = torso("shirt_blue", "navy", h=0.3, w=0.28, d=0.22)
    box((0.01, 0.05, 0.2), (0.115, 0, top - 0.14), mat("pink_tie"))
    r = 0.24
    face(top + r * 0.9, r, mood="smile", eyes=1.3)
    specs(top + r * 0.95, r)
    for k in range(5):                                                   # messy hair
        sphere(0.07, (-0.05 + (k % 3) * 0.05, -0.12 + k * 0.06, top + r * 1.7), mat("brown_hair"), smooth=True)
    for cy in (-1, 1):                                                   # three lanyards
        box((0.01, 0.018, 0.14), (0.12, cy * 0.05, top - 0.08), mat("lanyard_red" if cy < 0 else "lanyard_blue"))
    box((0.012, 0.06, 0.07), (0.125, 0, top - 0.17), mat("white"))
    key(0.35)
    export("concept_bobble_rookie", smooth=None)


def bobble_jobsworth():
    reset(fine=True)
    windup_base(0.85)
    top = torso("tweed", "wood_dark", h=0.3, w=0.3, d=0.22)
    box((0.01, 0.05, 0.2), (0.115, 0, top - 0.14), mat("post_red"))
    r = 0.24
    face(top + r * 0.9, r, mood="frown", eyes=0.9)
    specs(top + r * 0.95, r, round_=False)
    for k in range(5):                                                   # comb-over strands, flat on the scalp
        o = box((0.03, 0.34, 0.015), (-0.12 + k * 0.06, 0.02, top + r * 1.87 - abs(k - 2) * 0.012), mat("grey_hair"))
        spin(o, (0.12, (k - 2) * 0.12, 0))
    for cy in (-1, 1):
        sphere(0.06, (-0.05, cy * 0.2, top + r * 1.2), mat("grey_hair"), smooth=True)
    smooth_sides(cyl(0.035, 0.08, (0.14, 0.24, top - 0.05), mat("wood_dark"), verts=10))   # giant stamp
    box((0.11, 0.11, 0.04), (0.14, 0.24, top - 0.11), mat("post_red"))
    key(0.35)
    export("concept_bobble_jobsworth", smooth=None)


# ---------------------------------------------------------------------------
# D. Depot crew: modern hi-vis jackets, beanies, headsets and tablets; the
#    wind-up base becomes a little sack-truck wheel set.
# ---------------------------------------------------------------------------

def crew_base():
    smooth_sides(cyl(0.18, 0.06, (0, 0, 0.05), mat("steel_dark"), verts=24))
    for cy in (-1, 1):
        cyl(0.07, 0.05, (-0.1, cy * 0.17, 0.07), mat("rubber"), verts=16, rot=(math.pi / 2, 0, 0))
    box((0.04, 0.3, 0.04), (-0.1, 0, 0.07), mat("steel"))
    smooth_sides(cyl(0.12, 0.1, (0, 0, 0.13), brass(), verts=20))
    for cy in (-1, 1):                                                   # chunky boots
        box((0.2, 0.1, 0.09), (0.05, cy * 0.08, 0.215), mat("black", rough=0.6), bevel=0.03)


def hivis_jacket(col):
    box((0.29, 0.38, 0.42), (0, 0, 0.45), mat(col, rough=0.45), bevel=0.06)
    for z in (0.36, 0.5):
        box((0.295, 0.385, 0.03), (0, 0, z), mat("silver", metal=0.6, rough=0.25))
    box((0.005, 0.01, 0.4), (0.147, 0, 0.45), mat("steel_dark"))         # zip


def crew_rookie():
    reset(fine=True)
    crew_base()
    top = torso("navy", "navy")
    hivis_jacket("hivis")
    face(top + 0.13, 0.15, mood="smile")
    smooth_sides(cyl(0.155, 0.1, (0, 0, top + 0.22), mat("beanie"), verts=20))
    sphere(0.155, (0, 0, top + 0.26), mat("beanie"), scale=(1, 1, 0.6), smooth=True)
    smooth_sides(cyl(0.158, 0.04, (0, 0, top + 0.18), mat("beanie", rough=0.9), verts=20))
    sphere(0.04, (0, 0, top + 0.36), mat("white"), smooth=True)          # bobble
    for cy in (-1, 1):                                                   # headset
        smooth_sides(cyl(0.04, 0.03, (0, cy * 0.155, top + 0.13), mat("tablet"), verts=14, rot=(math.pi / 2, 0, 0)))
    box((0.1, 0.01, 0.01), (0.07, -0.16, top + 0.08), mat("tablet"))
    sphere(0.015, (0.12, -0.15, top + 0.08), mat("tablet"))
    box((0.02, 0.18, 0.13), (0.15, 0.2, 0.36), mat("tablet"), bevel=0.01)   # tablet
    box((0.022, 0.15, 0.1), (0.155, 0.2, 0.36), mat("screen", emit=1.0))
    export("concept_crew_rookie", smooth=None)


def crew_jobsworth():
    reset(fine=True)
    crew_base()
    top = torso("navy", "navy", w=0.38)
    hivis_jacket("hivis_orange")
    face(top + 0.13, 0.15, mood="frown")
    smooth_sides(cyl(0.17, 0.12, (0, 0, top + 0.25), mat("white", rough=0.3), verts=20))   # hard hat
    sphere(0.17, (0, 0, top + 0.3), mat("white", rough=0.3), scale=(1, 1, 0.6), smooth=True)
    o = box((0.08, 0.3, 0.015), (0.17, 0, top + 0.2), mat("white", rough=0.3))
    spin(o, (0, 0.15, 0))
    box((0.24, 0.03, 0.03), (0.0, 0, top + 0.38), mat("white", rough=0.3))
    box((0.02, 0.2, 0.16), (0.16, -0.25, 0.45), mat("wood_dark"))       # clipboard
    box((0.022, 0.17, 0.12), (0.17, -0.25, 0.44), mat("white"))
    cyl(0.012, 0.12, (0.15, 0.27, 0.36), mat("tablet"), verts=8, rot=(0, math.pi / 2, 0))   # radio
    box((0.05, 0.06, 0.12), (0.12, 0.27, 0.3), mat("tablet"), bevel=0.01)
    sphere(0.012, (0.12, 0.27, 0.38), mat("led", emit=2.0))
    export("concept_crew_jobsworth", smooth=None)


ALL = [parcel_post_rookie, parcel_post_jobsworth, automaton_rookie, automaton_jobsworth,
       bobble_rookie, bobble_jobsworth, crew_rookie, crew_jobsworth]

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ba.OUT = argv[0] if argv else os.path.join(os.path.dirname(__file__), "..", "..", "concepts")
    os.makedirs(ba.OUT, exist_ok=True)
    for f in ALL:
        f()
