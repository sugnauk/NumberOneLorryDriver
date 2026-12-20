"""Natural-history museum: a mounted dinosaur skeleton for every footprint.

Bones are swept tubes (vertebrae, ribs, limb bones with knobbly ends, claws),
skulls are lofted with sockets, fenestrae and teeth, on a slate museum plinth
cut to the footprint. Same grid conventions as build_cargo.py.

    python tools/blender/build_museum.py            # every skeleton
    python tools/blender/build_museum.py -- raptor  # just some
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from build_cargo import M, ba, gbox, gcyl, gsph, gprism, spin, move, _mats, OUT  # noqa: E402
from build_cargo_extra import tube, cone_to, corner_path, smooth_path  # noqa: E402

FLOOR = 0.065


def BONE():
    return M("#e8dcbc", 0.7)


def BONE2():
    return M("#d4c294", 0.75)


def DARK():
    return M("#3a3024", 0.9)


def STEELM():
    return M("#3a3d44", 0.35, 0.7)


# ---------------------------------------------------------------------------
# Vector helpers (grid space: x right, y down, z up)
# ---------------------------------------------------------------------------

def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def mul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def norm(a):
    L = math.sqrt(a[0] ** 2 + a[1] ** 2 + a[2] ** 2) or 1.0
    return (a[0] / L, a[1] / L, a[2] / L)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def mix(*terms):
    out = (0.0, 0.0, 0.0)
    for v, s in terms:
        out = add(out, mul(v, s))
    return out


UP = (0.0, 0.0, 1.0)


def frame(pts, i):
    """Tangent (toward the head), horizontal side, and local up at point i."""
    n = len(pts)
    T = norm(sub(pts[min(n - 1, i + 1)], pts[max(0, i - 1)]))
    S = norm(cross(T, UP)) if abs(T[2]) < 0.95 else (0.0, 1.0, 0.0)
    U = norm(cross(S, T))
    if U[2] < 0:
        U = mul(U, -1)
    return T, S, U


def with_z(pts2, zf):
    n = len(pts2)
    return [(p[0], p[1], zf(i / (n - 1))) for i, p in enumerate(pts2)]


# ---------------------------------------------------------------------------
# Bones
# ---------------------------------------------------------------------------

def bone(a, b, r, mat=None, knob=1.35):
    """Long bone: slim shaft, swollen ends."""
    m = mat or BONE()
    r *= 1.45
    tube([a, lerp(a, b, 0.2), lerp(a, b, 0.5), lerp(a, b, 0.8), b],
         [r * 1.1, r * 0.8, r * 0.7, r * 0.8, r * 1.1], m, ring=10)
    for p in (a, b):
        gsph(p[0], p[1], p[2], r * knob, m)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def claw(p, d, L, r, curl=0.4, mat=None):
    """Curved, tapering claw from p along direction d, curling downward."""
    m = mat or M("#b8a47a", 0.5)
    r *= 1.4
    q1 = add(p, mul(d, L * 0.5))
    q2 = add(add(p, mul(d, L * 0.85)), (0, 0, -L * curl * 0.5))
    q3 = add(add(p, mul(d, L)), (0, 0, -L * curl))
    tube([p, q1, q2, q3], [r, r * 0.75, r * 0.4, 0.0008], m, ring=8)


def flat_dir(d, ang):
    c, s = math.cos(ang), math.sin(ang)
    return norm((d[0] * c - d[1] * s, d[0] * s + d[1] * c, 0.0))


def foot(ankle, fwd, toes=3, toe_len=0.07, r=0.009, claw_len=0.03, sickle=False, spread=0.45):
    f = (fwd[0], fwd[1], 0.0)
    base = (ankle[0], ankle[1], FLOOR + r)
    for k in range(toes):
        a = (k - (toes - 1) / 2) * spread
        d = flat_dir(f, a)
        L = toe_len * (1.0 if k == (toes - 1) // 2 else 0.8)
        mid = add(base, mul(d, L * 0.5))
        tip = add(base, mul(d, L))
        bone(base, mid, r * 0.8)
        bone(mid, tip, r * 0.7)
        if sickle and k == 0:
            claw(add(mid, (0, 0, r * 2)), norm(add(mul(d, 0.6), (0, 0, 0.8))), claw_len * 1.8, r * 1.1, curl=-0.2)
        else:
            claw(tip, d, claw_len, r * 0.8)


def leg(hip, fwd, kind="biped", r=0.018, toes=3, sickle=False, claw_len=0.03, toe_len=0.07, side=None):
    """Hind or fore limb from a hip/shoulder socket to the floor."""
    H = hip[2] - FLOOR
    f = (fwd[0], fwd[1], 0.0)
    if kind == "biped":
        knee = add(hip, mix((f, 0.2 * H), (UP, -0.45 * H)))
        ankle = add(knee, mix((f, -0.2 * H), (UP, -0.33 * H)))
        bone(hip, knee, r)
        bone(knee, ankle, r * 0.85)
        meta = (ankle[0] + f[0] * 0.06 * H, ankle[1] + f[1] * 0.06 * H, FLOOR + r)
        bone(ankle, meta, r * 0.7)
        foot(meta, f, toes, toe_len, r * 0.7, claw_len, sickle)
    elif kind == "column":
        knee = add(hip, mix((f, 0.03 * H), (UP, -0.5 * H)))
        ankle = add(knee, mix((f, -0.02 * H), (UP, -0.42 * H)))
        bone(hip, knee, r)
        bone(knee, ankle, r * 0.9)
        foot((ankle[0], ankle[1], FLOOR), f, toes, toe_len, r * 0.6, claw_len * 0.6, spread=0.35)
    else:                                                                    # sprawl
        sd = side or (0.0, 1.0, 0.0)
        knee = add(hip, mix((sd, 0.11), (UP, -0.25 * H), (f, 0.02)))
        ankle = add(knee, mix((sd, 0.03), (UP, -0.65 * H)))
        bone(hip, knee, r)
        bone(knee, ankle, r * 0.85)
        foot((ankle[0], ankle[1], FLOOR), f, toes + 2, toe_len * 0.8, r * 0.55, claw_len * 0.8, spread=0.35)


def arm(shoulder, fwd, L=0.12, r=0.01, fingers=3, side=(0, 1, 0)):
    f = (fwd[0], fwd[1], 0.0)
    elbow = add(shoulder, mix((f, L * 0.3), (UP, -L * 0.45), (side, L * 0.15)))
    wrist = add(elbow, mix((f, L * 0.45), (UP, -L * 0.15)))
    bone(shoulder, elbow, r)
    bone(elbow, wrist, r * 0.85)
    for k in range(fingers):
        d = norm(add(flat_dir(f, (k - (fingers - 1) / 2) * 0.35), (0, 0, -0.5)))
        tip = add(wrist, mul(d, L * 0.3))
        bone(wrist, tip, r * 0.5)
        claw(tip, d, L * 0.18, r * 0.5)


def girdle(p, T, S, U, L, H, thick=0.018, mat=None):
    """Hip (ilium) or shoulder blade: a thin vertical plate along the spine."""
    m = mat or BONE2()
    for s in (-1, 1):
        c = add(p, mul(S, s * thick * 2.5))
        tube([add(c, mix((T, -L), (U, -H * 0.1))), add(c, mul(U, H * 0.25)), add(c, mix((T, L), (U, -H * 0.1)))],
             [thick, thick, thick], m, ring=10, sz=H / thick * 0.5)


def spine(pts, rad, spine_h, ribs=None, rib_len=None, sail_mat=None, chevrons=True):
    """Vertebral column along pts (tail -> head) with spines, processes and ribs."""
    n = len(pts)
    total = sum(math.dist(pts[i], pts[i + 1]) for i in range(n - 1))
    step = total / (n - 1)
    for i in range(n):
        t = i / (n - 1)
        p = pts[i]
        T, S, U = frame(pts, i)
        r = rad(t) * 1.6
        L = step * 0.38
        mat = BONE() if i % 2 else BONE2()
        tube([add(p, mul(T, -L)), add(p, mul(T, L))], [r * 0.95, r * 0.95], mat, ring=10)  # centrum
        tube([add(p, mul(T, L)), add(p, mul(T, L * 1.3))], [r * 0.8, r * 0.8], DARK(), ring=10)   # disc
        h = spine_h(t)
        if h > 0.004:
            top = add(p, mix((U, h + r), (T, -h * 0.25)))
            m = sail_mat or BONE()
            tube([add(p, mul(U, r * 0.5)), lerp(add(p, mul(U, r)), top, 0.5), top],
                 [r * 0.45, r * 0.3, r * 0.22], m, ring=8)
        for s in (-1, 1):                                                    # transverse processes
            tube([p, add(p, mix((S, s * r * 2.0), (U, r * 0.4)))], [r * 0.35, r * 0.15], mat, ring=6)
        if chevrons and t < 0.3 and i % 2 == 0 and r > 0.008:                 # tail chevrons
            tube([add(p, mul(U, -r)), add(p, mix((U, -r * 2.6), (T, -r)))], [r * 0.35, r * 0.15], mat, ring=6)
        if ribs and ribs[0] <= t <= ribs[1] and i % 2 == 0:
            R = rib_len(t)
            for s in (-1, 1):
                a = add(p, mul(S, s * r * 1.1))
                q = [a,
                     add(p, mix((S, s * R * 0.75), (U, R * 0.08))),
                     add(p, mix((S, s * R * 0.98), (U, -R * 0.45))),
                     add(p, mix((S, s * R * 0.78), (U, -R * 0.95), (T, -R * 0.08))),
                     add(p, mix((S, s * R * 0.4), (U, -R * 1.18), (T, -R * 0.12)))]
                tube(q, [r * 0.42, r * 0.4, r * 0.34, r * 0.26, r * 0.15], BONE(), ring=7)


def skull(base, d, L, W, H, jaw=0.18, teeth=8, tooth=0.03, mat=None, snout_lift=0.0, crest=None):
    """Lofted skull from the back (base) toward the snout tip along horizontal d."""
    m = mat or BONE()
    W, H, tooth = W * 1.3, H * 1.3, tooth * 1.2
    d = norm((d[0], d[1], 0.0))
    S = norm(cross(d, UP))
    ks = (0.0, 0.18, 0.4, 0.62, 0.82, 0.95, 1.0)
    rs = (0.7, 1.0, 0.92, 0.7, 0.52, 0.4, 0.12)
    pts = [add(base, mix((d, L * k), (UP, snout_lift * k))) for k in ks]
    tube(pts, [W * r for r in rs], m, ring=16, sz=H / W)
    tube([add(base, mul(UP, H * 0.55)), add(base, mix((d, L * 0.5), (UP, H * 0.55)))],
         [W * 0.25, W * 0.12], BONE2(), ring=8)                               # skull ridge
    for s in (-1, 1):
        e = add(base, mix((d, L * 0.24), (S, s * W * 0.72), (UP, H * 0.28)))
        gsph(e[0], e[1], e[2], W * 0.3, DARK())                               # orbit
        f = add(base, mix((d, L * 0.5), (S, s * W * 0.68), (UP, H * 0.05)))
        gsph(f[0], f[1], f[2], W * 0.26, DARK(), (1.3, 1.3, 0.8))              # fenestra
        q = add(base, mix((d, L * 0.06), (S, s * W * 0.55), (UP, -H * 0.15)))
        gsph(q[0], q[1], q[2], W * 0.28, DARK(), (1, 1, 1.2))                  # temporal opening
        nst = add(base, mix((d, L * 0.88), (S, s * W * 0.28), (UP, H * 0.25 + snout_lift * 0.88)))
        gsph(nst[0], nst[1], nst[2], W * 0.1, DARK())
    # lower jaw hinged at the back, opened by `jaw`
    hinge = add(base, mix((d, L * 0.05), (UP, -H * 0.55)))
    jp = [add(hinge, mix((d, L * k * 0.95), (UP, -L * k * jaw))) for k in (0.0, 0.3, 0.6, 0.85, 1.0)]
    for s in (-1, 1):
        tube([add(p, mul(S, s * W * (0.55 - 0.3 * k))) for p, k in zip(jp, (0, .3, .6, .85, 1))],
             [W * 0.22, W * 0.2, W * 0.15, W * 0.1, W * 0.06], m, ring=8, sz=1.6)
    if teeth:
        for k in range(teeth):
            u = 0.35 + 0.6 * k / max(1, teeth - 1)
            for s in (-1, 1):
                w = W * (0.62 - 0.35 * u)
                top = add(base, mix((d, L * u), (S, s * w), (UP, -H * 0.55 + snout_lift * u)))
                cone_to(top, add(top, (0, 0, -tooth)), tooth * 0.25, M("#f4ecd8", 0.4))
                jp_k = lerp(jp[0], jp[-1], u)
                bot = add(jp_k, mix((S, s * W * (0.55 - 0.3 * u)), (UP, W * 0.15)))
                cone_to(bot, add(bot, (0, 0, tooth * 0.8)), tooth * 0.22, M("#f4ecd8", 0.4))
    if crest:
        crest(base, d, S, L, W, H)


def plinth(cells, plaque=None):
    """Slate museum base cut to the footprint, sand top with inset edges, brass trim."""
    S = set(cells)
    for x, y in cells:
        e = [0.5 if n in S else 0.45 for n in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))]
        gbox(x - e[0], y - e[2], x + e[1], y + e[3], 0.0, 0.05, M("#3a3d44", 0.55))
        l, r, u, d = [v - 0.04 if v < 0.5 else 0.5 for v in e]
        gbox(x - l, y - u, x + r, y + d, 0.05, 0.06, M("#c8b48a", 0.95))
        for k in range(4):                                                   # scattered gravel
            gx = x - 0.3 + ((k * 37 + x * 13 + y * 7) % 60) / 100
            gy = y - 0.3 + ((k * 53 + x * 11 + y * 17) % 60) / 100
            gsph(gx, gy, 0.06, 0.018, M("#a8946a", 0.95), (1.2, 1, 0.5))
        for (dx, dy), has in (((-1, 0), (x - 1, y) in S), ((1, 0), (x + 1, y) in S),
                              ((0, -1), (x, y - 1) in S), ((0, 1), (x, y + 1) in S)):
            if not has:                                                      # brass edge strip
                if dx:
                    gbox(x + dx * 0.45 - 0.01, y - 0.45, x + dx * 0.45 + 0.01, y + 0.45, 0.04, 0.062,
                         M("#d4a640", 0.3, 0.85))
                else:
                    gbox(x - 0.45, y + dy * 0.45 - 0.01, x + 0.45, y + dy * 0.45 + 0.01, 0.04, 0.062,
                         M("#d4a640", 0.3, 0.85))
    if plaque:
        x, y, ang = plaque
        o = gbox(x - 0.12, y - 0.04, x + 0.12, y + 0.04, 0.06, 0.08, M("#d4a640", 0.3, 0.85))
        spin(o, (0.35, 0, -ang))
        o = gbox(x - 0.09, y - 0.02, x + 0.09, y + 0.0, 0.08, 0.082, M("#2a2622"))
        spin(o, (0.35, 0, -ang))


def rods(pts, ts):
    """Steel armature rods from the plinth up to the skeleton."""
    n = len(pts)
    for t in ts:
        p = pts[int(t * (n - 1))]
        gcyl(p[0], p[1], 0.04, 0.06, 0.075, STEELM(), 16)
        gcyl(p[0], p[1], 0.008, 0.06, p[2] - 0.02, STEELM(), 8)
        tube([(p[0] - 0.03, p[1], p[2] - 0.03), (p[0], p[1], p[2] - 0.01), (p[0] + 0.03, p[1], p[2] - 0.03)],
             0.006, STEELM(), ring=6)


def at(pts, t):
    i = int(t * (len(pts) - 1))
    return pts[i], frame(pts, i)


def plate(p, T, h, w, mat, th=0.007):
    """Kite-shaped dorsal plate standing on the spine, facing sideways."""
    ang = math.atan2(T[1], T[0])
    o = gprism([(-w * 0.5, 0), (-w * 0.55, -h * 0.5), (-w * 0.1, -h), (w * 0.35, -h * 0.6), (w * 0.5, 0)], -th, th, mat)
    spin(o, (math.pi / 2, 0, 0), (0, 0, 0))
    spin(o, (0, 0, -ang), (0, 0, 0))
    move(o, (p[0], -p[1], p[2]))
    for k in range(3):                                                       # grooves
        o = gprism([(-w * 0.3 + k * w * 0.25, -h * 0.1), (-w * 0.28 + k * w * 0.25, -h * 0.1),
                    (-w * 0.1 + k * w * 0.1, -h * 0.8), (-w * 0.12 + k * w * 0.1, -h * 0.8)], -th - 0.001, th + 0.001,
                   M("#c4b080", 0.8))
        spin(o, (math.pi / 2, 0, 0), (0, 0, 0))
        spin(o, (0, 0, -ang), (0, 0, 0))
        move(o, (p[0], -p[1], p[2]))


# ---------------------------------------------------------------------------
# Skeletons
# ---------------------------------------------------------------------------

def trex_skull():
    """T. rex skull on a stand, jaws open, a row of serrated teeth."""
    plinth([(0, 0)], plaque=(0.25, 0.33, 0.0))
    gcyl(0.0, 0.0, 0.03, 0.06, 0.26, STEELM(), 12)
    gbox(-0.15, -0.04, 0.15, 0.04, 0.24, 0.27, STEELM())
    skull((-0.36, 0.0, 0.4), (1, 0, 0), 0.8, 0.17, 0.19, jaw=0.32, teeth=9, tooth=0.05, snout_lift=-0.05)
    for s in (-1, 1):                                                        # brow horns
        gsph(-0.12, s * 0.12, 0.56, 0.035, BONE2(), (1.4, 1, 0.8))
    for k in range(3):                                                       # atlas vertebrae behind
        x = -0.4 - k * 0.0
        tube([(-0.38 - k * 0.0, 0.0, 0.32 - k * 0.04), (-0.43, 0.0, 0.3 - k * 0.04)], 0.035 - k * 0.006, BONE2())


def raptor():
    """Raptor skeleton, sickle claws raised, stiff tail on a two-cell plinth."""
    plinth([(0, 0), (1, 0)], plaque=(-0.2, 0.32, 0.0))
    pts = smooth_path([(-0.42, 0.0, 0.32), (0.0, 0.0, 0.34), (0.35, 0.0, 0.36), (0.75, 0.0, 0.38),
                       (0.98, 0.0, 0.48), (1.04, 0.0, 0.54)], 46)
    spine(pts, lambda t: 0.006 + 0.016 * min(1.0, t * 1.8) * (1 - 0.35 * max(0.0, (t - 0.75) / 0.25)),
          lambda t: 0.03 * math.sin(min(1.0, t * 1.4) * math.pi * 0.9) if t < 0.8 else 0.01,
          ribs=(0.45, 0.72), rib_len=lambda t: 0.1 + 0.03 * math.sin((t - 0.45) / 0.27 * math.pi))
    for s in (-1, 1):                                                        # ossified tail rods
        tube([(x, s * 0.015, 0.31 + x * 0.06) for x in (-0.4, -0.1, 0.2, 0.32)], 0.003, BONE2(), ring=5)
    p, (T, S, U) = at(pts, 0.48)
    girdle(p, T, S, U, 0.07, 0.07, 0.006)
    for s in (-1, 1):
        leg(add(p, mul(S, s * 0.05)), T, "biped", r=0.014, sickle=True, toe_len=0.06, claw_len=0.025)
    p, (T, S, U) = at(pts, 0.8)
    for s in (-1, 1):
        arm(add(p, mix((S, s * 0.05), (U, -0.02))), T, L=0.14, r=0.008, side=mul(S, s))
    skull((1.04, 0.0, 0.54), (1, 0, 0), 0.34, 0.055, 0.065, jaw=0.15, teeth=7, tooth=0.016)
    rods(pts, (0.3, 0.7))


def stegosaurus():
    """Stegosaurus with alternating back plates and a spiked tail."""
    plinth([(0, 0), (1, 0), (2, 0)], plaque=(2.15, 0.33, 0.0))
    pts = smooth_path([(-0.42, 0.0, 0.2), (0.25, 0.0, 0.32), (0.95, 0.0, 0.45), (1.55, 0.0, 0.4),
                       (2.05, 0.0, 0.27), (2.28, 0.0, 0.21)], 60)
    spine(pts, lambda t: 0.008 + 0.024 * math.sin(min(1.0, t * 1.15) * math.pi * 0.95),
          lambda t: 0.05 * math.sin(t * math.pi), ribs=(0.38, 0.72),
          rib_len=lambda t: 0.17 + 0.03 * math.sin((t - 0.38) / 0.34 * math.pi))
    for k in range(17):                                                      # plates
        t = 0.12 + k * 0.045
        p, (T, S, U) = at(pts, t)
        h = 0.18 * math.sin(min(1.0, (t - 0.08) / 0.7) * math.pi) + 0.04
        plate(add(p, mix((U, 0.03), (S, 0.025 if k % 2 else -0.025))), T, h, h * 0.75, BONE2())
    p, (T, S, U) = at(pts, 0.05)
    for s in (-1, 1):                                                        # thagomizer
        for k in range(2):
            q = add(pts[int((0.03 + k * 0.05) * 59)], (0, 0, 0.01))
            cone_to(q, add(q, mix((S, s * 0.16), (U, 0.1), (T, -0.05))), 0.012, BONE2())
    p, (T, S, U) = at(pts, 0.4)
    girdle(p, T, S, U, 0.1, 0.1, 0.008)
    for s in (-1, 1):
        leg(add(p, mul(S, s * 0.09)), T, "column", r=0.026, toes=3, toe_len=0.05)
    p, (T, S, U) = at(pts, 0.7)
    girdle(p, T, S, U, 0.06, 0.08, 0.007)
    for s in (-1, 1):
        leg(add(p, mix((S, s * 0.09), (U, -0.04))), T, "column", r=0.02, toes=4, toe_len=0.04)
    skull((2.28, 0.0, 0.21), (1, 0, 0), 0.15, 0.045, 0.045, jaw=0.08, teeth=5, tooth=0.008)
    rods(pts, (0.25, 0.55, 0.85))


def dimetrodon():
    """Sail-backed Dimetrodon: body along the bar, tail sweeping round the corner."""
    cells = [(0, 0), (1, 0), (0, 1)]
    plinth(cells, plaque=(0.33, 1.3, math.pi / 2))
    flat = corner_path((0.0, 1.42), (0.0, 0.0), 0.35, (1.15, 0.0), 0.04)
    pts = with_z(flat, lambda t: 0.1 + 0.16 * min(1.0, t * 1.6))
    spine(pts, lambda t: 0.006 + 0.018 * min(1.0, t * 1.8),
          lambda t: (0.42 * math.sin(max(0.0, min(1.0, (t - 0.42) / 0.5)) * math.pi)) if t > 0.42 else 0.01,
          ribs=(0.5, 0.88), rib_len=lambda t: 0.13)
    for i in range(int(len(pts) * 0.45), len(pts) - 2, 2):                     # cross-bars on the sail spines
        p, (T, S, U) = pts[i], frame(pts, i)
        h = 0.42 * math.sin(max(0.0, min(1.0, (i / (len(pts) - 1) - 0.42) / 0.5)) * math.pi)
        for f in (0.35, 0.65):
            if h > 0.08:
                q = add(p, mix((U, h * f), (T, -h * f * 0.25)))
                gsph(q[0], q[1], q[2], 0.006, BONE2())
    for t, sc in ((0.55, 1.0), (0.85, 0.9)):
        p, (T, S, U) = at(pts, t)
        girdle(p, T, S, U, 0.05, 0.06, 0.006)
        for s in (-1, 1):
            leg(p, T, "sprawl", r=0.013 * sc, toes=3, toe_len=0.05, claw_len=0.02, side=mul(S, s))
    end = pts[-1]
    skull((end[0], end[1], end[2]), (1, 0, 0), 0.28, 0.06, 0.07, jaw=0.12, teeth=6, tooth=0.022)
    rods(pts, (0.6, 0.85))


def spinosaurus():
    """Spinosaurus: tall sail, long crocodile snout, along a four-cell plinth."""
    plinth([(0, 0), (1, 0), (2, 0), (3, 0)], plaque=(0.1, 0.33, 0.0))
    pts = smooth_path([(-0.42, 0.0, 0.18), (0.4, 0.0, 0.28), (1.3, 0.0, 0.36), (2.15, 0.0, 0.36),
                       (2.65, 0.0, 0.44), (2.85, 0.0, 0.48)], 72)
    spine(pts, lambda t: 0.006 + 0.022 * min(1.0, t * 1.6),
          lambda t: 0.3 * math.sin(max(0.0, min(1.0, (t - 0.3) / 0.5)) * math.pi) + 0.02 if t < 0.85 else 0.015,
          ribs=(0.45, 0.78), rib_len=lambda t: 0.17)
    for s in (-1, 1):                                                        # tail paddle spines
        for i in range(2, 16, 2):
            p = pts[i]
            cone_to(p, add(p, (0, 0, -0.09 - i * 0.002)), 0.004, BONE2())
    p, (T, S, U) = at(pts, 0.42)
    girdle(p, T, S, U, 0.1, 0.1, 0.008)
    for s in (-1, 1):
        leg(add(p, mul(S, s * 0.07)), T, "biped", r=0.02, toes=3, toe_len=0.07, claw_len=0.03)
    p, (T, S, U) = at(pts, 0.82)
    for s in (-1, 1):
        arm(add(p, mix((S, s * 0.07), (U, -0.03))), T, L=0.2, r=0.011, side=mul(S, s))
        cone_to(add(p, mix((S, s * 0.15), (U, -0.12), (T, 0.1))), add(p, mix((S, s * 0.15), (U, -0.18), (T, 0.16))),
                0.008, M("#b8a47a", 0.5))                                       # big thumb claw
    skull((2.85, 0.0, 0.48), (1, 0, 0), 0.55, 0.055, 0.06, jaw=0.06, teeth=12, tooth=0.018, snout_lift=-0.03)
    rods(pts, (0.2, 0.5, 0.75))


def brachiosaurus():
    """Long-necked sauropod: body along the bar, neck curving round to the head."""
    cells = [(0, 0), (1, 0), (2, 0), (0, 1)]
    plinth(cells, plaque=(1.9, 0.33, 0.0))
    flat = corner_path((2.42, 0.0), (0.0, 0.0), 0.42, (0.0, 1.15), 0.045)
    n = len(flat)

    def z(t):
        if t < 0.5:
            return 0.12 + 0.32 * math.sin(t / 0.5 * math.pi / 2)
        return 0.44 + 0.26 * (t - 0.5) / 0.5

    pts = with_z(flat, z)
    spine(pts, lambda t: 0.006 + 0.03 * math.sin(min(1.0, t / 0.55) * math.pi / 2) - 0.018 * max(0.0, (t - 0.6) / 0.4),
          lambda t: 0.05 * math.sin(min(1.0, t / 0.6) * math.pi) + 0.005,
          ribs=(0.32, 0.58), rib_len=lambda t: 0.2 + 0.03 * math.sin((t - 0.32) / 0.26 * math.pi))
    for i in range(int(n * 0.62), n - 1, 2):                                   # neck cervical ribs
        p, (T, S, U) = pts[i], frame(pts, i)
        for s in (-1, 1):
            tube([add(p, mul(S, s * 0.015)), add(p, mix((S, s * 0.02), (T, -0.08), (U, -0.01)))], [0.004, 0.0015],
                 BONE2(), ring=5)
    for t, r, kind in ((0.34, 0.028, "hips"), (0.55, 0.032, "shoulders")):
        p, (T, S, U) = at(pts, t)
        girdle(p, T, S, U, 0.09, 0.1, 0.008)
        for s in (-1, 1):
            leg(add(p, mix((S, s * 0.1), (U, -0.03))), T, "column", r=r, toes=4, toe_len=0.04)
    e = pts[-1]
    skull(e, (0, 1, 0), 0.2, 0.06, 0.06, jaw=0.05, teeth=6, tooth=0.012, snout_lift=-0.03,
          crest=lambda b, d, S, L, W, H: gsph(b[0], b[1] + L * 0.3, b[2] + H * 0.9, W * 0.6, BONE2(), (1, 1.3, 0.6)))
    rods(pts, (0.2, 0.45, 0.75))


def pterosaur():
    """Pterosaur: wing fingers spanning the bar, long beak and crest down the stem."""
    plinth([(0, 0), (1, 0), (2, 0), (1, 1)], plaque=(0.3, 0.33, 0.0))
    body = smooth_path([(1.0, -0.3, 0.44), (1.0, -0.1, 0.46), (1.0, 0.15, 0.48), (1.0, 0.45, 0.52),
                        (1.0, 0.8, 0.58), (1.0, 0.98, 0.6)], 40)
    spine(body, lambda t: 0.006 + 0.014 * math.sin(min(1.0, t * 1.8) * math.pi * 0.6),
          lambda t: 0.02 if t < 0.45 else 0.006, ribs=(0.2, 0.42), rib_len=lambda t: 0.07, chevrons=False)
    sh = (1.0, 0.12, 0.48)
    for s in (-1, 1):
        shoulder = (1.0 + s * 0.06, 0.12, 0.48)
        elbow = (1.0 + s * 0.32, 0.05, 0.54)
        wrist = (1.0 + s * 0.68, -0.08, 0.53)
        k1 = (1.0 + s * 0.95, -0.14, 0.5)
        k2 = (1.0 + s * 1.2, -0.22, 0.46)
        tip = (1.0 + s * 1.42, -0.32, 0.42)
        bone(shoulder, elbow, 0.016)                                         # humerus
        bone(elbow, wrist, 0.012)                                            # radius
        bone(add(elbow, (0, 0.015, 0)), add(wrist, (0, 0.015, 0)), 0.008)    # ulna
        bone(wrist, k1, 0.011)                                               # wing finger
        bone(k1, k2, 0.009)
        tube([k2, lerp(k2, tip, 0.6), tip], [0.008, 0.006, 0.001], BONE(), ring=8)
        for k in range(3):                                                   # little fingers
            f = add(wrist, (s * 0.02, 0.04 + k * 0.025, 0.0))
            claw(f, norm((s * 0.3, 1.0, -0.2)), 0.04, 0.004)
        cone_to(wrist, add(wrist, (-s * 0.12, 0.06, -0.02)), 0.004, BONE2())   # pteroid
        mem = [(1.0 + s * 0.05, 0.12), (elbow[0], elbow[1] - 0.01), (wrist[0], wrist[1] - 0.02),
               (k1[0], k1[1] - 0.02), (k2[0], k2[1] - 0.02), (tip[0], tip[1]), (1.0 + s * 1.0, -0.36),
               (1.0 + s * 0.55, -0.36), (1.0 + s * 0.14, -0.42), (1.0 + s * 0.05, -0.2)]
        if s < 0:
            mem = list(reversed(mem))
        gprism(mem, 0.43, 0.437, M("#b8946a", 0.85))                            # wing membrane
        for k in range(4):                                                    # membrane fibres
            q = lerp(wrist, tip, 0.2 + k * 0.2)
            tube([q, (q[0] - s * 0.05, q[1] - 0.25 + k * 0.03, 0.438)], 0.002, M("#9a7650", 0.8), ring=4)
        hip = (1.0 + s * 0.04, -0.22, 0.44)
        knee = (1.0 + s * 0.1, -0.35, 0.36)
        ank = (1.0 + s * 0.12, -0.42, 0.28)
        bone(hip, knee, 0.008)
        bone(knee, ank, 0.006)
        for k in range(4):
            claw(ank, norm((s * 0.2 + (k - 1.5) * 0.15, -1.0, -0.6)), 0.035, 0.003)
    girdle(sh, (0, 1, 0), (1, 0, 0), UP, 0.04, 0.06, 0.005)                   # sternum keel
    gsph(1.0, 0.15, 0.4, 0.05, BONE2(), (0.4, 1.2, 0.8))
    e = body[-1]
    skull(e, (0, 1, 0), 0.42, 0.04, 0.05, jaw=0.02, teeth=0, snout_lift=-0.04,
          crest=lambda b, d, S, L, W, H: tube([add(b, (0, -0.02, H * 0.3)), add(b, (0, -0.12, H * 1.6)),
                                               add(b, (0, -0.2, H * 2.4))], [0.02, 0.012, 0.002], BONE2(), ring=8,
                                              sz=0.4))
    gcyl(1.0, 0.1, 0.04, 0.06, 0.075, STEELM(), 16)
    gcyl(1.0, 0.1, 0.009, 0.06, 0.44, STEELM(), 8)
    gcyl(1.0, 0.8, 0.04, 0.06, 0.075, STEELM(), 16)
    gcyl(1.0, 0.8, 0.007, 0.06, 0.55, STEELM(), 8)


def ankylosaurus():
    """Ankylosaurus: armoured back, tail curling round the square to its club."""
    plinth([(0, 0), (1, 0), (0, 1), (1, 1)], plaque=(1.3, 1.3, 0.0))
    pts = smooth_path([(1.15, 1.05, 0.12), (0.55, 1.12, 0.14), (-0.05, 0.98, 0.18), (-0.28, 0.6, 0.24),
                       (-0.1, 0.22, 0.3), (0.45, 0.12, 0.34), (0.95, 0.12, 0.31), (1.18, 0.12, 0.28)], 64)
    spine(pts, lambda t: 0.007 + 0.026 * min(1.0, max(0.0, (t - 0.1) * 2.2)),
          lambda t: 0.025 if t > 0.5 else 0.01, ribs=(0.58, 0.88), rib_len=lambda t: 0.22, chevrons=True)
    club = pts[0]
    for k, (dx, dy, r) in enumerate(((0.0, 0.0, 0.07), (0.06, -0.05, 0.05), (0.06, 0.05, 0.05), (-0.05, 0.0, 0.045))):
        gsph(club[0] + dx, club[1] + dy, club[2] + 0.0, r, BONE2() if k else BONE(), (1.3, 1.1, 0.75))
    for i in range(int(len(pts) * 0.5), len(pts) - 4, 3):                       # osteoderm armour studs
        p, (T, S, U) = pts[i], frame(pts, i)
        for s in (-1, 1):
            for off, hgt in ((0.08, 0.05), (0.16, 0.035), (0.23, 0.0)):
                q = add(p, mix((S, s * off), (U, hgt)))
                gsph(q[0], q[1], q[2], 0.018, BONE2(), (1, 1, 0.6))
                cone_to(add(q, (0, 0, 0.008)), add(q, mix((U, 0.03), (S, s * 0.01))), 0.01, BONE())
    for i in range(int(len(pts) * 0.12), int(len(pts) * 0.5), 3):               # tail side spikes
        p, (T, S, U) = pts[i], frame(pts, i)
        for s in (-1, 1):
            cone_to(add(p, mul(S, s * 0.02)), add(p, mix((S, s * 0.07), (U, 0.02))), 0.008, BONE2())
    for t in (0.6, 0.84):
        p, (T, S, U) = at(pts, t)
        girdle(p, T, S, U, 0.07, 0.06, 0.008)
        for s in (-1, 1):
            leg(add(p, mul(S, s * 0.12)), T, "column", r=0.024, toes=4, toe_len=0.04)
    e = pts[-1]
    skull(e, (1, 0, 0), 0.2, 0.11, 0.07, jaw=0.05, teeth=6, tooth=0.01,
          crest=lambda b, d, S, L, W, H: [cone_to(add(b, mix((S, s * W * 0.8), (UP, H * 0.3))),
                                                  add(b, mix((S, s * W * 1.35), (UP, H * 0.5), (d, -0.04))), 0.02, BONE2())
                                          for s in (-1, 1)])
    rods(pts, (0.3, 0.7))


def plesiosaur():
    """Plesiosaur 'swimming' through the S: four paddle flippers, very long neck."""
    plinth([(1, 0), (2, 0), (0, 1), (1, 1)], plaque=(-0.2, 0.75, 0.0))
    for x, y in ((0.1, 1.0), (1.4, 0.2), (2.2, 0.0)):                         # painted sea ripples
        for k in range(3):
            o = gcyl(x, y, 0.12 + k * 0.07, 0.06, 0.062, M("#7fa8c0", 0.8), 32)
            gcyl(x, y, 0.11 + k * 0.07, 0.06, 0.063, M("#c8b48a", 0.95), 32)
    pts = smooth_path([(-0.4, 1.0, 0.3), (0.2, 1.02, 0.33), (0.7, 0.9, 0.36), (1.0, 0.55, 0.38),
                       (1.3, 0.08, 0.42), (1.9, 0.0, 0.48), (2.28, 0.0, 0.52)], 80)
    spine(pts, lambda t: 0.006 + 0.022 * math.sin(min(1.0, t / 0.4) * math.pi / 2) - 0.014 * max(0.0, (t - 0.45) / 0.55),
          lambda t: 0.035 * math.sin(min(1.0, t / 0.45) * math.pi) + 0.006,
          ribs=(0.18, 0.42), rib_len=lambda t: 0.15 + 0.03 * math.sin((t - 0.18) / 0.24 * math.pi))
    i0, i1 = int(0.2 * 79), int(0.4 * 79)
    for i in range(i0, i1, 2):                                                # gastralia (belly ribs)
        p, (T, S, U) = pts[i], frame(pts, i)
        tube([add(p, mix((S, -0.1), (U, -0.16))), add(p, mul(U, -0.19)), add(p, mix((S, 0.1), (U, -0.16)))],
             0.004, BONE2(), ring=5)
    for t, Lf in ((0.2, 0.3), (0.4, 0.34)):
        p, (T, S, U) = at(pts, t)
        girdle(p, T, S, U, 0.08, 0.05, 0.007)
        for s in (-1, 1):
            root = add(p, mix((S, s * 0.08), (U, -0.06)))
            d = norm(add(mul(S, s), mul(T, -0.35)))
            prox = add(root, mul(d, Lf * 0.3))
            bone(root, prox, 0.018)                                          # humerus / femur
            for row in range(5):                                             # phalanges in a paddle
                for k in range(4):
                    a = add(prox, mix((d, Lf * (0.08 + row * 0.13)), (T, (k - 1.5) * 0.028 * (1 - row * 0.12))))
                    b = add(a, mul(d, Lf * 0.1))
                    b = (b[0], b[1], a[2] - 0.012)
                    bone(a, b, 0.006 * (1 - row * 0.1), knob=1.5)
    e = pts[-1]
    skull(e, (1, 0, 0), 0.14, 0.035, 0.035, jaw=0.15, teeth=7, tooth=0.016)
    rods(pts, (0.25, 0.42, 0.7))


OBJECTS = [trex_skull, raptor, stegosaurus, dimetrodon, spinosaurus, brachiosaurus, pterosaur, ankylosaurus, plesiosaur]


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
