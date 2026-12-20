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
    "cab_red_dark": (0.52, 0.09, 0.08),
    "amber": (0.98, 0.58, 0.10),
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
    "shirt_blue": (0.25, 0.42, 0.72),
    "silver": (0.85, 0.87, 0.90),
    "lanyard_red": (0.85, 0.20, 0.20),
    "lanyard_green": (0.20, 0.65, 0.35),
    "lanyard_blue": (0.15, 0.45, 0.85),
    "tan": (0.82, 0.55, 0.28),
    "dog_black": (0.16, 0.12, 0.10),
    "cream": (0.97, 0.94, 0.86),
    "blush": (0.95, 0.60, 0.55),
    "medal_blue": (0.20, 0.35, 0.75),
    "brick": (0.62, 0.30, 0.22),
    "brick_dark": (0.48, 0.22, 0.17),
    "mortar": (0.72, 0.68, 0.62),
    "roof": (0.34, 0.37, 0.40),
    "door_grey": (0.62, 0.65, 0.68),
    "hut_green": (0.22, 0.42, 0.32),
    "window": (0.95, 0.82, 0.45),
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


def reset(fine=False):
    global FINE
    FINE = fine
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


# Character and cargo builders turn this on: rounder, smooth-shaded curves.
FINE = False


def cyl(radius, depth, loc, material, verts=12, rot=(0, 0, 0), name="cyl"):
    if FINE:
        verts = max(verts, min(32, verts * 2))
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if FINE:
        smooth_sides(o)
    return assign(o, material)


def sphere(radius, loc, material, segs=12, rings=8, scale=(1, 1, 1), name="sph", smooth=False, lod=False):
    if FINE:
        if lod:
            # small details: fewer segments, they are only a few pixels on screen
            size = radius * max(scale)
            segs, rings = (8, 6) if size < 0.02 else (12, 8) if size < 0.05 else (16, 10)
            smooth = True
        else:
            segs, rings, smooth = max(segs, 16), max(rings, 10), True
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=radius, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return assign(o, material)


def smooth_sides(o):
    """Smooth-shade a cylinder's round sides but keep its flat caps crisp."""
    bpy.ops.object.transform_apply(rotation=True, scale=True)
    for p in o.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    return o


def cone(r1, r2, depth, loc, material, verts=12, rot=(0, 0, 0), name="cone"):
    if FINE:
        verts = max(verts, min(32, verts * 2))
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if FINE:
        smooth_sides(o)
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
        if smooth is not None:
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
        o = spin(box((0.02, s * 0.70, hgt * 0.66), (dx * (s / 2 + 0.006), dy * (s / 2 + 0.006), hgt / 2), panel), (0, 0, ang))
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
    """British lorry cab facing -X (the trailer extends toward +X), red with a cream band."""
    reset(fine=True)
    red = mat("cab_red", rough=0.3, metal=0.15)
    red_d = mat("cab_red_dark", rough=0.4, metal=0.1)
    cream = mat("cab_cream", rough=0.4)
    dark = mat("steel_dark", rough=0.5, metal=0.3)
    blk = mat("black", rough=0.6)
    chrome = mat("chrome", rough=0.15, metal=0.9)
    glass = mat("glass", rough=0.05, metal=0.3)
    rub = mat("rubber", rough=0.85)
    lamp = mat("white", emit=1.5)
    amber = mat("amber", rough=0.2, emit=0.8)
    # chassis rails and fifth wheel running back to the trailer
    for cy in (-1, 1):
        box((3.6, 0.18, 0.22), (0.8, cy * 0.5, 0.55), dark)
    for x in (-0.6, 0.6, 1.6, 2.4):
        box((0.12, 1.0, 0.16), (x, 0, 0.55), dark)
    cyl(0.55, 0.1, (2.0, 0, 0.72), mat("steel", rough=0.4, metal=0.6), verts=24)   # fifth wheel
    box((0.5, 0.18, 0.04), (2.35, 0, 0.78), blk)                                    # coupling jaw slot
    box((0.5, 1.6, 0.06), (2.9, 0, 0.62), dark)                                     # rear cross plate
    for cy in (-1, 1):
        box((0.08, 0.25, 0.3), (3.0, cy * 0.7, 0.55), blk)                          # mud flaps
        box((0.02, 0.2, 0.08), (3.04, cy * 0.7, 0.62), mat("white"))
    # cab body: rounded, slightly tall sleeper cab
    box((1.5, 2.24, 1.55), (-0.2, 0, 1.5), red, bevel=0.12)
    box((1.3, 2.18, 0.45), (-0.12, 0, 2.47), red, bevel=0.12)                         # sleeper roof pod
    box((1.53, 2.27, 0.14), (-0.2, 0, 1.35), cream, bevel=0.03)                       # cream band
    box((1.53, 2.27, 0.04), (-0.2, 0, 1.25), mat("hivis", rough=0.4))                  # thin yellow pinstripe
    box((1.4, 2.2, 0.08), (-0.2, 0, 0.74), dark, bevel=0.02)                          # cab floor sill
    box((0.1, 2.2, 1.55), (0.56, 0, 1.5), red_d, bevel=0.02)                          # cab back panel
    # front face: bumper, grille, lamps
    box((0.28, 2.32, 0.38), (-1.0, 0, 0.55), dark, bevel=0.04)                        # bumper
    box((0.3, 2.34, 0.05), (-1.0, 0, 0.75), blk)
    for cy in (-1, 1):
        cyl(0.07, 0.03, (-1.15, cy * 0.85, 0.55), lamp, verts=16, rot=(0, math.pi / 2, 0))   # fog lamps
        box((0.04, 0.42, 0.22), (-0.98, cy * 0.82, 1.02), chrome, bevel=0.02)          # headlamp bezel
        box((0.04, 0.26, 0.16), (-1.0, cy * 0.86, 1.02), lamp)
        box((0.04, 0.12, 0.16), (-1.0, cy * 1.02, 1.02), amber)                      # indicator
        box((0.3, 0.05, 0.08), (-0.7, cy * 1.14, 1.0), amber)                         # side repeater
    box((0.05, 1.3, 0.55), (-0.97, 0, 1.12), blk)                                     # grille backing
    for k in range(6):
        box((0.04, 1.26, 0.035), (-1.0, 0, 0.9 + k * 0.088), chrome)                  # grille slats
    box((0.05, 1.34, 0.04), (-1.0, 0, 1.42), chrome)
    cyl(0.13, 0.03, (-1.02, 0, 1.15), chrome, verts=24, rot=(0, math.pi / 2, 0))      # badge: chrome ring,
    cyl(0.1, 0.035, (-1.025, 0, 1.15), cream, verts=24, rot=(0, math.pi / 2, 0))      # cream disc, red chevron
    for s_ in (-1, 1):
        o = box((0.02, 0.11, 0.035), (-1.045, s_ * 0.035, 1.15), red)
        spin(o, (s_ * 0.8, 0, 0))
    box((0.03, 0.62, 0.15), (-1.15, 0, 0.42), mat("hivis", rough=0.3))                # plain plate, chrome bolts
    box((0.032, 0.64, 0.02), (-1.15, 0, 0.5), chrome)
    box((0.032, 0.64, 0.02), (-1.15, 0, 0.34), chrome)
    for cy in (-0.26, 0.26):
        cyl(0.015, 0.01, (-1.168, cy, 0.42), chrome, verts=8, rot=(0, math.pi / 2, 0))
    # grille mesh behind the slats, tow pin, bumper step and corner deflectors
    for k in range(9):
        box((0.02, 0.02, 0.5), (-0.985, -0.6 + k * 0.15, 1.12), dark)
    box((0.12, 0.16, 0.1), (-1.18, 0, 0.62), dark)
    cyl(0.03, 0.2, (-1.22, 0, 0.62), chrome, verts=10)
    for cy in (-0.55, 0.55):
        box((0.18, 0.4, 0.03), (-1.1, cy, 0.76), mat("steel", rough=0.6, metal=0.5))   # tread plates
    for cy in (-1, 1):
        o = box((0.5, 0.06, 1.2), (-0.88, cy * 1.1, 1.5), red_d, bevel=0.03)          # corner deflectors
        spin(o, (0, 0, cy * 0.35))
    # windscreen, raked, with frame, wipers and visor
    o = box((0.06, 1.98, 0.62), (-0.93, 0, 1.85), glass)
    spin(o, (0, -0.16, 0))
    o = box((0.05, 2.06, 0.06), (-0.96, 0, 1.53), blk)
    for cy in (-0.45, 0.35):
        o = box((0.02, 0.04, 0.5), (-1.0, cy, 1.72), blk)
        spin(o, (0.9, 0, 0))
    box((0.22, 2.12, 0.07), (-0.98, 0, 2.22), dark, bevel=0.02)                       # sun visor
    # driver silhouette behind the glass
    sphere(0.13, (-0.55, -0.45, 1.92), mat("skin"), scale=(1, 1, 1.1))
    cyl(0.15, 0.05, (-0.55, -0.45, 2.04), mat("navy"), verts=16)                      # flat cap
    box((0.12, 0.3, 0.06), (-0.66, -0.45, 2.02), mat("navy"))
    box((0.3, 0.45, 0.35), (-0.45, -0.45, 1.65), mat("hivis_orange"))
    cyl(0.18, 0.03, (-0.8, -0.45, 1.75), blk, verts=20, rot=(0, math.pi / 2 - 0.5, 0))  # steering wheel
    # roof: marker lights, beacon, air horns
    box((0.16, 1.6, 0.08), (-0.82, 0, 2.72), blk)
    for k in range(5):
        box((0.06, 0.16, 0.06), (-0.9, -0.64 + k * 0.32, 2.74), amber if k % 2 == 0 else lamp)
    cyl(0.08, 0.12, (0.2, 0.5, 2.76), amber, verts=16)
    cyl(0.09, 0.03, (0.2, 0.5, 2.69), blk, verts=16)
    for cy in (-0.25, 0.25):
        cone(0.06, 0.02, 0.4, (0.1, cy, 2.76), chrome, verts=16, rot=(0, -math.pi / 2, 0))
    # roof spotlight bar, aerials and the air-con pod (no lettering)
    box((0.08, 1.5, 0.06), (-0.98, 0, 2.5), chrome)
    for cy in (-0.55, -0.18, 0.18, 0.55):
        cyl(0.075, 0.08, (-1.02, cy, 2.42), chrome, verts=16, rot=(0, math.pi / 2, 0))
        cyl(0.06, 0.02, (-1.065, cy, 2.42), lamp, verts=16, rot=(0, math.pi / 2, 0))
    box((0.5, 0.8, 0.14), (0.25, -0.3, 2.76), mat("steel", rough=0.5, metal=0.4), bevel=0.03)
    for k in range(4):
        box((0.4, 0.03, 0.02), (0.25, -0.6 + k * 0.2, 2.84), dark)
    cyl(0.008, 0.6, (0.45, 0.9, 2.9), blk, verts=6)                                    # CB aerial
    sphere(0.02, (0.45, 0.9, 3.2), blk, segs=8, rings=4)
    # sides: windows, door, handle, mirrors, steps, livery
    for cy in (-1, 1):
        box((0.55, 0.03, 0.46), (-0.55, cy * 1.12, 1.82), glass)                       # side window
        box((0.6, 0.035, 0.03), (-0.55, cy * 1.122, 2.06), blk)
        box((0.02, 0.03, 1.2), (-0.2, cy * 1.125, 1.45), red_d)                       # door seams
        box((0.02, 0.03, 1.2), (-0.92, cy * 1.125, 1.45), red_d)
        box((0.14, 0.04, 0.035), (-0.32, cy * 1.14, 1.55), chrome)                     # handle
        box((0.04, 0.05, 0.4), (-0.98, cy * 1.22, 1.8), dark)                         # mirror arm
        box((0.1, 0.05, 0.05), (-0.93, cy * 1.17, 2.0), dark)
        box((0.08, 0.22, 0.42), (-1.0, cy * 1.32, 1.82), blk, bevel=0.02)             # mirror head
        box((0.02, 0.18, 0.36), (-0.96, cy * 1.32, 1.82), mat("silver", rough=0.05, metal=0.9))
        for z, w in ((0.42, 0.42), (0.68, 0.38)):                                     # steps
            box((0.45, w * 0.35, 0.05), (-0.42, cy * (1.12 - w * 0.1), z), chrome)
        box((0.04, 0.04, 0.8), (-0.12, cy * 1.17, 1.4), chrome)                       # grab handle
        box((1.0, 0.06, 0.5), (0.3, cy * 1.1, 2.3), red, bevel=0.05)                  # side air deflector
    # livery sweep and panel detail instead of lettering
    for cy in (-1, 1):
        o = box((0.9, 0.03, 0.1), (-0.5, cy * 1.13, 1.05), cream)
        spin(o, (0, 0.28, 0))
        o = box((0.6, 0.03, 0.04), (-0.62, cy * 1.13, 0.94), mat("hivis", rough=0.4))
        spin(o, (0, 0.28, 0))
        box((0.68, 0.025, 0.02), (-0.56, cy * 1.128, 0.84), red_d)                    # door bottom seam
        box((0.1, 0.04, 0.06), (-0.32, cy * 1.14, 1.2), blk)                          # lock
        box((0.03, 0.04, 0.22), (-0.86, cy * 1.13, 1.7), chrome)                      # hinge pins
        box((0.03, 0.04, 0.22), (-0.86, cy * 1.13, 1.2), chrome)
        box((0.5, 0.04, 0.32), (0.25, cy * 1.13, 1.05), red_d, bevel=0.02)            # sleeper locker
        box((0.08, 0.045, 0.03), (0.25, cy * 1.15, 1.13), chrome)
        for k in range(3):
            box((0.3, 0.04, 0.02), (0.25, cy * 1.13, 1.78 + k * 0.08), red_d)         # vent louvres
        box((0.02, 0.04, 0.06), (0.05, cy * 1.14, 0.82), amber)                       # side marker
        box((0.8, 0.08, 0.3), (0.95, cy * 1.2, 0.92), dark)                           # side skirt/toolbox
        box((0.15, 0.09, 0.03), (0.95, cy * 1.22, 1.0), chrome)
    # wheels: front steer axle and twin rear drive wheels, with arches
    for x, twin in ((-0.45, False), (1.55, True)):
        for cy in (-1, 1):
            for k in ((0.0,) if not twin else (-0.13, 0.13)):
                y = cy * (1.0 + k * (1 if cy > 0 else -1)) if twin else cy * 1.0
                cyl(0.45, 0.28 if not twin else 0.25, (x, y, 0.45), rub, verts=28, rot=(math.pi / 2, 0, 0))
            yo = cy * (1.14 if not twin else 1.27)
            cyl(0.26, 0.03, (x, yo, 0.45), mat("steel", rough=0.3, metal=0.7), verts=24, rot=(math.pi / 2, 0, 0))
            cyl(0.11, 0.06, (x, yo, 0.45), chrome, verts=16, rot=(math.pi / 2, 0, 0))
            for n in range(8):                                                       # wheel nuts
                a = n * math.tau / 8
                cyl(0.022, 0.07, (x + math.cos(a) * 0.17, yo, 0.45 + math.sin(a) * 0.17), chrome, verts=8,
                    rot=(math.pi / 2, 0, 0))
        if not twin:
            for cy in (-1, 1):
                box((0.98, 0.34, 0.06), (x, cy * 1.0, 0.95), blk)                     # arch lip
        else:
            for cy in (-1, 1):
                box((0.98, 0.5, 0.05), (x, cy * 1.05, 0.98), blk)                     # rear mudguards
    # fuel tank and battery box between the axles, exhaust stack behind the cab
    for cy in (-1, 1):
        cyl(0.24, 0.85, (0.95, cy * 0.92, 0.62), chrome if cy < 0 else mat("steel", rough=0.3, metal=0.7),
            verts=24, rot=(0, math.pi / 2, 0))
        for x in (0.7, 1.2):
            box((0.04, 0.5, 0.52), (x, cy * 0.92, 0.62), blk)                         # tank straps
        cyl(0.07, 0.04, (0.95, cy * 0.92, 0.88), blk, verts=12)                       # filler cap
    cyl(0.07, 2.1, (0.72, 0.95, 1.7), chrome, verts=16)                               # exhaust stack
    cyl(0.085, 0.12, (0.72, 0.95, 2.8), blk, verts=16)
    box((0.12, 0.2, 0.9), (0.72, 0.95, 1.4), mat("steel", rough=0.4, metal=0.6))      # heat shield
    # air and electric lines coiled from the back of the cab
    for k, c in enumerate(("seal_red", "hivis", "black")):
        for n in range(3):
            o = cyl(0.12, 0.025, (0.75 + n * 0.08, -0.2 + k * 0.2, 1.3 - n * 0.06), mat(c, rough=0.5),
                    verts=16, rot=(0, math.pi / 2, 0))
    export("lorry_cab", smooth=None)


def build_trailer_wheels():
    reset(fine=True)
    rub = mat("rubber", rough=0.85)
    chrome = mat("chrome", rough=0.15, metal=0.9)
    for ox in (0.0, 1.05):
        for cy in (-1, 1):
            for k in (-0.12, 0.12):
                cyl(0.42, 0.22, (ox, cy * 1.0 + k, 0.0), rub, verts=28, rot=(math.pi / 2, 0, 0))
            yo = cy * 1.24
            cyl(0.24, 0.03, (ox, yo, 0.0), mat("steel", rough=0.3, metal=0.7), verts=24, rot=(math.pi / 2, 0, 0))
            cyl(0.1, 0.06, (ox, yo, 0.0), chrome, verts=16, rot=(math.pi / 2, 0, 0))
            for n in range(8):
                a = n * math.tau / 8
                cyl(0.02, 0.07, (ox + math.cos(a) * 0.16, yo, math.sin(a) * 0.16), chrome, verts=8,
                    rot=(math.pi / 2, 0, 0))
    for cy in (-1, 1):
        box((2.1, 0.55, 0.05), (0.52, cy * 1.0, 0.48), mat("black", rough=0.6))      # mudguards
        box((0.05, 0.5, 0.3), (1.6, cy * 1.0, 0.3), mat("black", rough=0.6))          # mud flaps
        box((0.02, 0.4, 0.1), (1.63, cy * 1.0, 0.38), mat("white"))
        box((1.8, 0.06, 0.12), (0.52, cy * 1.32, 0.3), mat("hivis", rough=0.4))       # side under-run guard
        for x in (-0.3, 1.35):
            box((0.06, 0.06, 0.35), (x, cy * 1.3, 0.42), mat("steel_dark"))
    for ox in (0.0, 1.05):
        cyl(0.07, 2.0, (ox, 0, 0.0), mat("steel_dark"), verts=12, rot=(math.pi / 2, 0, 0))   # axles
    box((1.7, 0.2, 0.15), (0.5, 0, 0.25), mat("steel_dark"))
    for cy in (-0.6, 0.6):
        box((1.6, 0.1, 0.25), (0.5, cy, 0.3), mat("steel_dark"))                      # air suspension
        cyl(0.1, 0.2, (0.5, cy, 0.25), rub, verts=16)
    export("trailer_wheels", smooth=None)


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

def inspector_body(coat, trim, skin="skin", buttons="brass"):
    brass = mat("brass", metal=0.8, rough=0.3)
    # wind-up stand: rimmed base, toothed clockwork drum
    smooth_sides(cyl(0.2, 0.08, (0, 0, 0.04), mat("steel_dark"), verts=28))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.195, minor_radius=0.012, location=(0, 0, 0.08), major_segments=28, minor_segments=6)
    assign(bpy.context.active_object, brass)
    smooth_sides(cyl(0.15, 0.14, (0, 0, 0.13), brass, verts=24))
    for i in range(14):
        a = i * math.tau / 14
        o = spin(box((0.03, 0.025, 0.12), (math.cos(a) * 0.155, math.sin(a) * 0.155, 0.13), brass), (0, 0, a))
    # shoes peeking out under the coat
    for cy in (-1, 1):
        box((0.15, 0.085, 0.05), (0.05, cy * 0.075, 0.225), mat("black", rough=0.3), bevel=0.02)
    box((0.26, 0.34, 0.42), (0, 0, 0.42), mat(coat), bevel=0.06)                  # torso
    box((0.27, 0.36, 0.06), (0, 0, 0.27), mat(trim))                                # hem / belt
    box((0.02, 0.06, 0.045), (0.138, 0, 0.27), brass)                                # buckle
    box((0.22, 0.28, 0.05), (0, 0, 0.635), mat(coat), bevel=0.02)                   # collar
    for z in (0.36, 0.45, 0.54):                                                     # buttons
        sphere(0.014, (0.132, 0, z), mat(buttons, metal=0.6, rough=0.3), segs=8, rings=5)
    for cy in (-1, 1):
        sphere(0.06, (0, cy * 0.19, 0.6), mat(coat), segs=12, rings=8, smooth=True)          # shoulder
        box((0.1, 0.09, 0.3), (0.02, cy * 0.22, 0.44), mat(coat), bevel=0.03)                # arm
        box((0.105, 0.095, 0.04), (0.02, cy * 0.22, 0.3), mat(trim), bevel=0.01)             # cuff
        sphere(0.052, (0.04, cy * 0.22, 0.255), mat(skin), segs=12, rings=8, smooth=True)    # hand
        box((0.02, 0.025, 0.05), (0.07, cy * 0.2, 0.27), mat(skin), bevel=0.008)             # thumb
    smooth_sides(cyl(0.06, 0.06, (0, 0, 0.665), mat(skin), verts=14))                   # neck
    sphere(0.15, (0, 0, 0.76), mat(skin), segs=22, rings=14, smooth=True)              # head
    for cy in (-1, 1):
        sphere(0.04, (0, cy * 0.148, 0.76), mat(skin), segs=10, rings=6, scale=(0.7, 0.45, 1), smooth=True)  # ears
        sphere(0.026, (0.133, cy * 0.05, 0.785), mat("white"), segs=10, rings=6, smooth=True)                # eye whites
        sphere(0.017, (0.152, cy * 0.05, 0.785), mat("black"), segs=8, rings=5, smooth=True)                 # pupils
        sphere(0.024, (0.13, cy * 0.085, 0.725), mat("blush"), segs=8, rings=5, scale=(0.5, 1, 0.7), smooth=True)  # cheeks
    sphere(0.03, (0.155, 0, 0.74), mat(skin), segs=10, rings=6, smooth=True)                                 # nose
    # wind-up key on the back
    smooth_sides(cyl(0.02, 0.12, (-0.18, 0, 0.45), brass, verts=8, rot=(0, math.pi / 2, 0)))
    for cy in (-1, 1):
        smooth_sides(cyl(0.045, 0.02, (-0.25, cy * 0.045, 0.45), brass, verts=14, rot=(0, math.pi / 2, 0)))


def clipboard(x=0.12, y=-0.24):
    box((0.02, 0.16, 0.2), (x + 0.04, y, 0.36), mat("wood_dark"))
    box((0.022, 0.13, 0.15), (x + 0.045, y, 0.35), mat("white"))


def vest(colour):
    """A hi-vis tabard over the coat, with two reflective bands."""
    box((0.28, 0.37, 0.3), (0, 0, 0.45), mat(colour, rough=0.45), bevel=0.04)
    for z in (0.38, 0.5):
        box((0.285, 0.375, 0.03), (0, 0, z), mat("silver", metal=0.6, rough=0.25))


def mouth(kind, skin="skin"):
    if kind == "smile":
        box((0.02, 0.08, 0.02), (0.145, 0, 0.705), mat("black"))
        for cy in (-1, 1):
            box((0.02, 0.02, 0.025), (0.145, cy * 0.045, 0.715), mat("black"))
    elif kind == "frown":
        box((0.02, 0.08, 0.02), (0.145, 0, 0.7), mat("black"))
        for cy in (-1, 1):
            box((0.02, 0.02, 0.025), (0.145, cy * 0.045, 0.69), mat("black"))
    else:
        box((0.02, 0.06, 0.018), (0.145, 0, 0.705), mat("black"))


def build_rookie():
    # The Rookie: blue cap, blue shirt, hi-vis vest, three lanyards, always smiling.
    reset(fine=True)
    inspector_body("shirt_blue", "navy")
    vest("hivis")
    cyl(0.16, 0.08, (0, 0, 0.89), mat("shirt_blue"), verts=14)
    sphere(0.155, (0, 0, 0.88), mat("shirt_blue"), segs=12, rings=6, scale=(1, 1, 0.55))
    box((0.16, 0.26, 0.02), (0.15, 0, 0.86), mat("shirt_blue"))
    mouth("smile")
    for cy in (-1, 1):                                                          # tufts under the cap
        sphere(0.05, (-0.04, cy * 0.12, 0.84), mat("brown_hair"), segs=10, rings=6, scale=(1.2, 0.6, 0.8), smooth=True)
    box((0.012, 0.012, 0.08), (0.13, 0.1, 0.53), mat("lanyard_blue"))         # pen in the top pocket
    box((0.01, 0.06, 0.05), (0.143, 0.1, 0.5), mat("hivis"))
    # three lanyards hanging from the neck, each with its pass
    for i, (col, cy) in enumerate((("lanyard_red", -0.06), ("lanyard_green", 0.0), ("lanyard_blue", 0.06))):
        box((0.01, 0.018, 0.18), (0.148, cy, 0.53 - i * 0.02), mat(col))
        box((0.012, 0.05, 0.065), (0.152, cy, 0.42 - i * 0.03), mat("white"))
    clipboard()
    export("inspector_rookie", smooth=None)


def build_jobsworth():
    # The Jobsworth: white hard hat, orange vest, clipboard held out, permanent frown.
    reset(fine=True)
    inspector_body("navy", "navy")
    vest("hivis_orange")
    sphere(0.16, (0, 0, 0.87), mat("white", rough=0.35), segs=14, rings=8, scale=(1.05, 1, 0.75))
    cyl(0.2, 0.02, (0.02, 0, 0.84), mat("white", rough=0.35), verts=16)
    box((0.3, 0.03, 0.03), (0, 0, 0.98), mat("white", rough=0.35))             # ridge
    box((0.03, 0.14, 0.03), (0.15, 0, 0.73), mat("brown_hair"))                # moustache
    mouth("frown")
    for cy in (-1, 1):                                                          # heavy, cross eyebrows
        box((0.02, 0.035, 0.02), (0.148, cy * 0.035, 0.815), mat("brown_hair"))
        box((0.02, 0.035, 0.02), (0.145, cy * 0.07, 0.83), mat("brown_hair"))
    # clipboard held out in front, pen ready
    box((0.2, 0.02, 0.25), (0.2, -0.12, 0.45), mat("wood_dark"))
    box((0.17, 0.022, 0.2), (0.2, -0.13, 0.44), mat("white"))
    box((0.012, 0.012, 0.16), (0.22, -0.15, 0.5), mat("seal_red"))
    export("inspector_jobsworth", smooth=None)


def build_perfectionist():
    # The Perfectionist: bowler hat, round glasses, grey suit, stopwatch for exact timing.
    reset(fine=True)
    inspector_body("grey_suit", "white")
    box((0.02, 0.04, 0.2), (0.135, 0, 0.48), mat("black"))                     # thin black tie
    sphere(0.14, (0, 0, 0.9), mat("black"), segs=12, rings=8, scale=(1, 1, 0.7))
    cyl(0.2, 0.02, (0, 0, 0.87), mat("black"), verts=16)
    for cy in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.045, minor_radius=0.01, location=(0.15, cy * 0.055, 0.78),
                                         rotation=(0, math.pi / 2, 0))
        assign(bpy.context.active_object, mat("black"))
    box((0.012, 0.03, 0.01), (0.152, 0, 0.785), mat("black"))                  # bridge
    mouth("flat")
    # stopwatch in the right hand
    cyl(0.07, 0.03, (0.1, 0.24, 0.3), mat("brass", metal=0.8, rough=0.3), verts=16, rot=(0, math.pi / 2, 0))
    cyl(0.058, 0.032, (0.103, 0.24, 0.3), mat("cream"), verts=16, rot=(0, math.pi / 2, 0))
    box((0.04, 0.005, 0.04), (0.12, 0.24, 0.32), mat("black"))
    cyl(0.015, 0.03, (0.1, 0.24, 0.385), mat("brass", metal=0.8, rough=0.3), verts=8)
    export("inspector_perfectionist", smooth=None)


def build_veteran():
    reset(fine=True)
    inspector_body("wood_dark", "kraft", skin="skin2")
    sphere(0.16, (0.02, 0, 0.86), mat("grey_suit"), segs=12, rings=6, scale=(1.1, 1, 0.45))
    box((0.1, 0.22, 0.02), (0.15, 0, 0.87), mat("grey_suit"))
    sphere(0.08, (0.12, 0, 0.69), mat("grey_hair"), segs=8, rings=6, scale=(0.6, 1.4, 0.6))
    cyl(0.04, 0.08, (0.1, -0.25, 0.3), mat("white"), verts=10)
    export("inspector_veteran", smooth=None)



def build_manager():
    # The Department Manager: navy suit, red tie, handheld parcel scanner.
    reset(fine=True)
    inspector_body("navy", "navy")
    box((0.02, 0.1, 0.12), (0.135, 0, 0.58), mat("white"))                     # shirt collar
    box((0.022, 0.055, 0.24), (0.138, 0, 0.46), mat("seal_red"))               # red tie
    box((0.024, 0.07, 0.04), (0.14, 0, 0.58), mat("seal_red"))                 # knot
    sphere(0.04, (0.0, 0.13, 0.78), mat("grey_hair"), segs=6, rings=4)
    sphere(0.04, (0.0, -0.13, 0.78), mat("grey_hair"), segs=6, rings=4)
    mouth("smile")
    # parcel scanner: grip in the hand, head pointing forward, red window
    box((0.05, 0.05, 0.14), (0.08, -0.25, 0.3), mat("steel_dark"))
    box((0.16, 0.08, 0.07), (0.13, -0.25, 0.38), mat("steel_dark"), bevel=0.015)
    box((0.01, 0.06, 0.04), (0.215, -0.25, 0.38), mat("seal_red", emit=2.5))
    box((0.04, 0.05, 0.01), (0.12, -0.25, 0.418), mat("led", emit=1.5))
    export("inspector_manager", smooth=None)


def build_chief_algorithm():
    # The Chief Inspector: tall braided hat, gold epaulettes, white coat.
    reset(fine=True)
    inspector_body("white", "brass")
    cyl(0.15, 0.2, (0, 0, 0.95), mat("white"), verts=14)
    cyl(0.155, 0.04, (0, 0, 0.88), mat("brass", metal=0.8, rough=0.3), verts=14)
    box((0.14, 0.26, 0.02), (0.14, 0, 0.87), mat("black"))
    for cy in (-1, 1):
        box((0.1, 0.08, 0.03), (0, cy * 0.19, 0.64), mat("brass", metal=0.8, rough=0.3))
        for k in range(4):                                                     # epaulette fringe
            smooth_sides(cyl(0.008, 0.05, (-0.035 + k * 0.023, cy * 0.23, 0.61), mat("brass", metal=0.8, rough=0.3), verts=6))
        for z in (0.38, 0.48):                                                 # double row of brass buttons
            sphere(0.014, (0.132, cy * 0.06, z), mat("brass", metal=0.8, rough=0.3), segs=8, rings=5)
    sphere(0.03, (0.15, 0, 0.92), mat("brass", metal=0.8, rough=0.3), segs=10, rings=6, scale=(0.4, 1, 1))  # cap badge
    for i, col in enumerate(("seal_red", "medal_blue", "green")):                 # medal ribbons
        box((0.012, 0.03, 0.035), (0.134, -0.09 + i * 0.032, 0.56), mat(col))
        sphere(0.012, (0.138, -0.09 + i * 0.032, 0.53), mat("brass", metal=0.8, rough=0.3), segs=8, rings=5)
    clipboard()
    export("inspector_chief", smooth=None)

    # The Algorithm: a polite filing-cabinet robot with an LED visor.
    reset(fine=True)
    cyl(0.2, 0.08, (0, 0, 0.04), mat("steel_dark"), verts=16)
    cyl(0.17, 0.14, (0, 0, 0.13), mat("brass", metal=0.7, rough=0.3), verts=16)
    box((0.3, 0.34, 0.5), (0, 0, 0.45), mat("steel", metal=0.5, rough=0.4), bevel=0.03)
    for z in (0.32, 0.5):
        box((0.02, 0.24, 0.12), (0.155, 0, z), mat("steel_dark"))
        box((0.03, 0.08, 0.02), (0.165, 0, z + 0.02), mat("chrome", metal=0.9))
    box((0.26, 0.3, 0.22), (0, 0, 0.83), mat("steel_dark"), bevel=0.03)
    box((0.02, 0.24, 0.06), (0.135, 0, 0.85), mat("led", emit=3.0))
    for cy in (-1, 1):                                                          # vents and rivets
        for z in (0.3, 0.38, 0.46, 0.54):
            box((0.16, 0.01, 0.02), (0, cy * 0.172, z), mat("steel_dark"))
        for x in (-0.12, 0.12):
            sphere(0.012, (x, cy * 0.172, 0.66), mat("chrome", metal=0.9), segs=6, rings=4)
    box((0.02, 0.1, 0.03), (0.135, 0, 0.77), mat("steel"))                     # speaker grille
    cyl(0.01, 0.16, (0, 0, 1.02), mat("steel_dark"), verts=6)
    sphere(0.03, (0, 0, 1.11), mat("seal_red", emit=2.0), segs=8, rings=6)
    export("inspector_algorithm", smooth=None)


def build_dog():
    # Biscuit the beagle: tan and white with a black saddle, long ears, tiny hi-vis vest.
    reset(fine=True)
    cyl(0.2, 0.06, (0, 0, 0.03), mat("steel_dark"), verts=16)                              # base disc
    box((0.44, 0.2, 0.18), (-0.02, 0, 0.3), mat("tan"), bevel=0.06)                          # body
    box((0.3, 0.205, 0.08), (-0.06, 0, 0.36), mat("dog_black"), bevel=0.03)                   # saddle
    box((0.2, 0.17, 0.1), (0.06, 0, 0.25), mat("cream"), bevel=0.04)                          # white chest
    box((0.2, 0.215, 0.12), (0.04, 0, 0.34), mat("hivis", rough=0.45), bevel=0.03)            # vest
    box((0.205, 0.22, 0.025), (0.04, 0, 0.33), mat("silver", metal=0.6, rough=0.25))
    for lx in (-0.16, 0.12):
        for ly in (-0.07, 0.07):
            cyl(0.035, 0.2, (lx, ly, 0.12), mat("cream" if lx > 0 else "tan"), verts=8)  # legs
            sphere(0.04, (lx + 0.01, ly, 0.035), mat("cream"), segs=8, rings=4, scale=(1.2, 1, 0.6))
    box((0.2, 0.17, 0.17), (0.25, 0, 0.45), mat("tan"), bevel=0.05)                           # head
    box((0.06, 0.04, 0.16), (0.3, 0, 0.47), mat("cream"))                                      # white blaze
    box((0.13, 0.11, 0.09), (0.38, 0, 0.42), mat("cream"), bevel=0.03)                         # snout
    sphere(0.032, (0.45, 0, 0.445), mat("black"), segs=10, rings=6, smooth=True)              # nose
    box((0.04, 0.18, 0.04), (0.17, 0, 0.4), mat("seal_red"), bevel=0.01)                       # collar
    smooth_sides(cyl(0.025, 0.01, (0.2, 0, 0.36), mat("brass", metal=0.8, rough=0.3), verts=12, rot=(0, math.pi / 2, 0)))  # name tag
    for cy in (-1, 1):
        sphere(0.022, (0.34, cy * 0.05, 0.5), mat("black"), segs=6, rings=4)                   # eyes
        box((0.1, 0.03, 0.22), (0.21, cy * 0.1, 0.39), mat("wood_dark"), bevel=0.02)           # long floppy ears
    cyl(0.03, 0.14, (-0.26, 0, 0.43), mat("tan"), verts=8, rot=(0, -0.5, 0))                 # tail up
    sphere(0.035, (-0.295, 0, 0.495), mat("cream"), segs=8, rings=4)                           # white tip
    export("inspector_dog", smooth=None)


def spin(o, euler, pivot=None):
    """Rotate a part's mesh about its own centre (parts have their position baked in)."""
    from mathutils import Euler, Matrix, Vector
    vs = [v.co for v in o.data.vertices]
    if pivot is None:
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        pivot = (lo + hi) / 2
    pivot = Vector(pivot)
    o.data.transform(Matrix.Translation(pivot) @ Euler(euler).to_matrix().to_4x4() @ Matrix.Translation(-pivot))
    return o


def text(body, size, loc, material, rot=(math.pi / 2, 0, 0), extrude=0.01, align="CENTER"):
    """Flat lettering, converted to a mesh. Default faces -Y (towards the camera side)."""
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.active_object
    t.data.body = body
    t.data.size = size
    t.data.extrude = extrude
    t.data.align_x = align
    t.data.align_y = "CENTER"
    bpy.ops.object.convert(target="MESH")
    return assign(bpy.context.active_object, material)


def build_warehouse():
    """Brick depot warehouse: three numbered roller-door bays, lamps, downpipes, corrugated roof.
    Front faces -Y (Godot +Z); origin at the middle of the front wall, on the ground."""
    reset(fine=True)
    W, D, H = 17.0, 5.0, 3.6
    box((W, D, H), (0, D / 2, H / 2), mat("brick", rough=0.95))
    for k in range(int(H / 0.25)):                                       # brick courses
        z = 0.25 + k * 0.25
        box((W + 0.02, 0.02, 0.025), (0, -0.002, z), mat("mortar", rough=0.95))
    box((W + 0.3, 0.3, 0.3), (0, 0.0, H + 0.05), mat("brick_dark"))      # parapet
    box((W + 0.1, 0.12, 0.5), (0, -0.04, 0.25), mat("brick_dark"))       # plinth
    for i in range(int(W / 0.5)):                                         # corrugated roof, sloping back
        x = -W / 2 + 0.25 + i * 0.5
        o = spin(box((0.26, D + 0.4, 0.06), (x, D / 2, H + 0.45), mat("roof", rough=0.5, metal=0.5)), (-0.18, 0, 0))
        o = spin(box((0.26, D + 0.4, 0.04), (x + 0.25, D / 2, H + 0.42), mat("roof", rough=0.5, metal=0.5)), (-0.18, 0, 0))
    for n, x in ((1, -5.0), (2, 0.0), (3, 5.0)):
        box((3.4, 0.2, 2.9), (x, -0.06, 1.45), mat("steel_dark"))         # door frame
        box((3.0, 0.1, 2.7), (x, -0.1, 1.35), mat("door_grey", rough=0.5, metal=0.4))
        for k in range(14):                                               # slats
            box((3.0, 0.03, 0.03), (x, -0.16, 0.15 + k * 0.19), mat("roof"))
        box((3.0, 0.08, 0.3), (x, -0.13, 2.85), mat("steel_dark"))       # roller box
        box((3.6, 0.15, 0.12), (x, -0.08, 0.06), mat("yellow_paint"))     # kerb paint
        # yellow bay number board
        box((0.7, 0.06, 0.7), (x, -0.2, 3.25), mat("yellow_paint"))
        text(str(n), 0.6, (x, -0.24, 3.25), mat("black"))
        # wall lamp over each bay
        box((0.5, 0.3, 0.12), (x + 1.9, -0.18, 3.1), mat("steel_dark"))
        box((0.42, 0.06, 0.06), (x + 1.9, -0.33, 3.04), mat("window", emit=3.0))
        # buffers
        for s in (-1, 1):
            box((0.25, 0.2, 0.45), (x + s * 1.85, -0.12, 0.6), mat("rubber"))
    for x in (-7.8, -2.5, 2.5, 7.8):                                       # downpipes
        cyl(0.07, H, (x, -0.1, H / 2), mat("black"), verts=8)
        box((0.25, 0.2, 0.15), (x, -0.08, H - 0.05), mat("black"))
    for x in (-7.2, 7.2):                                                  # lit windows high up
        box((1.0, 0.08, 0.7), (x, -0.04, 2.6), mat("window", emit=1.5))
        for k in range(3):
            box((0.03, 0.1, 0.7), (x - 0.33 + k * 0.33, -0.05, 2.6), mat("steel_dark"))
    # depot sign
    box((6.0, 0.1, 0.55), (0, -0.12, 3.95), mat("navy"))
    text("MINISTRY OF CONTAINERS · DEPOT 7", 0.32, (0, -0.18, 3.95), mat("white"))
    export("warehouse", smooth=None)


def build_tea_hut():
    """Green tea hut with a serving hatch, a TEA · 50p sign and a steaming urn. Front faces -Y."""
    reset(fine=True)
    box((2.0, 1.6, 2.0), (0, 0.8, 1.0), mat("hut_green", rough=0.7))
    for k in range(10):                                                    # boards
        box((2.02, 0.02, 0.02), (0, -0.002, 0.15 + k * 0.2), mat("green"))
    o = spin(box((2.4, 2.0, 0.1), (0, 0.8, 2.15), mat("roof", rough=0.5, metal=0.4)), (-0.12, 0, 0))
    box((1.2, 0.1, 0.6), (0.1, -0.02, 1.25), mat("window", emit=1.2))      # hatch, lit inside
    box((1.4, 0.35, 0.06), (0.1, -0.15, 0.95), mat("wood"))                # counter
    o = spin(box((1.4, 0.06, 0.5), (0.1, -0.25, 1.7), mat("cab_red")), (0.6, 0, 0))   # awning
    for k in range(4):
        o = spin(box((0.17, 0.065, 0.5), (-0.42 + k * 0.35, -0.255, 1.7), mat("white")), (0.6, 0, 0))
    box((1.3, 0.06, 0.4), (0.1, -0.06, 2.45), mat("cream"))                # sign board
    text("TEA · 50p", 0.26, (0.1, -0.1, 2.45), mat("cab_red"))
    cyl(0.13, 0.32, (-0.25, -0.1, 1.14), mat("chrome", metal=0.9, rough=0.2), verts=16)   # urn
    cyl(0.05, 0.08, (0.15, -0.15, 1.02), mat("white"), verts=12)          # mugs
    cyl(0.05, 0.08, (0.35, -0.12, 1.02), mat("cab_red"), verts=12)
    box((0.5, 0.3, 0.8), (-0.75, -0.2, 0.4), mat("wood_dark"))             # crate of milk by the door
    for k in range(3):
        cyl(0.05, 0.22, (-0.9 + k * 0.15, -0.2, 0.91), mat("white"), verts=10)
    box((0.9, 0.1, 1.6), (-0.65, -0.01, 0.8), mat("wood_dark"))             # door
    export("tea_hut", smooth=None)


BUILDERS = [build_crate, build_pallet, build_parcel, build_crystal, build_wheels, build_arrow_sign, build_clock,
            build_floor_tile, build_wall_segment, build_wall_post, build_door, build_seal_pad, build_conveyor,
            build_turntable, build_plate, build_gate, build_gate_frame, build_deck, build_pad, build_cab,
            build_trailer_wheels, build_cone, build_bollard, build_dock, build_lamp, build_stack, build_forklift,
            build_rookie, build_jobsworth, build_perfectionist, build_veteran, build_manager, build_chief_algorithm,
            build_dog, build_warehouse, build_tea_hut]

def tube(pts, radii, mat, ring=10, cap=True, sz=1.0, smooth=True):
    """Smooth swept tube through grid points (x, y, z), radius per point.

    sz squashes the tube vertically (along the frame's 'up' normal)."""
    from mathutils import Vector
    P = [Vector((p[0], -p[1], p[2])) for p in pts]
    n = len(P)
    if isinstance(radii, (int, float)):
        radii = [radii] * n
    big = max(radii) * max(1.0, sz)
    ring = min(ring, 5 if big < 0.008 else 8 if big < 0.03 else 14 if big < 0.08 else ring)
    bm = bmesh.new()
    rings = []
    nrm = None
    for i in range(n):
        t = P[min(n - 1, i + 1)] - P[max(0, i - 1)]
        if t.length < 1e-9:
            t = Vector((1, 0, 0))
        t.normalize()
        if nrm is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            nrm = (ref - t * ref.dot(t)).normalized()
        else:
            nrm = (nrm - t * nrm.dot(t)).normalized()
        b = t.cross(nrm)
        r = max(radii[i], 0.0008)
        rings.append([bm.verts.new(P[i] + (nrm * math.cos(a) * sz + b * math.sin(a)) * r)
                      for a in [k * math.tau / ring for k in range(ring)]])
    for i in range(n - 1):
        for k in range(ring):
            bm.faces.new([rings[i][k], rings[i][(k + 1) % ring], rings[i + 1][(k + 1) % ring], rings[i + 1][k]])
    if cap and n > 1:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("tube")
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new("tube", mesh)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    for f in o.data.polygons:
        f.use_smooth = smooth
    return o


def sweep(pts, profile, mat, closed=True, caps=True, bank=0.0, sharp=40):
    """Loft a 2D cross-section smoothly along a 3D grid path (x, y, z).

    profile: [(u, v)] with u to the left of travel and v up, or a callable
    f(i, t) giving such a list (same length every time) for tapering shapes.
    bank: radians (float or per-point list) rolling the section about the path.
    Edges sharper than `sharp` degrees stay crisp, the rest shade smooth."""
    from mathutils import Vector, Matrix
    P = [Vector((p[0], -p[1], p[2])) for p in pts]
    n = len(P)
    if n < 2:
        return None
    banks = bank if isinstance(bank, (list, tuple)) else [bank] * n
    bm = bmesh.new()
    rings = []
    for i in range(n):
        t = P[min(n - 1, i + 1)] - P[max(0, i - 1)]
        if t.length < 1e-9:
            t = Vector((1, 0, 0))
        t.normalize()
        h = Vector((t.x, t.y, 0))
        if h.length < 1e-6:
            h = Vector((1, 0, 0))
        lat = Vector((h.y, -h.x, 0)).normalized()     # left of travel, as _lateral
        up = (Vector((0, 0, 1)) - t * t.z).normalized()
        if banks[i]:
            R = Matrix.Rotation(banks[i], 3, t)
            lat, up = R @ lat, R @ up
        prof = profile(i, i / max(1, n - 1)) if callable(profile) else profile
        rings.append([bm.verts.new(P[i] + lat * u + up * v) for u, v in prof])
    m = len(rings[0])
    for i in range(n - 1):
        for k in range(m if closed else m - 1):
            k2 = (k + 1) % m
            bm.faces.new([rings[i][k], rings[i + 1][k], rings[i + 1][k2], rings[i][k2]])
    if caps and closed:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if closed and not caps:                       # open-ended tube: make sure faces point outwards
        score = 0.0
        for i, f in enumerate(bm.faces):
            ring = rings[min(n - 1, i // m)]
            c = sum((v.co for v in ring), Vector()) / m
            score += f.normal.dot(f.calc_center_median() - c)
        if score < 0:
            for f in bm.faces:
                f.normal_flip()
    mesh = bpy.data.meshes.new("sweep")
    bm.to_mesh(mesh)
    bm.free()
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(sharp))
    o = bpy.data.objects.new("sweep", mesh)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


def rect_prof(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def trough_prof(w, depth, wall=0.025, seg=10, flat=0.0):
    """Closed U-channel section: half-pipe of inner radius `w` (plus flat floor), open at the top."""
    outer, inner = [], []
    for k in range(seg + 1):
        a = math.pi * k / seg
        u = -math.cos(a) * w
        du = (flat / 2) * (1 if u > 0 else -1 if u < 0 else 0)
        v = depth - math.sin(a) * depth
        outer.append((u * (w + wall) / w + du, v - wall * math.sin(a)))
        inner.append((u + du, v))
    return outer + list(reversed(inner))


def smooth_path(ctrl, n=40):
    """Catmull-Rom through control points."""
    pts = []
    P = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    segs = len(ctrl) - 1
    for s in range(segs):
        p0, p1, p2, p3 = P[s], P[s + 1], P[s + 2], P[s + 3]
        k = max(2, n // segs)
        for i in range(k):
            t = i / k
            t2, t3 = t * t, t * t * t
            pts.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(len(p1))))
    pts.append(tuple(ctrl[-1]))
    return pts



def circle_prof(cu, cv, r, n=10):
    """Small round section centred at (cu, cv) for rims and rails."""
    return [(cu + math.cos(k * math.tau / n) * r, cv + math.sin(k * math.tau / n) * r) for k in range(n)]


if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for b in BUILDERS:
        if not only or b.__name__ in only:
            b()
