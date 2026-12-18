"""Procedural low-poly asset library for Number One Lorry Driver.

Run with Blender's Python module (pip install bpy) or Blender itself:
    python tools/blender/build_assets.py            # bpy module
    blender -b -P tools/blender/build_assets.py      # full Blender

Writes assets/models/*.glb. Every asset is built from primitives so the
library is reproducible and small. Units: one grid cell = 1.0 m, +Y up in
Godot (Blender Z up, converted by the glTF exporter).
Colour names map to the shared palette; Godot may override "Panel" slots to
tint cargo by type.
"""
import math
import os
import sys

import bpy
import bmesh
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "models")

PALETTE = {
    "wood": (0.62, 0.43, 0.25),
    "wood_dark": (0.40, 0.26, 0.15),
    "panel": (0.85, 0.80, 0.70),
    "steel": (0.55, 0.58, 0.62),
    "steel_dark": (0.22, 0.24, 0.27),
    "rubber": (0.08, 0.08, 0.09),
    "floor": (0.50, 0.47, 0.42),
    "floor_dark": (0.36, 0.34, 0.31),
    "cab_red": (0.72, 0.13, 0.11),
    "cab_cream": (0.93, 0.89, 0.78),
    "glass": (0.30, 0.45, 0.55),
    "chrome": (0.80, 0.82, 0.85),
    "hivis": (0.95, 0.78, 0.10),
    "hivis_orange": (0.98, 0.45, 0.08),
    "skin": (0.93, 0.74, 0.60),
    "skin2": (0.72, 0.52, 0.38),
    "navy": (0.12, 0.17, 0.30),
    "grey_suit": (0.38, 0.40, 0.44),
    "white": (0.95, 0.95, 0.93),
    "black": (0.05, 0.05, 0.06),
    "brass": (0.80, 0.62, 0.25),
    "seal_red": (0.78, 0.15, 0.17),
    "crystal": (0.55, 0.95, 0.90),
    "kraft": (0.74, 0.58, 0.38),
    "twine": (0.92, 0.85, 0.65),
    "green": (0.25, 0.55, 0.35),
    "yellow_paint": (0.95, 0.80, 0.20),
    "concrete": (0.48, 0.48, 0.47),
    "asphalt": (0.20, 0.21, 0.22),
    "cone": (0.95, 0.38, 0.10),
    "brown_hair": (0.30, 0.20, 0.12),
    "grey_hair": (0.70, 0.70, 0.70),
    "led": (0.20, 0.90, 1.00),
}

_materials = {}


def mat(name, rough=0.7, metal=0.0, emit=0.0, alpha=1.0):
    key = (name, rough, metal, emit, alpha)
    if key in _materials:
        return _materials[key]
    m = bpy.data.materials.new(name if name not in bpy.data.materials else name + "_v")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    # palette values are sRGB; shader inputs are linear
    col = tuple(c ** 2.2 for c in PALETTE[name])
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit > 0:
        bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    _materials[key] = m
    return m


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _materials.clear()


def assign(obj, material):
    obj.data.materials.clear()
    obj.data.materials.append(material)
    return obj


def box(size, loc, material, bevel=0.0, name="box"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 1
        mod.limit_method = "ANGLE"
        bpy.ops.object.modifier_apply(modifier="bevel")
    return assign(o, material)


def cyl(radius, depth, loc, material, verts=12, rot=(0, 0, 0), name="cyl"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return assign(o, material)


def sphere(radius, loc, material, segs=12, rings=8, scale=(1, 1, 1), name="sph"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=radius, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return assign(o, material)


def cone(r1, r2, depth, loc, material, verts=12, rot=(0, 0, 0), name="cone"):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return assign(o, material)


def prism(points, height, z0, material, name="prism"):
    """Extrude a 2D polygon (x, y list) upward from z0."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bottom = [bm.verts.new((x, y, z0)) for x, y in points]
    top = [bm.verts.new((x, y, z0 + height)) for x, y in points]
    bm.faces.new(list(reversed(bottom)))
    bm.faces.new(top)
    n = len(points)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([bottom[i], bottom[j], top[j], top[i]])
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    return assign(o, material)


def shade_flat_all():
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            for p in o.data.polygons:
                p.use_smooth = False


def export(name, join=True, smooth=False):
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if join and len(objs) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join()
        objs = [bpy.context.active_object]
    for o in objs:
        o.name = name
        for p in o.data.polygons:
            p.use_smooth = smooth
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=False,
                              export_apply=True, export_yup=True)
    print("wrote", path)


# ---------------------------------------------------------------------------
# Cargo
# ---------------------------------------------------------------------------

def build_crate():
    """One cargo cell: a framed crate with an inset coloured panel on top and
    on every side. Material slot "panel" is recoloured per cargo type."""
    reset()
    s = 0.86
    hgt = 0.78
    box((s, s, hgt), (0, 0, hgt / 2), mat("wood"), bevel=0.03)
    # inset panels (slightly proud, so they read as painted boards)
    panel = mat("panel", rough=0.6)
    box((s * 0.74, s * 0.74, 0.02), (0, 0, hgt + 0.005), panel)
    for ax in range(4):
        ang = ax * math.pi / 2
        dx, dy = math.cos(ang), math.sin(ang)
        o = box((0.02, s * 0.70, hgt * 0.66), (dx * (s / 2 + 0.006), dy * (s / 2 + 0.006), hgt / 2), panel)
        o.rotation_euler = (0, 0, ang)
    # dark corner battens
    for cx in (-1, 1):
        for cy in (-1, 1):
            box((0.09, 0.09, hgt + 0.02), (cx * (s / 2 - 0.03), cy * (s / 2 - 0.03), hgt / 2), mat("wood_dark"))
    export("crate")


def build_pallet():
    reset()
    w = 0.98
    for i in range(5):
        box((w, 0.16, 0.03), (0, -0.4 + i * 0.2, 0.115), mat("wood"), name="slat")
    for i in range(3):
        box((0.12, w, 0.1), (-0.4 + i * 0.4, 0, 0.05), mat("wood_dark"), name="block")
    export("pallet")


def build_parcel():
    reset()
    box((0.7, 0.55, 0.42), (0, 0, 0.21), mat("kraft"), bevel=0.02)
    box((0.72, 0.06, 0.44), (0, 0, 0.21), mat("twine"))
    box((0.06, 0.57, 0.44), (0, 0, 0.21), mat("twine"))
    box((0.24, 0.16, 0.01), (0.15, 0.12, 0.425), mat("white"))  # address label
    sphere(0.06, (0, 0, 0.47), mat("twine"), scale=(1.4, 1, 0.6))  # bow
    export("parcel")


def build_crystal():
    reset()
    # stand + three tilted prisms
    cyl(0.32, 0.12, (0, 0, 0.06), mat("steel_dark"), verts=8)
    cyl(0.26, 0.04, (0, 0, 0.14), mat("brass", metal=0.6, rough=0.3), verts=8)
    cmat = mat("crystal", rough=0.1, emit=1.2)
    for i, (h, tilt, ang) in enumerate([(0.7, 0.0, 0), (0.45, 0.35, 2.1), (0.5, 0.3, 4.2)]):
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.12, radius2=0.0, depth=h * 0.35,
                                        location=(0, 0, 0))
        tip = bpy.context.active_object
        assign(tip, cmat)
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.12, depth=h * 0.65, location=(0, 0, 0))
        body = bpy.context.active_object
        assign(body, cmat)
        tip.location = (0, 0, h * 0.65 / 2 + h * 0.35 / 2)
        bpy.ops.object.select_all(action="DESELECT")
        tip.select_set(True)
        body.select_set(True)
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.join()
        body.location = (math.cos(ang) * 0.1 * (i > 0), math.sin(ang) * 0.1 * (i > 0), 0.16 + h * 0.65 / 2)
        body.rotation_euler = (math.cos(ang) * tilt, math.sin(ang) * tilt, ang)
    export("crystal")


def build_wheels():
    """Castor set added under wheeled crates."""
    reset()
    for cx in (-1, 1):
        for cy in (-1, 1):
            cyl(0.07, 0.05, (cx * 0.3, cy * 0.3, 0.07), mat("rubber"), verts=10, rot=(math.pi / 2, 0, 0))
            box((0.06, 0.08, 0.06), (cx * 0.3, cy * 0.3, 0.13), mat("steel"))
    export("wheels")


def build_arrow_sign():
    """Flat arrow decal pointing +X (east), sits on a crate lid."""
    reset()
    pts = [(-0.28, -0.07), (0.05, -0.07), (0.05, -0.18), (0.3, 0.0), (0.05, 0.18), (0.05, 0.07), (-0.28, 0.07)]
    prism(pts, 0.03, 0.0, mat("white", rough=0.4))
    export("arrow_sign")


def build_clock():
    reset()
    cyl(0.26, 0.06, (0, 0, 0.03), mat("brass", metal=0.7, rough=0.3), verts=20)
    cyl(0.22, 0.02, (0, 0, 0.065), mat("white"), verts=20)
    box((0.03, 0.15, 0.02), (0, 0.06, 0.08), mat("black"))
    box((0.11, 0.03, 0.02), (0.05, 0, 0.08), mat("black"))
    cyl(0.05, 0.06, (0, 0.28, 0.04), mat("brass", metal=0.7, rough=0.3), verts=8, rot=(math.pi / 2, 0, 0))
    export("clock_face")


# ---------------------------------------------------------------------------
# Trailer and board
# ---------------------------------------------------------------------------

def build_floor_tile():
    reset()
    # three planks with gaps, read as a timber trailer bed
    for i in range(3):
        box((0.98, 0.31, 0.08), (0, -0.33 + i * 0.33, -0.04), mat("floor" if i != 1 else "floor_dark"), bevel=0.01)
    export("floor_tile")


def build_wall_segment():
    """Trailer side wall for one cell, centred, thin along Y."""
    reset()
    box((1.0, 0.12, 1.1), (0, 0, 0.55), mat("cab_cream"), bevel=0.02)
    for i in range(3):
        box((1.0, 0.14, 0.05), (0, 0, 0.2 + i * 0.35), mat("steel"))
    box((1.0, 0.16, 0.1), (0, 0, 1.12), mat("steel_dark"))
    export("wall_segment")


def build_wall_post():
    reset()
    box((0.18, 0.18, 1.22), (0, 0, 0.61), mat("steel_dark"))
    export("wall_post")


def build_door():
    """Open rear door frame for one cell (opening faces +X)."""
    reset()
    box((0.14, 0.14, 1.3), (0, -0.5, 0.65), mat("steel_dark"))
    box((0.14, 0.14, 1.3), (0, 0.5, 0.65), mat("steel_dark"))
    box((0.14, 1.14, 0.14), (0, 0, 1.3), mat("steel_dark"))
    # swung-open door leaves
    for side in (-1, 1):
        o = box((0.7, 0.06, 1.15), (0.35, side * 0.56, 0.62), mat("cab_cream"), bevel=0.01)
        o.location = (0.35 + 0.0, side * 0.62, 0.62)
        box((0.04, 0.08, 0.9), (0.62, side * 0.6, 0.62), mat("chrome", metal=0.8, rough=0.2))
    # step plate
    box((0.4, 0.9, 0.05), (0.25, 0, -0.03), mat("hivis"))
    export("door_frame")


def build_seal_pad():
    reset()
    cyl(0.36, 0.05, (0, 0, 0.025), mat("steel_dark"), verts=24)
    cyl(0.3, 0.03, (0, 0, 0.06), mat("seal_red", rough=0.4), verts=24)
    # crown-ish emblem
    for i in range(5):
        a = i * 2 * math.pi / 5
        box((0.05, 0.05, 0.05), (math.cos(a) * 0.17, math.sin(a) * 0.17, 0.09), mat("brass", metal=0.7, rough=0.3))
    export("seal_pad")


def build_conveyor():
    """Belt segment moving +X."""
    reset()
    box((1.0, 0.9, 0.12), (0, 0, -0.06), mat("steel_dark"))
    for i in range(5):
        cyl(0.055, 0.86, (-0.4 + i * 0.2, 0, 0.0), mat("chrome", metal=0.8, rough=0.25), verts=8, rot=(math.pi / 2, 0, 0))
    # chevrons
    for i in range(2):
        prism([(-0.15 + i * 0.3, -0.25), (0.0 + i * 0.3, 0.0), (-0.15 + i * 0.3, 0.25), (-0.07 + i * 0.3, 0.25), (0.08 + i * 0.3, 0.0), (-0.07 + i * 0.3, -0.25)],
              0.02, 0.055, mat("hivis"))
    box((1.0, 0.06, 0.1), (0, 0.47, 0.02), mat("hivis"))
    box((1.0, 0.06, 0.1), (0, -0.47, 0.02), mat("hivis"))
    export("conveyor")


def build_turntable():
    reset()
    cyl(0.46, 0.06, (0, 0, -0.01), mat("steel_dark"), verts=28)
    cyl(0.42, 0.04, (0, 0, 0.03), mat("steel", metal=0.5, rough=0.4), verts=28)
    # curved arrow made of blocks around the rim (clockwise when seen from above)
    for i in range(8):
        a = -i * math.pi / 5
        box((0.08, 0.08, 0.02), (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.06), mat("hivis"))
    prism([(0.24, 0.0), (0.38, 0.0), (0.31, -0.1)], 0.02, 0.05, mat("hivis"))
    export("turntable")


def build_plate():
    reset()
    box((0.8, 0.8, 0.05), (0, 0, 0.0), mat("steel_dark"))
    box((0.62, 0.62, 0.05), (0, 0, 0.04), mat("yellow_paint", rough=0.5))
    export("pressure_plate")


def build_gate():
    """Barrier bars that rise out of the floor; the node is raised/lowered in Godot."""
    reset()
    for i in range(4):
        box((0.1, 0.1, 0.9), (0, -0.33 + i * 0.22, 0.45), mat("steel", metal=0.6, rough=0.4))
    box((0.16, 0.92, 0.12), (0, 0, 0.9), mat("hivis"))
    box((0.16, 0.92, 0.1), (0, 0, 0.3), mat("hivis"))
    export("gate_bars")


def build_gate_frame():
    reset()
    box((0.9, 0.9, 0.05), (0, 0, 0.0), mat("steel_dark"))
    for cy in (-1, 1):
        box((0.12, 0.12, 0.25), (0, cy * 0.44, 0.12), mat("hivis"))
    export("gate_frame")


def build_deck():
    reset()
    box((1.0, 1.0, 0.8), (0, 0, 0.4), mat("steel_dark"))
    box((0.98, 0.98, 0.06), (0, 0, 0.83), mat("steel", metal=0.5, rough=0.5))
    for i in range(4):
        box((0.9, 0.04, 0.01), (0, -0.33 + i * 0.22, 0.865), mat("steel_dark"))
    export("deck")


def build_pad():
    reset()
    box((0.92, 0.92, 0.02), (0, 0, 0.0), mat("white"))
    box((0.78, 0.78, 0.03), (0, 0, 0.005), mat("floor_dark"))
    export("delivery_pad")


# ---------------------------------------------------------------------------
# Vehicles and depot
# ---------------------------------------------------------------------------

def build_cab():
    """Stylised British lorry cab facing -X (the trailer extends toward +X)."""
    reset()
    red = mat("cab_red", rough=0.35, metal=0.1)
    box((1.6, 2.2, 0.5), (0, 0, 0.55), mat("steel_dark"))       # chassis
    box((1.5, 2.3, 1.6), (-0.1, 0, 1.55), red, bevel=0.08)       # cab body
    box((0.06, 2.0, 0.7), (-0.86, 0, 1.85), mat("glass", rough=0.1, metal=0.2))  # windscreen
    box((0.6, 0.04, 0.5), (-0.4, 1.16, 1.9), mat("glass", rough=0.1))
    box((0.6, 0.04, 0.5), (-0.4, -1.16, 1.9), mat("glass", rough=0.1))
    box((0.1, 1.8, 0.45), (-0.88, 0, 1.0), mat("chrome", metal=0.9, rough=0.2))  # grille
    box((0.2, 2.35, 0.2), (-0.88, 0, 0.62), mat("black"))         # bumper
    box((1.4, 2.32, 0.18), (-0.1, 0, 2.45), mat("cab_cream"))     # roof band
    box((0.8, 1.6, 0.35), (0.1, 0, 2.7), red, bevel=0.05)          # roof fairing
    for cy in (-1, 1):
        cyl(0.42, 0.32, (-0.3, cy * 1.0, 0.42), mat("rubber"), verts=16, rot=(math.pi / 2, 0, 0))
        cyl(0.2, 0.34, (-0.3, cy * 1.0, 0.42), mat("chrome", metal=0.8), verts=12, rot=(math.pi / 2, 0, 0))
        box((0.06, 0.3, 0.12), (-0.88, cy * 0.85, 0.95), mat("white", emit=0.0))  # headlamps
        box((0.05, 0.1, 0.4), (-0.75, cy * 1.22, 1.9), mat("steel_dark"))       # mirrors
        box((0.08, 0.25, 0.3), (-0.78, cy * 1.32, 1.8), mat("steel_dark"))
    # rear chassis rails toward trailer
    box((2.0, 0.3, 0.2), (1.6, 0.6, 0.5), mat("steel_dark"))
    box((2.0, 0.3, 0.2), (1.6, -0.6, 0.5), mat("steel_dark"))
    export("lorry_cab")


def build_trailer_wheels():
    reset()
    for ox in (0.0, 1.05):
        for cy in (-1, 1):
            cyl(0.42, 0.3, (ox, cy * 1.0, 0.0), mat("rubber"), verts=16, rot=(math.pi / 2, 0, 0))
            cyl(0.22, 0.32, (ox, cy * 1.0, 0.0), mat("steel"), verts=12, rot=(math.pi / 2, 0, 0))
    box((1.7, 0.2, 0.15), (0.5, 0, 0.25), mat("steel_dark"))
    export("trailer_wheels")


def build_cone():
    reset()
    box((0.36, 0.36, 0.04), (0, 0, 0.02), mat("cone"))
    cone(0.15, 0.03, 0.55, (0, 0, 0.31), mat("cone", rough=0.5), verts=12)
    cyl(0.1, 0.08, (0, 0, 0.3), mat("white"), verts=12)
    export("traffic_cone")


def build_bollard():
    reset()
    cyl(0.12, 0.9, (0, 0, 0.45), mat("hivis", rough=0.5), verts=12)
    for z in (0.3, 0.6):
        cyl(0.125, 0.1, (0, 0, z), mat("black"), verts=12)
    export("bollard")


def build_dock():
    """Loading dock block (concrete with a yellow edge and a rubber buffer)."""
    reset()
    box((2.0, 4.0, 1.0), (0, 0, 0.5), mat("concrete", rough=0.9))
    box((0.12, 4.0, 0.08), (1.0, 0, 1.0), mat("yellow_paint"))
    for cy in (-1, 1):
        box((0.15, 0.4, 0.4), (1.06, cy * 1.2, 0.7), mat("rubber"))
    export("loading_dock")


def build_lamp():
    reset()
    cyl(0.07, 4.0, (0, 0, 2.0), mat("steel_dark"), verts=8)
    box((0.9, 0.12, 0.1), (0.4, 0, 3.95), mat("steel_dark"))
    box((0.4, 0.25, 0.1), (0.8, 0, 3.88), mat("white", emit=2.0))
    export("lamp_post")


def build_stack():
    """Background stack of crates for the depot dressing."""
    reset()
    import random
    random.seed(4)
    for x in range(3):
        for y in range(2):
            for z in range(random.randint(1, 3)):
                box((0.9, 0.9, 0.8), (x * 0.95, y * 0.95, 0.4 + z * 0.82),
                    mat(random.choice(["wood", "wood_dark", "kraft"])), bevel=0.03)
    export("crate_stack")


def build_forklift():
    reset()
    box((1.2, 0.9, 0.5), (0, 0, 0.45), mat("hivis", rough=0.4))
    box((0.5, 0.85, 0.6), (0.3, 0, 0.95), mat("steel_dark"))
    for cx in (-0.35, 0.35):
        for cy in (-1, 1):
            cyl(0.2, 0.15, (cx, cy * 0.45, 0.2), mat("rubber"), verts=12, rot=(math.pi / 2, 0, 0))
    for cy in (-0.25, 0.25):
        box((0.06, 0.06, 1.8), (-0.65, cy, 0.95), mat("steel_dark"))
        box((0.8, 0.1, 0.04), (-1.05, cy, 0.12), mat("steel"))
    box((0.05, 0.8, 0.05), (0.3, 0, 1.6), mat("steel_dark"))
    export("forklift")


# ---------------------------------------------------------------------------
# Inspectors: shared clockwork body + character-specific heads and props.
# Facing +X. Body is a rounded tin-toy figure on a wind-up base.
# ---------------------------------------------------------------------------

def inspector_body(coat, trim, skin="skin"):
    cyl(0.2, 0.08, (0, 0, 0.04), mat("steel_dark"), verts=16)                    # base disc
    cyl(0.17, 0.14, (0, 0, 0.13), mat("brass", metal=0.7, rough=0.3), verts=16)  # clockwork drum
    box((0.26, 0.34, 0.42), (0, 0, 0.42), mat(coat), bevel=0.06)                  # torso
    box((0.27, 0.36, 0.06), (0, 0, 0.27), mat(trim))                                # hem / belt
    for cy in (-1, 1):
        box((0.1, 0.09, 0.32), (0.02, cy * 0.22, 0.43), mat(coat), bevel=0.03)     # arms
        sphere(0.05, (0.04, cy * 0.22, 0.26), mat(skin), segs=8, rings=6)          # hands
    sphere(0.15, (0, 0, 0.76), mat(skin), segs=14, rings=10)                       # head
    sphere(0.025, (0.14, 0.05, 0.78), mat("black"), segs=6, rings=4)               # eyes
    sphere(0.025, (0.14, -0.05, 0.78), mat("black"), segs=6, rings=4)
    sphere(0.03, (0.155, 0, 0.73), mat(skin), segs=6, rings=4)                     # nose
    # wind-up key on the back
    cyl(0.02, 0.12, (-0.18, 0, 0.45), mat("brass", metal=0.8, rough=0.3), verts=6, rot=(0, math.pi / 2, 0))
    box((0.02, 0.16, 0.06), (-0.25, 0, 0.45), mat("brass", metal=0.8, rough=0.3))


def clipboard(x=0.12, y=-0.24):
    box((0.02, 0.16, 0.2), (x + 0.04, y, 0.36), mat("wood_dark"))
    box((0.022, 0.13, 0.15), (x + 0.045, y, 0.35), mat("white"))


def build_inspectors():
    # The Rookie: hi-vis tabard, oversized cap, eager.
    reset()
    inspector_body("hivis", "navy")
    cyl(0.16, 0.08, (0, 0, 0.89), mat("navy"), verts=14)
    box((0.14, 0.26, 0.02), (0.14, 0, 0.86), mat("navy"))
    clipboard()
    export("inspector_rookie")

    # The Jobsworth: peaked officer cap, moustache, orange tabard.
    reset()
    inspector_body("hivis_orange", "navy")
    cyl(0.17, 0.1, (0, 0, 0.9), mat("navy"), verts=14)
    cyl(0.12, 0.02, (0.09, 0, 0.86), mat("black"), verts=12)
    box((0.03, 0.1, 0.04), (0.17, 0, 0.91), mat("brass", metal=0.8, rough=0.3))
    box((0.03, 0.14, 0.03), (0.15, 0, 0.705), mat("brown_hair"))
    clipboard()
    export("inspector_jobsworth")

    # The Perfectionist: bowler hat, round glasses, grey suit, ruler.
    reset()
    inspector_body("grey_suit", "white")
    sphere(0.14, (0, 0, 0.9), mat("black"), segs=12, rings=8, scale=(1, 1, 0.7))
    cyl(0.2, 0.02, (0, 0, 0.87), mat("black"), verts=16)
    for cy in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.04, minor_radius=0.008, location=(0.15, cy * 0.05, 0.78),
                                         rotation=(0, math.pi / 2, 0))
        assign(bpy.context.active_object, mat("brass", metal=0.8, rough=0.3))
    box((0.02, 0.03, 0.35), (0.12, -0.25, 0.4), mat("yellow_paint"))
    export("inspector_perfectionist")

    # The Veteran: flat cap, grey whiskers, brown coat, mug.
    reset()
    inspector_body("wood_dark", "kraft", skin="skin2")
    sphere(0.16, (0.02, 0, 0.86), mat("grey_suit"), segs=12, rings=6, scale=(1.1, 1, 0.45))
    box((0.1, 0.22, 0.02), (0.15, 0, 0.87), mat("grey_suit"))
    sphere(0.08, (0.12, 0, 0.69), mat("grey_hair"), segs=8, rings=6, scale=(0.6, 1.4, 0.6))
    cyl(0.04, 0.08, (0.1, -0.25, 0.3), mat("white"), verts=10)
    export("inspector_veteran")

    # The Department Manager: bald, tie, navy suit, briefcase.
    reset()
    inspector_body("navy", "navy")
    box((0.02, 0.05, 0.22), (0.135, 0, 0.47), mat("seal_red"))
    sphere(0.04, (0.0, 0.13, 0.78), mat("grey_hair"), segs=6, rings=4)
    sphere(0.04, (0.0, -0.13, 0.78), mat("grey_hair"), segs=6, rings=4)
    box((0.08, 0.22, 0.16), (0.02, -0.3, 0.22), mat("wood_dark"))
    export("inspector_manager")

    # The Chief Inspector: tall braided hat, gold epaulettes, white coat.
    reset()
    inspector_body("white", "brass")
    cyl(0.15, 0.2, (0, 0, 0.95), mat("white"), verts=14)
    cyl(0.155, 0.04, (0, 0, 0.88), mat("brass", metal=0.8, rough=0.3), verts=14)
    box((0.14, 0.26, 0.02), (0.14, 0, 0.87), mat("black"))
    for cy in (-1, 1):
        box((0.1, 0.08, 0.03), (0, cy * 0.19, 0.64), mat("brass", metal=0.8, rough=0.3))
    clipboard()
    export("inspector_chief")

    # The Algorithm: a polite filing-cabinet robot with an LED visor.
    reset()
    cyl(0.2, 0.08, (0, 0, 0.04), mat("steel_dark"), verts=16)
    cyl(0.17, 0.14, (0, 0, 0.13), mat("brass", metal=0.7, rough=0.3), verts=16)
    box((0.3, 0.34, 0.5), (0, 0, 0.45), mat("steel", metal=0.5, rough=0.4), bevel=0.03)
    for z in (0.32, 0.5):
        box((0.02, 0.24, 0.12), (0.155, 0, z), mat("steel_dark"))
        box((0.03, 0.08, 0.02), (0.165, 0, z + 0.02), mat("chrome", metal=0.9))
    box((0.26, 0.3, 0.22), (0, 0, 0.83), mat("steel_dark"), bevel=0.03)
    box((0.02, 0.24, 0.06), (0.135, 0, 0.85), mat("led", emit=3.0))
    cyl(0.01, 0.16, (0, 0, 1.02), mat("steel_dark"), verts=6)
    sphere(0.03, (0, 0, 1.11), mat("seal_red", emit=2.0), segs=8, rings=6)
    export("inspector_algorithm")

    # Biscuit, the clockwork sniffer dog: spaniel ears, wagging-key tail, hi-vis jacket.
    reset()
    cyl(0.2, 0.06, (0, 0, 0.03), mat("steel_dark"), verts=16)                              # base disc
    box((0.44, 0.2, 0.18), (-0.02, 0, 0.3), mat("kraft"), bevel=0.06)                        # body
    box((0.3, 0.22, 0.1), (-0.02, 0, 0.36), mat("hivis_orange"), bevel=0.03)                  # jacket
    for lx in (-0.16, 0.12):
        for ly in (-0.07, 0.07):
            cyl(0.035, 0.2, (lx, ly, 0.12), mat("kraft"), verts=8)                         # legs
    box((0.2, 0.17, 0.17), (0.25, 0, 0.45), mat("kraft"), bevel=0.05)                        # head
    box((0.12, 0.11, 0.09), (0.38, 0, 0.42), mat("kraft"), bevel=0.03)                       # snout
    sphere(0.03, (0.445, 0, 0.44), mat("black"), segs=8, rings=6)                            # nose
    for cy in (-1, 1):
        sphere(0.02, (0.34, cy * 0.05, 0.5), mat("black"), segs=6, rings=4)                  # eyes
        box((0.12, 0.03, 0.16), (0.22, cy * 0.1, 0.42), mat("wood_dark"), bevel=0.02)        # floppy ears
    cyl(0.025, 0.16, (-0.27, 0, 0.42), mat("brass", metal=0.8, rough=0.3), verts=6, rot=(0, -0.6, 0))  # tail key
    box((0.02, 0.1, 0.05), (-0.32, 0, 0.5), mat("brass", metal=0.8, rough=0.3))
    export("inspector_dog")


BUILDERS = [build_crate, build_pallet, build_parcel, build_crystal, build_wheels, build_arrow_sign, build_clock,
            build_floor_tile, build_wall_segment, build_wall_post, build_door, build_seal_pad, build_conveyor,
            build_turntable, build_plate, build_gate, build_gate_frame, build_deck, build_pad, build_cab,
            build_trailer_wheels, build_cone, build_bollard, build_dock, build_lamp, build_stack, build_forklift,
            build_inspectors]

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for b in BUILDERS:
        if not only or b.__name__ in only:
            b()
