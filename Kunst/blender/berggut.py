# Drachenhort-Props: Goldhort, Grubenfeuer, Stollentor, Lore, Goldhaufen
# Blender 5.x  -  nur bpy, bmesh, mathutils, math.  Front = -Y, Z oben, Meter.
# build() liefert eine Liste von fuenf getrennten Mesh-Objekten (Ursprung = Bodenmitte).
import bpy
import bmesh
import math
from math import sin, cos, pi, sqrt, radians, atan2, exp, hypot
from mathutils import Vector, Matrix, Euler

MAT_NAMES = ('Gold', 'Silber', 'Bronze', 'Eisen', 'Eiche', 'Schiffsholz',
             'Fels', 'Glut', 'Seil', 'Kristall')
GOLD, SILBER, BRONZE, EISEN, EICHE, SCHIFF, FELS, GLUT, SEIL, KRIST = range(10)

_MAT_LOOK = {  # nur Vorschau-Farben: (Farbe, Metall, Rauheit, Leuchten)
    'Gold': ((1.00, 0.68, 0.18), 1.0, 0.30, 0.0),
    'Silber': ((0.80, 0.82, 0.85), 1.0, 0.34, 0.0),
    'Bronze': ((0.58, 0.34, 0.14), 1.0, 0.45, 0.0),
    'Eisen': ((0.17, 0.17, 0.19), 1.0, 0.55, 0.0),
    'Eiche': ((0.19, 0.11, 0.055), 0.0, 0.80, 0.0),
    'Schiffsholz': ((0.60, 0.50, 0.36), 0.0, 0.85, 0.0),
    'Fels': ((0.10, 0.105, 0.12), 0.0, 0.90, 0.0),
    'Glut': ((1.00, 0.30, 0.04), 0.0, 0.60, 8.0),
    'Seil': ((0.56, 0.45, 0.27), 0.0, 0.95, 0.0),
    'Kristall': ((0.20, 0.75, 0.80), 0.0, 0.08, 0.6),
}


# --------------------------------------------------------------------------- basics
class Rng:
    """Kleiner deterministischer LCG (kein random-Modul)."""

    def __init__(self, seed):
        self.s = (seed * 2654435761 + 12345) & 0xFFFFFFFF
        for _ in range(4):
            self.u()

    def u(self):
        self.s = (self.s * 1664525 + 1013904223) & 0xFFFFFFFF
        return ((self.s >> 8) & 0xFFFFFF) / 16777216.0

    def r(self, a, b):
        return a + (b - a) * self.u()

    def s1(self):
        return self.u() * 2.0 - 1.0


def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)


def sst(a, b, x):
    t = clamp((x - a) / (b - a))
    return t * t * (3.0 - 2.0 * t)


def TR(loc=(0, 0, 0), rot=(0, 0, 0)):
    return Matrix.Translation(Vector(loc)) @ Euler(rot, 'XYZ').to_matrix().to_4x4()


def SC(sx, sy=None, sz=None):
    if sy is None:
        sy = sz = sx
    return Matrix.Diagonal((sx, sy, sz, 1.0))


def RX(a):
    return Matrix.Rotation(a, 4, 'X')


def RY(a):
    return Matrix.Rotation(a, 4, 'Y')


def RZ(a):
    return Matrix.Rotation(a, 4, 'Z')


def frame(p, zdir, xhint=(1, 0, 0)):
    """Matrix: Ursprung p, lokale Z-Achse entlang zdir, X moeglichst entlang xhint."""
    z = Vector(zdir).normalized()
    x = Vector(xhint)
    x = x - z * x.dot(z)
    if x.length < 1e-5:
        x = Vector((0, 1, 0)) - z * z.y
        if x.length < 1e-5:
            x = Vector((1, 0, 0)) - z * z.x
    x.normalize()
    y = z.cross(x)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0] = x[i]
        M[i][1] = y[i]
        M[i][2] = z[i]
        M[i][3] = p[i]
    return M


def _newell(P):
    n = Vector((0.0, 0.0, 0.0))
    for i in range(len(P)):
        a = P[i]
        b = P[(i + 1) % len(P)]
        n.x += (a.y - b.y) * (a.z + b.z)
        n.y += (a.z - b.z) * (a.x + b.x)
        n.z += (a.x - b.x) * (a.y + b.y)
    return n


def star(verts, faces, c=None):
    """Flaechen so drehen, dass sie von c weg zeigen (konvexe / sternfoermige Teile)."""
    V = [Vector(v) for v in verts]
    c = sum(V, Vector()) / len(V) if c is None else Vector(c)
    out = []
    for f in faces:
        P = [V[i] for i in f]
        fc = sum(P, Vector()) / len(P)
        out.append(tuple(f[::-1]) if _newell(P).dot(fc - c) < 0 else tuple(f))
    return verts, out


class Geo:
    """Sammelt Teile (Punkte, Flaechen, Materialslot) und baut daraus per bmesh ein Objekt."""

    def __init__(self, name):
        self.name = name
        self.v = []
        self.f = []
        self.m = []
        self.s = []
        self.zmin = 0.0   # nichts ragt unter den Boden

    def add(self, part, mat, M=None, smooth=False, closed=True, zmin=None):
        verts, faces = part[0], part[1]
        V = [(M @ Vector(p)) if M is not None else Vector(p) for p in verts]
        if zmin is None:
            zmin = self.zmin
        if zmin is not None:
            for p in V:
                if p.z < zmin:
                    p.z = zmin
        flip = False
        if closed:  # geschlossene Huelle: Vorzeichen des Volumens bestimmt die Aussenseite
            c = sum(V, Vector()) / len(V)
            vol = 0.0
            for f in faces:
                a = V[f[0]] - c
                for i in range(1, len(f) - 1):
                    vol += a.dot((V[f[i]] - c).cross(V[f[i + 1]] - c))
            flip = vol < 0.0
        elif M is not None and M.determinant() < 0.0:
            flip = True
        base = len(self.v)
        self.v.extend(V)
        for k, f in enumerate(faces):
            idx = tuple(base + i for i in (reversed(f) if flip else f))
            self.f.append(idx)
            self.m.append(mat[k] if isinstance(mat, (list, tuple)) else mat)
            self.s.append(smooth)

    def tris(self):
        return sum(len(f) - 2 for f in self.f)

    def finish(self, link=True):
        me = bpy.data.meshes.new(self.name)
        bm = bmesh.new()
        bv = [bm.verts.new(p) for p in self.v]
        uv = bm.loops.layers.uv.new('UVMap')
        for idx, m, s in zip(self.f, self.m, self.s):
            try:
                face = bm.faces.new([bv[i] for i in idx])
            except ValueError:
                continue
            face.material_index = m
            face.smooth = s
        loose = [v for v in bm.verts if not v.link_faces]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context='VERTS')
        bm.normal_update()
        for face in bm.faces:  # Box-Projektion, 1 UV-Einheit = 1 m
            n = face.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for lp in face.loops:
                co = lp.vert.co
                if az >= ax and az >= ay:
                    lp[uv].uv = (co.x, co.y)
                elif ay >= ax:
                    lp[uv].uv = (co.x, co.z)
                else:
                    lp[uv].uv = (co.y, co.z)
        bm.to_mesh(me)
        bm.free()
        for name in MAT_NAMES:
            me.materials.append(get_material(name))
        try:
            me.set_sharp_from_angle(angle=radians(50.0))
        except Exception:
            pass
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        if link:
            bpy.context.scene.collection.objects.link(ob)
        return ob


def get_material(name):
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    col, metal, rough, emit = _MAT_LOOK[name]
    mat.diffuse_color = (col[0], col[1], col[2], 1.0)
    mat.metallic = metal
    mat.roughness = rough
    try:
        if mat.node_tree is None:
            mat.use_nodes = True
        nt = mat.node_tree
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf is None:
            bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
            out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
            if out is None:
                out = nt.nodes.new('ShaderNodeOutputMaterial')
            nt.links.new(bsdf.outputs[0], out.inputs[0])
        bsdf.inputs['Base Color'].default_value = (col[0], col[1], col[2], 1.0)
        bsdf.inputs['Metallic'].default_value = metal
        bsdf.inputs['Roughness'].default_value = rough
        if emit > 0.0 and 'Emission Color' in bsdf.inputs:
            bsdf.inputs['Emission Color'].default_value = (col[0], col[1], col[2], 1.0)
            bsdf.inputs['Emission Strength'].default_value = emit
    except Exception:
        pass
    return mat


# --------------------------------------------------------------------------- primitives
def box(sx, sy, sz, b=0.0):
    """Quader um den Ursprung; b > 0 ergibt gefaste Kanten (44 Dreiecke)."""
    h = (sx * 0.5, sy * 0.5, sz * 0.5)
    if b <= 0.0:
        verts = [(x * h[0], y * h[1], z * h[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        return star(verts, faces, (0, 0, 0))
    b = min(b, min(h) * 0.45)
    verts = []
    idx = {}
    for ix in (0, 1):
        for iy in (0, 1):
            for iz in (0, 1):
                sg = (ix * 2 - 1, iy * 2 - 1, iz * 2 - 1)
                for a in range(3):
                    idx[(ix, iy, iz, a)] = len(verts)
                    verts.append(tuple(sg[k] * (h[k] - (b if k != a else 0.0)) for k in range(3)))
    faces = []
    for a in range(3):
        o = [k for k in range(3) if k != a]
        for s in (0, 1):
            lp = []
            for p, q in ((0, 0), (1, 0), (1, 1), (0, 1)):
                key = [0, 0, 0]
                key[a] = s
                key[o[0]] = p
                key[o[1]] = q
                lp.append(idx[(key[0], key[1], key[2], a)])
            faces.append(lp)
    for e in range(3):
        o = [k for k in range(3) if k != e]
        for p in (0, 1):
            for q in (0, 1):
                k0 = [0, 0, 0]
                k0[o[0]] = p
                k0[o[1]] = q
                k1 = list(k0)
                k1[e] = 1
                faces.append([idx[tuple(k0) + (o[0],)], idx[tuple(k1) + (o[0],)],
                              idx[tuple(k1) + (o[1],)], idx[tuple(k0) + (o[1],)]])
    for ix in (0, 1):
        for iy in (0, 1):
            for iz in (0, 1):
                faces.append([idx[(ix, iy, iz, 0)], idx[(ix, iy, iz, 1)], idx[(ix, iy, iz, 2)]])
    return star(verts, faces, (0, 0, 0))


def taper_box(w0, d0, w1, d1, h, ox=0.0, oy=0.0):
    verts = [(-w0 / 2, -d0 / 2, 0), (w0 / 2, -d0 / 2, 0), (w0 / 2, d0 / 2, 0), (-w0 / 2, d0 / 2, 0),
             (ox - w1 / 2, oy - d1 / 2, h), (ox + w1 / 2, oy - d1 / 2, h),
             (ox + w1 / 2, oy + d1 / 2, h), (ox - w1 / 2, oy + d1 / 2, h)]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return verts, faces


def cyl(r0, r1, h, n=8, z0=0.0, cap0=True, cap1=True, ph=0.0):
    verts = [(r0 * cos(ph + 2 * pi * k / n), r0 * sin(ph + 2 * pi * k / n), z0) for k in range(n)]
    faces = []
    if r1 > 1e-6:
        verts += [(r1 * cos(ph + 2 * pi * k / n), r1 * sin(ph + 2 * pi * k / n), z0 + h) for k in range(n)]
        for k in range(n):
            faces.append((k, (k + 1) % n, n + (k + 1) % n, n + k))
        if cap1:
            faces.append(tuple(range(n, 2 * n)))
    else:
        verts.append((0.0, 0.0, z0 + h))
        for k in range(n):
            faces.append((k, (k + 1) % n, n))
    if cap0:
        faces.append(tuple(range(n - 1, -1, -1)))
    return verts, faces


def lathe(prof, n=12, loop=False, arc=None, ph=0.0):
    """Rotationskoerper um Z aus Profil [(r, z), ...]; r = 0 ergibt einen Pol.
    Aufsteigendes Profil = Aussenseite (offene Teile).  loop schliesst das Profil."""
    full = arc is None
    cols = n if full else n + 1
    verts = []
    rings = []
    for r, z in prof:
        if r <= 1e-6:
            rings.append([len(verts)] * cols)
            verts.append((0.0, 0.0, z))
        else:
            ring = []
            for k in range(cols):
                a = ph + (2 * pi if full else arc) * k / n
                ring.append(len(verts))
                verts.append((r * cos(a), r * sin(a), z))
            rings.append(ring)
    faces = []
    nb = len(prof) if loop else len(prof) - 1
    for j in range(nb):
        A = rings[j]
        B = rings[(j + 1) % len(prof)]
        for k in range(n):
            k2 = (k + 1) % cols
            g = []
            for i in (A[k], A[k2], B[k2], B[k]):
                if i not in g:
                    g.append(i)
            if len(g) >= 3:
                faces.append(tuple(g))
    if not full:
        faces.append(tuple(rings[j][0] for j in range(len(prof))))
        faces.append(tuple(rings[j][n] for j in range(len(prof) - 1, -1, -1)))
    return verts, faces


def torus(R, r, n=12, m=4):
    prof = [(R + r * cos(2 * pi * k / m + pi / 4), r * sin(2 * pi * k / m + pi / 4)) for k in range(m)]
    return lathe(prof, n, loop=True)


def loft(rings, closed=False, caps=True):
    m = len(rings[0])
    nr = len(rings)
    verts = [tuple(p) for r in rings for p in r]
    faces = []
    for i in range(nr if closed else nr - 1):
        i2 = (i + 1) % nr
        for k in range(m):
            k2 = (k + 1) % m
            faces.append((i * m + k, i * m + k2, i2 * m + k2, i2 * m + k))
    if not closed and caps:
        faces.append(tuple(range(m - 1, -1, -1)))
        faces.append(tuple((nr - 1) * m + k for k in range(m)))
    return verts, faces


def sweep(path, rad, n=6, closed=False, up=None, caps=True):
    """Rohr entlang eines Pfades (Parallel-Transport). rad: Zahl, Liste oder Liste von (rx, ry)."""
    P = [Vector(p) for p in path]
    m = len(P)
    T = []
    for i in range(m):
        if closed:
            t = P[(i + 1) % m] - P[i - 1]
        else:
            t = P[min(i + 1, m - 1)] - P[max(i - 1, 0)]
        T.append(t.normalized())
    u = Vector(up) if up is not None else (Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0)))
    N = u - T[0] * u.dot(T[0])
    if N.length < 1e-6:
        N = Vector((0, 1, 0)) - T[0] * T[0].y
    N.normalize()
    rings = []
    for i in range(m):
        if i > 0:
            N2 = N - T[i] * N.dot(T[i])
            if N2.length > 1e-6:
                N = N2.normalized()
        B = T[i].cross(N)
        r = rad[i] if isinstance(rad, (list, tuple)) else rad
        rx, ry = r if isinstance(r, (list, tuple)) else (r, r)
        rings.append([P[i] + N * (cos(2 * pi * k / n) * rx) + B * (sin(2 * pi * k / n) * ry) for k in range(n)])
    return loft(rings, closed, caps)


def prism(poly, h, z0=0.0):
    n = len(poly)
    verts = [(x, y, z0) for x, y in poly] + [(x, y, z0 + h) for x, y in poly]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for k in range(n):
        k2 = (k + 1) % n
        faces.append((k, k2, n + k2, n + k))
    return verts, faces


def plate(poly_xz, thick):
    """Platte aus einem Umriss in der XZ-Ebene, Dicke entlang Y (zentriert)."""
    v, f = prism(poly_xz, thick, -thick * 0.5)
    return [(x, z, y) for x, y, z in v], f


def prism_x(poly_yz, w):
    """Umriss in der YZ-Ebene, entlang X extrudiert (zentriert)."""
    v, f = prism(poly_yz, w, -w * 0.5)
    return [(z, x, y) for x, y, z in v], f


_ICO = {}


def ico(sub):
    if sub in _ICO:
        return _ICO[sub]
    t = (1.0 + sqrt(5.0)) / 2.0
    V = [Vector(v).normalized() for v in
         [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t),
          (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4),
         (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8),
         (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(sub):
        cache = {}
        F2 = []

        def mid(a, b):
            key = (a, b) if a < b else (b, a)
            if key not in cache:
                cache[key] = len(V)
                V.append(((V[a] + V[b]) * 0.5).normalized())
            return cache[key]

        for a, b, c in F:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            F2 += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        F = F2
    _ICO[sub] = ([tuple(v) for v in V], F)
    return _ICO[sub]


def rock(rng, sub=1, rough=0.22, cuts=5):
    """Gehauener Brocken: verformte Ikosphaere mit ebenen Bruchflaechen.
    Rueckgabe (verts, faces, f) - f(dir) liefert den Oberflaechenpunkt."""
    dirs, faces = ico(sub)
    ph = [rng.r(0.0, 6.28) for _ in range(4)]
    planes = []
    for _ in range(cuts):
        n = Vector((rng.s1(), rng.s1(), rng.s1()))
        if n.length < 0.2:
            n = Vector((0, 0, 1))
        planes.append((n.normalized(), rng.r(0.62, 0.9)))

    def f(d):
        d = Vector(d).normalized()
        r = 1.0 + rough * 0.6 * (sin(3.1 * d.x + ph[0]) * sin(2.7 * d.y + ph[1])
                                 + 0.6 * sin(4.3 * d.z + ph[2]) * sin(3.9 * d.x + ph[3]))
        p = d * r
        for n, dd in planes:
            t = p.dot(n) - dd
            if t > 0.0:
                p -= n * t
        return p

    return [tuple(f(d)) for d in dirs], faces, f


def vein(f, rng, w=0.075, lift=0.05, segs=11, arc=3.4):
    """Erhabene Ader, die der Oberflaeche f eines Brockens folgt."""
    a = Vector((rng.s1(), rng.s1(), rng.s1() + 0.3)).normalized()
    b = a.cross(Vector((rng.s1(), rng.s1(), rng.s1() + 0.01))).normalized()
    c = a.cross(b)
    th0 = rng.r(0.0, 6.28)
    ph = rng.r(0.0, 6.28)

    def dirat(th):
        return (a * cos(th) + b * sin(th) + c * (0.35 * sin(2.3 * th + ph))).normalized()

    L, A, R = [], [], []
    for i in range(segs + 1):
        th = th0 + arc * i / segs
        d = dirat(th)
        t = (dirat(th + 0.05) - d).normalized()
        s = d.cross(t).normalized()
        tp = sin(pi * i / segs) ** 0.5
        ww = w * (0.3 + 0.7 * tp)
        L.append(tuple(f(d + s * ww) * 0.93))
        R.append(tuple(f(d - s * ww) * 0.93))
        A.append(tuple(f(d) * (1.0 + lift * (0.3 + 0.7 * tp))))
    n = segs + 1
    verts = L + A + R
    faces = []
    for i in range(segs):
        faces.append((i, n + i, n + i + 1, i + 1))
        faces.append((n + i, 2 * n + i, 2 * n + i + 1, n + i + 1))
    return star(verts, faces, (0, 0, 0))


def gem(n=6):
    verts = [(cos(2 * pi * k / n), sin(2 * pi * k / n), 0.0) for k in range(n)]
    if n >= 6:
        verts += [(0.55 * cos(2 * pi * k / n), 0.55 * sin(2 * pi * k / n), 0.42) for k in range(n)]
        verts.append((0.0, 0.0, -0.85))
        faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
        faces.append(tuple(range(n, 2 * n)))
        faces += [((k + 1) % n, k, 2 * n) for k in range(n)]
    else:
        verts += [(0.0, 0.0, 0.8), (0.0, 0.0, -0.8)]
        faces = [(k, (k + 1) % n, n) for k in range(n)] + [((k + 1) % n, k, n + 1) for k in range(n)]
    return verts, faces


def ridge(path, out, hw, lift):
    """Erhabener Grat (Schnitzerei) entlang eines Pfades auf einer Flaeche mit Normale out."""
    P = [Vector(p) for p in path]
    o = Vector(out).normalized()
    m = len(P)
    L, A, R = [], [], []
    for i in range(m):
        t = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized()
        s = t.cross(o).normalized()
        w = hw[i] if isinstance(hw, (list, tuple)) else hw
        L.append(tuple(P[i] - s * w))
        R.append(tuple(P[i] + s * w))
        A.append(tuple(P[i] + o * lift))
    verts = L + A + R
    faces = []
    for i in range(m - 1):
        faces.append((i, m + i, m + i + 1, i + 1))
        faces.append((m + i, 2 * m + i, 2 * m + i + 1, m + i + 1))
    c = sum(P, Vector()) / m - o * 10.0
    return star(verts, faces, c)


def relief_leaf(base, direction, out, length, width, lift):
    """Kleines geschnitztes Blatt: 4 Dreiecke mit Mittelgrat."""
    b = Vector(base)
    d = Vector(direction).normalized()
    o = Vector(out).normalized()
    s = d.cross(o).normalized()
    verts = [tuple(b), tuple(b + d * length), tuple(b + d * (length * 0.45) + s * (width * 0.5)),
             tuple(b + d * (length * 0.45) - s * (width * 0.5)), tuple(b + d * (length * 0.5) + o * lift)]
    faces = [(0, 4, 2), (4, 1, 2), (0, 3, 4), (4, 3, 1)]
    return star(verts, faces, b - o * 10.0)


def leaf_plate(L, W):
    """Geschmiedetes Blatt, Basis im Ursprung, Spitze nach +X, duenn und geschlossen."""
    verts = [(0, 0, 0), (L, 0, W * 0.12), (L * 0.42, W * 0.5, 0), (L * 0.42, -W * 0.5, 0),
             (L * 0.5, 0, W * 0.22), (L * 0.5, 0, -0.006)]
    faces = [(0, 4, 2), (4, 1, 2), (0, 3, 4), (4, 3, 1), (0, 2, 5), (2, 1, 5), (0, 5, 3), (5, 1, 3)]
    return star(verts, faces, (L * 0.5, 0, W * 0.06))


# --------------------------------------------------------------------------- shared props
def p_coin(g, M, r, t, mat, bottom=False):
    g.add(cyl(r, r, t, 8, cap0=bottom), mat, M, smooth=True, closed=bottom)


def coin_mat(rng):
    u = rng.u()
    return GOLD if u < 0.80 else (SILBER if u < 0.93 else BRONZE)


def scatter_coins(g, rng, count, sampler, hfun, rmin=0.05, rmax=0.07):
    """Echte Muenzen auf eine Hoehenfunktion streuen (liegend, einige hochkant)."""
    done = 0
    tries = 0
    while done < count and tries < count * 6:
        tries += 1
        x, y = sampler(rng)
        h = hfun(x, y)
        e = 0.05
        n = Vector((-(hfun(x + e, y) - hfun(x - e, y)) / (2 * e),
                    -(hfun(x, y + e) - hfun(x, y - e)) / (2 * e), 1.0)).normalized()
        if n.z < 0.42 and rng.u() < 0.6:
            continue
        r = rng.r(rmin, rmax)
        th = r * 0.22
        xh = (rng.s1(), rng.s1(), 0.3)
        if rng.u() < 0.1 and n.z > 0.6:  # hochkant steckend
            ax = Vector((rng.s1(), rng.s1(), rng.r(-0.1, 0.35))).normalized()
            p = Vector((x, y, h + r * 0.55))
            p_coin(g, frame(p - ax * (th * 0.5), ax, (0, 0, 1)), r, th, coin_mat(rng), True)
        else:
            ax = (n + Vector((rng.s1(), rng.s1(), 0.0)) * 0.28).normalized()
            p = Vector((x, y, h)) + n * 0.003
            p_coin(g, frame(p, ax, xh), r, th, coin_mat(rng))
        done += 1


def p_chest(g, M, w=0.8, d=0.5, h=0.36, lid=0.0, opened=False, wood=SCHIFF, gap=False, lid_yaw=0.0):
    t = 0.035
    bw = 0.07 * w / 0.8 + 0.01
    if opened:
        if gap:  # zerbrochene Front: nur ein Stueck bleibt stehen
            poly = [(-w / 2, 0), (-w * 0.08, 0), (-w * 0.02, h * 0.3), (-w * 0.13, h * 0.5),
                    (-w * 0.05, h * 0.78), (-w * 0.16, h), (-w / 2, h)]
            g.add(plate(poly, t), wood, M @ TR((0, -d / 2 + t / 2, 0)))
        else:
            g.add(box(w, t, h, 0.008), wood, M @ TR((0, -d / 2 + t / 2, h / 2)))
        g.add(box(w, t, h, 0.008), wood, M @ TR((0, d / 2 - t / 2, h / 2)))
        g.add(box(t, d - 2 * t, h, 0.008), wood, M @ TR((-w / 2 + t / 2, 0, h / 2)))
        g.add(box(t, d - 2 * t, h, 0.008), wood, M @ TR((w / 2 - t / 2, 0, h / 2)))
        g.add(box(w - 2 * t, d - 2 * t, t), wood, M @ TR((0, 0, t / 2)))
        for sx in (-0.3, 0.3):
            if not (gap and sx > 0):
                g.add(box(bw, 0.008, h), EISEN, M @ TR((sx * w, -d / 2 - 0.004, h / 2)))
            g.add(box(bw, 0.008, h), EISEN, M @ TR((sx * w, d / 2 + 0.004, h / 2)))
    else:
        g.add(box(w, d, h, 0.012), wood, M @ TR((0, 0, h / 2)))
        for sx in (-0.3, 0.3):
            g.add(box(bw, d + 0.016, h * 0.998), EISEN, M @ TR((sx * w, 0, h / 2)))
    rise = d * 0.36
    n = 6
    LM = M @ TR((0, d / 2, h)) @ RZ(lid_yaw) @ RX(-lid) @ TR((0, -d / 2, 0))
    poly = [(-d / 2 * cos(pi * i / n), rise * sin(pi * i / n)) for i in range(n + 1)]
    g.add(prism_x(poly, w), wood, LM)
    poly2 = [(-(d / 2 + 0.008) * cos(pi * i / n), 0.004 + (rise + 0.008) * sin(pi * i / n)) for i in range(n + 1)]
    for sx in (-0.3, 0.3):
        g.add(prism_x(poly2, bw), EISEN, LM @ TR((sx * w, 0, 0)))
    if not gap:
        g.add(box(0.1 * w / 0.8 + 0.02, 0.022, h * 0.3, 0.006), BRONZE, M @ TR((0, -d / 2 - 0.009, h * 0.74)))
    for sx in (-1, 1):  # Seilgriffe
        x0 = sx * w / 2
        path = [(x0, -d * 0.2, h * 0.62), (x0 + sx * 0.05, -d * 0.12, h * 0.42),
                (x0 + sx * 0.05, d * 0.12, h * 0.42), (x0, d * 0.2, h * 0.62)]
        g.add(sweep(path, 0.012, 4), SEIL, M, smooth=True)


def p_bowl(g, M, r, h, mat, n=12):
    prof = [(0, 0), (r * 0.38, 0), (r * 0.42, h * 0.06), (r * 0.8, h * 0.55), (r, h), (r * 0.94, h),
            (r * 0.74, h * 0.58), (r * 0.36, h * 0.16), (0, h * 0.12)]
    g.add(lathe(prof, n), mat, M, smooth=True)


def p_goblet(g, M, r, h, mat, n=8):
    prof = [(0, 0), (0.6 * r, 0), (0.6 * r, 0.04 * h), (0.14 * r, 0.12 * h), (0.12 * r, 0.4 * h),
            (0.22 * r, 0.45 * h), (0.12 * r, 0.5 * h), (0.7 * r, 0.64 * h), (r, h), (0.9 * r, h),
            (0.6 * r, 0.68 * h), (0, 0.62 * h)]
    g.add(lathe(prof, n), mat, M, smooth=True)


def p_urn(g, M, r, h, mat, n=10, handles=True):
    prof = [(0, 0), (0.45 * r, 0), (0.5 * r, 0.05 * h), (r, 0.42 * h), (0.95 * r, 0.62 * h),
            (0.42 * r, 0.8 * h), (0.4 * r, 0.9 * h), (0.58 * r, h), (0.48 * r, h), (0.3 * r, 0.9 * h),
            (0, 0.88 * h)]
    g.add(lathe(prof, n), mat, M, smooth=True)
    if handles:
        for sx in (-1, 1):
            path = [(sx * r * 0.42, 0, h * 0.88), (sx * r * 0.95, 0, h * 0.9),
                    (sx * r * 1.08, 0, h * 0.74), (sx * r * 0.9, 0, h * 0.56)]
            g.add(sweep(path, r * 0.075, 4, up=(0, 1, 0)), mat, M, smooth=True)


def p_crown(g, M, r=0.11, h=0.05, points=6, mat=GOLD):
    g.add(lathe([(r, 0), (r, h), (r - 0.012, h), (r - 0.012, 0)], 12, loop=True), mat, M, smooth=True)
    for k in range(points):
        a = 2 * pi * k / points
        sh = 0.1 if k % 2 == 0 else 0.06
        v, f = taper_box(0.012, 0.05, 0.006, 0.008, sh * r / 0.11)
        g.add((v, f[1:]), mat, M @ RZ(a) @ TR((r - 0.006, 0, h)), closed=False)
    for k in range(3):
        a = -pi / 2 + (k - 1) * 0.9
        g.add(gem(4), KRIST, M @ RZ(a) @ TR((r + 0.002, 0, h * 0.5)) @ RY(pi / 2) @ SC(0.016, 0.016, 0.012))


def p_sword(g, M, L=1.0, blade=SILBER, hilt=GOLD):
    """Spitze im Ursprung, Klinge nach +Z, Griff oben."""
    Lb = L * 0.8
    w = 0.075
    t = 0.016
    verts = [(0, 0, 0)]
    for z, s in ((Lb * 0.14, 0.75), (Lb, 1.0)):
        verts += [(w / 2 * s, 0, z), (0, t / 2, z), (-w / 2 * s, 0, z), (0, -t / 2, z)]
    faces = [(0, (k + 1) % 4 + 1, k + 1) for k in range(4)]
    faces += [(k + 1, (k + 1) % 4 + 1, (k + 1) % 4 + 5, k + 5) for k in range(4)]
    faces.append((5, 6, 7, 8))
    g.add((verts, faces), blade, M)
    g.add(box(0.27, 0.04, 0.035, 0.008), hilt, M @ TR((0, 0, Lb + 0.017)))
    g.add(cyl(0.017, 0.015, L * 0.16, 6, z0=Lb + 0.034, cap0=False, cap1=False), EICHE, M, closed=False)
    g.add(gem(4), hilt, M @ TR((0, 0, Lb + 0.034 + L * 0.16 + 0.02)) @ SC(0.036))


def p_spear(g, M, L=2.3, head=EISEN, axe=False):
    g.add(cyl(0.019, 0.017, L, 6), EICHE, M)
    g.add(cyl(0.026, 0.02, 0.1, 6, z0=L - 0.05), head, M)
    verts = [(0, 0, 0.34)]
    verts += [(0.05, 0, 0.1), (0, 0.012, 0.1), (-0.05, 0, 0.1), (0, -0.012, 0.1)]
    verts += [(0.018, 0, 0), (0, 0.012, 0), (-0.018, 0, 0), (0, -0.012, 0)]
    faces = [(0, k + 1, (k + 1) % 4 + 1) for k in range(4)]
    faces += [((k + 1) % 4 + 1, k + 1, k + 5, (k + 1) % 4 + 5) for k in range(4)]
    faces.append((8, 7, 6, 5))
    g.add((verts, faces), head, M @ TR((0, 0, L + 0.04)))
    if axe:
        poly = [(0.015, -0.1), (0.15, -0.17), (0.2, -0.06), (0.2, 0.06), (0.15, 0.17), (0.015, 0.1)]
        g.add(plate(poly, 0.012), head, M @ TR((0, 0, L - 0.22)))
        g.add(plate([(-0.015, -0.03), (-0.13, 0.0), (-0.015, 0.03)], 0.012), head, M @ TR((0, 0, L - 0.22)))


def p_standard(g, M, L=2.3):
    """Uraltes Feldzeichen: Stange, Ring mit Hoernern, Quasten."""
    g.add(cyl(0.022, 0.018, L, 6), BRONZE, M)
    g.add(torus(0.17, 0.024, 12, 4), GOLD, M @ TR((0, 0, L + 0.17)) @ RX(pi / 2), smooth=True)
    poly = [(-0.3, 0.16), (-0.2, 0.02), (0, -0.03), (0.2, 0.02), (0.3, 0.16), (0.17, 0.05), (0, 0.02), (-0.17, 0.05)]
    g.add(plate(poly, 0.02), GOLD, M @ TR((0, 0, L + 0.36)))
    g.add(box(0.5, 0.03, 0.03, 0.006), BRONZE, M @ TR((0, 0, L - 0.06)))
    for sx in (-1, 1):
        path = [(sx * 0.23, 0, L - 0.07), (sx * 0.235, 0.01, L - 0.22), (sx * 0.22, -0.01, L - 0.38)]
        g.add(sweep(path, [0.01, 0.012, 0.022], 4), SEIL, M)
    g.add(gem(6), KRIST, M @ TR((0, -0.0, L + 0.17)) @ RX(pi / 2) @ SC(0.06, 0.06, 0.04))


def p_shield(g, M, R=0.4, face=BRONZE, boss=SILBER, rim=EISEN, n=12):
    k = R / 0.4
    prof = [(0, 0.10), (0.07, 0.085), (0.11, 0.04), (0.30, 0.03), (0.37, 0.02), (0.40, 0.0), (0.37, -0.012),
            (0, -0.006)]
    prof = [(r * k, z * k) for r, z in prof]
    mats = [boss] * n + [boss] * n + [face] * n + [rim] * n * 3 + [face] * n
    g.add(lathe(prof, n), mats, M, smooth=True)


def p_ingot(g, M, mat=GOLD):
    g.add(taper_box(0.21, 0.095, 0.17, 0.06, 0.05), mat, M)


def p_gem(g, M, s, big=True):
    g.add(gem(6 if big else 4), KRIST, M @ SC(s))


def p_hand(g, M, mat=BRONZE, band=GOLD):
    """Kolossale Statuenhand: Handgelenk im Ursprung, Finger nach +Z, Handflaeche nach -Y."""
    g.add(cyl(0.105, 0.095, 0.36, 8, z0=-0.34), mat, M, smooth=True)
    g.add(cyl(0.12, 0.12, 0.06, 8, z0=-0.08), band, M)
    g.add(box(0.36, 0.13, 0.37, 0.045), mat, M @ TR((0, 0, 0.2)), smooth=True)
    for bx, L, curl in ((-0.135, 0.25, 30), (-0.045, 0.33, 22), (0.045, 0.36, 13), (0.135, 0.33, 6)):
        sp = radians(bx / 0.135 * 7.0)
        p = Vector((bx, 0, 0.36))
        path = [p.copy()]
        a = radians(curl * 0.4)
        d = Vector((0, 0, 1))
        for fr in (0.42, 0.32, 0.26):
            d = Vector((sin(sp) * cos(a), -sin(a), cos(sp) * cos(a)))
            p = p + d * (L * fr)
            path.append(p.copy())
            a += radians(curl)
        path.append(p + d * 0.02)
        g.add(sweep(path, [0.043, 0.04, 0.036, 0.031, 0.017], 6, up=(0, 1, 0)), mat, M, smooth=True)
    th = [(0.13, -0.03, 0.07), (0.25, -0.07, 0.17), (0.31, -0.10, 0.28), (0.325, -0.12, 0.37),
          (0.325, -0.125, 0.39)]
    g.add(sweep(th, [0.055, 0.048, 0.04, 0.034, 0.018], 6, up=(0, 1, 0)), mat, M, smooth=True)


def p_head(g, M, mat=SILBER, crown=GOLD):
    """Archaischer Koenigskopf mit Polos und Keilbart; Mitte im Ursprung, Gesicht nach -Y."""
    dirs, faces = ico(2)
    verts = []
    for x, y, z in dirs:
        if z < 0:
            f = 1.0 - 0.32 * z * z
            x *= f
            y = y * f - 0.06 * z * z
        if y < -0.55:
            y = -0.55 + (y + 0.55) * 0.75
        verts.append((x * 0.30, y * 0.37, z * 0.40))
    g.add((verts, faces), mat, M, smooth=True)
    g.add(cyl(0.16, 0.17, 0.32, 8, z0=-0.64), mat, M, smooth=True)
    g.add(taper_box(0.09, 0.11, 0.05, 0.035, 0.21, 0, 0.035), mat, M @ TR((0, -0.31, -0.13)))
    g.add(box(0.42, 0.07, 0.055, 0.018), mat, M @ TR((0, -0.275, 0.1)))
    b0 = ico(0)
    for sx in (-1, 1):
        g.add(b0, mat, M @ TR((sx * 0.11, -0.285, 0.035)) @ SC(0.06, 0.03, 0.032), smooth=True)
        g.add(b0, mat, M @ TR((sx * 0.295, 0.03, 0.0)) @ SC(0.03, 0.06, 0.09), smooth=True)
    g.add(b0, mat, M @ TR((0, -0.29, -0.2)) @ SC(0.085, 0.035, 0.028), smooth=True)
    g.add(taper_box(0.2, 0.1, 0.1, 0.05, 0.26, 0, -0.03), mat, M @ TR((0, -0.24, -0.26)) @ RX(pi))
    prof = [(0, 0.2), (0.265, 0.2), (0.3, 0.26), (0.315, 0.5), (0.275, 0.54), (0, 0.54)]
    g.add(lathe(prof, 10), crown, M @ SC(1.0, 1.12, 1.0))
    g.add(gem(6), KRIST, M @ TR((0, -0.345, 0.38)) @ RX(pi / 2) @ SC(0.05, 0.05, 0.035))


def p_sundisc(g, M, R=0.72):
    """Uralte Sonnenscheibe mit Strahlenkranz; Achse = lokales Z, Schauseite +Z."""
    k = R / 0.72
    n = 16
    prof = [(0, 0.07), (0.1, 0.06), (0.13, 0.03), (0.42, 0.025), (0.45, 0.05), (0.6, 0.05), (0.63, 0.022),
            (0.72, 0.022), (0.72, -0.02), (0, -0.02)]
    prof = [(r * k, z * k) for r, z in prof]
    mats = [BRONZE] * n * 2 + [GOLD] * n * 7
    g.add(lathe(prof, n), mats, M, smooth=True)
    for i in range(12):
        a = 2 * pi * i / 12
        ln = (0.17 if i % 2 == 0 else 0.1) * k
        v, f = taper_box(0.03 * k, 0.17 * k, 0.012 * k, 0.012 * k, ln)
        g.add((v, f[1:]), GOLD, M @ RZ(a) @ TR((0.71 * k, 0, 0)) @ RY(pi / 2), closed=False)
    g.add(gem(6), KRIST, M @ TR((0, 0, 0.07 * k)) @ SC(0.07 * k, 0.07 * k, 0.05 * k))


def p_pick(g, M, L=0.9):
    """Spitzhacke: Stiel entlang +Z, Kopf oben quer in X."""
    g.add(cyl(0.017, 0.021, L, 6), EICHE, M)
    xs = (-0.27, -0.2, -0.1, 0.0, 0.1, 0.2, 0.27)
    path = [(x, 0, L - 0.035 - 0.55 * x * x) for x in xs]
    g.add(sweep(path, [0.005, 0.012, 0.019, 0.024, 0.019, 0.012, 0.005], 4, up=(0, 1, 0)), EISEN, M)
    g.add(box(0.06, 0.056, 0.07, 0.008), EISEN, M @ TR((0, 0, L - 0.035)))


# --------------------------------------------------------------------------- 1 Goldhort
HX = 4.75      # halbe Breite
HYB = 1.9      # hintere Kante der Goldflaeche (steckt in der Saeulenwand)
NYC = -0.35    # Mitte der Nestmulde in Y  ->  Mulde y = -1.65 .. 0.95, x = -1.7 .. 1.7
NEST_Z = 0.9


def hort_yf(x):
    s = clamp((abs(x) - 2.3) / 2.45)
    return -2.25 + 0.05 * (1.0 + sin(2.9 * x + 0.6)) + 2.6 * s ** 1.7


def hort_wall(x):
    e = sst(0.0, 1.0, (HX - abs(x)) / 1.2) ** 0.6
    return (1.95 + 1.55 * exp(-((x + 2.95) / 1.2) ** 2) + 1.1 * exp(-((x - 2.75) / 1.15) ** 2)) * e


def hort_h(x, y):
    """Hoehe der Goldhalde. Mulde: Boden exakt z = 0.9, nach -Y offen."""
    if abs(x) >= HX:
        return 0.0
    yf = hort_yf(x)
    if y <= yf:
        return 0.0
    t = min((y - yf) / (HYB - yf), 1.0)
    h0 = hort_wall(x) * t ** 0.8
    h0 += (0.09 * sin(1.7 * x + 0.9 * y + 1.0) * sin(2.3 * y - 0.6 * x + 2.0)
           + 0.05 * sin(4.1 * x + 1.3) * sin(3.7 * y + 0.4)) * min(1.0, h0 / 0.5)
    yn = (y - NYC) / 1.3
    d = ((abs(x) / 1.7) ** 3 + abs(yn) ** 3) ** (1.0 / 3.0)
    rim = 0.34 * sst(-0.7, -0.1, yn)
    if d < 0.82:
        m = NEST_Z
    elif d < 1.0:
        m = NEST_Z + rim * sst(0.82, 1.0, d)
    else:
        m = NEST_Z + rim - 2.3 * (d - 1.0)
    if d < 1.0:
        h = m
    else:
        h = m + (max(h0, m) - m) * sst(1.0, 1.3, d)
    h = min(h, (y - yf) * 2.1)
    return max(h, 0.0)


def _hexseg(r, z0, z1, ph, c=0.03, tilt=(0.0, 0.0)):
    verts = []
    for rr, z, tl in ((r, z0, 0.0), (r, z1 - c, 1.0), (r - c * 1.2, z1, 1.0)):
        for k in range(6):
            a = ph + k * pi / 3
            x = rr * cos(a)
            y = rr * sin(a)
            verts.append((x, y, z + tl * (tilt[0] * x + tilt[1] * y)))
    faces = []
    for b in (0, 6):
        for k in range(6):
            faces.append((b + k, b + (k + 1) % 6, b + 6 + (k + 1) % 6, b + 6 + k))
    faces.append((12, 13, 14, 15, 16, 17))
    return verts, faces


def _column(g, rng, x, y, h, r):
    z = 0.0
    while z < h - 1e-4:
        z1 = z + rng.r(0.8, 1.7)
        last = z1 > h - 0.55
        if last:
            z1 = h
        tilt = (rng.s1() * 0.16, rng.s1() * 0.16) if (last and rng.u() < 0.45) else (0.0, 0.0)
        M = TR((x + rng.s1() * 0.012, y + rng.s1() * 0.012, 0))
        g.add(_hexseg(r * rng.r(0.965, 1.0), z, z1, pi / 2 + rng.s1() * 0.05, 0.03, tilt), FELS, M, closed=False)
        z = z1


def _col_profile(x):
    return (3.5 + 1.45 * exp(-((x + 0.7) / 1.45) ** 2) + 0.75 * exp(-((x - 3.35) / 0.6) ** 2)
            - 0.6 * sst(3.9, 4.7, abs(x)))


def build_goldhort(link=True):
    g = Geo('Goldhort')
    rng = Rng(11)

    # --- Basaltsaeulen: Silhouette zuerst (Orgelpfeifen, hoechste links der Mitte)
    r = 0.27
    s = r * sqrt(3.0)
    back = {}
    for k in range(20):
        x = (k - 9.5) * s
        h = max(_col_profile(x) + rng.r(-0.22, 0.22), hort_wall(x) + 0.55)
        h = min(h, 4.9)
        back[k] = h
        _column(g, rng, x, 1.965, h, r)
    for k in range(19):
        x = (k - 9.0) * s
        h = min(back[k], back[k + 1]) - rng.r(0.4, 1.2)
        if h < hort_h(x, 1.33) + 0.18:
            continue
        _column(g, rng, x, 1.56, h, r)
    for k in range(20):
        x = (k - 9.5) * s
        if abs(x) < 2.45 or rng.u() < 0.35:
            continue
        gh = hort_h(x, 0.95)
        h = gh + rng.r(0.25, 0.95)
        _column(g, rng, x, 1.17, min(h, 3.3), r)

    # --- Goldhalde als modellierte Flaeche
    NU, NV = 76, 30
    verts = []
    for i in range(NU + 1):
        x = -HX + 2 * HX * i / NU
        yf = hort_yf(x)
        for j in range(NV + 1):
            y = yf + (HYB - yf) * j / NV
            verts.append((x, y, hort_h(x, y) if (0 < i < NU and j > 0) else 0.0))
    faces = []
    for i in range(NU):
        for j in range(NV):
            a = i * (NV + 1) + j
            faces.append((a, a + NV + 1, a + NV + 2, a + 1))
    g.add((verts, faces), GOLD, smooth=True, closed=False)

    def on(x, y, dz=0.0):
        return Vector((x, y, hort_h(x, y) + dz))

    def P(x, y, dz=0.0, rot=(0, 0, 0), sc=1.0):
        return TR(on(x, y, dz), rot) @ SC(sc)

    # --- grosse Formen: Sonnenscheibe, Statuenhand, Koenigskopf, Feldzeichen
    p_sundisc(g, frame(on(-3.05, 1.0, 0.5), (0.0, -0.88, 0.47), (1, 0, 0)) @ RZ(0.2))
    HM = P(-3.75, -0.2, 0.12, (radians(-10), radians(9), radians(22)), 1.5)
    p_hand(g, HM)
    p_crown(g, HM @ TR((0.3, -0.11, 0.3)) @ Euler((radians(20), radians(-35), 0)).to_matrix().to_4x4()
            @ SC(1 / 1.5), 0.105, 0.05)
    p_head(g, P(3.25, -0.4, 0.2, (radians(-55), radians(24), radians(-16)), 1.3))
    p_hand(g, P(2.35, -1.45, 0.08, (radians(78), radians(-8), radians(200)), 0.8), SILBER, GOLD)
    p_head(g, P(-2.2, 0.55, 0.12, (radians(-12), radians(-14), radians(15)), 0.62), BRONZE, GOLD)
    p_standard(g, P(3.85, 0.85, -0.25, (radians(-6), radians(8), radians(-8))), 1.95)
    p_spear(g, P(-3.85, 1.05, -0.3, (radians(-5), radians(-10), 0)), 1.9, EISEN, True)
    p_spear(g, P(-2.5, 1.2, -0.3, (radians(8), radians(11), radians(40))), 1.85, BRONZE, False)
    p_spear(g, P(1.2, 1.4, -0.3, (radians(4), radians(14), 0)), 2.3, EISEN, False)

    # --- Truhen
    CM = P(-2.55, -1.2, -0.04, (radians(-10), radians(6), radians(-22)))
    p_chest(g, CM, 0.8, 0.5, 0.36, radians(105), True, SCHIFF)
    g.add(lathe([(0.33, 0.0), (0.24, 0.07), (0.1, 0.11), (0, 0.12)], 8), GOLD,
          CM @ TR((0, 0, 0.3)) @ SC(1.0, 0.62, 1.0), smooth=True, closed=False)
    for i in range(9):
        a = i * 2.4
        rr = 0.07 + 0.2 * rng.u()
        p_coin(g, CM @ TR((rr * cos(a), rr * sin(a) * 0.6, 0.39 - rr * 0.3)) @
               Euler((rng.s1() * 0.5, rng.s1() * 0.5, a)).to_matrix().to_4x4(), 0.06, 0.014, coin_mat(rng))
    p_gem(g, CM @ TR((0.16, -0.05, 0.42)) @ RX(0.5), 0.05)
    p_gem(g, CM @ TR((-0.2, 0.04, 0.41)) @ RX(-0.6), 0.04)
    p_chest(g, P(2.45, 0.8, -0.08, (radians(14), radians(-12), radians(28))), 0.85, 0.52, 0.38, 0.0, False, EICHE)
    p_chest(g, P(-4.3, -0.55, -0.12, (radians(-18), radians(-10), radians(60))), 0.6, 0.4, 0.3, radians(18),
            False, SCHIFF)
    p_chest(g, P(3.95, -0.3, -0.1, (radians(-8), radians(20), radians(-50))), 0.6, 0.4, 0.3, 0.0, False, EICHE)

    # --- Schalen, Kelche, Urnen, Schilde, Barren
    BM = P(2.3, -0.85, 0.0, (radians(-14), radians(-8), 0))
    p_bowl(g, BM, 0.36, 0.2, SILBER)
    for i in range(6):
        a = i * 1.9
        p_coin(g, BM @ TR((0.14 * cos(a), 0.14 * sin(a), 0.07 + 0.012 * i)) @
               Euler((rng.s1() * 0.4, rng.s1() * 0.4, a)).to_matrix().to_4x4(), 0.058, 0.014, coin_mat(rng))
    p_bowl(g, P(-2.15, -0.5, 0.02, (radians(20), radians(14), 0)), 0.27, 0.15, BRONZE, 10)
    p_bowl(g, P(-0.9, 1.25, 0.0, (radians(-22), radians(6), 0)), 0.3, 0.16, GOLD, 10)
    p_goblet(g, P(-3.35, -1.2, 0.05, (radians(95), 0, radians(40))), 0.085, 0.24, SILBER)
    p_goblet(g, P(3.1, -1.25, -0.01, (radians(-8), radians(6), 0)), 0.085, 0.24, GOLD)
    p_goblet(g, P(2.05, 0.3, 0.04, (radians(80), radians(10), radians(-70))), 0.08, 0.22, BRONZE)
    p_goblet(g, P(-4.4, 0.6, 0.0, (radians(6), radians(-9), 0)), 0.085, 0.24, GOLD)
    p_urn(g, P(-4.15, 0.2, -0.06, (radians(-6), radians(-10), 0)), 0.2, 0.52, SILBER)
    p_urn(g, P(-3.1, -0.85, 0.12, (radians(84), radians(0), radians(-35))), 0.2, 0.5, BRONZE)
    p_urn(g, P(4.25, 0.25, -0.05, (radians(8), radians(8), 0)), 0.19, 0.48, GOLD)
    p_urn(g, P(1.5, 1.35, -0.05, (radians(-10), radians(-6), radians(30))), 0.21, 0.55, BRONZE)
    p_urn(g, P(-1.6, 1.4, -0.04, (radians(-5), radians(8), 0)), 0.17, 0.45, SILBER, 10, False)
    p_shield(g, P(-2.3, -0.1, 0.16, (radians(-52), radians(18), radians(-20))), 0.4)
    p_shield(g, P(3.6, 0.95, 0.2, (radians(-48), radians(-12), radians(15))), 0.36, SILBER, GOLD, BRONZE)
    p_shield(g, P(0.35, 1.38, 0.2, (radians(-62), radians(4), 0)), 0.33, GOLD, BRONZE, SILBER)
    for bx, by, rz, mt in ((-3.9, -0.85, 0.4, GOLD), (-3.72, -0.9, 0.5, GOLD), (-3.82, -0.87, 1.9, SILBER),
                           (3.35, -1.05, -0.3, GOLD), (3.5, -0.98, -0.2, GOLD), (3.42, -1.0, 1.2, GOLD),
                           (2.1, 1.3, 0.2, SILBER), (-1.95, -1.75, 1.1, GOLD)):
        lift = 0.05 if abs(rz) > 1.0 else 0.0
        p_ingot(g, P(bx, by, lift, (rng.s1() * 0.15, rng.s1() * 0.15, rz)), mt)

    # --- Schwerter, Kronen
    for sx, sy, rx_, ry_, L, bl, hl in ((-4.05, 0.3, 18, -14, 1.05, SILBER, GOLD), (-2.3, 0.2, -10, 22, 1.15, EISEN, BRONZE),
                                        (-3.3, 0.45, 25, 6, 0.95, SILBER, BRONZE), (3.9, 0.3, 12, 16, 1.1, SILBER, GOLD),
                                        (2.2, 1.25, -14, -20, 1.2, EISEN, GOLD), (2.75, -1.05, 30, -8, 0.9, SILBER, BRONZE),
                                        (-0.4, 1.42, 8, -12, 1.25, SILBER, GOLD), (4.3, -0.15, -20, 24, 0.9, EISEN, BRONZE)):
        p_sword(g, P(sx, sy, -0.32, (radians(rx_), radians(ry_), rng.r(0, 3.0))), L, bl, hl)
    p_sword(g, P(-2.9, -1.55, 0.03, (radians(88), 0, radians(70))), 1.0, SILBER, GOLD)
    p_crown(g, P(2.9, -0.95, 0.0, (radians(-20), radians(12), 0)), 0.115, 0.05)
    p_crown(g, P(-1.95, -1.25, 0.01, (radians(-28), radians(-14), 1.0)), 0.11, 0.05, 8)
    p_crown(g, P(0.75, 1.3, 0.02, (radians(-30), radians(8), 0.5)), 0.12, 0.055, 6, SILBER)
    p_crown(g, P(-3.6, 0.95, 0.03, (radians(-25), radians(-20), 2.0)), 0.11, 0.05, 6)
    p_crown(g, P(4.0, -0.75, 0.02, (radians(-35), radians(20), 0.2)), 0.1, 0.045, 8, SILBER)

    # --- herabgestuerzte Saeulenstuecke
    g.add(cyl(0.25, 0.25, 0.9, 6), FELS, P(4.3, -0.55, 0.1, (radians(80), radians(20), radians(-30))))
    g.add(cyl(0.24, 0.24, 0.7, 6), FELS, P(-4.2, 0.5, 0.05, (radians(-70), radians(-15), radians(20))))
    g.add(cyl(0.22, 0.22, 0.6, 6), FELS, P(1.95, -1.75, 0.02, (radians(84), 0, radians(65))))

    # --- Edelsteine
    for i in range(34):
        x = rng.r(-4.4, 4.4)
        yf = hort_yf(x)
        y = yf + (1.45 - yf) * rng.r(0.05, 0.98)
        if hort_h(x, y) < 0.05:
            continue
        sz = rng.r(0.035, 0.075)
        p_gem(g, P(x, y, sz * 0.25, (rng.s1() * 0.9, rng.s1() * 0.9, rng.r(0, 6.28))), sz, i % 3 != 0)

    # --- Muenzen: auf der Halde, am Muldenrand, lose vor dem Fuss
    def samp(rg):
        x = rg.r(-4.55, 4.55)
        yf = hort_yf(x)
        return x, yf + (1.6 - yf) * (0.015 + 0.97 * rg.u() ** 1.2)

    scatter_coins(g, rng, 480, samp, hort_h)

    def samp_rim(rg):
        a = rg.r(-0.35, pi + 0.35)
        d = rg.r(0.9, 1.12)
        return 1.7 * d * cos(a), NYC + 1.3 * d * sin(a)

    scatter_coins(g, rng, 70, samp_rim, hort_h)
    for sx, sy, cnt in ((-1.85, -0.7, 5), (1.9, 0.1, 4), (-1.2, 1.0, 6), (1.4, -1.5, 3), (-0.2, 1.05, 4)):
        base = on(sx, sy, 0.0)
        for i in range(cnt):
            p_coin(g, TR(base + Vector((rng.s1() * 0.008, rng.s1() * 0.008, i * 0.0145)), (0, 0, rng.r(0, 1))),
                   0.062, 0.014, GOLD)
    n = 0
    while n < 46:
        x = rng.r(-4.6, 4.6)
        y = rng.r(-2.2, 0.3)
        if y > hort_yf(x) - 0.03 or y < hort_yf(x) - 0.5:
            continue
        p_coin(g, TR((x, y, 0.0), (0, 0, rng.r(0, 1))), rng.r(0.05, 0.068), 0.014, coin_mat(rng))
        n += 1
    return g.finish(link)


# --------------------------------------------------------------------------- 2 Grubenfeuer
def _leaf_pt(s, a):
    """Blattfoermige Feuerschale: s = Stiel(-1) .. Spitze(+1) entlang X, a = quer (-1 .. 1)."""
    w = 0.264 * max(1.0 - s, 0.0) ** 0.8 * max(1.0 + s, 0.0) ** 0.55
    zs = 1.55 - 0.27 * max(1.0 - s * s, 0.0) ** 0.6
    return Vector((0.45 * s + 0.07 * a * a * (1.0 - s * s), a * w, zs + (1.55 - zs) * abs(a) ** 2.0))


def _helmet(g, M, hollow=False):
    """Elbischer Grubenhelm: nach hinten gezogene Spitze, Kamm, Stirnreif."""
    def dfm(p):
        x, y, z = p
        y = y * 1.12 + 0.09 * (max(z, 0.0) / 0.225) ** 2.2
        return (x * 0.92, y, z)

    prof = [(0.118, 0.0), (0.125, 0.02), (0.122, 0.07), (0.105, 0.13), (0.07, 0.185), (0.03, 0.215), (0, 0.225)]
    if hollow:
        prof = prof + [(0, 0.205), (0.06, 0.175), (0.098, 0.115), (0.106, 0.0)]
        v, f = lathe(prof, 10, loop=True)
    else:
        v, f = lathe([(0, 0.0)] + prof, 10)
    g.add(([dfm(p) for p in v], f), BRONZE, M, smooth=True)
    v, f = lathe([(0.12, 0.0), (0.13, 0.0), (0.13, 0.028), (0.12, 0.028)], 10, loop=True)
    g.add(([dfm(p) for p in v], f), EISEN, M)
    path = [dfm((0, -r, z)) for r, z in prof[1:6]] + [dfm((0, 0, 0.228))] + \
           [dfm((0, r, z)) for r, z in reversed(prof[2:6])]
    g.add(sweep(path, [(0.006, 0.014)] * len(path), 4, up=(1, 0, 0)), EISEN, M)
    g.add(leaf_plate(0.07, 0.04), SILBER, M @ TR((0, -0.139, 0.05)) @ RY(-pi / 2 + 0.1))


def build_grubenfeuer(link=True):
    g = Geo('Grubenfeuer')
    rng = Rng(23)
    legs = (radians(90), radians(210), radians(330))

    # --- Dreibein: Eichenbeine mit Eisenschuhen, Eisenreif, Bund mit Seil
    lr = ((0.58, 0.012), (0.47, 0.25), (0.36, 0.5), (0.25, 0.75), (0.15, 0.95), (0.092, 1.08), (0.078, 1.19))
    for a in legs:
        path = [Vector((r * cos(a), r * sin(a), z)) for r, z in lr]
        g.add(sweep(path, [0.036, 0.035, 0.034, 0.032, 0.03, 0.028, 0.026], 6), EICHE, smooth=True)
        d = (path[1] - path[0]).normalized()
        g.add(cyl(0.03, 0.047, 0.12, 6), EISEN, frame(path[0] - d * 0.004, d))
        g.add(cyl(0.05, 0.05, 0.03, 6), EISEN, frame(path[0] + d * 0.11, d))
    g.add(torus(0.375, 0.014, 20, 4), EISEN, TR((0, 0, 0.5)), smooth=True)
    for z in (0.99, 1.1):
        g.add(lathe([(0.112, z), (0.124, z), (0.124, z + 0.045), (0.112, z + 0.045)], 10, loop=True), EISEN)
    g.add(lathe([(0.108, 1.035), (0.12, 1.046), (0.111, 1.057), (0.12, 1.068), (0.111, 1.079), (0.12, 1.09),
                 (0.108, 1.1)], 10), SEIL, smooth=True, closed=False)

    # --- geschmiedete Traeger vom Bund zur Schale
    targets = ((legs[0], 0.0, 0.7), (legs[1], -0.55, -0.7), (legs[2], 0.5, -0.7), (pi, -0.97, 0.0))
    for a, s, aa in targets:
        p0 = Vector((0.075 * cos(a), 0.075 * sin(a), 1.16))
        p2 = _leaf_pt(s, aa) + Vector((0, 0, -0.008))
        p1 = Vector((p0.x * 1.3, p0.y * 1.3, p2.z - 0.05))
        path = [p0 * (1 - t) ** 2 + p1 * (2 * t * (1 - t)) + p2 * t ** 2 for t in (0, 0.25, 0.5, 0.75, 1.0)]
        g.add(sweep(path, [0.017, 0.015, 0.014, 0.013, 0.012], 4), EISEN, smooth=True)

    # --- blattfoermige Feuerschale: Blech, Mittelrippe, Adern, Rand, eingerollte Spitze
    NS, NA = 10, 4
    top = []
    for i in range(NS + 1):
        s = -0.93 + 1.86 * i / NS
        for j in range(NA + 1):
            top.append(_leaf_pt(s, -0.72 + 1.44 * j / NA))
    nv = len(top)
    verts = [tuple(p) for p in top] + [(p.x, p.y, p.z - 0.008) for p in top]
    faces = []
    for i in range(NS):
        for j in range(NA):
            a = i * (NA + 1) + j
            faces.append((a, a + NA + 1, a + NA + 2, a + 1))
            faces.append((nv + a + 1, nv + a + NA + 2, nv + a + NA + 1, nv + a))
    g.add((verts, faces), EISEN, smooth=True, closed=False)
    for sgn in (-1, 1):
        path = [_leaf_pt(-1 + 2 * i / 14, sgn) for i in range(15)]
        g.add(sweep(path, 0.014, 4, up=(0, 0, 1)), EISEN, smooth=True)
    path = [_leaf_pt(-1 + 2 * i / 10, 0.0) + Vector((0, 0, -0.006)) for i in range(11)]
    g.add(sweep(path, 0.016, 4, up=(0, 1, 0)), EISEN, smooth=True)
    for s in (-0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75):
        path = [_leaf_pt(s, -1 + 2 * i / 8) for i in range(9)]
        g.add(sweep(path, 0.0095, 4, up=(1, 0, 0)), EISEN, smooth=True)
    tip = [(0.45, 0, 1.55), (0.53, 0, 1.585), (0.59, 0, 1.65), (0.6, 0, 1.72), (0.565, 0, 1.765), (0.53, 0, 1.75)]
    g.add(sweep(tip, [0.015, 0.014, 0.012, 0.01, 0.008, 0.005], 4, up=(0, 1, 0)), EISEN, smooth=True)

    # --- Glut
    for i in range(20):
        s = rng.r(-0.72, 0.72)
        a = rng.r(-0.62, 0.62)
        p = _leaf_pt(s, a * 0.8)
        sz = rng.r(0.036, 0.062)
        up = 0.085 * (1 - s * s) * (1 - a * a) * rng.r(0.3, 1.0) + (0.05 if i < 4 else 0.0)
        v, f, _ = rock(rng, 1 if i % 3 == 0 else 0, 0.3, 4)
        M = TR((p.x, p.y, p.z + sz * 0.55 + up), (rng.r(0, 3), rng.r(0, 3), rng.r(0, 3))) @ SC(sz, sz, sz * 0.8)
        g.add((v, f), FELS if i % 7 == 5 else GLUT, M)

    # --- Blattstiel als Glockengalgen, zwei Schmiedeblaetter
    st = [(-0.45, 1.55), (-0.52, 1.61), (-0.555, 1.73), (-0.53, 1.9), (-0.47, 2.05), (-0.44, 2.17), (-0.46, 2.25),
          (-0.52, 2.283), (-0.585, 2.26), (-0.615, 2.2), (-0.6, 2.14), (-0.575, 2.13)]
    path = [(x, 0, z) for x, z in st]
    rad = [0.024, 0.023, 0.022, 0.021, 0.02, 0.019, 0.018, 0.017, 0.016, 0.014, 0.012, 0.008]
    g.add(sweep(path, rad, 6, up=(0, 1, 0)), EISEN, smooth=True)
    g.add(leaf_plate(0.2, 0.085), EISEN, TR((-0.53, 0.0, 1.88), (radians(25), radians(-38), radians(55))))
    g.add(leaf_plate(0.16, 0.07), EISEN, TR((-0.455, 0.0, 2.1), (radians(-20), radians(-30), radians(-62))))
    g.add(leaf_plate(0.13, 0.06), EISEN, TR((-0.54, 0.0, 1.68), (radians(-15), radians(-20), radians(-120))))

    # --- Seil, Bronzeglocke, Kloeppel, Zugseil mit Knoten
    bx = -0.6
    rope = [(bx, 0, 2.15), (bx - 0.004, 0.004, 1.95), (bx + 0.003, -0.003, 1.7), (bx, 0, 1.47)]
    g.add(sweep(rope, 0.009, 5), SEIL, smooth=True)
    g.add(torus(0.02, 0.006, 8, 3), SEIL, TR((bx, 0, 2.13)) @ RX(pi / 2))
    bell = [(0, 0.0), (0.018, 0.0), (0.03, -0.02), (0.037, -0.08), (0.05, -0.14), (0.066, -0.17), (0.058, -0.17),
            (0.042, -0.13), (0.028, -0.07), (0, -0.035)]
    BMt = TR((bx, 0, 1.44), (radians(5), radians(-4), 0))
    g.add(lathe(bell, 10), BRONZE, BMt, smooth=True)
    g.add(cyl(0.012, 0.012, 0.035, 6, z0=0.0), BRONZE, BMt)
    g.add(ico(0), EISEN, BMt @ TR((0, 0, -0.165)) @ SC(0.017))
    cord = [(bx, 0, 1.3), (bx + 0.006, 0.004, 1.15), (bx - 0.005, -0.006, 0.98), (bx + 0.002, 0.003, 0.84)]
    g.add(sweep(cord, 0.0065, 4), SEIL, smooth=True)
    g.add(ico(0), SEIL, TR((bx + 0.002, 0.003, 0.83)) @ SC(0.017))
    g.add(cyl(0.022, 0.01, 0.07, 5, z0=-0.07), SEIL, TR((bx + 0.002, 0.003, 0.82)))

    # --- Helme und Hacken der Vermissten am Fuss
    F = Vector((-0.13, -0.6, 0.0))
    u = (Vector((-0.127, -0.36, 0.5)) - F).normalized()
    p_pick(g, frame(F, u, (1, 0, 0)), 0.92)
    G = Vector((0.5, 0.135, 0.04))
    u2 = (Vector((0.357, 0.096, 0.5)) - G).normalized()
    E = G + u2 * 0.8
    p_pick(g, frame(E, -u2, u2.cross(Vector((0, 0, 1)))), 0.8)
    _helmet(g, frame(E - u2 * 0.19, u2 + Vector((0.1, -0.12, 0.0)), (1, 0.4, 0)), False)
    _helmet(g, TR((0.15, -0.5, 0.0), (0, 0, radians(25))), False)
    _helmet(g, TR((-0.47, 0.14, 0.108), (radians(96), radians(8), radians(150))), True)
    for i in range(2):  # aufgeschossenes Seil
        g.add(torus(0.1 - 0.012 * i, 0.012, 10, 4), SEIL, TR((-0.28, 0.42, 0.012 + 0.02 * i), (0.05 * i, 0, i)),
              smooth=True)
    return g.finish(link)


# --------------------------------------------------------------------------- 3 Stollentor
def _lintel_top(x):
    return 3.10 + 0.20 * exp(-(x / 0.55) ** 2) + 0.10 * (abs(x) / 2.0) ** 3


def _chain(g, p0, p1, sag, pitch=0.17, wr=0.016, lw=0.05):
    p0 = Vector(p0)
    p1 = Vector(p1)
    n = max(2, int(round((p1 - p0).length * 1.04 / pitch)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(p0.lerp(p1, t) + Vector((0, 0, -sag * 4 * t * (1 - t))))
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        d = b - a
        hl = d.length * 0.5 + wr * 1.7
        M = frame((a + b) * 0.5, d, (0, 1, 0) if i % 2 else d.cross(Vector((0, 1, 0))))
        loop = [(0, 0, hl), (lw, 0, hl * 0.5), (lw, 0, -hl * 0.5), (0, 0, -hl), (-lw, 0, -hl * 0.5), (-lw, 0, hl * 0.5)]
        g.add(sweep(loop, wr, 4, closed=True, up=(0, 1, 0)), EISEN, M, smooth=True)


def _rivet(g, x, y, z, r=0.017):
    g.add(cyl(r, r * 0.55, 0.012, 5, cap0=False), EISEN, TR((x, y, z)) @ RX(pi / 2), closed=False)


def build_stollentor(link=True):
    g = Geo('Stollentor')
    rng = Rng(37)

    # --- Rahmen: schwere Eichenstempel und geschwungener Sturz (Silhouette)
    for sx in (-1, 1):
        g.add(box(0.44, 0.4, 2.85, 0.035), EICHE, TR((sx * 1.765, 0, 1.425)))
        for z in (0.17, 2.6):
            g.add(box(0.47, 0.43, 0.11, 0.012), EISEN, TR((sx * 1.765, 0, z)))
            for dx in (-0.13, 0.13):
                _rivet(g, sx * 1.765 + dx, -0.215, z)
        # geschnitzte Ranke am Stempel
        path = [(sx * (1.765 + 0.07 * sin(4.4 * z + 0.4)), -0.2, z) for z in [0.36 + 2.1 * i / 22 for i in range(23)]]
        hw = [0.018 * sin(pi * (i + 0.6) / 23.2) ** 0.4 for i in range(23)]
        g.add(ridge(path, (0, -1, 0), hw, 0.014), EICHE, closed=False)
        for i in (3, 8, 13, 18):
            p = Vector(path[i])
            side = 1 if (i // 5) % 2 == 0 else -1
            g.add(relief_leaf(p, (side * 0.8, 0, 0.6), (0, -1, 0), 0.12, 0.055, 0.014), EICHE, closed=False)
    c = 0.03
    rings = []
    for i in range(17):
        x = -2.0 + 4.0 * i / 16
        zt = _lintel_top(x)
        rings.append([(x, -0.23 + c, 2.85), (x, 0.23 - c, 2.85), (x, 0.23, 2.85 + c), (x, 0.23, zt - c),
                      (x, 0.23 - c, zt), (x, -0.23 + c, zt), (x, -0.23, zt - c), (x, -0.23, 2.85 + c)])
    g.add(loft(rings), EICHE)

    # --- elbische Schnitzerei am Sturz: zwei Ranken, Blaetter, Silberscheibe mit Stein
    for sx in (-1, 1):
        path = []
        for i in range(31):
            x = 0.17 + 1.68 * i / 30
            amp = 0.06 * (1.0 - 0.35 * i / 30)
            path.append((sx * x, -0.23, 2.975 + amp * sin(5.6 * (x - 0.17))))
        hw = [0.02 * (1.0 - 0.6 * i / 30) for i in range(31)]
        g.add(ridge(path, (0, -1, 0), hw, 0.014), EICHE, closed=False)
        for i in (5, 10, 15, 20, 25, 29):
            p = Vector(path[i])
            x = 0.17 + 1.68 * i / 30
            up = 1.0 if cos(5.6 * (x - 0.17)) < 0 else -1.0
            if i == 29:
                up = 0.25
            g.add(relief_leaf(p, (sx * 0.75, 0, up * 0.7), (0, -1, 0), 0.11, 0.05, 0.013), EICHE, closed=False)
    MM = TR((0, -0.23, 3.07)) @ RX(pi / 2)
    g.add(lathe([(0.135, 0.0), (0.125, 0.014), (0.095, 0.014), (0.085, 0.007), (0.04, 0.012), (0, 0.012)], 12),
          SILBER, MM, closed=False)
    g.add(gem(6), KRIST, MM @ TR((0, 0, 0.008)) @ SC(0.04, 0.04, 0.012))
    for k in range(8):
        a = 2 * pi * k / 8
        g.add(relief_leaf((0.05 * cos(a), -0.2425, 3.07 + 0.05 * sin(a)), (cos(a), 0, sin(a)), (0, -1, 0),
                          0.045, 0.022, 0.005), SILBER, closed=False)

    # --- Torblatt: helle Bohlen, Eichenriegel, Eisenbaender
    ws = [rng.r(0.8, 1.25) for _ in range(8)]
    tot = sum(ws)
    x = -1.545
    for w in ws:
        w = w * 3.09 / tot
        h = 2.845 - rng.r(0.0, 0.02)
        g.add(box(w - 0.014, 0.12, h, 0.012), SCHIFF,
              TR((x + w / 2, 0.04 + rng.s1() * 0.006, h / 2), (0, 0, rng.s1() * 0.006)))
        x += w
    g.add(box(3.09, 0.16, 0.1, 0.012), EISEN, TR((0, 0.04, 0.05)))
    for z in (0.95, 1.95):
        g.add(box(3.09, 0.08, 0.2, 0.02), EICHE, TR((0, -0.06, z)))
        for cx in (-1.25, -0.45, 0.45, 1.25):
            g.add(box(0.09, 0.096, 0.216), EISEN, TR((cx, -0.067, z)))
            for dz in (-0.06, 0.06):
                _rivet(g, cx, -0.115, z + dz, 0.015)
    strap = [(-1.5, 0.0), (-1.4, 0.065), (1.4, 0.065), (1.5, 0.0), (1.4, -0.065), (-1.4, -0.065)]
    for z in (0.42, 1.45, 2.48):
        g.add(plate(strap, 0.02), EISEN, TR((0, -0.03, z)))
        for i in range(8):
            _rivet(g, -1.33 + 2.66 * i / 7, -0.04, z)
    # elbische Bogenzwickel unter dem Sturz
    for sx in (-1, 1):
        poly = [(sx * 1.545, 2.85), (sx * 1.545, 2.15), (sx * 1.5, 2.15)]
        for i in range(1, 7):
            t = i / 6 * pi / 2
            poly.append((sx * (1.5 - 0.62 * sin(t)), 2.15 + 0.64 * (1 - cos(t))))
        poly.append((sx * 0.88, 2.85))
        g.add(plate(poly, 0.07), EICHE, TR((0, -0.055, 0)))
    # Rueckseite: Riegel und Strebe
    for z in (0.7, 2.2):
        g.add(box(3.09, 0.1, 0.18, 0.02), EICHE, TR((0, 0.15, z)))
    g.add(box(3.2, 0.09, 0.16, 0.02), EICHE, TR((0, 0.148, 1.45), (0, -atan2(1.5, 2.8), 0)))

    # --- Ketten: vier Arme von Ringbolzen zum grossen Ring, Vorhaengeschloss
    C = Vector((0, -0.182, 1.55))
    g.add(torus(0.13, 0.02, 12, 4), EISEN, TR(C) @ RX(pi / 2), smooth=True)
    for sx in (-1, 1):
        for z in (2.48, 0.6):
            A = Vector((sx * 1.36, -0.182, z))
            g.add(box(0.16, 0.02, 0.2, 0.006), EISEN, TR((sx * 1.4, -0.05, z)))
            g.add(cyl(0.022, 0.022, 0.15, 6), EISEN, TR((sx * 1.4, -0.045, z)) @ RX(pi / 2))
            g.add(torus(0.05, 0.014, 8, 4), EISEN, TR((sx * 1.4, -0.182, z)) @ RX(pi / 2), smooth=True)
            d = (C - A).normalized()
            _chain(g, A + d * 0.03, C - d * 0.1, 0.13 if z > 1.5 else 0.07)
    g.add(box(0.2, 0.075, 0.22, 0.02), EISEN, TR((0, -0.198, 1.24)))
    sh = [(-0.06, -0.2, 1.33), (-0.06, -0.2, 1.4), (-0.03, -0.2, 1.445), (0.03, -0.2, 1.445), (0.06, -0.2, 1.4),
          (0.06, -0.2, 1.33)]
    g.add(sweep(sh, 0.016, 4, up=(0, 1, 0)), EISEN, smooth=True)
    g.add(leaf_plate(0.1, 0.06), BRONZE, TR((0, -0.2365, 1.19)) @ RX(pi / 2) @ RZ(pi / 2))
    return g.finish(link)


# --------------------------------------------------------------------------- 4 Lore
def _wheel(g, M, r=0.2, part=None):
    """Speichenrad mit Eisenreifen, Achse = lokales Z.  part: None, 'hub', 'arc', 'chip'."""
    n = 14
    prof = [(r, -0.03), (r, 0.03), (r - 0.05, 0.025), (r - 0.05, -0.025)]
    if part is None:
        g.add(lathe(prof, n, loop=True), [EISEN] * n + [EICHE] * n * 3, M)
    elif part in ('arc', 'chip'):
        arc = 3.9 if part == 'arc' else 1.15
        seg = 9 if part == 'arc' else 3
        g.add(lathe(prof + [prof[0]], seg, arc=arc), [EISEN] * seg + [EICHE] * (seg * 3 + 2), M)
    if part in (None, 'hub'):
        g.add(cyl(0.048, 0.042, 0.1, 8, z0=-0.05), EICHE, M)
        g.add(cyl(0.024, 0.02, 0.03, 6, z0=0.05), EISEN, M)
    if part == 'chip':
        return
    spokes = range(6) if part is None else ((0, 2, 3) if part == 'hub' else (1, 2))
    for k in spokes:
        a = k * pi / 3 + 0.3
        if part == 'hub':
            L = (0.05, 0.085, 0.06)[spokes.index(k)]
            g.add(taper_box(0.03, 0.03, 0.018, 0.012, L, 0.006, 0), EICHE, M @ RZ(a) @ TR((0.04, 0, 0)) @ RY(pi / 2))
        else:
            g.add(box(0.125, 0.03, 0.03), EICHE, M @ RZ(a) @ TR((0.095, 0, 0)))


def _shovel(g, M):
    poly = [(-0.1, 0.3), (-0.11, 0.13), (-0.07, 0.03), (0.0, -0.02), (0.07, 0.03), (0.11, 0.13), (0.1, 0.3)]
    g.add(plate(poly, 0.009), EISEN, M)
    g.add(cyl(0.024, 0.02, 0.14, 6, z0=0.26), EISEN, M)
    g.add(cyl(0.018, 0.017, 0.78, 6, z0=0.39), EICHE, M)
    g.add(box(0.15, 0.032, 0.032, 0.008), EICHE, M @ TR((0, 0, 1.175)))


def _ore(g, rng, M, veins=2, sub=1, zmin=None):
    v, f, fn = rock(rng, sub, 0.24, 6)
    g.add((v, f), FELS, M, zmin=zmin)
    for _ in range(veins):
        g.add(vein(fn, rng), GOLD, M, closed=False, zmin=zmin)


def build_lore(link=True):
    g = Geo('Lore')
    rng = Rng(53)
    ax = Vector((0.8, 0.6, 0.0))
    C = TR((-0.2, 0.08, 0.02)) @ Matrix.Rotation(radians(10.5), 4, ax)   # kippt auf die Ecke +X / -Y

    # --- Fahrgestell
    for sy in (-1, 1):
        g.add(box(1.44, 0.07, 0.09, 0.012), EICHE, C @ TR((0, sy * 0.2, 0.265)))
    for sx in (-1, 1):
        g.add(cyl(0.022, 0.022, 0.8, 6, z0=-0.4), EISEN, C @ TR((sx * 0.4, 0, 0.2)) @ RX(pi / 2))
        g.add(box(0.09, 0.56, 0.06, 0.01), EICHE, C @ TR((sx * 0.66, 0, 0.28)))
    for sx, sy in ((-1, -1), (-1, 1), (1, 1)):
        _wheel(g, C @ TR((sx * 0.4, sy * 0.33, 0.2)) @ RX(pi / 2) @ RZ(0.4 * sx + sy))
    _wheel(g, C @ TR((0.4, -0.33, 0.2)) @ RX(pi / 2) @ RZ(1.1), part='hub')
    # zerbrochenes Rad liegt daneben
    _wheel(g, TR((0.52, -0.2, 0.031), (radians(4), 0, radians(200))), part='arc')
    _wheel(g, TR((0.84, -0.3, 0.05), (radians(-14), radians(8), radians(50))), part='chip')
    g.add(box(0.13, 0.03, 0.03), EICHE, TR((0.3, -0.44, 0.016), (0, 0, radians(35))))

    # --- Kasten aus Bohlen, Eisenbaender, Eckbeschlaege
    fl = atan2(0.11, 0.5)
    fe = atan2(0.07, 0.5)
    g.add(box(1.12, 0.52, 0.045), SCHIFF, C @ TR((0, 0, 0.33)))
    for sy in (-1, 1):
        S = C @ TR((0, sy * 0.25, 0.35)) @ RX(-sy * fl)
        for k in range(3):
            ln = 2 * (0.55 + 0.07 * (k + 0.5) / 3) + 0.05
            g.add(box(ln, 0.032, 0.164, 0.008), SCHIFF, S @ TR((rng.s1() * 0.008, 0, 0.085 + 0.168 * k)))
        for xx in (-0.5, 0.0, 0.5):
            g.add(box(0.05, 0.012, 0.5), EISEN, S @ TR((xx, sy * 0.02, 0.255)))
            for zz in (0.08, 0.25, 0.42):
                g.add(cyl(0.013, 0.007, 0.01, 5, cap0=False), EISEN,
                      S @ TR((xx, sy * 0.026, zz)) @ RX(sy * pi / 2), closed=False)
        g.add(box(1.33, 0.05, 0.03, 0.006), EISEN, S @ TR((0, 0, 0.52)))
    for sx in (-1, 1):
        S = C @ TR((sx * 0.55, 0, 0.35)) @ RY(sx * fe)
        for k in range(3):
            wd = 2 * (0.25 + 0.11 * (k + 0.5) / 3) + 0.01
            g.add(box(0.032, wd, 0.164, 0.008), SCHIFF, S @ TR((0, 0, 0.085 + 0.168 * k)))
        g.add(box(0.012, 0.05, 0.5), EISEN, S @ TR((sx * 0.02, 0, 0.255)))
        g.add(box(0.05, 0.76, 0.03, 0.006), EISEN, S @ TR((0, 0, 0.52)))
    # Zughaken mit Ring und Seil
    g.add(box(0.08, 0.05, 0.035), EISEN, C @ TR((0.73, 0.2, 0.265)))
    g.add(torus(0.045, 0.011, 8, 4), EISEN, C @ TR((0.8, 0.2, 0.24), (radians(70), 0, 0)), smooth=True)
    hk = C @ Vector((0.8, 0.2, 0.2))
    rope = [hk, Vector((0.64, 0.33, 0.05)), Vector((0.7, 0.42, 0.014)), Vector((0.85, 0.44, 0.014)),
            Vector((0.92, 0.36, 0.014)), Vector((0.84, 0.27, 0.014)), Vector((0.9, 0.18, 0.014))]
    g.add(sweep(rope, 0.012, 5), SEIL, smooth=True)

    # --- Erz mit Goldadern: Haufen im Kasten, ueber die tiefe Ecke gestuerzt
    k = 0
    for xx in (-0.41, -0.14, 0.14, 0.41):
        for yy in (-0.14, 0.14):
            sz = rng.r(0.15, 0.185)
            M = C @ TR((xx + rng.s1() * 0.03, yy + rng.s1() * 0.02, 0.78 + rng.r(0.0, 0.06)),
                       (rng.r(0, 3), rng.r(0, 3), rng.r(0, 3))) @ SC(sz, sz, sz * 0.85)
            _ore(g, rng, M, 2 if k % 2 == 0 else 1)
            k += 1
    for xx, yy, zz, sz in ((-0.12, 0.0, 0.95, 0.15), (0.2, -0.03, 0.93, 0.14), (0.52, -0.3, 0.84, 0.13)):
        _ore(g, rng, C @ TR((xx, yy, zz), (rng.r(0, 3), rng.r(0, 3), rng.r(0, 3))) @ SC(sz, sz, sz * 0.85), 2)
    for xx, yy, sz, vn in ((0.58, -0.33, 0.14, 2), (0.82, -0.12, 0.17, 2), (0.66, 0.08, 0.11, 1), (0.9, -0.4, 0.09, 1),
                           (0.42, -0.38, 0.08, 0), (0.93, 0.12, 0.07, 0), (0.75, -0.3, 0.1, 1)):
        M = TR((xx, yy, sz * 0.5), (rng.r(0, 3), rng.r(0, 3), rng.r(0, 3))) @ SC(sz, sz, sz * 0.85)
        _ore(g, rng, M, vn, 1, 0.0)
    for xx, yy, sz in ((0.7, -0.45, 0.04), (0.5, 0.02, 0.035), (0.96, -0.22, 0.045), (0.36, -0.28, 0.03)):
        v, f, _ = rock(rng, 0, 0.3, 3)
        g.add((v, f), GOLD, TR((xx, yy, sz * 0.5), (rng.r(0, 3), rng.r(0, 3), 0)) @ SC(sz), zmin=0.0)

    # --- Schaufel und Hacke
    p0 = Vector((-0.6, -0.47, 0.02))
    p1 = Vector((-0.55, -0.375, 1.0))
    _shovel(g, frame(p0, p1 - p0, (1, 0, 0)))
    q0 = Vector((-0.975, -0.12, 0.0))
    q1 = Vector((-0.835, -0.1, 0.9))
    p_pick(g, frame(q0, q1 - q0, (0, 1, 0)), 0.93)
    return g.finish(link)


# --------------------------------------------------------------------------- 5 Goldhaufen
def _hauf_h(x, y):
    xx = x / 1.07
    yy = y / 0.8
    th = atan2(yy, xx)
    R = 0.56 + 0.09 * sin(2 * th + 0.8) + 0.07 * sin(3 * th + 2.1) + 0.04 * sin(5 * th)
    rr = hypot(xx, yy) / R
    if rr >= 1.0:
        return 0.0
    return 0.27 * (1.0 - rr * rr) ** 1.3 * (1.0 + 0.3 * sin(3.1 * x + 1.0) * sin(2.7 * y + 0.5))


def build_goldhaufen(link=True):
    g = Geo('Goldhaufen')
    rng = Rng(71)
    NR, NS = 7, 26
    verts = [(0.0, 0.0, _hauf_h(0, 0))]
    for k in range(1, NR + 1):
        for s in range(NS):
            th = 2 * pi * s / NS
            R = 0.56 + 0.09 * sin(2 * th + 0.8) + 0.07 * sin(3 * th + 2.1) + 0.04 * sin(5 * th)
            x = 1.07 * R * (k / NR) * cos(th)
            y = 0.8 * R * (k / NR) * sin(th)
            verts.append((x, y, _hauf_h(x, y) if k < NR else 0.0))
    faces = [(0, 1 + s, 1 + (s + 1) % NS) for s in range(NS)]
    for k in range(1, NR):
        b0 = 1 + (k - 1) * NS
        b1 = 1 + k * NS
        for s in range(NS):
            s2 = (s + 1) % NS
            faces.append((b0 + s, b1 + s, b1 + s2, b0 + s2))
    g.add((verts, faces), GOLD, smooth=True, closed=False)

    def on(x, y, dz=0.0):
        return Vector((x, y, _hauf_h(x, y) + dz))

    # --- zerbrochene Truhe
    CM = TR(on(-0.27, 0.2, -0.07), (radians(-9), radians(7), radians(24)))
    p_chest(g, CM, 0.56, 0.36, 0.22, radians(48), True, SCHIFF, True, radians(7))
    poly = [(-0.15, 0.0), (0.13, 0.0), (0.16, 0.08), (0.06, 0.1), (0.1, 0.2), (-0.14, 0.21), (-0.1, 0.11)]
    g.add(plate(poly, 0.035), SCHIFF, TR(on(0.3, -0.42, 0.022), (radians(78), radians(4), radians(-28))))
    bent = [CM @ Vector(p) for p in ((0.168, -0.19, 0.0), (0.168, -0.2, 0.1), (0.2, -0.26, 0.17), (0.27, -0.3, 0.19))]
    g.add(sweep(bent, [(0.024, 0.004)] * 4, 4, up=(1, 0, 0)), EISEN)
    g.add(lathe([(0.2, 0.0), (0.13, 0.05), (0.05, 0.075), (0, 0.08)], 8), GOLD,
          CM @ TR((0.03, -0.02, 0.15)) @ SC(1.0, 0.6, 1.0), smooth=True, closed=False)

    # --- Schale, Kelch, Steine
    BM = TR(on(0.42, 0.02, -0.02), (radians(-20), radians(14), 0))
    p_bowl(g, BM, 0.24, 0.13, SILBER, 12)
    for i in range(5):
        a = i * 2.1
        p_coin(g, BM @ TR((0.09 * cos(a), 0.09 * sin(a), 0.05 + 0.011 * i)) @
               Euler((rng.s1() * 0.4, rng.s1() * 0.4, a)).to_matrix().to_4x4(), 0.05, 0.012, coin_mat(rng))
    p_goblet(g, TR(on(-0.55, -0.3, 0.06), (radians(86), radians(0), radians(-50))), 0.07, 0.2, BRONZE)
    for x, y, sz in ((0.12, -0.3, 0.05), (-0.2, -0.22, 0.04), (0.55, -0.25, 0.035), (0.05, 0.3, 0.045),
                     (-0.62, 0.05, 0.03)):
        p_gem(g, TR(on(x, y, sz * 0.25), (rng.s1() * 0.8, rng.s1() * 0.8, rng.r(0, 6))), sz, sz > 0.036)

    # --- Muenzen
    def samp(rg):
        a = rg.r(0, 2 * pi)
        d = rg.u() ** 0.6
        R = 0.56 + 0.09 * sin(2 * a + 0.8) + 0.07 * sin(3 * a + 2.1) + 0.04 * sin(5 * a)
        return 1.07 * R * d * cos(a), 0.8 * R * d * sin(a)

    scatter_coins(g, rng, 135, samp, _hauf_h, 0.042, 0.056)
    for i in range(22):
        a = rng.r(0, 2 * pi)
        R = 0.56 + 0.09 * sin(2 * a + 0.8) + 0.07 * sin(3 * a + 2.1) + 0.04 * sin(5 * a)
        d = rng.r(1.03, 1.16)
        x = min(max(1.07 * R * d * cos(a), -0.8), 0.8)
        p_coin(g, TR((x, 0.8 * R * d * sin(a), 0.0), (0, 0, a)), rng.r(0.042, 0.054), 0.011, coin_mat(rng))
    for sx, sy, cnt in ((0.18, -0.12, 5), (-0.05, -0.38, 3)):
        base = on(sx, sy)
        for i in range(cnt):
            p_coin(g, TR(base + Vector((rng.s1() * 0.006, rng.s1() * 0.006, i * 0.0115)), (0, 0, rng.u())),
                   0.05, 0.011, GOLD)
    return g.finish(link)


# --------------------------------------------------------------------------- build / preview
def build(link=True):
    """Erzeugt die fuenf Props und gibt sie als Liste getrennter Mesh-Objekte zurueck."""
    return [build_goldhort(link), build_grubenfeuer(link), build_stollentor(link),
            build_lore(link), build_goldhaufen(link)]


def preview():
    for name in ('Goldhort', 'Grubenfeuer', 'Stollentor', 'Lore', 'Goldhaufen'):
        ob = bpy.data.objects.get(name)
        if ob is not None:
            me = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            if me is not None and me.users == 0:
                bpy.data.meshes.remove(me)
    objs = build(True)
    spots = {'Goldhort': (0.0, 3.2, 0.0), 'Grubenfeuer': (-5.2, -2.6, 0.0), 'Stollentor': (-1.9, -2.6, 0.0),
             'Lore': (1.9, -2.6, 0.0), 'Goldhaufen': (4.6, -2.6, 0.0)}
    for ob in objs:
        ob.location = spots[ob.name]
        tri = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        d = ob.dimensions
        print('%-12s %6d Dreiecke   %.2f x %.2f x %.2f m' % (ob.name, tri, d.x, d.y, d.z))
    scene = bpy.context.scene
    if scene.camera is None:  # hohe isometrische Vorschaukamera + Sonne
        cam = bpy.data.objects.new('VorschauKamera', bpy.data.cameras.new('VorschauKamera'))
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = 15.0
        cam.location = (0.0, -17.0, 20.0)
        cam.rotation_euler = (radians(42.0), 0.0, 0.0)
        scene.collection.objects.link(cam)
        scene.camera = cam
        sun = bpy.data.objects.new('VorschauSonne', bpy.data.lights.new('VorschauSonne', 'SUN'))
        sun.data.energy = 3.0
        sun.rotation_euler = (radians(50.0), radians(8.0), radians(-28.0))
        scene.collection.objects.link(sun)
    return objs


if __name__ == "__main__":
    preview()