"""Yard dressing for the depot: shipping containers, wheelie bins, oil drums,
a skip, a grit bin, planters and a picnic bench.

    python tools/blender/build_yard.py -- [names]

Writes assets/models/yard_<name>.glb. Origin on the ground at the middle of
each prop's footprint; long sides run along +X.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import build_assets as ba  # noqa: E402
from build_assets import box, cyl, sphere, cone, mat, reset, export, prism  # noqa: E402

ba.PALETTE.update({
    "box_blue": (0.16, 0.33, 0.55),
    "box_blue_dark": (0.11, 0.24, 0.41),
    "box_rust": (0.62, 0.27, 0.16),
    "box_rust_dark": (0.46, 0.19, 0.11),
    "box_green": (0.22, 0.45, 0.33),
    "box_green_dark": (0.15, 0.33, 0.24),
    "bin_green": (0.17, 0.38, 0.22),
    "bin_black": (0.13, 0.13, 0.14),
    "bin_blue": (0.18, 0.34, 0.62),
    "drum_blue": (0.13, 0.32, 0.62),
    "drum_red": (0.70, 0.16, 0.13),
    "drum_yellow": (0.92, 0.70, 0.12),
    "skip_yellow": (0.95, 0.72, 0.10),
    "rubble": (0.55, 0.50, 0.44),
    "rubble_dark": (0.40, 0.36, 0.32),
    "leaf": (0.30, 0.50, 0.24),
    "leaf_dark": (0.20, 0.38, 0.18),
    "leaf_light": (0.45, 0.62, 0.30),
    "soil": (0.28, 0.20, 0.14),
    "bench_wood": (0.58, 0.40, 0.24),
    "flower_red": (0.86, 0.22, 0.20),
    "flower_white": (0.95, 0.93, 0.88),
})


def _container(name, body, dark):
    """A 20 ft box: corrugated walls, corner castings, end doors with bars."""
    reset()
    L, W, H = 6.0, 2.4, 2.55
    B = mat(body, rough=0.6, metal=0.25)
    D = mat(dark, rough=0.6, metal=0.25)
    K = mat("steel_dark", rough=0.5, metal=0.6)
    box((L - 0.1, W - 0.12, H - 0.14), (0, 0, H * 0.5 + 0.02), B)
    # corrugation: vertical ribs along both long sides and the closed end
    n = 26
    for i in range(n):
        x = -L * 0.5 + 0.25 + i * (L - 0.5) / (n - 1)
        for sy in (-1, 1):
            box((0.1, 0.05, H - 0.32), (x, sy * (W * 0.5 - 0.04), H * 0.5 + 0.02), D)
    for j in range(9):
        y = -W * 0.5 + 0.3 + j * (W - 0.6) / 8
        box((0.05, 0.1, H - 0.32), (-L * 0.5 + 0.03, y, H * 0.5 + 0.02), D)
    # roof ribs and frame rails
    for i in range(12):
        box((0.2, W - 0.2, 0.03), (-L * 0.5 + 0.4 + i * 0.47, 0, H - 0.04), D)
    for sy in (-1, 1):
        for z in (0.08, H - 0.08):
            box((L, 0.12, 0.14), (0, sy * (W * 0.5 - 0.06), z), D)
    for sx in (-1, 1):
        for z in (0.08, H - 0.08):
            box((0.12, W, 0.14), (sx * (L * 0.5 - 0.06), 0, z), D)
    # corner posts and castings
    for sx in (-1, 1):
        for sy in (-1, 1):
            box((0.16, 0.16, H), (sx * (L * 0.5 - 0.08), sy * (W * 0.5 - 0.08), H * 0.5), D)
            for z in (0.09, H - 0.09):
                box((0.19, 0.19, 0.19), (sx * (L * 0.5 - 0.08), sy * (W * 0.5 - 0.08), z), K)
    # door end (+X): two leaves, four locking bars with handles
    box((0.04, W - 0.3, H - 0.36), (L * 0.5 - 0.02, 0, H * 0.5), D)
    box((0.05, 0.03, H - 0.4), (L * 0.5, 0, H * 0.5), K)
    for y in (-0.85, -0.45, 0.45, 0.85):
        cyl(0.025, H - 0.3, (L * 0.5 + 0.03, y, H * 0.5), mat("silver", rough=0.3, metal=0.8), verts=8)
        box((0.05, 0.22, 0.04), (L * 0.5 + 0.06, y - 0.08, 1.1), mat("silver", rough=0.3, metal=0.8))
    for z in (0.5, 1.3, 2.05):
        for sy in (-1, 1):
            box((0.03, 0.12, 0.08), (L * 0.5 + 0.02, sy * 1.05, z), K)       # hinges
    # placard and a white ID stripe on the side
    for sy in (-1, 1):
        box((0.9, 0.015, 0.22), (-1.6, sy * (W * 0.5 + 0.01), H - 0.4), mat("white"))
        box((0.3, 0.015, 0.3), (2.3, sy * (W * 0.5 + 0.01), 0.5), mat("white"))
    export(name)


def build_container_blue():
    _container("yard_container_blue", "box_blue", "box_blue_dark")


def build_container_rust():
    _container("yard_container_rust", "box_rust", "box_rust_dark")


def build_container_green():
    _container("yard_container_green", "box_green", "box_green_dark")


def _bin(x, y, body, lid_open=0.0):
    B = mat(body, rough=0.55)
    R = mat("rubber", rough=0.85)
    # tapered body
    pts = [(-0.3, -0.28), (0.3, -0.28), (0.3, 0.28), (-0.3, 0.28)]
    o = prism(pts, 0.92, 0.08, B)
    o.location = (x, y, 0)
    for v in o.data.vertices:
        if v.co.z < 0.5:
            v.co.x *= 0.86
            v.co.y *= 0.86
    box((0.66, 0.64, 0.06), (x, y + 0.02, 1.03), B, bevel=0.02)             # lid
    box((0.08, 0.66, 0.05), (x - 0.33, y + 0.02, 0.98), B)                   # lid lip
    cyl(0.025, 0.56, (x + 0.33, y, 0.96), R, verts=8, rot=(math.pi / 2, 0, 0))  # handle
    for sy in (-1, 1):
        cyl(0.1, 0.06, (x + 0.24, y + sy * 0.25, 0.1), R, verts=12, rot=(math.pi / 2, 0, 0))
    box((0.02, 0.2, 0.12), (x - 0.3, y, 0.7), mat("white"))                  # house number sticker


def build_bins():
    reset()
    _bin(0, -0.38, "bin_green")
    _bin(0.05, 0.38, "bin_black")
    _bin(-0.02, 1.14, "bin_blue")
    export("yard_bins")


def _drum(x, y, z, col, rot=None):
    D = mat(col, rough=0.45, metal=0.35)
    K = mat("steel_dark", rough=0.5, metal=0.5)
    if rot is None:
        cyl(0.29, 0.88, (x, y, z + 0.44), D, verts=18)
        for h in (0.04, 0.3, 0.58, 0.84):
            cyl(0.3, 0.035, (x, y, z + h), K, verts=18)
        cyl(0.05, 0.02, (x + 0.15, y, z + 0.885), K, verts=8)
    else:
        cyl(0.29, 0.88, (x, y, z + 0.29), D, verts=18, rot=rot)
        for h in (-0.4, -0.14, 0.14, 0.4):
            cyl(0.3, 0.035, (x + h, y, z + 0.29), K, verts=18, rot=rot)


def build_drums():
    reset()
    # a pallet of four drums and one lying alongside
    box((1.3, 1.3, 0.12), (0, 0, 0.06), mat("wood"))
    for k in range(3):
        box((1.3, 0.12, 0.04), (0, -0.55 + k * 0.55, 0.14), mat("wood_dark"))
    _drum(-0.31, -0.31, 0.16, "drum_blue")
    _drum(0.31, -0.31, 0.16, "drum_blue")
    _drum(-0.31, 0.31, 0.16, "drum_red")
    _drum(0.31, 0.31, 0.16, "drum_yellow")
    _drum(0.2, 1.1, 0.0, "drum_blue", rot=(0, math.pi / 2, 0.0))
    export("yard_drums")


def build_skip():
    """A builder's skip: tapered yellow tub, lifting lugs, rubble heaped inside."""
    reset()
    Y = mat("skip_yellow", rough=0.55, metal=0.2)
    K = mat("steel_dark", rough=0.5, metal=0.5)
    L0, L1, W, H = 2.4, 3.6, 1.7, 1.2
    # tub: an open-topped frustum (sloped ends, straight sides) with thickness
    import bpy
    import bmesh
    me = bpy.data.meshes.new("tub")
    bm = bmesh.new()
    z0, z1 = 0.12, 0.12 + H
    vs = [bm.verts.new(v) for v in [(-L0 / 2, -W / 2, z0), (L0 / 2, -W / 2, z0), (L0 / 2, W / 2, z0), (-L0 / 2, W / 2, z0),
                                    (-L1 / 2, -W / 2, z1), (L1 / 2, -W / 2, z1), (L1 / 2, W / 2, z1), (-L1 / 2, W / 2, z1)]]
    for f in [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        bm.faces.new([vs[i] for i in f])
    bm.to_mesh(me)
    bm.free()
    tub = bpy.data.objects.new("tub", me)
    bpy.context.collection.objects.link(tub)
    ba.assign(tub, Y)
    bpy.context.view_layer.objects.active = tub
    tub.select_set(True)
    mod = tub.modifiers.new("solid", "SOLIDIFY")
    mod.thickness = 0.07
    bpy.ops.object.modifier_apply(modifier="solid")
    box((L1 + 0.1, 0.1, 0.1), (0, -W * 0.5, H + 0.12), Y)
    box((L1 + 0.1, 0.1, 0.1), (0, W * 0.5, H + 0.12), Y)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(0.07, 0.18, (sx * 0.9, sy * (W * 0.5 + 0.08), 0.75), K, verts=10, rot=(math.pi / 2, 0, 0))
    for sx in (-0.8, 0.8):
        box((0.12, W, 0.12), (sx, 0, 0.06), K)
    # rubble: bricks, planks and broken slabs
    random.seed(11)
    for i in range(30):
        x = random.uniform(-1.2, 1.2)
        y = random.uniform(-0.6, 0.6)
        z = 0.55 + random.uniform(0, 0.55) - abs(x) * 0.15
        o = box((random.uniform(0.15, 0.4), random.uniform(0.1, 0.25), random.uniform(0.08, 0.2)), (x, y, z),
                mat(random.choice(["rubble", "rubble_dark", "brick", "concrete"])))
        o.rotation_euler = (random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), random.uniform(0, 3))
    for i in range(4):
        o = box((random.uniform(1.0, 1.8), 0.16, 0.04), (random.uniform(-0.5, 0.5), random.uniform(-0.4, 0.4), 1.0 + i * 0.06),
                mat("wood"))
        o.rotation_euler = (random.uniform(-0.3, 0.3), random.uniform(-0.25, 0.25), random.uniform(-0.6, 0.6))
    box((L0 - 0.1, W - 0.15, 0.5), (0, 0, 0.4), mat("rubble_dark"))
    export("yard_skip")


def build_grit_bin():
    """The yellow council grit bin, a fixture of every British yard."""
    reset()
    Y = mat("skip_yellow", rough=0.5)
    box((1.0, 0.7, 0.62), (0, 0, 0.31), Y, bevel=0.06)
    o = box((1.06, 0.76, 0.14), (0, 0, 0.67), Y, bevel=0.05)
    box((0.42, 0.02, 0.14), (0, -0.36, 0.42), mat("black"))
    box((0.36, 0.022, 0.08), (0, -0.36, 0.42), mat("skip_yellow", rough=0.4))
    export("yard_grit_bin")


def _shrub(x, y, z, r):
    random.seed(int(x * 100 + y * 31))
    for i in range(7):
        a = i * math.tau / 7
        sphere(r * random.uniform(0.45, 0.65), (x + math.cos(a) * r * 0.45, y + math.sin(a) * r * 0.45,
               z + r * random.uniform(0.25, 0.5)), mat(random.choice(["leaf", "leaf_dark", "leaf_light"]), rough=0.8),
               segs=8, rings=6)
    sphere(r * 0.6, (x, y, z + r * 0.75), mat("leaf", rough=0.8), segs=8, rings=6)


def build_planter():
    """Concrete planter trough with shrubs and a few flowers."""
    reset()
    C = mat("concrete", rough=0.9)
    box((2.0, 0.7, 0.5), (0, 0, 0.25), C, bevel=0.04)
    box((1.86, 0.56, 0.05), (0, 0, 0.47), mat("soil"))
    for x, r in ((-0.6, 0.38), (0.05, 0.42), (0.65, 0.34)):
        _shrub(x, 0, 0.48, r)
    random.seed(5)
    for i in range(8):
        sphere(0.05, (random.uniform(-0.85, 0.85), random.choice([-0.25, 0.25]), 0.56),
               mat(random.choice(["flower_red", "flower_white"])), segs=6, rings=4)
    export("yard_planter")


def build_bench():
    """A picnic bench for tea breaks."""
    reset()
    W = mat("bench_wood", rough=0.75)
    K = mat("wood_dark", rough=0.8)
    for k in range(4):
        box((1.8, 0.17, 0.05), (0, -0.27 + k * 0.18, 0.74), W, bevel=0.01)
    for sy in (-1, 1):
        for k in range(2):
            box((1.8, 0.14, 0.05), (0, sy * (0.62 + k * 0.15), 0.44), W, bevel=0.01)
    for sx in (-0.7, 0.7):
        for sy in (-1, 1):
            o = box((0.08, 0.08, 1.0), (sx, sy * 0.35, 0.4), K)
            o.rotation_euler = (sy * 0.55, 0, 0)
        box((0.08, 1.6, 0.06), (sx, 0, 0.38), K)
    # mugs of tea left behind
    for x in (-0.4, 0.3):
        cyl(0.045, 0.1, (x, 0.05, 0.82), mat("white"), verts=10)
    export("yard_bench")


BUILDERS = [build_container_blue, build_container_rust, build_container_green, build_bins, build_drums,
            build_skip, build_grit_bin, build_planter, build_bench]

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for b in BUILDERS:
        if not only or b.__name__ in only:
            b()
