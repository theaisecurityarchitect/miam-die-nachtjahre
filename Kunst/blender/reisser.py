# Reisser - river-wood predator for a dark fantasy action RPG (high isometric camera).
# Blender 5.x, uses only bpy, bmesh, mathutils, math.  Units: metres, Z up, front = -Y.
#
# build() returns 7 rigid mesh objects, each with its origin exactly at its joint:
#   ReisserKoerper     torso centre
#   ReisserKopf        neck joint            (on torso at NECK)
#   ReisserKiefer      jaw hinge             (on head at JAW_HINGE)
#   ReisserVornOben    shoulder joint        (on torso at +-SHOULDER), elbow at ELBOW
#   ReisserVornUnten   elbow                 sole at z = SOLE_FRONT
#   ReisserHintenOben  hip joint             (on torso at +-HIP), knee at KNEE
#   ReisserHintenUnten knee                  sole at z = SOLE_HIND
# Legs are modelled for the right side (+X); mirror in code for the left side.
# Material slots on every object, same order: Fell, Haut, Horn, Glut, Fleisch.

import math


import bpy
import bmesh
from mathutils import Vector, Matrix

TAU = math.pi * 2.0
HALF_PI = math.pi * 0.5

MAT_NAMES = ("Fell", "Haut", "Horn", "Glut", "Fleisch")
FELL, HAUT, HORN, GLUT, FLEISCH = range(5)
MAT_LOOK = {            # base colour, roughness, emission strength
    "Fell": ((0.105, 0.085, 0.065, 1.0), 0.90, 0.0),
    "Haut": ((0.150, 0.095, 0.080, 1.0), 0.65, 0.0),
    "Horn": ((0.640, 0.570, 0.430, 1.0), 0.45, 0.0),
    "Glut": ((1.000, 0.330, 0.050, 1.0), 0.30, 6.0),
    "Fleisch": ((0.330, 0.045, 0.050, 1.0), 0.35, 0.0),
}


# ---- joints (parent space of each part) -------------------------------------
NECK = Vector((0.0, -0.85, 0.22))        # neck joint on the torso
SHOULDER = Vector((0.33, -0.55, 0.02))   # right shoulder joint on the torso (mirror X for left)
HIP = Vector((0.27, 0.70, -0.03))        # right hip joint on the torso (mirror X for left)
ELBOW = Vector((0.0, 0.0, -0.55))        # elbow, relative to the shoulder joint
KNEE = Vector((0.0, 0.0, -0.48))         # knee, relative to the hip joint
JAW_HINGE = Vector((0.0, -0.14, -0.06))  # jaw hinge, relative to the neck joint
SOLE_FRONT = -0.58                       # paw sole, relative to the elbow
SOLE_HIND = -0.60                        # paw sole, relative to the knee
GROUND = -(SHOULDER.z + ELBOW.z + SOLE_FRONT)   # torso centre height above ground (1.11 m)

BUDGET = {
    "ReisserKoerper": 9000, "ReisserKopf": 5000, "ReisserKiefer": 1500,
    "ReisserVornOben": 1500, "ReisserVornUnten": 1500,
    "ReisserHintenOben": 1500, "ReisserHintenUnten": 1500,

}


# ---- small maths helpers ----------------------------------------------------
def sm(a, b, x):
    """Smoothstep from a to b (works for a > b as well)."""
    t = (x - a) / (b - a)
    t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
    return t * t * (3.0 - 2.0 * t)


def win(x, a, b, e):
    """Soft window: 1 inside [a, b], fading over +-e."""
    return sm(a - e, a + e, x) * (1.0 - sm(b - e, b + e, x))



def bump(p, c, r):
    d = (p - c).length / r
    return math.exp(-d * d)


def spow(x, e):
    return math.copysign(abs(x) ** e, x)


class Rng:
    """Tiny deterministic generator (no 'random' module needed)."""

    def __init__(self, seed):
        self.s = (seed * 2654435761 + 12345) & 0x7FFFFFFF

    def r(self):

        self.s = (self.s * 1103515245 + 12345) & 0x7FFFFFFF
        return ((self.s >> 8) & 0xFFFF) / 65535.0

    def u(self, a, b):
        return a + (b - a) * self.r()


def spline(keys, t):
    """Cubic Hermite interpolation through keys [(t, [values...]), ...]."""
    n = len(keys)
    if t <= keys[0][0]:
        return list(keys[0][1])
    if t >= keys[-1][0]:
        return list(keys[-1][1])
    i = 0
    while keys[i + 1][0] < t:

        i += 1
    t0, v0 = keys[i]
    t1, v1 = keys[i + 1]
    h = t1 - t0
    u = (t - t0) / h
    u2 = u * u
    u3 = u2 * u
    out = []
    for k in range(len(v0)):
        if i == 0:
            m0 = (v1[k] - v0[k]) / h
        else:
            m0 = (v1[k] - keys[i - 1][1][k]) / (t1 - keys[i - 1][0])
        if i + 2 >= n:
            m1 = (v1[k] - v0[k]) / h
        else:

            m1 = (keys[i + 2][1][k] - v0[k]) / (keys[i + 2][0] - t0)
        out.append((2 * u3 - 3 * u2 + 1) * v0[k] + (u3 - 2 * u2 + u) * h * m0
                   + (-2 * u3 + 3 * u2) * v1[k] + (u3 - u2) * h * m1)
    return out


# ---- mesh part: collects closed, outward-facing shells ------------------------
class Part:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.tris = 0

    def shell(self, verts, faces, mat, matfn=None):
        """Add one closed shell. Orientation is fixed by signed volume -> normals point outward."""
        vol = 0.0

        for f in faces:
            a = verts[f[0]]
            for i in range(1, len(f) - 1):
                vol += a.dot(verts[f[i]].cross(verts[f[i + 1]]))
        flip = vol < 0.0
        bv = [self.bm.verts.new(v) for v in verts]
        for f in faces:
            idx = f[::-1] if flip else f
            face = self.bm.faces.new([bv[i] for i in idx])
            face.smooth = True
            if matfn is None:
                face.material_index = mat
            else:
                face.normal_update()
                face.material_index = matfn(face.calc_center_median(), face.normal)
            self.tris += len(f) - 2


    def finish(self, materials):
        bm = self.bm
        bm.normal_update()
        uv = bm.loops.layers.uv.new("UVMap")
        for f in bm.faces:                      # box projection, 1 UV unit = 1 metre
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for loop in f.loops:
                co = loop.vert.co
                if ax >= ay and ax >= az:
                    loop[uv].uv = (co.y, co.z)
                elif ay >= az:
                    loop[uv].uv = (co.x, co.z)
                else:
                    loop[uv].uv = (co.x, co.y)

        old = bpy.data.objects.get(self.name)
        if old is not None:
            old_mesh = old.data
            bpy.data.objects.remove(old, do_unlink=True)
            if old_mesh is not None and old_mesh.users == 0:
                bpy.data.meshes.remove(old_mesh)
        mesh = bpy.data.meshes.new(self.name)
        bm.to_mesh(mesh)
        bm.free()
        for m in materials:
            mesh.materials.append(m)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        scene = bpy.context.scene if bpy.context.scene is not None else bpy.data.scenes[0]
        scene.collection.objects.link(obj)
        obj["triangles"] = self.tris

        return obj


def add_tube(part, rings, pole0, pole1, mat, matfn=None):
    """Closed tube through rings (lists of Vectors, equal length). Pole None -> flat n-gon cap."""
    n = len(rings[0])
    m = len(rings)
    verts = []
    for r in rings:
        verts.extend(r)
    faces = []
    if pole0 is None:
        faces.append(tuple(range(n)))
    else:
        verts.append(pole0)
        ip = len(verts) - 1

        for j in range(n):
            faces.append((ip, j, (j + 1) % n))
    for i in range(m - 1):
        a = i * n
        b = a + n
        for j in range(n):
            j2 = (j + 1) % n
            faces.append((a + j, b + j, b + j2, a + j2))
    last = (m - 1) * n
    if pole1 is None:
        faces.append(tuple(range(last + n - 1, last - 1, -1)))
    else:
        verts.append(pole1)
        ip = len(verts) - 1
        for j in range(n):
            faces.append((last + j, ip, last + (j + 1) % n))

    part.shell(verts, faces, mat, matfn)


# ---- parametric loft: the main organic volumes --------------------------------
class Loft:
    """Tube along Y or Z. keys: (t, [ca, cb, ra_pos, ra_neg, rb_pos, rb_neg, exponent]).
    Axis 'Y': a = X, b = Z.  Axis 'Z': a = X, b = Y.  Ends are rounded domes of length d0 / d1.
    disp(p, centre, t, theta) -> displaced point (secondary forms)."""

    def __init__(self, axis, keys, d0, d1, disp=None):
        self.axis = axis
        self.keys = keys
        self.t0 = keys[0][0]
        self.t1 = keys[-1][0]
        self.d0 = d0
        self.d1 = d1

        self.disp = disp

    def dome(self, t):
        m = 1.0
        if self.d0 > 0.0 and t < self.t0 + self.d0:
            u = max(0.0, (t - self.t0) / self.d0)
            m = math.sqrt(max(0.0, 1.0 - (1.0 - u) ** 2))
        if self.d1 > 0.0 and t > self.t1 - self.d1:
            u = max(0.0, (self.t1 - t) / self.d1)
            m = min(m, math.sqrt(max(0.0, 1.0 - (1.0 - u) ** 2)))
        return m

    def center(self, t):
        k = spline(self.keys, t)
        if self.axis == 'Y':
            return Vector((k[0], t, k[1]))

        return Vector((k[0], k[1], t))

    def point(self, t, th):
        ca, cb, rap, ran, rbp, rbn, ex = spline(self.keys, t)
        m = self.dome(t)
        c = math.cos(th)
        s = math.sin(th)
        pw = 2.0 / ex
        a = (rap if c >= 0.0 else ran) * spow(c, pw) * m
        b = (rbp if s >= 0.0 else rbn) * spow(s, pw) * m
        if self.axis == 'Y':
            p = Vector((ca + a, t, cb + b))
            cen = Vector((ca, t, cb))
        else:
            p = Vector((ca + a, cb + b, t))
            cen = Vector((ca, cb, t))

        if self.disp is not None:
            p = self.disp(p, cen, t, th)
        return p

    def normal(self, t, th):
        e = 2e-3
        tt = min(max(t, self.t0 + 3e-3), self.t1 - 3e-3)
        p = self.point(tt, th)
        dt = self.point(tt + e, th) - self.point(tt - e, th)
        dh = self.point(tt, th + 0.02) - self.point(tt, th - 0.02)
        n = dh.cross(dt)
        if n.length < 1e-12:
            n = p - self.center(tt)
        if n.dot(p - self.center(tt)) < 0.0:
            n = -n
        return n.normalized()



def tlist(t0, t1, d0, d1, spans, k0=3, k1=3):
    """Ring positions: cosine-spaced on the domes, piecewise uniform in between."""
    ts = []
    if d0 > 0.0:
        for i in range(1, k0 + 1):
            ts.append(t0 + d0 * (1.0 - math.cos(HALF_PI * i / k0)))
    else:
        ts.append(t0)
    a = t0 + d0
    for b, n in spans:
        for i in range(1, n + 1):
            ts.append(a + (b - a) * i / n)
        a = b
    if d1 > 0.0:

        for i in range(k1 - 1, 0, -1):
            ts.append(t1 - d1 * (1.0 - math.cos(HALF_PI * i / k1)))
    return ts


def add_loft(part, loft, ts, nseg, mat, matfn=None):
    rings = [[loft.point(t, TAU * j / nseg) for j in range(nseg)] for t in ts]
    p0 = loft.point(loft.t0, 0.0) if loft.d0 > 0.0 else None
    p1 = loft.point(loft.t1, 0.0) if loft.d1 > 0.0 else None
    add_tube(part, rings, p0, p1, mat, matfn)


# ---- detail primitives --------------------------------------------------------
def add_ellipsoid(part, c, r, mat, nu=10, nv=6, rot=None, fn=None, matfn=None):
    def P(v):
        if rot is not None:

            v = rot @ v
        v = c + v
        return fn(v) if fn is not None else v
    rings = []
    for i in range(1, nv):
        ph = math.pi * i / nv
        sp = math.sin(ph)
        cp = math.cos(ph)
        rings.append([P(Vector((r[0] * sp * math.cos(TAU * j / nu),
                                r[1] * sp * math.sin(TAU * j / nu),
                                r[2] * cp))) for j in range(nu)])
    add_tube(part, rings, P(Vector((0.0, 0.0, r[2]))), P(Vector((0.0, 0.0, -r[2]))), mat, matfn)


def add_horn(part, p0, p1, p2, r0, mat, nseg=5, steps=3, power=1.0, flat=1.0):
    """Tapered, curved spike along a quadratic Bezier p0-p1-p2 (tusks, quills, claws, teeth)."""

    def bez(s):
        return p0 * ((1 - s) ** 2) + p1 * (2 * s * (1 - s)) + p2 * (s * s)

    def tan(s):
        v = (p1 - p0) * (1 - s) + (p2 - p1) * s
        return v.normalized() if v.length > 1e-9 else (p2 - p0).normalized()
    T = tan(0.0)
    ref = Vector((0.0, 0.0, 1.0)) if abs(T.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    N = T.cross(ref).normalized()
    rings = []
    for i in range(steps):
        s = i / steps
        T = tan(s)
        N = (N - T * N.dot(T)).normalized()
        B = T.cross(N)
        r = r0 * (1.0 - s) ** power

        c = bez(s)
        rings.append([c + (N * math.cos(TAU * j / nseg) + B * (math.sin(TAU * j / nseg) * flat)) * r
                      for j in range(nseg)])
    add_tube(part, rings, None, p2.copy(), mat)


def add_plate(part, loft, tc, thc, st, sth, h, rng, mat=HAUT, nseg=14):
    """Raised plate of thick skin that follows a loft surface; bevelled rim, slightly domed."""
    a1 = rng.u(0.0, TAU)
    a2 = rng.u(0.0, TAU)

    def P(f, ang, hh):
        sq = (abs(math.cos(ang)) ** 4 + abs(math.sin(ang)) ** 4) ** -0.25
        rr = f * sq * (0.86 + 0.09 * math.sin(3 * ang + a1) + 0.05 * math.sin(5 * ang + a2))
        t = tc + st * rr * math.cos(ang)
        th = thc + sth * rr * math.sin(ang)

        return loft.point(t, th) + loft.normal(t, th) * hh
    rings = []
    for f, hh in ((1.0, -0.014), (0.975, h * 0.6), (0.90, h), (0.5, h * 1.2)):
        rings.append([P(f, TAU * j / nseg, hh) for j in range(nseg)])
    bottom = loft.point(tc, thc) - loft.normal(tc, thc) * 0.05
    add_tube(part, rings, bottom, P(0.0, 0.0, h * 1.35), mat)


def add_scar(part, loft, ta, tha, tb, thb, w, h, wob=0.0, steps=7, mat=HAUT):
    """Raised scar ridge running across a loft surface."""
    pts = []
    for i in range(steps + 1):
        s = i / steps
        t = ta + (tb - ta) * s
        th = tha + (thb - tha) * s + wob * math.sin(s * TAU)
        pts.append((loft.point(t, th), loft.normal(t, th)))

    rings = []
    for i in range(1, steps):
        p, n = pts[i]
        tang = (pts[i + 1][0] - pts[i - 1][0]).normalized()
        b = n.cross(tang).normalized()
        k = math.sin(math.pi * i / steps) ** 0.5
        rings.append([p + b * (w * k) - n * 0.004, p + n * (h * k),
                      p - b * (w * k) - n * 0.004, p - n * 0.018])
    add_tube(part, rings, pts[0][0] - pts[0][1] * 0.004, pts[-1][0] - pts[-1][1] * 0.004, mat)


def add_quill(part, loft, t, th, length, lean, rng, nseg=5, back=None):
    """Bony quill: starts along the surface normal and sweeps backwards."""
    p = loft.point(t, th)
    n = loft.normal(t, th)
    if back is None:

        back = Vector((0.0, 1.0, 0.0))
    side = Vector((rng.u(-0.14, 0.14), 0.0, rng.u(-0.05, 0.05)))
    d = (n * math.cos(lean) + back * math.sin(lean) + side).normalized()
    p0 = p - n * 0.03
    p1 = p0 + n * (length * 0.45)
    p2 = p0 + d * length
    add_horn(part, p0, p1, p2, 0.013 + 0.042 * length, HORN, nseg, 3, 0.85)


def add_ear(part, base, direction, facing, length, width, wl, wr, bend):
    """Torn ear: lens-shaped rows; wl / wr are the half-width fractions per row (notches)."""
    D = direction.normalized()
    W = D.cross(facing).normalized()
    F = W.cross(D).normalized()
    rows = len(wl)
    th = 0.016

    rings = []
    for i in range(rows):
        s = i / rows
        c = base + D * (length * s) - F * (bend * s * s)
        a = wr[i] * width
        b = wl[i] * width
        cup = 0.22 * (a + b) * 0.5
        rings.append([c + W * a,
                      c + W * (a * 0.45) + F * (th * 0.5 - cup),
                      c - W * (b * 0.45) + F * (th * 0.5 - cup),
                      c - W * b,
                      c - W * (b * 0.45) - F * (th * 0.5 + cup),
                      c + W * (a * 0.45) - F * (th * 0.5 + cup)])
    tip = base + D * length - F * bend
    add_tube(part, rings, base - D * 0.02, tip, FELL,
             lambda c, n: HAUT if n.dot(F) > 0.35 else FELL)



def add_paw(part, cy, sole, s):
    """Big clawed paw: pad body, four splayed toes, hooked claws. Sole lies exactly at z = sole."""
    def clamp(v):
        return Vector((v.x, v.y, max(v.z, sole)))

    def pad(c, n):
        return HAUT if n.z < -0.5 else FELL
    add_ellipsoid(part, Vector((0.0, cy - 0.045 * s, sole + 0.047 * s)),
                  (0.098 * s, 0.125 * s, 0.062 * s), FELL, 12, 6, None, clamp, pad)
    for tx, ty in ((-0.078, -0.150), (-0.028, -0.190), (0.028, -0.190), (0.078, -0.150)):
        ang = tx / 0.078 * 0.32
        rot = Matrix.Rotation(ang, 3, 'Z')
        ctr = Vector((tx * s, cy + ty * s, sole + 0.031 * s))
        add_ellipsoid(part, ctr, (0.031 * s, 0.058 * s, 0.035 * s), FELL, 8, 5, rot, clamp, pad)

        fwd = rot @ Vector((0.0, -1.0, 0.0))
        a = ctr + fwd * (0.034 * s) + Vector((0.0, 0.0, 0.012 * s))
        b = a + fwd * (0.055 * s) + Vector((0.0, 0.0, 0.026 * s))
        tip = a + fwd * (0.105 * s)
        tip.z = sole + 0.003
        add_horn(part, a, b, tip, 0.018 * s, HORN, 5, 3, 0.8)


# ---- materials ----------------------------------------------------------------
def get_materials():
    mats = []
    for name in MAT_NAMES:
        mat = bpy.data.materials.get(name)
        if mat is None:
            mat = bpy.data.materials.new(name)
            col, rough, emit = MAT_LOOK[name]

            mat.diffuse_color = col
            mat.roughness = rough
            try:
                if mat.node_tree is None or len(mat.node_tree.nodes) == 0:
                    mat.use_nodes = True
                nt = mat.node_tree
                bsdf = next((nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED'), None)
                if bsdf is None:
                    out = next((nd for nd in nt.nodes if nd.type == 'OUTPUT_MATERIAL'), None)
                    if out is None:
                        out = nt.nodes.new('ShaderNodeOutputMaterial')
                    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
                    nt.links.new(bsdf.outputs[0], out.inputs[0])
                ins = bsdf.inputs
                if "Base Color" in ins:
                    ins["Base Color"].default_value = col

                if "Roughness" in ins:
                    ins["Roughness"].default_value = rough
                if emit > 0.0:
                    if "Emission Color" in ins:
                        ins["Emission Color"].default_value = col
                    if "Emission Strength" in ins:
                        ins["Emission Strength"].default_value = emit
            except Exception:
                pass                      # viewport colour is still set
        mats.append(mat)
    return mats


# ---- 1. torso -----------------------------------------------------------------
def _torso_key(hw, top, bot, zw, ex):
    return [0.0, zw, hw, hw, top - zw, zw - bot, ex]



def _torso_disp(p, c, t, th):
    d = p - c
    if d.length < 1e-6:
        return p
    d.normalize()
    y = p.y
    z = p.z
    side = sm(0.35, 0.70, abs(d.x))
    off = 0.0
    # spine ridge with vertebra knobs on the starved back half
    top = sm(0.90, 1.0, d.z)
    off += top * (0.014 + 0.014 * win(y, -0.14, 0.44, 0.05) * (0.5 + 0.5 * math.cos(TAU * y / 0.08)))
    # ribs showing on the flanks, slanted backwards
    rib = 0.5 + 0.5 * math.cos(TAU * (y - 0.30 * z) / 0.08)

    off += 0.017 * side * win(y, -0.20, 0.36, 0.05) * win(z, -0.36, 0.18, 0.08) * (rib ** 1.5 - 0.35)
    # shoulder blade running from the joint up into the hump
    ay, az, by, bz = -0.55, 0.02, -0.43, 0.48
    u = ((y - ay) * (by - ay) + (z - az) * (bz - az)) / ((by - ay) ** 2 + (bz - az) ** 2)
    u = 0.0 if u < 0.0 else (1.0 if u > 1.0 else u)
    ds = math.hypot(y - (ay + (by - ay) * u), z - (az + (bz - az) * u))
    off += 0.030 * side * math.exp(-(ds / 0.12) ** 2)
    # neck cords
    off += 0.014 * win(y, -0.95, -0.66, 0.06) * math.exp(-((d.z - 0.55) / 0.22) ** 2)
    # hip bones, haunch, hollow flank
    off += 0.022 * side * math.exp(-((y - 0.60) ** 2 + (z - 0.15) ** 2) / 0.06 ** 2)
    off += 0.020 * side * math.exp(-((y - 0.70) ** 2 + (z + 0.03) ** 2) / 0.13 ** 2)
    off -= 0.026 * side * math.exp(-((y - 0.42) ** 2 + (z + 0.02) ** 2) / 0.11 ** 2)
    # sternum keel
    off += 0.022 * sm(0.90, 1.0, -d.z) * win(y, -0.70, -0.10, 0.10)
    return p + d * off



def build_torso(mats):
    part = Part("ReisserKoerper")
    rng = Rng(11)
    keys = [
        (-0.97, _torso_key(0.170, 0.42, 0.00, 0.21, 2.0)),
        (-0.85, _torso_key(0.240, 0.51, -0.07, 0.21, 2.1)),
        (-0.72, _torso_key(0.300, 0.62, -0.21, 0.17, 2.2)),
        (-0.55, _torso_key(0.345, 0.70, -0.38, 0.12, 2.3)),
        (-0.42, _torso_key(0.342, 0.72, -0.42, 0.10, 2.3)),
        (-0.22, _torso_key(0.315, 0.61, -0.43, 0.06, 2.2)),
        (0.00, _torso_key(0.285, 0.45, -0.39, 0.03, 2.1)),
        (0.20, _torso_key(0.245, 0.32, -0.31, 0.02, 2.0)),
        (0.40, _torso_key(0.205, 0.24, -0.20, 0.02, 2.0)),
        (0.56, _torso_key(0.210, 0.21, -0.17, 0.02, 2.1)),

        (0.70, _torso_key(0.240, 0.20, -0.20, 0.00, 2.2)),
        (0.80, _torso_key(0.190, 0.18, -0.17, 0.00, 2.0)),
        (0.88, _torso_key(0.120, 0.14, -0.10, 0.02, 2.0)),
    ]
    loft = Loft('Y', keys, 0.10, 0.10, _torso_disp)
    ts = tlist(-0.97, 0.88, 0.10, 0.10, [(-0.20, 17), (0.46, 33), (0.78, 8)], 4, 4)
    add_loft(part, loft, ts, 36, FELL)

    # quill mane: neck base, over the hump, fading out on the back
    def qlen(t):
        return (0.10 + 0.25 * math.exp(-((t + 0.48) / 0.30) ** 2)) * (1.0 - 0.45 * sm(0.0, 0.35, t))
    t = -0.93
    while t < 0.33:
        add_quill(part, loft, t, HALF_PI, qlen(t) * rng.u(0.85, 1.12),
                  rng.u(0.75, 1.0), rng, 5)
        t += 0.052

    for row, t_a, t_b, step, scale in ((0.25, -0.87, 0.06, 0.068, 0.78), (0.50, -0.76, -0.14, 0.082, 0.58),
                                       (0.74, -0.66, -0.30, 0.090, 0.42)):
        for sgn in (1.0, -1.0):
            t = t_a + (0.02 if sgn > 0 else 0.045)
            while t < t_b:
                add_quill(part, loft, t, HALF_PI + sgn * row * rng.u(0.9, 1.1),
                          qlen(t) * scale * rng.u(0.8, 1.15), rng.u(0.7, 1.0), rng, 4)
                t += step

    # plates of thick skin over neck and shoulders (both sides, individual outlines)
    for sgn in (1.0, -1.0):
        def th_of(a):
            return a if sgn > 0 else math.pi - a
        add_plate(part, loft, -0.53, th_of(0.60), 0.165, 0.40, 0.024, rng, HAUT, 16)
        add_plate(part, loft, -0.77, th_of(0.52), 0.085, 0.42, 0.018, rng)
        add_plate(part, loft, -0.27, th_of(0.76), 0.120, 0.30, 0.019, rng)

        add_plate(part, loft, -0.20, th_of(0.20), 0.090, 0.22, 0.015, rng, HAUT, 12)

    # scars
    for k in range(3):                                   # claw rake, right flank
        o = 0.06 * k
        add_scar(part, loft, 0.02 + o, 0.62, 0.20 + o, 0.12, 0.011, 0.011, 0.03)
    add_scar(part, loft, 0.48, math.pi - 1.00, 0.74, math.pi - 0.35, 0.013, 0.012, 0.05)
    add_scar(part, loft, 0.50, 1.25, 0.62, 1.95, 0.012, 0.011, 0.0)     # across the spine
    add_scar(part, loft, -0.10, math.pi - 0.45, 0.14, math.pi + 0.10, 0.012, 0.011, -0.04)
    add_scar(part, loft, -0.80, math.pi + 0.25, -0.62, math.pi - 0.20, 0.011, 0.010, 0.03)

    # short stiff tail with a bony tip
    add_horn(part, Vector((0.0, 0.78, 0.06)), Vector((0.0, 0.90, 0.09)), Vector((0.0, 0.985, 0.185)),
             0.058, FELL, 8, 5, 0.6)
    for a, b, c in (((0.0, 0.90, 0.115), (0.0, 0.93, 0.19), (0.0, 1.00, 0.235)),
                    ((0.0, 0.94, 0.140), (0.0, 0.97, 0.20), (0.0, 1.03, 0.230)),

                    ((0.0, 0.86, 0.110), (0.0, 0.88, 0.17), (0.0, 0.94, 0.215))):
        add_horn(part, Vector(a), Vector(b), Vector(c), 0.014, HORN, 4, 2, 0.85)
    return part.finish(mats)


# ---- 2. head ------------------------------------------------------------------
_HEAD_KEYS = [
    (-0.67, _torso_key(0.085, 0.045, -0.035, 0.00, 2.2)),
    (-0.60, _torso_key(0.125, 0.080, -0.045, 0.00, 2.4)),
    (-0.48, _torso_key(0.130, 0.095, -0.045, 0.00, 2.4)),
    (-0.36, _torso_key(0.150, 0.125, -0.045, 0.01, 2.3)),
    (-0.27, _torso_key(0.205, 0.185, -0.050, 0.03, 2.2)),
    (-0.18, _torso_key(0.238, 0.215, -0.090, 0.02, 2.1)),
    (-0.10, _torso_key(0.230, 0.225, -0.190, 0.00, 2.0)),
    (0.00, _torso_key(0.232, 0.250, -0.230, 0.00, 2.0)),
    (0.09, _torso_key(0.222, 0.230, -0.220, 0.00, 2.0)),

    (0.17, _torso_key(0.170, 0.180, -0.160, 0.00, 2.0)),
]


def build_head(mats):
    part = Part("ReisserKopf")
    rng = Rng(23)
    keys = _HEAD_KEYS
    loft = Loft('Y', keys, 0.05, 0.10, None)
    eye_t, eye_th = -0.29, 0.72
    eye = loft.point(eye_t, eye_th)                    # right eye on the undisplaced skull
    brow = eye + Vector((-0.018, 0.045, 0.030))

    def disp(p, c, t, th):
        d = p - c
        if d.length < 1e-6:

            return p
        d.normalize()
        q = Vector((abs(p.x), p.y, p.z))
        side = sm(0.5, 0.9, abs(d.x))
        top = sm(0.90, 1.0, d.z)
        off = -0.034 * bump(q, eye, 0.040)                                   # deep eye socket
        off += 0.026 * bump(q, brow, 0.045)                                  # heavy brow
        off += 0.020 * bump(q, Vector((0.215, -0.11, 0.07)), 0.09)           # jaw muscle
        off += 0.015 * side * win(p.y, -0.36, -0.14, 0.04) * math.exp(-((p.z - 0.03) / 0.03) ** 2)
        off += 0.032 * top * win(p.y, -0.22, 0.05, 0.05)                     # sagittal crest
        off += 0.012 * top * math.exp(-((p.y + 0.45) / 0.05) ** 2)           # broken nose
        off += 0.006 * sm(0.3, 0.8, d.z) * win(p.y, -0.57, -0.38, 0.02) * math.cos(TAU * p.y / 0.048)
        off += 0.012 * side * win(p.y, -0.62, -0.30, 0.04) * math.exp(-((p.z + 0.03) / 0.02) ** 2)
        return p + d * off
    loft.disp = disp


    def mat_head(c, n):
        if c.y < -0.17 and n.z < -0.55:
            return FLEISCH if abs(c.x) < spline(keys, c.y)[2] * 0.78 else HAUT
        return FELL
    ts = tlist(-0.67, 0.17, 0.05, 0.10, [(-0.58, 3), (-0.36, 17), (0.07, 18)], 3, 3)
    add_loft(part, loft, ts, 28, FELL, mat_head)

    for sgn in (1.0, -1.0):
        def mx(v):
            return Vector((v[0] * sgn, v[1], v[2]))

        def th_of(a):
            return a if sgn > 0 else math.pi - a
        # glowing eyes sunk into the sockets
        ep = loft.point(eye_t, th_of(eye_th))
        en = loft.normal(eye_t, th_of(eye_th))

        add_ellipsoid(part, ep + en * 0.006, (0.024, 0.024, 0.024), GLUT, 8, 6)
        # two pairs of tusks: big forward pair curling up, second pair raking out and forward
        add_horn(part, mx((0.085, -0.515, -0.020)), mx((0.270, -0.530, -0.095)), mx((0.280, -0.645, 0.130)),
                 0.033, HORN, 7, 7, 0.75)
        add_horn(part, mx((0.105, -0.385, -0.020)), mx((0.250, -0.365, -0.105)), mx((0.305, -0.505, -0.010)),
                 0.025, HORN, 6, 6, 0.75)
        # upper teeth: cheek row, fang
        for i in range(9):
            y = -0.615 + i * 0.037
            th = -HALF_PI + sgn * 1.0
            p = loft.point(y, th)
            big = 1.0 + 0.6 * sm(5.0, 8.0, float(i))
            ln = 0.030 * big * (0.85 + 0.3 * rng.r())
            add_horn(part, p + Vector((-0.012 * sgn, 0.0, 0.012)),
                     p + Vector((-0.012 * sgn, 0.0, -ln * 0.5)),
                     p + Vector((-0.008 * sgn, rng.u(-0.006, 0.006), -ln)),

                     0.011 * big, HORN, 4, 1)
        add_horn(part, mx((0.078, -0.605, -0.030)), mx((0.082, -0.615, -0.075)), mx((0.080, -0.600, -0.120)),
                 0.017, HORN, 5, 3, 0.8)
        for x in (0.020, 0.052):
            add_horn(part, mx((x, -0.648, -0.020)), mx((x, -0.655, -0.040)), mx((x, -0.655, -0.058)),
                     0.010, HORN, 4, 1)
        # cheek callus
        add_plate(part, loft, -0.135, th_of(0.18), 0.055, 0.30, 0.012, rng, HAUT, 10)

    # torn ears: right one notched, left one half ripped off
    for sgn, length, wl, wr in (
            (1.0, 0.235, (0.55, 0.82, 0.96, 1.0, 0.92, 0.78, 0.52, 0.26),
             (0.55, 0.82, 0.95, 0.40, 0.86, 0.70, 0.22, 0.20)),
            (-1.0, 0.150, (0.55, 0.84, 0.96, 0.90, 0.38, 0.30),
             (0.55, 0.80, 0.45, 0.88, 0.80, 0.34))):
        th = 0.86 if sgn > 0 else math.pi - 0.86

        bp = loft.point(-0.075, th)
        bn = loft.normal(-0.075, th)
        direction = bn * 0.75 + Vector((0.45 * sgn, 0.40, 0.20))
        facing = Vector((0.55 * sgn, -0.80, 0.25))
        add_ear(part, bp - bn * 0.01, direction, facing, length, 0.100, wl, wr, 0.045)

    # nose pad, snout plate, scars (one runs across the left eye)
    add_ellipsoid(part, Vector((0.0, -0.655, 0.014)), (0.050, 0.032, 0.036), HAUT, 10, 6)
    add_plate(part, loft, -0.445, HALF_PI, 0.075, 0.55, 0.012, rng, HAUT, 12)
    add_scar(part, loft, -0.20, math.pi - 1.20, -0.39, math.pi - 0.30, 0.011, 0.012, 0.02)
    add_scar(part, loft, -0.50, 0.25, -0.33, 0.55, 0.009, 0.009, 0.03)
    add_scar(part, loft, -0.05, 0.25, 0.06, 0.80, 0.011, 0.010, 0.0)
    # short nape quills so the mane runs onto the skull
    for t, ln in ((0.03, 0.11), (-0.04, 0.095), (-0.11, 0.08), (-0.17, 0.06)):
        add_quill(part, loft, t, HALF_PI, ln, 0.95, rng, 5)
    return part.finish(mats)



# ---- 3. lower jaw -------------------------------------------------------------
def build_jaw(mats):
    part = Part("ReisserKiefer")
    rng = Rng(37)
    keys = [
        (-0.515, _torso_key(0.070, -0.015, -0.060, -0.03, 2.2)),
        (-0.46, _torso_key(0.114, -0.010, -0.075, -0.03, 2.4)),
        (-0.36, _torso_key(0.126, -0.010, -0.085, -0.03, 2.4)),
        (-0.22, _torso_key(0.156, -0.010, -0.110, -0.04, 2.3)),
        (-0.10, _torso_key(0.208, 0.000, -0.150, -0.05, 2.2)),
        (0.00, _torso_key(0.214, 0.030, -0.150, -0.05, 2.0)),
        (0.06, _torso_key(0.170, 0.030, -0.110, -0.04, 2.0)),
    ]


    def disp(p, c, t, th):
        d = p - c
        if d.length < 1e-6:
            return p
        d.normalize()
        q = Vector((abs(p.x), p.y, p.z))
        r = p + d * (0.016 * bump(q, Vector((0.20, -0.03, -0.08)), 0.075))   # masseter
        if d.z > 0.0 and p.y < -0.03:                                       # sunken mouth floor
            hw = max(spline(keys, t)[2], 1e-4)
            f = 1.0 - sm(0.55, 0.85, abs(p.x) / hw)
            r.z -= 0.022 * f * sm(-0.03, -0.10, p.y) * (1.0 - sm(-0.46, -0.50, p.y))
        return r
    loft = Loft('Y', keys, 0.05, 0.06, disp)

    def mat_jaw(c, n):
        if c.y < -0.04 and n.z > 0.55:

            return FLEISCH if abs(c.x) < spline(keys, c.y)[2] * 0.74 else HAUT
        return FELL
    ts = tlist(-0.515, 0.06, 0.05, 0.06, [(0.0, 19)], 3, 3)
    add_loft(part, loft, ts, 18, FELL, mat_jaw)

    for sgn in (1.0, -1.0):
        for i in range(8):                                   # cheek teeth, bone-cracking molars at the back
            y = -0.445 + i * 0.040
            p = loft.point(y, HALF_PI - sgn * 1.0)
            big = 1.0 + 0.7 * sm(4.0, 7.0, float(i))
            ln = 0.028 * big * (0.85 + 0.3 * rng.r())
            add_horn(part, p + Vector((-0.010 * sgn, 0.0, -0.012)),
                     p + Vector((-0.010 * sgn, 0.0, ln * 0.5)),
                     p + Vector((-0.008 * sgn, rng.u(-0.006, 0.006), ln)),
                     0.011 * big, HORN, 4, 1)
        add_horn(part, Vector((0.058 * sgn, -0.485, -0.030)), Vector((0.066 * sgn, -0.500, 0.020)),

                 Vector((0.064 * sgn, -0.490, 0.062)), 0.015, HORN, 5, 3, 0.8)     # lower fang
        add_horn(part, Vector((0.022 * sgn, -0.500, -0.030)), Vector((0.022 * sgn, -0.508, 0.0)),
                 Vector((0.022 * sgn, -0.508, 0.016)), 0.009, HORN, 4, 1)

    # tongue
    rings = []
    n = 9
    for i in range(n):
        s = i / (n - 1)
        y = -0.06 - 0.375 * s
        w = 0.058 - 0.014 * s
        zc = -0.024 + 0.008 * math.sin(s * 5.0)
        ring = []
        for j in range(8):
            a = TAU * j / 8
            ring.append(Vector((w * math.cos(a), y,

                                zc + 0.013 * math.sin(a) - 0.006 * (math.cos(a) ** 8))))
        rings.append(ring)
    add_tube(part, rings, Vector((0.0, -0.03, -0.035)), Vector((0.0, -0.462, -0.022)), FLEISCH)
    return part.finish(mats)


# ---- 4-7. legs (right side) -----------------------------------------------------
def build_front_upper(mats):
    part = Part("ReisserVornOben")
    rng = Rng(41)
    keys = [   # z, [cx, cy, rx out, rx in, ry back, ry front, exponent]
        (-0.645, [0.000, 0.000, 0.080, 0.080, 0.090, 0.085, 2.0]),
        (-0.55, [0.000, 0.005, 0.090, 0.088, 0.104, 0.094, 2.0]),
        (-0.42, [0.000, 0.012, 0.090, 0.085, 0.118, 0.090, 2.0]),
        (-0.25, [0.005, 0.022, 0.104, 0.092, 0.152, 0.106, 2.1]),
        (-0.10, [0.000, 0.012, 0.114, 0.098, 0.176, 0.134, 2.2]),

        (0.02, [-0.010, 0.000, 0.120, 0.100, 0.190, 0.160, 2.2]),
        (0.12, [-0.030, 0.000, 0.102, 0.090, 0.160, 0.140, 2.1]),
        (0.20, [-0.050, 0.000, 0.080, 0.080, 0.130, 0.120, 2.0]),
    ]
    loft = Loft('Z', keys, 0.095, 0.10)
    add_loft(part, loft, tlist(-0.645, 0.20, 0.095, 0.10, [(0.10, 17)], 3, 4), 18, FELL)
    add_plate(part, loft, -0.02, 0.05, 0.125, 1.00, 0.022, rng, HAUT, 16)        # shoulder plate
    add_plate(part, loft, -0.30, -0.15, 0.070, 0.70, 0.014, rng, HAUT, 10)
    add_scar(part, loft, -0.40, 0.9, -0.22, 1.5, 0.010, 0.010, 0.04)
    add_scar(part, loft, -0.14, -1.3, 0.04, -0.9, 0.010, 0.010, 0.0)
    return part.finish(mats)


def build_front_lower(mats):
    part = Part("ReisserVornUnten")
    keys = [

        (-0.52, [0.000, -0.010, 0.060, 0.060, 0.060, 0.064, 2.0]),
        (-0.44, [0.000, 0.000, 0.062, 0.062, 0.068, 0.062, 2.0]),
        (-0.30, [0.000, 0.006, 0.068, 0.066, 0.082, 0.066, 2.0]),
        (-0.12, [0.000, 0.012, 0.086, 0.080, 0.106, 0.078, 2.0]),
        (0.00, [0.000, 0.012, 0.092, 0.090, 0.110, 0.092, 2.0]),
        (0.10, [0.000, 0.010, 0.085, 0.085, 0.095, 0.085, 2.0]),
    ]
    loft = Loft('Z', keys, 0.04, 0.10)
    add_loft(part, loft, tlist(-0.52, 0.10, 0.04, 0.10, [(0.0, 14)], 2, 3), 16, FELL)
    add_paw(part, -0.005, SOLE_FRONT, 1.0)
    # dew claw (inner side) and bony elbow spur
    add_horn(part, Vector((-0.048, 0.010, -0.445)), Vector((-0.095, 0.020, -0.470)),
             Vector((-0.090, 0.000, -0.520)), 0.014, HORN, 5, 3, 0.8)
    add_horn(part, Vector((0.0, 0.085, -0.010)), Vector((0.0, 0.170, 0.000)), Vector((0.0, 0.195, 0.075)),
             0.024, HORN, 5, 3, 0.8)
    add_scar(part, loft, -0.36, 0.3, -0.16, -0.3, 0.009, 0.009, 0.03)

    return part.finish(mats)


def build_hind_upper(mats):
    part = Part("ReisserHintenOben")
    keys = [
        (-0.575, [0.000, -0.010, 0.080, 0.080, 0.085, 0.090, 2.0]),
        (-0.48, [0.000, -0.010, 0.088, 0.085, 0.098, 0.104, 2.0]),
        (-0.36, [0.000, 0.000, 0.090, 0.086, 0.126, 0.104, 2.0]),
        (-0.20, [0.000, 0.015, 0.094, 0.090, 0.172, 0.132, 2.1]),
        (-0.05, [-0.010, 0.020, 0.094, 0.100, 0.195, 0.155, 2.2]),
        (0.05, [-0.030, 0.020, 0.084, 0.100, 0.160, 0.135, 2.1]),
        (0.13, [-0.050, 0.010, 0.066, 0.090, 0.105, 0.100, 2.0]),
    ]
    loft = Loft('Z', keys, 0.095, 0.09)
    add_loft(part, loft, tlist(-0.575, 0.13, 0.095, 0.09, [(0.04, 16)], 3, 4), 18, FELL)

    for k in range(3):                                            # old bite on the haunch
        add_scar(part, loft, -0.30 + 0.01 * k, 0.9 - 0.5 * k, -0.14 + 0.01 * k, 0.6 - 0.5 * k,
                 0.010, 0.010, 0.03)
    return part.finish(mats)


def build_hind_lower(mats):
    part = Part("ReisserHintenUnten")
    keys = [
        (-0.56, [0.000, 0.020, 0.052, 0.052, 0.054, 0.054, 2.0]),
        (-0.50, [0.000, 0.030, 0.052, 0.052, 0.058, 0.054, 2.0]),
        (-0.40, [0.000, 0.078, 0.050, 0.050, 0.062, 0.052, 2.0]),
        (-0.31, [0.000, 0.125, 0.056, 0.056, 0.090, 0.056, 2.0]),
        (-0.24, [0.000, 0.112, 0.058, 0.058, 0.072, 0.062, 2.0]),
        (-0.12, [0.000, 0.050, 0.074, 0.072, 0.094, 0.080, 2.0]),
        (0.00, [0.000, 0.000, 0.088, 0.086, 0.100, 0.098, 2.0]),

        (0.095, [0.000, 0.000, 0.082, 0.082, 0.090, 0.090, 2.0]),
    ]
    loft = Loft('Z', keys, 0.04, 0.095)
    add_loft(part, loft, tlist(-0.56, 0.095, 0.04, 0.095, [(0.0, 18)], 2, 3), 16, FELL)
    add_paw(part, 0.030, SOLE_HIND, 0.90)
    # bony spur on the hock
    add_horn(part, Vector((0.0, 0.185, -0.320)), Vector((0.0, 0.275, -0.315)), Vector((0.0, 0.295, -0.230)),
             0.022, HORN, 5, 3, 0.8)
    add_scar(part, loft, -0.20, 0.5, -0.06, -0.2, 0.009, 0.009, 0.03)
    return part.finish(mats)


# ---- public API -----------------------------------------------------------------
def build():
    """Build all seven rigid parts at the scene origin and return them as a list of objects."""
    mats = get_materials()

    objs = [
        build_torso(mats),
        build_head(mats),
        build_jaw(mats),
        build_front_upper(mats),
        build_front_lower(mats),
        build_hind_upper(mats),
        build_hind_lower(mats),
    ]
    for ob in objs:
        tris = ob["triangles"]
        flag = "" if tris <= BUDGET[ob.name] else "  ** OVER BUDGET **"
        print("%-20s %5d / %5d triangles%s" % (ob.name, tris, BUDGET[ob.name], flag))
    print("Jaw hinge relative to neck joint (ReisserKiefer origin in ReisserKopf space): "
          "(%.3f, %.3f, %.3f)" % JAW_HINGE[:])
    return objs



def preview(objs):
    """Assemble the parts into a standing beast (paws on z = 0) with mirrored left legs."""
    o = {ob.name: ob for ob in objs}
    body = o["ReisserKoerper"]
    body.location = (0.0, 0.0, GROUND)

    def attach(child, parent, loc, rot_x=0.0, mirror=False):
        child.parent = parent
        child.location = loc
        child.rotation_euler = (math.radians(rot_x), 0.0, 0.0)
        child.scale = (-1.0, 1.0, 1.0) if mirror else (1.0, 1.0, 1.0)

    def twin(ob):
        name = ob.name + "_Links"

        old = bpy.data.objects.get(name)
        if old is not None:
            bpy.data.objects.remove(old, do_unlink=True)
        c = ob.copy()                       # shares the mesh, mirrored by scale
        c.name = name
        for col in ob.users_collection:
            col.objects.link(c)
        return c

    attach(o["ReisserKopf"], body, NECK, 12.0)
    attach(o["ReisserKiefer"], o["ReisserKopf"], JAW_HINGE, 24.0)
    attach(o["ReisserVornOben"], body, SHOULDER)
    attach(o["ReisserVornUnten"], o["ReisserVornOben"], ELBOW)
    attach(o["ReisserHintenOben"], body, HIP)
    attach(o["ReisserHintenUnten"], o["ReisserHintenOben"], KNEE)
    extra = []

    for up, low, joint, mid in (("ReisserVornOben", "ReisserVornUnten", SHOULDER, ELBOW),
                                ("ReisserHintenOben", "ReisserHintenUnten", HIP, KNEE)):
        u = twin(o[up])
        attach(u, body, Vector((-joint.x, joint.y, joint.z)), 0.0, True)
        lw = twin(o[low])
        attach(lw, u, mid)
        extra += [u, lw]
    return extra


if __name__ == "__main__":
    preview(build())