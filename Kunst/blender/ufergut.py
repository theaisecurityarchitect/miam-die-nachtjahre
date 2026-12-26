# Fuenf Requisiten: Knochenthron, Wachfeuer, Karren, Zaun, Palisade
# Blender 5.x  -  nur bpy, bmesh, mathutils, math.  Front = -Y, Z oben, Meter.
# Aufruf: build() -> Liste von Mesh-Objekten (Ursprung = Bodenmitte).
# Rote Bemalung (Orks) liegt auf dem Slot 'Banner', Saecke/Flechtwerk auf 'Seil'.
import bpy
import bmesh
import math
from math import sin, cos, pi, radians, sqrt, exp
from mathutils import Vector, Matrix, noise

MATS = ('Eiche', 'Schiffsholz', 'Silber', 'Glut', 'Seil', 'Knochen', 'Banner', 'Fels')
EI, SH, SI, GL, SE, KN, BA, FE = range(8)
MAT_LOOK = {  # Farbe, Rauheit, Metall, Leuchten
    'Eiche': ((0.16, 0.10, 0.06), 0.9, 0.0, 0.0),
    'Schiffsholz': ((0.74, 0.64, 0.47), 0.55, 0.0, 0.0),
    'Silber': ((0.86, 0.87, 0.90), 0.28, 1.0, 0.0),

    'Glut': ((1.0, 0.30, 0.04), 0.6, 0.0, 6.0),
    'Seil': ((0.45, 0.36, 0.22), 0.95, 0.0, 0.0),
    'Knochen': ((0.80, 0.75, 0.62), 0.6, 0.0, 0.0),
    'Banner': ((0.50, 0.035, 0.03), 0.85, 0.0, 0.0),
    'Fels': ((0.34, 0.34, 0.33), 0.9, 0.0, 0.0),
}
BUDGET = {'Knochenthron': 28000, 'Wachfeuer': 6000, 'Karren': 6000, 'Zaun': 6000, 'Palisade': 6000}
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def V(x, y, z):
    return Vector((x, y, z))


def T(x, y, z):
    return Matrix.Translation((x, y, z))



def RX(d):
    return Matrix.Rotation(radians(d), 4, 'X')


def RY(d):
    return Matrix.Rotation(radians(d), 4, 'Y')


def RZ(d):
    return Matrix.Rotation(radians(d), 4, 'Z')


class Rng:
    """Kleiner deterministischer Zufallsgenerator (LCG)."""


    def __init__(self, seed):
        self.s = (seed * 2654435761 + 97) & 0xFFFFFFFF
        for _ in range(4):
            self.r()

    def r(self):
        self.s = (self.s * 1664525 + 1013904223) & 0xFFFFFFFF
        return (self.s >> 8) / 16777216.0

    def u(self, a, b):
        return a + (b - a) * self.r()


def hsh(a, b=0.0):
    v = sin(a * 12.9898 + b * 78.233 + 1.37) * 43758.5453

    return v - math.floor(v)


def nz(p, f=1.0, s=0.0):
    return noise.noise(Vector((p[0] * f + s * 3.17, p[1] * f + s * 1.71, p[2] * f - s * 2.3)))


def cr(pts, sub=4):
    """Catmull-Rom durch Stuetzpunkte."""
    P = [Vector(p) for p in pts]
    n = len(P)
    out = []
    for i in range(n - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)]
        for s in range(sub):
            t = s / sub

            out.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (3 * p1 - p0 - 3 * p2 + p3) * t * t * t))
    out.append(P[-1])
    return out


def lerp(a, b, t):
    return a + (b - a) * t


def ramp(keys, t):
    """Stueckweise linear: keys = [(t, wert), ...]."""
    if t <= keys[0][0]:
        return keys[0][1]
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]

        if t <= b[0]:
            return lerp(a[1], b[1], (t - a[0]) / (b[0] - a[0]))
    return keys[-1][1]


# ----------------------------------------------------------------------------
# Builder
# ----------------------------------------------------------------------------
class Builder:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.stack = [Matrix.Identity(4)]
        self.fthr = []
        self.verts = []


    def push(self, m):
        self.stack.append(self.stack[-1] @ m)

    def pop(self):
        self.stack.pop()

    def mark(self):
        return len(self.verts)

    def ground(self, start, z=0.0):
        """Alles ab 'start' so verschieben, dass der tiefste Punkt auf z liegt."""
        vs = self.verts[start:]
        if vs:
            dz = z - min(v.co.z for v in vs)
            for v in vs:
                v.co.z += dz


    def add(self, verts, faces, mat, thr=60, away=None):
        M = self.stack[-1]
        flip = M.determinant() < 0
        loc = [Vector(v) for v in verts]
        bv = [self.bm.verts.new(M @ v) for v in loc]
        self.verts.extend(bv)
        aw = Vector(away) if away is not None else None
        for fi, f in enumerate(faces):
            g = []
            for i in f:
                if not g or g[-1] != i:
                    g.append(i)
            if len(g) > 1 and g[0] == g[-1]:
                g.pop()
            if len(g) < 3 or len(set(g)) != len(g):

                continue
            if aw is not None:
                nrm = Vector((0, 0, 0))
                cen = Vector((0, 0, 0))
                for k in range(len(g)):
                    a, b = loc[g[k]], loc[g[(k + 1) % len(g)]]
                    nrm += a.cross(b)
                    cen += a
                if nrm.dot(cen / len(g) - aw) < 0:
                    g.reverse()
            if flip:
                g.reverse()
            try:
                face = self.bm.faces.new([bv[i] for i in g])
            except ValueError:
                continue

            face.material_index = mat[fi] if isinstance(mat, (list, tuple)) else mat
            self.fthr.append(thr)

    def tris(self):
        return sum(len(f.verts) - 2 for f in self.bm.faces)

    def finish(self, recenter=False, floor=None):
        bm = self.bm
        if floor is not None:
            for v in bm.verts:
                if v.co.z < floor:
                    v.co.z = floor
        if recenter and bm.verts:
            xs = [v.co.x for v in bm.verts]
            ys = [v.co.y for v in bm.verts]
            d = Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, 0.0))

            for v in bm.verts:
                v.co += d
        bm.faces.index_update()
        bm.normal_update()
        uv = bm.loops.layers.uv.new('UVMap')
        for f in bm.faces:  # Box-Projektion in Metern
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for l in f.loops:
                c = l.vert.co
                if az >= ax and az >= ay:
                    l[uv].uv = (c.x, c.y)
                elif ax >= ay:
                    l[uv].uv = (c.y, c.z)
                else:
                    l[uv].uv = (c.x, c.z)

            f.smooth = True
        for e in bm.edges:
            lf = e.link_faces
            if len(lf) == 2:
                t = min(self.fthr[lf[0].index], self.fthr[lf[1].index])
                e.smooth = e.calc_face_angle(0.0) <= radians(t)
            else:
                e.smooth = False
        n_tri = self.tris()
        if n_tri > BUDGET.get(self.name, 10 ** 9):
            print('WARNUNG: %s hat %d Dreiecke (Budget %d)' % (self.name, n_tri, BUDGET[self.name]))
        old = bpy.data.objects.get(self.name)
        if old is not None:
            om = old.data
            bpy.data.objects.remove(old, do_unlink=True)
            if om is not None and om.users == 0:

                bpy.data.meshes.remove(om)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        for m in materials():
            me.materials.append(m)
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        ob['dreiecke'] = n_tri
        return ob


def materials():
    out = []
    for name in MATS:
        m = bpy.data.materials.get(name)

        if m is None:
            m = bpy.data.materials.new(name)
            col, rough, metal, emit = MAT_LOOK[name]
            m.diffuse_color = (col[0], col[1], col[2], 1.0)
            m.roughness = rough
            m.metallic = metal
            try:
                if m.node_tree is None:
                    m.use_nodes = True
                bsdf = None
                for nd in m.node_tree.nodes:
                    if nd.type == 'BSDF_PRINCIPLED':
                        bsdf = nd
                if bsdf is not None:
                    ins = bsdf.inputs
                    ins['Base Color'].default_value = (col[0], col[1], col[2], 1.0)

                    ins['Roughness'].default_value = rough
                    ins['Metallic'].default_value = metal
                    if emit > 0 and 'Emission Color' in ins:
                        ins['Emission Color'].default_value = (col[0], col[1], col[2], 1.0)
                        ins['Emission Strength'].default_value = emit
            except Exception:
                pass
        out.append(m)
    return out


# ----------------------------------------------------------------------------
# Grundformen
# ----------------------------------------------------------------------------
def tube(B, pts, rad, mat, segs=8, up=None, prof=None, ell=1.0, rough=0.0, rfreq=2.0,
         cap0=True, cap1=True, tip0=False, tip1=False, jag0=0.0, jag1=0.0, closed=False,

         thr=80, matfn=None, seed=0.0, roll=0.0, capmat=None):
    """Schlauch entlang eines Pfades. rad: Zahl, Liste oder f(t). prof(winkel, t) -> Faktor."""
    P = [Vector(p) for p in pts]
    N = len(P)

    def R(i):
        if callable(rad):
            return rad(i / (N - 1))
        if isinstance(rad, (list, tuple)):
            return rad[i]
        return rad

    Tn = []
    for i in range(N):
        d = (P[(i + 1) % N] - P[i - 1]) if closed else (P[min(i + 1, N - 1)] - P[max(i - 1, 0)])
        if d.length < 1e-9:

            d = Vector((0, 0, 1))
        Tn.append(d.normalized())
    n = None
    for u in ((Vector(up) if up is not None else Z), X, Y, Z):
        n = u - Tn[0] * u.dot(Tn[0])
        if n.length > 1e-3:
            break
    n.normalize()
    i0 = 1 if tip0 else 0
    i1 = N - 1 if tip1 else N
    verts = []
    for i in range(N):
        t = Tn[i]
        n = n - t * n.dot(t)
        n.normalize()
        b = t.cross(n)

        if i < i0 or i >= i1:
            continue
        r = R(i)
        for j in range(segs):
            a = roll + 2 * pi * j / segs
            m = prof(a, i / (N - 1)) if prof else 1.0
            off = (n * cos(a) + b * (sin(a) * ell)) * (r * m)
            if rough:
                off *= 1.0 + rough * nz(P[i] + off, rfreq, seed)
            p = P[i] + off
            if not closed:
                if i == i0 and jag0:
                    h = hsh(j, seed + 1.0)
                    p = P[i] + off * (0.35 + 0.65 * h) - t * (jag0 * hsh(j, seed + 2.0))
                if i == i1 - 1 and jag1:
                    h = hsh(j, seed + 3.0)

                    p = P[i] + off * (0.35 + 0.65 * h) + t * (jag1 * hsh(j, seed + 4.0))
            verts.append(p)
    nr = i1 - i0
    faces, mats = [], []

    def vi(k, j):
        return k * segs + j % segs

    for k in range(nr - 1 + (1 if closed else 0)):
        k2 = (k + 1) % nr
        for j in range(segs):
            faces.append((vi(k, j), vi(k, j + 1), vi(k2, j + 1), vi(k2, j)))
            mats.append(matfn(k + i0, j) if matfn else mat)
    cm = mat if capmat is None else capmat
    if not closed:
        if tip0:

            ap = len(verts)
            verts.append(P[0])
            for j in range(segs):
                faces.append((ap, vi(0, j + 1), vi(0, j)))
                mats.append(matfn(0, j) if matfn else mat)
        elif cap0:
            faces.append(tuple(vi(0, j) for j in reversed(range(segs))))
            mats.append(cm)
        if tip1:
            ap = len(verts)
            verts.append(P[-1])
            for j in range(segs):
                faces.append((vi(nr - 1, j), vi(nr - 1, j + 1), ap))
                mats.append(matfn(N - 1, j) if matfn else mat)
        elif cap1:
            faces.append(tuple(vi(nr - 1, j) for j in range(segs)))

            mats.append(cm)
    B.add(verts, faces, mats, thr=thr)


def lathe(B, prof, mat, segs=16, thr=60, rfn=None, vfn=None, closed=False, arc=None, matfn=None):
    """Drehkoerper um Z. Profil (r, z) gegen den Uhrzeigersinn (aussen hoch, innen runter)."""
    K = len(prof)
    full = arc is None
    a0, a1 = (0.0, 2 * pi) if full else arc
    na = segs if full else segs + 1
    verts, idx = [], []
    for k, (r, z) in enumerate(prof):
        if r < 1e-7:
            p = V(0, 0, z)
            verts.append(vfn(p, k) if vfn else p)
            idx.append([len(verts) - 1] * na)

        else:
            row = []
            for j in range(na):
                a = a0 + (a1 - a0) * j / segs
                rr = r * (rfn(a, k) if rfn else 1.0)
                p = V(rr * cos(a), rr * sin(a), z)
                verts.append(vfn(p, k) if vfn else p)
                row.append(len(verts) - 1)
            idx.append(row)
    faces, mats = [], []
    for k in range(K - 1 + (1 if closed else 0)):
        k2 = (k + 1) % K
        for j in range(segs):
            j2 = (j + 1) % na if full else j + 1
            faces.append((idx[k][j], idx[k][j2], idx[k2][j2], idx[k2][j]))
            mats.append(matfn(k, j) if matfn else mat)

    if not full and closed:
        faces.append(tuple(idx[k][0] for k in range(K)))
        mats.append(mat)
        faces.append(tuple(idx[k][segs] for k in reversed(range(K))))
        mats.append(mat)
    B.add(verts, faces, mats, thr=thr)


def blob(B, fn, mat, segs=12, rings=8, thr=80, matfn=None):
    """Kugelnetz, fn(richtung) -> Position."""
    verts = [fn(V(0, 0, -1))]
    dirs = [V(0, 0, -1)]
    for k in range(1, rings):
        th = pi * k / rings
        for j in range(segs):
            a = 2 * pi * j / segs

            d = V(sin(th) * cos(a), sin(th) * sin(a), -cos(th))
            dirs.append(d)
            verts.append(fn(d))
    verts.append(fn(V(0, 0, 1)))
    dirs.append(V(0, 0, 1))
    top = len(verts) - 1

    def vi(k, j):
        return 1 + (k - 1) * segs + j % segs

    faces = []
    for j in range(segs):
        faces.append((0, vi(1, j + 1), vi(1, j)))
    for k in range(1, rings - 1):
        for j in range(segs):
            faces.append((vi(k, j), vi(k, j + 1), vi(k + 1, j + 1), vi(k + 1, j)))

    for j in range(segs):
        faces.append((vi(rings - 1, j), vi(rings - 1, j + 1), top))
    if matfn:
        mats = []
        for f in faces:
            d = Vector((0, 0, 0))
            for i in f:
                d += dirs[i]
            mats.append(matfn(d.normalized()))
    else:
        mats = mat
    B.add(verts, faces, mats, thr=thr)


def sheet(B, grid, th, mat, thr=50, matfn=None):
    """Verdickte Flaeche aus einem Punktraster (rows x cols)."""

    rows, cols = len(grid), len(grid[0])
    G = [[Vector(p) for p in row] for row in grid]
    top, bot = [], []
    last = Z.copy()
    for i in range(rows):
        for j in range(cols):
            du = G[i][min(j + 1, cols - 1)] - G[i][max(j - 1, 0)]
            dv = G[min(i + 1, rows - 1)][j] - G[max(i - 1, 0)][j]
            n = du.cross(dv)
            if n.length < 1e-10:
                n = last.copy()
            n.normalize()
            last = n
            top.append(G[i][j] + n * (th / 2))
            bot.append(G[i][j] - n * (th / 2))
    nt = rows * cols

    verts = top + bot
    faces, mats = [], []

    def a(i, j):
        return i * cols + j

    for i in range(rows - 1):
        for j in range(cols - 1):
            m = matfn(i, j) if matfn else mat
            faces.append((a(i, j), a(i, j + 1), a(i + 1, j + 1), a(i + 1, j)))
            mats.append(m)
            faces.append((nt + a(i + 1, j), nt + a(i + 1, j + 1), nt + a(i, j + 1), nt + a(i, j)))
            mats.append(m)
    per = [a(0, j) for j in range(cols)] + [a(i, cols - 1) for i in range(1, rows)] \
        + [a(rows - 1, j) for j in range(cols - 2, -1, -1)] + [a(i, 0) for i in range(rows - 2, 0, -1)]
    for k in range(len(per)):

        p, q = per[k], per[(k + 1) % len(per)]
        faces.append((q, p, nt + p, nt + q))
        mats.append(mat)
    B.add(verts, faces, mats, thr=thr)


def bbox(B, sx, sy, sz, bev, mat, thr=30):
    """Gefaster Quader um den Ursprung."""
    h = (sx / 2, sy / 2, sz / 2)
    verts, idx = [], {}
    for cx in (-1, 1):
        for cy in (-1, 1):
            for cz in (-1, 1):
                c = (cx, cy, cz)
                for a in range(3):
                    idx[(c, a)] = len(verts)

                    verts.append([c[i] * (h[i] - (0 if i == a else bev)) for i in range(3)])
    faces = []
    for a in range(3):
        o = [i for i in range(3) if i != a]
        for s in (-1, 1):
            f = []
            for (u, v) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                c = [0, 0, 0]
                c[a], c[o[0]], c[o[1]] = s, u, v
                f.append(idx[(tuple(c), a)])
            faces.append(f)
    for a in range(3):
        for a2 in range(a + 1, 3):
            k = 3 - a - a2
            for s in (-1, 1):
                for s2 in (-1, 1):

                    c0 = [0, 0, 0]
                    c0[a], c0[a2], c0[k] = s, s2, -1
                    c1 = list(c0)
                    c1[k] = 1
                    faces.append([idx[(tuple(c0), a)], idx[(tuple(c1), a)],
                                  idx[(tuple(c1), a2)], idx[(tuple(c0), a2)]])
    for cx in (-1, 1):
        for cy in (-1, 1):
            for cz in (-1, 1):
                c = (cx, cy, cz)
                faces.append([idx[(c, 0)], idx[(c, 1)], idx[(c, 2)]])
    B.add(verts, faces, mat, thr=thr, away=(0, 0, 0))


def prism(B, poly, off, mat, thr=30):
    """Konvexes Polygon, entlang 'off' ausgezogen."""

    P = [Vector(p) for p in poly]
    n = len(P)
    o = Vector(off)
    verts = P + [p + o for p in P]
    faces = [list(range(n)), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, n + j, n + i])
    c = Vector((0, 0, 0))
    for v in verts:
        c += v
    B.add(verts, faces, mat, thr=thr, away=c / len(verts))


_ICO = {}



def _ico(sub):
    if sub not in _ICO:
        tb = bmesh.new()
        bmesh.ops.create_icosphere(tb, subdivisions=sub, radius=1.0)
        tb.verts.index_update()
        _ICO[sub] = ([v.co.copy() for v in tb.verts], [[v.index for v in f.verts] for f in tb.faces])
        tb.free()
    return _ICO[sub]


def rock(B, c, r, mat=FE, sub=2, amp=0.12, seed=0.0, sq=(1.0, 1.0, 0.8), rot=0.0, thr=80, floor=None):
    """Runder Flusskiesel / Klumpen."""
    vs, fs = _ico(sub)
    cr_, sr_ = cos(rot), sin(rot)
    c = Vector(c)

    out = []
    for v in vs:
        k = 1.0 + amp * nz(v, 1.3, seed) + amp * 0.4 * nz(v, 3.1, seed + 5)
        p = V(v.x * r * sq[0] * k, v.y * r * sq[1] * k, v.z * r * sq[2] * k)
        p = V(p.x * cr_ - p.y * sr_, p.x * sr_ + p.y * cr_, p.z) + c
        if floor is not None and p.z < floor:
            p.z = floor + (p.z - floor) * 0.15
        out.append(p)
    B.add(out, fs, mat, thr=thr, away=c)


def coil(B, c, axis, rx, ry, turns, pitch, r, mat=SE, segs=4, steps=12, xdir=None, phase=0.0):
    """Seilwicklung (Schraubenlinie) um eine Achse."""
    a = Vector(axis).normalized()
    x = None
    for u in ((Vector(xdir) if xdir is not None else X), X, Y, Z):

        x = u - a * u.dot(a)
        if x.length > 1e-3:
            break
    x.normalize()
    y = a.cross(x)
    c = Vector(c)
    n = int(turns * steps)
    pts = []
    for i in range(n + 1):
        ang = phase + 2 * pi * i / steps
        pts.append(c + a * (pitch * (i / steps - turns / 2)) + x * (rx * cos(ang)) + y * (ry * sin(ang)))
    tube(B, pts, r, mat, segs=segs, up=a, thr=80)


def loop(B, c, u, v, ru, rv, r, mat=SE, segs=4, steps=10):
    """Geschlossene Seilschlinge (Ellipse in der Ebene u, v)."""

    c, u, v = Vector(c), Vector(u).normalized(), Vector(v).normalized()
    pts = [c + u * (ru * cos(2 * pi * i / steps)) + v * (rv * sin(2 * pi * i / steps)) for i in range(steps)]
    tube(B, pts, r, mat, segs=segs, up=u.cross(v), closed=True, thr=80)


def xlash(B, c, ru, rv, r, ang=40.0, n=1, gap=0.05, steps=10, segs=4):
    """Kreuzbund: Schlingen in zwei gekippten Ebenen, die die Y-Achse enthalten."""
    for s in (-1, 1):
        d = V(cos(radians(ang)), 0, s * sin(radians(ang)))
        perp = V(-s * sin(radians(ang)), 0, cos(radians(ang)))
        for k in range(n):
            o = perp * ((k - (n - 1) / 2) * gap)
            loop(B, Vector(c) + o, d, Y, ru, rv, r, steps=steps, segs=segs)


def log(B, p0, p1, r, mat=EI, segs=8, seed=0.0, jag=0.0, rough=0.07, bend=0.0, rings=4, taper=0.9, capmat=None):

    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    side = d.cross(Z)
    if side.length < 1e-4:
        side = X.copy()
    side.normalize()
    pts = [p0 + d * (i / (rings - 1)) + side * (bend * sin(pi * i / (rings - 1))) for i in range(rings)]
    tube(B, pts, lambda t: r * lerp(1.0, taper, t), mat, segs=segs, rough=rough, rfreq=3.0, seed=seed,
         jag0=jag, jag1=jag, capmat=capmat)


def bone(B, p0, p1, r, segs=5, mat=KN):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    ts = (0.0, 0.09, 0.22, 0.78, 0.91, 1.0)
    rs = (0.85, 1.4, 0.62, 0.62, 1.4, 0.85)

    tube(B, [p0 + d * t for t in ts], [r * k for k in rs], mat, segs=segs, ell=0.8)


def tusk(B, pts, r, mat=KN, segs=6, sub=3, paint=0.0):
    """Gebogener Stosszahn, laeuft spitz aus. paint: Anteil roter Spitze."""
    P = cr(pts, sub)
    n = len(P)

    def mf(i, j):
        return BA if (paint > 0 and i >= (n - 1) * (1 - paint)) else mat

    tube(B, P, lambda t: r * (1.0 - 0.78 * t ** 1.4), mat, segs=segs, tip1=True, matfn=mf)


def rib(B, base, inward, Rr, amax, r0, reach=0.6, lean=None, n=9, jag=False, mat=KN):
    """Grosse gebogene Rippe, steht im Boden und woelbt sich nach innen."""

    base, inward = Vector(base), Vector(inward).normalized()
    ln = Vector(lean) if lean is not None else Vector((0, 0, 0))
    pts = []
    for i in range(n):
        th = radians(amax) * i / (n - 1)
        pts.append(base + inward * (Rr * (1 - cos(th)) * reach) + Z * (Rr * sin(th)) + ln * (i / (n - 1)) ** 2)
    if jag:
        tube(B, pts, lambda t: r0 * (1 - 0.3 * t), mat, segs=6, ell=0.6, up=inward, jag1=0.18, seed=Rr)
    else:
        tube(B, pts, lambda t: r0 * (1 - 0.72 * t), mat, segs=6, ell=0.6, up=inward, tip1=True)


def skull(B, s=1.0, jaw=True, tusks=1.0, horns=0.0, res=1, paint=True, seed=0.0):
    """Ork-/Bestienschaedel, blickt nach -Y, Schaedelmitte im Ursprung (ca. 0.22 x 0.3 x 0.2 bei s=1)."""
    B.push(Matrix.Scale(s, 4))
    sg, rg = (12, 8) if res == 1 else (18, 12)


    def fn(d):
        p = V(d.x * 0.105, d.y * (0.15 if d.y > 0 else 0.125), d.z * 0.105)
        if p.z < -0.06:
            p.z = -0.06 + (p.z + 0.06) * 0.3
        br = max(0.0, 1 - ((d.z - 0.2) / 0.3) ** 2) * max(0.0, -d.y) ** 2
        p.y -= 0.022 * br
        for sx in (-1, 1):
            dd = (p - V(sx * 0.05, -0.118, -0.008)).length
            if dd < 0.05:
                p.y += 0.045 * (1 - (dd / 0.05) ** 2)
        if d.y < 0 and d.z < 0:
            p.x *= 1 - 0.3 * (-d.z)
        return p

    def mf(d):

        return BA if (paint and abs(d.x) < 0.27 and d.y < 0.35 and d.z > 0.15) else KN

    blob(B, fn, KN, segs=sg, rings=rg, matfn=mf)

    def sn(d):
        w = 0.062 * (1 - 0.35 * max(0.0, -d.y))
        p = V(d.x * w, d.y * 0.085 - 0.125, d.z * 0.046 - 0.062)
        if d.y < -0.6 and d.z > 0.1:
            p.y += 0.02
        return p

    blob(B, sn, KN, segs=8 if res == 1 else 12, rings=5 if res == 1 else 7)
    for sx in (-1, 1):  # Fangzaehne am Oberkiefer
        tube(B, [V(sx * 0.034, -0.178, -0.085), V(sx * 0.037, -0.188, -0.125), V(sx * 0.035, -0.18, -0.165)],
             [0.015, 0.011, 0.0], KN, segs=4 if res == 1 else 6, tip1=True)
    if jaw:

        jp = cr([V(-0.088, 0.03, -0.075), V(-0.078, -0.06, -0.13), V(-0.046, -0.158, -0.146), V(0, -0.19, -0.148),
                 V(0.046, -0.158, -0.146), V(0.078, -0.06, -0.13), V(0.088, 0.03, -0.075)], 2)
        tube(B, jp, 0.018, KN, segs=4 if res == 1 else 6, ell=0.7)
        if tusks > 0:
            for sx in (-1, 1):
                k = tusks
                tusk(B, [V(sx * 0.05, -0.15, -0.145), V(sx * 0.078, -0.19, -0.145 + 0.06 * k),
                         V(sx * 0.094, -0.2, -0.145 + 0.125 * k), V(sx * 0.086, -0.18, -0.145 + 0.19 * k)],
                     0.021, segs=5 if res == 1 else 7, sub=2)
    if horns > 0:
        h = horns
        for sx in (-1, 1):
            tusk(B, [V(sx * 0.085, 0.03, 0.04), V(sx * (0.085 + 0.12 * h), 0.02, 0.07),
                     V(sx * (0.085 + 0.22 * h), -0.06 * h, 0.07 + 0.09 * h),
                     V(sx * (0.085 + 0.25 * h), -0.18 * h, 0.07 + 0.2 * h),
                     V(sx * (0.085 + 0.2 * h), -0.28 * h, 0.07 + 0.3 * h)],

                 0.04, segs=6 if res == 1 else 8, sub=2 if res == 1 else 3, paint=0.3 if paint else 0.0)
    B.pop()


def banner(B, c, width, length, R, br=0.2, slope=0.0, yaw=0.0, th=0.035, cols=7, rows=12, emblem=False):
    """Zerrissenes, dickes Tuch; haengt ueber einen Balken (Mitte c, Radius br) nach -Y herab."""
    B.push(T(*c) @ RZ(yaw))
    ph = R.u(0, 6.28)
    L = []
    for j in range(cols):
        L.append(length * R.u(0.72, 1.0))
    L[int(R.u(1, cols - 1.01))] *= 0.62
    wrap = [(0.75 * br, 0.55 * br), (0.0, 1.03 * br), (-0.8 * br, 0.68 * br), (-1.06 * br, 0.0)]
    grid = []
    for i in range(rows):
        row = []

        for j in range(cols):
            u = j / (cols - 1) - 0.5
            if i < len(wrap):
                x = u * width
                y, z = wrap[i]
            else:
                s = (i - len(wrap) + 1) / (rows - len(wrap))
                x = u * width * (1 - 0.1 * s) + 0.03 * sin(i * 2.1 + j) * s
                y = -1.06 * br - 0.02 - 0.07 * s * sin(x * 5.0 + s * 3.5 + ph) - 0.05 * s * s
                z = -s * L[j]
            row.append(V(x, y, z + slope * x))
        grid.append(row)
    sheet(B, grid, th, BA)
    if emblem:  # zwei aufgenaehte Reisszaehne
        for sx in (-1, 1):
            y0 = -1.06 * br - 0.075

            tusk(B, [V(sx * 0.2 * width, y0, -0.2 * length), V(sx * 0.24 * width, y0 - 0.015, -0.36 * length),
                     V(sx * 0.17 * width, y0 - 0.015, -0.5 * length), V(sx * 0.07 * width, y0, -0.56 * length)],
                 0.055 * width, segs=5, sub=2)
    B.pop()


def arrow(B, tip, d, length=0.72):
    """Orkpfeil: dunkler Schaft, Knochenspitze bei 'tip', rote Befiederung."""
    tip, d = Vector(tip), Vector(d).normalized()
    end = tip - d * length
    tube(B, [tip - d * 0.07, end], 0.008, EI, segs=4)
    tube(B, [tip - d * 0.1, tip - d * 0.06, tip], [0.009, 0.02, 0.0], KN, segs=4, tip1=True)
    s = d.cross(Z)
    if s.length < 1e-3:
        s = X.copy()
    s.normalize()

    w = d.cross(s)
    for k in range(3):
        a = 2 * pi * k / 3
        o = s * cos(a) + w * sin(a)
        q = o.cross(d)
        poly = [end + d * 0.03, end + d * 0.16, end + d * 0.14 + o * 0.028, end + d * 0.01 + o * 0.036]
        prism(B, [p - q * 0.003 for p in poly], q * 0.006, BA)


def at_z(path, z):
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        if (a.z - z) * (b.z - z) <= 0 and abs(b.z - a.z) > 1e-9:
            return a.lerp(b, (z - a.z) / (b.z - a.z))
    return path[-1].copy()



# ----------------------------------------------------------------------------
# 1  Knochenthron
# ----------------------------------------------------------------------------
def build_knochenthron():
    B = Builder('Knochenthron')
    R = Rng(7)
    MA, MB, MYC = 4.42, 1.93, -0.05

    def mh(x, y):
        q = (x / MA) ** 2 + ((y - MYC) / MB) ** 2
        if q >= 1:
            return 0.0
        e = min(1.0, (1 - q) * 2.6)
        h = 0.42 * (1 - q) ** 0.8 + 0.34 * exp(-((x + 2.7) ** 2 + (y + 0.3) ** 2) / 1.3) \
            + 0.3 * exp(-((x - 2.9) ** 2 + (y - 0.1) ** 2) / 1.1) + 0.1 * noise.noise(V(x * 0.9, y * 0.9, 3.3))

        return max(0.0, h * e + 0.05 * e)

    def mv(p, k):
        if k == 0:
            return V(0, MYC, -0.03)
        x, y = p.x * MA, p.y * MB + MYC
        if k == 1:
            g = 1 - 0.09 * (0.5 + 0.5 * noise.noise(V(x * 0.8, y * 0.8, 7.7)))
            return V(x * g, MYC + (y - MYC) * g, 0.0)
        return V(x, y, mh(x, y))

    # Kiesbank als Sockel, darauf Haufen abgenagter Knochen
    prof = [(0, 0), (1.0, 0), (0.93, 1), (0.84, 1), (0.72, 1), (0.6, 1), (0.46, 1), (0.31, 1), (0.16, 1), (0, 1)]
    lathe(B, prof, FE, segs=32, vfn=mv, thr=80)
    for (x, y, r, sd) in ((-2.7, -0.45, 1.0, 31), (2.85, -0.3, 0.95, 32), (-1.15, -1.25, 0.55, 33), (1.2, -1.3, 0.5, 34),
                          (0.2, 1.15, 0.9, 35), (-3.55, 0.5, 0.6, 36), (3.6, 0.35, 0.55, 37)):

        rock(B, V(x, y, mh(x, y) - r * 0.02), r * 0.5, KN, sub=2, seed=sd, sq=(1.25, 0.85, 0.3), amp=0.25, rot=sd)

    # --- drei gespaltene Eichenstaemme: Dreizack aus Reisszaehnen ---
    def dprof(a, t):
        c = cos(a)
        return min(1.0, 0.5 / c) if c > 0.5 else 1.0

    trunks = [
        ([V(-1.25, 0.42, -0.1), V(-0.78, 0.32, 1.3), V(-0.52, 0.22, 2.5), V(-1.0, 0.1, 3.5), V(-1.95, -0.02, 4.5),
          V(-2.8, -0.12, 5.05), V(-3.12, -0.2, 5.95)], 0.42, 1.0),
        ([V(0.05, 0.78, -0.1), V(0.0, 0.55, 1.5), V(-0.03, 0.32, 2.8), V(0.0, 0.15, 4.2), V(0.08, -0.15, 5.4),
          V(0.16, -0.62, 6.5)], 0.5, 2.0),
        ([V(1.18, 0.46, -0.1), V(0.72, 0.35, 1.3), V(0.5, 0.25, 2.5), V(0.92, 0.12, 3.4), V(1.8, 0.0, 4.15),
          V(2.55, -0.1, 4.55), V(2.86, -0.18, 5.3)], 0.4, 3.0),
    ]
    paths = []

    for pts, r0, sd in trunks:
        P = cr(pts, 4)
        n = len(P)
        paths.append((P, r0))

        def rad(t, r0=r0):
            return r0 * ramp([(0, 1.0), (0.4, 0.84), (0.75, 0.55), (0.93, 0.26), (1, 0.0)], t)

        def mf(i, j, n=n):
            if i >= n - 6:
                return BA  # rote Fangspitze
            front = j in (0, 1, 11)
            if front and i > n * 0.42 and i < n - 7 and (i % 3 == 0):
                return BA  # Krallenstriche auf der Spaltflaeche
            return EI


        tube(B, P, rad, EI, segs=12, up=-Y, prof=dprof, rough=0.07, rfreq=1.3, seed=sd, tip1=True, matfn=mf)
        # Aststummel
        for q in (0.2, 0.5, 0.66):
            i = int(n * q)
            t = (P[i + 1] - P[i - 1]).normalized()
            side = t.cross(-Y).normalized() * (1 if hsh(i, sd) > 0.5 else -1) + Y * 0.6
            side.normalize()
            b0 = P[i] + side * (rad(q) * 0.6)
            log(B, b0, b0 + side * R.u(0.3, 0.55) + t * 0.15, rad(q) * 0.3, segs=6, seed=sd + q, jag=0.08, rings=3)

    # Hauptbund aus Seil
    coil(B, V(-0.03, 0.4, 2.5), Z, 1.0, 0.52, 7, 0.115, 0.05, segs=5, steps=16)
    coil(B, V(-0.03, 0.47, 1.15), Z, 1.26, 0.56, 3, 0.12, 0.05, segs=5, steps=16, phase=1.0)
    tube(B, cr([V(0.75, 0.06, 2.2), V(0.95, -0.08, 1.95), V(0.9, -0.12, 1.5), V(0.97, -0.1, 1.25)], 2), 0.045, SE,
         segs=5)
    rock(B, V(0.97, -0.1, 1.2), 0.09, SE, sub=1, amp=0.1, seed=3)


    # hintere Stuetzstaemme
    log(B, V(-1.75, 1.68, -0.1), V(-0.3, 0.62, 3.05), 0.17, seed=4, jag=0.12, rings=5, bend=0.06)
    log(B, V(1.6, 1.62, -0.1), V(0.33, 0.6, 2.85), 0.16, seed=5, jag=0.12, rings=5, bend=-0.05)

    # --- Querbalken ---
    BY = -0.22

    def beam(x):
        u = (x + 3.62) / 6.97
        return V(x, BY, 3.06 + 0.5 * u - 0.09 * sin(pi * u))

    bp = [beam(-3.62 + 6.97 * i / 9) for i in range(10)]
    tube(B, bp, lambda t: 0.17 - 0.03 * t, EI, segs=8, rough=0.08, rfreq=1.5, seed=9, jag0=0.2, jag1=0.2)
    for P, r0 in paths:
        bz = 3.3

        for _ in range(3):
            tp = at_z(P, bz)
            bz = beam(tp.x).z
        tp = at_z(P, bz)
        back = tp.y + r0 * 0.75
        front = BY - 0.17
        xlash(B, V(tp.x, (back + front) / 2, bz), 0.42, (back - front) / 2 + 0.03, 0.035, ang=45, n=2, gap=0.09,
              steps=12)
    # Stosszaehne an den Balkenenden
    for sx, e in ((-1, bp[0]), (1, bp[-1])):
        tusk(B, [e + V(-sx * 0.35, -0.02, -0.05), e + V(sx * 0.1, -0.06, 0.25), e + V(sx * 0.42, -0.1, 0.75),
                 e + V(sx * 0.45, -0.12, 1.3)], 0.12, segs=7, paint=0.25)
        tusk(B, [e + V(-sx * 0.5, 0.0, -0.06), e + V(sx * 0.15, 0.04, -0.3), e + V(sx * 0.55, 0.02, -0.4),
                 e + V(sx * 0.85, -0.05, -0.2)], 0.09, segs=6)
        loop(B, e + V(-sx * 0.25, 0, 0), Y, Z, 0.24, 0.26, 0.03, steps=10)
        loop(B, e + V(-sx * 0.38, 0, 0), Y, Z, 0.24, 0.26, 0.03, steps=10)


    # Dornen aus Hauern an den aeusseren Zinken
    for (P, r0), sx, qs in ((paths[0], -1, (0.5, 0.63, 0.77)), (paths[2], 1, (0.52, 0.7))):
        n = len(P)
        for q in qs:
            i = int(n * q)
            t = (P[i + 1] - P[i - 1]).normalized()
            d = (t.cross(Y)).normalized()
            if d.x * sx < 0:
                d = -d
            rr = r0 * ramp([(0, 1.0), (0.4, 0.84), (0.75, 0.55), (0.93, 0.26), (1, 0.0)], q)
            p = P[i]
            tusk(B, [p, p + d * (rr + 0.25) + t * 0.05, p + d * (rr + 0.55) + t * 0.25,
                     p + d * (rr + 0.7) + t * 0.6], 0.1, segs=6, sub=2)
            u = t.cross(Y).normalized()
            loop(B, p + t * 0.05, u, Y, rr + 0.03, rr + 0.03, 0.03, steps=10)


    # --- Banner ---
    for x, w, L, emb in ((-2.62, 1.0, 2.1, True), (-1.5, 0.7, 1.35, False), (1.62, 0.95, 2.35, True),
                         (2.66, 0.7, 1.5, False)):
        c = beam(x)
        banner(B, c, w, L, R, br=0.2, slope=(beam(x + 0.1).z - c.z) / 0.1, emblem=emb)

    # --- haengende Schaedel und Knochenbuendel ---
    for x, L, s, yaw in ((-3.3, 0.5, 1.8, 20), (-2.03, 0.9, 2.0, -15), (-0.95, 0.45, 1.6, 10), (0.98, 0.6, 1.9, -8),
                         (2.15, 1.0, 1.7, 25), (3.12, 0.45, 2.0, -25)):
        c = beam(x)
        top = c + V(0, -0.02, -0.17)
        loop(B, c, Y, Z, 0.2, 0.2, 0.018, steps=8)
        tube(B, [top, top + V(0.01, -0.01, -L * 0.5), top + V(0, 0, -L)], 0.016, SE, segs=4)
        B.push(T(top.x, top.y - 0.02, top.z - L - 0.1 * s) @ RZ(yaw) @ RX(R.u(-5, 18)))
        skull(B, s=s, jaw=(x != -0.95), tusks=R.u(0.9, 1.5), seed=x)

        B.pop()
    for x, L in ((-0.42, 0.9), (0.5, 1.15)):
        c = beam(x)
        top = c + V(0, -0.05, -0.17)
        tube(B, [top, top + V(0, 0, -L)], 0.014, SE, segs=4)
        for k in range(3):
            a = 2.1 * k + x
            o = V(0.05 * cos(a), 0.05 * sin(a), 0)
            bone(B, top + o + V(0, 0, -L + 0.08), top + o * 2.2 + V(0, 0, -L - R.u(0.35, 0.55)), 0.03, segs=4)

    # --- Riesenschaedel einer Flussbestie ---
    B.push(T(0.0, -0.4, 4.22) @ RX(-12))
    skull(B, s=4.2, jaw=True, tusks=1.5, horns=1.0, res=2)
    B.pop()
    coil(B, V(0, 0.16, 3.7), Z, 0.47, 0.47, 2, 0.1, 0.04, segs=4, steps=12)


    # --- Thronsitz ---
    sz = mh(0, -0.9)
    rock(B, V(-0.55, -0.9, sz + 0.2), 0.42, sub=2, seed=11, sq=(1, 1, 0.85))
    rock(B, V(0.55, -0.85, sz + 0.2), 0.45, sub=2, seed=12, sq=(1, 1, 0.8))
    rock(B, V(0, -0.9, sz + 0.62), 1.0, sub=3, seed=13, sq=(0.95, 0.62, 0.17), amp=0.08)
    seat = sz + 0.78
    banner(B, V(0.05, -1.4, seat - 0.11), 0.95, 0.72, R, br=0.11, cols=6, rows=9)
    for i, xk in enumerate((-0.66, -0.34, 0.0, 0.34, 0.66)):  # Rueckenlehne aus Rippen
        hgt = 2.95 - abs(xk) * 0.9 + 0.12 * hsh(i, 2)
        P = cr([V(xk, -0.38, seat - 0.25), V(xk * 1.3, -0.22, seat + 0.6), V(xk * 1.65, -0.16, hgt - 0.5),
                V(xk * 1.75, -0.5, hgt)], 3)
        tube(B, P, lambda t: 0.085 * (1 - 0.7 * t), KN, segs=6, ell=0.6, up=-Y, tip1=True)
    coil(B, V(0, -0.27, seat + 0.55), Z, 0.98, 0.14, 2, 0.07, 0.028, segs=4, steps=14)
    for sx in (-1, 1):  # Armlehnen
        tusk(B, [V(sx * 0.95, -0.25, seat - 0.2), V(sx * 1.02, -0.85, seat + 0.2), V(sx * 0.95, -1.4, seat + 0.33),
                 V(sx * 0.78, -1.82, seat + 0.62)], 0.13, segs=8, paint=0.2)

    rock(B, V(0.1, -1.72, 0.12), 0.42, sub=2, seed=14, sq=(1.25, 0.6, 0.4))  # Trittstein

    # --- Rippenboegen links und rechts ---
    for (y, Rr, lean) in ((1.2, 2.65, 0.0), (0.5, 2.35, -0.15), (-1.0, 1.95, 0.1), (-1.52, 1.4, 0.3)):
        rib(B, V(-4.22, y * 0.9, 0.0), V(1, 0.08 * y, 0), Rr, 102, 0.1 + Rr * 0.012, lean=V(0, -lean, 0))
    for (y, Rr, lean, jg) in ((1.05, 2.4, 0.1, False), (0.25, 2.8, -0.2, False), (-0.95, 1.2, 0.0, True),
                              (-1.5, 1.7, 0.25, False)):
        rib(B, V(4.2, y * 0.9, 0.0), V(-1, 0.06 * y, 0), Rr, 60 if jg else 100, 0.1 + Rr * 0.012,
            lean=V(0, -lean, 0), jag=jg)
    B.push(T(-3.02, 0.52, 2.42) @ RZ(-35) @ RX(15))  # aufgespiesster Schaedel
    skull(B, s=1.5, jaw=False)
    B.pop()

    # --- Flusskiesel ---
    for (x, y, r, sub, sd) in ((-3.45, -1.25, 0.52, 3, 1), (-2.2, -1.62, 0.36, 2, 2), (3.55, -0.95, 0.56, 3, 3),
                               (2.75, -1.5, 0.38, 2, 4), (4.0, 0.55, 0.36, 2, 5), (-4.0, 0.2, 0.4, 2, 6),

                               (-2.6, 1.3, 0.58, 3, 7), (2.7, 1.2, 0.64, 3, 8), (0.55, 1.5, 0.4, 2, 9),
                               (-0.75, 1.58, 0.3, 2, 10), (-1.15, -1.75, 0.26, 2, 15), (3.6, 0.9, 0.3, 2, 16),
                               (1.35, -1.78, 0.24, 2, 17), (-3.75, 1.0, 0.3, 2, 18)):
        rock(B, V(x, y, mh(x, y) * 0.6 + r * 0.42), r, sub=sub, seed=sd, sq=(1.0, R.u(0.8, 1.0), 0.72),
             rot=R.u(0, 3), amp=0.09)

    # --- Feuergruben ---
    for (x, y) in ((-1.72, -1.3), (1.9, -1.22)):
        z0 = mh(x, y)
        for k in range(7):
            a = 2 * pi * k / 7 + x
            rock(B, V(x + 0.36 * cos(a), y + 0.34 * sin(a), z0 + 0.06), R.u(0.11, 0.15), sub=1, seed=k + x,
                 sq=(1, 1, 0.8), amp=0.1)
        rock(B, V(x, y, z0 + 0.06), 0.27, GL, sub=2, seed=20 + x, sq=(1, 1, 0.42), amp=0.22)
        for k in range(3):
            a = 2.1 * k + 0.5 * x

            log(B, V(x + 0.3 * cos(a), y + 0.3 * sin(a), z0 + 0.1), V(x - 0.1 * cos(a), y - 0.1 * sin(a), z0 + 0.3),
                0.045, segs=6, seed=k, rings=3, capmat=GL)

    # --- lose Knochen, Rippen und Schaedel auf dem Huegel ---
    def free(x, y):
        if abs(x) < 1.25 and -1.9 < y < 0.0:
            return False
        if abs(x) < 1.5 and 0.0 <= y < 1.0:
            return False
        for (fx, fy) in ((-1.72, -1.3), (1.9, -1.22)):
            if (x - fx) ** 2 + (y - fy) ** 2 < 0.25:
                return False
        return True

    placed = 0
    while placed < 84:

        a = R.u(0, 2 * pi)
        q = sqrt(R.r()) * 0.97
        x, y = MA * q * cos(a), MYC + MB * q * sin(a)
        L = R.u(0.35, 0.95)
        yaw = R.u(0, pi)
        pit = R.u(-0.35, 0.35)
        if not free(x, y):
            continue
        r = L * 0.075
        c = V(x, y, mh(x, y) + r * 0.9 + abs(sin(pit)) * L * 0.3)
        d = V(cos(yaw) * cos(pit), sin(yaw) * cos(pit), sin(pit)) * (L / 2)
        bone(B, c - d, c + d, r, segs=5 if L > 0.6 else 4)
        placed += 1
    placed = 0
    while placed < 10:
        a = R.u(0, 2 * pi)

        q = sqrt(R.r()) * 0.72
        x, y = MA * q * cos(a), MYC + MB * q * sin(a)
        yaw = R.u(0, 2 * pi)
        Rr = R.u(0.35, 0.7)
        if not free(x, y):
            continue
        base = V(x, y, mh(x, y) + 0.04)
        dv = V(cos(yaw), sin(yaw), 0)
        pts = [base + dv * (Rr * sin(t)) + Z * (Rr * 0.45 * (1 - cos(t))) + dv.cross(Z) * (Rr * (1 - cos(t)))
               for t in (0, 0.4, 0.8, 1.2, 1.6, 1.95)]
        tube(B, pts, lambda t: Rr * 0.075 * (1 - 0.6 * t), KN, segs=5, ell=0.6, tip1=True)
        placed += 1
    for (x, y, s, yaw, tilt) in ((-2.9, -1.05, 1.4, 25, -15), (-1.9, -0.55, 1.1, -40, 10), (2.45, -0.85, 1.5, -20, -12),
                                 (3.3, -0.2, 1.1, 60, 20), (-3.6, -0.3, 1.2, -70, -8), (0.75, -1.72, 1.0, 10, -20),
                                 (-0.65, -1.82, 0.9, -25, 5), (1.9, 0.6, 1.2, 150, 0), (-2.0, 0.75, 1.3, 200, -10)):
        B.push(T(x, y, mh(x, y) + 0.085 * s) @ RZ(yaw) @ RX(tilt))

        skull(B, s=s, jaw=False, paint=(hsh(x, y) > 0.45))
        B.pop()
    return B.finish(floor=-0.02)


# ----------------------------------------------------------------------------
# 2  Wachfeuer
# ----------------------------------------------------------------------------
def build_wachfeuer():
    B = Builder('Wachfeuer')
    R = Rng(11)
    LEG = (90.0, 210.0, 330.0)

    # Steinfuss mit drei Lappen
    def tre(a, k):
        return 1 + 0.11 * cos(3 * (a - pi / 2)) + 0.012 * sin(a * 7 + k)


    lathe(B, [(0, 0), (0.55, 0), (0.585, 0.03), (0.585, 0.075), (0.555, 0.105), (0.48, 0.115), (0.45, 0.145),
              (0.45, 0.18), (0.42, 0.205), (0, 0.21)], FE, segs=24, rfn=tre, thr=40)

    # drei schilfartig geschwungene Beine (rho, z, Drehwinkel)
    keys = [V(0.415, 0.17, -52), V(0.37, 0.4, -40), V(0.2, 0.72, -17), V(0.128, 0.95, 0), V(0.2, 1.13, 10),
            V(0.375, 1.32, 17), V(0.428, 1.55, 21), V(0.405, 1.8, 27), V(0.31, 2.04, 37), V(0.255, 2.19, 47),
            V(0.285, 2.257, 57), V(0.345, 2.242, 64), V(0.37, 2.18, 68)]
    K = cr(keys, 4)
    n = len(K)

    def lrad(t):
        return ramp([(0, 0.036), (0.3, 0.03), (0.6, 0.026), (0.85, 0.017), (1, 0.006)], t)

    for la in LEG:
        P = []

        for k in K:
            a = radians(la + k.z)
            P.append(V(k.x * cos(a), k.x * sin(a), k.y))
        rd = V(cos(radians(la - 52)), sin(radians(la - 52)), 0)
        tube(B, P, lrad, SH, segs=6, up=rd, ell=1.55)
        # Silberbaender
        for i, w in ((1, 1.45), (7, 1.3), (9, 1.3), (17, 1.35), (30, 1.4), (33, 1.4), (41, 1.5)):
            tube(B, P[i - 1:i + 2], [lrad(j / (n - 1)) * w for j in (i - 1, i, i + 1)], SI, segs=6, up=rd, ell=1.5)
        # silbernes Blatt an der Spitze
        tp, tq = P[-1], P[-1] - P[-3]
        tq.normalize()
        side = tq.cross(Z).normalized()
        grid = []
        for i in range(5):
            s = i / 4
            wdt = 0.03 * sin(pi * s ** 0.8) + 0.002

            c = tp + tq * (0.11 * s) - Z * (0.05 * s * s)
            grid.append([c - side * wdt, c + Z * 0.008, c + side * wdt])
        sheet(B, grid, 0.006, SI)

    # Silberring an der Taille, Knospe darunter, Tragring unter der Schale
    lathe(B, [(0.15, 0.905), (0.172, 0.915), (0.18, 0.95), (0.172, 0.985), (0.15, 0.995), (0.14, 0.95)], SI, segs=18,
          closed=True, thr=50)
    lathe(B, [(0, 0.985), (0.03, 1.02), (0.055, 1.09), (0.04, 1.16), (0.06, 1.21), (0, 1.215)], SI, segs=8, thr=70)
    lathe(B, [(0.335, 1.3), (0.36, 1.287), (0.385, 1.3), (0.36, 1.318)], SI, segs=18, closed=True, thr=70)

    # Feuerschale
    lathe(B, [(0, 1.2), (0.12, 1.205), (0.24, 1.265), (0.32, 1.375), (0.356, 1.5), (0.372, 1.55), (0.35, 1.55),
              (0.334, 1.5), (0.298, 1.39), (0.22, 1.3), (0.11, 1.246), (0, 1.24)], SI, segs=20, thr=50)
    # Blattkranz
    for i in range(9):
        a0 = radians(90 + 40 * i)

        lay = 0.012 if i % 2 else 0.0
        grid = []
        for r_ in range(8):
            v = r_ / 7
            w = 0.37 * sin(pi * v ** 0.72) ** 0.9 + 0.015
            rho0 = 0.135 + 0.245 * v ** 0.8 + 0.07 * max(0.0, v - 0.72) ** 1.6 / 0.28 ** 1.6 * 1.0 + lay
            z = 1.19 + 0.35 * v ** 1.2 - 0.03 * max(0.0, v - 0.8) / 0.2
            row = []
            for c_ in range(5):
                u = c_ / 2 - 1
                rho = rho0 + 0.012 * u * u + (0.008 if u == 0 else 0.0)
                a = a0 + u * w
                row.append(V(rho * cos(a), rho * sin(a), z - 0.012 * u * u * v))
            grid.append(row)
        sheet(B, grid, 0.011, SI, thr=40)


    # Glut und gestapelte Scheite
    rock(B, V(0, 0, 1.36), 0.275, GL, sub=2, seed=2, sq=(1, 1, 0.34), amp=0.2)

    def split(a, t):
        c = cos(a)
        return min(1.0, 0.25 / c) if c > 0.25 else 1.0

    lay = [(1.455, 0, ((0, -0.13), (0, 0.13))), (1.565, 90, ((0, -0.13), (0, 0.12))),
           (1.675, 14, ((0, -0.11), (0, 0.12))), (1.78, 100, ((0, -0.09), (0, 0.1)))]
    k = 0
    for z, ang, offs in lay:
        for ox, oy in offs:
            k += 1
            L = R.u(0.25, 0.29) * (0.92 if z > 1.7 else 1.0)
            B.push(T(0, 0, z) @ RZ(ang + R.u(-7, 7)) @ T(ox, oy, 0))
            tube(B, [V(-L, 0, 0), V(-L * 0.3, 0, 0.004), V(L * 0.3, 0, 0.004), V(L, 0, 0)], R.u(0.052, 0.06), EI,

                 segs=7, up=Z, prof=split if k % 2 else None, rough=0.08, rfreq=5.0, seed=k, roll=k * 0.9,
                 capmat=GL if k in (1, 4) else None)
            B.pop()
    log(B, V(0.1, 0.05, 1.83), V(-0.07, -0.02, 1.97), 0.045, segs=6, seed=3, rings=3)
    for (x, y, z, r) in ((0.19, 0.02, 1.47, 0.05), (-0.16, 0.14, 1.46, 0.045), (0.03, -0.2, 1.46, 0.045)):
        rock(B, V(x, y, z), r, GL, sub=1, seed=x * 9, amp=0.2)
    return B.finish()


# ----------------------------------------------------------------------------
# 3  Karren
# ----------------------------------------------------------------------------
def wheel(B, Rw=0.52, broken=False, seed=0.0):
    """Elbisches Speichenrad um die lokale Z-Achse."""
    prof = [(Rw - 0.075, -0.028), (Rw - 0.014, -0.034), (Rw, -0.02), (Rw, 0.02), (Rw - 0.014, 0.034),
            (Rw - 0.075, 0.028)]


    def mf(k, j):
        return SI if k in (1, 2, 3) else SH

    gap = (radians(20), radians(98))
    if broken:
        lathe(B, prof, SH, segs=20, closed=True, arc=(gap[1], gap[0] + 2 * pi), matfn=mf, thr=50)
    else:
        lathe(B, prof, SH, segs=24, closed=True, matfn=mf, thr=50)
    for k in range(8):
        a = 2 * pi * k / 8 + 0.2
        brk = broken and gap[0] - 0.1 < a < gap[1] + 0.1
        e = (0.45 + 0.3 * hsh(k, seed)) if brk else 1.0
        pts = []
        for i in range(6):
            s = i / 5 * e

            rr = lerp(0.06, Rw - 0.065, s)
            aa = a + 0.2 * sin(pi * s)
            pts.append(V(rr * cos(aa), rr * sin(aa), 0))
        tube(B, pts, lambda t: 0.024 - 0.006 * sin(pi * t), SH, segs=5, up=Z, ell=1.3, jag1=0.07 if brk else 0.0,
             seed=k + seed)
    lathe(B, [(0, -0.085), (0.05, -0.085), (0.08, -0.055), (0.088, 0.0), (0.08, 0.055), (0.05, 0.085),
              (0.035, 0.12), (0, 0.125)], SH, segs=10, matfn=lambda k, j: SI if k >= 5 else SH, thr=50)


def wheel_piece(B, Rw=0.52):
    prof = [(Rw - 0.075, -0.028), (Rw - 0.014, -0.034), (Rw, -0.02), (Rw, 0.02), (Rw - 0.014, 0.034),
            (Rw - 0.075, 0.028)]
    lathe(B, prof, SH, segs=6, closed=True, arc=(radians(24), radians(94)),
          matfn=lambda k, j: SI if k in (1, 2, 3) else SH, thr=50)
    a = radians(60)
    pts = [V(lerp(0.3, Rw - 0.065, i / 3) * cos(a + 0.1 * i / 3), lerp(0.3, Rw - 0.065, i / 3) * sin(a + 0.1 * i / 3),

             0) for i in range(4)]
    tube(B, pts, 0.021, SH, segs=5, up=Z, ell=1.3, jag0=0.07, seed=4)


def sack(B, R, s=1.0):
    sd = R.u(0, 9)

    def fn(d):
        k = 1 + 0.12 * nz(d, 1.6, sd)
        p = V(d.x * 0.2 * k, d.y * 0.29 * k, d.z * 0.15 * k)
        if d.y > 0.55:
            p.x *= 1 - 0.75 * (d.y - 0.55) / 0.45
            p.z *= 1 - 0.75 * (d.y - 0.55) / 0.45
        if p.z < -0.1:
            p.z = -0.1 + (p.z + 0.1) * 0.2
        return p


    B.push(Matrix.Scale(s, 4))
    B.push(RX(-90))  # Pol der Kugel nach +Y -> Sackhals
    blob(B, lambda d: (lambda p: V(p.x, p.z, p.y))(fn(V(d.x, d.z, d.y))), SE, segs=10, rings=8, thr=80)
    B.pop()
    B.pop()


def build_karren():
    B = Builder('Karren')
    R = Rng(23)
    m0 = B.mark()
    B.push(T(0.12, 0, 0) @ RZ(-9) @ RX(98) @ RY(-3) @ T(0, 0, -0.6))
    X0, X1 = -1.5, 0.45

    def hw(u):  # halbe Breite, bootsfoermig

        return 0.3 + 0.13 * sin(pi * u) ** 0.8

    def ztop(u):
        return 0.93 + 0.34 * (1 - u) ** 3 + 0.2 * u ** 3 - 0.05 * sin(pi * u)

    # Seitenwaende
    for sy in (-1, 1):
        grid = []
        for i in range(4):
            v = i / 3
            row = []
            for j in range(12):
                u = j / 11
                row.append(V(lerp(X0, X1, u), sy * hw(u) * (0.86 + 0.2 * v), lerp(0.57, ztop(u), v)))
            grid.append(row)
        sheet(B, grid, 0.03, SH, thr=40)

        # Silberleiste auf der Oberkante mit eingerollten Enden
        top = [V(lerp(X0, X1, j / 11), sy * hw(j / 11) * 1.06, ztop(j / 11) + 0.012) for j in range(12)]
        tail = [top[0] + V(-0.09 * sin(t) * (1 - t / 9), sy * 0.012 * t, 0.1 * (1 - cos(t)) * (1 - t / 9) + 0.03 * t / 5)
                for t in (4.6, 3.8, 3.0, 2.2, 1.5, 0.8)]
        head = [top[-1] + V(0.08 * sin(t) * (1 - t / 9), sy * 0.012 * t, 0.085 * (1 - cos(t)) * (1 - t / 9))
                for t in (0.8, 1.5, 2.2, 3.0, 3.8, 4.5)]
        tube(B, tail + top + head, 0.017, SI, segs=5, up=Y)
    # Boden, Stirn- und Rueckbrett
    grid = []
    for i in range(4):
        v = i / 3 * 2 - 1
        grid.append([V(lerp(X0 - 0.02, X1 + 0.02, j / 7), v * hw(j / 7) * 0.9, 0.585) for j in range(8)])
    sheet(B, grid, 0.035, SH, thr=40)
    for u, lean in ((0.0, -0.07), (1.0, 0.07)):
        grid = []
        for i in range(4):

            v = i / 3
            row = []
            for j in range(5):
                w = j / 4 * 2 - 1
                zt = ztop(u) - 0.05 - 0.07 * w * w + (0.05 if w == 0 else 0.0)
                row.append(V(lerp(X0, X1, u) + lean * v, w * hw(u) * (0.88 + 0.2 * v), lerp(0.57, zt, v)))
            grid.append(row)
        sheet(B, grid, 0.03, SH, thr=40)
    # Laengstraeger, Achse, Deichsel mit Joch
    for sy in (-1, 1):
        tube(B, cr([V(X0 + 0.05, sy * 0.2, 0.555), V(-0.6, sy * 0.24, 0.535), V(0.3, sy * 0.2, 0.55),
                    V(0.56, sy * 0.07, 0.57)], 2), 0.032, SH, segs=5, up=Z)
    tube(B, [V(-0.58, -0.7, 0.52), V(-0.58, 0, 0.525), V(-0.58, 0.7, 0.52)], 0.038, SH, segs=6, up=Z)
    for sy in (-1, 1):
        B.push(T(-0.58, sy * 0.24, 0.535))
        bbox(B, 0.16, 0.07, 0.09, 0.015, SH)

        B.pop()
    pole = cr([V(0.4, 0, 0.56), V(0.75, 0, 0.6), V(1.05, 0, 0.72), V(1.28, 0, 0.74), V(1.36, 0, 0.82)], 3)
    tube(B, pole, lambda t: 0.042 - 0.016 * t, SH, segs=6, up=Z)
    tube(B, pole[-4:], [0.034, 0.033, 0.031, 0.03], SI, segs=6, up=Z)
    tube(B, cr([V(1.22, -0.4, 0.8), V(1.26, -0.2, 0.74), V(1.28, 0, 0.775), V(1.26, 0.2, 0.74), V(1.22, 0.4, 0.8)], 2),
         0.026, SH, segs=5, up=Z)
    for sy in (-1, 1):
        rock(B, V(1.22, sy * 0.41, 0.805), 0.04, SI, sub=1, amp=0.0, sq=(1, 1, 1))
    # Raeder: unten heil, oben gebrochen
    B.push(T(-0.58, -0.62, 0.52) @ RX(90))
    wheel(B, seed=1)
    B.pop()
    B.push(T(-0.58, 0.62, 0.52) @ RX(-90) @ RZ(130))
    wheel(B, broken=True, seed=2)
    B.pop()
    # ein Sack haengt noch in der Ladeflaeche

    B.push(T(-0.75, -0.16, 0.74) @ RZ(80) @ RX(15))
    sack(B, R, 0.95)
    B.pop()
    B.pop()
    B.ground(m0)
    # Pfeile im Wagenkasten
    arrow(B, V(-0.35, -0.03, 0.7), V(0.2, 0.75, -0.5))
    arrow(B, V(0.2, -0.02, 0.5), V(-0.3, 0.8, -0.35))

    # herausgefallene Ladung (vorn, -Y)
    for (x, y, yaw, s, tilt) in ((-0.95, -0.95, 30, 1.0, 0), (-0.42, -1.2, 115, 1.1, 0), (-0.5, -0.86, 60, 0.9, -28),
                                 (0.2, -0.98, -20, 1.0, 0)):
        m = B.mark()
        B.push(T(x, y, 0.2) @ RZ(yaw) @ RX(tilt))
        sack(B, R, s)
        B.pop()

        B.ground(m, 0.1 if tilt else 0.0)
    # Korb auf der Seite
    m = B.mark()
    B.push(T(0.95, -1.05, 0.25) @ RZ(35) @ RY(78))

    def weave(a, k):
        return 1 + (0.035 * sin(a * 8 + k * pi) if 1 <= k <= 6 else 0.0)

    lathe(B, [(0, 0), (0.15, 0), (0.19, 0.04), (0.215, 0.12), (0.23, 0.2), (0.24, 0.3), (0.215, 0.3), (0.205, 0.2),
              (0.19, 0.12), (0.165, 0.05), (0, 0.035)], SH, segs=16, rfn=weave, thr=70)
    lathe(B, [(0.205, 0.3), (0.228, 0.28), (0.255, 0.3), (0.228, 0.325)], SE, segs=16, closed=True, thr=70)
    B.pop()
    B.ground(m)
    # Silberbecher und Kanne
    cup = [(0, 0), (0.045, 0), (0.05, 0.012), (0.016, 0.03), (0.014, 0.07), (0.05, 0.1), (0.058, 0.16), (0.05, 0.16),
           (0.043, 0.105), (0, 0.085)]

    for (x, y, yaw, pitch) in ((1.3, -0.78, 20, 90), (0.62, -1.38, -50, 96), (1.38, -1.22, 0, 0)):
        m = B.mark()
        B.push(T(x, y, 0.1) @ RZ(yaw) @ RY(pitch))
        lathe(B, cup, SI, segs=8, thr=50)
        B.pop()
        B.ground(m)
    # abgebrochenes Radstueck
    m = B.mark()
    B.push(T(1.0, -0.2, 0.05) @ RZ(200) @ RX(6))
    wheel_piece(B)
    B.pop()
    B.ground(m)
    return B.finish(recenter=True, floor=0.0)


# ----------------------------------------------------------------------------

# 4  Zaun
# ----------------------------------------------------------------------------
def build_zaun():
    B = Builder('Zaun')
    R = Rng(31)

    def post(p0, p1):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        ts = (0.0, 0.25, 0.55, 0.74, 0.8, 0.86, 0.93, 1.0)
        rs = (0.04, 0.037, 0.033, 0.03, 0.024, 0.036, 0.03, 0.0)
        tube(B, [p0 + d * t for t in ts], rs, SH, segs=7, tip1=True, ell=0.85)
        tube(B, [p0 + d * 0.725, p0 + d * 0.745, p0 + d * 0.765], [0.034, 0.038, 0.034], SI, segs=7, ell=0.85)

    def rail(pts, j0=0.0, j1=0.0, sd=0.0):
        tube(B, cr(pts, 3), 0.03, SH, segs=6, ell=0.5, up=Z, jag0=j0, jag1=j1, seed=sd)


    post(V(-0.58, 0.18, 0.0), V(-0.72, 0.08, 0.67))
    post(V(0.12, -0.36, 0.035), V(0.82, -0.14, 0.13))
    rail([V(-0.66, 0.11, 0.43), V(-0.3, 0.02, 0.36), V(0.1, -0.1, 0.17), V(0.42, -0.22, 0.045)], j1=0.12, sd=1)
    rail([V(-0.63, 0.14, 0.24), V(-0.3, 0.26, 0.15), V(0.0, 0.38, 0.06), V(0.2, 0.5, 0.03)], j1=0.1, sd=2)
    rail([V(-0.52, -0.46, 0.03), V(-0.1, -0.5, 0.05), V(0.35, -0.44, 0.13), V(0.74, -0.42, 0.17)], j0=0.1, j1=0.12,
         sd=3)
    rail([V(0.3, 0.3, 0.03), V(0.5, 0.4, 0.035), V(0.78, 0.44, 0.03)], j0=0.08, j1=0.1, sd=4)
    rail([V(-0.88, -0.12, 0.03), V(-0.6, -0.26, 0.04), V(-0.3, -0.3, 0.1)], j0=0.1, j1=0.06, sd=5)
    loop(B, V(-0.665, 0.115, 0.43), V(1, 0.3, 0), Z, 0.05, 0.055, 0.008, steps=8)
    loop(B, V(-0.632, 0.142, 0.24), V(1, -0.3, 0), Z, 0.05, 0.055, 0.008, steps=8)

    # zerbrochener Pflug, auf der Seite liegend
    m = B.mark()
    B.push(T(0.12, 0.1, 0.2) @ RZ(-24) @ RX(83))
    beam = cr([V(-0.2, 0, 0.4), V(0.1, 0, 0.46), V(0.4, 0, 0.44), V(0.7, 0, 0.5), V(0.86, 0, 0.6)], 4)

    tube(B, beam[:9], 0.034, SH, segs=7, up=Z, jag1=0.14, seed=7)
    tube(B, beam[3:6], 0.039, SI, segs=7, up=Z)
    tube(B, cr([V(0.06, 0, 0.05), V(0.0, 0, 0.22), V(-0.03, 0, 0.42)], 3), 0.032, SH, segs=6, up=X, ell=0.7)
    for sy in (-1, 1):  # Sterzen
        tube(B, cr([V(0.0, sy * 0.02, 0.1), V(-0.25, sy * 0.06, 0.36), V(-0.5, sy * 0.09, 0.62),
                    V(-0.68, sy * 0.1, 0.7), V(-0.78, sy * 0.1, 0.66)], 3), lambda t: 0.028 - 0.008 * t, SH,
             segs=6, up=Z)
    tube(B, [V(-0.4, -0.075, 0.52), V(-0.4, 0.075, 0.52)], 0.016, SH, segs=5)
    # silberne Schar, blattfoermig
    grid = []
    for i in range(7):
        s = i / 6
        w = 0.085 * sin(pi * (0.08 + 0.92 * s) ** 0.6) + 0.004
        c = V(-0.08 + 0.48 * s, 0, 0.1 - 0.1 * s ** 1.3)
        grid.append([c + V(0, -w, 0.05 * (1 - s)), c + V(0, 0, 0.022), c + V(0, w, -0.02 * (1 - s))])
    sheet(B, grid, 0.014, SI, thr=40)

    B.pop()
    B.ground(m)
    # abgesprungenes Vorderteil des Grindels
    m = B.mark()
    B.push(T(-0.25, -0.22, 0.05) @ RZ(35) @ RX(90) @ T(-0.55, 0, -0.45))
    tube(B, beam[9:], lambda t: 0.034 - 0.006 * t, SH, segs=7, up=Z, jag0=0.14, seed=8)
    tube(B, beam[-3:], [0.034, 0.034, 0.033], SI, segs=7, up=Z)
    B.pop()
    B.ground(m)

    # runder Orkschild, an den Haufen gelehnt
    Rs = 0.37
    B.push(T(0.5, 0.2, Rs * sin(radians(58)) + 0.005) @ RZ(-14) @ RX(58))
    edges = [-Rs, -0.2, -0.045, 0.1, 0.24, Rs]
    for k in range(5):
        y0, y1 = edges[k] + 0.006, edges[k + 1] - 0.006

        poly = []
        for i in range(6):
            y = lerp(y0, y1, i / 5)
            poly.append(V(sqrt(max(Rs * Rs - y * y, 1e-4)) * (0.97 + 0.03 * hsh(k, i)), y, 0))
        for i in range(6):
            y = lerp(y1, y0, i / 5)
            poly.append(V(-sqrt(max(Rs * Rs - y * y, 1e-4)) * (0.97 + 0.03 * hsh(i, k + 9)), y, 0))
        dz = 0.008 * hsh(k, 5)
        prism(B, [p + V(0, 0, -0.02 + dz) for p in poly], V(0, 0, 0.04), EI, thr=30)
    lathe(B, [(Rs - 0.035, 0.0), (Rs, -0.028), (Rs + 0.03, 0.0), (Rs, 0.03)], SE, segs=18, closed=True, thr=70,
          rfn=lambda a, k: 1 + 0.012 * sin(a * 9))
    blob(B, lambda d: V(d.x * 0.1, d.y * 0.1, 0.02 + max(d.z, -0.1) * 0.085), KN, segs=10, rings=6)
    tusk(B, [V(0, 0, 0.09), V(0.01, 0.0, 0.15), V(0.03, 0.01, 0.2)], 0.03, segs=6, sub=2)
    for k, (x0, L) in enumerate(((-0.2, 0.42), (-0.09, 0.5), (0.03, 0.44))):  # rote Krallenspuren
        B.push(T(x0 + 0.08, 0.0, 0.0285) @ RZ(62))
        bbox(B, L, 0.045, 0.006, 0.002, BA)

        B.pop()
    for a in (35, 150, 262):
        d = V(cos(radians(a)), sin(radians(a)), 0)
        bone(B, d * (Rs - 0.19) + V(0, 0, 0.035), d * (Rs - 0.03) + V(0, 0, 0.035), 0.016, segs=4)
    arrow(B, V(0.16, -0.14, 0.015), V(0.5, -0.9, -0.8), 0.42)
    B.pop()

    # Pfeile und Feldsteine
    arrow(B, V(-0.2, -0.58, -0.04), V(0.35, -0.4, -1), 0.6)
    arrow(B, V(-0.82, -0.42, -0.04), V(-0.3, -0.15, -1), 0.6)
    arrow(B, V(0.84, 0.18, -0.04), V(0.45, 0.2, -1), 0.62)
    arrow(B, V(-0.705, 0.09, 0.52), V(-0.6, 0.7, -0.06), 0.5)
    arrow(B, V(0.3, -0.62, 0.012), V(1, 0.15, -0.01), 0.7)
    arrow(B, V(-0.45, 0.52, 0.012), V(-0.8, 0.5, -0.01), 0.7)
    rock(B, V(-0.5, 0.3, 0.05), 0.13, sub=2, seed=1, sq=(1.2, 0.9, 0.7))
    rock(B, V(0.72, -0.56, 0.03), 0.09, sub=1, seed=2, sq=(1, 1, 0.7))

    rock(B, V(-0.86, 0.3, 0.03), 0.08, sub=1, seed=3, sq=(1, 1, 0.7))
    return B.finish(recenter=True, floor=-0.02)


# ----------------------------------------------------------------------------
# 5  Palisade
# ----------------------------------------------------------------------------
def build_palisade():
    B = Builder('Palisade')
    R = Rng(5)
    H = [2.5, 2.92, 2.42, 2.78, 3.12, 2.55, 2.36, 2.76, 2.4, 2.6, 3.0, 2.48, 2.86, 3.18, 2.58]
    red = (1, 4, 7, 10, 13)
    NL = len(H)
    xs = [-1.86 + 3.72 * i / (NL - 1) for i in range(NL)]
    for i in range(NL):
        h, x = H[i], xs[i]

        r = 0.132 + 0.012 * (hsh(i, 1) - 0.5)
        lx, ly = 0.035 * (hsh(i, 2) - 0.5), 0.02 * (hsh(i, 3) - 0.5)
        zs = [0.0, 0.85, 1.7, h - 0.74, h - 0.44, h - 0.4, h]
        pts = [V(x + lx * (z / h) ** 2, ly * (z / h), z) for z in zs]
        pts[-1] += V(0.04 * (hsh(i, 4) - 0.5), 0.02 * (hsh(i, 5) - 0.5), 0)
        rs = [r, r * 0.99, r * 0.96, r * 0.93, r * 0.92, r * 0.86, 0.0]

        def mf(k, j, i=i):
            return BA if (i in red and k == 3) else EI

        tube(B, pts, rs, EI, segs=8, rough=0.06, rfreq=2.2, seed=i, tip1=True, matfn=mf, roll=i * 0.7)

    # Querbalken vorn (zwei, schief) und hinten (einer), dazu eine Strebe
    def za(x):
        return 0.86 + 0.045 * (x + 2)


    def zb(x):
        return 2.02 - 0.04 * (x + 2)

    def zc(x):
        return 1.45 + 0.02 * x

    FY, BYk = -0.182, 0.182
    log(B, V(-1.93, FY, za(-1.93)), V(1.92, FY, za(1.92)), 0.056, segs=6, seed=1, jag=0.06, rings=5, bend=0.0)
    log(B, V(-1.92, FY, zb(-1.92)), V(1.93, FY, zb(1.93)), 0.056, segs=6, seed=2, jag=0.06, rings=5)
    log(B, V(-1.93, BYk, zc(-1.93)), V(1.93, BYk, zc(1.93)), 0.056, segs=6, seed=3, jag=0.06, rings=5)
    log(B, V(-1.2, FY - 0.004, 1.02), V(0.72, FY - 0.004, 1.86), 0.05, segs=6, seed=4, jag=0.05, rings=4)
    for i in range(NL):
        x = xs[i]
        if i % 3 != 2:
            xlash(B, V(x, -0.055, za(x) if i % 2 else zb(x)), 0.155, 0.186, 0.0105, ang=40)
        if i % 4 == 1:

            xlash(B, V(x, -0.055, zb(x) if i % 2 else za(x)), 0.155, 0.186, 0.0105, ang=40)
        if i % 3 == 0:
            loop(B, V(x, 0.055, zc(x)), V(cos(0.6), 0, sin(0.6)), Y, 0.155, 0.186, 0.0105)

    # Schaedel auf dem Mittelpfahl, flankiert von Hauern
    B.push(T(xs[7], 0.015, H[7] - 0.2) @ Matrix.Diagonal((1.9, 1.2, 1.75, 1.0)))
    skull(B, s=1.0, jaw=False, horns=0.75)
    B.pop()
    for sx in (-1, 1):
        x0 = xs[7] + sx * 0.3
        tusk(B, [V(x0, 0.02, 2.05), V(x0 + sx * 0.08, 0.0, 2.5), V(x0 + sx * 0.26, -0.02, 2.95),
                 V(x0 + sx * 0.3, -0.03, 3.3)], 0.075, segs=7, paint=0.28)
        loop(B, V(x0 + sx * 0.03, 0.0, 2.3), X, Y, 0.1, 0.19, 0.0105)
    for (x0, z0, sx, L) in ((-1.62, 2.2, -1, 0.75), (1.1, 2.3, 1, 0.7), (1.72, 2.1, 1, 0.55), (-0.95, 2.15, 1, 0.6)):
        tusk(B, [V(x0, 0.0, z0), V(x0 + sx * 0.05, 0.0, z0 + L * 0.45), V(x0 + sx * 0.16, -0.01, z0 + L * 0.8),
                 V(x0 + sx * 0.2, -0.02, z0 + L)], 0.05, segs=6, sub=2)

    # Knochen und rote Fetzen am oberen Balken
    for (x, a) in ((-1.3, 20), (0.55, -30), (1.45, 10)):
        d = V(sin(radians(a)), 0, -cos(radians(a)))
        c = V(x, FY - 0.045, zb(x) - 0.2)
        bone(B, c - d * 0.17, c + d * 0.17, 0.016, segs=4)
        tube(B, [V(x, FY - 0.05, zb(x) - 0.02), c - d * 0.15], 0.007, SE, segs=3)
    for (x, w, L) in ((-0.62, 0.3, 0.6), (1.0, 0.24, 0.45)):
        grid = []
        for i in range(6):
            s = i / 5
            row = []
            for j in range(4):
                u = j / 3 - 0.5
                Lj = L * (0.7 + 0.3 * hsh(j, x))
                row.append(V(x + u * w * (1 - 0.15 * s), FY - 0.058 - 0.004 * sin(u * 9 + s * 5), zb(x) + 0.04 - s * Lj))
            grid.append(row)

        sheet(B, grid, 0.012, BA)
    return B.finish()


# ----------------------------------------------------------------------------
def build(link=True):
    """Erzeugt die fuenf Requisiten und gibt sie als Liste von Mesh-Objekten zurueck."""
    objs = [build_knochenthron(), build_wachfeuer(), build_karren(), build_zaun(), build_palisade()]
    if link:
        col = bpy.data.collections.get('Requisiten')
        if col is None:
            col = bpy.data.collections.new('Requisiten')
            bpy.context.scene.collection.children.link(col)
        for ob in objs:
            col.objects.link(ob)
    return objs



def preview():
    """Legt die Objekte nebeneinander aus: Thron hinten, die kleinen Stuecke davor."""
    objs = build()
    spots = {'Knochenthron': (0, 0, 0), 'Wachfeuer': (-5.2, -5.5, 0), 'Karren': (-2.2, -5.5, 0),
             'Zaun': (0.9, -5.5, 0), 'Palisade': (4.4, -5.5, 0)}
    for ob in objs:
        ob.location = spots[ob.name]
        print('%-13s %6d Dreiecke  %.2f x %.2f x %.2f m' % (ob.name, ob['dreiecke'], *ob.dimensions))
    return objs


if __name__ == '__main__':
    preview()