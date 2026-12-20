"""Recognisable cargo for themed lorries (house move, band on tour, garden centre).

Run with Blender's Python module (pip install bpy):
    python tools/blender/build_cargo.py            # every object
    python tools/blender/build_cargo.py -- piano   # just some

Writes assets/models/cargo/<id>.glb. Each object is modelled on its canonical
footprint (see FOOTPRINTS, mirrored in src/game/cargo.gd): grid cell (x, y)
is centred on Blender (x, -y), floor at z = 0, and everything stays under
0.8 high so cargo can be stacked. Objects are designed to read clearly from
straight above (the Top view) as well as from the isometric camera.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import build_assets as ba  # noqa: E402
import bmesh  # noqa: E402
import bpy  # noqa: E402

OUT = os.path.join(ba.ROOT, "assets", "models", "cargo")
IN = 0.05  # gap to the cell edge

_mats = {}


def M(hex_, rough=0.6, metal=0.0, emit=0.0):
    key = (hex_, rough, metal, emit)
    if key not in _mats:
        h = hex_.lstrip("#")
        col = tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
        m = bpy.data.materials.new("m" + h)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*col, 1.0)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if emit:
            b.inputs["Emission Color"].default_value = (*col, 1.0)
            b.inputs["Emission Strength"].default_value = emit
        _mats[key] = m
    return _mats[key]


# shared colours
WOOD = "#9a6a3c"
WOOD_D = "#6a4428"
WOOD_L = "#c9a26b"
BLACK = "#1c1d21"
GLOSS = "#141518"
WHITE = "#f1efe8"
CHROME = "#c8ccd2"
BRASS = "#d4a640"
LEAF = "#4f9a46"
LEAF_D = "#3a7a36"
SOIL = "#4a3426"
TERRA = "#c46a3c"


def chrome():
    return M(CHROME, 0.25, 0.9)


def brass():
    return M(BRASS, 0.3, 0.8)


# ---------------------------------------------------------------------------
# Grid-space helpers: x to the right, y down the screen (grid rows).
# ---------------------------------------------------------------------------

def gbox(x0, y0, x1, y1, z0, z1, mat, bevel=0.0):
    return ba.box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, -(y0 + y1) / 2, (z0 + z1) / 2), mat, bevel=bevel)


def gcyl(x, y, r, z0, z1, mat, verts=24):
    return ba.cyl(r, z1 - z0, (x, -y, (z0 + z1) / 2), mat, verts=verts)


def gcyl_x(x0, x1, y, z, r, mat, verts=24):
    """Cylinder lying along x."""
    return ba.cyl(r, x1 - x0, ((x0 + x1) / 2, -y, z), mat, verts=verts, rot=(0, math.pi / 2, 0))


def gcyl_y(y0, y1, x, z, r, mat, verts=24):
    """Cylinder lying along y."""
    return ba.cyl(r, y1 - y0, (x, -(y0 + y1) / 2, z), mat, verts=verts, rot=(math.pi / 2, 0, 0))


def gsph(x, y, z, r, mat, scale=(1, 1, 1)):
    return ba.sphere(r, (x, -y, z), mat, segs=16, rings=10, scale=scale, smooth=True, lod=True)


def gcone(x, y, r1, r2, z0, z1, mat, verts=24):
    return ba.cone(r1, r2, z1 - z0, (x, -y, (z0 + z1) / 2), mat, verts=verts)


def gprism(points, z0, z1, mat):
    return ba.prism([(x, -y) for x, y in points], z1 - z0, z0, mat)


def gtorus(x, y, z, R, r, mat, seg=32):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=(x, -y, z),
                                     major_segments=seg, minor_segments=8)
    o = bpy.context.active_object
    for p in o.data.polygons:
        p.use_smooth = True
    return ba.assign(o, mat)


def spin(o, euler, pivot=None):
    """Rotate a part's mesh about a pivot (default: its own centre).

    Parts are built with their position baked into the mesh, so rotating the
    object itself would swing it around the world origin."""
    from mathutils import Euler, Matrix, Vector
    vs = [v.co for v in o.data.vertices]
    if pivot is None:
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        pivot = (lo + hi) / 2
    pivot = Vector(pivot)
    o.data.transform(Matrix.Translation(pivot) @ Euler(euler).to_matrix().to_4x4() @ Matrix.Translation(-pivot))
    return o


def move(o, offset):
    from mathutils import Matrix, Vector
    o.data.transform(Matrix.Translation(Vector(offset)))
    return o


def rot_z(o, deg):
    """Turn a part about its own vertical axis (degrees, clockwise on screen)."""
    return spin(o, (0, 0, -math.radians(deg)))


def ellipse(cx, cy, rx, ry, n=32, a0=0.0, a1=math.tau):
    pts = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n if a1 - a0 >= math.tau - 1e-6 else n - 1)
        pts.append((cx + math.cos(a) * rx, cy + math.sin(a) * ry))
    return pts


def rounded_rect(x0, y0, x1, y1, r, seg=6):
    pts = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(seg + 1):
            t = math.radians(a + 90 * i / seg)
            pts.append((cx + math.cos(t) * r, cy + math.sin(t) * r))
    return pts


def legs(points, z1, r=0.035, mat=None):
    for x, y in points:
        gcyl(x, y, r, 0, z1, mat or M(WOOD_D))


def hull(cx, cy, length, width, depth, z_top, outer, inner, along_x=True, sections=18, ring=10):
    """A canoe-style hull lofted from half-ellipse sections, open at the top."""
    bm = bmesh.new()
    rows_o, rows_i = [], []
    for k in range(sections + 1):
        t = -1 + 2 * k / sections
        f = max(0.0, 1 - t * t) ** 0.5
        w = width * 0.5 * f
        d = depth * (0.35 + 0.65 * f)
        ro, ri = [], []
        for j in range(ring + 1):
            th = math.pi * j / ring
            u = math.cos(th)
            v = math.sin(th)
            a = t * length * 0.5
            for row, scale, lift in ((ro, 1.0, 0.0), (ri, 0.88, 0.03)):
                yy = u * w * scale
                zz = z_top - v * d * scale + lift * v
                p = (cx + a, -(cy + yy), zz) if along_x else (cx + yy, -(cy + a), zz)
                row.append(bm.verts.new(p))
        rows_o.append(ro)
        rows_i.append(ri)
    for rows, flip in ((rows_o, False), (rows_i, True)):
        for k in range(sections):
            for j in range(ring):
                q = [rows[k][j], rows[k + 1][j], rows[k + 1][j + 1], rows[k][j + 1]]
                try:
                    bm.faces.new(list(reversed(q)) if flip else q)
                except ValueError:
                    pass
    mesh = bpy.data.meshes.new("hull")
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new("hull", mesh)
    bpy.context.collection.objects.link(o)
    for p in o.data.polygons:
        p.use_smooth = True
    # two material slots: outside, inside (second half of the faces)
    o.data.materials.append(outer)
    o.data.materials.append(inner)
    n = len(o.data.polygons)
    for i, p in enumerate(o.data.polygons):
        p.material_index = 0 if i < n // 2 else 1
    return o


def books(x0, y0, x1, y1, z, along_x=True, h=0.08, seed=0):
    cols = ["#b5653f", "#3f6f9a", "#c9a24a", "#6f8f5a", "#8a5f74", "#e8e2d0", "#2f5f5a", "#a5523f"]
    span = (x1 - x0) if along_x else (y1 - y0)
    n = max(1, int(span / 0.07))
    step = span / n
    for i in range(n):
        c = cols[(i * 3 + seed) % len(cols)]
        hh = h * (0.8 + 0.25 * ((i + seed) % 3) / 2)
        if along_x:
            gbox(x0 + i * step + 0.004, y0, x0 + (i + 1) * step - 0.004, y1 - 0.02 * ((i + seed) % 2), z, z + hh, M(c))
        else:
            gbox(x0, y0 + i * step + 0.004, x1 - 0.02 * ((i + seed) % 2), y0 + (i + 1) * step - 0.004, z, z + hh, M(c))


# ---------------------------------------------------------------------------
# House move
# ---------------------------------------------------------------------------

def _loop(pts, z):
    """Closed loop path (grid x, y) at height z, first point repeated."""
    pts = list(pts)
    return [(x, y, z) for x, y in pts + pts[:2]]


def armchair():
    """Mustard wingback armchair: rolled arms, buttoned back, piped cushion, turned legs."""
    f = M("#c9a24a", 0.85)
    fd = M("#a8842e", 0.85)
    leg = M(WOOD_D, 0.45)
    for x, y in ((-0.33, -0.36), (0.33, -0.36), (-0.33, 0.36), (0.33, 0.36)):
        gcone(x, y, 0.022, 0.032, 0.0, 0.09, leg, 12)
        gsph(x, y, 0.02, 0.026, M(BRASS, 0.3, 0.7))                                     # brass castor cup
    gprism(rounded_rect(-0.38, -0.4, 0.38, 0.4, 0.06), 0.08, 0.24, f)                  # seat base
    ba.sweep(_loop(rounded_rect(-0.38, -0.4, 0.38, 0.4, 0.06), 0.085), ba.circle_prof(0, 0, 0.012, 6), fd, caps=False)
    for k in range(9):                                                                 # skirt pleats
        gbox(-0.34 + k * 0.085, 0.4, -0.33 + k * 0.085, 0.405, 0.09, 0.22, fd)
    gprism(rounded_rect(-0.27, -0.26, 0.27, 0.38, 0.07), 0.24, 0.33, f)                # seat cushion
    ba.sweep(_loop(rounded_rect(-0.27, -0.26, 0.27, 0.38, 0.07), 0.33), ba.circle_prof(0, 0, 0.01, 6), fd, caps=False)
    # buttoned back with wings
    gprism(rounded_rect(-0.36, -0.42, 0.36, -0.24, 0.06), 0.08, 0.62, f)
    gsph(0.0, -0.33, 0.62, 0.36, f, (1.0, 0.25, 0.28))                                  # humped top
    for r in range(3):
        for c in range(4 - r % 2):
            x = -0.21 + c * 0.14 + (r % 2) * 0.07
            gsph(x, -0.235, 0.38 + r * 0.09, 0.013, fd)                                 # buttons
            for dx, dz in ((0.035, 0.022), (-0.035, 0.022)):
                o = gbox(-0.035, -0.002, 0.035, 0.002, -0.003, 0.003, fd)
                spin(o, (0, math.atan2(dz, dx), 0), (0, 0, 0))
                move(o, (x + dx / 2, 0.235, 0.38 + r * 0.09 + dz / 2))
    for s in (-1, 1):
        gprism(rounded_rect(min(s * 0.31, s * 0.4), -0.42, max(s * 0.31, s * 0.4), -0.08, 0.04), 0.24, 0.6, f)                                                            # wings
        gbox(min(s * 0.27, s * 0.4), -0.36, max(s * 0.27, s * 0.4), 0.38, 0.08, 0.4, f, 0.02)   # arm block
        gcyl_y(-0.36, 0.4, s * 0.34, 0.42, 0.075, f, 24)                                 # rolled arm
        gcyl_y(0.395, 0.41, s * 0.34, 0.42, 0.06, fd, 24)                                # scroll face
        gsph(s * 0.34, 0.412, 0.42, 0.018, M(BRASS, 0.3, 0.7))
    gsph(0.12, -0.12, 0.42, 0.1, M("#3f7fd0", 0.8), (1.1, 0.45, 0.9))                     # cushion
    gbox(-0.2, 0.08, 0.02, 0.24, 0.33, 0.345, M("#e8e4d8", 0.9))                           # folded newspaper
    for k in range(4):
        gbox(-0.18, 0.1 + k * 0.035, 0.0, 0.112 + k * 0.035, 0.345, 0.347, M("#8a8a8a", 0.9))
    gprism(rounded_rect(-0.18, -0.42, 0.18, -0.25, 0.05), 0.69, 0.7, M(WHITE, 0.95))       # antimacassar


def gwedge(x0, x1, y_back, y_front, z0, h_back, h_front, mat):
    """Box along x whose top slopes from h_back (at y_back) to h_front (at y_front)."""
    import bmesh
    pts = []
    for x in (x0, x1):
        pts += [(x, -y_back, z0), (x, -y_front, z0), (x, -y_front, z0 + h_front), (x, -y_back, z0 + h_back)]
    faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me = bpy.data.meshes.new("wedge")
    me.from_pydata(pts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("wedge", me)
    bpy.context.collection.objects.link(o)
    return ba.assign(o, mat)


def washer():
    w = M(WHITE, 0.3)
    gbox(-0.4, -0.4, 0.4, 0.38, 0.03, 0.8, w, 0.04)                            # cabinet
    gbox(-0.38, -0.38, 0.38, 0.38, 0.0, 0.04, M("#b8bcc2", 0.5))               # plinth
    gbox(-0.4, -0.4, 0.4, 0.38, 0.8, 0.82, M("#e6e4dc", 0.3), 0.01)            # worktop lid
    gbox(-0.38, 0.38, 0.38, 0.4, 0.64, 0.78, M("#d8dbe0", 0.3))                # control panel
    gbox(-0.36, 0.4, -0.14, 0.41, 0.66, 0.76, M("#c8ccd2", 0.3))               # soap drawer
    gbox(-0.34, 0.41, -0.16, 0.415, 0.69, 0.71, M("#9aa3ab", 0.3))
    gbox(-0.08, 0.4, 0.12, 0.41, 0.68, 0.75, M("#22303a", 0.2))                # display
    gbox(-0.06, 0.411, 0.08, 0.413, 0.7, 0.73, M("#5cd88a", 0.2, 0, 2.0))
    gcyl_y(0.4, 0.44, 0.26, 0.71, 0.055, chrome(), 24)                          # programme dial
    gcyl_y(0.44, 0.45, 0.26, 0.71, 0.04, M(WHITE, 0.3), 24)
    for k in range(3):
        gsph(-0.05 + k * 0.07, 0.405, 0.655, 0.012, M("#3f7fd0"))
    gcyl_y(0.38, 0.42, 0.0, 0.34, 0.27, chrome(), 40)                           # door ring
    gcyl_y(0.4, 0.44, 0.0, 0.34, 0.22, M("#e6e4dc", 0.3), 40)
    gcyl_y(0.41, 0.45, 0.0, 0.34, 0.18, M("#4a7090", 0.05, 0.2), 40)           # glass
    gsph(0.02, 0.4, 0.3, 0.12, M("#e5584f", 0.8), (1, 0.4, 0.8))               # socks in the drum
    gsph(-0.06, 0.4, 0.36, 0.1, M("#f2c84b", 0.8), (1, 0.4, 0.8))
    gbox(0.24, 0.42, 0.3, 0.45, 0.28, 0.4, chrome())                           # door handle
    # laundry basket on top, full of washing
    bk = M("#c9a26b", 0.8)
    gprism(rounded_rect(-0.32, -0.3, 0.26, 0.24, 0.08), 0.82, 0.98, bk)
    for k in range(4):
        gprism(rounded_rect(-0.325, -0.305, 0.265, 0.245, 0.08), 0.85 + k * 0.035, 0.86 + k * 0.035, M("#9a6a3c", 0.8))
    for x, y, c in ((-0.15, -0.12, "#9ad0e8"), (0.08, -0.1, WHITE), (-0.1, 0.08, "#e87ab0"), (0.1, 0.08, "#4f9a46")):
        gsph(x, y, 0.98, 0.12, M(c, 0.9), (1, 1, 0.45))
    gbox(-0.38, -0.4, -0.3, 0.3, 0.82, 0.83, M("#f2c84b"))                    # tape holding the lid


def fridge():
    """Retro two-door fridge: rounded mint body, chrome lever handles, badge, magnets."""
    c = M("#9fd6c8", 0.25)
    cd = M("#7fb8aa", 0.3)
    ch = M(CHROME, 0.15, 0.85)
    gbox(-0.34, -0.3, 0.34, 0.3, 0.0, 0.05, M(BLACK, 0.6), 0.01)                          # kick plinth
    gprism(rounded_rect(-0.38, -0.34, 0.38, 0.34, 0.12), 0.05, 0.62, c)
    gsph(0.0, 0.0, 0.62, 0.37, c, (1.0, 0.9, 0.16))                                       # domed top
    ba.sweep(_loop(rounded_rect(-0.38, -0.34, 0.38, 0.34, 0.12), 0.06), ba.circle_prof(0, 0, 0.012, 6), ch, caps=False)
    gbox(-0.36, 0.33, 0.36, 0.345, 0.46, 0.47, cd)                                        # door split
    for z0, z1 in ((0.08, 0.45), (0.48, 0.64)):                                            # door panels
        gbox(-0.32, 0.335, 0.32, 0.35, z0, z1, c, 0.01)
    for z in (0.32, 0.56):                                                                 # lever handles
        ba.tube([(0.2, 0.35, z - 0.06), (0.24, 0.4, z - 0.03), (0.24, 0.41, z + 0.03), (0.2, 0.35, z + 0.05)], 0.014, ch, 8)
        gbox(0.17, 0.35, 0.23, 0.365, z - 0.08, z + 0.07, ch, 0.005)
    gbox(-0.16, 0.35, 0.04, 0.358, 0.39, 0.42, ch, 0.004)                                  # badge
    gbox(-0.14, 0.357, 0.02, 0.36, 0.4, 0.41, M("#d9473f", 0.3))
    for k in range(6):                                                                     # vent louvres
        gbox(-0.28 + k * 0.1, 0.33, -0.22 + k * 0.1, 0.36, 0.055, 0.075, M(BLACK, 0.5))
    for x, z, col in ((-0.25, 0.3, "#d9473f"), (-0.15, 0.22, "#f2c84b"), (0.05, 0.18, "#3f7fd0"), (-0.22, 0.12, "#4f9a46")):
        gcyl_y(0.35, 0.37, x, z, 0.022, M(col, 0.3), 12)                                    # magnets
    gbox(-0.05, 0.35, 0.1, 0.355, 0.2, 0.32, M(WHITE, 0.9))                                # shopping list
    gcyl(0.15, -0.05, 0.14, 0.71, 0.75, M(WHITE, 0.3), 24)                                 # fruit bowl
    for k, col in enumerate(("#e5584f", "#f28a2a", "#9acd32", "#e5584f")):
        gsph(0.15 + math.cos(k * 1.6) * 0.06, -0.05 + math.sin(k * 1.6) * 0.06, 0.77, 0.04, M(col, 0.4))
    gcyl(-0.18, 0.1, 0.05, 0.69, 0.76, M("#3a6ab0", 0.2), 16)                                # biscuit tin
    gcyl(-0.18, 0.1, 0.052, 0.755, 0.765, M("#f2c84b", 0.3), 16)


def wardrobe():
    """Victorian wardrobe laid on its back: panelled doors, mirror, cornice, drawer, straps."""
    w = M(WOOD, 0.55)
    wd = M(WOOD_D, 0.55)
    wl = M(WOOD_L, 0.5)
    gbox(-0.42, -0.36, 1.42, 0.36, 0.0, 0.05, wd, 0.01)                                   # back panel on blankets
    gbox(-0.4, -0.34, 1.4, 0.34, 0.05, 0.28, w, 0.015)                                    # carcass
    gbox(1.32, -0.4, 1.45, 0.4, 0.0, 0.32, wd, 0.015)                                     # cornice
    gbox(1.38, -0.42, 1.45, 0.42, 0.0, 0.34, w, 0.01)
    gbox(-0.45, -0.38, -0.34, 0.38, 0.0, 0.3, wd, 0.015)                                  # plinth
    for k in range(6):                                                                    # dentil moulding
        gbox(1.33, -0.32 + k * 0.12, 1.36, -0.28 + k * 0.12, 0.29, 0.31, wl)
    # two panelled doors and a drawer
    for y0, y1, mirror in ((-0.32, -0.01, False), (0.01, 0.32, True)):
        gbox(0.0, y0, 1.28, y1, 0.28, 0.3, w, 0.006)
        gbox(0.06, y0 + 0.05, 1.22, y1 - 0.05, 0.3, 0.305, wd)
        if mirror:
            gprism(rounded_rect(0.1, y0 + 0.07, 1.18, y1 - 0.07, 0.08), 0.3, 0.31, M("#cfe6ee", 0.03, 0.6))
            gbox(0.3, y0 + 0.1, 0.9, y0 + 0.13, 0.31, 0.312, M(WHITE, 0.05, 0.3))       # glint
        else:
            for a, b in ((0.1, 0.6), (0.68, 1.18)):
                gbox(a, y0 + 0.08, b, y1 - 0.08, 0.3, 0.31, w, 0.006)
                gbox(a + 0.03, y0 + 0.11, b - 0.03, y1 - 0.11, 0.31, 0.312, wl)
    gbox(0.58, -0.02, 0.7, 0.02, 0.3, 0.31, wd)                                           # astragal
    for y in (-0.05, 0.05):
        gsph(0.64, y, 0.32, 0.018, M(BRASS, 0.25, 0.85))                                   # knobs
    gcyl(0.6, -0.04, 0.008, 0.3, 0.315, M(BLACK, 0.3), 8)
    gbox(-0.3, -0.32, -0.04, 0.32, 0.28, 0.3, w, 0.006)                                   # drawer
    gbox(-0.27, -0.29, -0.07, 0.29, 0.3, 0.305, wl)
    for y in (-0.16, 0.16):
        gcyl_y(y - 0.05, y + 0.05, -0.17, 0.32, 0.012, M(BRASS, 0.25, 0.85), 8)          # cup pulls
    # moving straps and corner protectors
    for x in (0.3, 0.95):
        gbox(x - 0.04, -0.37, x + 0.04, 0.37, 0.0, 0.322, M("#3f7fd0", 0.7))
        gbox(x - 0.045, 0.3, x + 0.045, 0.37, 0.15, 0.24, M("#8a9098", 0.3, 0.7), 0.005)   # ratchet
    for x, y in ((-0.43, -0.38), (-0.43, 0.38), (1.42, -0.4), (1.42, 0.4)):
        gsph(x, y, 0.16, 0.06, M("#2a2b30", 0.8), (0.8, 0.8, 2.6))


def bathtub():
    """Roll-top bath on claw feet: rolled rim, chrome mixer and shower handset, bubbles and duck."""
    w = M(WHITE, 0.15)
    body = rounded_rect(-0.4, -0.34, 1.4, 0.34, 0.32, 8)
    inner = rounded_rect(-0.32, -0.26, 1.32, 0.26, 0.25, 8)
    for x, y in ((-0.2, -0.24), (1.2, -0.24), (-0.2, 0.24), (1.2, 0.24)):                   # claw feet
        gsph(x, y, 0.05, 0.05, M(BRASS, 0.25, 0.85), (1.0, 1.0, 1.4))
        for k in range(3):
            a = k * 2.1 + 0.4
            gsph(x + math.cos(a) * 0.04, y + math.sin(a) * 0.04, 0.015, 0.02, M(BRASS, 0.25, 0.85), (1.4, 1.0, 0.7))
        gsph(x, y, 0.01, 0.03, M(BRASS, 0.25, 0.85), (1.5, 1.5, 0.6))
    gprism(rounded_rect(-0.33, -0.27, 1.33, 0.27, 0.25, 8), 0.08, 0.14, w)               # tapered base
    gprism(body, 0.12, 0.48, w)
    ba.sweep(_loop(body, 0.48), ba.circle_prof(0, 0, 0.032, 10), w, caps=False)          # rolled rim
    gprism(inner, 0.44, 0.46, M("#9ed8ef", 0.05, 0.1))                                    # water
    for k in range(14):                                                                   # bubbles
        x = 0.5 + ((k * 37) % 70) / 100
        y = -0.2 + ((k * 53) % 40) / 100
        gsph(x, y, 0.46, 0.03 + (k % 3) * 0.012, M(WHITE, 0.5), (1, 1, 0.6))
    gsph(0.35, 0.05, 0.47, 0.04, M("#f2c84b", 0.3))                                       # rubber duck
    gsph(0.39, 0.05, 0.52, 0.025, M("#f2c84b", 0.3))
    gsph(0.425, 0.05, 0.515, 0.012, M("#f28a2a", 0.3))
    # mixer taps and handset at the tap end
    ch = M(CHROME, 0.12, 0.9)
    gcyl(-0.34, 0.0, 0.025, 0.48, 0.58, ch, 12)
    ba.tube([(-0.34, 0.0, 0.58), (-0.3, 0.0, 0.62), (-0.22, 0.0, 0.6), (-0.2, 0.0, 0.55)], 0.016, ch, 10)   # spout
    for s in (-1, 1):
        gcyl(-0.34, s * 0.1, 0.02, 0.48, 0.6, ch, 10)
        gsph(-0.34, s * 0.1, 0.62, 0.03, M(WHITE if s > 0 else WHITE, 0.2))
        for k in range(4):
            o = gbox(-0.045, -0.006, 0.045, 0.006, 0.0, 0.012, ch)
            rot_z(o, k * 45)
            move(o, (-0.34, -s * 0.1, 0.62))
        gsph(-0.34, s * 0.1, 0.64, 0.008, M("#d9473f" if s < 0 else "#3f7fd0", 0.3))
    gbox(-0.37, 0.16, -0.31, 0.22, 0.58, 0.6, ch)                                         # handset cradle
    ba.tube([(-0.34, 0.19, 0.6), (-0.3, 0.2, 0.72), (-0.15, 0.22, 0.66), (0.0, 0.26, 0.55)], 0.013, ch, 8)   # handset
    gsph(0.02, 0.27, 0.54, 0.035, ch, (1.2, 1, 0.6))
    ba.tube([(-0.34, 0.12, 0.58), (-0.42, 0.2, 0.5), (-0.38, 0.32, 0.45), (-0.36, 0.19, 0.6)], 0.008, ch, 6)   # hose
    ba.tube([(0.55, -0.37, 0.48), (0.6, -0.39, 0.38), (0.78, -0.39, 0.36), (0.95, -0.37, 0.48)], 0.02, M("#f08aa8", 0.9), 10)   # towel
    gcyl(1.2, 0.0, 0.03, 0.42, 0.46, ch, 12)                                               # plug and chain
    ba.tube([(1.2, 0.0, 0.46), (1.25, 0.1, 0.5), (1.3, 0.2, 0.51)], 0.004, ch, 5)


def sofa():
    f = M("#4f8580", 0.85)
    fd = M("#3c6a66", 0.85)
    legs([(-0.38, -0.36), (2.38, -0.36), (-0.38, 0.38), (2.38, 0.38), (1.0, 0.38)], 0.1, 0.03)
    gbox(-0.45, -0.42, 2.45, 0.44, 0.1, 0.3, f, 0.04)
    gbox(-0.45, -0.44, 2.45, -0.2, 0.1, 0.7, fd, 0.06)
    for x0, x1 in ((-0.47, -0.27), (2.27, 2.47)):
        gbox(x0, -0.32, x1, 0.44, 0.1, 0.52, fd, 0.06)
    for i in range(3):
        x0 = -0.27 + i * (2.54 / 3)
        gbox(x0 + 0.01, -0.2, x0 + 2.54 / 3 - 0.01, 0.42, 0.3, 0.42, f, 0.05)       # seat cushions
        gbox(x0 + 0.02, -0.25, x0 + 2.54 / 3 - 0.02, -0.12, 0.42, 0.66, f, 0.05)    # back cushions
    gbox(0.0, -0.12, 0.28, 0.02, 0.42, 0.62, M("#e8b030", 0.9), 0.05)               # cushions
    gbox(1.75, -0.12, 2.05, 0.02, 0.42, 0.62, M("#d9473f", 0.9), 0.05)
    gbox(0.6, -0.05, 1.4, 0.4, 0.42, 0.45, M("#e8e2d0", 0.9))                       # throw blanket
    for x in (0.7, 0.9, 1.1, 1.3):
        gbox(x, -0.05, x + 0.08, 0.4, 0.45, 0.455, M("#d9473f", 0.9))


def bookcase():
    # moved flat on its back, shelves facing up
    w = M(WOOD, 0.55)
    gbox(-0.45, -0.4, 2.45, 0.4, 0.0, 0.08, M(WOOD_D))
    for x0, x1 in ((-0.45, -0.4), (2.4, 2.45)):
        gbox(x0, -0.4, x1, 0.4, 0.08, 0.36, w)
    for y0, y1 in ((-0.4, -0.35), (0.35, 0.4)):
        gbox(-0.45, y0, 2.45, y1, 0.08, 0.36, w)
    for i in range(1, 4):
        x = -0.45 + i * 2.9 / 4
        gbox(x - 0.025, -0.35, x + 0.025, 0.35, 0.08, 0.36, w)
    for i in range(4):
        x0 = -0.4 + i * 2.9 / 4
        books(x0 + 0.02, -0.33, x0 + 2.9 / 4 - 0.06, 0.2 if i % 2 else 0.33, 0.08, True, 0.2, i)
        if i % 2:
            gsph(x0 + 0.35, 0.28, 0.14, 0.05, M("#e8e2d0", 0.3))        # an ornament
    gbox(1.9, -0.36, 2.35, -0.1, 0.36, 0.4, M("#3a2a20"), 0.01)         # framed photo on top


def corner_sofa():
    f = M("#c46a3c", 0.85)
    fd = M("#a3552e", 0.85)
    cells = [(0, 0), (1, 0), (0, 1)]
    for x, y in cells:
        gbox(x - 0.45, y - 0.45, x + 0.45, y + 0.45, 0.1, 0.3, f, 0.03)
    gbox(0.4, -0.45, 0.6, 0.45, 0.1, 0.3, f)
    gbox(-0.45, 0.4, 0.45, 0.6, 0.1, 0.3, f)
    gbox(-0.45, -0.47, 1.45, -0.22, 0.1, 0.7, fd, 0.06)                 # back along the top
    gbox(-0.47, -0.45, -0.22, 1.45, 0.1, 0.7, fd, 0.06)                 # back down the left
    gbox(1.27, -0.3, 1.47, 0.45, 0.1, 0.52, fd, 0.06)                   # arm
    gbox(-0.3, 1.27, 0.45, 1.47, 0.1, 0.52, fd, 0.06)                   # arm
    for x0, y0, x1, y1 in ((-0.2, -0.2, 0.42, 0.42), (0.46, -0.2, 1.25, 0.42), (-0.2, 0.46, 0.42, 1.25)):
        gbox(x0, y0, x1, y1, 0.3, 0.42, f, 0.05)
    gbox(-0.2, -0.24, 0.3, -0.1, 0.42, 0.64, f, 0.05)
    gbox(-0.24, -0.2, -0.1, 0.3, 0.42, 0.64, f, 0.05)
    gbox(0.7, -0.15, 0.95, -0.02, 0.42, 0.6, M("#4f8580", 0.9), 0.04)
    gbox(-0.15, 0.7, -0.02, 0.95, 0.42, 0.6, M("#e8b030", 0.9), 0.04)


def desk():
    w = M(WOOD_L, 0.45)
    top = [(-0.45, -0.42), (1.45, -0.42), (1.45, 0.3), (0.35, 0.3), (0.35, 1.45), (-0.45, 1.45)]
    gprism(top, 0.5, 0.55, w)
    legs([(-0.38, -0.36), (1.38, -0.36), (1.38, 0.24), (-0.38, 1.38), (0.28, 1.38)], 0.5, 0.03, M(BLACK))
    gbox(-0.42, 0.7, 0.3, 1.4, 0.0, 0.5, M(WHITE, 0.4), 0.01)          # drawer pedestal
    for z in (0.12, 0.28, 0.42):
        gbox(-0.1, 1.4, 0.0, 1.41, z, z + 0.03, chrome())
    # monitor, keyboard, mug, lamp, plant
    gbox(-0.3, -0.36, 0.35, -0.3, 0.6, 0.8, M(BLACK, 0.3))
    gbox(-0.27, -0.3, 0.32, -0.29, 0.62, 0.78, M("#3a6f9a", 0.2, 0, 0.6))
    gbox(-0.05, -0.32, 0.08, -0.15, 0.55, 0.6, M(BLACK))
    gbox(-0.25, -0.05, 0.3, 0.12, 0.55, 0.57, M("#d8dbe0"))
    gbox(0.4, -0.02, 0.5, 0.12, 0.55, 0.565, M("#d8dbe0"))
    gcyl(1.2, 0.05, 0.045, 0.55, 0.65, M("#d9473f", 0.4))
    gcyl(1.2, -0.25, 0.08, 0.55, 0.57, M(BLACK))
    gcyl(1.2, -0.25, 0.012, 0.57, 0.75, M(BLACK))
    gcone(1.25, -0.25, 0.07, 0.03, 0.68, 0.78, M("#e8b030"))
    gcyl(0.0, 1.2, 0.07, 0.55, 0.65, M(TERRA))
    gsph(0.0, 1.2, 0.7, 0.09, M(LEAF))
    gbox(-0.3, 0.6, 0.2, 0.9, 0.55, 0.57, M(WHITE))                     # papers


def dining_table():
    w = M(WOOD, 0.45)
    gbox(-0.45, -0.28, 3.45, 0.28, 0.5, 0.56, w, 0.01)
    legs([(-0.38, -0.22), (3.38, -0.22), (-0.38, 0.22), (3.38, 0.22)], 0.5, 0.035)
    for i in range(4):                                                   # tucked-in chairs
        x = i * 1.0 + 0.0
        for s in (-1, 1):
            gbox(x - 0.2, s * 0.18 - 0.17, x + 0.2, s * 0.18 + 0.17, 0.3, 0.34, M(WOOD_D), 0.01)
            yb = s * 0.42
            gbox(x - 0.2, yb - 0.03, x + 0.2, yb + 0.03, 0.3, 0.72, M(WOOD_D), 0.01)
            for xx in (x - 0.16, x + 0.16):
                gcyl(xx, s * 0.36, 0.02, 0.0, 0.3, M(WOOD_D))
    gbox(-0.3, -0.06, 3.3, 0.06, 0.56, 0.565, M("#e8e2d0"))             # runner
    for i in range(4):
        for s in (-1, 1):
            gcyl(i * 1.0, s * 0.16, 0.08, 0.56, 0.575, M(WHITE, 0.2))
    for x in (1.3, 1.7):
        gcyl(x, 0.0, 0.025, 0.565, 0.75, M("#f2ead0"))
        gsph(x, 0.0, 0.76, 0.012, M("#f2c84b", 0.3, 0, 2.0))


def rolled_rug():
    gcyl_x(-0.43, 3.43, 0.0, 0.3, 0.29, M("#a5523f", 0.9), 28)
    for i, x in enumerate([-0.1, 0.6, 1.5, 2.4, 3.1]):
        gcyl_x(x - 0.06, x + 0.06, 0.0, 0.3, 0.292, M(["#e8c96a", "#2f5f5a"][i % 2], 0.9), 28)
    for x in (-0.44, 3.44):                                              # spiral ends
        for k, r in enumerate((0.27, 0.2, 0.13, 0.06)):
            gcyl_x(x - 0.006 * (k + 1), x + 0.006 * (k + 1), 0.0, 0.3, r, M(["#7a3a2a", "#c97a5a"][k % 2], 0.9), 24)
    for x in (0.25, 2.75):
        gcyl_x(x - 0.02, x + 0.02, 0.0, 0.3, 0.305, M("#e8dcb0"), 24)  # twine
    for x in (-0.45, 3.45):
        for k in range(5):
            gbox(x - 0.04 if x < 0 else x, -0.2 + k * 0.1, x if x < 0 else x + 0.04, -0.18 + k * 0.1, 0.02, 0.04, M("#e8dcb0"))


def kitchen():
    unit = M("#6f8f5a", 0.5)
    top = M("#d8d2c4", 0.3)
    cells = [(0, 0), (1, 0), (2, 0), (0, 1)]
    gbox(-0.45, -0.45, 2.45, 0.45, 0.0, 0.6, unit, 0.01)
    gbox(-0.45, 0.45, 0.45, 1.45, 0.0, 0.6, unit, 0.01)
    gbox(-0.47, -0.47, 2.47, 0.47, 0.6, 0.65, top, 0.005)
    gbox(-0.47, 0.47, 0.47, 1.47, 0.6, 0.65, top, 0.005)
    for x in (0.95, 1.95):                                               # door seams & handles
        gbox(x - 0.005, 0.45, x + 0.005, 0.455, 0.05, 0.58, M("#4f6f3a"))
    for x in (0.7, 1.2, 1.7, 2.2):
        gbox(x - 0.08, 0.455, x + 0.08, 0.475, 0.5, 0.52, chrome())
    for y in (0.7, 1.2):
        gbox(0.455, y - 0.08, 0.475, y + 0.08, 0.5, 0.52, chrome())
    # sink with tap, hob, kettle, toaster, fruit bowl
    gprism(rounded_rect(-0.32, -0.3, 0.32, 0.25, 0.06), 0.62, 0.651, M(CHROME, 0.2, 0.9))
    gprism(rounded_rect(-0.27, -0.25, 0.27, 0.2, 0.05), 0.6505, 0.652, M("#7a8088", 0.3, 0.8))
    gcyl(0.0, -0.38, 0.025, 0.65, 0.8, chrome())
    gbox(-0.02, -0.38, 0.02, -0.2, 0.77, 0.8, chrome())
    gbox(1.55, -0.38, 2.38, 0.38, 0.65, 0.66, M(BLACK, 0.2))
    for x, y in ((1.75, -0.18), (2.15, -0.18), (1.75, 0.18), (2.15, 0.18)):
        gtorus(x, y, 0.665, 0.1, 0.012, M("#5a5f66", 0.3, 0.6))
    gcyl(0.95, -0.2, 0.08, 0.65, 0.82, M("#d9473f", 0.3))
    gcyl(0.95, -0.2, 0.02, 0.82, 0.8, M(BLACK))
    gbox(1.15, 0.05, 1.4, 0.25, 0.65, 0.78, chrome(), 0.02)
    gcyl(0.0, 1.1, 0.16, 0.65, 0.7, M(WHITE, 0.3))
    for x, y, c in ((-0.05, 1.05, "#e8b030"), (0.06, 1.12, "#d9473f"), (-0.02, 1.18, "#6fa04a")):
        gsph(x, y, 0.73, 0.05, M(c, 0.4))


def double_bed():
    gbox(-0.45, -0.45, 1.45, 1.45, 0.0, 0.18, M(WOOD, 0.5), 0.02)
    gbox(-0.47, -0.48, 1.47, -0.4, 0.0, 0.74, M(WOOD_D, 0.5), 0.02)    # headboard
    for x in (-0.3, 0.1, 0.5, 0.9, 1.3):
        gbox(x - 0.01, -0.4, x + 0.01, -0.39, 0.2, 0.7, M("#5a3a20"))
    gbox(-0.42, -0.38, 1.42, 1.42, 0.18, 0.36, M(WHITE, 0.8), 0.04)    # mattress
    gbox(-0.44, 0.1, 1.44, 1.44, 0.3, 0.42, M("#5f7896", 0.9), 0.05)   # duvet
    for i in range(6):
        x = -0.3 + i * 0.32
        gbox(x, 0.1, x + 0.12, 1.445, 0.415, 0.425, M("#e8e2d0", 0.9))
    gbox(-0.44, 0.06, 1.44, 0.24, 0.36, 0.45, M(WHITE, 0.8), 0.05)    # folded-back sheet
    for x0 in (-0.35, 0.55):
        gbox(x0, -0.35, x0 + 0.8, 0.02, 0.36, 0.5, M("#f6f4ee", 0.9), 0.06)   # pillows
    gbox(0.9, 0.5, 1.3, 0.9, 0.42, 0.45, M("#c9a24a", 0.6))              # a book left on the bed


def round_table():
    w = M(WOOD, 0.45)
    for (x, y), a in (((-0.1, -0.1), 45), ((1.1, -0.1), -45), ((-0.1, 1.1), 135), ((1.1, 1.1), -135)):
        seat = gbox(x - 0.19, y - 0.19, x + 0.19, y + 0.19, 0.3, 0.34, M(WOOD_D), 0.01)
        for dx, dy in ((-0.14, -0.14), (0.14, -0.14), (-0.14, 0.14), (0.14, 0.14)):
            gcyl(x + dx, y + dy, 0.02, 0.0, 0.3, M(WOOD_D))
        # chair back on the outer side
        bx, by = x - 0.17 * (1 if x < 0.5 else -1), y - 0.17 * (1 if y < 0.5 else -1)
        b = gbox(bx - 0.2, by - 0.03, bx + 0.2, by + 0.03, 0.34, 0.74, M(WOOD_D), 0.01)
        rot_z(b, a)
    gcyl(0.5, 0.5, 0.66, 0.5, 0.56, w, 40)
    gcyl(0.5, 0.5, 0.07, 0.08, 0.5, M(WOOD_D))
    gcyl(0.5, 0.5, 0.3, 0.0, 0.08, M(WOOD_D))
    gcyl(0.5, 0.5, 0.36, 0.56, 0.565, M("#e8e2d0"), 40)                 # tablecloth centre
    for k in range(4):
        a = k * math.tau / 4 + math.pi / 4
        gcyl(0.5 + math.cos(a) * 0.45, 0.5 + math.sin(a) * 0.45, 0.09, 0.56, 0.575, M(WHITE, 0.2))
    gcyl(0.5, 0.5, 0.06, 0.565, 0.7, M("#3f6f9a", 0.2))                 # vase and flowers
    for k, c in enumerate(("#d9473f", "#f2c84b", "#e87ab0", "#f6f4ee", "#d9473f")):
        a = k * math.tau / 5
        gsph(0.5 + math.cos(a) * 0.05, 0.5 + math.sin(a) * 0.05, 0.76, 0.04, M(c))


# ---------------------------------------------------------------------------
# Band on tour
# ---------------------------------------------------------------------------

def amp():
    """Valve combo amp: tolex, grille cloth, chrome control panel, handle, lead and pedal."""
    t = M("#1c1d21", 0.85)
    gprism(rounded_rect(-0.38, -0.3, 0.38, 0.26, 0.04), 0.04, 0.6, t)                    # cabinet
    for x, y in ((-0.37, -0.29), (0.37, -0.29), (-0.37, 0.25), (0.37, 0.25)):
        for z in (0.06, 0.58):
            gsph(x, y, z, 0.035, M(CHROME, 0.2, 0.85), (1, 1, 0.8))                       # corner caps
    gbox(-0.34, 0.255, 0.34, 0.27, 0.08, 0.44, M("#c8b48a", 0.9), 0.006)                  # grille cloth
    for k in range(10):                                                                   # weave
        gbox(-0.33, 0.27, 0.33, 0.272, 0.1 + k * 0.034, 0.104 + k * 0.034, M("#b09a70", 0.9))
    gbox(-0.36, 0.255, 0.36, 0.275, 0.44, 0.46, M(WHITE, 0.4))                              # piping
    gbox(-0.36, 0.255, 0.36, 0.275, 0.06, 0.08, M(WHITE, 0.4))
    gbox(-0.1, 0.27, 0.1, 0.285, 0.36, 0.41, M(CHROME, 0.2, 0.85), 0.005)                  # logo plate
    gbox(-0.08, 0.284, 0.08, 0.288, 0.375, 0.395, M("#d9473f", 0.3))
    gbox(-0.36, 0.0, 0.36, 0.26, 0.6, 0.62, M(BLACK, 0.5))                                 # top-mounted panel
    gbox(-0.34, 0.06, 0.34, 0.2, 0.62, 0.625, M(CHROME, 0.25, 0.7))
    for k in range(8):                                                                     # knobs
        x = -0.29 + k * 0.08
        gcyl(x, 0.14, 0.022, 0.62, 0.66, M(BLACK, 0.4), 14)
        gcyl(x, 0.14, 0.012, 0.66, 0.665, M(CHROME, 0.2, 0.85), 10)
    gsph(0.32, 0.1, 0.63, 0.016, M("#ff3a30", 0.2, 0, 1.6))                                # jewel lamp
    for x in (-0.33, -0.27):
        gcyl(x, 0.1, 0.012, 0.62, 0.64, M(BLACK, 0.3), 8)                                  # input jacks
    ba.tube([(-0.12, -0.1, 0.6), (-0.12, -0.12, 0.68), (0.12, -0.12, 0.68), (0.12, -0.1, 0.6)], 0.02, M(BLACK, 0.5), 10)   # handle
    gbox(-0.15, -0.14, -0.1, -0.06, 0.6, 0.62, M(CHROME, 0.2, 0.85))
    gbox(0.1, -0.14, 0.15, -0.06, 0.6, 0.62, M(CHROME, 0.2, 0.85))
    pts = []
    for k in range(25):                                                                    # coiled lead on top
        a = k * 0.55
        pts.append((math.cos(a) * 0.14, -0.08 + math.sin(a) * 0.1, 0.63 + k * 0.0015))
    ba.tube(pts, 0.009, M("#3a3d44", 0.6), 6)
    ba.tube([(-0.3, 0.1, 0.64), (-0.34, 0.3, 0.5), (-0.3, 0.4, 0.05), (-0.1, 0.42, 0.02)], 0.008, M("#3a3d44", 0.6), 6)
    gbox(-0.12, 0.3, 0.12, 0.44, 0.0, 0.05, M("#4f9a46", 0.4), 0.01)                        # pedal
    gbox(-0.08, 0.33, 0.08, 0.4, 0.05, 0.065, M(CHROME, 0.2, 0.85))
    gcyl(0.0, 0.31, 0.012, 0.05, 0.07, M("#ff3a30", 0.2, 0, 1.4), 8)


def kick_drum():
    """Bass drum on its spurs: sparkle wrap, hoops, tension rods, ported logo head, pedal."""
    wrap = M("#c0392b", 0.15, 0.35)
    ch = M(CHROME, 0.15, 0.9)
    r = 0.3
    gcyl_y(-0.2, 0.2, 0.0, r + 0.01, r, wrap, 40)                                         # shell
    for y in (-0.2, 0.2):
        gcyl_y(y - 0.03, y + 0.03, 0.0, r + 0.01, r + 0.02, M("#1c1d21", 0.4), 40)          # wooden hoop
    gcyl_y(-0.23, -0.22, 0.0, r + 0.01, r - 0.005, M("#eeeae0", 0.5), 40)                   # batter head
    gcyl_y(0.22, 0.23, 0.0, r + 0.01, r - 0.005, M("#1c1d21", 0.5), 40)                     # front head
    gcyl_y(0.23, 0.235, 0.0, r + 0.01, 0.17, M(WHITE, 0.4), 32)                             # logo disc
    gcyl_y(0.234, 0.238, 0.0, r + 0.01, 0.15, M("#f2c84b", 0.3), 32)
    gcyl_y(0.23, 0.24, 0.14, 0.15 + 0.01, 0.06, M(BLACK, 0.9), 20)                          # port hole
    for k in range(10):                                                                   # tension rods and lugs
        a = k * math.tau / 10
        x, z = math.cos(a) * (r + 0.02), r + 0.01 + math.sin(a) * (r + 0.02)
        if z < 0.03:
            continue
        gcyl_y(-0.2, 0.2, x, z, 0.007, ch, 6)
        gsph(x * 0.98, 0.0, z, 0.025, ch, (0.7, 1.6, 0.7))
    for s in (-1, 1):                                                                     # spurs
        ba.tube([(s * 0.24, 0.12, 0.16), (s * 0.34, 0.2, 0.06), (s * 0.38, 0.26, 0.0)], 0.01, ch, 6)
        gsph(s * 0.38, 0.26, 0.0, 0.015, M(BLACK, 0.6))
    gcyl(0.0, 0.0, 0.012, r * 2 + 0.01, r * 2 + 0.1, ch, 8)                                # tom mount
    gbox(-0.04, -0.03, 0.04, 0.03, r * 2 + 0.06, r * 2 + 0.1, ch, 0.005)
    # pedal at the batter side
    gbox(-0.1, -0.44, 0.1, -0.24, 0.0, 0.015, M("#3a3d44", 0.4, 0.6), 0.004)
    o = gbox(-0.05, -0.43, 0.05, -0.28, 0.015, 0.03, M("#3a3d44", 0.3, 0.7), 0.004)
    spin(o, (-0.25, 0, 0), (0, 0.28, 0.02))
    for s in (-1, 1):
        gcyl(s * 0.08, -0.26, 0.01, 0.0, 0.2, ch, 6)
    gcyl_x(-0.08, 0.08, -0.26, 0.2, 0.015, ch, 8)
    gcyl(0.0, -0.25, 0.006, 0.2, 0.36, ch, 6)                                              # beater shaft
    gsph(0.0, -0.245, 0.37, 0.03, M(WHITE, 0.6), (1, 0.7, 1))                               # felt beater
    gbox(0.18, -0.4, 0.44, -0.3, 0.0, 0.02, M(WOOD_L, 0.5))                                 # sticks
    gcyl_x(0.12, 0.44, -0.37, 0.03, 0.012, M(WOOD_L, 0.5), 8)


def guitar_case():
    case = rounded_rect(-0.45, -0.32, 1.45, 0.32, 0.2, 6)
    gprism(case, 0.0, 0.16, M(BLACK, 0.7))
    gprism(rounded_rect(-0.4, -0.27, 1.4, 0.27, 0.16, 6), 0.16, 0.165, M("#8a1a2a", 0.95))   # plush lining
    # electric guitar: double-cutaway body, neck, headstock
    body = [(-0.32, -0.02), (-0.3, -0.15), (-0.2, -0.24), (-0.05, -0.22), (0.05, -0.15), (0.18, -0.22),
            (0.24, -0.15), (0.12, -0.08), (0.12, 0.08), (0.2, 0.18), (0.08, 0.24), (-0.05, 0.2),
            (-0.2, 0.25), (-0.3, 0.16)]
    gprism(body, 0.165, 0.22, M("#d9473f", 0.15))
    gprism([(x * 0.86 - 0.02, y * 0.86) for x, y in body], 0.22, 0.222, M("#f6f4ee", 0.2))  # pickguard
    gbox(0.12, -0.03, 1.05, 0.03, 0.18, 0.215, M(WOOD_D, 0.4))
    for i in range(10):
        gbox(0.18 + i * 0.085, -0.03, 0.185 + i * 0.085, 0.03, 0.215, 0.218, chrome())
    gprism([(1.05, -0.04), (1.3, -0.07), (1.32, 0.06), (1.05, 0.04)], 0.18, 0.21, M(WOOD_D, 0.4))
    for x in (1.12, 1.2, 1.28):
        for s in (-1, 1):
            gcyl(x, s * 0.075, 0.014, 0.19, 0.22, chrome())
    for x in (-0.12, 0.0):
        gbox(x - 0.03, -0.07, x + 0.03, 0.07, 0.222, 0.235, M(BLACK, 0.3))      # pickups
    for s in (-1, 1):
        gbox(-0.45 if s < 0 else 1.42, -0.06, -0.42 if s < 0 else 1.45, 0.06, 0.05, 0.12, chrome())
    gbox(0.4, 0.32, 0.6, 0.36, 0.05, 0.12, chrome())                              # handle
    gbox(1.15, 0.12, 1.35, 0.22, 0.165, 0.18, M("#3a3530"))                     # spare strings
    gbox(0.4, 0.16, 0.48, 0.24, 0.165, 0.17, M("#e8b030"))                        # plectrum


def keyboard():
    for x in (0.1, 0.9):                                                          # X-stand
        for s in (-1, 1):
            b = gbox(x - 0.02, -0.25, x + 0.02, 0.25, 0.0, 0.03, M(BLACK, 0.4))
            o = gbox(x - 0.02, -0.02, x + 0.02, 0.02, 0.05, 0.6, M(BLACK, 0.4))
            spin(o, (s * 0.7, 0, 0))
    gbox(-0.45, -0.3, 1.45, 0.3, 0.55, 0.65, M(BLACK, 0.3), 0.02)
    gbox(-0.4, -0.05, 1.4, 0.26, 0.65, 0.67, M(WHITE, 0.3))
    for i in range(36):
        gbox(-0.4 + i * 0.05, -0.05, -0.398 + i * 0.05, 0.26, 0.67, 0.672, M("#9a9a9a"))
    for i in range(36):
        if i % 7 in (2, 6):
            continue
        x = -0.4 + i * 0.05 + 0.035
        gbox(x - 0.012, -0.05, x + 0.012, 0.1, 0.67, 0.69, M(BLACK, 0.3))
    for i in range(8):                                                            # knobs & sliders
        gcyl(-0.3 + i * 0.08, -0.18, 0.018, 0.65, 0.68, M(CHROME, 0.3, 0.8))
    gbox(0.5, -0.24, 0.9, -0.12, 0.65, 0.66, M("#5cc8d8", 0.2, 0, 1.2))          # screen
    for i in range(4):
        gbox(1.0 + i * 0.08, -0.25, 1.03 + i * 0.08, -0.1, 0.65, 0.67, M("#e5584f"))


def speaker_stack():
    """Three PA cabinets on their backs, cones up, strapped together."""
    for i in range(3):
        x = i * 1.0
        gbox(x - 0.45, -0.43, x + 0.45, 0.43, 0.0, 0.4, M(BLACK, 0.85), 0.03)
        gbox(x - 0.42, -0.4, x + 0.42, 0.4, 0.4, 0.41, M("#2a2622", 0.95))       # grille cloth
        for k in range(9):                                                      # grille mesh
            gbox(x - 0.42, -0.4 + k * 0.1, x + 0.42, -0.395 + k * 0.1, 0.41, 0.412, M("#3a3632", 0.9))
        gtorus(x, 0.06, 0.42, 0.29, 0.03, M("#3a3a3e", 0.4))                    # woofer surround
        gcone(x, 0.06, 0.27, 0.08, 0.34, 0.42, M("#1c1c1f", 0.9), 32)
        gsph(x, 0.06, 0.35, 0.085, M("#5a5a62", 0.3, 0.4), (1, 1, 0.45))        # dust cap
        gprism(rounded_rect(x - 0.2, -0.38, x + 0.2, -0.24, 0.05), 0.4, 0.43, M("#3a3a3e", 0.4))   # horn
        gbox(x - 0.15, -0.34, x + 0.15, -0.28, 0.43, 0.431, M("#1c1c1f"))
        for xx in (x - 0.41, x + 0.41):
            for yy in (-0.39, 0.39):
                gbox(xx - 0.05, yy - 0.05, xx + 0.05, yy + 0.05, 0.36, 0.43, chrome(), 0.01)   # corner protectors
        for xx in (x - 0.46, x + 0.46):
            gbox(xx - 0.01, -0.12, xx + 0.01, 0.12, 0.18, 0.26, M("#1c1d21", 0.4))   # recessed handles
        gbox(x - 0.18, 0.3, x + 0.18, 0.38, 0.43, 0.435, M(WHITE))              # stencilled label
        gbox(x - 0.14, 0.33, x + 0.14, 0.35, 0.435, 0.437, M(BLACK))
    for y in (-0.15, 0.25):                                                     # ratchet straps
        gbox(-0.47, y - 0.04, 2.47, y + 0.04, 0.43, 0.45, M("#e8b030", 0.8))
        gbox(0.9, y - 0.07, 1.1, y + 0.07, 0.44, 0.48, chrome())
    gtorus(2.1, -0.05, 0.44, 0.14, 0.022, M(BLACK, 0.5))                       # coiled XLR
    gtorus(2.1, -0.05, 0.48, 0.12, 0.022, M(BLACK, 0.5))
    gbox(0.1, 0.05, 0.4, 0.2, 0.45, 0.47, M("#e5584f", 0.6))                    # gaffer tape roll? set list
    gcyl(0.25, 0.12, 0.07, 0.45, 0.5, M("#9aa3ab", 0.6))


def double_bass():
    case = ellipse(0.35, 0.0, 0.62, 0.38, 32) + []
    outline = [(-0.45, -0.1), (-0.4, -0.3), (-0.15, -0.36), (0.1, -0.28), (0.3, -0.33), (0.6, -0.33),
               (0.85, -0.2), (2.4, -0.12), (2.45, 0.0), (2.4, 0.12), (0.85, 0.2), (0.6, 0.33), (0.3, 0.33),
               (0.1, 0.28), (-0.15, 0.36), (-0.4, 0.3), (-0.45, 0.1)]
    gprism(outline, 0.0, 0.2, M("#2f3a44", 0.6))
    gprism([(x * 0.94 + 0.02, y * 0.86) for x, y in outline], 0.2, 0.205, M("#2f5f9a", 0.95))
    body = [(-0.38, 0.0), (-0.34, -0.22), (-0.12, -0.3), (0.08, -0.22), (0.2, -0.16), (0.32, -0.22),
            (0.55, -0.26), (0.72, -0.12), (0.72, 0.12), (0.55, 0.26), (0.32, 0.22), (0.2, 0.16), (0.08, 0.22),
            (-0.12, 0.3), (-0.34, 0.22)]
    gprism(body, 0.2, 0.33, M("#9a4a1c", 0.25))
    gprism([(x * 0.97, y * 0.95) for x, y in body], 0.33, 0.34, M("#b8622a", 0.2))
    for s in (-1, 1):                                                              # f-holes
        gbox(0.12, s * 0.12 - 0.01, 0.34, s * 0.12 + 0.01, 0.34, 0.345, M(BLACK))
    gbox(-0.2, -0.08, -0.12, 0.08, 0.34, 0.36, M(BLACK, 0.4))                     # tailpiece
    gbox(0.15, -0.08, 0.2, 0.08, 0.34, 0.38, M(WOOD_L))                           # bridge
    gbox(0.55, -0.04, 2.15, 0.04, 0.26, 0.36, M(BLACK, 0.3))                      # fingerboard
    for s in (-0.024, -0.008, 0.008, 0.024):
        gbox(-0.15, s - 0.002, 2.15, s + 0.002, 0.37, 0.373, M(CHROME, 0.3, 0.8))  # strings
    gbox(2.15, -0.05, 2.32, 0.05, 0.24, 0.34, M("#9a4a1c", 0.3))                  # pegbox
    gsph(2.36, 0.0, 0.3, 0.05, M("#9a4a1c", 0.3))                                  # scroll
    for x in (2.18, 2.26):
        for s in (-1, 1):
            gcyl_y(s * 0.05, s * 0.11, x, 0.3, 0.015, brass())
    gcyl_x(-0.45, -0.38, 0.0, 0.25, 0.015, chrome())                              # endpin
    gbox(1.2, 0.2, 1.5, 0.3, 0.2, 0.21, M("#c9a24a"))                               # bow
    gbox(1.2, 0.24, 1.9, 0.25, 0.21, 0.22, M(WOOD_D))


def dj_booth():
    gprism([(-0.45, -0.42), (1.45, -0.42), (1.45, 0.42), (0.42, 0.42), (0.42, 1.45), (-0.45, 1.45)],
           0.0, 0.62, M(BLACK, 0.7))
    gprism([(-0.43, -0.4), (1.43, -0.4), (1.43, 0.4), (0.4, 0.4), (0.4, 1.43), (-0.43, 1.43)],
           0.62, 0.64, M("#2a2d33", 0.3))
    gbox(-0.45, 0.42, 1.45, 0.44, 0.1, 0.14, M("#c55fa8", 0.2, 0, 2.5))          # LED strips
    gbox(0.42, 0.42, 0.44, 1.45, 0.1, 0.14, M("#5cc8d8", 0.2, 0, 2.5))
    for x in (0.0, 1.0):                                                          # turntables
        gbox(x - 0.36, -0.34, x + 0.36, 0.34, 0.64, 0.68, M("#c8ccd2", 0.3, 0.7), 0.01)
        gcyl(x - 0.05, 0.0, 0.26, 0.68, 0.7, M(BLACK, 0.2), 40)
        for r in (0.22, 0.17, 0.12):
            gtorus(x - 0.05, 0.0, 0.7, r, 0.003, M("#2a2a2e", 0.2))
        gcyl(x - 0.05, 0.0, 0.08, 0.7, 0.705, M(["#d9473f", "#f2c84b"][int(x)], 0.5))
        gcyl(x + 0.26, -0.24, 0.03, 0.68, 0.72, chrome())
        arm = gbox(x + 0.2, -0.25, x + 0.24, 0.12, 0.71, 0.725, chrome())
    gbox(0.38, -0.3, 0.62, 0.3, 0.64, 0.7, M("#3a3d44", 0.4), 0.01)             # mixer
    for i in range(3):
        for j in range(4):
            gcyl(0.43 + i * 0.07, -0.22 + j * 0.08, 0.015, 0.7, 0.72, M(["#5cc8d8", "#f2b84b", WHITE][i]))
    gbox(-0.3, 0.6, 0.3, 1.1, 0.64, 0.66, M("#9aa3ab", 0.3, 0.6))                # laptop
    gbox(-0.28, 0.6, 0.28, 0.62, 0.66, 0.98 - 0.2, M("#9aa3ab", 0.3, 0.6))
    gbox(-0.25, 0.62, 0.25, 0.63, 0.68, 0.76, M("#c55fa8", 0.2, 0, 1.5))
    gbox(-0.2, 0.75, 0.2, 1.0, 0.66, 0.665, M("#3a3d44"))
    gcyl(0.0, 1.3, 0.12, 0.64, 0.66, M(BLACK))                                     # headphones
    gtorus(0.0, 1.3, 0.68, 0.12, 0.02, M(BLACK))


def light_truss():
    al = M("#c8ccd2", 0.3, 0.85)
    for y in (-0.3, 0.3):
        for z in (0.06, 0.46):
            gcyl_x(-0.45, 3.45, y, z, 0.025, al, 12)
    for i in range(16):                                                           # zigzag bracing
        x = -0.4 + i * 0.25
        for y in (-0.3, 0.3):
            o = gbox(x - 0.008, y - 0.008, x + 0.008, y + 0.008, 0.06, 0.46, al)
            spin(o, (0, 0.5 if i % 2 else -0.5, 0))
        o = gbox(x - 0.008, -0.3, x + 0.008, 0.3, 0.45, 0.47, al)
    for i, c in enumerate(("#e5584f", "#5cc8d8", "#f2c84b", "#c55fa8")):          # stage lights, lenses up
        x = i * 1.0
        gcyl(x, 0.0, 0.17, 0.5, 0.74, M(BLACK, 0.4))
        gcyl(x, 0.0, 0.14, 0.74, 0.75, M(c, 0.1, 0, 1.5))
        gtorus(x, 0.0, 0.75, 0.155, 0.02, M(BLACK, 0.4))
        gbox(x - 0.19, -0.02, x + 0.19, 0.02, 0.46, 0.62, M(BLACK, 0.4))      # yoke
    for x in (0.5, 2.5):
        gbox(x - 0.03, -0.32, x + 0.03, 0.32, 0.46, 0.5, M("#e8b030"))        # strap


def piano():
    """Grand piano: keyboard along the left edge, curved tail to the right."""
    g = M(GLOSS, 0.08)
    outline = [(-0.2, -0.42), (1.9, -0.42), (2.25, -0.36), (2.42, -0.2), (2.42, 0.0), (2.3, 0.18),
               (1.9, 0.3), (1.3, 0.38), (0.85, 0.48), (0.55, 0.7), (0.42, 1.0), (0.4, 1.28), (-0.2, 1.32)]
    # three turned legs with brass castors
    for x, y in ((0.0, -0.3), (0.0, 1.15), (2.15, -0.05)):
        gcone(x, y, 0.04, 0.065, 0.06, 0.34, g, 16)
        gsph(x, y, 0.04, 0.04, brass())
    # pedal lyre and pedals under the keyboard
    gbox(-0.16, 0.38, -0.1, 0.44, 0.04, 0.34, g)
    gbox(-0.16, 0.28, -0.1, 0.54, 0.04, 0.08, g)
    for y in (0.33, 0.41, 0.49):
        gbox(-0.3, y - 0.015, -0.14, y + 0.015, 0.06, 0.08, brass())
    gprism(outline, 0.34, 0.6, g)                                                  # case
    gprism([(x, y) for x, y in outline], 0.6, 0.62, M("#2a2b30", 0.1))            # rim
    gprism([(x * 0.98 + 0.01, y * 0.98 + 0.01) for x, y in outline], 0.62, 0.64, g)  # lid
    gbox(-0.2, -0.42, 2.0, -0.39, 0.64, 0.645, brass())                           # hinge line
    for x in (0.4, 1.2, 1.8):
        gbox(x - 0.04, -0.43, x + 0.04, -0.38, 0.6, 0.66, brass())
    # keybed and keys sticking out on the left
    gbox(-0.45, -0.36, -0.2, 1.26, 0.48, 0.56, g)
    gbox(-0.44, -0.33, -0.22, 1.23, 0.56, 0.575, M(WHITE, 0.3))
    for i in range(26):
        y = -0.33 + i * (1.56 / 26)
        gbox(-0.44, y, -0.22, y + 0.004, 0.575, 0.577, M("#a0a0a0"))
    for i in range(26):
        if i % 7 in (2, 6):
            continue
        y = -0.33 + i * (1.56 / 26) + 0.045
        gbox(-0.36, y - 0.012, -0.22, y + 0.012, 0.575, 0.6, M(BLACK, 0.2))
    gbox(-0.47, -0.38, -0.44, 1.28, 0.48, 0.62, g)                                # key slip
    for y in (-0.38, 1.25):
        gbox(-0.47, y, -0.2, y + 0.04, 0.48, 0.64, g)                              # cheek blocks
    # music desk propped up with sheet music, and a candle
    d = gbox(-0.15, -0.1, -0.11, 1.0, 0.64, 0.8, g)
    spin(d, (0, 0.25, 0))
    gbox(-0.1, 0.05, -0.08, 0.85, 0.66, 0.79, M("#f4efe2", 0.8))
    gcyl(1.6, 0.0, 0.05, 0.64, 0.68, brass())
    gcyl(1.6, 0.0, 0.02, 0.68, 0.79, M("#f2ead0"))
    gsph(1.6, 0.0, 0.8, 0.012, M("#f2c84b", 0.3, 0, 2.0))
    gbox(0.6, -0.2, 1.1, 0.15, 0.64, 0.65, M("#f4efe2", 0.8))                      # score left on the lid


def drum_kit():
    """Kit on a T: snare and hi-hat left, kick and toms middle, floor tom and ride right, stool below."""
    red = M("#2f4f9a", 0.25, 0.35)
    head = M("#f4efe2", 0.6)
    gbox(-0.45, -0.45, 2.45, 0.45, 0.0, 0.015, M("#7a2a2a", 0.95))                # drum rug
    gbox(0.55, 0.45, 1.45, 1.45, 0.0, 0.015, M("#7a2a2a", 0.95))
    # kick drum on its side, facing down the screen
    gcyl_y(-0.3, 0.2, 1.0, 0.3, 0.29, red, 32)
    gcyl_y(0.2, 0.21, 1.0, 0.3, 0.28, head, 32)
    gcyl_y(0.21, 0.215, 1.0, 0.3, 0.1, M(BLACK), 24)
    for y in (-0.31, 0.21):
        spin(gtorus(1.0, y, 0.3, 0.29, 0.015, chrome(), 32), (math.pi / 2, 0, 0))
    # rack toms on the kick
    for x in (0.8, 1.2):
        gcyl(x, -0.05, 0.14, 0.6, 0.72, red)
        gcyl(x, -0.05, 0.135, 0.72, 0.725, head)
    # snare and hi-hat
    gcyl(0.15, 0.1, 0.008, 0.0, 0.45, chrome())
    gcyl(0.15, 0.1, 0.17, 0.45, 0.56, M("#c8ccd2", 0.25, 0.8))
    gcyl(0.15, 0.1, 0.165, 0.56, 0.565, head)
    gcyl(-0.2, -0.15, 0.008, 0.0, 0.72, chrome())
    for z in (0.7, 0.73):
        gcone(-0.2, -0.15, 0.2, 0.02, z, z + 0.015, brass(), 32)
    # floor tom and ride cymbal
    gcyl(1.95, 0.1, 0.2, 0.1, 0.5, red)
    gcyl(1.95, 0.1, 0.195, 0.5, 0.505, head)
    for dx, dy in ((-0.15, -0.1), (0.15, -0.1), (0.0, 0.17)):
        gcyl(1.95 + dx, 0.1 + dy, 0.01, 0.0, 0.12, chrome())
    gcyl(2.2, -0.25, 0.008, 0.0, 0.76, chrome())
    gcone(2.2, -0.25, 0.25, 0.02, 0.76, 0.775, brass(), 32)
    gcyl(0.55, -0.35, 0.008, 0.0, 0.78, chrome())                                   # crash
    gcone(0.55, -0.35, 0.21, 0.02, 0.78, 0.795, brass(), 32)
    # drum stool with sticks on it
    gcyl(1.0, 1.0, 0.02, 0.0, 0.4, chrome())
    for k in range(3):
        a = k * math.tau / 3
        b = gbox(1.0 - 0.01, 1.0 - 0.2, 1.0 + 0.01, 1.0, 0.0, 0.02, chrome())
        rot_z(b, math.degrees(a))
    gcyl(1.0, 1.0, 0.17, 0.4, 0.47, M(BLACK, 0.7))
    for s in (-1, 1):
        gcyl_x(0.85, 1.15, 1.0 + s * 0.03, 0.48, 0.01, M(WOOD_L))


    # extra hardware: hoops and lugs on every drum, a kick logo, cymbal lathe rings, tripods
    blk = M("#1c1d21", 0.4)
    for x, y, r, z0, z1 in ((0.8, -0.05, 0.14, 0.6, 0.72), (1.2, -0.05, 0.14, 0.6, 0.72),
                            (0.15, 0.1, 0.17, 0.45, 0.56), (1.95, 0.1, 0.2, 0.1, 0.5)):
        for z in (z0 + 0.01, z1 - 0.005):
            gtorus(x, y, z, r + 0.004, 0.012, chrome(), 32)
        n = 6 if r < 0.18 else 8
        for k in range(n):
            a_ = k * math.tau / n
            gbox(x + math.cos(a_) * (r + 0.01) - 0.012, y + math.sin(a_) * (r + 0.01) - 0.012,
                 x + math.cos(a_) * (r + 0.01) + 0.012, y + math.sin(a_) * (r + 0.01) + 0.012,
                 z0 + 0.03, z1 - 0.03, chrome())
    gcyl_y(0.215, 0.22, 1.0, 0.3, 0.07, M("#f2c84b", 0.5), 24)                     # kick logo
    for k in range(8):
        a_ = k * math.tau / 8
        gbox(1.0 + math.cos(a_) * 0.29 - 0.012, -0.28, 1.0 + math.cos(a_) * 0.29 + 0.012, 0.18,
             0.3 + math.sin(a_) * 0.29 - 0.012, 0.3 + math.sin(a_) * 0.29 + 0.012, chrome())
    gcyl(1.0, -0.05, 0.015, 0.55, 0.62, chrome())                                     # tom mount
    for x, y, z, r in ((-0.2, -0.15, 0.735, 0.2), (2.2, -0.25, 0.775, 0.25), (0.55, -0.35, 0.795, 0.21)):
        for k in (0.35, 0.65):
            gtorus(x, y, z + 0.002, r * k, 0.004, M("#b8902c", 0.3, 0.8), 32)
        gsph(x, y, z + 0.01, 0.025, M("#b8902c", 0.3, 0.8))
    for x, y in ((-0.2, -0.15), (0.15, 0.1), (2.2, -0.25), (0.55, -0.35)):           # tripod legs
        for k in range(3):
            a_ = k * math.tau / 3 + 0.4
            o = gbox(x - 0.008, y - 0.008, x + 0.008, y + 0.008, 0.0, 0.2, chrome())
            spin(o, (math.sin(a_) * 0.6, math.cos(a_) * 0.6, 0))
            move(o, (math.cos(a_) * 0.06, -math.sin(a_) * 0.06, 0))
    gbox(-0.28, 0.0, -0.12, 0.12, 0.0, 0.03, blk)                                      # hi-hat pedal
    gbox(0.9, 0.22, 1.1, 0.4, 0.0, 0.03, blk)                                          # kick pedal

def mixing_desk():
    case = M("#c8ccd2", 0.35, 0.7)
    gbox(-0.45, -0.45, 1.45, 1.45, 0.0, 0.3, M(BLACK, 0.7), 0.02)                  # flight case
    for x0, x1 in ((-0.46, -0.42), (1.42, 1.46)):
        gbox(x0, -0.46, x1, 1.46, 0.0, 0.32, case)
    for y0, y1 in ((-0.46, -0.42), (1.42, 1.46)):
        gbox(-0.46, y0, 1.46, y1, 0.0, 0.32, case)
    top = gprism([(-0.4, -0.4), (1.4, -0.4), (1.4, 1.4), (-0.4, 1.4)], 0.3, 0.34, M("#2a2d33", 0.4))
    # channel strips: knobs in columns, faders at the front
    for c in range(14):
        x = -0.32 + c * 0.125
        for r in range(6):
            col = ["#e5584f", "#f2b84b", "#5cc8d8", "#64c08a", WHITE, "#c55fa8"][r]
            gcyl(x, -0.3 + r * 0.12, 0.022, 0.34, 0.37, M(col, 0.4))
        gbox(x - 0.006, 0.6, x + 0.006, 1.2, 0.34, 0.342, M(BLACK))
        fy = 0.75 + 0.3 * ((c * 37) % 10) / 10
        gbox(x - 0.025, fy - 0.03, x + 0.025, fy + 0.03, 0.34, 0.38, M(WHITE, 0.4), 0.005)
        for k in range(5):                                                         # meters
            gbox(x - 0.02, 0.42 + k * 0.03, x + 0.02, 0.44 + k * 0.03, 0.34, 0.345,
                 M(["#64c08a", "#64c08a", "#64c08a", "#f2b84b", "#e5584f"][k], 0.2, 0, 1.5 if k < 3 + c % 3 else 0))
    gbox(1.1, 1.25, 1.35, 1.38, 0.34, 0.36, M("#5cc8d8", 0.2, 0, 1.2))            # small screen
    gbox(-0.3, 1.25, 0.6, 1.38, 0.34, 0.35, M("#e8e2d0"))                          # tape with channel names


# ---------------------------------------------------------------------------
# Garden & leisure
# ---------------------------------------------------------------------------

def gnome():
    """Garden gnome fishing off a toadstool: curled hat, braided beard, rod and line."""
    gcyl(0.0, 0.0, 0.34, 0.0, 0.06, M("#6f8f5a", 0.8), 32)                                # turf base
    for k in range(18):                                                                   # grass tufts
        a = k * 0.35
        x, y = math.cos(a) * (0.26 + (k % 3) * 0.02), math.sin(a) * (0.26 + (k % 3) * 0.02)
        gcone(x, y, 0.02, 0.0, 0.06, 0.1, M(LEAF_D if k % 2 else LEAF, 0.7), 5)
    for k, (x, y, c) in enumerate(((0.22, 0.12, "#f2c84b"), (0.2, -0.18, WHITE), (-0.25, 0.15, "#f08aa8"))):
        gcyl(x, y, 0.006, 0.06, 0.12, M(LEAF_D, 0.7), 5)
        for j in range(5):
            gsph(x + math.cos(j * 1.26) * 0.018, y + math.sin(j * 1.26) * 0.018, 0.12, 0.012, M(c, 0.5))
        gsph(x, y, 0.123, 0.008, M("#f2a83b", 0.5))
    # little pond and toadstool seat
    gcyl(0.16, 0.2, 0.11, 0.06, 0.07, M("#5fa8c8", 0.05, 0.2), 24)
    gtorus(0.16, 0.2, 0.07, 0.11, 0.015, M("#8a8f96", 0.8), 24)
    gcyl(-0.08, -0.05, 0.05, 0.06, 0.18, M("#efe6d0", 0.7), 16)                            # toadstool
    gsph(-0.08, -0.05, 0.18, 0.12, M("#d9473f", 0.4), (1, 1, 0.45))
    for k in range(6):
        gsph(-0.08 + math.cos(k) * 0.07, -0.05 + math.sin(k) * 0.07, 0.21, 0.014, M(WHITE, 0.5))
    # gnome sitting on the toadstool
    gx, gy, gz = -0.08, -0.05, 0.23
    for s in (-1, 1):                                                                     # legs and boots
        ba.tube([(gx + s * 0.05, gy, gz + 0.02), (gx + s * 0.06, gy + 0.1, gz), (gx + s * 0.06, gy + 0.12, 0.1)], 0.03,
                M("#3f5a9a", 0.6), 10)
        gsph(gx + s * 0.06, gy + 0.15, 0.08, 0.035, M("#4a3020", 0.6), (0.9, 1.5, 0.7))
    gsph(gx, gy, gz + 0.1, 0.1, M("#3f7fd0", 0.6), (1.0, 0.9, 1.1))                         # tunic
    gtorus(gx, gy, gz + 0.06, 0.088, 0.012, M("#3a2a1a", 0.5), 20)                         # belt
    gbox(gx - 0.02, gy + 0.08, gx + 0.02, gy + 0.1, gz + 0.045, gz + 0.075, M(BRASS, 0.3, 0.8))
    gsph(gx, gy, gz + 0.24, 0.07, M("#f2c0a0", 0.6))                                        # face
    gsph(gx, gy + 0.065, gz + 0.235, 0.022, M("#e89a80", 0.5))                              # nose
    for s in (-1, 1):
        gsph(gx + s * 0.028, gy + 0.06, gz + 0.26, 0.008, M(BLACK, 0.3))
        gsph(gx + s * 0.068, gy, gz + 0.245, 0.016, M("#f2c0a0", 0.6))                       # ears
    for k in range(7):                                                                    # beard
        a = -0.9 + k * 0.3
        gsph(gx + math.sin(a) * 0.05, gy + 0.05 + math.cos(a) * 0.02, gz + 0.19 - abs(a) * 0.02 - (3 - abs(k - 3)) * 0.02,
             0.03, M(WHITE, 0.8))
    hat = [(gx + 0.0, gy, gz + 0.28), (gx, gy - 0.01, gz + 0.38), (gx - 0.02, gy - 0.05, gz + 0.46),
           (gx - 0.06, gy - 0.1, gz + 0.5), (gx - 0.1, gy - 0.12, gz + 0.48)]
    ba.sweep(hat, lambda i, t: ba.circle_prof(0, 0, 0.075 * (1 - t) + 0.006, 14), M("#d9473f", 0.5))   # curled hat
    gtorus(gx, gy, gz + 0.285, 0.07, 0.012, M("#b83a32", 0.5), 20)
    for s in (-1, 1):                                                                     # arms holding the rod
        ba.tube([(gx + s * 0.08, gy, gz + 0.16), (gx + s * 0.07, gy + 0.08, gz + 0.12), (gx + 0.02 * s, gy + 0.11, gz + 0.13)],
                0.022, M("#3f7fd0", 0.6), 8)
        gsph(gx + 0.02 * s, gy + 0.12, gz + 0.13, 0.022, M("#f2c0a0", 0.6))
    ba.tube([(gx, gy + 0.08, gz + 0.1), (gx + 0.1, gy + 0.16, gz + 0.22), (0.2, 0.16, 0.42)], 0.006, M(WOOD, 0.5), 5)   # rod
    ba.tube([(0.2, 0.16, 0.42), (0.19, 0.18, 0.25), (0.17, 0.2, 0.08)], 0.0015, M(WHITE, 0.3), 4)      # line
    gsph(0.17, 0.2, 0.08, 0.012, M("#d9473f", 0.3))                                         # float


def garden_bench():
    iron = M("#2f4a3a", 0.5, 0.4)
    slat = M("#b8834a", 0.6)
    for x in (-0.38, 1.38):
        gbox(x - 0.03, 0.25, x + 0.03, 0.4, 0.0, 0.32, iron)
        gbox(x - 0.03, -0.38, x + 0.03, -0.25, 0.0, 0.75, iron)
        gbox(x - 0.03, -0.38, x + 0.03, 0.4, 0.3, 0.34, iron)
        gbox(x - 0.03, -0.38, x + 0.03, 0.4, 0.48, 0.52, iron)                    # armrest
        gsph(x, 0.38, 0.5, 0.04, iron)
    for i in range(5):                                                            # seat slats
        y = -0.25 + i * 0.12
        gbox(-0.42, y, 1.42, y + 0.09, 0.32, 0.36, slat, 0.01)
    for i in range(4):                                                            # back slats
        z = 0.42 + i * 0.09
        gbox(-0.42, -0.4, 1.42, -0.33, z, z + 0.06, slat, 0.01)
    gbox(0.9, -0.2, 1.2, 0.15, 0.36, 0.38, M("#5f7896", 0.8))                    # a seed packet... cushion
    gcyl(0.2, 0.0, 0.08, 0.36, 0.5, M("#4f9a46", 0.4))                             # watering can
    o = gcyl(0.32, 0.0, 0.015, 0.4, 0.55, M("#4f9a46", 0.4))
    spin(o, (0, 0.7, 0))


def wheelbarrow():
    green = M("#4a8a4a", 0.4, 0.3)
    tray = ba.cone(0.44, 0.3, 0.34, (0, 0, 0), green, verts=4)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    spin(tray, (0, 0, math.pi / 4), (0, 0, 0))
    from mathutils import Matrix
    tray.data.transform(Matrix.Diagonal((1.55, 0.95, 1, 1)))
    spin(tray, (math.pi, 0, 0), (0, 0, 0))
    move(tray, (0.4, 0, 0.47))
    gbox(0.05, -0.25, 0.7, 0.2, 0.45, 0.62, M("#3f6f9a", 0.9), 0.04)            # folded tarp
    gbox(0.15, -0.2, 0.55, 0.15, 0.62, 0.64, M("#2f5a82", 0.9))
    gbox(0.5, 0.1, 0.75, 0.3, 0.55, 0.65, M("#f2c84b", 0.9), 0.03)               # gardening gloves
    o = gbox(-0.1, 0.18, 1.1, 0.22, 0.66, 0.69, M(WOOD_L))                       # rake
    gbox(1.05, 0.05, 1.12, 0.35, 0.64, 0.68, M(CHROME, 0.3, 0.7))
    gcyl_y(-0.05, 0.05, 1.22, 0.18, 0.17, M(BLACK, 0.8), 24)                       # wheel
    gcyl_y(-0.06, 0.06, 1.22, 0.18, 0.05, M("#c8ccd2", 0.3, 0.7), 16)
    for s in (-1, 1):
        o = gbox(-0.45, s * 0.25 - 0.02, 1.25, s * 0.25 + 0.02, 0.3, 0.34, M("#c8ccd2", 0.3, 0.7))
        spin(o, (0, -0.12, 0))
        gbox(-0.45, s * 0.25 - 0.03, -0.25, s * 0.25 + 0.03, 0.44, 0.48, M(BLACK, 0.6))   # grips
        gbox(0.0, s * 0.25 - 0.02, 0.04, s * 0.25 + 0.02, 0.0, 0.32, M("#c8ccd2", 0.3, 0.7))   # stand
    o = gbox(0.9, 0.05, 1.4, 0.1, 0.65, 0.68, M(WOOD_L))                         # trowel
    gbox(1.3, 0.02, 1.42, 0.13, 0.64, 0.66, M("#c8ccd2", 0.3, 0.7))


def sun_lounger():
    frame = M("#2f3a44", 0.35, 0.5)
    for y in (-0.34, 0.34):                                                     # side rails
        gbox(-0.45, y - 0.025, 2.0, y + 0.025, 0.24, 0.28, frame)
    for x in (-0.4, 1.0):
        for y in (-0.34, 0.34):
            gbox(x - 0.025, y - 0.025, x + 0.025, y + 0.025, 0.0, 0.24, frame)
    for y in (-0.34, 0.34):
        gcyl_y(y - 0.03, y + 0.03, 1.95, 0.08, 0.08, M(BLACK, 0.7), 16)        # wheels
        gbox(1.92, y - 0.02, 1.98, y + 0.02, 0.08, 0.25, frame)
    for i in range(12):                                                         # timber slats
        x = -0.42 + i * 0.165
        gbox(x, -0.32, x + 0.13, 0.32, 0.28, 0.3, M("#b8834a", 0.6))
    for i in range(7):                                                          # striped mattress
        c = M(["#3f7fd0", WHITE][i % 2], 0.9)
        gbox(-0.42 + i * 0.25, -0.3, -0.17 + i * 0.25, 0.3, 0.3, 0.37, c, 0.02)
    gbox(-0.42, -0.3, 1.33, -0.29, 0.31, 0.37, M("#2f5faa", 0.9))               # piping
    # backrest raised toward the far end
    back = gbox(1.45, -0.32, 2.45, 0.32, 0.28, 0.32, M("#b8834a", 0.6))
    spin(back, (0, 0.55, 0))
    move(back, (0, 0, 0.18))
    cush = gbox(1.48, -0.29, 2.42, 0.29, 0.33, 0.39, M("#3f7fd0", 0.9), 0.02)
    spin(cush, (0, 0.55, 0))
    move(cush, (0.02, 0, 0.18))
    pil = gbox(1.65, -0.24, 1.9, 0.24, 0.4, 0.47, M(WHITE, 0.9), 0.04)        # pillow
    spin(pil, (0, 0.55, 0))
    move(pil, (0.06, 0, 0.12))
    # beach towel, sunglasses, paperback, sun cream
    gbox(0.15, -0.3, 0.75, 0.3, 0.37, 0.385, M("#f2c84b", 0.9))
    for k in range(3):
        gbox(0.2 + k * 0.2, -0.3, 0.26 + k * 0.2, 0.3, 0.385, 0.387, M("#e5584f", 0.9))
    gbox(1.0, -0.15, 1.24, 0.08, 0.37, 0.4, M("#3a6a9a", 0.6))
    gbox(1.0, 0.081, 1.24, 0.083, 0.37, 0.4, M(WHITE))
    for s in (-1, 1):
        gcyl(0.95 + s * 0.05, 0.2, 0.035, 0.37, 0.385, M(BLACK, 0.1))
    gcyl(0.9, -0.2, 0.035, 0.37, 0.5, M("#f2a83b", 0.4))
    gcyl(0.9, -0.2, 0.02, 0.5, 0.53, M(WHITE))


def lawnmower():
    """Petrol rotary mower: domed deck, engine with pull cord, grass bag, looped handle."""
    g = M("#3f9a4a", 0.35, 0.2)
    gd = M("#2f7a3a", 0.4, 0.2)
    gprism(rounded_rect(-0.3, -0.42, 0.3, 0.08, 0.14), 0.06, 0.16, g)                     # deck
    gsph(0.0, -0.17, 0.16, 0.28, g, (1.0, 0.85, 0.25))
    for x, y in ((-0.3, -0.36), (0.3, -0.36), (-0.3, 0.02), (0.3, 0.02)):                 # wheels
        s = 1 if x > 0 else -1
        gcyl_x(x - 0.03 if s < 0 else x, x if s < 0 else x + 0.03, y, 0.08, 0.08, M(BLACK, 0.8), 24)
        gcyl_x(x - 0.033 if s < 0 else x + 0.002, x - 0.002 if s < 0 else x + 0.033, y, 0.08, 0.05, M("#d8d8d0", 0.4), 16)
        for k in range(8):
            o = gbox(-0.002, -0.006, 0.002, 0.006, -0.08, 0.08, M(BLACK, 0.8))
            spin(o, (k * math.pi / 8, 0, 0), (0, 0, 0))
            move(o, (x + s * 0.016, -y, 0.08))
    gcyl(0.0, -0.2, 0.12, 0.2, 0.34, M(BLACK, 0.4), 24)                                    # engine shroud
    gcyl(0.0, -0.2, 0.13, 0.2, 0.22, M("#3a3d44", 0.4, 0.4), 24)
    for k in range(10):                                                                   # cooling fins
        a = k * math.tau / 10
        o = gbox(0.06, -0.005, 0.12, 0.005, 0.3, 0.36, M("#3a3d44", 0.4, 0.4))
        rot_z(o, math.degrees(a))
        move(o, (0.0, 0.2, 0))
    gcyl(0.0, -0.2, 0.06, 0.36, 0.4, M("#d9473f", 0.3), 18)                                # pull-cord housing
    gcyl_x(-0.06, 0.06, -0.2, 0.42, 0.012, M(BLACK, 0.4), 8)                                # pull handle
    gcyl(0.08, -0.3, 0.025, 0.34, 0.38, M("#f2c84b", 0.3), 12)                              # fuel cap
    gbox(-0.12, -0.34, -0.04, -0.28, 0.2, 0.3, M("#3a3d44", 0.4, 0.4), 0.01)                # air filter
    gbox(-0.08, -0.42, 0.08, -0.4, 0.1, 0.13, M(WHITE, 0.3))                                # badge
    # grass bag behind
    gprism(rounded_rect(-0.24, 0.1, 0.24, 0.42, 0.05), 0.08, 0.3, M("#1c3a24", 0.9))
    for k in range(6):
        gbox(-0.24, 0.12 + k * 0.05, 0.24, 0.13 + k * 0.05, 0.3, 0.305, M("#2f4a34", 0.9))
    gsph(0.0, 0.25, 0.32, 0.18, M("#6fbf5a", 0.9), (1.2, 0.8, 0.25))                        # clippings heaped up
    # looped handle
    ch = M("#8a9098", 0.3, 0.7)
    for s in (-1, 1):
        ba.tube([(s * 0.22, 0.05, 0.16), (s * 0.22, 0.2, 0.42), (s * 0.2, 0.36, 0.64)], 0.014, ch, 8)
    ba.tube([(-0.2, 0.36, 0.64), (-0.16, 0.42, 0.7), (0.16, 0.42, 0.7), (0.2, 0.36, 0.64)], 0.016, M(BLACK, 0.6), 8)
    ba.tube([(-0.14, 0.36, 0.64), (-0.1, 0.38, 0.69), (0.1, 0.38, 0.69), (0.14, 0.36, 0.64)], 0.008, M("#d9473f", 0.4), 6)   # bail
    ba.tube([(0.15, 0.38, 0.62), (0.18, 0.2, 0.4), (0.12, -0.05, 0.3), (0.05, -0.22, 0.34)], 0.004, M(BLACK, 0.4), 4)       # cable


def picnic_table():
    timber = M("#b8834a", 0.65)
    dark = M("#8a5a36", 0.7)
    for i in range(4):                                                            # tabletop planks
        y = -0.2 + i * 0.1
        gbox(-0.45, y, 2.45, y + 0.085, 0.48, 0.52, timber, 0.01)
    for s_ in (-1, 1):                                                            # bench seats
        for i in range(2):
            y = s_ * 0.3 + (i - 0.5) * 0.08 - 0.035
            gbox(-0.45, y, 2.45, y + 0.07, 0.28, 0.31, timber, 0.01)
    for x in (-0.2, 1.0, 2.2):                                                    # A-frames
        for s_ in (-1, 1):
            o = gbox(x - 0.03, -0.03, x + 0.03, 0.03, 0.0, 0.55, dark)
            spin(o, (s_ * 0.55, 0, 0))
            move(o, (0, -s_ * 0.13, 0))
        gbox(x - 0.03, -0.42, x + 0.03, 0.42, 0.25, 0.28, dark)
    gbox(0.1, -0.15, 0.6, 0.15, 0.52, 0.53, M("#d9473f", 0.9))                    # gingham cloth
    for i in range(3):
        gbox(0.1 + i * 0.17, -0.15, 0.18 + i * 0.17, 0.15, 0.531, 0.532, M(WHITE, 0.9))
    gcyl(1.6, 0.0, 0.06, 0.52, 0.7, M("#f2c84b", 0.2))                            # citronella candle bucket
    gbox(1.85, -0.12, 2.25, 0.12, 0.52, 0.66, M("#8a6a3c", 0.8), 0.03)            # picnic hamper
    gbox(1.85, -0.12, 2.25, 0.12, 0.66, 0.68, M("#6a4a28", 0.8), 0.02)


def rattan_set():
    """Rattan corner set: woven frame on an L, cream cushions, scatter cushions."""
    weave = M("#6a4a30", 0.85)
    weave_l = M("#8a6440", 0.85)
    pts = [(-0.45, -0.45), (1.45, -0.45), (1.45, 0.45), (0.45, 0.45), (0.45, 1.45), (-0.45, 1.45)]
    gprism(pts, 0.04, 0.3, weave)
    for k in range(5):                                                            # weave bands
        z = 0.07 + k * 0.05
        gprism([(x + (0.004 if x > 0 else -0.004), y + (0.004 if y > 0 else -0.004)) for x, y in pts],
               z, z + 0.015, weave_l)
    for x, y in ((-0.4, -0.4), (1.4, -0.4), (1.4, 0.4), (-0.4, 1.4), (0.4, 1.4)):
        gbox(x - 0.04, y - 0.04, x + 0.04, y + 0.04, 0.0, 0.05, M(BLACK, 0.6))      # feet
    gbox(-0.45, -0.45, 1.45, -0.27, 0.3, 0.62, weave, 0.02)                        # back along top
    gbox(-0.45, -0.45, -0.27, 1.45, 0.3, 0.62, weave, 0.02)                        # back along left
    gbox(1.3, -0.27, 1.45, 0.45, 0.3, 0.48, weave, 0.02)                          # arms
    gbox(-0.27, 1.3, 0.45, 1.45, 0.3, 0.48, weave, 0.02)
    cream = M("#ece4d2", 0.9)
    for x0, y0, x1, y1 in ((-0.25, -0.25, 0.42, 0.42), (0.46, -0.25, 1.28, 0.42), (-0.25, 0.46, 0.42, 1.28)):
        gbox(x0, y0, x1, y1, 0.3, 0.4, cream, 0.04)                               # seat cushions
    for x0, y0, x1, y1 in ((0.0, -0.4, 0.6, -0.25), (0.7, -0.4, 1.3, -0.25), (-0.4, 0.0, -0.25, 0.6), (-0.4, 0.7, -0.25, 1.3)):
        gbox(x0, y0, x1, y1, 0.38, 0.66, cream, 0.04)                              # back cushions
    gbox(-0.22, -0.22, 0.08, 0.08, 0.4, 0.58, M("#3f8a8a", 0.9), 0.05)            # scatter cushions
    gbox(0.9, -0.22, 1.15, 0.03, 0.4, 0.56, M("#f2c84b", 0.9), 0.05)
    gbox(-0.2, 0.9, 0.05, 1.15, 0.4, 0.56, M("#3f8a8a", 0.9), 0.05)


def play_tunnel():
    """Kids' pop-up play tunnel: one continuous ribbed fabric tube snaking along the S."""
    r, z = 0.29, 0.3
    path = [(x, y, z) for x, y in ba.smooth_path([(2.42, 0.0), (1.7, 0.0), (1.3, 0.03), (1.06, 0.25),
                                                 (0.94, 0.75), (0.7, 0.97), (0.3, 1.0), (-0.42, 1.0)], 96)]
    cols = ["#d9473f", "#f2c84b", "#3f7fd0", "#4f9a46"]
    seg = 12
    for k in range(0, len(path) - 1, seg):                                         # fabric panels
        part = path[k:k + seg + 1]
        bulge = lambda i, t: [(math.cos(a) * r * (1 + 0.04 * math.sin(t * math.pi)),
                               math.sin(a) * r * (1 + 0.04 * math.sin(t * math.pi)) * 0.95)
                              for a in [j * math.tau / 28 for j in range(28)]]
        ba.sweep(part, bulge, M(cols[(k // seg) % 4], 0.75), caps=False)
        ba.sweep(path[max(0, k - 1):k + 2], [(math.cos(a) * (r + 0.018), math.sin(a) * (r + 0.018) * 0.95)
                                             for a in [j * math.tau / 28 for j in range(28)]], M(WHITE, 0.5))   # spring hoop
    for end in (0, -1):                                                            # openings
        x, y, _ = path[end]
        gcyl_x(x - 0.02, x + 0.02, y, z, r + 0.03, M(WHITE, 0.4), 28)
        gcyl_x(x - 0.025, x + 0.025, y, z, r - 0.03, M("#1c1d21", 0.9), 28)
    for x, y in ((2.2, -0.3), (2.2, 0.3), (-0.2, 0.7), (-0.2, 1.3), (1.0, 0.0)):     # ground stakes and loops
        gcyl(x, y, 0.01, 0.0, 0.05, M("#8a9098", 0.3, 0.6), 6)
        gtorus(x, y, 0.05, 0.02, 0.005, M("#8a9098", 0.3, 0.6), 8)
    for x, y in ((0.2, 0.68), (1.6, 0.32)):                                         # mesh windows
        gsph(x, y, z + 0.02, 0.1, M("#222428", 0.6), (1.6, 0.25, 1.0))
    gsph(-0.12, 1.0, 0.1, 0.09, M("#e5584f", 0.4))                                  # ball inside the mouth
    gsph(-0.3, 1.1, 0.07, 0.07, M("#3f7fd0", 0.4))
    gbox(1.72, 0.29, 2.08, 0.31, 0.12, 0.3, M(WHITE), 0.005)                       # swing tag


def canoe():
    hull(1.5, 0.0, 3.85, 0.72, 0.34, 0.4, M("#e07a2a", 0.3), M("#c4602a", 0.6))
    for x in (0.4, 2.6):                                                          # seats
        gbox(x - 0.1, -0.3, x + 0.1, 0.3, 0.3, 0.33, M(WOOD_L))
    gbox(1.45, -0.34, 1.55, 0.34, 0.37, 0.4, M(WOOD_L))                           # yoke
    gbox(-0.3, -0.03, 3.3, 0.03, 0.4, 0.41, M("#b8521a"))                         # gunwale stripe? keel line
    o = gbox(0.4, -0.03, 2.4, 0.03, 0.42, 0.44, M(WOOD_L))                        # paddle
    spin(o, (0, 0, 0.12))
    gprism(rounded_rect(2.3, -0.12, 2.75, 0.12, 0.1), 0.42, 0.44, M(WOOD_L))
    gbox(0.7, -0.2, 1.0, 0.2, 0.2, 0.32, M("#e5584f", 0.6), 0.04)                 # life jacket


def ladder():
    al = M("#c8ccd2", 0.3, 0.8)
    for y in (-0.3, 0.3):
        gbox(-0.45, y - 0.04, 3.45, y + 0.04, 0.0, 0.1, al)
    for i in range(13):
        x = -0.3 + i * 0.3
        gcyl_y(-0.28, 0.28, x, 0.05, 0.025, al, 12)
    for x in (-0.45, 3.4):
        for y in (-0.3, 0.3):
            gbox(x, y - 0.045, x + 0.05, y + 0.045, 0.0, 0.11, M(BLACK, 0.6))      # rubber feet
    gcyl(1.3, 0.0, 0.14, 0.1, 0.36, M(WHITE, 0.4))                                # paint tin
    gcyl(1.3, 0.0, 0.135, 0.36, 0.365, M("#3f7fd0", 0.3))
    gcyl(1.3, 0.0, 0.142, 0.18, 0.26, M("#3f7fd0", 0.5))
    gbox(1.6, -0.05, 2.0, 0.0, 0.1, 0.13, M(WOOD_L))                              # brush
    gbox(1.55, -0.07, 1.65, 0.02, 0.1, 0.14, M("#3f7fd0"))
    gbox(2.4, -0.25, 3.0, 0.25, 0.1, 0.12, M("#e8e2d0", 0.95))                    # dust sheet


def trampoline():
    for k in range(4):                                                            # W legs
        a = k * math.tau / 4 + math.pi / 4
        x, y = 0.5 + math.cos(a) * 0.8, 0.5 + math.sin(a) * 0.8
        gcyl(x, y, 0.025, 0.0, 0.42, M("#c8ccd2", 0.3, 0.7))
    gtorus(0.5, 0.5, 0.42, 0.85, 0.03, M("#c8ccd2", 0.3, 0.7), 48)
    for k in range(32):                                                           # springs
        a = k * math.tau / 32
        o = gbox(1.16, 0.488, 1.34, 0.512, 0.42, 0.43, M("#9aa3ab", 0.3, 0.8))
        spin(o, (0, 0, -a), (0.5, -0.5, 0.425))
    gcyl(0.5, 0.5, 0.66, 0.41, 0.425, M(BLACK, 0.9), 48)                           # mat
    for k in range(16):                                                           # padding segments
        a0 = k * math.tau / 16
        pts = ellipse(0.5, 0.5, 0.88, 0.88, 5, a0, a0 + math.tau / 16) + list(reversed(
            ellipse(0.5, 0.5, 0.64, 0.64, 5, a0, a0 + math.tau / 16)))
        gprism(pts, 0.43, 0.47, M(["#3f7fd0", "#2f5faa"][k % 2], 0.6))
    gcyl(0.5, 0.5, 0.12, 0.425, 0.427, M("#3a3a3e", 0.9))
    for k in range(4):                                                            # net poles, short
        a = k * math.tau / 4
        gcyl(0.5 + math.cos(a) * 0.9, 0.5 + math.sin(a) * 0.9, 0.025, 0.4, 0.75, M("#3a3a3e", 0.4))
        gsph(0.5 + math.cos(a) * 0.9, 0.5 + math.sin(a) * 0.9, 0.76, 0.035, M("#3f7fd0"))


def hot_tub():
    gprism(rounded_rect(-0.45, -0.45, 1.45, 1.45, 0.22), 0.0, 0.55, M("#6a4a30", 0.6))
    for k in range(18):                                                           # cladding
        x = -0.45 + k * 0.105
        gbox(x, 1.45, x + 0.01, 1.46, 0.02, 0.53, M("#4a3020"))
        gbox(1.45, -0.45 + k * 0.105, 1.46, -0.44 + k * 0.105, 0.02, 0.53, M("#4a3020"))
    gprism(rounded_rect(-0.43, -0.43, 1.43, 1.43, 0.2), 0.55, 0.58, M("#e8e6e0", 0.3))   # rim
    gprism(rounded_rect(-0.3, -0.3, 1.3, 1.3, 0.16), 0.58, 0.585, M("#5fc4d8", 0.05))    # water
    for k in range(4):                                                            # moulded seats
        a = k * math.tau / 4
        gprism(rounded_rect(0.5 + math.cos(a) * 0.55 - 0.15, 0.5 + math.sin(a) * 0.55 - 0.15,
                            0.5 + math.cos(a) * 0.55 + 0.15, 0.5 + math.sin(a) * 0.55 + 0.15, 0.06),
               0.5, 0.582, M("#8ad8e8", 0.1))
    for k in range(14):                                                           # bubbles
        a = k * 2.4
        r = 0.08 + 0.03 * k
        gsph(0.5 + math.cos(a) * r * 0.9, 0.5 + math.sin(a) * r * 0.9, 0.59, 0.018, M(WHITE, 0.2))
    gbox(1.15, -0.4, 1.4, -0.2, 0.58, 0.6, M("#2a2d33", 0.3))                      # control pad
    for k in range(3):
        gsph(1.2 + k * 0.08, -0.3, 0.6, 0.012, M("#5cc8d8", 0.2, 0, 2.0))
    gsph(0.9, 0.2, 0.6, 0.05, M("#f2c84b", 0.4))                                   # duck


def slide():
    """Playground slide: ladder tower on the right, one smooth chute curving down to the left."""
    red = M("#d9473f", 0.35)
    blue = M("#3f7fd0", 0.4)
    tx, ty = 2.0, 0.0
    for dx, dy in ((-0.35, -0.35), (0.35, -0.35), (-0.35, 0.35), (0.35, 0.35)):
        gcyl(tx + dx, ty + dy, 0.04, 0.0, 0.8, blue, 16)
        gsph(tx + dx, ty + dy, 0.8, 0.045, M("#f2c84b", 0.4))
    gbox(tx - 0.4, ty - 0.4, tx + 0.4, ty + 0.4, 0.6, 0.65, M("#f2c84b", 0.5), 0.01)    # platform
    for k in range(6):
        gbox(tx - 0.38 + k * 0.13, ty - 0.38, tx - 0.33 + k * 0.13, ty + 0.38, 0.65, 0.652, M("#d8a838", 0.5))
    for k in range(4):                                                            # ladder rungs on the far side
        gcyl_y(ty - 0.3, ty + 0.3, tx + 0.4, 0.12 + k * 0.14, 0.018, M(WOOD_L), 10)
    for y in (-0.4, 0.4):                                                         # rails
        gcyl_x(tx - 0.35, tx + 0.35, y, 0.78, 0.02, blue, 10)
        for k in range(5):
            gcyl(tx - 0.24 + k * 0.12, y, 0.008, 0.65, 0.78, M(WHITE, 0.4), 6)
    # chute: (2,0) -> (1,0) -> (1,1) -> (0,1), descending
    ctrl = [(1.6, 0.0, 0.6), (1.2, 0.0, 0.52), (0.98, 0.25, 0.42), (0.98, 0.75, 0.3), (0.6, 1.0, 0.19),
            (0.0, 1.0, 0.1), (-0.38, 1.0, 0.09)]
    path = ba.smooth_path(ctrl, 80)
    ba.sweep(path, ba.trough_prof(0.18, 0.11, 0.025, 12), red)
    bed = [p for p in ba.trough_prof(0.18, 0.11, 0.0, 12)[:13] if p[1] < 0.05]
    ba.sweep(path, [(u * 0.98, v + 0.003) for u, v in bed] + [(u * 0.96, v + 0.008) for u, v in reversed(bed)],
             M("#e8665e", 0.15))                                                  # polished bed
    for s in (-1, 1):
        ba.sweep(path, ba.circle_prof(s * 0.193, 0.11, 0.02, 10), M("#f2c84b", 0.4))       # rolled lips
    flat = [p[:2] for p in path]
    for i in (18, 40, 60):
        x, y, z = path[i]
        gcyl(x, y, 0.03, 0.0, z - 0.02, blue, 12)
        gcyl(x, y, 0.06, 0.0, 0.02, M("#8a9098", 0.4, 0.4), 14)


def dressing_table():
    w = M("#e8dcc8", 0.4)
    gbox(-0.45, -0.4, 2.45, 0.3, 0.5, 0.56, w, 0.01)                              # top
    for x0, x1 in ((-0.45, 0.35), (1.65, 2.45)):                                  # drawer pedestals
        gbox(x0, -0.4, x1, 0.3, 0.0, 0.5, w, 0.01)
        for z in (0.12, 0.27, 0.42):
            gbox(x0 + 0.05, 0.3, x1 - 0.05, 0.31, z - 0.06, z + 0.06, M("#dccfb8", 0.4))
            gsph((x0 + x1) / 2, 0.32, z, 0.02, brass())
    frame = gbox(0.5, -0.44, 1.5, -0.38, 0.56, 0.8, M(BRASS, 0.3, 0.8))           # mirror
    gbox(0.56, -0.45, 1.44, -0.385, 0.6, 0.79, M("#c8d8e4", 0.05, 0.8))
    for x, c in ((0.1, "#e87ab0"), (0.25, "#c55fa8"), (1.9, "#5cc8d8")):           # perfume bottles
        gcyl(x, -0.15, 0.04, 0.56, 0.68, M(c, 0.1))
        gsph(x, -0.15, 0.7, 0.025, M(BRASS, 0.3, 0.8))
    gbox(1.95, -0.05, 2.3, 0.2, 0.56, 0.66, M("#8a1a2a", 0.6), 0.01)               # jewellery box
    gbox(0.6, -0.1, 1.0, 0.15, 0.56, 0.57, M(WHITE))                               # hand mirror & comb
    gcyl(1.0, 1.0, 0.25, 0.0, 0.06, M(WOOD_D))                                     # stool
    for k in range(4):
        a = k * math.tau / 4 + math.pi / 4
        gcyl(1.0 + math.cos(a) * 0.18, 1.0 + math.sin(a) * 0.18, 0.025, 0.0, 0.4, M(BRASS, 0.3, 0.8))
    gcyl(1.0, 1.0, 0.27, 0.38, 0.48, M("#e87ab0", 0.9))
    gtorus(1.0, 1.0, 0.43, 0.27, 0.03, M("#c55fa8", 0.9))


def bbq():
    steel = M("#3a3d44", 0.35, 0.6)
    for x in (0.0, 2.0):                                                          # side shelves
        gbox(x - 0.42, -0.38, x + 0.42, 0.38, 0.5, 0.54, M("#b8834a", 0.6))
        gbox(x - 0.4, -0.36, x + 0.4, 0.36, 0.0, 0.48, steel)
        gbox(x - 0.38, 0.36, x + 0.38, 0.37, 0.05, 0.45, M("#2a2d33"))
    gbox(0.55, -0.4, 1.45, 0.38, 0.0, 0.5, steel)                                  # cart
    gprism(rounded_rect(0.52, -0.4, 1.48, 0.38, 0.1), 0.5, 0.62, M(BLACK, 0.4))   # firebox
    lid = gcyl_x(0.52, 1.48, 0.0, 0.62, 0.38, M(BLACK, 0.3), 24)                  # domed lid
    gbox(0.52, -0.4, 1.48, 0.4, 0.42, 0.62, M(BLACK, 0.3))
    gbox(0.8, 0.38, 1.2, 0.45, 0.78, 0.8, chrome())                               # handle
    gcyl_y(0.37, 0.4, 1.0, 0.75, 0.04, M(WHITE, 0.3))                              # thermometer
    for x in (0.7, 0.9, 1.1, 1.3):                                                 # control knobs
        gcyl_y(0.38, 0.42, x, 0.45, 0.03, chrome())
    # sausages and burger buns on the shelves, tongs and sauce
    for k in range(4):
        gcyl_x(-0.25, 0.1, -0.2 + k * 0.08, 0.57, 0.03, M("#a0522d", 0.5), 10)
    for k in range(2):
        gsph(1.8 + k * 0.25, -0.1, 0.58, 0.08, M("#d8a058", 0.6), (1, 1, 0.55))
    gcyl(2.25, 0.2, 0.04, 0.54, 0.72, M("#c0392b", 0.3))
    gbox(-0.3, 0.15, 0.3, 0.2, 0.54, 0.56, chrome())
    gcyl(1.0, 1.0, 0.2, 0.0, 0.5, M("#c0392b", 0.35, 0.3))                         # gas bottle
    gsph(1.0, 1.0, 0.5, 0.2, M("#c0392b", 0.35, 0.3), (1, 1, 0.5))
    gcyl(1.0, 1.0, 0.05, 0.55, 0.65, chrome())
    gbox(0.7, 1.25, 1.3, 1.4, 0.0, 0.3, M("#3f7fd0", 0.4), 0.02)                   # cool box
    gbox(0.68, 1.23, 1.32, 1.42, 0.3, 0.34, M(WHITE, 0.4), 0.02)


def stage_monitors():
    """T-shaped stage riser: deck and thrust, wedge monitors, mic stand, set list, cable runs."""
    skirt, deck = M("#1c1d21", 0.9), M("#2a2b30", 0.7)
    shape = [(-0.45, -0.45), (2.45, -0.45), (2.45, 0.45), (1.45, 0.45), (1.45, 1.45), (0.55, 1.45), (0.55, 0.45),
             (-0.45, 0.45)]
    gprism(shape, 0.0, 0.2, skirt)
    for k in range(29):                                                                   # skirting pleats
        x = -0.45 + k * 0.1
        if not 0.5 < x < 1.45:
            gbox(x, 0.45, x + 0.02, 0.455, 0.0, 0.2, M("#26272b", 0.9))
    gprism([(x * 0.995 + 0.0025, y * 0.995) for x, y in shape], 0.2, 0.22, deck)
    for x in (0.5, 1.5):                                                                  # deck panel seams
        gbox(x - 0.005, -0.44, x + 0.005, 0.44, 0.22, 0.223, M(BLACK, 0.6))
    gbox(0.56, 0.495, 1.44, 0.505, 0.22, 0.223, M(BLACK, 0.6))
    for x0, y0, x1, y1 in ((-0.45, 0.43, 0.55, 0.45), (1.45, 0.43, 2.45, 0.45), (0.55, 1.43, 1.45, 1.45),
                           (0.55, 0.45, 0.57, 1.45), (1.43, 0.45, 1.45, 1.45)):
        gbox(x0, y0, x1, y1, 0.218, 0.226, M(WHITE, 0.4))                                 # white edge tape
    for x in (-0.2, 0.25, 1.75, 2.2):                                                     # LED uplights on the edge
        gbox(x - 0.04, 0.45, x + 0.04, 0.47, 0.1, 0.16, M("#7a4aa8", 0.2, 0, 1.5))
    def wedge(x, y, rot):
        pts = [(0.0, 0.0), (0.26, 0.0), (0.26, 0.08), (0.06, 0.22)]
        body = gbox(-0.18, -0.13, 0.18, 0.13, 0.0, 0.1, M("#1c1d21", 0.6), 0.015)
        face = gbox(-0.17, -0.02, 0.17, 0.12, 0.0, 0.005, M("#3a3d44", 0.8))
        for k, ob in enumerate((body, face)):
            if k == 1:
                move(ob, (0, 0, 0.1))
            spin(ob, (0.55, 0, 0), (0, 0.13, 0.0))
            spin(ob, (0, 0, math.radians(rot)), (0, 0, 0))
            move(ob, (x, -y, 0.22))
        for dx in (-0.08, 0.08):
            c = gcyl(0.0, 0.0, 0.05, 0.0, 0.006, M("#26272b", 0.5), 20)
            spin(c, (0.55, 0, 0), (0, 0, 0))
            move(c, (dx, -0.06, 0.12))
            spin(c, (0, 0, math.radians(rot)), (0, 0, 0))
            move(c, (x, -y, 0.22))
    wedge(0.0, 0.1, 0)
    wedge(2.0, 0.1, 0)
    wedge(1.0, 1.05, 0)
    ch = M(CHROME, 0.2, 0.85)
    gcyl(1.0, 1.25, 0.09, 0.22, 0.235, M(BLACK, 0.4), 20)                                  # mic stand base
    gcyl(1.0, 1.25, 0.008, 0.235, 0.62, M(BLACK, 0.4), 8)
    ba.tube([(1.0, 1.25, 0.6), (1.0, 1.05, 0.66), (1.0, 0.9, 0.68)], 0.006, M(BLACK, 0.4), 6)   # boom
    gsph(1.0, 0.86, 0.68, 0.025, ch, (1, 1.6, 1))                                           # mic
    gbox(0.15, -0.3, 0.45, -0.1, 0.223, 0.225, M(WHITE, 0.9))                               # set list
    for k in range(5):
        gbox(0.18, -0.28 + k * 0.035, 0.38, -0.27 + k * 0.035, 0.225, 0.227, M(BLACK, 0.6))
    for x, y in ((0.1, -0.3), (0.5, -0.1)):                                                # gaffer tape
        gbox(x - 0.04, y - 0.01, x + 0.04, y + 0.01, 0.225, 0.229, M("#8a9098", 0.6))
    ba.tube([(0.1, 0.1, 0.23), (0.5, -0.2, 0.225), (1.0, -0.25, 0.225), (1.2, 0.2, 0.225), (1.05, 0.9, 0.225),
             (1.0, 1.2, 0.24)], 0.009, M(BLACK, 0.5), 6)                                   # cable run
    ba.tube([(2.0, 0.1, 0.23), (1.7, -0.25, 0.225), (1.3, -0.3, 0.225)], 0.009, M(BLACK, 0.5), 6)
    gbox(1.6, -0.4, 2.4, -0.15, 0.22, 0.27, M("#3a3d44", 0.5, 0.4), 0.01)                   # pedalboard
    for k in range(5):
        gbox(1.66 + k * 0.15, -0.36, 1.78 + k * 0.15, -0.2, 0.27, 0.3, M(("#d9473f", "#f2c84b", "#3f7fd0", "#4f9a46", "#f28a2a")[k], 0.35), 0.006)
        gcyl(1.72 + k * 0.15, -0.31, 0.012, 0.3, 0.31, M(CHROME, 0.2, 0.85), 8)


def _pallet():
    for y in (-0.38, 0.0, 0.38):
        gbox(-0.44, y - 0.06, 0.44, y + 0.06, 0.0, 0.06, M(WOOD_L, 0.8))
    for x in (-0.38, -0.13, 0.13, 0.38):
        gbox(x - 0.05, -0.44, x + 0.05, 0.44, 0.06, 0.1, M("#d8b07a", 0.8))


def _carton(x0, y0, x1, y1, z0, z1, label="#e8e2d0"):
    gbox(x0, y0, x1, y1, z0, z1, M("#bf9563", 0.85), 0.01)
    gbox((x0 + x1) / 2 - 0.03, y0 - 0.002, (x0 + x1) / 2 + 0.03, y1 + 0.002, z1 - 0.002, z1 + 0.004, M("#d8c49a", 0.4))
    gbox(x0 + 0.04, y1, x0 + 0.16, y1 + 0.004, z0 + 0.04, z0 + 0.12, M(label))
    gbox(x0 + 0.04, y1 + 0.003, x0 + 0.1, y1 + 0.006, z0 + 0.1, z0 + 0.105, M("#e5584f"))


def boxes_a():
    _pallet()
    _carton(-0.42, -0.42, 0.0, 0.0, 0.1, 0.42)
    _carton(0.02, -0.42, 0.42, 0.0, 0.1, 0.4)
    _carton(-0.42, 0.02, 0.42, 0.42, 0.1, 0.45)
    _carton(-0.3, -0.3, 0.2, 0.2, 0.45, 0.76, "#f2c84b")


def boxes_b():
    _pallet()
    _carton(-0.42, -0.42, 0.42, 0.42, 0.1, 0.5)
    _carton(-0.35, -0.35, 0.05, 0.1, 0.5, 0.78, "#64c08a")
    gbox(-0.43, -0.43, 0.43, 0.43, 0.3, 0.32, M("#e8e2d0", 0.2))              # shrink-wrap band


def boxes_c():
    _pallet()
    for i, (x0, y0) in enumerate(((-0.42, -0.42), (0.02, -0.42), (-0.42, 0.02), (0.02, 0.02))):
        _carton(x0, y0, x0 + 0.4, y0 + 0.4, 0.1, 0.4 + 0.06 * (i % 2), ["#e8e2d0", "#5cc8d8"][i % 2])
    gcyl(0.2, 0.2, 0.12, 0.46, 0.76, M("#3f7fd0", 0.4))                        # a drum of something
    gcyl(0.2, 0.2, 0.125, 0.74, 0.76, M("#c8ccd2", 0.3, 0.7))


OBJECTS = [armchair, washer, fridge, wardrobe, bathtub, sofa, bookcase, corner_sofa, desk, dining_table,
           rolled_rug, kitchen, double_bed, round_table,
           amp, kick_drum, guitar_case, keyboard, speaker_stack, double_bass, dj_booth, light_truss, piano,
           drum_kit, mixing_desk,
           gnome, lawnmower, garden_bench, wheelbarrow, picnic_table, sun_lounger, rattan_set, canoe, ladder,
           trampoline, hot_tub, play_tunnel, slide, dressing_table, bbq, stage_monitors,
           boxes_a, boxes_b, boxes_c]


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
