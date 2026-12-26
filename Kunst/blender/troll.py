# ---------------------------------------------------------------------------
#  Bergtroll "Rammentraeger"  -  procedural game asset for Blender 5.x
#  Dark-fantasy mountain troll, chained by an orc army to carry its ram.
#  Eight rigid parts, every origin exactly at its joint, front = -Y, Z up,
#  metres.  Only bpy, bmesh, mathutils and math are used.
#
#      objs = build()      -> [TrollKoerper, TrollKopf, TrollKiefer,
#                              TrollOberarm, TrollUnterarm, TrollSchenkel,
#                              TrollWade, TrollRamme]
#
#  Joints (parent space):
#      Kopf      on Koerper   ( 0.00,-0.62, 1.12)
#      Kiefer    on Kopf      ( 0.00,-0.10,-0.08)
#      Oberarm   on Koerper   (+-0.74,-0.22, 1.08)
#      Unterarm  on Oberarm   ( 0, 0,-0.78)
#      Ramme     on Unterarm  ( 0, 0,-0.86)   (log axis = Y)
#      Schenkel  on Koerper   (+-0.34, 0.02,-0.02)
#      Wade      on Schenkel  ( 0, 0,-0.52)   sole at z=-0.56
#  Limbs are modelled for the right side (+X); mirror with scale.x = -1.
#
#  Material slots (same order on every object):
#      Haut, Fell, Horn, Glut, Fleisch, Eisen, Eiche, Seil
#  Every mesh also carries a corner colour attribute "Farbe" (painted albedo:
#  moss vs. hair, scars, rust, end grain ...) which the materials use as base
#  colour, and a UV map "UVMap" (box projection, 1 UV unit = 1 m).
#  The loincloth is a shaggy pelt and therefore sits in the 'Fell' slot.
# ---------------------------------------------------------------------------
import bpy
import bmesh
import math
from math import sin, cos, pi, radians, exp, sqrt
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree

MAT_NAMES = ('Haut', 'Fell', 'Horn', 'Glut', 'Fleisch', 'Eisen', 'Eiche', 'Seil')
HAUT, FELL, HORN, GLUT, FLEISCH, EISEN, EICHE, SEIL = range(8)

X = Vector((1.0, 0.0, 0.0))
Y = Vector((0.0, 1.0, 0.0))
Z = Vector((0.0, 0.0, 1.0))

NECK = Vector((0.0, -0.62, 1.12))
JAW = Vector((0.0, -0.10, -0.08))
SHOULDER = Vector((0.74, -0.22, 1.08))
ELBOW = Vector((0.0, 0.0, -0.78))
GRIP = Vector((0.0, 0.0, -0.86))
HIP = Vector((0.34, 0.02, -0.02))
KNEE = Vector((0.0, 0.0, -0.52))
SOLE_Z = -0.56
LOG_R = 0.17


# ---------------------------------------------------------------------------
#  small maths helpers
# ---------------------------------------------------------------------------
class Rng:
    """Tiny deterministic generator (no 'random' module needed)."""

    def __init__(self, seed):
        self.s = (seed * 2654435761 + 12345) % 4294967296

    def r(self):
        self.s = (self.s * 1664525 + 1013904223) % 4294967296
        return self.s / 4294967296.0

    def u(self, a, b):
        return a + (b - a) * self.r()


def V(x, y, z):
    return Vector((x, y, z))


def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)


def smoothstep(a, b, x):
    t = clamp((x - a) / (b - a))
    return t * t * (3.0 - 2.0 * t)


def mix(a, b, t):
    t = clamp(t)
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def nz(p, s=1.0, o=0.0):
    return noise.noise(Vector((p.x * s + o, p.y * s - o * 0.7, p.z * s + o * 0.37)))


def sgnpow(v, e):
    return math.copysign(abs(v) ** e, v)


def catmull(a, b, c, d, t):
    return 0.5 * (2.0 * b + (c - a) * t + (2.0 * a - 5.0 * b + 4.0 * c - d) * t * t
                  + (3.0 * b - a - 3.0 * c + d) * t * t * t)


def basis(xa, ya, za, o):
    m = Matrix.Identity(4)
    for i, a in enumerate((xa, ya, za, o)):
        m[0][i], m[1][i], m[2][i] = a.x, a.y, a.z
    return m


def perp(n, hint):
    t = hint - n * hint.dot(n)
    if t.length < 1e-5:
        t = (X if abs(n.x) < 0.9 else Y)
        t = t - n * t.dot(n)
    return t.normalized()


# ---------------------------------------------------------------------------
#  colours (sRGB, painted into the 'Farbe' attribute)
# ---------------------------------------------------------------------------
def c_skin(co, no, mi=0):
    t = clamp(0.5 + 0.42 * no.z + 0.45 * nz(co, 2.3, 3.0))
    c = mix((0.56, 0.48, 0.38), (0.31, 0.35, 0.35), t)
    s = nz(co, 9.0, 11.0)
    return mix(c, (0.24, 0.26, 0.25), clamp(s * 1.6 - 0.35) * 0.6)


def c_scar(co, no, mi=0):
    return mix((0.62, 0.49, 0.45), (0.50, 0.38, 0.37), 0.5 + 0.5 * nz(co, 14.0))


def c_hair(co, no, mi=0):
    return mix((0.14, 0.11, 0.09), (0.40, 0.36, 0.31), 0.5 + 0.6 * nz(co, 6.0, 5.0))


def c_moss(co, no, mi=0):
    return mix((0.17, 0.28, 0.10), (0.40, 0.46, 0.17), 0.5 + 0.7 * nz(co, 12.0, 2.0))


def c_pelt(co, no, mi=0):
    return mix((0.25, 0.18, 0.12), (0.46, 0.36, 0.24), 0.5 + 0.7 * nz(co, 7.0, 8.0))


def c_stone(co, no, mi=0):
    c = mix((0.24, 0.25, 0.27), (0.46, 0.46, 0.45), 0.5 + 0.6 * nz(co, 5.0, 1.0))
    return mix(c, (0.66, 0.70, 0.74), smoothstep(0.6, 0.97, no.z) * 0.32)   # rime on top


def c_nail(co, no, mi=0):
    return mix((0.20, 0.18, 0.15), (0.36, 0.32, 0.26), 0.5 + 0.6 * nz(co, 20.0))


def c_iron(co, no, mi=0):
    c = mix((0.25, 0.25, 0.27), (0.42, 0.42, 0.45), 0.5 + 0.6 * nz(co, 9.0, 4.0))
    return mix(c, (0.46, 0.25, 0.13), smoothstep(0.15, 0.55, nz(co, 5.0, 9.0)) * 0.7)


def c_rope(co, no, mi=0):
    return mix((0.47, 0.38, 0.23), (0.68, 0.58, 0.38), 0.5 + 0.7 * nz(co, 25.0))


C_EMBER = (1.0, 0.50, 0.10)
C_FLESH = (0.50, 0.15, 0.14)
C_TONGUE = (0.62, 0.27, 0.27)


# ---------------------------------------------------------------------------
#  low level mesh construction (all pieces are built in a scratch bmesh and
#  then copied into the part with material, colour and shading flags)
# ---------------------------------------------------------------------------
def fix_normals(bm):
    """Consistent, outward pointing normals for every island (open or closed)."""
    if not bm.faces:
        return
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.faces.index_update()
    seen = [False] * len(bm.faces)
    for f0 in bm.faces:
        if seen[f0.index]:
            continue
        seen[f0.index] = True
        stack = [f0]
        isl = []
        while stack:
            f = stack.pop()
            isl.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if not seen[g.index]:
                        seen[g.index] = True
                        stack.append(g)
        cen = Vector()
        area = 0.0
        data = []
        for f in isl:
            a = f.calc_area()
            c = f.calc_center_median()
            data.append((a, c, f.normal.copy()))
            cen += c * a
            area += a
        if area <= 0.0:
            continue
        cen /= area
        if sum(a * n.dot(c - cen) for a, c, n in data) < 0.0:
            for f in isl:
                f.normal_flip()


def bridge(bm, rings, cap0=None, cap1=None, loop=False, wrap=True):
    """Skin a list of point rings.  cap: None | 'flat' | apex Vector."""
    vr = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(vr[0])
    m = len(vr)
    for i in range(m if loop else m - 1):
        a = vr[i]
        b = vr[(i + 1) % m]
        for j in range(n if wrap else n - 1):
            try:
                bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
            except ValueError:
                pass
    for cap, ring in ((cap0, vr[0]), (cap1, vr[-1])):
        if cap is None:
            continue
        if isinstance(cap, str):
            bm.faces.new(ring)
        else:
            apex = bm.verts.new(cap)
            for j in range(n):
                bm.faces.new((ring[j], ring[(j + 1) % n], apex))
    return vr


def loft(keys, n, sub=2, U=X, V_=Y, W=Z, O=None, bm=None):
    """Organic shell from cross-section keys along the W axis.
    key = (w, cu, cv, ru, rv_neg, rv_pos, power); first/last key are poles
    (w, cu, cv).  Sections are super-ellipses, interpolated with Catmull-Rom."""
    O = O or Vector()
    bm = bm or bmesh.new()
    ks = [tuple(float(q) for q in k) + (0.0,) * (7 - len(k)) for k in keys]
    m = len(ks)
    rows = []
    for i in range(1, m - 1):
        rows.append(ks[i])
        if i < m - 2:
            s = sub[i - 1] if isinstance(sub, (list, tuple)) else sub
            a, b, c, d = ks[max(i - 1, 1)], ks[i], ks[i + 1], ks[min(i + 2, m - 2)]
            for q in range(1, s):
                t = q / s
                rows.append(tuple(catmull(a[z], b[z], c[z], d[z], t) for z in range(7)))
    rings = []
    for (w, cu, cv, ru, rn, rp, pw) in rows:
        e = 2.0 / max(pw, 1.0)
        ru, rn, rp = max(ru, 1e-3), max(rn, 1e-3), max(rp, 1e-3)
        ring = []
        for j in range(n):
            th = 2.0 * pi * j / n
            c, s = cos(th), sin(th)
            ring.append(O + W * w + U * (cu + ru * sgnpow(c, e))
                        + V_ * (cv + (rp if s >= 0.0 else rn) * sgnpow(s, e)))
        rings.append(ring)
    p0 = O + W * ks[0][0] + U * ks[0][1] + V_ * ks[0][2]
    p1 = O + W * ks[-1][0] + U * ks[-1][1] + V_ * ks[-1][2]
    bridge(bm, rings, p0, p1)
    return bm


def ball_cap(wc, r, sgn, cu=0.0, cv=0.0):
    """Pole + two rows of a sphere end centred on a joint (pole first)."""
    out = [(wc + sgn * r, cu, cv)]
    for a in (32.0, 62.0):
        ra = r * sin(radians(a))
        out.append((wc + sgn * r * cos(radians(a)), cu, cv, ra, ra, ra, 2.0))
    return out


def sculpt(bm, bumps=(), sym=True, namp=0.0, nscale=4.0, noff=0.0, fn=None):
    """Push vertices along their normals: gaussian muscle bumps (x-mirrored
    when sym), noise and an optional custom function fn(co, normal)."""
    fix_normals(bm)
    bm.normal_update()
    bl = []
    for c, r, a in bumps:
        if not isinstance(r, (tuple, list)):
            r = (r, r, r)
        bl.append((Vector(c), r, a))
    moves = []
    for v in bm.verts:
        co = v.co
        d = 0.0
        for c, r, a in bl:
            for sx in ((1.0, -1.0) if (sym and abs(c.x) > 1e-6) else (1.0,)):
                q = (((co.x - sx * c.x) / r[0]) ** 2 + ((co.y - c.y) / r[1]) ** 2
                     + ((co.z - c.z) / r[2]) ** 2)
                if q < 9.0:
                    d += a * exp(-q)
        if namp:
            d += namp * nz(co, nscale, noff)
        if fn:
            d += fn(co, v.normal)
        moves.append(d)
    for v, d in zip(bm.verts, moves):
        v.co += v.normal * d


def tube(bm, path, radii, n=6, caps=('round', 'round'), up=None, flat=1.0, closed=False, ang0=0.0):
    """Swept n-gon along a path (parallel transport frame).
    caps: 'round' | 'flat' | 'open' | 'tip' (last path point is the apex)."""
    path = [Vector(p) for p in path]
    tip0 = (not closed) and caps[0] == 'tip'
    tip1 = (not closed) and caps[1] == 'tip'
    m = len(path)
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * m
    tans = []
    for i in range(m):
        if closed:
            t = path[(i + 1) % m] - path[(i - 1) % m]
        else:
            t = path[min(i + 1, m - 1)] - path[max(i - 1, 0)]
        tans.append(t.normalized())
    nrm = perp(tans[0], up or Z)
    rings = []
    for i in range(m):
        if i > 0:
            nrm = tans[i - 1].rotation_difference(tans[i]) @ nrm
            nrm = perp(tans[i], nrm)
        bn = tans[i].cross(nrm)
        if (i == 0 and tip0) or (i == m - 1 and tip1):
            continue
        r = radii[min(i, len(radii) - 1)]
        rings.append([path[i] + (nrm * cos(ang0 + 2 * pi * j / n) + bn * (sin(ang0 + 2 * pi * j / n) * flat)) * r
                      for j in range(n)])
    if closed:
        bridge(bm, rings, loop=True)
        return bm

    def cap(kind, idx, sgn):
        if kind == 'open':
            return None
        if kind == 'flat':
            return 'flat'
        if kind == 'tip':
            return path[idx]
        return path[idx] + tans[idx] * (sgn * 0.6 * radii[min(idx, len(radii) - 1)])
    bridge(bm, rings, cap(caps[0], 0, -1.0), cap(caps[1], m - 1, 1.0))
    return bm


def band(bm, C, U, V_, W, ru, rv, prof, nseg, closed_prof=True, rfun=None):
    """Revolved profile [(d_radius, d_axis)] around W - collars, cuffs, hoops."""
    rings = []
    for i in range(nseg):
        th = 2.0 * pi * i / nseg
        c, s = cos(th), sin(th)
        r0 = rfun(th) if rfun else None
        rings.append([C + U * (c * ((r0 if r0 else ru) + dr)) + V_ * (s * ((r0 if r0 else rv) + dr)) + W * dw
                      for dr, dw in prof])
    bridge(bm, rings, loop=True, wrap=closed_prof)
    return bm


def rect_profile(th, wd, bev):
    """Bevelled rectangle profile for band(): thickness th, width wd."""
    h = wd * 0.5
    return [(0.0, -h + bev), (0.0, h - bev), (bev, h), (th - bev, h),
            (th, h - bev), (th, -h + bev), (th - bev, -h), (bev, -h)]


def box(bm, M, sx, sy, sz, bev=0.008):
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Diagonal((sx, sy, sz, 1.0)))
    edges = list({e for v in r['verts'] for e in v.link_edges})
    bmesh.ops.bevel(bm, geom=edges, offset=bev, segments=1, affect='EDGES', profile=0.5)
    return bm


def rivet(bm, P, N, r):
    tube(bm, [P - N * (r * 0.4), P + N * (r * 0.55)], [r, r * 0.55], n=5, caps=('open', 'flat'))


def shard(bm, P, N, T, L, Wd, H, rng, k=8, keel=0.24, lean=0.0):
    """Chiselled stone plate / ridge sitting on a surface (flat shaded)."""
    N = N.normalized()
    T = perp(N, T)
    B = N.cross(T)
    jit = [rng.u(0.78, 1.12) for _ in range(k)]
    ang = [2 * pi * (j + rng.u(-0.22, 0.22)) / k for j in range(k)]
    rings = []
    for hf, st, sb in ((-0.45, 1.0, 1.0), (0.30, 0.96, 0.92), (0.78, 0.80, 0.62), (1.0, 0.60, keel)):
        ring = []
        for j in range(k):
            hj = hf * H * (1.0 + (rng.u(-0.18, 0.18) if hf > 0.5 else 0.0))
            ring.append(P + T * (cos(ang[j]) * L * 0.5 * st * jit[j] + lean * L * max(hf, 0.0))
                        + B * (sin(ang[j]) * Wd * 0.5 * sb * jit[j]) + N * hj)
        rings.append(ring)
    bridge(bm, rings, None, 'flat')


def tuft(bm, P, N, D, L, w, rng):
    """One shaggy hair clump: a drooping, tapering three-sided blade."""
    N = N.normalized()
    D = perp(N, D) if abs(N.dot(D.normalized())) < 0.95 else D.normalized()
    S = N.cross(D).normalized()
    D2 = (D + S * rng.u(-0.3, 0.3)).normalized()
    lift = rng.u(0.18, 0.34)
    rings = []
    for t, wk in ((0.0, 1.0), (0.3, 0.92), (0.62, 0.64), (0.86, 0.36)):
        c = P + D2 * (L * t) + N * (L * lift * sin(pi * t) - (0.02 if t == 0.0 else 0.0))
        rings.append([c - S * (w * wk * 0.5), c + S * (w * wk * 0.5), c + N * (w * 0.55 * wk)])
    bridge(bm, rings, None, P + D2 * L + N * (L * 0.03))


def droop(N, fallback):
    D = -Z - N * (-Z).dot(N)
    if D.length < 0.4:
        D = fallback - N * fallback.dot(N)
    return D.normalized()


def cast(bvh, o, d):
    d = d.normalized()
    loc, nor, idx, dist = bvh.ray_cast(o, d, 30.0)
    if loc is None:
        return None
    if nor.dot(d) > 0.0:
        nor = -nor
    return loc, nor


def moss(bm, bvh, O, d, R, h, rng, k=9):
    """Lumpy moss cushion projected onto a shell along direction d."""
    d = d.normalized()
    hit = cast(bvh, O, d)
    if not hit:
        return
    P, N = hit
    e1 = perp(d, X)
    e2 = d.cross(e1)
    jit = [rng.u(0.7, 1.2) for _ in range(k)]
    rings = []
    for fr, hf in ((0.42, 0.85), (0.78, 0.6), (1.0, -0.35)):
        ring = []
        for j in range(k):
            a = 2 * pi * (j + 0.3 * fr) / k
            hh = cast(bvh, O + (e1 * cos(a) + e2 * sin(a)) * (R * fr * jit[j]), d)
            p, nn = hh if hh else (P + (e1 * cos(a) + e2 * sin(a)) * (R * fr * jit[j]), N)
            ring.append(p + nn * (h * hf * (rng.u(0.7, 1.25) if hf > 0 else 1.0)))
        rings.append(ring)
    bridge(bm, rings, P + N * h, None)


def welt(bm, pts, width, height):
    """Raised scar following surface samples [(point, normal), ...]."""
    pts = [p for p in pts if p]
    m = len(pts)
    if m < 3:
        return
    rings = []
    for i, (p, n) in enumerate(pts):
        t = (pts[min(i + 1, m - 1)][0] - pts[max(i - 1, 0)][0]).normalized()
        s = n.cross(t).normalized()
        f = 0.25 + 0.75 * max(0.0, sin(pi * i / (m - 1))) ** 0.6
        rings.append([p - s * (width * 0.5 * f) - n * 0.008, p + n * (height * f), p + s * (width * 0.5 * f) - n * 0.008])
    bridge(bm, rings, pts[0][0] - (pts[1][0] - pts[0][0]) * 0.3 - pts[0][1] * 0.008,
           pts[-1][0] + (pts[-1][0] - pts[-2][0]) * 0.3 - pts[-1][1] * 0.008, wrap=False)


def link(bm, C, A, N, L=0.11, Wd=0.07, wire=0.015, nseg=10, arc=None):
    """Chain link (stadium torus).  arc=(a0,a1) in turns leaves it broken open."""
    A = A.normalized()
    N = perp(A, N)
    B = N.cross(A)
    hw = Wd * 0.5 - wire
    s = L * 0.5 - Wd * 0.5

    def pt(t):
        th = 2 * pi * t
        c, sn = cos(th), sin(th)
        return C + A * (s * clamp(c * 2.5, -1.0, 1.0) + hw * c) + B * (hw * sn)
    if arc is None:
        tube(bm, [pt(i / nseg) for i in range(nseg)], wire, n=4, closed=True, up=N, ang0=pi / 4)
    else:
        k = max(4, int(nseg * (arc[1] - arc[0])))
        tube(bm, [pt(arc[0] + (arc[1] - arc[0]) * i / k) for i in range(k + 1)], wire, n=4,
             caps=('flat', 'flat'), up=N, ang0=pi / 4)


def chain(bm, pts, nrms, count, L=0.11, Wd=0.07, wire=0.015, broken=True, twist=0):
    """Links along a polyline (resampled by pitch); every other link turned 90 deg."""
    pitch = L - 2.6 * wire
    acc = [0.0]
    for i in range(1, len(pts)):
        acc.append(acc[-1] + (pts[i] - pts[i - 1]).length)
    for q in range(count):
        d = min(q * pitch, acc[-1] - 1e-4)
        i = 0
        while i < len(acc) - 2 and acc[i + 1] < d:
            i += 1
        t = (d - acc[i]) / max(acc[i + 1] - acc[i], 1e-6)
        c = pts[i].lerp(pts[i + 1], t)
        a = (pts[i + 1] - pts[i]).normalized()
        nr = perp(a, nrms[i].lerp(nrms[i + 1], t))
        if (q + twist) % 2:
            nr = nr.cross(a)
        last = broken and q == count - 1
        link(bm, c, a, nr, L, Wd, wire, arc=(0.08, 0.72) if last else None)


# ---------------------------------------------------------------------------
#  part container: collects pieces, paints, unwraps and creates the object
# ---------------------------------------------------------------------------
class Part:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.col = self.bm.loops.layers.color.new('Farbe')

    def add(self, src, mat, col, smooth=True, sharp=50.0, M=None):
        """Copy scratch bmesh 'src' into the part.  Face material_index k>0 in
        src overrides the slot with k-1.  col: rgb tuple or f(co, normal, slot)."""
        fix_normals(src)
        src.normal_update()
        src.verts.index_update()
        flip = M is not None and M.determinant() < 0.0
        R = M.to_3x3().inverted().transposed() if M is not None else None
        new, nrm, idx = [], [], {}
        for v in src.verts:
            nv = self.bm.verts.new((M @ v.co) if M is not None else v.co)
            idx[nv] = len(new)
            new.append(nv)
            nrm.append((R @ v.normal).normalized() if R is not None else v.normal.copy())
        made = []
        for f in src.faces:
            vs = [new[v.index] for v in f.verts]
            if flip:
                vs.reverse()
            try:
                nf = self.bm.faces.new(vs)
            except ValueError:
                continue
            mi = f.material_index - 1 if f.material_index > 0 else mat
            nf.material_index = mi
            nf.smooth = smooth
            nf.normal_update()
            for lp in nf.loops:
                if callable(col):
                    c = col(lp.vert.co, nrm[idx[lp.vert]] if smooth else nf.normal, mi)
                else:
                    c = col
                lp[self.col] = (c[0], c[1], c[2], 1.0)
            made.append(nf)
        if smooth and sharp:
            lim = radians(sharp)
            for e in {e for f in made for e in f.edges}:
                if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim:
                    e.smooth = False
        src.free()

    def finish(self):
        bm = self.bm
        bm.normal_update()
        uv = bm.loops.layers.uv.new('UVMap')
        for f in bm.faces:
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for lp in f.loops:
                co = lp.vert.co
                # box projection, metres
                if ax >= ay and ax >= az:
                    lp[uv].uv = (co.y if n.x < 0 else -co.y, co.z)
                elif ay >= az:
                    lp[uv].uv = (co.x if n.y > 0 else -co.x, co.z)
                else:
                    lp[uv].uv = (co.x if n.z > 0 else -co.x, co.y)
                if f.material_index == GLUT:
                    continue
                # baked sky light + grime so the parts read from the iso camera
                nn = lp.vert.normal if f.smooth else n
                sh = (0.80 + 0.26 * max(nn.z, 0.0) - 0.16 * max(-nn.z, 0.0)) * (1.0 + 0.10 * nz(co, 7.0, 21.0))
                c = lp[self.col]
                lp[self.col] = (clamp(c[0] * sh), clamp(c[1] * sh), clamp(c[2] * sh), 1.0)
        old = bpy.data.objects.get(self.name)
        if old is not None:
            om = old.data
            bpy.data.objects.remove(old, do_unlink=True)
            if om is not None and om.users == 0:
                bpy.data.meshes.remove(om)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        for m in get_materials():
            me.materials.append(m)
        try:
            me.color_attributes.active_color = me.color_attributes['Farbe']
            me.color_attributes.render_color_index = me.color_attributes.find('Farbe')
        except Exception:
            pass
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        return ob


def get_materials():
    spec = {
        'Haut': ((0.42, 0.41, 0.36), 0.85, 0.0, 0.0),
        'Fell': ((0.20, 0.18, 0.13), 0.95, 0.0, 0.0),
        'Horn': ((0.48, 0.47, 0.44), 0.70, 0.0, 0.0),
        'Glut': ((1.00, 0.50, 0.10), 0.40, 0.0, 4.0),
        'Fleisch': ((0.50, 0.15, 0.14), 0.45, 0.0, 0.0),
        'Eisen': ((0.30, 0.29, 0.29), 0.55, 0.55, 0.0),
        'Eiche': ((0.36, 0.24, 0.13), 0.80, 0.0, 0.0),
        'Seil': ((0.58, 0.48, 0.30), 0.90, 0.0, 0.0),
    }
    out = []
    for name in MAT_NAMES:
        m = bpy.data.materials.get(name)
        if m is None:
            col, rough, metal, emit = spec[name]
            m = bpy.data.materials.new(name)
            m.diffuse_color = (col[0], col[1], col[2], 1.0)
            m.roughness = rough
            m.metallic = metal
            try:
                if m.node_tree is None:
                    m.use_nodes = True
                nt = m.node_tree
                nt.nodes.clear()
                o = nt.nodes.new('ShaderNodeOutputMaterial')
                o.location = (300, 0)
                b = nt.nodes.new('ShaderNodeBsdfPrincipled')
                a = nt.nodes.new('ShaderNodeAttribute')
                a.location = (-300, 0)
                a.attribute_name = 'Farbe'
                nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
                b.inputs['Roughness'].default_value = rough
                b.inputs['Metallic'].default_value = metal
                if emit > 0.0:
                    nt.links.new(a.outputs['Color'], b.inputs['Emission Color'])
                    b.inputs['Emission Strength'].default_value = emit
                nt.links.new(b.outputs['BSDF'], o.inputs['Surface'])
            except Exception:
                pass
        out.append(m)
    return out


# ---------------------------------------------------------------------------
#  1  TrollKoerper
# ---------------------------------------------------------------------------
def build_torso():
    P = Part('TrollKoerper')
    rng = Rng(11)

    # ---- primary mass: leaning boulder; shell peaks near z=1.50, the stone
    #      ridges on top carry the back to about z=1.55-1.6 --------------------
    def k(z, hw, yf, yb, cy, pw=2.2):
        return (z, 0.0, cy, hw, cy - yf, yb - cy, pw)
    keys = [(-0.30, 0.0, 0.03),
            k(-0.27, 0.22, -0.14, 0.20, 0.03, 2.0), k(-0.20, 0.38, -0.25, 0.30, 0.03, 2.1),
            k(-0.08, 0.50, -0.36, 0.38, 0.02), k(0.10, 0.57, -0.47, 0.43, 0.0),
            k(0.30, 0.62, -0.56, 0.47, -0.02), k(0.50, 0.65, -0.58, 0.52, -0.02),
            k(0.70, 0.70, -0.57, 0.58, -0.02, 2.3), k(0.90, 0.75, -0.55, 0.63, -0.03, 2.3),
            k(1.05, 0.76, -0.49, 0.66, 0.0, 2.3), k(1.20, 0.70, -0.40, 0.66, 0.05),
            k(1.32, 0.60, -0.29, 0.62, 0.10), k(1.41, 0.45, -0.16, 0.52, 0.14, 2.0),
            k(1.465, 0.28, -0.03, 0.39, 0.17, 2.0), k(1.49, 0.12, 0.08, 0.27, 0.175, 2.0),
            (1.497, 0.0, 0.175)]
    body = loft(keys, 44, 2)
    sculpt(body, [
        ((0.30, -0.56, 0.90), 0.21, 0.050),             # pectorals
        ((0.0, -0.60, 0.88), (0.07, 0.1, 0.22), -0.030),  # sternum furrow
        ((0.0, -0.60, 0.30), (0.36, 0.3, 0.26), 0.060),   # paunch
        ((0.0, -0.58, 0.02), (0.3, 0.2, 0.08), -0.030),   # fold under the belly
        ((0.38, 0.60, 1.08), 0.24, 0.055),              # shoulder blades
        ((0.0, 0.50, 0.50), (0.10, 0.2, 0.30), -0.035),   # lumbar furrow
        ((0.0, 0.55, 1.22), (0.13, 0.2, 0.25), 0.030),    # spine ridge on the hump
        ((0.24, -0.16, 1.43), 0.20, 0.045),             # trapezius
        ((0.30, -0.46, 1.17), 0.12, -0.030),            # collar-bone hollow
        ((0.68, 0.10, 0.58), 0.18, 0.045),              # latissimus flap
        ((0.63, 0.00, 0.14), (0.12, 0.3, 0.09), -0.035),  # waist crease
        ((0.26, 0.38, -0.05), 0.20, 0.050),             # glutes
        ((0.74, -0.20, 1.10), 0.22, 0.050),             # shoulder socket
        ((0.42, 0.10, -0.12), 0.20, 0.030),             # hip socket
        ((0.50, 0.45, 0.62), 0.16, 0.030),              # flank roll
    ], namp=0.022, nscale=2.6, noff=3.0)
    sculpt(body, namp=0.006, nscale=11.0, noff=7.0)
    bvh = BVHTree.FromBMesh(body)
    P.add(body, HAUT, c_skin)

    # ---- neck base: stub that ends in a ball centred on the neck joint ------
    Wn = V(0.0, -0.95, -0.31).normalized()
    Un = X
    Vn = Wn.cross(Un)
    nk = [(-0.46, 0, 0), (-0.42, 0, 0, 0.17, 0.17, 0.17, 2), (-0.29, 0, 0, 0.26, 0.25, 0.27, 2),
          (-0.15, 0, 0, 0.255, 0.25, 0.26, 2), (-0.05, 0, 0, 0.235, 0.23, 0.235, 2),
          (0.0, 0, 0, 0.21, 0.21, 0.21, 2)] + list(reversed(ball_cap(0.0, 0.21, 1.0)))
    neck = loft(nk, 22, 2, Un, Vn, Wn, NECK)
    sculpt(neck, namp=0.008, nscale=7.0)
    nbvh = BVHTree.FromBMesh(neck)
    P.add(neck, HAUT, c_skin)

    PIV = V(0.0, 0.05, 0.85)

    def back(x, beta):
        """Sample the back: beta 90 = seen from behind, 0 = from above."""
        b = radians(beta)
        out = V(0.0, sin(b), cos(b))
        h = cast(bvh, PIV + V(x, 0, 0) + out * 3.0, -out)
        return (h[0], h[1], V(0.0, -cos(b), sin(b))) if h else None

    # ---- stone ridges: three broken rows of rock plates over the hump -------
    st = bmesh.new()
    rows = [(0.0, 132.0, -42.0, 12, 1.0), (0.27, 118.0, -22.0, 9, 0.8), (-0.27, 112.0, -26.0, 9, 0.8),
            (0.50, 62.0, 14.0, 3, 0.62), (-0.50, 58.0, 8.0, 3, 0.62)]
    for x0, b0, b1, cnt, sc in rows:
        for i in range(cnt):
            t = i / (cnt - 1)
            beta = b0 + (b1 - b0) * t + rng.u(-3, 3)
            h = back(x0 + rng.u(-0.04, 0.04), beta)
            if not h:
                continue
            big = 0.55 + 0.45 * sin(pi * clamp((115.0 - beta) / 150.0))     # largest on the crown
            shard(st, h[0], h[1], h[2] + X * rng.u(-0.25, 0.25),
                  rng.u(0.31, 0.40) * sc * (0.75 + 0.35 * big), rng.u(0.19, 0.25) * sc,
                  rng.u(0.055, 0.085) * sc * big + 0.022, rng, lean=rng.u(-0.1, 0.16))
    P.add(st, HORN, c_stone, smooth=False)

    # ---- moss in the lee of the ridges --------------------------------------
    ms = bmesh.new()
    for x0, beta, R in ((0.40, 52, 0.16), (-0.52, 36, 0.13), (-0.15, 98, 0.14), (0.14, 122, 0.12),
                        (0.56, 86, 0.11), (-0.40, 2, 0.12), (0.13, -24, 0.09), (-0.62, 78, 0.10)):
        b = radians(beta)
        out = V(0.0, sin(b), cos(b))
        moss(ms, bvh, PIV + V(x0, 0, 0) + out * 3.0, -out, R, 0.035, rng)
    P.add(ms, FELL, c_moss)

    # ---- shaggy mane on shoulders, flanks and the small of the back ---------
    hr = bmesh.new()
    for sx in (1.0, -1.0):
        for x0 in (0.40, 0.53, 0.64, 0.72):
            for beta in (112, 96, 80, 64, 48, 30):
                h = back(sx * (x0 + rng.u(-0.03, 0.03)), beta + rng.u(-6, 6))
                if h:
                    tuft(hr, h[0], h[1], droop(h[1], V(sx * 0.7, 0.7, 0.0)), rng.u(0.20, 0.31), rng.u(0.06, 0.085), rng)
    for i in range(11):
        h = back(-0.5 + i * 0.1 + rng.u(-0.02, 0.02), 128 + rng.u(-5, 9))
        if h:
            tuft(hr, h[0], h[1], droop(h[1], Y), rng.u(0.19, 0.29), rng.u(0.06, 0.085), rng)
    for x0, z0 in ((-0.13, 0.78), (0.0, 0.74), (0.13, 0.79), (-0.07, 0.94), (0.07, 0.95), (0.0, 1.06)):
        h = cast(bvh, V(x0, -3.0, z0), Y)
        if h:
            tuft(hr, h[0], h[1], -Z, rng.u(0.10, 0.15), 0.06, rng)
    for x0 in (-0.21, -0.12, -0.04, 0.05, 0.13, 0.22):                       # ruff behind the collar
        h = cast(nbvh, V(x0, -0.36 + rng.u(-0.02, 0.02), 3.0), -Z)
        if h:
            tuft(hr, h[0], h[1], V(x0 * 1.5, 1.0, -0.1), rng.u(0.16, 0.22), 0.08, rng)
    P.add(hr, FELL, c_hair)

    # ---- iron collar with lock, staples and broken chains --------------------
    CC = NECK - Wn * 0.14
    ir = bmesh.new()
    band(ir, CC, Un, Vn, Wn, 0.262, 0.262, rect_profile(0.052, 0.135, 0.012), 28)
    for i in range(10):
        a = 2 * pi * (i + 0.5) / 10
        d = Un * cos(a) + Vn * sin(a)
        rivet(ir, CC + d * 0.314, d, 0.016)
    d = (Un * 0.9 + Vn * 0.45).normalized()                                   # lock block, right side
    box(ir, basis(Wn, d.cross(Wn), d, CC + d * 0.325), 0.17, 0.10, 0.06, 0.012)
    top = CC + Vn * 0.318
    tube(ir, [top + (Un * cos(2 * pi * i / 8) + Vn * (sin(2 * pi * i / 8) + 0.6)) * 0.035 for i in range(8)],
         0.012, n=4, closed=True, up=Wn)
    side = CC - Un * 0.30 + Vn * 0.10
    tube(ir, [side + (Wn * cos(2 * pi * i / 8) + (-Un) * (sin(2 * pi * i / 8) + 0.6)) * 0.035 for i in range(8)],
         0.012, n=4, closed=True, up=Vn)
    # long broken chain, dragged back over the left shoulder blade
    pts, nrs = [top + Vn * 0.05 - Wn * 0.03], [Vn]
    for x0, y0 in ((-0.06, -0.38), (-0.14, -0.27), (-0.22, -0.15), (-0.30, -0.02), (-0.37, 0.12),
                   (-0.42, 0.26), (-0.45, 0.40), (-0.47, 0.52)):
        h = cast(nbvh, V(x0, y0, 3.0), -Z) if y0 < -0.3 else None
        h2 = cast(bvh, V(x0, y0, 3.0), -Z)
        if h and h2 and h2[0].z > h[0].z:
            h = h2
        h = h or h2
        if h:
            pts.append(h[0] + h[1] * 0.03)
            nrs.append(h[1])
    chain(ir, pts, nrs, 13)
    # short stub of chain hanging from the left staple
    p0 = side - Un * 0.07
    chain(ir, [p0, p0 + V(-0.03, 0.0, -0.30)], [-X, -X], 4, twist=1)
    P.add(ir, EISEN, c_iron, sharp=40.0)

    # ---- rope belt and pelt loincloth ---------------------------------------
    rp = bmesh.new()
    for zoff, ph in ((0.0, 0.0), (0.048, 1.3)):
        path = []
        for i in range(24):
            a = 2 * pi * i / 24
            d = V(cos(a), sin(a), 0.0)
            z0 = 0.265 - 0.075 * max(0.0, -sin(a)) + zoff + 0.012 * sin(3 * a + ph)
            h = cast(bvh, V(0, 0.02, z0) + d * 3.0, -d)
            if h:
                path.append(h[0] + h[1] * 0.018)
        tube(rp, path, 0.026, n=5, closed=True)
    hf = cast(bvh, V(0.16, -3.0, 0.21), Y)
    kn = hf[0] + V(0.0, -0.035, 0.0)
    tube(rp, [kn + V(-0.05, 0, 0.03), kn, kn + V(0.05, 0, 0.03)], [0.035, 0.05, 0.035], n=6)
    tube(rp, [kn, kn + V(0.03, -0.03, -0.10), kn + V(0.05, -0.02, -0.24)], [0.022, 0.02, 0.024], n=5)
    tube(rp, [kn, kn + V(-0.03, -0.035, -0.08), kn + V(-0.06, -0.02, -0.17)], [0.022, 0.02, 0.024], n=5)
    P.add(rp, SEIL, c_rope)

    yF = cast(bvh, V(0.0, -3.0, 0.20), Y)[0].y
    yB = cast(bvh, V(0.0, 3.0, 0.27), -Y)[0].y
    lc = bmesh.new()
    loft([(0.27, 0, yF), (0.23, 0, yF - 0.02, 0.23, 0.03, 0.03, 2.6), (0.08, 0, yF - 0.035, 0.26, 0.024, 0.024, 2.8),
          (-0.12, 0.01, yF - 0.03, 0.25, 0.022, 0.022, 2.8), (-0.32, 0.0, yF - 0.02, 0.22, 0.02, 0.02, 2.6),
          (-0.47, -0.02, yF - 0.015, 0.17, 0.02, 0.02, 2.4), (-0.57, -0.03, yF - 0.01, 0.09, 0.018, 0.018, 2.0),
          (-0.63, -0.04, yF - 0.01)], 14, 2, bm=lc)
    loft([(0.33, 0, yB), (0.29, 0, yB + 0.02, 0.27, 0.03, 0.03, 2.6), (0.12, 0, yB + 0.035, 0.31, 0.024, 0.024, 2.8),
          (-0.08, 0.0, yB + 0.03, 0.29, 0.022, 0.022, 2.8), (-0.25, 0.02, yB + 0.02, 0.23, 0.02, 0.02, 2.5),
          (-0.36, 0.03, yB + 0.015, 0.12, 0.018, 0.018, 2.0), (-0.42, 0.04, yB + 0.01)], 14, 2, bm=lc)
    sculpt(lc, namp=0.02, nscale=5.0, noff=2.0)
    for xx, zz, yy in ((-0.15, -0.47, yF), (-0.05, -0.58, yF), (0.05, -0.55, yF), (0.14, -0.44, yF),
                       (-0.2, -0.27, yF), (0.21, -0.25, yF), (-0.22, -0.22, yB), (-0.08, -0.36, yB),
                       (0.1, -0.35, yB), (0.22, -0.2, yB)):
        fr = yy < 0
        tuft(lc, V(xx, yy + (-0.03 if fr else 0.03), zz + 0.04), -Y if fr else Y, -Z, rng.u(0.12, 0.18), 0.09, rng)
    P.add(lc, FELL, c_pelt)

    # ---- old chain scars ------------------------------------------------------
    sc = bmesh.new()
    for (xa, ba, xb, bb) in ((0.58, 28.0, -0.42, 112.0), (-0.62, 18.0, 0.36, 104.0), (0.2, 126.0, -0.3, 60.0)):
        pts = []
        for i in range(15):
            t = i / 14.0
            h = back(xa + (xb - xa) * t, ba + (bb - ba) * t)
            pts.append((h[0], h[1]) if h else None)
        welt(sc, pts, 0.055, 0.02)
    pts = []
    for i in range(13):
        a = radians(205.0 + 130.0 * i / 12.0)
        d = V(cos(a), sin(a), 0.0)
        pts.append(cast(bvh, V(0, 0, 0.66 + 0.05 * sin(i * 0.7)) + d * 3.0, -d))
    welt(sc, pts, 0.055, 0.02)
    pts = [cast(bvh, V(0.08 + 0.4 * i / 8.0, -3.0, 0.98 + 0.16 * i / 8.0), Y) for i in range(9)]
    welt(sc, pts, 0.045, 0.018)
    P.add(sc, HAUT, c_scar)
    return P.finish()


# ---------------------------------------------------------------------------
#  2  TrollKopf
# ---------------------------------------------------------------------------
def build_head():
    P = Part('TrollKopf')
    rng = Rng(23)
    keys = ball_cap(0.0, 0.22, 1.0) + [
        (0.0, 0, 0.0, 0.22, 0.22, 0.22, 2.0),
        (-0.09, 0, 0.015, 0.232, 0.17, 0.21, 2.1),
        (-0.17, 0, 0.025, 0.242, 0.125, 0.205, 2.2),
        (-0.25, 0, 0.025, 0.242, 0.12, 0.195, 2.3),
        (-0.31, 0, 0.015, 0.228, 0.11, 0.16, 2.4),
        (-0.36, 0, -0.010, 0.200, 0.09, 0.10, 2.5),
        (-0.405, 0, -0.025, 0.170, 0.075, 0.072, 2.5),
        (-0.435, 0, -0.030, 0.120, 0.05, 0.05, 2.3),
        (-0.452, 0, -0.033)]
    head = loft(keys, 44, [1, 2, 3, 4, 4, 4, 4, 3, 2], X, Z, Y)
    sculpt(head, [
        ((0.115, -0.315, 0.145), (0.10, 0.045, 0.045), 0.050),   # heavy brow
        ((0.0, -0.33, 0.15), (0.08, 0.05, 0.05), 0.034),
        ((0.20, -0.30, 0.10), (0.06, 0.05, 0.05), -0.018),       # brows droop outwards: sorrow, not rage
        ((0.115, -0.352, 0.058), (0.05, 0.045, 0.034), -0.045),  # deep eye sockets
        ((0.185, -0.30, 0.0), 0.06, 0.028),                     # cheekbones
        ((0.0, -0.405, 0.02), (0.065, 0.04, 0.035), 0.022),      # flat nose
        ((0.032, -0.45, -0.015), 0.02, -0.02),                  # nostrils
        ((0.10, -0.40, -0.07), 0.06, 0.02),                     # upper lip
        ((0.225, -0.18, 0.08), 0.06, -0.016),                   # temples
        ((0.0, -0.16, 0.23), (0.05, 0.13, 0.04), 0.028),         # low crest
        ((0.20, -0.06, -0.10), 0.08, 0.025),                    # jowls
        ((0.0, -0.27, -0.10), (0.13, 0.13, 0.035), -0.028),      # palate vault
    ], namp=0.006, nscale=9.0, noff=5.0)
    for f in head.faces:                                        # roof of the mouth
        c = f.calc_center_median()
        if f.normal.z < -0.55 and abs(c.x) < 0.17 and -0.43 < c.y < -0.13:
            f.material_index = FLEISCH + 1
    bvh = BVHTree.FromBMesh(head)
    P.add(head, HAUT, lambda co, no, mi: C_FLESH if mi == FLEISCH else c_skin(co, no))

    # ---- ears (the left one is torn) -----------------------------------------
    er = bmesh.new()
    r0 = V(0.195, -0.12, 0.06)
    tube(er, [r0, r0 + V(0.07, 0.03, 0.0), r0 + V(0.14, 0.07, -0.02), r0 + V(0.20, 0.12, -0.05),
              r0 + V(0.25, 0.17, -0.09)], [0.045, 0.072, 0.06, 0.035], n=8, caps=('open', 'tip'),
         up=V(0.0, -0.2, 1.0), flat=0.26)
    P.add(er, HAUT, c_skin)
    er = bmesh.new()
    tube(er, [r0, r0 + V(0.07, 0.03, 0.0), r0 + V(0.13, 0.065, -0.03), r0 + V(0.165, 0.09, -0.06)],
         [0.045, 0.07, 0.058, 0.036], n=8, caps=('open', 'flat'), up=V(0.0, -0.2, 1.0), flat=0.26)
    P.add(er, HAUT, c_skin, M=Matrix.Diagonal((-1.0, 1.0, 1.0, 1.0)))

    # ---- ember eyes ------------------------------------------------------------
    ey = bmesh.new()
    for sx in (1.0, -1.0):
        h = cast(bvh, V(sx * 0.115, -2.0, 0.058), Y)
        if h:
            bmesh.ops.create_uvsphere(ey, u_segments=10, v_segments=6, radius=0.030,
                                      matrix=Matrix.Translation(h[0] + V(0.0, 0.012, 0.0)))
    P.add(ey, GLUT, C_EMBER)

    # ---- worn upper teeth -------------------------------------------------------
    th = bmesh.new()
    for x0, y0 in ((0.03, -0.425), (0.08, -0.41), (0.12, -0.385), (0.145, -0.345), (0.16, -0.295), (0.165, -0.24)):
        for sx in (1.0, -1.0):
            h = cast(bvh, V(sx * x0, y0, -2.0), Z)
            if h:
                ln = rng.u(0.03, 0.05)
                tube(th, [h[0] + Z * 0.012, h[0] - Z * ln], [0.015, 0.010], n=4, caps=('open', 'flat'))
    P.add(th, HORN, (0.66, 0.60, 0.44), sharp=40.0)

    # ---- stone on the skull: crest plates and brow slabs -------------------------
    st = bmesh.new()
    for x0, y0, L, Wd, H, T in ((0.0, -0.05, 0.13, 0.08, 0.05, Y), (0.0, -0.16, 0.14, 0.09, 0.06, Y),
                                (0.0, -0.26, 0.12, 0.08, 0.05, Y), (0.125, -0.30, 0.13, 0.07, 0.04, X),
                                (-0.125, -0.30, 0.13, 0.07, 0.04, X), (0.15, -0.13, 0.10, 0.07, 0.035, Y),
                                (-0.16, -0.19, 0.09, 0.06, 0.03, Y)):
        h = cast(bvh, V(x0, y0, 2.0), -Z)
        if h:
            shard(st, h[0], h[1], T, L, Wd, H, rng, k=7)
    P.add(st, HORN, c_stone, smooth=False)

    # ---- mane on the back of the skull, moss on one temple -----------------------
    hr = bmesh.new()
    for y0 in (0.15, 0.07, -0.02):
        for x0 in (-0.15, -0.08, 0.0, 0.08, 0.15):
            h = cast(bvh, V(x0 + rng.u(-0.02, 0.02), y0 + rng.u(-0.02, 0.02), 2.0), -Z)
            if h:
                tuft(hr, h[0], h[1], droop(h[1], V(x0 * 2.0, 1.0, 0.0)), rng.u(0.13, 0.2), rng.u(0.06, 0.08), rng)
    P.add(hr, FELL, c_hair)
    ms = bmesh.new()
    moss(ms, bvh, V(-0.6, -0.20, 0.6), V(0.7, 0.0, -0.7), 0.07, 0.02, rng, k=8)
    P.add(ms, FELL, c_moss)

    # ---- scar through the left brow ---------------------------------------------
    sc = bmesh.new()
    d = V(0.0, 0.6, -0.8)
    welt(sc, [cast(bvh, V(-0.21 + 0.12 * i / 8.0, -0.24 - 0.2 * i / 8.0, 0.0) - d * 2.0, d) for i in range(9)],
         0.03, 0.012)
    P.add(sc, HAUT, c_scar)
    return P.finish()


# ---------------------------------------------------------------------------
#  3  TrollKiefer
# ---------------------------------------------------------------------------
def build_jaw():
    P = Part('TrollKiefer')
    rng = Rng(31)
    keys = [(0.09, 0, -0.02),
            (0.06, 0, -0.02, 0.12, 0.06, 0.06, 2.0),
            (0.0, 0, -0.03, 0.215, 0.09, 0.085, 2.2),
            (-0.08, 0, -0.055, 0.243, 0.09, 0.040, 2.4),
            (-0.17, 0, -0.070, 0.248, 0.09, 0.050, 2.5),
            (-0.26, 0, -0.075, 0.228, 0.085, 0.055, 2.5),
            (-0.325, 0, -0.075, 0.196, 0.08, 0.055, 2.4),
            (-0.37, 0, -0.070, 0.140, 0.065, 0.05, 2.2),
            (-0.392, 0, -0.07)]
    jaw = loft(keys, 26, 2, X, Z, Y)
    sculpt(jaw, [
        ((0.0, -0.21, -0.02), (0.16, 0.14, 0.04), -0.032),      # mouth floor
        ((0.0, -0.385, -0.05), (0.1, 0.03, 0.03), 0.018),       # lower lip
        ((0.0, -0.36, -0.14), 0.08, 0.028),                    # chin
        ((0.24, -0.03, -0.07), 0.09, 0.03),                    # jaw muscle
        ((0.18, -0.28, -0.05), 0.05, 0.02),                    # tusk root swelling
    ], namp=0.005, nscale=9.0)
    for f in jaw.faces:
        c = f.calc_center_median()
        if f.normal.z > 0.55 and abs(c.x) < 0.19 and -0.36 < c.y < -0.05:
            f.material_index = FLEISCH + 1
    bvh = BVHTree.FromBMesh(jaw)
    P.add(jaw, HAUT, lambda co, no, mi: C_FLESH if mi == FLEISCH else c_skin(co, no))

    tg = loft([(-0.33, 0, -0.045), (-0.30, 0, -0.045, 0.045, 0.02, 0.02, 2), (-0.21, 0, -0.045, 0.075, 0.03, 0.03, 2),
               (-0.11, 0, -0.045, 0.07, 0.03, 0.03, 2), (-0.05, 0, -0.045)], 8, 2, X, Z, Y)
    P.add(tg, FLEISCH, C_TONGUE)

    # ---- worn tusks: the right one long and blunt, the left one broken ----------
    def c_tusk(co, no, mi=0):
        return mix((0.42, 0.34, 0.22), (0.84, 0.78, 0.60), smoothstep(-0.04, 0.16, co.z) + 0.15 * nz(co, 30.0))
    tk = bmesh.new()
    tube(tk, [V(0.165, -0.27, -0.07), V(0.20, -0.30, 0.0), V(0.226, -0.32, 0.08), V(0.24, -0.33, 0.15),
              V(0.243, -0.325, 0.205)], [0.043, 0.041, 0.035, 0.028, 0.021], n=8, caps=('open', 'flat'))
    tube(tk, [V(-0.165, -0.27, -0.07), V(-0.20, -0.30, 0.0), V(-0.228, -0.32, 0.075), V(-0.238, -0.328, 0.125)],
         [0.043, 0.041, 0.036, 0.031], n=8, caps=('open', 'flat'))
    P.add(tk, HORN, c_tusk, sharp=40.0)

    th = bmesh.new()
    for x0, y0 in ((0.035, -0.352), (0.085, -0.335), (0.125, -0.305), (0.205, -0.19), (0.205, -0.13)):
        for sx in (1.0, -1.0):
            h = cast(bvh, V(sx * x0, y0, 2.0), -Z)
            if h:
                tube(th, [h[0] - Z * 0.012, h[0] + Z * rng.u(0.025, 0.045)], [0.015, 0.010], n=4, caps=('open', 'flat'))
    P.add(th, HORN, (0.66, 0.60, 0.44), sharp=40.0)

    hr = bmesh.new()
    for x0, y0 in ((-0.10, -0.31), (-0.035, -0.34), (0.035, -0.34), (0.10, -0.31), (0.0, -0.29), (-0.17, -0.22), (0.17, -0.22)):
        h = cast(bvh, V(x0, y0, -2.0), Z)
        if h:
            tuft(hr, h[0] + Z * 0.01, V(x0, -1.0, 0.0), -Z, rng.u(0.11, 0.17), 0.06, rng)
    P.add(hr, FELL, c_hair)
    return P.finish()


# ---------------------------------------------------------------------------
#  shared limb decoration helpers
# ---------------------------------------------------------------------------
def ring_cast(bvh, z, a0, a1, cnt, c=None):
    out = []
    for i in range(cnt):
        a = radians(a0 + (a1 - a0) * i / (cnt - 1))
        d = V(cos(a), sin(a), 0.0)
        out.append(cast(bvh, (c or Vector()) + V(0, 0, z) + d * 2.0, -d))
    return out


def limb_fur(bm, bvh, rng, zs, angs, L, w):
    for z in zs:
        for a in angs:
            ar = radians(a + rng.u(-9, 9))
            d = V(cos(ar), sin(ar), 0.0)
            h = cast(bvh, V(0, 0, z + rng.u(-0.02, 0.02)) + d * 2.0, -d)
            if h:
                tuft(bm, h[0], h[1], droop(h[1], d), rng.u(L * 0.95, L * 1.5), w * 0.85, rng)


# ---------------------------------------------------------------------------
#  4  TrollOberarm   (right, origin = shoulder joint, elbow at z=-0.78)
# ---------------------------------------------------------------------------
def build_upper_arm():
    P = Part('TrollOberarm')
    rng = Rng(41)
    keys = ball_cap(0.0, 0.33, 1.0, 0.02) + [
        (0.0, 0.02, 0.0, 0.33, 0.34, 0.33, 2.0),
        (-0.15, 0.02, 0.0, 0.295, 0.30, 0.30, 2.0),
        (-0.30, 0.01, 0.0, 0.245, 0.27, 0.27, 2.0),
        (-0.45, 0.0, 0.0, 0.215, 0.24, 0.25, 2.0),
        (-0.60, 0.0, 0.0, 0.195, 0.21, 0.215, 2.0),
        (-0.70, 0.0, 0.0, 0.19, 0.20, 0.20, 2.0),
        (-0.78, 0.0, 0.0, 0.19, 0.19, 0.19, 2.0)] + list(reversed(ball_cap(-0.78, 0.19, -1.0)))
    arm = loft(keys, 20, 2)
    sculpt(arm, [((0.0, -0.22, -0.36), (0.14, 0.1, 0.17), 0.040),     # biceps
                 ((0.06, 0.22, -0.30), (0.15, 0.1, 0.2), 0.045),      # triceps
                 ((0.24, 0.0, -0.20), (0.1, 0.2, 0.12), -0.02),       # deltoid insertion
                 ((0.20, 0.0, 0.10), 0.2, 0.03)], sym=False, namp=0.008, nscale=7.0, noff=1.0)
    bvh = BVHTree.FromBMesh(arm)
    P.add(arm, HAUT, c_skin)

    st = bmesh.new()                                                   # natural stone pauldron
    for d, L, Wd, H in ((V(0.05, 0.0, 1.0), 0.24, 0.17, 0.10), (V(0.5, -0.35, 0.8), 0.20, 0.15, 0.08),
                        (V(0.55, 0.3, 0.75), 0.21, 0.15, 0.09), (V(0.9, -0.05, 0.42), 0.19, 0.14, 0.07),
                        (V(0.1, 0.6, 0.78), 0.18, 0.13, 0.07), (V(0.1, -0.62, 0.75), 0.16, 0.12, 0.05),
                        (V(0.95, 0.3, 0.0), 0.15, 0.11, 0.05), (V(0.8, 0.55, 0.3), 0.14, 0.10, 0.05)):
        d = d.normalized()
        h = cast(bvh, d * 2.0, -d)
        if h:
            shard(st, h[0], h[1], Y, L, Wd, H, rng, lean=rng.u(-0.1, 0.1))
    P.add(st, HORN, c_stone, smooth=False)

    hr = bmesh.new()
    limb_fur(hr, bvh, rng, (-0.12, -0.26, -0.40, -0.54), (15, 55, 95, 135), 0.17, 0.085)
    P.add(hr, FELL, c_hair)
    ms = bmesh.new()
    moss(ms, bvh, V(1.5, 1.2, 0.9), V(-1.5, -1.2, -0.75), 0.10, 0.03, rng, k=8)
    P.add(ms, FELL, c_moss)
    sc = bmesh.new()
    welt(sc, ring_cast(bvh, -0.47, -150, 20, 11), 0.045, 0.016)
    welt(sc, [cast(bvh, V(0.1 + 0.02 * i, -2.0, -0.12 - 0.05 * i), Y) for i in range(7)], 0.035, 0.014)
    P.add(sc, HAUT, c_scar)
    return P.finish()


# ---------------------------------------------------------------------------
#  5  TrollUnterarm  (right, origin = elbow, grip axis = Y through z=-0.86)
# ---------------------------------------------------------------------------
def build_forearm():
    P = Part('TrollUnterarm')
    rng = Rng(53)
    keys = ball_cap(0.0, 0.20, 1.0) + [
        (0.0, 0, 0, 0.20, 0.20, 0.20, 2.0),
        (-0.12, 0.0, 0, 0.232, 0.22, 0.24, 2.0),
        (-0.26, 0.0, 0, 0.248, 0.23, 0.26, 2.1),
        (-0.40, 0.0, 0, 0.212, 0.20, 0.22, 2.1),
        (-0.52, 0.0, 0, 0.172, 0.165, 0.172, 2.0),
        (-0.60, 0.0, 0, 0.152, 0.145, 0.148, 2.0),
        (-0.655, 0.0, 0, 0.135, 0.15, 0.15, 2.0),
        (-0.685, 0, 0)]
    arm = loft(keys, 18, 2)
    sculpt(arm, [((0.2, 0.05, -0.22), (0.1, 0.15, 0.18), 0.03), ((-0.15, -0.12, -0.2), 0.14, 0.025),
                 ((0.0, 0.2, -0.05), 0.1, 0.03)], sym=False, namp=0.008, nscale=7.0, noff=4.0)
    bvh = BVHTree.FromBMesh(arm)
    P.add(arm, HAUT, c_skin)

    # ---- hand: a hook around the Y axis through GRIP --------------------------
    def pt(phi, rho, y):
        a = radians(phi)
        return V(rho * cos(a), y, GRIP.z + rho * sin(a))
    hd = bmesh.new()
    r0 = LOG_R + 0.004
    rings = []
    for phi in (102, 80, 56, 32, 8, -14):
        r1 = 0.262 + (0.025 if phi > 70 else 0.0)
        rings.append([pt(phi, a, b) for a, b in ((r0, -0.13), (r0, 0.13), (r0 + 0.022, 0.158), (r1 - 0.028, 0.158),
                                                 (r1, 0.125), (r1, -0.125), (r1 - 0.028, -0.158), (r0 + 0.022, -0.158))])
    bridge(hd, rings, 'flat', 'flat')
    rc = r0 + 0.052
    for yk, sc_ in ((-0.106, 1.0), (0.0, 1.04), (0.106, 0.94)):                  # three thick fingers
        phis = (2, -20, -46, -74, -100, -126, -152)
        rad = (0.050, 0.057, 0.050, 0.048, 0.053, 0.045, 0.038)
        tube(hd, [pt(p, rc + (0.006 if i in (1, 4) else 0.0), yk) for i, p in enumerate(phis)],
             [r * sc_ for r in rad], n=6, up=Y)
    tphi = (112, 128, 146, 164, 180)                                            # thumb, over the top
    tube(hd, [pt(p, rc + 0.004, -0.135 - 0.012 * i) for i, p in enumerate(tphi)],
         [0.060, 0.057, 0.051, 0.047, 0.039], n=6, up=Y)
    P.add(hd, HAUT, c_skin)
    nl = bmesh.new()
    for yk in (-0.106, 0.0, 0.106):
        tube(nl, [pt(-146, rc + 0.036, yk), pt(-160, rc + 0.03, yk), pt(-176, rc - 0.004, yk)], [0.031, 0.027],
             n=5, caps=('open', 'tip'), up=Y)
    tube(nl, [pt(168, rc + 0.04, -0.18), pt(182, rc + 0.034, -0.185), pt(197, rc + 0.0, -0.19)], [0.031, 0.027],
         n=5, caps=('open', 'tip'), up=Y)
    P.add(nl, HORN, c_nail, sharp=40.0)

    # ---- iron cuff, staple and a short length of chain -------------------------
    ir = bmesh.new()
    CZ = V(0.0, 0.0, -0.555)
    band(ir, CZ, X, Y, Z, 0.178, 0.172, rect_profile(0.036, 0.125, 0.010), 14)
    for i in range(5):
        a = 2 * pi * (i + 0.25) / 5
        d = V(cos(a), sin(a), 0.0)
        rivet(ir, CZ + V(d.x * 0.214, d.y * 0.208, 0.0), d, 0.014)
    box(ir, basis(Y, Z, -X, CZ + V(-0.215, 0.0, 0.0)), 0.09, 0.14, 0.035, 0.008)   # hinge plate
    d = V(cos(radians(62)), sin(radians(62)), 0.0)
    sp = CZ + d * 0.222 + V(0, 0, -0.025)
    tube(ir, [sp + (d * (cos(2 * pi * i / 8) + 0.55) + Z * sin(2 * pi * i / 8)) * 0.03 for i in range(8)],
         0.011, n=4, closed=True, up=d.cross(Z))
    p0 = sp + d * 0.03 + V(0, 0, -0.045)
    chain(ir, [p0, p0 + V(0.004, 0.006, -0.20)], [d, d], 3, L=0.085, Wd=0.055, wire=0.012)
    P.add(ir, EISEN, c_iron, sharp=40.0)

    st = bmesh.new()                                                            # elbow callus
    for d, zz, L in ((V(0.3, 1.0, 0.0), -0.03, 0.17), (V(0.85, 0.55, 0.0), -0.17, 0.15)):
        d = d.normalized()
        h = cast(bvh, V(0, 0, zz) + d * 2.0, -d)
        if h:
            shard(st, h[0], h[1], Z, L, 0.10, 0.05, rng, k=7)
    P.add(st, HORN, c_stone, smooth=False)
    hr = bmesh.new()
    limb_fur(hr, bvh, rng, (-0.10, -0.26), (10, 60, 110, 160), 0.17, 0.09)
    P.add(hr, FELL, c_hair)
    sc = bmesh.new()
    welt(sc, ring_cast(bvh, -0.455, 0, 330, 9), 0.04, 0.016)                  # chafing above the cuff
    P.add(sc, HAUT, c_scar)
    return P.finish()


# ---------------------------------------------------------------------------
#  6  TrollSchenkel  (right, origin = hip joint, knee at z=-0.52)
# ---------------------------------------------------------------------------
def build_thigh():
    P = Part('TrollSchenkel')
    rng = Rng(61)
    keys = ball_cap(0.0, 0.27, 1.0) + [
        (0.0, 0.0, 0.0, 0.27, 0.27, 0.28, 2.0),
        (-0.13, 0.035, 0.0, 0.275, 0.28, 0.285, 2.0),
        (-0.27, 0.055, 0.0, 0.25, 0.26, 0.26, 2.0),
        (-0.40, 0.03, 0.0, 0.215, 0.22, 0.22, 2.0),
        (-0.52, 0.0, 0.0, 0.19, 0.19, 0.19, 2.0)] + list(reversed(ball_cap(-0.52, 0.19, -1.0)))
    leg = loft(keys, 24, 2)
    sculpt(leg, [((0.08, -0.24, -0.22), (0.16, 0.1, 0.17), 0.04), ((0.27, 0.0, -0.2), (0.08, 0.2, 0.2), 0.02),
                 ((0.0, 0.24, -0.25), 0.15, 0.03), ((0.0, -0.2, -0.5), 0.09, 0.03)],
           sym=False, namp=0.008, nscale=7.0, noff=6.0)
    bvh = BVHTree.FromBMesh(leg)
    P.add(leg, HAUT, c_skin)
    hr = bmesh.new()
    limb_fur(hr, bvh, rng, (-0.10, -0.23, -0.36), (-25, 20, 65, 110), 0.16, 0.085)
    P.add(hr, FELL, c_hair)
    st = bmesh.new()
    for d, zz in ((V(0.2, -1.0, 0.0), -0.50), (V(0.9, -0.3, 0.0), -0.3)):       # knee cap, hip plate
        d = d.normalized()
        h = cast(bvh, V(0, 0, zz) + d * 2.0, -d)
        if h:
            shard(st, h[0], h[1], Z, 0.15, 0.12, 0.05, rng, k=7)
    P.add(st, HORN, c_stone, smooth=False)
    ms = bmesh.new()
    moss(ms, bvh, V(1.6, 0.8, -0.12), V(-1.6, -0.8, 0.0), 0.09, 0.028, rng, k=8)
    P.add(ms, FELL, c_moss)
    sc = bmesh.new()
    welt(sc, [cast(bvh, V(-0.05 + 0.035 * i, -2.0, -0.12 - 0.04 * i), Y) for i in range(8)], 0.04, 0.015)
    P.add(sc, HAUT, c_scar)
    return P.finish()


# ---------------------------------------------------------------------------
#  7  TrollWade  (right, origin = knee, sole at z=-0.56)
# ---------------------------------------------------------------------------
def build_shin():
    P = Part('TrollWade')
    rng = Rng(71)
    keys = ball_cap(0.0, 0.20, 1.0) + [
        (0.0, 0, 0, 0.20, 0.20, 0.20, 2.0),
        (-0.14, 0.0, 0.0, 0.195, 0.17, 0.225, 2.0),
        (-0.28, 0.0, 0.0, 0.165, 0.15, 0.185, 2.0),
        (-0.40, 0.0, 0.0, 0.14, 0.135, 0.145, 2.0),
        (-0.48, 0.0, 0.0, 0.135, 0.14, 0.14, 2.0),
        (-0.535, 0, 0)]
    leg = loft(keys, 16, 2)
    sculpt(leg, [((0.0, 0.2, -0.16), (0.14, 0.1, 0.14), 0.03), ((0.0, -0.17, -0.2), (0.06, 0.06, 0.2), 0.02)],
           sym=False, namp=0.007, nscale=7.0, noff=8.0)
    bvh = BVHTree.FromBMesh(leg)
    P.add(leg, HAUT, c_skin)

    # ---- broad splayed foot: flat sole exactly at z = SOLE_Z --------------------
    MF = Matrix.Rotation(radians(-9.0), 4, 'Z')
    ft = bmesh.new()
    loft([(0.20, 0, -0.50), (0.165, 0.0, -0.50, 0.10, 0.06, 0.07, 2.5), (0.06, 0.0, -0.492, 0.145, 0.068, 0.13, 2.5),
          (-0.07, 0.01, -0.496, 0.172, 0.064, 0.105, 2.6), (-0.19, 0.02, -0.502, 0.198, 0.058, 0.078, 2.8),
          (-0.28, 0.02, -0.507, 0.202, 0.053, 0.062, 2.8), (-0.335, 0.02, -0.512)], 16, 2, X, Z, Y, bm=ft)
    for cx, ln, wd in ((-0.125, 0.0, 0.94), (0.02, 0.025, 1.08), (0.165, -0.005, 0.98)):       # three toes
        loft([(-0.24, cx, -0.513), (-0.28, cx, -0.513, 0.06 * wd, 0.047, 0.05, 2.4),
              (-0.36 - ln, cx * 1.08, -0.515, 0.066 * wd, 0.045, 0.05, 2.4),
              (-0.415 - ln, cx * 1.12, -0.52, 0.052 * wd, 0.04, 0.038, 2.2), (-0.445 - ln, cx * 1.13, -0.523)],
             10, 2, X, Z, Y, bm=ft)
    for v in ft.verts:
        if v.co.z < SOLE_Z + 0.012:
            v.co.z = SOLE_Z
    P.add(ft, HAUT, c_skin, M=MF)
    nl = bmesh.new()
    for cx, ln in ((-0.125, 0.0), (0.02, 0.025), (0.165, -0.005)):
        x1 = cx * 1.13
        tube(nl, [V(x1 * 0.98, -0.375 - ln, -0.478), V(x1, -0.425 - ln, -0.492), V(x1 * 1.02, -0.485 - ln, -0.535)],
             [0.042, 0.036], n=6, caps=('open', 'tip'), up=Z, flat=1.25)
    P.add(nl, HORN, c_nail, sharp=40.0, M=MF)

    hr = bmesh.new()
    limb_fur(hr, bvh, rng, (-0.10, -0.24), (0, 55, 110, 165), 0.15, 0.08)
    limb_fur(hr, bvh, rng, (-0.38,), (-60, 0, 60, 120, 180, 240), 0.13, 0.08)          # fetlock
    P.add(hr, FELL, c_hair)
    sc = bmesh.new()
    welt(sc, ring_cast(bvh, -0.33, 20, 340, 13), 0.04, 0.015)                         # old shackle scar
    P.add(sc, HAUT, c_scar)
    return P.finish()


# ---------------------------------------------------------------------------
#  8  TrollRamme  (origin = grip, trunk along Y, boar head at -Y)
# ---------------------------------------------------------------------------
def ram_radius(y):
    g = smoothstep(0.23, 0.50, abs(y))
    r = LOG_R + 0.085 * g + 0.012 * sin(y * 2.3 + 1.0) * g
    if y > 0.9:
        r -= 0.022 * smoothstep(0.9, 1.3, y)
    return min(r, 0.268)


def build_ram():
    P = Part('TrollRamme')
    rng = Rng(83)
    NS = 16

    # ---- oak trunk: worn smooth and thin at the grip, bark elsewhere -------------
    def ring(y, f=1.0, bark=True):
        out = []
        g = smoothstep(0.23, 0.50, abs(y))
        for j in range(NS):
            a = 2 * pi * j / NS
            r = ram_radius(y)
            if bark:
                r *= 1.0 + 0.04 * g * noise.noise(V(cos(a) * 1.6, sin(a) * 1.6, y * 0.9 + 4.0))
                r += 0.016 * g * noise.noise(V(cos(a) * 5.0, sin(a) * 5.0, y * 0.5))
            out.append(V(cos(a) * min(r, 0.27) * f, y, sin(a) * min(r, 0.27) * f))
        return out
    ys = [1.275, 1.1, 0.9, 0.72, 0.56, 0.46, 0.38, 0.30, 0.22, 0.0, -0.22, -0.30, -0.38,
          -0.46, -0.56, -0.72, -0.9, -1.1, -1.3, -1.6]
    tr = bmesh.new()
    bridge(tr, [ring(1.30, 0.5, False), ring(1.30, 0.9, False)] + [ring(y) for y in ys], V(0, 1.288, 0), 'flat')
    sculpt(tr, [((0.2, 0.74, 0.14), 0.08, 0.03), ((-0.21, -0.82, -0.12), 0.09, 0.03), ((0.05, -0.62, 0.24), 0.06, -0.02),
                ((-0.15, 0.95, 0.17), 0.07, -0.02)], sym=False)

    def c_oak(co, no, mi=0):
        if co.y > 1.287:                                               # end grain with year rings
            return mix((0.62, 0.48, 0.28), (0.45, 0.32, 0.17), 0.5 + 0.5 * sin(sqrt(co.x * co.x + co.z * co.z) * 150.0))
        c = mix((0.17, 0.12, 0.07), (0.43, 0.31, 0.18), 0.5 + 0.9 * noise.noise(V(co.x * 14.0, co.y * 1.1, co.z * 14.0)))
        return mix((0.50, 0.38, 0.24), c, smoothstep(0.2, 0.5, abs(co.y)))   # polished by the hand
    P.add(tr, EICHE, c_oak, sharp=45.0)
    stb = bmesh.new()                                                  # hacked-off branch stubs
    for y0, a in ((0.74, 35.0), (-0.82, 210.0)):
        d = V(cos(radians(a)), 0.15, sin(radians(a))).normalized()
        b = V(cos(radians(a)), 0, sin(radians(a))) * (ram_radius(y0) - 0.03) + V(0, y0, 0)
        tube(stb, [b, b + d * 0.07, b + d * 0.12], [0.075, 0.062, 0.052], n=7, caps=('open', 'flat'))
    P.add(stb, EICHE, c_oak, sharp=40.0)

    # ---- iron hoops, straps and rivets --------------------------------------------
    ir = bmesh.new()
    for y0 in (1.17, 0.62, -0.62, -0.84):
        r = ram_radius(y0)
        band(ir, V(0, y0, 0), X, Z, Y, r, r, [(-0.014, -0.04), (0.022, -0.03), (0.022, 0.03), (-0.014, 0.04)], NS, False)
        for i in range(6):
            a = 2 * pi * (i + 0.5) / 6 + y0
            d = V(cos(a), 0, sin(a))
            rivet(ir, d * (r + 0.022) + V(0, y0, 0), d, 0.014)
    for a in (45.0, 135.0, 225.0, 315.0):                              # langets of the head
        d = V(cos(radians(a)), 0, sin(radians(a)))
        r = ram_radius(-1.1) + 0.012
        box(ir, basis(d.cross(Y), Y, d, d * r + V(0, -1.10, 0)), 0.085, 0.36, 0.024, 0.007)
        for y0 in (-0.98, -1.16):
            rivet(ir, d * (r + 0.012) + V(0, y0, 0), d, 0.013)

    # ---- forged boar skull -----------------------------------------------------------
    hk = [(-1.262, 0, 0), (-1.265, 0, 0, 0.292, 0.292, 0.292, 2), (-1.29, 0, 0, 0.30, 0.30, 0.30, 2),
          (-1.44, 0, 0, 0.30, 0.30, 0.30, 2), (-1.52, 0, 0.01, 0.325, 0.29, 0.33, 2.1),
          (-1.61, 0, 0.02, 0.37, 0.28, 0.36, 2.3), (-1.70, 0, 0.02, 0.35, 0.27, 0.34, 2.3),
          (-1.78, 0, 0.02, 0.26, 0.20, 0.21, 2.2), (-1.90, 0, 0.02, 0.185, 0.13, 0.15, 2.3),
          (-2.02, 0, 0.02, 0.165, 0.12, 0.14, 2.3), (-2.07, 0, 0.02, 0.215, 0.14, 0.175, 2.2),
          (-2.097, 0, 0.02, 0.205, 0.13, 0.165, 2.2), (-2.10, 0, 0.02, 0.10, 0.065, 0.08, 2.0), (-2.10, 0, 0.02)]
    hd = loft(hk, 18, [1, 2, 1, 2, 2, 2, 2, 2, 1, 1, 1], X, Z, Y)

    def snarl(co, no):                                                 # wrinkled snout
        if -2.04 < co.y < -1.80 and no.z > 0.1:
            return 0.016 * sin((co.y + 1.80) * 78.0) * smoothstep(0.1, 0.5, no.z)
        return 0.0
    sculpt(hd, [((0.20, -1.765, 0.14), (0.075, 0.06, 0.06), -0.07),    # eye pits
                ((0.2, -1.705, 0.28), (0.12, 0.05, 0.06), 0.05),       # brow
                ((0.33, -1.66, -0.05), 0.09, 0.035),                   # cheek flange
                ((0.07, -2.10, 0.03), 0.04, -0.035),                   # nostrils
                ((0.0, -1.62, 0.37), (0.06, 0.12, 0.05), 0.03)], fn=snarl)
    hbvh = BVHTree.FromBMesh(hd)
    # copy the head shell into the iron scratch mesh
    hd.verts.index_update()
    vmap = [ir.verts.new(v.co) for v in hd.verts]
    for f in hd.faces:
        ir.faces.new([vmap[v.index] for v in f.verts])
    hd.free()
    loft([(-1.70, 0, -0.22), (-1.73, 0, -0.235, 0.22, 0.07, 0.05, 2.2), (-1.82, 0, -0.215, 0.215, 0.085, 0.06, 2.3),
          (-1.92, 0, -0.195, 0.18, 0.075, 0.055, 2.3), (-2.0, 0, -0.185, 0.15, 0.065, 0.05, 2.2),
          (-2.04, 0, -0.18, 0.10, 0.05, 0.04, 2.0), (-2.06, 0, -0.18)], 12, 2, X, Z, Y, bm=ir)       # lower jaw
    for y0 in (-1.29, -1.44):
        band(ir, V(0, y0, 0), X, Z, Y, 0.30, 0.30, [(-0.01, -0.03), (0.02, -0.022), (0.02, 0.022), (-0.01, 0.03)], 20, False)
    for i in range(8):
        a = 2 * pi * (i + 0.5) / 8
        d = V(cos(a), 0, sin(a))
        rivet(ir, d * 0.30 + V(0, -1.365, 0), d, 0.016)
    for s in (1.0, -1.0):
        tube(ir, [V(s * 0.13, -1.90, -0.19), V(s * 0.25, -1.95, -0.14), V(s * 0.35, -2.0, -0.04),
                  V(s * 0.40, -2.0, 0.10), V(s * 0.385, -1.955, 0.23)], [0.068, 0.064, 0.052, 0.034],
             n=6, caps=('open', 'tip'))                                                        # tusks
        tube(ir, [V(s * 0.15, -1.99, -0.04), V(s * 0.26, -2.04, -0.01), V(s * 0.32, -2.06, 0.08)], [0.036, 0.03],
             n=5, caps=('open', 'tip'))
        e0 = V(s * 0.27, -1.60, 0.24)                                                         # swept-back ears
        dd = V(s * 0.75, 0.5, 0.45).normalized()
        tube(ir, [e0, e0 + dd * 0.10, e0 + dd * 0.21, e0 + dd * 0.31], [0.07, 0.09, 0.055], n=6,
             caps=('open', 'tip'), up=V(0, -0.6, 0.8), flat=0.3)
        for y0, up in ((-1.895, True), (-1.94, True), (-1.985, True), (-2.03, True),
                       (-1.915, False), (-1.962, False), (-2.008, False)):                    # snarling teeth
            xx = s * (0.155 if up else 0.135)
            if up:
                tube(ir, [V(xx, y0, -0.085), V(xx * 1.03, y0, -0.15)], [0.02], n=3, caps=('open', 'tip'))
            else:
                tube(ir, [V(xx, y0, -0.16), V(xx * 1.05, y0, -0.105)], [0.018], n=3, caps=('open', 'tip'))
    P.add(ir, EISEN, c_iron, sharp=38.0)
    cr = bmesh.new()                                                    # bristle crest
    for y0, H in ((-1.50, 0.07), (-1.59, 0.10), (-1.68, 0.09), (-1.80, 0.05)):
        h = cast(hbvh, V(0, y0, 2.0), -Z)
        if h:
            shard(cr, h[0], h[1], Y, 0.13, 0.055, H, rng, k=6, keel=0.1, lean=0.3)
    P.add(cr, EISEN, c_iron, smooth=False)

    # ---- rope: two lashings with carrying loops -----------------------------------------
    rp = bmesh.new()
    for y0 in (0.80, -0.98):
        path = []
        for i in range(19):
            a = 2 * pi * i / 10.0
            y = y0 + 0.052 * a / (2 * pi)
            r = ram_radius(y) + 0.03
            path.append(V(cos(a) * r, y, sin(a) * r))
        tube(rp, path, 0.025, n=4, ang0=pi / 4)
        R = ram_radius(y0 + 0.05)
        for s in (1.0, -1.0):
            lp = []
            for i in range(9):
                t = i / 8.0
                lp.append(V(s * (R + 0.01 + 0.07 * sin(pi * t)), y0 + 0.05 - 0.085 * cos(pi * t),
                            0.06 - 0.44 * sin(pi * t) ** 0.8))
            tube(rp, lp, 0.023, n=4, ang0=pi / 4)
    P.add(rp, SEIL, c_rope)
    return P.finish()


# ---------------------------------------------------------------------------
#  public API
# ---------------------------------------------------------------------------
def build():
    """Build all parts, link them to the collection 'Troll' and return them."""
    names = ('TrollKoerper', 'TrollKopf', 'TrollKiefer', 'TrollOberarm', 'TrollUnterarm',
             'TrollSchenkel', 'TrollWade', 'TrollRamme')
    for o in list(bpy.data.objects):                     # clean re-run (also mirrored preview copies)
        if o.type == 'MESH' and o.name.split('.')[0] in names:
            me = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if me is not None and me.users == 0:
                bpy.data.meshes.remove(me)
    objs = [build_torso(), build_head(), build_jaw(), build_upper_arm(), build_forearm(),
            build_thigh(), build_shin(), build_ram()]
    col = bpy.data.collections.get('Troll')
    if col is None:
        col = bpy.data.collections.new('Troll')
    scene = bpy.context.scene
    if col.name not in scene.collection.children:
        try:
            scene.collection.children.link(col)
        except RuntimeError:
            pass
    for o in objs:
        col.objects.link(o)
    return objs


def assemble(objs, location=(0.0, 0.0, 0.0), rot_z=0.0, copies=False, tag=''):
    """Parent the parts into the rest pose (feet on z=0).  The left limbs are
    linked duplicates mirrored with scale.x=-1, exactly as the game does it."""
    by = {o.name.split('.')[0]: o for o in objs}
    col = objs[0].users_collection[0] if objs[0].users_collection else bpy.context.scene.collection

    def inst(key, suffix=''):
        src = by[key]
        if not copies and not suffix:
            return src
        name = key + suffix + tag
        old = bpy.data.objects.get(name)
        if old is not None:
            bpy.data.objects.remove(old, do_unlink=True)
        o = bpy.data.objects.new(name, src.data)
        col.objects.link(o)
        return o

    def put(o, parent, loc, rot=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0)):
        o.parent = parent
        o.location = loc
        o.rotation_euler = rot
        o.scale = scale
        return o

    body = put(inst('TrollKoerper'), None, Vector(location) + V(0, 0, -(HIP.z + KNEE.z + SOLE_Z)), (0, 0, rot_z))
    head = put(inst('TrollKopf'), body, NECK, (radians(4), 0, 0))
    put(inst('TrollKiefer'), head, JAW, (radians(11), 0, 0))
    ab = radians(7.0)
    for s, suf in ((1.0, ''), (-1.0, '.L')):
        ua = put(inst('TrollOberarm', suf), body, V(s * SHOULDER.x, SHOULDER.y, SHOULDER.z), (0, -s * ab, 0), (s, 1, 1))
        fa = put(inst('TrollUnterarm', suf), ua, ELBOW)
        if s > 0:
            put(inst('TrollRamme'), fa, GRIP)
        th = put(inst('TrollSchenkel', suf), body, V(s * HIP.x, HIP.y, HIP.z), (0, 0, 0), (s, 1, 1))
        put(inst('TrollWade', suf), th, KNEE)
    return body


def preview(objs):
    """Rest-pose line-up with a high isometric camera and a cold key light."""
    scene = bpy.context.scene
    assemble(objs)
    for name in ('TrollKamera', 'TrollSonne', 'TrollFuelllicht'):
        old = bpy.data.objects.get(name)
        if old is not None:
            bpy.data.objects.remove(old, do_unlink=True)
    cam_d = bpy.data.cameras.new('TrollKamera')
    cam_d.type = 'ORTHO'
    cam_d.ortho_scale = 7.6
    cam = bpy.data.objects.new('TrollKamera', cam_d)
    d = V(0.55, -0.62, 0.72).normalized()
    cam.location = V(0.3, -0.55, 1.15) + d * 14.0
    cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    for name, energy, colr, dr in (('TrollSonne', 4.0, (1.0, 0.95, 0.88), V(-0.35, -0.45, 0.8)),
                                   ('TrollFuelllicht', 1.2, (0.6, 0.72, 1.0), V(0.7, 0.5, 0.4))):
        ld = bpy.data.lights.new(name, 'SUN')
        ld.energy = energy
        ld.color = colr
        lo = bpy.data.objects.new(name, ld)
        lo.rotation_euler = dr.normalized().to_track_quat('Z', 'Y').to_euler()
        scene.collection.objects.link(lo)


if __name__ == "__main__":
    preview(build())
