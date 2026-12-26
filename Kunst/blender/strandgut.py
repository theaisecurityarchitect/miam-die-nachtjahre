# Elven shipwreck props - "Seven swan ships on the black beach"
# Blender 5.x, self-contained (bpy, bmesh, mathutils, math only).
# build() -> [Schwanenwrack, Lampe, Ruderboot, Treibgut, Plankentor]
# Conventions: metres, Z up, front faces -Y, origin at ground centre.
# Material slots (same order on every object):
#   0 Schiffsholz, 1 Silber, 2 Glut, 3 Seil, 4 Fels

import math
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

PI = math.pi
TAU = 2.0 * math.pi
MAT_NAMES = ('Schiffsholz', 'Silber', 'Glut', 'Seil', 'Fels')
WOOD, SILVER, GLOW, ROPE, ROCK = range(5)

BUDGET = {'Schwanenwrack': 30000, 'Lampe': 6000, 'Ruderboot': 5000,
          'Treibgut': 5000, 'Plankentor': 6000}


# --------------------------------------------------------------------------
# small utilities
# --------------------------------------------------------------------------
def V(x, y, z):
    return Vector((x, y, z))


class Rng:
    """Deterministic xorshift32 (the random module is deliberately not used)."""

    def __init__(self, seed):
        self.s = ((seed * 2654435761) ^ 0x9E3779B9) & 0xFFFFFFFF or 1


    def r(self):
        s = self.s
        s ^= (s << 13) & 0xFFFFFFFF
        s ^= s >> 17
        s ^= (s << 5) & 0xFFFFFFFF
        self.s = s
        return s / 4294967296.0

    def u(self, a, b):
        return a + (b - a) * self.r()

    def pm(self, a):
        return (2.0 * self.r() - 1.0) * a



def lerp(a, b, f):
    return a + (b - a) * f


def cr(P, t):
    """Catmull-Rom through the list P (floats or Vectors), t in [0, len-1]."""
    n = len(P)
    i = max(0, min(n - 2, int(math.floor(t))))
    f = t - i
    p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)]
    return 0.5 * ((2.0 * p1) + (p2 - p0) * f
                  + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * (f * f)
                  + (3.0 * p1 - p0 - 3.0 * p2 + p3) * (f * f * f))


def spline(P, n):

    return [cr(P, (len(P) - 1) * i / n) for i in range(n + 1)]


def leaf_w(s, peak=0.4):
    """Leaf / feather width profile, 0 at both ends, 1 at 'peak'."""
    s = min(max(s, 0.0), 1.0)
    if s < peak:
        return math.sin(0.5 * PI * s / peak) ** 0.8
    return max(math.cos(0.5 * PI * (s - peak) / (1.0 - peak)), 0.0) ** 0.9


def rot(rx=0.0, ry=0.0, rz=0.0):
    return Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ').to_matrix().to_4x4()


def trs(loc, rx=0.0, ry=0.0, rz=0.0):

    return Matrix.Translation(loc) @ rot(rx, ry, rz)


def aim(p0, p1, up=None):
    """Matrix at the midpoint of p0-p1 whose local X runs along p0->p1."""
    x = (p1 - p0).normalized()
    ref = up if up is not None else (V(0, 0, 1) if abs(x.z) < 0.95 else V(0, 1, 0))
    y = ref.cross(x).normalized()
    z = x.cross(y)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = (p0 + p1) * 0.5
    return m


def circle(n, phase=0.0):
    return [(math.cos(phase + TAU * i / n), math.sin(phase + TAU * i / n)) for i in range(n)]



RECT = [(-1.0, -0.78), (-0.78, -1.0), (0.78, -1.0), (1.0, -0.78),
        (1.0, 0.78), (0.78, 1.0), (-0.78, 1.0), (-1.0, 0.78)]   # chamfered square


class Group:
    """Everything created inside the 'with' block is transformed by M afterwards."""

    def __init__(self, bm, M):
        self.bm, self.M = bm, M

    def __enter__(self):
        self.n = len(self.bm.verts)
        return self


    def __exit__(self, *exc):
        vs = list(self.bm.verts)[self.n:]
        if vs:
            bmesh.ops.transform(self.bm, matrix=self.M, verts=vs)
        return False


# --------------------------------------------------------------------------
# mesh primitives (all produce closed shells so normals can be made outward)
# --------------------------------------------------------------------------
def face(bm, vs, mat, smooth=False):
    try:
        f = bm.faces.new(vs)
    except ValueError:
        return None
    f.material_index = mat

    f.smooth = smooth
    return f


def loft(bm, rings, mat, smooth=False, caps=(True, True), loop=False):
    vr = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    pairs = list(zip(vr, vr[1:]))
    if loop:
        pairs.append((vr[-1], vr[0]))
    for a, b in pairs:
        for j in range(n):
            k = (j + 1) % n
            face(bm, (a[j], a[k], b[k], b[j]), mat, smooth)
    if not loop:
        if caps[0]:

            face(bm, vr[0][::-1], mat, False)
        if caps[1]:
            face(bm, vr[-1], mat, False)
    return vr


def frames(pts, up=None):
    n = len(pts)
    T = []
    for i in range(n):
        t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        T.append(t.normalized() if t.length > 1e-9 else V(0, 0, 1))
    ref = up if up is not None else (V(0, 0, 1) if abs(T[0].z) < 0.9 else V(1, 0, 0))
    N = ref - T[0] * ref.dot(T[0])
    if N.length < 1e-6:
        N = T[0].orthogonal()

    N.normalize()
    out = []
    for i in range(n):
        N = N - T[i] * N.dot(T[i])
        if N.length < 1e-6:
            N = T[i].orthogonal()
        N.normalize()
        out.append((T[i], N.copy(), T[i].cross(N)))
    return out


def sweep(bm, pts, radii, shape, mat, smooth=True, up=None, caps=(True, True),
          jag=(0.0, 0.0), rng=None):
    """Sweep a 2D 'shape' along pts. radii: float, (a, b) or a list of those."""
    fr = frames(pts, up)
    rings = []

    last = len(pts) - 1
    for i, p in enumerate(pts):
        r = radii[i] if isinstance(radii, list) else radii
        ra, rb = (r[0], r[1]) if not isinstance(r, (int, float)) else (r, r)
        T, N, B = fr[i]
        ring = [p + N * (x * ra) + B * (y * rb) for x, y in shape]
        if rng is not None:
            if i == 0 and jag[0] > 0.0:
                ring = [q + T * rng.u(0.0, jag[0]) for q in ring]
            if i == last and jag[1] > 0.0:
                ring = [q - T * rng.u(0.0, jag[1]) for q in ring]
        rings.append(ring)
    return loft(bm, rings, mat, smooth, caps)


def lathe(bm, M, prof, n, mat, smooth=False, rng=None, jit=0.0, twist=0.0):

    """Revolve profile [(r, z), ...] around local Z. Faceted by default."""
    rings = []
    for i, (r, z) in enumerate(prof):
        ring = []
        for j in range(n):
            a = TAU * j / n + twist * i
            k = 1.0 + (rng.pm(jit) if rng else 0.0)
            dz = rng.pm(jit * 0.25) * r if rng else 0.0
            ring.append(M @ V(math.cos(a) * r * k, math.sin(a) * r * k, z + dz))
        rings.append(ring)
    return loft(bm, rings, mat, smooth)


def torus(bm, M, R, r, nseg, nside, mat, ry=None, rz=None):
    ry = R if ry is None else ry
    rz = r if rz is None else rz

    rings = []
    for i in range(nseg):
        a = TAU * i / nseg
        c = V(math.cos(a) * R, math.sin(a) * ry, 0.0)
        rad = V(math.cos(a), math.sin(a), 0.0)
        rings.append([M @ (c + rad * (math.cos(TAU * j / nside) * r) + V(0, 0, math.sin(TAU * j / nside) * rz))
                      for j in range(nside)])
    return loft(bm, rings, mat, True, loop=True)


def plank(bm, M, L, W, T, mat=WOOD, rng=None, jag=(0.0, 0.0), bev=0.012,
          bow=0.0, twist=0.0, segs=1, taper=1.0):
    """Bevelled board. Local X = length, Y = width, Z = thickness.
    jag = splinter depth at the -X / +X end (uneven, broken ends)."""
    hw, ht = W * 0.5, T * 0.5
    bev = min(bev, hw * 0.4, ht * 0.4)

    j1 = rng.pm(hw * 0.25) if rng else 0.0
    j2 = rng.pm(hw * 0.25) if rng else 0.0
    ys = [-hw + bev, -hw / 3.0 + j1, hw / 3.0 + j2, hw - bev]
    rings = []
    for i in range(segs + 1):
        s = i / segs
        x = (s - 0.5) * L
        offs = [0.0] * 6
        if rng is not None:
            if i == 0 and jag[0] > 0.0:
                offs = [rng.u(0.0, jag[0]) for _ in range(6)]
            if i == segs and jag[1] > 0.0:
                offs = [-rng.u(0.0, jag[1]) for _ in range(6)]
        ws = lerp(1.0, taper, s)
        zb = bow * (1.0 - (2.0 * s - 1.0) ** 2)
        ca, sa = math.cos(twist * (s - 0.5)), math.sin(twist * (s - 0.5))

        raw = [(offs[k + 1], ys[k] * ws, ht) for k in range(4)]
        raw += [(offs[5], hw * ws, ht - bev), (offs[5], hw * ws, -ht + bev)]
        raw += [(offs[k + 1], ys[k] * ws, -ht) for k in (3, 2, 1, 0)]
        raw += [(offs[0], -hw * ws, -ht + bev), (offs[0], -hw * ws, ht - bev)]
        rings.append([M @ V(x + o, y * ca - z * sa, y * sa + z * ca + zb) for o, y, z in raw])
    vr = loft(bm, rings, mat, False, caps=(False, False))
    for ring in (vr[0], vr[-1]):       # end caps as planar splinter facets
        top, bot = ring[0:4], [ring[9], ring[8], ring[7], ring[6]]
        for k in range(3):
            face(bm, (top[k], top[k + 1], bot[k + 1], bot[k]), mat)
        face(bm, (top[3], ring[4], ring[5], bot[3]), mat)
        face(bm, (ring[11], top[0], bot[0], ring[10]), mat)
    return vr


def blade(bm, pts, widths, nrm, mat, th=0.014, cup=0.0, ridge=1.0, smooth=False):

    """Leaf / feather blade with a raised quill ridge. nrm = facing direction hint."""
    n = len(pts)
    rings = []
    for i, p in enumerate(pts):
        T = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        nh = nrm[i] if isinstance(nrm, list) else nrm
        S = nh.cross(T)
        if S.length < 1e-6:
            S = T.orthogonal()
        S.normalize()
        N = T.cross(S)
        w = max(widths[i], 0.004)
        e = N * (cup * w)
        rings.append([p - S * w + e, p - N * (th * 0.5), p + S * w + e, p + N * (th * ridge)])
    return loft(bm, rings, mat, smooth)



def rope(bm, ctrl, r=0.02, sides=5, step=0.13, mat=ROPE):
    length = sum((b - a).length for a, b in zip(ctrl, ctrl[1:]))
    pts = spline(ctrl, max(4, int(length / step)))
    return sweep(bm, pts, r, circle(sides), mat, True)


def sag(a, b, s, k=4):
    return [a.lerp(b, i / k) - V(0, 0, s * 4.0 * (i / k) * (1.0 - i / k)) for i in range(k + 1)]


def mound(bm, c, rx, ry, h, rng, n=12, rz=0.0, mat=ROCK):
    """Low heap of black sand; bottom ring sits just below the ground."""
    ca, sa = math.cos(rz), math.sin(rz)
    rings = []
    for fr, fz in ((1.0, -0.08), (0.96, 0.02), (0.8, 0.3), (0.58, 0.66), (0.33, 0.9), (0.1, 1.0)):

        ring = []
        for j in range(n):
            a = TAU * j / n
            k = 1.0 + rng.pm(0.09)
            x, y = math.cos(a) * rx * fr * k, math.sin(a) * ry * fr * k
            z = fz if fz < 0.0 else h * fz * (1.0 + rng.pm(0.12))
            ring.append(c + V(x * ca - y * sa, x * sa + y * ca, z))
        rings.append(ring)
    return loft(bm, rings, mat, True)


def pebble(bm, c, r, rng):
    lathe(bm, trs(c, rng.pm(25), rng.pm(25), rng.u(0, 360)),
          [(r * 0.35, -r * 0.35), (r, 0.0), (r * 0.8, r * 0.4), (r * 0.3, r * 0.62)],
          6, ROCK, False, rng, 0.18)



# --------------------------------------------------------------------------
# hull surface shared by the swan ship and the rowing boat
# --------------------------------------------------------------------------
class Hull:
    """P(u, t, side): u along the keel, t = 0 keel .. 1 sheer, side = -1 / +1."""

    def __init__(self, fb, fk, fs, frake, p=0.8, q=1.2):
        self.fb, self.fk, self.fs, self.frake, self.p, self.q = fb, fk, fs, frake, p, q

    def P(self, u, t, side):
        zk, zs = self.fk(u), self.fs(u)
        if t > 1.0:
            return V(u + self.frake(u), side * self.fb(u), zs + (t - 1.0) * (zs - zk))
        a = max(t, 0.0) * 0.5 * PI
        f = math.sin(a) ** self.p

        g = 1.0 - max(math.cos(a), 0.0) ** self.q
        return V(u + self.frake(u) * g, side * self.fb(u) * f, zk + (zs - zk) * g)

    def N(self, u, t, side):
        e = 2e-3
        tt = min(max(t, 2.0 * e), 1.0 - 2.0 * e)
        du = self.P(u + e, tt, side) - self.P(u - e, tt, side)
        dt = self.P(u, tt + e, side) - self.P(u, tt - e, side)
        n = du.cross(dt)
        if n.length < 1e-12:
            return V(0, side, 0)
        n.normalize()
        p = self.P(u, tt, side)
        out = p - V(p.x, 0.0, self.fs(u)) + V(0, side * 0.02, -0.02)
        return n if n.dot(out) >= 0.0 else -n



def strake(bm, H, side, t0, t1, ua, ub, th, rng, first=False, jag=(0.0, 0.0), step=0.3, ov=0.014):
    """One clinker plank: a closed strip whose lower edge laps over the plank below."""
    n = max(2, int(math.ceil((ub - ua) / step)))
    lo = 0.0 if first else th
    tl = max(t0 - (0.0 if first else ov), 0.004)
    rings = []
    for i in range(n + 1):
        u = ua + (ub - ua) * i / n
        uh = ul = u
        if i == 0 and jag[0] > 0.0:
            uh, ul = u + rng.u(0, jag[0]), u + rng.u(0, jag[0])
        if i == n and jag[1] > 0.0:
            uh, ul = u - rng.u(0, jag[1]), u - rng.u(0, jag[1])
        pu, nu = H.P(uh, t1, side), H.N(uh, t1, side)
        pl, nl = H.P(ul, tl, side), H.N(ul, tl, side)

        pl2 = H.P(ul, tl + (t1 - tl) * 0.16, side)
        rings.append([pu, pu + nu * th, pl2 + nl * (lo + th), pl + nl * (lo + th * 0.55), pl + nl * lo])
    loft(bm, rings, WOOD, True)


def rib(bm, H, u, t_neg, t_pos, half, rng, step=0.1, jag=0.1):
    """Frame timber following the inside of the hull from side -1 over the keel to side +1."""
    pts = []
    for side, tm in ((-1, t_neg), (1, t_pos)):
        k = max(2, int(math.ceil(tm / step)))
        seq = [max(tm * j / k, 0.04) for j in range(k + 1)]
        if side < 0:
            seq = seq[::-1]
        for j, t in enumerate(seq):
            if side > 0 and j == 0:
                continue

            pts.append(H.P(u, t, side) - H.N(u, t, side) * half[1])
    sweep(bm, pts, (half[0], half[1]), RECT, WOOD, False, up=V(1, 0, 0), jag=(jag, jag), rng=rng)


def hull_feather(bm, H, side, u0, u1, t0, t1, wt, mat=WOOD, n=9, base=0.045, lift=0.075,
                 quill=True, peak=0.35):
    """Relief feather carved onto the planking, following the hull surface."""
    rings, ridge = [], []
    for i in range(n + 1):
        s = i / n
        u = lerp(u0, u1, s)
        t = lerp(t0, t1, s) + 0.03 * math.sin(PI * s)
        w = max(wt * leaf_w(s, peak), 0.004)
        nrm = H.N(u, t, side)
        k = 0.25 + 0.75 * leaf_w(s, peak)
        c = H.P(u, t, side)

        top = c + nrm * (base + lift * k)
        rings.append([H.P(u, min(t + w, 1.0), side) + nrm * base, c - nrm * 0.01,
                      H.P(u, t - w, side) + nrm * base, top])
        ridge.append(top)
    loft(bm, rings, mat, False)
    if quill:
        sweep(bm, ridge, [0.013 * (1.0 - 0.7 * i / n) for i in range(n + 1)], circle(4, PI / 4), SILVER, True)


# --------------------------------------------------------------------------
# object finishing: normals, UVs, materials
# --------------------------------------------------------------------------
def get_material(name):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m

    m = bpy.data.materials.new(name)
    look = {'Schiffsholz': ((0.62, 0.55, 0.43, 1.0), 0.0, 0.62),
            'Silber': ((0.80, 0.83, 0.88, 1.0), 1.0, 0.28),
            'Glut': ((0.55, 0.85, 1.0, 1.0), 0.0, 0.15),
            'Seil': ((0.36, 0.31, 0.22, 1.0), 0.0, 0.9),
            'Fels': ((0.05, 0.05, 0.06, 1.0), 0.0, 0.8)}[name]
    m.diffuse_color = look[0]
    try:
        if hasattr(m, 'use_nodes') and not m.node_tree:
            m.use_nodes = True
        nt = m.node_tree
        bsdf = next((nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED'), None) if nt else None
        if bsdf is not None:
            def put(key, val):
                if key in bsdf.inputs:
                    bsdf.inputs[key].default_value = val

            put('Base Color', look[0])
            put('Metallic', look[1])
            put('Roughness', look[2])
            if name == 'Glut':
                put('Emission Color', (0.45, 0.8, 1.0, 1.0))
                put('Emission', (0.45, 0.8, 1.0, 1.0))
                put('Emission Strength', 12.0)
    except Exception:
        pass
    return m


def box_uv(bm):
    """Box projection, 1 UV unit = 1 metre."""
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:

        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for l in f.loops:
            co = l.vert.co
            if az >= ax and az >= ay:
                l[uv].uv = (co.x, co.y)
            elif ay >= ax:
                l[uv].uv = (co.x, co.z)
            else:
                l[uv].uv = (co.y, co.z)


def tri_count(bm):
    return sum(len(f.verts) - 2 for f in bm.faces)



def finish(bm, name, collection, centre_xy=True, ground=True):
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))   # every part is a closed shell
    xs = [v.co.x for v in bm.verts]
    ys = [v.co.y for v in bm.verts]
    zs = [v.co.z for v in bm.verts]
    off = V(-(min(xs) + max(xs)) * 0.5 if centre_xy else 0.0,
            -(min(ys) + max(ys)) * 0.5 if centre_xy else 0.0,
            -min(zs) if ground else 0.0)
    bmesh.ops.translate(bm, vec=off, verts=list(bm.verts))
    bm.normal_update()
    box_uv(bm)
    tris = tri_count(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    for mn in MAT_NAMES:
        mesh.materials.append(get_material(mn))
    try:
        mesh.set_sharp_from_angle(angle=math.radians(38.0))
    except Exception:
        pass
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj['triangles'] = tris
    if collection is not None:
        collection.objects.link(obj)
    return obj


# --------------------------------------------------------------------------
# 1  Schwanenwrack

# --------------------------------------------------------------------------
def build_schwanenwrack(collection):
    bm = bmesh.new()
    rng = Rng(11)
    Lh = 6.0
    CAM = 1                      # hull side that ends up facing -Y

    def q(u):
        return min(max(u, 0.0) / Lh, 1.0)

    H = Hull(lambda u: 1.72 * max(1.0 - q(u) ** 2.1, 0.0) ** 0.8,
             lambda u: 0.04 + 1.5 * q(u) ** 3.2,
             lambda u: 1.7 + 1.15 * q(u) ** 2.2,
             lambda u: 0.75 * q(u) ** 3.0)
    up = V(0, 0, 1)


    # ---- everything below is modelled in ship space (u = +X towards the bow) ----
    # clinker planking, torn open on the camera side
    NS, th = 9, 0.03
    tear = {2: (1.25, 2.05), 3: (0.95, 2.55), 4: (0.7, 3.0), 5: (0.62, 3.2), 6: (0.9, 2.7)}
    for side in (-1, 1):
        for k in range(NS):
            t0, t1 = k / NS, (k + 1) / NS
            if side == CAM:
                ua = rng.u(-0.2, 0.3) + (0.25 if k < 2 else 0.0)
            else:
                ua = 0.35 + 1.5 * math.sin(PI * (k + 0.5) / NS) ** 2 + rng.pm(0.2)
            spans = [(ua, 5.95)]
            if side == CAM and k in tear:
                g0, g1 = tear[k]
                spans = [(ua, g0 + rng.pm(0.12)), (g1 + rng.pm(0.15), 5.95)]
            for a, b in spans:

                if b - a < 0.15:
                    continue
                strake(bm, H, side, t0, t1, a, b, th, rng, first=(k == 0),
                       jag=(0.16, 0.0 if b > 5.9 else 0.16), step=0.27)

    # ribs (frames); the aft ones are snapped at different heights
    rib_u = [0.3, 0.95, 1.6, 2.25, 2.9, 3.55, 4.2, 4.85, 5.4]
    rib_top = {0: (0.5, 0.97), 1: (0.82, 1.0), 2: (1.0, 1.0)}
    for i, u in enumerate(rib_u):
        tn, tp = rib_top.get(i, (1.0, 1.0))
        rib(bm, H, u, tn, tp, (0.05, 0.06), rng, step=0.09)

    # keel and stem post in one sweep
    kp = [V(-0.5 + (Lh + 0.5) * i / 24, 0.0, H.fk(-0.5 + (Lh + 0.5) * i / 24) - 0.07) for i in range(25)]
    kp += [H.P(Lh, t / 10.0, 1) + V(0.06, 0, 0) for t in range(2, 11)]
    kr = [(lerp(0.085, 0.12, i / (len(kp) - 1)), lerp(0.13, 0.17, i / (len(kp) - 1))) for i in range(len(kp))]

    sweep(bm, kp, kr, RECT, WOOD, False, up=V(0, 1, 0), jag=(0.25, 0.0), rng=rng)

    # inner stringers and cross beams
    for side in (-1, 1):
        a = 0.25 if side == CAM else 1.3
        sp = [H.P(a + (5.3 - a) * i / 18, 0.56, side) - H.N(a + (5.3 - a) * i / 18, 0.56, side) * 0.15
              for i in range(19)]
        sweep(bm, sp, (0.035, 0.06), RECT, WOOD, False, up=up, jag=(0.2, 0.0), rng=rng)
    for u, tb in ((1.6, 0.86), (3.55, 0.84)):
        a = H.P(u, tb, -1) - H.N(u, tb, -1) * 0.1
        b = H.P(u, tb, 1) - H.N(u, tb, 1) * 0.1
        plank(bm, aim(a, b, up), (b - a).length, 0.2, 0.1, WOOD, rng, bev=0.02)

    # small foredeck: three boards with gaps
    for c0, c1 in ((-1.0, -0.36), (-0.32, 0.32), (0.36, 1.0)):
        rings = []

        for i in range(9):
            u = 4.25 + 1.5 * i / 8 + (rng.u(0, 0.25) if i == 0 else 0.0)
            p = H.P(u, 0.84, 1)
            hw = max(p.y - 0.05, 0.02)
            rings.append([V(p.x, c0 * hw, p.z), V(p.x, c1 * hw, p.z),
                          V(p.x, c1 * hw, p.z - 0.05), V(p.x, c0 * hw, p.z - 0.05)])
        loft(bm, rings, WOOD, False)

    # gunwale rails with a silver inlay strip
    for side in (-1, 1):
        a = 0.35 if side == CAM else 1.25
        rp, sp = [], []
        for i in range(25):
            u = a + (5.92 - a) * i / 24
            p, nr = H.P(u, 1.0, side), H.N(u, 1.0, side)
            rp.append(p + nr * 0.03 + up * 0.04)

            sp.append(p + nr * 0.094 + up * 0.04)
        sweep(bm, rp, (0.065, 0.055), RECT, WOOD, False, up=up, jag=(0.2, 0.0), rng=rng)
        sweep(bm, sp[1:], (0.012, 0.03), circle(4, PI / 4), SILVER, True, up=up)

    # ---- swan neck and head: the silhouette carrier ----
    NK = 0.69
    nc = [(6.22, 1.95), (6.72, 2.95), (6.98, 3.9), (6.9, 4.85), (6.62, 5.7), (6.6, 6.45),
          (6.93, 7.0), (7.45, 7.12), (7.86, 6.82), (8.06, 6.38), (8.14, 6.05)]
    nr_ = [(0.20, 0.30), (0.19, 0.27), (0.165, 0.215), (0.145, 0.18), (0.13, 0.155), (0.125, 0.15),
           (0.135, 0.165), (0.155, 0.2), (0.14, 0.17), (0.08, 0.085), (0.028, 0.03)]
    ncv = [V(a, 0.0, 1.95 + (b - 1.95) * NK) for a, b in nc]
    nrv = [Vector(r) for r in nr_]
    NN = 48
    neck = spline(ncv, NN)
    nrad = [tuple(cr(nrv, (len(nrv) - 1) * i / NN)) for i in range(NN + 1)]
    sweep(bm, neck, nrad, circle(12), WOOD, True, up=V(0, 1, 0))


    def neck_at(f):
        i = int(round(f * NN))
        return neck[i], nrad[i], i

    # silver collars
    for f in (0.1, 0.52, 0.86):
        _, _, i = neck_at(f)
        seg = neck[i - 1:i + 2]
        sweep(bm, seg, [(nrad[j][0] + 0.016, nrad[j][1] + 0.016) for j in range(i - 1, i + 2)],
              circle(12), SILVER, True, up=V(0, 1, 0))
    # silver whiplash inlay down both sides of the neck
    nfr = frames(neck, V(0, 1, 0))
    for side in (-1, 1):
        ip = []
        for i in range(6, 42):

            T, N, B = nfr[i]
            wav = math.sin((i - 6) / 36.0 * TAU * 1.5) * nrad[i][1] * 0.45
            lat = math.sqrt(max(1.0 - (wav / nrad[i][1]) ** 2, 0.0)) * nrad[i][0]
            ip.append(neck[i] + N * (side * (lat - 0.002)) + B * wav)
        sweep(bm, ip, [0.012 * leaf_w(i / 35.0, 0.5) + 0.004 for i in range(36)], circle(4), SILVER, True)
    # bill sheath, eyes and a crest of three silver feathers
    sweep(bm, neck[44:], [(nrad[j][0] + 0.008, nrad[j][1] + 0.008) for j in range(44, NN + 1)],
          circle(8), SILVER, True, up=V(0, 1, 0))
    hp, hr, hi = neck_at(0.74)
    for side in (-1, 1):
        lathe(bm, Matrix.Translation(hp + V(0.12, side * (hr[0] - 0.02), -0.02)) @ rot(-90.0 * side),
              [(0.05, 0.0), (0.04, 0.03), (0.012, 0.045)], 6, SILVER)
    for j, (ln, rise) in enumerate(((1.25, 0.55), (0.95, 0.2), (0.7, -0.08))):
        p0 = neck[hi - 2 - j] + V(0, 0, 0.1)
        cp = [p0, p0 + V(-ln * 0.4, 0, rise * 0.75 + 0.12), p0 + V(-ln * 0.8, 0, rise + 0.05),
              p0 + V(-ln, 0, rise - 0.12)]

        fp = spline(cp, 10)
        blade(bm, fp, [0.075 * leaf_w(i / 10.0, 0.3) for i in range(11)], V(0, 0, 1), SILVER,
              th=0.03, cup=0.25)

    # ---- folded wings: raised feathers above the sheer on both sides ----
    for side in (-1, 1):
        for i in range(7):
            ur = 5.72 - 0.2 * i
            ln = 2.0 + 0.2 * i
            rise = 1.6 - 0.21 * i
            root = H.P(ur, 1.0, side) + V(0, side * (0.03 + 0.022 * i), 0.02)
            ut = ur - ln
            tip = V(ut, side * (H.fb(ut) + 0.14 + 0.022 * i), H.fs(ut) + rise)
            mid = root.lerp(tip, 0.42) + V(0, side * 0.1, rise * 0.34 + 0.2)
            pts = spline([root, mid, tip], 12)
            wd = [0.19 * leaf_w(j / 12.0, 0.45) + 0.03 * (1 - j / 12.0) for j in range(13)]

            cut = 13
            if side == CAM and i in (2, 5):
                cut = 6            # snapped feathers
            elif side != CAM and i == 3:
                cut = 8
            blade(bm, pts[:cut], wd[:cut], V(0, side, 0), WOOD, th=0.035, cup=0.1, ridge=1.3)
            if cut == 13 and i % 2 == 0:
                sweep(bm, [p + V(0, side * 0.046, 0) for p in pts[1:12]],
                      [0.012 * (1 - 0.6 * j / 10.0) for j in range(11)], circle(4), SILVER, True)
        # silver shoulder coverts over the feather roots
        for i in range(4):
            ur = 5.78 - 0.33 * i
            root = H.P(ur, 0.97, side) + V(0, side * 0.2, 0.0)
            tip = root + V(-0.75, side * 0.05, 0.42 - 0.07 * i)
            pts = spline([root, root.lerp(tip, 0.5) + V(0, side * 0.04, 0.12), tip], 7)
            blade(bm, pts, [0.13 * leaf_w(j / 7.0, 0.5) for j in range(8)], V(0, side, 0), SILVER,

                  th=0.03, cup=0.15)
        # relief feathers carved into the planking below the rail
        for i in range(5):
            hull_feather(bm, H, side, 5.55 - 0.42 * i, 4.1 - 0.48 * i, 0.9, 0.8, 0.055)
        for i in range(4):
            hull_feather(bm, H, side, 5.25 - 0.5 * i, 3.3 - 0.55 * i, 0.74, 0.62, 0.06, quill=(i % 2 == 0))

    # ---- snapped mast stump with its partner beam ----
    mu = 2.0
    mb, mt = V(mu, 0.0, 0.05), V(mu - 0.22, 0.12, 3.75)
    mp = [mb.lerp(mt, i / 7.0) for i in range(8)]
    mr = [lerp(0.16, 0.135, i / 7.0) for i in range(8)]
    mp.append(mt + V(0.02, 0.0, -0.3))
    mr.append(0.05)
    sweep(bm, mp, mr, circle(10), WOOD, True, jag=(0.0, 0.0), rng=rng)
    for j in range(4):             # long splinters at the break

        a = TAU * j / 4 + 0.4
        b = mt + V(math.cos(a) * 0.1, math.sin(a) * 0.1, -0.1)
        sweep(bm, [b, b + V(rng.pm(0.04), rng.pm(0.04), 0.2), b + V(rng.pm(0.09), rng.pm(0.09), rng.u(0.35, 0.62))],
              [0.035, 0.024, 0.004], circle(4), WOOD, False)
    torus(bm, Matrix.Translation(mb.lerp(mt, 0.72)) @ rot(-2, -3.5, 0), 0.155, 0.03, 12, 5, SILVER)
    a = H.P(mu, 0.9, -1) - H.N(mu, 0.9, -1) * 0.1
    b = H.P(mu, 0.9, 1) - H.N(mu, 0.9, 1) * 0.1
    plank(bm, aim(a, b, up) @ Matrix.Translation(V(0, -0.25, 0)), (b - a).length, 0.22, 0.1, WOOD, rng, bev=0.02)

    # ---- pose: beached, heeled against the wall, bow riding up ----
    M = rot(0, 0, 6.0) @ rot(0, 4.0, 0) @ rot(-13.0, 0, 0) @ rot(0, 0, 180.0)
    bmesh.ops.transform(bm, matrix=M, verts=list(bm.verts))
    zmin = min(v.co.z for v in bm.verts)
    shift = Matrix.Translation(V(0, 0, -zmin - 0.16))     # keel bites into the sand
    bmesh.ops.transform(bm, matrix=shift, verts=list(bm.verts))
    W = shift @ M


    # ---- world-space dressing (gravity matters from here on) ----
    def gp(p, z=0.0):
        return V(p.x, p.y, z)

    # sand ploughed up by the bow and drifted along the hull
    bow = W @ V(5.0, 0.0, H.fk(5.0))
    mound(bm, gp(bow) + V(0.35, -0.15, 0), 2.5, 1.9, min(bow.z + 0.1, 0.8), rng, 16, 0.3)
    mid = W @ V(2.6, 1.0, 0.0)
    mound(bm, gp(mid) + V(0, -0.5, 0), 2.6, 1.0, 0.36, rng, 14, 0.12)
    aft = W @ V(0.2, 0.0, 0.0)
    mound(bm, gp(aft) + V(0.1, 0.2, 0), 1.3, 1.7, 0.26, rng, 12, 0.0)

    # the fallen upper mast lies in front of the wreck
    f0, f1 = gp(W @ V(4.3, 2.4, 0), 0.2), gp(W @ V(0.5, 2.6, 0), 0.15)
    fp = [f0.lerp(f1, i / 6.0) for i in range(7)]

    sweep(bm, fp, [lerp(0.13, 0.1, i / 6.0) for i in range(7)], circle(10), WOOD, True,
          jag=(0.3, 0.0), rng=rng)
    torus(bm, aim(fp[4], fp[5]) @ rot(0, 90, 0), 0.125, 0.026, 12, 5, SILVER)
    torus(bm, aim(fp[5], fp[6]) @ rot(0, 90, 0) @ Matrix.Translation(V(0, 0, 0.25)), 0.115, 0.022, 12, 5, SILVER)
    # planks torn out of the hull
    for (lu, lv, rz, ln) in ((1.2, 2.25, 14.0, 1.9), (2.6, 2.3, -9.0, 1.5), (-0.3, 1.5, 55.0, 1.2)):
        c = gp(W @ V(lu, lv, 0), 0.06)
        plank(bm, trs(c, rng.pm(5), rng.pm(4), rz), ln, 0.24, 0.035, WOOD, rng,
              jag=(0.2, 0.2), bow=0.06, segs=4)

    # ropes
    mtop = W @ mb.lerp(mt, 0.72)
    collar = W @ (neck_at(0.1)[0] + V(-0.3, 0, 0))
    rope(bm, sag(mtop, collar, 1.0, 6), 0.024)                        # slack forestay
    rail = W @ (H.P(1.75, 1.0, CAM) + V(0, 0.12, 0.12))
    g = gp(rail) + V(0.15, -0.25, 0.03)

    rope(bm, [mtop, mtop.lerp(rail, 0.5) + V(0, 0, -0.25), rail, rail + V(0.02, -0.1, -0.5),
              g + V(0, 0.08, 0.3), g, g + V(0.5, -0.3, 0), g + V(0.9, 0.05, 0), g + V(1.3, -0.25, 0)], 0.024)
    for (u, ln) in ((3.25, 1.25), (4.1, 0.8), (0.75, 0.95)):          # frayed ends hanging from the rail
        a = W @ (H.P(u, 1.0, CAM) + V(0, 0.13, 0.1))
        rope(bm, [a + V(0, 0.12, -0.02), a, a + V(0.02, -0.06, -ln * 0.5), a + V(0.06, -0.03, -ln)], 0.022)
        lathe(bm, Matrix.Translation(a + V(0.06, -0.03, -ln - 0.07)),
              [(0.01, 0.0), (0.045, 0.02), (0.03, 0.08)], 5, ROPE)
    # the prow lantern still glimmers under the swan's bill
    thr = W @ (neck_at(0.9)[0] + V(0, 0, -0.14))
    lc = thr + V(0, 0, -0.95)
    rope(bm, [thr + V(0, 0, 0.1), thr, thr.lerp(lc, 0.5), lc + V(0, 0, 0.2)], 0.016, 4)
    lathe(bm, Matrix.Translation(lc + V(0, 0, -0.22)),
          [(0.008, 0.0), (0.085, 0.13), (0.1, 0.24), (0.055, 0.37), (0.008, 0.43)], 6, GLOW)
    for j in range(3):
        a = TAU * j / 3
        d = V(math.cos(a), math.sin(a), 0)

        cp = [lc + V(0, 0, 0.22), lc + d * 0.13 + V(0, 0, 0.12), lc + d * 0.14 + V(0, 0, -0.06),
              lc + d * 0.05 + V(0, 0, -0.26)]
        blade(bm, spline(cp, 6), [0.045 * leaf_w(i / 6.0, 0.45) for i in range(7)], d, SILVER,
              th=0.012, cup=-0.3)
    return finish(bm, 'Schwanenwrack', collection, centre_xy=True, ground=False)


# --------------------------------------------------------------------------
# 2  Lampe
# --------------------------------------------------------------------------
def build_lampe(collection):
    bm = bmesh.new()
    rng = Rng(23)
    I = Matrix.Identity(4)
    # stone foot
    lathe(bm, I, [(0.44, 0.0), (0.56, 0.05), (0.54, 0.13), (0.43, 0.22), (0.25, 0.29), (0.04, 0.32)],

          10, ROCK, False, rng, 0.08, 0.2)
    lathe(bm, trs(V(0.2, -0.3, 0.0), 6, -8, 40), [(0.2, 0.0), (0.27, 0.05), (0.2, 0.17), (0.05, 0.22)],
          7, ROCK, False, rng, 0.1, 0.3)
    for a, d, r in ((0.6, 0.55, 0.1), (2.9, 0.5, 0.13), (4.6, 0.56, 0.08)):
        pebble(bm, V(math.cos(a) * d, math.sin(a) * d, r * 0.3), r, rng)

    z0, z1 = 0.22, 1.84
    Rc = [0.30, 0.115, 0.062, 0.05, 0.05, 0.062, 0.165]
    NP = 54
    for k in range(3):
        ph = TAU * k / 3 + 0.5
        pts, rad = [], []
        for i in range(NP + 1):
            s = i / NP
            a = ph + TAU * 1.55 * s ** 1.15
            R = cr(Rc, s * (len(Rc) - 1))

            pts.append(V(math.cos(a) * R, math.sin(a) * R, lerp(z0, z1, s)))
            rad.append(lerp(0.036, 0.02, s) + 0.012 * max(1.0 - s * 8.0, 0.0))
        sweep(bm, pts, rad, circle(6), SILVER, True)
        # roots gripping the stone
        b = pts[0]
        d = V(b.x, b.y, 0).normalized()
        side = V(-d.y, d.x, 0)
        for sgn, ln in ((0.0, 0.15), (0.9, 0.14), (-0.8, 0.12)):
            e = (d + side * sgn).normalized()
            sweep(bm, spline([b + V(0, 0, 0.05), b + e * (ln * 0.45) + V(0, 0, -0.03),
                              b + e * ln + V(0, 0, -0.16)], 5),
                  [0.03, 0.026, 0.021, 0.016, 0.011, 0.006], circle(5), SILVER, True)
        # reed leaves branching off the stem
        for f, ln, tw in ((0.34, 0.34, 0.9), (0.6, 0.27, -0.8)):
            p = pts[int(f * NP)]
            ang = math.atan2(p.y, p.x) + tw

            o = V(math.cos(ang), math.sin(ang), 0)
            cp = [p, p + o * (ln * 0.3) + V(0, 0, ln * 0.45), p + o * (ln * 0.62) + V(0, 0, ln * 0.85),
                  p + o * (ln * 0.95) + V(0, 0, ln * 0.92)]
            blade(bm, spline(cp, 7), [0.034 * leaf_w(j / 7.0, 0.35) for j in range(8)], o, SILVER,
                  th=0.012, cup=-0.35)
        # the stem opens into a petal that cups the crystal
        e = pts[-1]
        ang = math.atan2(e.y, e.x)
        o = V(math.cos(ang), math.sin(ang), 0)
        prof = [(0.165, z1), (0.215, 1.96), (0.225, 2.1), (0.175, 2.22), (0.125, 2.31), (0.16, 2.37)]
        cp = spline([o * r + V(0, 0, z) for r, z in prof], 14)
        nr = []
        for j in range(15):
            t = (cp[min(j + 1, 14)] - cp[max(j - 1, 0)]).normalized()
            nr.append((o - t * o.dot(t) + V(0, 0, -0.35 * t.dot(o))).normalized())
        blade(bm, cp, [0.012 + 0.105 * leaf_w(j / 14.0, 0.45) for j in range(15)], nr, SILVER,

              th=0.016, cup=-0.42, ridge=1.2, smooth=True)
        # inner calyx leaf between the petals
        ang2 = ang + PI / 3
        o2 = V(math.cos(ang2), math.sin(ang2), 0)
        prof2 = [(0.05, 1.6), (0.11, 1.72), (0.155, 1.88), (0.15, 2.02), (0.19, 2.1)]
        cp2 = spline([o2 * r + V(0, 0, z) for r, z in prof2], 8)
        blade(bm, cp2, [0.008 + 0.06 * leaf_w(j / 8.0, 0.5) for j in range(9)], o2, SILVER,
              th=0.012, cup=-0.35)
    # binding rings where the reeds meet
    torus(bm, Matrix.Translation(V(0, 0, 1.5)), 0.074, 0.016, 14, 5, SILVER)
    torus(bm, Matrix.Translation(V(0, 0, 1.6)), 0.08, 0.012, 14, 5, SILVER)
    lathe(bm, Matrix.Translation(V(0, 0, 1.6)), [(0.03, 0.0), (0.07, 0.05), (0.05, 0.14), (0.015, 0.2)],
          6, SILVER)
    # the glowing crystal: a tall faceted spindle with two small satellites
    lathe(bm, Matrix.Translation(V(0, 0, 1.79)),
          [(0.01, 0.0), (0.105, 0.14), (0.145, 0.3), (0.12, 0.42), (0.05, 0.53), (0.008, 0.57)],

          6, GLOW, False, None, 0.0, 0.26)
    for a, r, z, h in ((0.9, 0.1, 1.93, 0.2), (3.4, 0.095, 1.9, 0.16)):
        lathe(bm, trs(V(math.cos(a) * r, math.sin(a) * r, z), 14 * math.sin(a), -14 * math.cos(a), 0),
              [(0.006, 0.0), (0.04, h * 0.3), (0.035, h * 0.75), (0.006, h)], 5, GLOW)
    return finish(bm, 'Lampe', collection, centre_xy=False, ground=True)


# --------------------------------------------------------------------------
# 3  Ruderboot
# --------------------------------------------------------------------------
def oar_blade(bm, a, b, flat=None):
    """Leaf-shaped oar blade from a (neck) to b (tip)."""
    nrm = flat if flat is not None else V(0, 0, 1)
    pts = [a.lerp(b, i / 8.0) for i in range(9)]
    blade(bm, pts, [0.02 + 0.075 * leaf_w(i / 8.0, 0.6) for i in range(9)], nrm, WOOD, th=0.02, ridge=0.8)



def build_ruderboot(collection):
    bm = bmesh.new()
    rng = Rng(37)
    L = 2.86
    hl = L * 0.5
    CAM = -1

    def q(u):
        return min(abs(u) / hl, 1.0)

    def sg(u):
        return 1.0 if u >= 0 else -1.0

    H = Hull(lambda u: 0.53 * max(1.0 - q(u) ** 2.0, 0.0) ** 0.62,
             lambda u: 0.03 + 0.17 * q(u) ** 3.0,

             lambda u: 0.40 + 0.2 * q(u) ** 2.5,
             lambda u: sg(u) * 0.1 * q(u) ** 3.0, 0.85, 1.25)
    up = V(0, 0, 1)
    ue = hl * 0.975

    # clinker planking
    NS, th = 4, 0.014
    for side in (-1, 1):
        for k in range(NS):
            strake(bm, H, side, k / NS, (k + 1) / NS, -ue, ue, th, rng, first=(k == 0),
                   step=0.215, ov=0.03)
    # keel, with stem and stern curling up like fern tips
    kp = [V(-ue + 2 * ue * i / 14, 0.0, H.fk(-ue + 2 * ue * i / 14) - 0.02) for i in range(15)]
    sweep(bm, kp, (0.022, 0.03), RECT, WOOD, False, up=V(0, 1, 0))
    for sgn, curl in ((1.0, [(1.50, 0.62), (1.535, 0.8), (1.47, 0.95), (1.34, 0.97), (1.27, 0.87), (1.33, 0.8)]),
                      (-1.0, [(1.50, 0.62), (1.56, 0.78), (1.6, 0.9), (1.58, 1.0)])):

        base = [(1.2, H.fk(1.2) - 0.02), (1.36, 0.14), (1.455, 0.3), (1.49, 0.46)]
        cp = [V(sgn * a, 0.0, b) for a, b in base + curl]
        n = 18
        pts = spline(cp, n)
        rad = [(lerp(0.03, 0.012, (i / n) ** 2), lerp(0.045, 0.014, (i / n) ** 1.5)) for i in range(n + 1)]
        sweep(bm, pts, rad, RECT, WOOD, True, up=V(0, 1, 0))
        torus(bm, aim(pts[11], pts[12]) @ rot(0, 90, 0), 0.03, 0.008, 8, 4, SILVER, ry=0.036)
    # ribs, thwarts, gunwales
    for u in (-0.95, -0.35, 0.3, 0.9):
        rib(bm, H, u, 0.97, 0.97, (0.016, 0.018), rng, step=0.2, jag=0.0)
    for u in (-0.5, 0.55):
        a = H.P(u, 0.8, -1)
        b = H.P(u, 0.8, 1)
        plank(bm, aim(a, b, up), (b - a).length - 0.01, 0.2, 0.026, WOOD, rng, bev=0.008)
    for side in (-1, 1):
        rp, sp = [], []

        for i in range(15):
            u = -ue + 2 * ue * i / 14
            p, nr = H.P(u, 1.0, side), H.N(u, 1.0, side)
            rp.append(p + nr * 0.012 + up * 0.012)
            sp.append(p + nr * 0.036 + up * 0.012)
        sweep(bm, rp, (0.024, 0.02), RECT, WOOD, False, up=up)
        sweep(bm, sp, (0.006, 0.014), circle(4, PI / 4), SILVER, True, up=up)
        # a carved leaf near the bow
        hull_feather(bm, H, side, 1.2, 0.45, 0.86, 0.7, 0.085, SILVER, 7, 0.03, 0.022, False)

    # sand drifted into the hull (half full, heaped towards the stern)
    rings = []
    NSD = 14
    for i in range(NSD + 1):
        s = i / NSD
        u = -1.22 + 2.4 * s

        e = math.sin(PI * s) ** 0.5
        tl = 0.14 + 0.5 * e + 0.1 * math.sin(u * 2.1 + 0.4)
        trr = 0.14 + 0.62 * e + 0.12 * math.sin(u * 1.7 + 2.6)
        a = H.P(u, tl, CAM) - H.N(u, tl, CAM) * 0.004
        b = H.P(u, trr, -CAM) - H.N(u, trr, -CAM) * 0.004
        top = []
        for j in range(7):
            f = j / 6.0
            p = a.lerp(b, f)
            p.z += (0.05 * e + rng.pm(0.012)) * math.sin(PI * f) + 0.025 * e * math.sin(f * 9.0 + u * 4.0)
            p.z += 0.1 * e * math.exp(-((u + 0.55) / 0.4) ** 2) * math.sin(PI * f) ** 2
            top.append(p)
        bot = [H.P(u, trr * 0.6, -CAM), H.P(u, trr * 0.25, -CAM), H.P(u, tl * 0.25, CAM), H.P(u, tl * 0.6, CAM)]
        rings.append(top + bot)
    loft(bm, rings, ROCK, True)


    # the intact oar lies across the thwarts
    a, b = V(-1.2, 0.12, 0.60), V(0.92, -0.1, 0.5)
    sweep(bm, [a.lerp(b, i / 6.0) for i in range(7)], [0.021, 0.02, 0.02, 0.019, 0.019, 0.018, 0.017],
          circle(6), WOOD, True)
    torus(bm, aim(a, b) @ rot(0, 90, 0) @ Matrix.Translation(V(0, 0, -0.85)), 0.024, 0.008, 8, 4, SILVER)
    oar_blade(bm, b, b + (b - a).normalized() * 0.62, V(0.1, 0.3, 1).normalized())

    # pose: heeled towards the viewer so the sand reads from above
    M = rot(0, 0, -7.0) @ rot(13.0, 2.0, 0)
    bmesh.ops.transform(bm, matrix=M, verts=list(bm.verts))
    zmin = min(v.co.z for v in bm.verts)
    shift = Matrix.Translation(V(0, 0, -zmin - 0.035))
    bmesh.ops.transform(bm, matrix=shift, verts=list(bm.verts))
    W = shift @ M

    # sand spilling under the low side, a few pebbles

    c = W @ V(-0.2, -0.45, 0)
    mound(bm, V(c.x, c.y, 0), 1.15, 0.42, 0.14, rng, 10, -0.1)
    for (x, y, r) in ((1.25, -0.75, 0.06), (-1.3, -0.6, 0.08), (0.7, -0.95, 0.045)):
        pebble(bm, V(x, y, r * 0.3), r, rng)

    # the broken oar: handle half still leaning on the gunwale, blade half on the ground
    rl = W @ (H.P(0.35, 1.0, CAM) + V(0, 0, 0.04))
    d = V(0.25, -0.8, -0.52).normalized()
    h0, h1 = rl - d * 0.45, rl + d * 0.62
    sweep(bm, [h0.lerp(h1, i / 4.0) for i in range(5)], 0.021, circle(6), WOOD, True,
          jag=(0.0, 0.14), rng=rng)
    torus(bm, aim(h0, h1) @ rot(0, 90, 0) @ Matrix.Translation(V(0, 0, -0.42)), 0.025, 0.008, 8, 4, SILVER)
    g0, g1 = V(-0.25, -0.98, 0.035), V(0.4, -1.12, 0.03)
    sweep(bm, [g0.lerp(g1, i / 3.0) for i in range(4)], 0.02, circle(6), WOOD, True,
          jag=(0.14, 0.0), rng=rng)
    oar_blade(bm, g1, g1 + (g1 - g0).normalized() * 0.62)


    # painter line trailing from the bow
    bowp = W @ V(1.47, 0.0, 0.78)
    g = V(bowp.x - 0.1, bowp.y - 0.35, 0.02)
    rope(bm, [bowp + V(0, 0.03, 0.02), bowp + V(0.02, -0.06, -0.1), g + V(0.06, 0.05, 0.25), g,
              g + V(-0.3, -0.18, 0), g + V(-0.55, 0.0, 0), g + V(-0.8, -0.12, 0)], 0.014, 4, 0.07)
    return finish(bm, 'Ruderboot', collection, centre_xy=True, ground=False)


# --------------------------------------------------------------------------
# 4  Treibgut
# --------------------------------------------------------------------------
def build_treibgut(collection):
    bm = bmesh.new()
    rng = Rng(53)
    mound(bm, V(0.02, 0.05, 0), 0.86, 0.6, 0.13, rng, 12, 0.2)


    # small chest, tilted and half sunk, lid ajar
    Mc = trs(V(0.3, 0.2, 0.15), 7.0, -11.0, 24.0)
    with Group(bm, Mc):
        plank(bm, Matrix.Identity(4), 0.54, 0.34, 0.26, WOOD, None, bev=0.014)
        for x in (-0.17, 0.17):
            plank(bm, Matrix.Translation(V(x, 0, 0)), 0.055, 0.356, 0.276, SILVER, None, bev=0.006)
        plank(bm, trs(V(0, -0.176, 0.07)), 0.09, 0.012, 0.1, SILVER, None, bev=0.004)
        lathe(bm, trs(V(0, -0.18, 0.075), 90, 0, 0), [(0.03, 0.0), (0.022, 0.02), (0.004, 0.034)], 6, GLOW)
        with Group(bm, Matrix.Translation(V(0, 0.17, 0.13)) @ rot(-16.0) @ Matrix.Translation(V(0, -0.17, 0))):
            for x0, x1, grow, mat in ((-0.275, 0.275, 0.0, WOOD), (-0.198, -0.142, 0.009, SILVER),
                                      (0.142, 0.198, 0.009, SILVER)):
                arc = [V(0, -math.cos(PI * j / 8.0) * (0.172 + grow), 0.005 + math.sin(PI * j / 8.0) * (0.11 + grow))
                       for j in range(9)]
                loft(bm, [[p + V(x0, 0, 0) for p in arc], [p + V(x1, 0, 0) for p in arc]], mat, mat == WOOD)


    # round shield leaning on the heap, face towards the viewer
    Ms = trs(V(-0.34, -0.2, 0.3), 52.0, -8.0, 10.0)
    with Group(bm, Ms):
        I = Matrix.Identity(4)
        lathe(bm, I, [(0.02, 0.0), (0.34, 0.0), (0.365, 0.014), (0.365, 0.034), (0.33, 0.05),
                      (0.2, 0.074), (0.07, 0.086)], 20, WOOD, True)
        torus(bm, Matrix.Translation(V(0, 0, 0.026)), 0.366, 0.018, 20, 5, SILVER)
        lathe(bm, Matrix.Translation(V(0, 0, 0.07)), [(0.09, 0.0), (0.082, 0.035), (0.05, 0.062), (0.008, 0.075)],
              10, SILVER, True)
        for j in range(5):         # leaf inlays swirling out from the boss
            a0 = TAU * j / 5
            pts = []
            for i in range(8):
                s = i / 7.0
                r = lerp(0.1, 0.315, s)
                a = a0 + 0.75 * s

                pts.append(V(math.cos(a) * r, math.sin(a) * r, 0.088 - 0.1 * r + 0.004))
            blade(bm, pts, [0.004 + 0.042 * leaf_w(i / 7.0, 0.5) for i in range(8)], V(0, 0, 1), SILVER,
                  th=0.012, ridge=0.9)
        # a notch of battle damage: a wedge-shaped splinter standing proud
        plank(bm, trs(V(0.3, 0.2, 0.05), 0, -14, 35), 0.16, 0.035, 0.02, WOOD, rng, jag=(0.05, 0.05))

    # broken planks, criss-crossed; two of them propped up
    boards = [(V(-0.12, 0.28, 0.1), (4, -3, 12), 1.55, 0.2), (V(0.2, -0.12, 0.09), (-6, 5, -24), 1.3, 0.18),
              (V(-0.42, 0.12, 0.14), (9, 7, 64), 1.05, 0.17), (V(0.55, -0.12, 0.12), (10, -4, 98), 0.8, 0.2),
              (V(-0.1, 0.36, 0.34), (22, -29, 172), 1.25, 0.19), (V(0.02, -0.36, 0.06), (-3, 2, 6), 0.75, 0.15),
              (V(-0.55, 0.3, 0.26), (-18, 33, 110), 0.9, 0.16)]
    for c, (rx, ry, rz), ln, wd in boards:
        plank(bm, trs(c, rx, ry, rz), ln, wd, 0.034, WOOD, rng, jag=(0.13, 0.13), bow=0.03, segs=3,
              twist=rng.pm(0.2))
    # a snapped rib timber sticking up out of the heap
    sweep(bm, spline([V(0.5, 0.42, 0.0), V(0.45, 0.4, 0.3), V(0.3, 0.36, 0.55), V(0.12, 0.33, 0.68)], 8),

          (0.04, 0.05), RECT, WOOD, False, jag=(0.0, 0.1), rng=rng)

    # rope coil with a trailing end
    cc = V(0.5, -0.38, 0.0)
    pts = []
    for i in range(52):
        s = i / 51.0
        a = TAU * 3.4 * s
        r = 0.2 - 0.03 * s + 0.01 * math.sin(a * 3.0)
        pts.append(cc + V(math.cos(a) * r, math.sin(a) * r * 0.9, 0.035 + 0.11 * s))
    last = pts[-1]
    pts += spline([last, last + V(-0.12, -0.1, -0.05), last + V(-0.4, -0.12, -0.11),
                   last + V(-0.7, -0.02, -0.115), last + V(-0.95, -0.1, -0.115)], 12)[1:]
    sweep(bm, pts, 0.026, circle(5), ROPE, True)
    for (x, y, r) in ((-0.75, -0.4, 0.07), (0.8, 0.3, 0.06), (-0.2, -0.55, 0.045), (0.1, 0.55, 0.05)):
        pebble(bm, V(x, y, r * 0.3), r, rng)

    return finish(bm, 'Treibgut', collection, centre_xy=True, ground=False)


# --------------------------------------------------------------------------
# 5  Plankentor
# --------------------------------------------------------------------------
def build_plankentor(collection):
    bm = bmesh.new()
    rng = Rng(71)
    # local X of a plank -> world Z, local Y -> world X, local Z -> world Y
    UPR = Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))

    # ship planks, uneven tops, straight feet (the gate slides into the ground)
    hs = [2.52, 2.78, 2.6, 2.86, 2.7, 2.9, 2.64, 2.82, 2.5, 2.74]
    for i in range(10):
        w = 0.34 + (0.012 if i % 3 == 0 else -0.006)

        h = hs[i]
        x = -1.53 + 0.34 * i
        plank(bm, Matrix.Translation(V(x, 0.0, h * 0.5)) @ rot(0, rng.pm(0.5), 0) @ UPR, h, w - 0.012, 0.07,
              WOOD, rng, jag=(0.0, 0.16), bev=0.014, segs=2, bow=rng.pm(0.006))

    # rib posts left and right, curling inwards like fern heads
    for sx in (-1, 1):
        cp = [V(sx * a, 0.0, b) for a, b in ((1.83, 0.0), (1.85, 0.9), (1.845, 1.9), (1.8, 2.65),
                                             (1.7, 3.02), (1.55, 3.1), (1.45, 2.99), (1.5, 2.9))]
        n = 18
        pts = spline(cp, n)
        rad = []
        for i in range(n + 1):
            s = i / n
            k = 1.0 if s < 0.55 else max(1.0 - (s - 0.55) / 0.45, 0.0) ** 0.8
            rad.append((0.025 + 0.085 * k, 0.03 + 0.125 * k))

        sweep(bm, pts, rad, RECT, WOOD, False, up=V(1, 0, 0))
        for z in (0.3, 2.25):
            torus(bm, Matrix.Translation(V(sx * 1.846, 0, z)), 0.118, 0.016, 12, 4, SILVER, ry=0.166)
        # rope lashings round the posts
        for zc in (0.62, 1.95):
            hp = []
            for i in range(25):
                a = TAU * 3.0 * i / 24.0
                hp.append(V(sx * 1.846 + math.cos(a) * 0.125, math.sin(a) * 0.168, zc - 0.07 + 0.14 * i / 24.0))
            sweep(bm, hp, 0.017, circle(4), ROPE, True)

    # front sill beam with a silver whiplash inlay, back ledgers and brace
    plank(bm, trs(V(0, -0.09, 0.62), 90, 0, 0), 3.56, 0.24, 0.1, WOOD, rng, bev=0.02)
    ip = [V(-1.6 + 3.2 * i / 40.0, -0.142, 0.62 + 0.07 * math.sin(i / 40.0 * TAU * 2.5)
            * math.sin(PI * i / 40.0)) for i in range(41)]
    sweep(bm, ip, [(0.006 + 0.012 * math.sin(PI * i / 40.0), 0.012) for i in range(41)],

          circle(4, PI / 4), SILVER, True, up=V(0, 0, 1))
    for i in range(10):            # silver nail heads
        lathe(bm, trs(V(-1.53 + 0.34 * i, -0.035, 1.18 + 0.03 * math.sin(i * 2.1)), 90, 0, 0),
              [(0.03, 0.0), (0.024, 0.012), (0.005, 0.022)], 5, SILVER)
    plank(bm, trs(V(0, 0.085, 0.75), 90, 0, 0), 3.5, 0.2, 0.09, WOOD, rng, jag=(0.05, 0.05), bev=0.016)
    plank(bm, trs(V(0, 0.085, 2.1), 90, 0, 0), 3.5, 0.2, 0.09, WOOD, rng, jag=(0.05, 0.05), bev=0.016)
    a, b = V(-1.55, 0.155, 0.86), V(1.55, 0.155, 1.98)
    plank(bm, aim(a, b, V(0, -1, 0)), (b - a).length, 0.16, 0.06, WOOD, rng,
          jag=(0.05, 0.05), bev=0.012)

    # the carved wing rail: two wings spreading from a silver boss
    yb = -0.085
    for sx in (-1, 1):
        arm = spline([V(sx * a, yb - 0.055, b) for a, b in ((0.12, 2.2), (0.6, 2.36), (1.1, 2.62),
                                                           (1.5, 2.9), (1.74, 3.08))], 14)
        sweep(bm, arm, [(lerp(0.075, 0.03, i / 14.0), lerp(0.055, 0.03, i / 14.0)) for i in range(15)],

              RECT, WOOD, True, up=V(0, 0, 1))
        NF = 9
        for i in range(NF):        # primaries: short by the boss, long towards the wing tip
            f = i / (NF - 1.0)
            root = arm[1 + int(f * 12)] + V(0, 0.0, -0.03)
            ang = math.radians(lerp(-84.0, -52.0, f))
            ln = lerp(0.6, 1.05, f ** 0.8) + (0.1 if i % 2 == 0 else 0.0)
            d = V(sx * math.cos(ang), 0.0, math.sin(ang))
            perp = V(-sx * math.sin(ang), 0.0, math.cos(ang))
            tip = root + d * ln
            tip.x = max(min(tip.x, 1.97), -1.97)
            y = yb + 0.012 * (i % 2) - 0.004
            cp = [V(root.x, y, root.z), V(0, 0, 0), V(tip.x, y, tip.z)]
            cp[1] = cp[0].lerp(cp[2], 0.5) + perp * (0.1 * (1.0 - f) + 0.03)
            pts = spline(cp, 8)
            cut = 9

            if (sx, i) in ((1, 3), (-1, 6)):
                cut = 5            # battle-broken feathers
            blade(bm, pts[:cut], [0.014 + 0.085 * leaf_w(j / 8.0, 0.5) for j in range(9)][:cut],
                  V(0, -1, 0), WOOD, th=0.036, cup=0.1, ridge=1.1)
        for i in range(7):         # silver coverts over the roots
            f = i / 6.0
            root = arm[1 + int(f * 11)]
            ang = math.radians(lerp(-70.0, -38.0, f))
            d = V(sx * math.cos(ang), 0.0, math.sin(ang))
            y = yb - 0.045
            pts = [V(root.x, y, root.z) + d * (0.36 * j / 5.0) for j in range(6)]
            blade(bm, pts, [0.01 + 0.06 * leaf_w(j / 5.0, 0.45) for j in range(6)], V(0, -1, 0), SILVER,
                  th=0.02, cup=0.12)
    # boss: silver rosette with a small glowing crystal
    Mb = trs(V(0, yb - 0.02, 2.2), 90, 0, 0)
    lathe(bm, Mb, [(0.17, 0.0), (0.185, 0.025), (0.15, 0.048), (0.09, 0.058)], 12, SILVER, True)

    lathe(bm, Mb @ Matrix.Translation(V(0, 0, 0.05)), [(0.075, 0.0), (0.05, 0.026), (0.006, 0.038)], 6, GLOW)
    for j in range(6):
        a = TAU * j / 6 + 0.26
        d = V(math.cos(a), 0.0, math.sin(a))
        c = V(0, yb - 0.08, 2.2)
        blade(bm, [c + d * (0.07 + 0.05 * k) for k in range(4)], [0.012, 0.04, 0.034, 0.006], V(0, -1, 0),
              SILVER, th=0.014)
    return finish(bm, 'Plankentor', collection, centre_xy=False, ground=False)


# --------------------------------------------------------------------------
# public entry points
# --------------------------------------------------------------------------
def build(collection=None):
    """Build the five props and return them as a list of mesh objects.
    They are linked to 'collection' (default: the active scene's root collection)."""

    if collection is None:
        scene = bpy.context.scene if bpy.context.scene is not None else bpy.data.scenes[0]
        collection = scene.collection
    return [build_schwanenwrack(collection),
            build_lampe(collection),
            build_ruderboot(collection),
            build_treibgut(collection),
            build_plankentor(collection)]


def preview():
    """Lay the props out side by side along X."""
    objs = build()
    gap = 1.2
    widths = []
    for o in objs:

        xs = [v.co.x for v in o.data.vertices]
        widths.append((min(xs), max(xs)))
    x = -(sum(b - a for a, b in widths) + gap * (len(objs) - 1)) * 0.5
    for o, (a, b) in zip(objs, widths):
        o.location = (x - a, 0.0, 0.0)
        x += (b - a) + gap
        print('%-14s %6d / %6d triangles' % (o.name, o['triangles'], BUDGET[o.name]))
    return objs


if __name__ == "__main__":
    preview()