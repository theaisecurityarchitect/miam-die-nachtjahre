# Taurosto - six props for a dark fantasy action RPG (high isometric camera)
# Blender 5.x, uses only bpy, bmesh, mathutils, math.  build() -> list of mesh objects.
# Front faces -Y, Z up, metres, origin at ground centre, UVs box-projected in metres.
import bpy
import bmesh
import math
from mathutils import Vector as V, Matrix, Euler

PI = math.pi
TAU = 2.0 * PI

# material slots, identical order on every object
MATS = (
    ('Eiche',       (0.050, 0.032, 0.022), 0.78, 0.0, 0.0),
    ('Schiffsholz', (0.470, 0.360, 0.230), 0.62, 0.0, 0.0),
    ('Eisen',       (0.016, 0.016, 0.019), 0.42, 0.9, 0.0),
    ('Silber',      (0.740, 0.760, 0.800), 0.28, 1.0, 0.0),
    ('Banner',      (0.420, 0.018, 0.022), 0.88, 0.0, 0.0),
    ('Seil',        (0.420, 0.330, 0.200), 0.90, 0.0, 0.0),
    ('Leder',       (0.150, 0.075, 0.040), 0.70, 0.0, 0.0),
    ('Dach',        (0.085, 0.072, 0.064), 0.85, 0.0, 0.0),
    ('Fenster',     (1.000, 0.600, 0.200), 0.40, 0.0, 6.0),
    ('Laub',        (0.030, 0.095, 0.035), 0.70, 0.0, 0.0),
)
EI, SH, FE, AG, BA, SE, LE, DA, FN, LA = range(10)

MXZ = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # local XY -> world XZ, +Z -> -Y
MYZ = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # local XY -> world YZ, +Z -> +X
ZV = V((0.0, 0.0, 1.0))


# ----------------------------------------------------------------------------- small helpers
class Rng:
    """tiny deterministic LCG (no 'random' module needed)"""
    def __init__(self, seed):
        self.s = (seed * 7919 + 17) & 0x7fffffff

    def r(self):
        self.s = (self.s * 1103515245 + 12345) & 0x7fffffff
        return self.s / 2147483647.0

    def u(self, a, b):
        return a + (b - a) * self.r()


def T(x, y, z):
    return Matrix.Translation(V((x, y, z)))


def RX(a):
    return Matrix.Rotation(a, 4, 'X')


def RZ(a):
    return Matrix.Rotation(a, 4, 'Z')


def frame(o, y, zh=(0, 0, 1)):
    """matrix with origin o, +Y along y, +Z as close to zh as possible"""
    y = V(y).normalized()
    x = y.cross(V(zh))
    if x.length < 1e-5:
        x = y.orthogonal()
    x.normalize()
    z = x.cross(y)
    m = Matrix.Identity(4)
    for i in range(3):
        m[i][0] = x[i]; m[i][1] = y[i]; m[i][2] = z[i]; m[i][3] = o[i]
    return m


def zframe(o, z):
    z = V(z).normalized()
    return frame(o, z.orthogonal(), z)


def ngon(n, r, rot=0.0):
    return [(r * math.cos(rot + TAU * k / n), r * math.sin(rot + TAU * k / n)) for k in range(n)]


def rect(w, h, b=0.0):
    w *= 0.5; h *= 0.5
    if b <= 0.0:
        return [(-w, -h), (w, -h), (w, h), (-w, h)]
    b = min(b, 0.45 * min(w, h))
    return [(-w + b, -h), (w - b, -h), (w, -h + b), (w, h - b),
            (w - b, h), (-w + b, h), (-w, h - b), (-w, -h + b)]


def spline(ctrl, n=5):
    """Catmull-Rom through control points"""
    c = [V(p) for p in ctrl]
    out = []
    for i in range(len(c) - 1):
        p0 = c[max(i - 1, 0)]; p1 = c[i]; p2 = c[i + 1]; p3 = c[min(i + 2, len(c) - 1)]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (3 * p1 - p0 - 3 * p2 + p3) * t * t * t))
    out.append(c[-1].copy())
    return out


def bez(p0, p1, p2, p3, t):
    a = (1 - t) ** 3; b = 3 * (1 - t) ** 2 * t; c = 3 * (1 - t) * t * t; d = t ** 3
    return tuple(a * p0[i] + b * p1[i] + c * p2[i] + d * p3[i] for i in range(len(p0)))


def resample(pts, step):
    pts = [V(p) for p in pts]
    out = []; d = 0.0; target = step * 0.5
    for i in range(len(pts) - 1):
        a = pts[i]; b = pts[i + 1]; seg = (b - a).length
        if seg < 1e-9:
            continue
        t = (b - a) / seg
        while target <= d + seg:
            out.append((a + t * (target - d), t))
            target += step
        d += seg
    return out


def inset(poly, d):
    n = len(poly)
    ar = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    s = 1.0 if ar > 0 else -1.0
    out = []
    for i in range(n):
        p0 = poly[i - 1]; p1 = poly[i]; p2 = poly[(i + 1) % n]
        e1x = p1[0] - p0[0]; e1y = p1[1] - p0[1]; l1 = math.hypot(e1x, e1y) or 1.0
        e2x = p2[0] - p1[0]; e2y = p2[1] - p1[1]; l2 = math.hypot(e2x, e2y) or 1.0
        n1x = -e1y / l1; n1y = e1x / l1; n2x = -e2y / l2; n2y = e2x / l2
        mx = n1x + n2x; my = n1y + n2y; ml = math.hypot(mx, my)
        if ml < 1e-6:
            mx, my = n1x, n1y
        else:
            mx /= ml; my /= ml
        c = max(0.4, mx * n1x + my * n1y)
        out.append((p1[0] + s * mx * d / c, p1[1] + s * my * d / c))
    return out


HOL = ((0, .5), (.14, .34), (.40, .30), (.30, .14), (.50, .02), (.34, -.10), (.40, -.24), (.20, -.32), (0, -.5))


def holly(W, H):
    """thorn-leaf outline, the house sign of Taurosto"""
    r = [(x * W, y * H) for x, y in HOL]
    l = [(-x * W, y * H) for x, y in HOL[-2:0:-1]]
    return r + l


def pointed_arch(hw, z0, zs, n=5):
    """gothic arch outline: sill z0, spring zs, half width hw (list of (x,z), counter-clockwise)"""
    pts = [(-hw, z0), (hw, z0), (hw, zs)]
    for k in range(1, n + 1):
        a = (PI / 3) * k / n
        pts.append((-hw + 2 * hw * math.cos(a), zs + 2 * hw * math.sin(a)))
    for k in range(n - 1, -1, -1):
        a = (PI / 3) * k / n
        pts.append((hw - 2 * hw * math.cos(a), zs + 2 * hw * math.sin(a)))
    return pts


def materials():
    out = []
    for name, col, rough, metal, emit in MATS:
        m = bpy.data.materials.get(name)
        if m is None:
            m = bpy.data.materials.new(name)
            m.diffuse_color = (col[0], col[1], col[2], 1.0)
            try:
                m.roughness = rough; m.metallic = metal
            except Exception:
                pass
            try:
                if not m.node_tree:
                    m.use_nodes = True
            except Exception:
                pass
            nt = m.node_tree
            if nt:
                for nd in nt.nodes:
                    if nd.type == 'BSDF_PRINCIPLED':
                        def setv(key, val):
                            if key in nd.inputs:
                                nd.inputs[key].default_value = val
                        setv('Base Color', (col[0], col[1], col[2], 1.0))
                        setv('Roughness', rough)
                        setv('Metallic', metal)
                        if emit > 0:
                            setv('Emission Color', (col[0], col[1], col[2], 1.0))
                            setv('Emission', (col[0], col[1], col[2], 1.0))
                            setv('Emission Strength', emit)
        out.append(m)
    return out


# ----------------------------------------------------------------------------- mesh builder
class Prop:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()

    # -- low level
    def _orient(self, faces):
        """flip a closed shell so that its signed volume is positive (normals outward)"""
        if not faces:
            return
        o = faces[0].verts[0].co.copy(); vol = 0.0
        for f in faces:
            vs = f.verts; a = vs[0].co - o
            for i in range(1, len(vs) - 1):
                vol += a.dot((vs[i].co - o).cross(vs[i + 1].co - o))
        if vol < 0.0:
            for f in faces:
                f.normal_flip()

    def _cf(self, vs, ref, mat, is_dir=False):
        """face of a convex / star shaped solid, oriented away from ref point (or along ref direction)"""
        n = (vs[1].co - vs[0].co).cross(vs[2].co - vs[0].co)
        if is_dir:
            d = n.dot(ref)
        else:
            m = V((0, 0, 0))
            for v in vs:
                m += v.co
            d = n.dot(m / len(vs) - ref)
        if d < 0:
            vs = vs[::-1]
        f = self.bm.faces.new(vs)
        f.material_index = mat; f.smooth = False
        return f

    def _loft(self, rings, mat, closed=False, smooth=True):
        bm = self.bm; n = len(rings); faces = []; caps = []
        for i in range(n if closed else n - 1):
            A = rings[i]; B = rings[(i + 1) % n]
            la = len(A); lb = len(B)
            if la == 1 and lb == 1:
                continue
            m = max(la, lb)
            for j in range(m):
                k = (j + 1) % m
                if la == 1:
                    vs = (A[0], B[k], B[j])
                elif lb == 1:
                    vs = (A[j], A[k], B[0])
                else:
                    vs = (A[j], A[k], B[k], B[j])
                faces.append(bm.faces.new(vs))
        if not closed:
            if len(rings[0]) > 2:
                caps.append(bm.faces.new(rings[0][::-1]))
            if len(rings[-1]) > 2:
                caps.append(bm.faces.new(rings[-1]))
        for f in faces:
            f.smooth = smooth; f.material_index = mat
        for f in caps:
            f.smooth = False; f.material_index = mat
        self._orient(faces + caps)

    # -- primitives
    def box(self, c, size, mat, b=0.015, rot=None, M=None):
        """chamfered box"""
        hx, hy, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
        X = T(*c)
        if rot is not None:
            X = X @ Euler(rot, 'XYZ').to_matrix().to_4x4()
        if M is not None:
            X = M @ X
        nv = self.bm.verts.new
        cen = X @ V((0, 0, 0))
        sg = (-1, 1)
        Q = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        b = min(b, 0.45 * min(hx, hy, hz))
        if b <= 1e-5:
            v = {}
            for sx in sg:
                for sy in sg:
                    for sz in sg:
                        v[sx, sy, sz] = nv(X @ V((sx * hx, sy * hy, sz * hz)))
            for s in sg:
                self._cf([v[s, a, c2] for a, c2 in Q], cen, mat)
                self._cf([v[a, s, c2] for a, c2 in Q], cen, mat)
                self._cf([v[a, c2, s] for a, c2 in Q], cen, mat)
            return
        vx = {}; vy = {}; vz = {}
        for sx in sg:
            for sy in sg:
                for sz in sg:
                    vx[sx, sy, sz] = nv(X @ V((sx * hx, sy * (hy - b), sz * (hz - b))))
                    vy[sx, sy, sz] = nv(X @ V((sx * (hx - b), sy * hy, sz * (hz - b))))
                    vz[sx, sy, sz] = nv(X @ V((sx * (hx - b), sy * (hy - b), sz * hz)))
        for s in sg:
            self._cf([vx[s, a, c2] for a, c2 in Q], cen, mat)
            self._cf([vy[a, s, c2] for a, c2 in Q], cen, mat)
            self._cf([vz[a, c2, s] for a, c2 in Q], cen, mat)
        for a in sg:
            for c2 in sg:
                self._cf([vy[-1, a, c2], vy[1, a, c2], vz[1, a, c2], vz[-1, a, c2]], cen, mat)
                self._cf([vx[a, -1, c2], vx[a, 1, c2], vz[a, 1, c2], vz[a, -1, c2]], cen, mat)
                self._cf([vx[a, c2, -1], vx[a, c2, 1], vy[a, c2, 1], vy[a, c2, -1]], cen, mat)
        for sx in sg:
            for sy in sg:
                for sz in sg:
                    k = (sx, sy, sz)
                    self._cf([vx[k], vy[k], vz[k]], cen, mat)

    def sweep(self, pts, prof, mat, sc=None, up=None, closed=False, smooth=True):
        """profile swept along a polyline; sc = per point scale (0 at an end gives a tip)"""
        pts = [V(p) for p in pts]; n = len(pts)
        if sc is None:
            sc = [1.0] * n
        elif callable(sc):
            sc = [sc(i / (n - 1)) for i in range(n)]
        nv = self.bm.verts.new
        rings = []; side = None
        for i in range(n):
            if closed:
                t = pts[(i + 1) % n] - pts[i - 1]
            else:
                t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
            t.normalize()
            if up is not None:
                sd = V(up).cross(t)
                if sd.length < 1e-4:
                    sd = side.copy() if side is not None else t.orthogonal()
            else:
                sd = t.orthogonal() if side is None else side - t * side.dot(t)
                if sd.length < 1e-6:
                    sd = t.orthogonal()
            sd.normalize(); side = sd; nr = t.cross(sd)
            if (not closed) and sc[i] <= 1e-6 and (i == 0 or i == n - 1):
                rings.append([nv(pts[i])])
            else:
                rings.append([nv(pts[i] + sd * (a * sc[i]) + nr * (b * sc[i])) for a, b in prof])
        self._loft(rings, mat, closed, smooth)

    def beam(self, p0, p1, w, h, mat, b=0.012, up=None, sc=None):
        p0 = V(p0); p1 = V(p1)
        if up is None:
            t = (p1 - p0).normalized()
            up = (0, 1, 0) if abs(t.z) > 0.9 else (0, 0, 1)
        self.sweep([p0, p1], rect(w, h, b), mat, sc=sc, up=up, smooth=False)

    def lathe(self, prof, segs, mat, M=None, closed=False, smooth=True, rot=0.0):
        M = M or Matrix.Identity(4)
        nv = self.bm.verts.new
        rings = []
        for r, z in prof:
            if r <= 1e-6:
                rings.append([nv(M @ V((0, 0, z)))])
            else:
                rings.append([nv(M @ V((r * math.cos(rot + TAU * k / segs), r * math.sin(rot + TAU * k / segs), z)))
                              for k in range(segs)])
        self._loft(rings, mat, closed, smooth)

    def prism(self, poly, z0, z1, mat, M=None, ch=0.0):
        """extruded polygon (local XY, along local Z) with chamfered rims"""
        M = M or Matrix.Identity(4)
        nv = self.bm.verts.new
        if ch > 0:
            ins = inset(poly, ch)
            lv = [(ins, z0), (poly, z0 + ch), (poly, z1 - ch), (ins, z1)]
        else:
            lv = [(poly, z0), (poly, z1)]
        rings = [[nv(M @ V((x, y, z))) for x, y in pl] for pl, z in lv]
        self._loft(rings, mat, False, False)

    def pxz(self, poly, ya, yb, mat, ch=0.0, off=(0, 0, 0)):
        self.prism(poly, -yb, -ya, mat, T(*off) @ MXZ, ch)

    def pyz(self, poly, xa, xb, mat, ch=0.0):
        self.prism(poly, xa, xb, mat, MYZ, ch)

    def cloth_grid(self, P, mat, th=0.014):
        """thin closed cloth solid from a grid of points P[row][col]"""
        nvn = len(P) - 1; nu = len(P[0]) - 1
        nv = self.bm.verts.new
        fr = []; bk = []
        for j in range(nvn + 1):
            rf = []; rb = []
            for i in range(nu + 1):
                du = P[j][min(i + 1, nu)] - P[j][max(i - 1, 0)]
                dv = P[min(j + 1, nvn)][i] - P[max(j - 1, 0)][i]
                n = du.cross(dv)
                if n.length < 1e-9:
                    n = V((0, -1, 0))
                n.normalize()
                rf.append(nv(P[j][i] + n * (th * 0.5))); rb.append(nv(P[j][i] - n * (th * 0.5)))
            fr.append(rf); bk.append(rb)
        F = self.bm.faces.new
        faces = []; rim = []
        for j in range(nvn):
            for i in range(nu):
                faces.append(F((fr[j][i], fr[j][i + 1], fr[j + 1][i + 1], fr[j + 1][i])))
                faces.append(F((bk[j][i], bk[j + 1][i], bk[j + 1][i + 1], bk[j][i + 1])))
        for i in range(nu):
            rim.append(F((fr[0][i + 1], fr[0][i], bk[0][i], bk[0][i + 1])))
            rim.append(F((fr[nvn][i], fr[nvn][i + 1], bk[nvn][i + 1], bk[nvn][i])))
        for j in range(nvn):
            rim.append(F((fr[j][0], fr[j + 1][0], bk[j + 1][0], bk[j][0])))
            rim.append(F((fr[j + 1][nu], fr[j][nu], bk[j][nu], bk[j + 1][nu])))
        for f in faces:
            f.smooth = True; f.material_index = mat
        for f in rim:
            f.smooth = False; f.material_index = mat
        self._orient(faces + rim)

    def cloth(self, fn, nu, nvn, mat, th=0.014):
        self.cloth_grid([[V(fn(i / nu, j / nvn)) for i in range(nu + 1)] for j in range(nvn + 1)], mat, th)

    def leaf(self, M, L, W, mat, th=0.01, droop=0.1, wpos=0.4):
        """pointed leaf / blade: base at origin, tip along +Y, flat in XY"""
        nv = self.bm.verts.new
        v = [nv(M @ V(q)) for q in ((0, 0, 0), (W * 0.5, L * wpos, 0), (0, L, -droop * L), (-W * 0.5, L * wpos, 0),
                                    (0, L * wpos, th), (0, L * wpos, -th))]
        zd = M.to_3x3() @ ZV
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
            self._cf([v[a], v[b], v[4]], zd, mat, True)
            self._cf([v[a], v[b], v[5]], -zd, mat, True)

    def thorn(self, base, d, L, r, mat, sides=4, bend=None):
        base = V(base); d = V(d).normalized()
        if bend is None:
            self.sweep([base - d * (r * 0.6), base + d * L], ngon(sides, r), mat, sc=[1, 0], smooth=False)
        else:
            b = V(bend)
            self.sweep([base - d * (r * 0.6), base + d * (L * 0.55) + b * 0.3, base + d * L + b],
                       ngon(sides, r), mat, sc=[1, 0.62, 0], smooth=False)

    def ring(self, c, n, R, r, mat, sides=4, seg=10):
        c = V(c); n = V(n).normalized(); a = n.orthogonal().normalized(); b = n.cross(a)
        self.sweep([c + a * (R * math.cos(TAU * k / seg)) + b * (R * math.sin(TAU * k / seg)) for k in range(seg)],
                   ngon(sides, r), mat, up=n, closed=True)

    def link(self, c, t, a, L, w, r, mat, sides=3, npt=6):
        n = t.cross(a)
        pts = [c + t * (math.cos(TAU * k / npt) * (L * 0.5 - r)) + a * (math.sin(TAU * k / npt) * (w * 0.5 - r))
               for k in range(npt)]
        self.sweep(pts, ngon(sides, r), mat, up=n, closed=True)

    def chain(self, path, L, w, r, mat=FE, sides=3, npt=6, a0=None):
        """real interlocking links along a path, every second link turned by 90 degrees"""
        prev = None
        for i, (c, t) in enumerate(resample(path, L * 0.7)):
            if prev is None:
                a = V(a0) if a0 is not None else t.orthogonal()
            else:
                a = prev
            a = a - t * a.dot(t)
            if a.length < 1e-5:
                a = t.orthogonal()
            a.normalize(); prev = a
            self.link(c, t, a if i % 2 == 0 else t.cross(a), L, w, r, mat, sides, npt)

    def vine(self, ctrl, r, rg, mat=FE, n=5, sides=5, thorn=0.11, every=2, out=None, tip=True):
        """iron thorn vine"""
        pts = spline(ctrl, n); N = len(pts)
        sc = [1.0 - 0.7 * (i / (N - 1)) ** 2 for i in range(N)]
        if tip:
            sc[-1] = 0.0
        self.sweep(pts, ngon(sides, r), mat, sc=sc)
        for i in range(1, N - 1, every):
            t = (pts[i + 1] - pts[i - 1]).normalized()
            a = t.orthogonal().normalized(); b = t.cross(a); ang = rg.u(0, TAU)
            d = a * math.cos(ang) + b * math.sin(ang)
            if out is not None:
                d = d * 0.7 + V(out) * 0.75
            d = (d + t * 0.55).normalized()
            self.thorn(pts[i], d, thorn * rg.u(0.7, 1.25), r * max(sc[i], 0.4) * 0.85, mat)

    def ivy(self, ctrl, rg, n=14, size=0.11, out=(0, -1, 0)):
        pts = spline(ctrl, 4); out = V(out); N = len(pts)
        self.sweep(pts, ngon(3, 0.008), LA, sc=[1.0] * (N - 1) + [0.0])
        for k in range(n):
            i = min(N - 1, int(rg.u(0, N - 0.01))); q = pts[i].copy(); q.z = max(q.z, 0.09)
            t = (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]).normalized()
            sd = t.cross(out)
            if sd.length < 1e-4:
                sd = t.orthogonal()
            sd.normalize()
            d = (sd * rg.u(-1, 1) + t * rg.u(-0.6, 0.3) + V((0, 0, -0.55))).normalized()
            if q.z + d.z * size * 1.4 < 0.06:
                d.z = abs(d.z)
            nz = (out + V((rg.u(-.4, .4), rg.u(-.4, .4), rg.u(0.1, .7)))).normalized()
            self.leaf(frame(q + out * 0.012, d, nz), size * rg.u(0.7, 1.3), size * rg.u(0.55, 0.85), LA,
                      th=0.006, droop=0.18)

    # -- finish
    def finish(self):
        bm = self.bm
        bm.normal_update()
        uv = bm.loops.layers.uv.new('UVMap')
        for f in bm.faces:
            n = f.normal; ax = abs(n.x); ay = abs(n.y); az = abs(n.z)
            for l in f.loops:
                c = l.vert.co
                if az >= ax and az >= ay:
                    l[uv].uv = (c.x, c.y)
                elif ay >= ax:
                    l[uv].uv = (c.x, c.z)
                else:
                    l[uv].uv = (c.y, c.z)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me); bm.free()
        for m in materials():
            me.materials.append(m)
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        sc = bpy.context.scene or bpy.data.scenes[0]
        sc.collection.objects.link(ob)
        return ob


# ----------------------------------------------------------------------------- shared parts
def leaf_shield(p, M, W, H, body=SH, rib=AG, th=0.05):
    """carved thorn-leaf shield, outline in local XY, face towards local +Z"""
    p.prism(holly(W, H), 0, th, body, M, ch=min(0.018, th * 0.4))
    f = lambda x, y, z: M @ V((x, y, z))
    zd = M.to_3x3() @ ZV
    p.sweep([f(0, -0.45 * H, th), f(0, 0, th + 0.012), f(0, 0.45 * H, th)], ngon(4, 0.045 * W), rib,
            sc=[0.3, 1, 0.3], up=zd, smooth=False)
    for x, y in ((.40, .30), (.50, .02), (.40, -.24)):
        for s in (-1, 1):
            p.sweep([f(0, (y - 0.12) * H, th), f(s * x * W * 0.8, y * H, th)], ngon(4, 0.022 * W), body,
                    sc=[1, 0.35], up=zd, smooth=False)
            d = (M.to_3x3() @ V((s, 0.15, 0))).normalized()
            p.thorn(f(s * x * W * 0.9, y * H, th * 0.5), d, 0.09 * W, th * 0.42, FE)
    p.lathe([(0.11 * W, 0), (0.1 * W, 0.025), (0.055 * W, 0.048), (0, 0.056)], 8, rib, M @ T(0, 0.02 * H, th))


def spear(p, foot, d, L, tassel=False):
    d = V(d).normalized(); foot = V(foot)
    top = foot + d * (L - 0.36)
    p.sweep([foot + d * 0.1, top], ngon(6, 0.018), SH)
    p.sweep([foot + d * 0.13, foot], ngon(5, 0.023), FE, sc=[1, 0], smooth=False)
    p.sweep([top - d * 0.1, top + d * 0.04], ngon(6, 0.026), FE, sc=[1, 0.7])
    p.sweep([top - d * 0.125, top - d * 0.1], ngon(6, 0.031), AG)
    side = d.cross(V((0, 1, 0)))
    if side.length < 1e-4:
        side = V((1, 0, 0))
    side.normalize(); nrm = side.cross(d)
    p.leaf(frame(top + d * 0.02, d, nrm), 0.34, 0.09, FE, th=0.013, droop=0.0, wpos=0.3)
    for s in (-1, 1):
        p.thorn(top + d * 0.03 + side * (s * 0.02), side * s - d * 0.7, 0.1, 0.012, FE)
    if tassel:
        q = top - d * 0.16
        p.sweep([q, q + V((0.01, -0.03, -0.13)), q + V((0.03, -0.04, -0.3))], rect(0.06, 0.012), BA,
                sc=[0.7, 1, 0], up=(0, 1, 0), smooth=False)


def shackle(p, M, R=0.07, r=0.012, opn=0.9):
    """open iron shackle lying in local XY"""
    zn = M.to_3x3() @ ZV
    piv = V((-R, 0, 0))

    def arc(a0, a1, n, rot=0.0):
        out = []
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            q = V((R * math.cos(a), R * math.sin(a), 0))
            if rot:
                q = piv + Matrix.Rotation(rot, 3, 'Z') @ (q - piv)
            out.append(M @ q)
        return out
    p.sweep(arc(PI, TAU, 6), ngon(4, r), FE, up=zn)
    p.sweep(arc(PI, 0.15, 6, opn), ngon(4, r), FE, up=zn)
    p.sweep([M @ (piv - V((0, 0, 2.2 * r))), M @ (piv + V((0, 0, 2.2 * r)))], ngon(5, r * 1.5), FE)
    p.sweep([M @ V((R, 0, 0)), M @ V((R + 3 * r, 0, 0))], ngon(4, r * 1.2), FE, smooth=False)


def wheel(p, c, r, rg):
    c = V(c); M = T(*c) @ RX(PI / 2)
    p.lathe([(r - 0.08, -0.035), (r - 0.012, -0.035), (r - 0.012, 0.035), (r - 0.08, 0.035)], 12, EI, M,
            closed=True, smooth=False)
    p.lathe([(r - 0.012, -0.042), (r, -0.042), (r, 0.042), (r - 0.012, 0.042)], 12, FE, M, closed=True)
    p.lathe([(0, -0.09), (0.05, -0.09), (0.085, -0.045), (0.085, 0.045), (0.055, 0.085), (0, 0.09)], 8, EI, M)
    a0 = rg.u(0, 1)
    for k in range(6):
        a = a0 + k * TAU / 6
        d = V((math.cos(a), 0, math.sin(a)))
        p.sweep([c + d * 0.07, c + d * (r - 0.07)], rect(0.05, 0.05), SH, sc=[1.25, 0.85], up=(0, 1, 0),
                smooth=False)


# ----------------------------------------------------------------------------- 2 Kettenwinde
def kettenwinde():
    p = Prop('Kettenwinde'); rg = Rng(7)
    # ground cross of sleepers with iron shoes
    for a in (0.42, 0.42 + PI / 2):
        d = V((math.cos(a), math.sin(a), 0))
        p.beam(-d * 0.92 + ZV * 0.09, d * 0.92 + ZV * 0.09, 0.24, 0.18, EI, b=0.035)
        for s in (-1, 1):
            p.beam(d * (s * 0.68) + ZV * 0.09, d * (s * 0.78) + ZV * 0.09, 0.26, 0.2, FE, b=0.012)
            p.thorn(d * (s * 0.73) + ZV * 0.18, ZV, 0.09, 0.025, FE)
    # bearing block, ratchet ring with teeth
    p.lathe([(0.5, 0.12), (0.54, 0.19), (0.54, 0.27), (0.45, 0.32)], 8, EI, smooth=False, rot=PI / 8)
    p.lathe([(0.37, 0.32), (0.43, 0.32), (0.43, 0.385), (0.37, 0.385)], 16, FE, closed=True)
    for k in range(12):
        a = k * TAU / 12
        rd = V((math.cos(a), math.sin(a), 0)); tg = V((-math.sin(a), math.cos(a), 0))
        p.thorn(rd * 0.42 + ZV * 0.352, rd * 0.55 + tg, 0.1, 0.032, FE)
    # drum with whelps
    p.lathe([(0.33, 0.32), (0.37, 0.385), (0.37, 0.42), (0.25, 0.47), (0.23, 0.7), (0.25, 0.95), (0.37, 1.0),
             (0.37, 1.05), (0.3, 1.1)], 12, EI)
    for k in range(8):
        a = (k + 0.5) * TAU / 8
        rd = V((math.cos(a), math.sin(a), 0))
        p.beam(rd * 0.265 + ZV * 0.45, rd * 0.265 + ZV * 0.98, 0.1, 0.07, EI, b=0.02, up=rd)
    # the dragon chain: wound on the drum from the top down, then taut towards +X
    r = 0.345; th0 = -70 * PI / 180 - 3.15 * TAU; th1 = -70 * PI / 180
    path = []
    for k in range(57):
        u = k / 56.0; a = th0 + (th1 - th0) * u
        path.append(V((r * math.cos(a), r * math.sin(a), 0.93 - 0.42 * u)))
    e = path[-1]; tg = V((-math.sin(th1), math.cos(th1), 0))
    path.append(e + tg * 0.45 + ZV * 0.02)
    path.append(e + tg * 1.02 + ZV * 0.06)
    p.chain(path, 0.2, 0.125, 0.023, FE, 3, 6, a0=ZV)
    # drumhead with iron bands
    p.lathe([(0.3, 1.08), (0.4, 1.12), (0.42, 1.2), (0.42, 1.34), (0.36, 1.4), (0.2, 1.43)], 8, EI, smooth=False,
            rot=PI / 8)
    for z in (1.13, 1.31):
        p.lathe([(0.415, z), (0.445, z), (0.445, z + 0.04), (0.415, z + 0.04)], 8, FE, closed=True, smooth=False,
                rot=PI / 8)
    # four spokes
    for k in range(4):
        a = 0.35 + k * PI / 2
        d = V((math.cos(a), math.sin(a), 0))
        p.sweep([d * 0.2 + ZV * 1.25, d * 0.65 + ZV * 1.25, d * 0.95 + ZV * 1.265, d * 1.1 + ZV * 1.3],
                ngon(6, 0.055), SH, sc=[1.15, 1.0, 0.86, 0.8])
        p.sweep([d * 0.4 + ZV * 1.25, d * 0.48 + ZV * 1.25], ngon(6, 0.078), FE)
        p.sweep([d * 0.78 + ZV * 1.257, d * 0.98 + ZV * 1.27], ngon(6, 0.056), LE)
        p.sweep([d * 1.07 + ZV * 1.293, d * 1.125 + ZV * 1.305], ngon(6, 0.052), FE)
    # carved finial with thorn crown
    p.lathe([(0.2, 1.43), (0.12, 1.5), (0.15, 1.58), (0.1, 1.66), (0.055, 1.76), (0, 1.9)], 6, SH)
    p.lathe([(0.15, 1.555), (0.172, 1.555), (0.172, 1.605), (0.15, 1.605)], 6, AG, closed=True)
    for k in range(4):
        a = 0.35 + PI / 4 + k * PI / 2
        d = V((math.cos(a), math.sin(a), 0))
        p.thorn(d * 0.12 + ZV * 1.5, d + ZV * 0.9, 0.2, 0.03, FE, bend=(0, 0, 0.09))
    # brake: stop post, pawl, big pale wedge with rope loop
    ba = -2.25; e = V((math.cos(ba), math.sin(ba), 0)); et = e.cross(ZV)
    p.box(e * 0.76 + ZV * 0.4, (0.17, 0.17, 0.8), EI, b=0.03, rot=(0, 0, ba))
    p.thorn(e * 0.76 + ZV * 0.8, ZV, 0.14, 0.05, FE)
    p.beam(e * 0.72 + ZV * 0.47 + et * 0.11, e * 0.43 + ZV * 0.36 + et * 0.11, 0.05, 0.045, FE, b=0.01)
    Mw = Matrix.Identity(4)
    for i in range(3):
        Mw[i][0] = e[i]; Mw[i][1] = ZV[i]; Mw[i][2] = et[i]
    p.prism([(0.47, 0.40), (0.54, 0.40), (0.67, 0.98), (0.40, 0.98)], -0.075, 0.075, SH, Mw, ch=0.018)
    p.ring(e * 0.535 + ZV * 1.03, et, 0.085, 0.013, SE, 4, 10)
    p.beam(e * 0.40 + ZV * 0.9, e * 0.67 + ZV * 0.9, 0.16, 0.04, FE, b=0.008, up=et)
    # rope coil on the post
    for k in range(3):
        p.ring(e * 0.87 + ZV * (0.52 - 0.03 * k), e + ZV * 0.25 * k, 0.12 + 0.012 * k, 0.014, SE, 4, 10)
    # pitch barrel with ladle
    bx, by = -0.74, 0.58
    Mb = T(bx, by, 0)
    p.lathe([(0.17, 0), (0.215, 0.1), (0.235, 0.27), (0.215, 0.44), (0.185, 0.54)], 10, EI, Mb, smooth=False)
    p.lathe([(0.172, 0.46), (0.172, 0.5), (0.08, 0.515), (0, 0.52)], 10, FE, Mb)
    for z in (0.09, 0.42):
        p.lathe([(0.21, z), (0.228, z), (0.228, z + 0.04), (0.21, z + 0.04)], 10, FE, Mb, closed=True, smooth=False)
    p.sweep([(bx + 0.03, by - 0.02, 0.3), (bx + 0.2, by - 0.22, 0.98)], ngon(5, 0.016), SH)
    p.sweep([(bx + 0.185, by - 0.2, 0.9), (bx + 0.2, by - 0.22, 0.98)], ngon(5, 0.022), LE)
    # pitch already smeared on the whelps
    p.lathe([(0.3, 0.6), (0.31, 0.63), (0.3, 0.7)], 5, FE, RZ(2.2) @ T(0.0, 0.0, 0.0), smooth=False)
    # red rag on a spoke, ivy at the foot
    d = V((math.cos(0.35 + PI), math.sin(0.35 + PI), 0))
    q = d * 0.72 + ZV * 1.2
    p.sweep([q, q + V((0, -0.02, -0.16)), q + V((0.02, -0.05, -0.36))], rect(0.07, 0.012), BA, sc=[0.8, 1, 0],
            up=d, smooth=False)
    p.ivy([(0.85, 0.55, 0.02), (0.6, 0.45, 0.2), (0.5, 0.2, 0.3)], rg, 6, 0.1, out=(0.3, 0.3, 0.9))
    return p.finish()


# ----------------------------------------------------------------------------- 3 Waldtor
def waldtor():
    p = Prop('Waldtor'); rg = Rng(23)
    n = 15; dx = 4.0 / n
    for i in range(n):
        x = -2 + dx * (i + 0.5); u = abs(x) / 2
        h = 2.5 + 0.78 * (1 - u ** 1.4) + (0.0 if i == n // 2 else rg.u(-0.08, 0.04))
        r = dx * 0.5 * rg.u(0.93, 1.0)
        pts = [V((x, 0, 0)), V((x + rg.u(-.015, .015), rg.u(-.02, .02), 0.8)),
               V((x + rg.u(-.015, .015), rg.u(-.02, .02), 1.7)), V((x, 0, h - 0.42)), V((x, 0, h))]
        p.sweep(pts, ngon(8, r, rg.u(0, 1)), EI, sc=[1.0, 0.96, 0.93, 0.86, 0.0], up=(0, 1, 0))
        if i % 2 == 0:
            p.sweep([(x, 0, h - 0.27), (x, 0, h)], ngon(6, r * 0.72), FE, sc=[1, 0], up=(0, 1, 0), smooth=False)
            p.lathe([(r * 0.9, h - 0.47), (r * 0.99, h - 0.47), (r * 0.99, h - 0.41), (r * 0.9, h - 0.41)], 8, FE,
                    T(x, 0, 0), closed=True)
    # back ledgers and brace
    for z in (0.6, 2.12):
        p.beam((-1.95, 0.17, z), (1.95, 0.17, z), 0.14, 0.2, EI, b=0.03)
    p.beam((-1.6, 0.165, 0.72), (1.6, 0.165, 2.0), 0.12, 0.14, EI, b=0.025)
    for x in (-1.7, 1.7):
        for z in (0.6, 2.12):
            p.ring((x, 0.17, z), (1, 0, 0), 0.14, 0.016, SE, 4, 8)
    # iron straps with studs
    for z in (0.48, 2.22):
        p.beam((-1.98, -0.138, z), (1.98, -0.138, z), 0.035, 0.1, FE, b=0.008)
        for i in range(n):
            p.thorn((-2 + dx * (i + 0.5), -0.15, z), (0, -1, 0), 0.05, 0.028, FE)
    # thorn vines (Art-Nouveau whiplash lines)
    for s in (-1, 1):
        p.vine([(1.9 * s, -0.17, 0.12), (1.45 * s, -0.19, 1.0), (0.72 * s, -0.17, 1.25), (0.95 * s, -0.19, 2.05),
                (1.55 * s, -0.17, 2.5), (1.25 * s, -0.19, 2.95)], 0.03, rg, out=(0, -1, 0))
        p.vine([(0.25 * s, -0.17, 0.1), (1.05 * s, -0.19, 0.5), (1.75 * s, -0.17, 1.25), (1.86 * s, -0.19, 2.0),
                (1.6 * s, -0.17, 2.2)], 0.026, rg, out=(0, -1, 0))
        p.vine([(0.62 * s, -0.19, 2.3), (0.4 * s, -0.2, 2.75), (0.12 * s, -0.19, 2.9), (0.3 * s, -0.19, 3.12)],
               0.022, rg, out=(0, -1, 0), thorn=0.08)
    # carved leaf shield
    leaf_shield(p, T(0, -0.135, 1.5) @ MXZ, 1.0, 1.55, th=0.06)
    for s in (-1, 1):
        q = V((0.2 * s, -0.2, 1.0))
        p.sweep([q, q + V((0.03 * s, -0.01, -0.2)), q + V((0.02 * s, 0, -0.5))], rect(0.08, 0.012), BA,
                sc=[0.8, 1, 0], up=(0, 1, 0), smooth=False)
    p.ivy([(1.95, -0.15, 0.0), (1.7, -0.17, 0.6), (1.88, -0.15, 1.2), (1.6, -0.17, 1.75)], rg, 16, 0.11)
    p.ivy([(-1.95, -0.15, 0.0), (-1.8, -0.17, 0.4), (-1.5, -0.16, 0.7)], rg, 7, 0.1)
    return p.finish()


# ----------------------------------------------------------------------------- 4 Waldhalle
def _roofc(t):
    return bez((1.66, 1.32), (1.3, 1.95), (1.28, 3.7), (0.0, 5.3), t)


def _roofp(t, off, s=1):
    x, z = _roofc(t)
    a = _roofc(max(0.0, t - 1e-3)); b = _roofc(min(1.0, t + 1e-3))
    tx = b[0] - a[0]; tz = b[1] - a[1]; l = math.hypot(tx, tz)
    return V((s * (x + tz / l * off), 0, z - tx / l * off))


def waldhalle():
    p = Prop('Waldhalle'); rg = Rng(41)
    # body: gable profile extruded along Y
    right = [_roofp(k / 12, -0.012) for k in range(13)]
    poly = [(-1.5, 0), (1.5, 0), (1.5, 1.3)] + [(q.x, q.z) for q in right] + \
           [(-q.x, q.z) for q in right[-2::-1]] + [(-1.5, 1.3)]
    p.pxz(poly, 0.12, 2.68, EI)
    # shingles: leaf-pointed, overlapping rows along the curved roof
    N = 10; w = 2.8 / 7
    for s in (1, -1):
        for i in range(N):
            lo = _roofp(i / N, 0.045, s); hi = _roofp(min(1.0, (i + 1.7) / N), 0.0, s)
            ey = hi - lo; L = ey.length; ey.normalize()
            ex = V((0, s, 0)); ez = ex.cross(ey)
            if i % 2 == 0:
                cells = [((k + 0.5) * w, w) for k in range(7)]
            else:
                cells = [(w * 0.25, w * 0.5)] + [(k * w, w) for k in range(1, 7)] + [(2.8 - w * 0.25, w * 0.5)]
            for yc, ww in cells:
                M = Matrix.Identity(4); o = lo + V((0, yc, 0))
                for k in range(3):
                    M[k][0] = ex[k]; M[k][1] = ey[k]; M[k][2] = ez[k]; M[k][3] = o[k]
                hw = ww * 0.5 - 0.012; Lk = L * rg.u(0.97, 1.0); tp = 0.26 * L
                p.prism([(-hw, Lk), (-hw, tp), (0, rg.u(0.0, 0.04)), (hw, tp), (hw, Lk)], 0, 0.035 * rg.u(0.8, 1.35),
                        DA, M)
    # ridge with iron thorn crest
    p.beam((0, 0.0, 5.27), (0, 2.8, 5.27), 0.12, 0.14, SH, b=0.03)
    for k in range(6):
        y = 0.35 + k * 0.44
        p.thorn((0, y, 5.32), (0, -0.25, 1), 0.24, 0.035, FE, bend=(0, -0.05, 0.0))
    # barge boards crossing into thorn horns (front carved, back plain)
    for y, front in ((0.045, True), (2.755, False)):
        for s in (1, -1):
            pts = [_roofp(k / 11, 0.03, s) + V((0, y, 0)) for k in range(12)]
            pts += [V((-0.2 * s, y, 5.5)), V((-0.3 * s, y, 5.6))]
            sc = [1.15 - 0.4 * k / 11 for k in range(12)] + [0.45, 0.0]
            p.sweep(pts, rect(0.2, 0.07, 0.016 if front else 0.0), SH, sc=sc, up=(0, -1, 0), smooth=False)
            p.sweep([pts[0] + V((-0.02 * s, 0, 0.06)), pts[0] + V((0.03 * s, 0, -0.14))], rect(0.14, 0.075, 0.015), SH,
                    sc=[1, 0], up=(0, -1, 0), smooth=False)
            if front:
                for t in (0.24, 0.42, 0.6, 0.76, 0.9):
                    b = _roofp(t, 0.1, s) + V((0, y, 0)); n = _roofp(t, 1.0, s) - _roofp(t, 0.0, s)
                    p.thorn(b, n + V((0, 0, 0.9)), 0.2 - 0.08 * t, 0.035, SH, bend=(0, 0, 0.05))
    # front frame
    for s in (-1, 1):
        p.box((1.5 * s, 0.115, 0.72), (0.2, 0.2, 1.44), EI, b=0.03)
        p.box((1.5 * s, 2.69, 0.72), (0.2, 0.2, 1.44), EI, b=0.03)
        p.beam((1.52 * s, 0.2, 0.09), (1.52 * s, 2.6, 0.09), 0.12, 0.18, EI, b=0.025)
        p.beam((1.52 * s, 0.2, 1.24), (1.52 * s, 2.6, 1.24), 0.1, 0.12, SH, b=0.02)
        for y in (0.95, 1.8):
            p.box((1.52 * s, y, 0.66), (0.1, 0.14, 1.1), EI, b=0.02)
    p.beam((-1.6, 0.11, 0.09), (1.6, 0.11, 0.09), 0.2, 0.18, EI, b=0.03)
    p.beam((-1.68, 0.09, 1.55), (1.68, 0.09, 1.55), 0.15, 0.2, SH, b=0.03)
    for s in (-1, 1):
        p.thorn((1.66 * s, 0.09, 1.55), (s, 0, 0.25), 0.16, 0.07, SH)
        for x in (0.62, 0.92, 1.22):
            p.box((x * s, 0.105, 0.82), (0.07, 0.05, 1.28), EI, b=0.012)
        # whiplash braces in the gable
        p.sweep(spline([(1.3 * s, 0.09, 1.66), (0.95 * s, 0.09, 2.2), (0.55 * s, 0.09, 2.42), (0.45 * s, 0.09, 2.9)], 4),
                rect(0.09, 0.06), SH, sc=lambda t: 1.1 - 0.45 * t, up=(0, -1, 0), smooth=False)
        p.sweep(spline([(0.4 * s, 0.09, 3.3), (0.62 * s, 0.09, 3.75), (0.5 * s, 0.09, 4.25), (0.2 * s, 0.09, 4.6)], 4),
                rect(0.08, 0.06), SH, sc=lambda t: 1.0 - 0.5 * t, up=(0, -1, 0), smooth=False)
        p.thorn((0.6 * s, 0.09, 3.72), (s, 0, 0.5), 0.2, 0.03, SH)
        p.thorn((0.98 * s, 0.09, 2.16), (s * 0.3, 0, 1), 0.22, 0.03, SH)
    # lit pointed window with thorn tracery
    win = pointed_arch(0.3, 2.45, 3.1, 5)
    p.pxz(win, 0.085, 0.125, FN)
    arc = [V((x, 0.085, z)) for x, z in win[1:]] + [V((win[0][0], 0.085, win[0][1]))]
    p.sweep(arc, rect(0.075, 0.08, 0.015), SH, up=(0, -1, 0), smooth=False)
    p.box((0, 0.08, 2.42), (0.86, 0.12, 0.08), SH, b=0.02)
    p.beam((0, 0.075, 2.46), (0, 0.075, 3.58), 0.03, 0.03, FE, b=0.006)
    for s in (-1, 1):
        p.sweep(spline([(0, 0.075, 2.95), (0.14 * s, 0.075, 3.12), (0.26 * s, 0.075, 3.36)], 3), ngon(4, 0.014), FE,
                up=(0, -1, 0), smooth=False)
        p.thorn((0.12 * s, 0.075, 3.1), (s * 0.4, 0, -1), 0.09, 0.012, FE)
        p.sweep(spline([(0, 0.075, 2.7), (0.16 * s, 0.075, 2.78), (0.28 * s, 0.075, 2.62)], 3), ngon(4, 0.012), FE,
                up=(0, -1, 0), smooth=False)
    # door
    door = pointed_arch(0.38, 0.0, 0.76, 4)
    p.pxz(door, 0.075, 0.125, EI, ch=0.012, off=(0, 0, 0.17))
    arc = [V((x, 0.08, z + 0.17)) for x, z in door[1:]] + [V((door[0][0], 0.08, 0.17))]
    p.sweep(arc, rect(0.085, 0.09, 0.016), SH, up=(0, -1, 0), smooth=False)
    for z in (0.5, 1.0):
        p.vine([(-0.36, 0.062, z), (-0.1, 0.06, z + 0.05), (0.12, 0.06, z - 0.03), (0.26, 0.06, z + 0.06)], 0.016, rg,
               n=3, sides=4, thorn=0.05, out=(0, -1, 0))
    p.ring((0.24, 0.055, 0.78), (0, 1, 0.3), 0.05, 0.009, AG, 4, 8)
    p.box((0, 0.075, 0.1), (0.95, 0.15, 0.14), SH, b=0.03)
    # gable leaf and banners
    leaf_shield(p, T(0, 0.085, 4.2) @ MXZ, 0.36, 0.62, SH, AG, th=0.035)
    for s in (-1, 1):
        xc = 0.98 * s

        def fn(u, v, xc=xc, s=s):
            lf = 0.86 + 0.14 * (1 - abs(2 * u - 1))
            return (xc + (u - 0.5) * 0.36, 0.045 + 0.02 * v * math.sin(4 * v + 2 * u + s),
                    1.47 - v * 0.95 * lf)
        p.cloth(fn, 4, 6, BA, 0.012)
    # ivy on the corner posts
    p.ivy([(1.6, 0.06, 0.0), (1.5, 0.05, 0.5), (1.6, 0.06, 1.0), (1.45, 0.05, 1.4), (1.2, 0.04, 1.75)], rg, 20, 0.1,
          out=(0.2, -0.35, 0.3))
    p.ivy([(-1.6, 0.06, 0.0), (-1.5, 0.05, 0.35), (-1.3, 0.05, 0.6)], rg, 7, 0.1, out=(-0.2, -0.35, 0.3))
    return p.finish()


# ----------------------------------------------------------------------------- 5 Kaefigwagen
def kaefigwagen():
    p = Prop('Kaefigwagen'); rg = Rng(57)
    x0, x1 = -1.05, 0.8; yh = 0.44
    for wx in (-0.63, 0.4):
        for s in (-1, 1):
            wheel(p, (wx, 0.51 * s, 0.38), 0.38, rg)
        p.beam((wx, -0.5, 0.38), (wx, 0.5, 0.38), 0.1, 0.1, EI, b=0.02)
        for s in (-1, 1):
            p.box((wx, 0.3 * s, 0.45), (0.14, 0.1, 0.12), EI, b=0.02)
    # bed
    for s in (-1, 1):
        p.beam((x0, yh * s, 0.56), (x1, yh * s, 0.56), 0.1, 0.13, EI, b=0.025)
    for x in (x0 + 0.05, x1 - 0.05):
        p.beam((x, -yh, 0.56), (x, yh, 0.56), 0.1, 0.13, EI, b=0.025)
    for k in range(5):
        y = -0.31 + k * 0.155
        p.box(((x0 + x1) / 2 + rg.u(-.01, .01), y, 0.585), (x1 - x0 - 0.12, 0.148, 0.05), EI, b=0.012)
    # corner posts with carved thorn finials
    for x in (x0 + 0.05, x1 - 0.05):
        for s in (-1, 1):
            p.box((x, yh * s, 1.12), (0.09, 0.09, 1.08), EI, b=0.018)
            p.lathe([(0.055, 1.66), (0.04, 1.7), (0.06, 1.75), (0.035, 1.82), (0, 1.9)], 5, SH, T(x, yh * s, 0))
            p.lathe([(0.05, 1.71), (0.066, 1.71), (0.066, 1.74), (0.05, 1.74)], 5, FE, T(x, yh * s, 0), closed=True)
    # top frame
    for s in (-1, 1):
        p.beam((x0, yh * s, 1.62), (x1, yh * s, 1.62), 0.08, 0.08, EI, b=0.018)
    for x in (x0 + 0.05, x1 - 0.05):
        p.beam((x, -yh, 1.62), (x, yh, 1.62), 0.08, 0.08, EI, b=0.018)
    # iron bars
    bar = ngon(4, 0.017)
    nb = 9
    for s in (-1, 1):
        for k in range(1, nb + 1):
            x = x0 + 0.05 + (x1 - x0 - 0.1) * k / (nb + 1)
            p.sweep([(x, yh * s, 0.6), (x, yh * s, 1.6)], bar, FE, up=(0, 1, 0), smooth=False)
        p.beam((x0 + 0.08, yh * s, 1.08), (x1 - 0.08, yh * s, 1.08), 0.016, 0.05, FE, b=0.004)
    for k in range(1, 5):
        y = -yh + 2 * yh * k / 5
        p.sweep([(x1 - 0.05, y, 0.6), (x1 - 0.05, y, 1.6)], bar, FE, up=(0, 1, 0), smooth=False)
    p.beam((x1 - 0.05, -yh + 0.05, 1.08), (x1 - 0.05, yh - 0.05, 1.08), 0.016, 0.05, FE, b=0.004)
    # rear door: heavier iron frame, bars, lock
    xd = x0 + 0.03
    for y in (-0.3, 0.3):
        p.beam((xd, y, 0.62), (xd, y, 1.58), 0.045, 0.03, FE, b=0.006)
    for z in (0.64, 1.1, 1.56):
        p.beam((xd, -0.3, z), (xd, 0.3, z), 0.03, 0.045, FE, b=0.006)
    for y in (-0.15, 0.0, 0.15):
        p.sweep([(xd, y, 0.64), (xd, y, 1.56)], bar, FE, up=(0, 1, 0), smooth=False)
    p.box((xd - 0.03, 0.3, 1.1), (0.06, 0.1, 0.14), FE, b=0.012)
    p.ring((xd - 0.05, 0.3, 1.0), (0, 1, 0), 0.04, 0.01, AG, 4, 8)
    for z in (0.8, 1.4):
        p.lathe([(0.025, -0.05), (0.025, 0.05)], 6, FE, T(xd, -0.3, z))
    # roof: pointed iron ribs with thorn ridge
    for k in range(6):
        x = x0 + 0.05 + (x1 - x0 - 0.1) * k / 5
        p.sweep([(x, -yh, 1.64), (x, -0.25, 1.75), (x, 0, 1.83), (x, 0.25, 1.75), (x, yh, 1.64)], bar, FE,
                up=(1, 0, 0), smooth=False)
        p.thorn((x, 0, 1.83), (0, 0, 1), 0.07, 0.016, FE)
    p.sweep([(x0 + 0.05, 0, 1.83), (x1 - 0.05, 0, 1.83)], bar, FE, up=(0, 0, 1), smooth=False)
    for s in (-1, 1):
        p.sweep([(x0 + 0.05, 0.25 * s, 1.75), (x1 - 0.05, 0.25 * s, 1.75)], bar, FE, up=(0, 0, 1), smooth=False)
    # thorn vine along the front side rail
    p.vine([(x0 + 0.1, -yh - 0.06, 0.56), (-0.6, -yh - 0.07, 0.62), (-0.1, -yh - 0.06, 0.52), (0.4, -yh - 0.07, 0.6),
            (0.72, -yh - 0.06, 0.55)], 0.016, rg, n=3, sides=4, thorn=0.05, out=(0, -1, 0))
    # drawbar
    p.sweep([(x1 - 0.1, 0, 0.52), (x1 + 0.15, 0, 0.47), (x1 + 0.4, 0, 0.36)], rect(0.09, 0.08, 0.018), EI,
            up=(0, 1, 0), smooth=False)
    p.beam((x1 + 0.36, -0.3, 0.37), (x1 + 0.36, 0.3, 0.37), 0.05, 0.05, SH, b=0.012)
    for s in (-1, 1):
        p.sweep([(x1 + 0.36, 0.14 * s, 0.37), (x1 + 0.36, 0.27 * s, 0.37)], ngon(6, 0.034), LE)
    p.ring((x1 + 0.2, 0, 0.5), (1, 0, 0.4), 0.06, 0.012, FE, 4, 8)
    # open shackles: one on the floor chained to a ring, two hanging outside, one at the door
    p.ring((-0.1, 0.0, 0.625), (0, 0, 1), 0.05, 0.012, FE, 4, 8)
    p.chain([(-0.1, 0.0, 0.63), (-0.3, -0.1, 0.63), (-0.52, -0.05, 0.63)], 0.075, 0.045, 0.009, FE, 3, 6, a0=ZV)
    shackle(p, T(-0.62, -0.03, 0.625) @ RZ(0.4), 0.075, 0.013, 1.0)
    for x, ln in ((-0.25, 0.36), (0.3, 0.26)):
        p.chain([(x, -yh - 0.03, 1.07), (x, -yh - 0.035, 1.07 - ln)], 0.075, 0.045, 0.009, FE, 3, 6, a0=(1, 0, 0))
        shackle(p, T(x + 0.075, -yh - 0.04, 1.0 - ln) @ MXZ, 0.075, 0.013, 0.9)
    p.chain([(xd - 0.03, -0.2, 1.1), (xd - 0.035, -0.2, 0.75)], 0.075, 0.045, 0.009, FE, 3, 6, a0=(0, 1, 0))
    shackle(p, T(xd - 0.04, -0.125, 0.69) @ MYZ, 0.075, 0.013, 1.1)

    # red rag over the top rail, rope coil, leather strap
    def fn(u, v):
        x = 0.05 + u * 0.5
        if v < 0.25:
            y = -yh + 0.1 - v * 0.6; z = 1.672
        else:
            y = -yh - 0.052 - 0.02 * math.sin(u * 5 + v * 4)
            z = 1.672 - (v - 0.25) * 0.75 * (0.8 + 0.2 * math.sin(u * 9.4))
        return (x, y, z)
    p.cloth(fn, 5, 8, BA, 0.012)
    for k in range(3):
        p.ring((x0 + 0.05, yh + 0.07, 1.3 - 0.02 * k), (0.15 * k, 1, 0.1), 0.11 + 0.01 * k, 0.012, SE, 4, 10)
    p.thorn((x0 + 0.05, yh + 0.04, 1.42), (0, 1, 0.4), 0.07, 0.014, FE)
    p.sweep([(x1 - 0.05, -yh - 0.05, 1.5), (x1 - 0.05, -yh - 0.052, 1.2)], rect(0.012, 0.035), LE, up=(0, 1, 0),
            smooth=False)
    p.ivy([(0.2, 0.56, 0.0), (0.35, 0.56, 0.2), (0.5, 0.56, 0.45)], rg, 5, 0.07, out=(0, 1, 0))
    return p.finish()


# ----------------------------------------------------------------------------- 6 Speerstaender
def speerstaender():
    p = Prop('Speerstaender'); rg = Rng(5)
    for s in (-1, 1):
        x = 0.8 * s
        fr = spline([(x, -0.64, 0), (x, -0.52, 0.45), (x, -0.22, 0.88), (x, 0.12, 1.1), (x, 0.36, 1.3), (x, 0.4, 1.55)], 4)
        N = len(fr)
        p.sweep(fr, rect(0.1, 0.07, 0.016), EI, sc=[1.15 - 0.6 * i / (N - 1) for i in range(N - 1)] + [0.0],
                up=(1, 0, 0), smooth=False)
        bk = spline([(x, 0.64, 0), (x, 0.52, 0.5), (x, 0.32, 0.9), (x, 0.14, 1.08)], 4)
        p.sweep(bk, rect(0.09, 0.065, 0.016), EI, sc=lambda t: 1.1 - 0.25 * t, up=(1, 0, 0), smooth=False)
        p.thorn((x, 0.3, 1.24), (0, -0.6, 1), 0.16, 0.025, FE)
        for y in (-0.63, 0.63):
            p.box((x, y, 0.035), (0.12, 0.16, 0.07), FE, b=0.015)
        p.ring((x, 0.15, 1.1), (0.0, 0.5, 1), 0.07, 0.012, SE, 4, 8)
        p.ring((x, 0.17, 1.13), (0.0, -0.6, 1), 0.07, 0.012, SE, 4, 8)
        p.thorn((0.84 * s, 0.14, 1.1), (s, 0, 0.2), 0.06, 0.035, SH)
    p.beam((-0.84, 0.14, 1.1), (0.84, 0.14, 1.1), 0.07, 0.09, SH, b=0.02)
    p.beam((-0.84, -0.5, 0.09), (0.84, -0.5, 0.09), 0.14, 0.1, EI, b=0.025)
    p.beam((-0.8, 0.52, 0.5), (0.8, 0.52, 0.5), 0.05, 0.07, EI, b=0.015)
    # spears lean back on the rail
    xs = (-0.2, -0.02, 0.16, 0.34, 0.52, 0.68)
    for j, x in enumerate(xs):
        spear(p, (x, -0.5, 0.14), (rg.u(-.012, .012), 0.53 + rg.u(-.01, .01), 0.848), 1.72 + 0.1 * rg.r(), j % 2 == 0)
        p.thorn((x - 0.09, 0.11, 1.13), (0, -1, 0.9), 0.08, 0.014, FE)
        p.lathe([(0.04, 0.14), (0.05, 0.14), (0.05, 0.17), (0.04, 0.17)], 6, FE, T(x, -0.5, 0), closed=True)
    # quivers
    for qi, x in enumerate((-0.68, -0.46)):
        top = V((x, 0.07, 1.06)); bot = V((x + 0.05 * (1 - 2 * qi), 0.0, 0.46))
        ax = (top - bot).normalized(); M = zframe(bot, ax)
        p.lathe([(0, 0), (0.05, 0.0), (0.062, 0.04), (0.078, 0.56), (0.088, 0.6), (0.072, 0.6), (0.068, 0.575),
                 (0, 0.575)], 8, LE, M)
        p.lathe([(0.079, 0.52), (0.09, 0.52), (0.09, 0.55), (0.079, 0.55)], 8, AG, M, closed=True)
        p.lathe([(0.064, 0.08), (0.072, 0.08), (0.072, 0.1), (0.064, 0.1)], 8, FE, M, closed=True)
        p.sweep([top - ax * 0.04 + V((0, -0.07, 0)), V((x, 0.09, 1.16)), V((x, 0.18, 1.12))], rect(0.035, 0.01), LE,
                up=(1, 0, 0), smooth=False)
        for k in range(5):
            a = k * TAU / 5 + qi
            b = bot + ax * 0.35 + (M.to_3x3() @ V((math.cos(a), math.sin(a), 0))) * 0.02
            d = (ax + (M.to_3x3() @ V((math.cos(a), math.sin(a), 0))) * 0.09).normalized()
            L = 0.52 + 0.05 * rg.r()
            p.sweep([b, b + d * L], ngon(3, 0.006), SH, smooth=False)
            n1 = d.orthogonal().normalized()
            for nn in (n1, d.cross(n1)):
                p.leaf(frame(b + d * (L - 0.15), d, nn), 0.14, 0.05, BA, th=0.004, droop=0.0, wpos=0.45)
    # leaf shield leaning at the front
    leaf_shield(p, T(-0.56, -0.69, 0.44) @ RX(-0.28) @ MXZ, 0.56, 0.88, th=0.045)
    p.ivy([(0.86, -0.7, 0.0), (0.84, -0.6, 0.25), (0.86, -0.42, 0.55)], rg, 7, 0.09, out=(0.7, -0.7, 0))
    return p.finish()


# ----------------------------------------------------------------------------- 1 Kettenbuehne
def kettenbuehne():
    p = Prop('Kettenbuehne'); rg = Rng(101)
    # ---- primary: platform mass, deck, steps
    p.box((0, 0.7, 0.56), (7.9, 2.5, 1.12), EI, b=0.0)
    npl = 26; pw = 8.1 / npl
    for i in range(npl):
        x = -4.05 + pw * (i + 0.5)
        p.box((x, 0.66 + rg.u(-.02, .02), 1.16 + rg.u(-.004, .004)), (pw - 0.012, 2.72, 0.08), EI, b=0.014)
    for k in range(5):
        top = 1.0 - 0.2 * k; y = -0.83 - 0.26 * k
        p.box((0, y, top - 0.035), (3.24, 0.29, 0.07), EI, b=0.016)
        p.box((0, y - 0.005, (top - 0.07) / 2), (3.12, 0.25, top - 0.07), EI, b=0.0)
    for s in (-1, 1):
        # carved stringers with newel posts
        st = [(-0.6, 0.0), (-0.6, 1.34), (-0.86, 1.34), (-1.95, 0.5), (-2.03, 0.5), (-2.03, 0.0)]
        p.pyz(st, 1.62 * s - 0.06, 1.62 * s + 0.06, SH, ch=0.02)
        Mn = T(1.62 * s, -1.9, 0)
        p.lathe([(0.1, 0), (0.1, 0.5), (0.075, 0.56), (0.075, 1.05), (0.11, 1.12), (0.11, 1.2), (0.06, 1.27),
                 (0.085, 1.36), (0.04, 1.5), (0, 1.62)], 6, SH, Mn, smooth=False)
        p.lathe([(0.1, 1.13), (0.125, 1.13), (0.125, 1.19), (0.1, 1.19)], 6, FE, Mn, closed=True, smooth=False)
        for k in range(3):
            a = k * TAU / 3 + 0.5
            p.thorn(V((1.62 * s + 0.09 * math.cos(a), -1.9 + 0.09 * math.sin(a), 1.2)),
                    (math.cos(a) * 0.6, math.sin(a) * 0.6, 1.0), 0.2, 0.03, FE, bend=(0, 0, 0.08))
        # front arcade
        xs = (1.78, 2.9, 4.0)
        for x in xs:
            p.box((x * s, -0.62, 0.54), (0.2, 0.2, 1.08), EI, b=0.03)
        for a, b in ((xs[0], xs[1]), (xs[1], xs[2])):
            xm = (a + b) / 2
            for x0, d in ((a, 1), (b, -1)):
                pts = [V((s * bez((x0 + 0.1 * d,), (x0 + 0.12 * d,), (x0 + 0.3 * d,), (xm,), t / 6)[0], -0.6,
                          bez((0.2,), (0.7,), (0.92,), (1.0,), t / 6)[0])) for t in range(7)]
                p.sweep(pts, rect(0.08, 0.08, 0.016), SH, up=(0, -1, 0), smooth=False)
            p.thorn((xm * s, -0.6, 0.95), (0, 0, -1), 0.22, 0.04, SH)
            p.leaf(frame((xm * s, -0.56, 0.2), (0, 0, 1), (0, -1, 0)), 0.5, 0.26, SH, th=0.03, droop=0.0)
        # fascia with iron thorn vine, side fascia, corner posts
        p.beam((1.68 * s, -0.69, 1.1), (4.06 * s, -0.69, 1.1), 0.1, 0.2, SH, b=0.025)
        p.beam((4.03 * s, -0.7, 1.1), (4.03 * s, 2.02, 1.1), 0.1, 0.2, SH, b=0.025)
        p.vine([(1.75 * s, -0.76, 1.1), (2.2 * s, -0.77, 1.17), (2.7 * s, -0.76, 1.04), (3.2 * s, -0.77, 1.16),
                (3.65 * s, -0.76, 1.05), (3.95 * s, -0.77, 1.12)], 0.022, rg, n=4, thorn=0.08, out=(0, -1, 0))
        for y in (0.45, 1.6):
            p.box((4.0 * s, y, 0.54), (0.18, 0.18, 1.08), EI, b=0.03)
        for y in (-0.64, 1.96):
            Mc = T(4.0 * s, y, 0)
            p.lathe([(0.1, 1.2), (0.1, 1.5), (0.07, 1.56), (0.09, 1.68), (0.045, 1.82), (0, 1.98)], 6, SH, Mc,
                    smooth=False)
            p.thorn((4.0 * s, y, 1.9), (0, 0, 1), 0.22, 0.025, FE)
    p.beam((-4.06, 2.03, 1.1), (4.06, 2.03, 1.1), 0.1, 0.2, EI, b=0.025)

    # ---- dais, red runner
    p.box((0, 1.2, 1.3), (2.7, 1.5, 0.2), EI, b=0.03)
    p.box((0, 1.35, 1.5), (1.9, 1.1, 0.2), EI, b=0.03)
    p.beam((-1.36, 0.46, 1.33), (1.36, 0.46, 1.33), 0.05, 0.16, SH, b=0.015)
    prof = [(0.98, 1.612), (0.8, 1.612), (0.785, 1.412), (0.45, 1.412), (0.435, 1.212), (-0.7, 1.212)]
    for k in range(5):
        top = 1.0 - 0.2 * k
        prof += [(-0.985 - 0.26 * k + 0.26, top + 0.012), (-0.975 - 0.26 * k, top + 0.012)]
    prof += [(-2.0, 0.02)]
    p.cloth_grid([[V((x, y, z + (0.0 if x == 0 else -0.002))) for x in (-0.55, 0.0, 0.55)] for y, z in prof], BA, 0.018)

    # ---- the high seat
    p.box((0, 1.34, 1.83), (0.86, 0.66, 0.46), EI, b=0.03)
    p.box((0, 1.3, 2.1), (1.0, 0.78, 0.14), SH, b=0.035)
    p.box((0, 1.26, 2.19), (0.8, 0.6, 0.08), BA, b=0.035)
    back = [(-0.55, 0), (0.55, 0), (0.6, 1.3), (0.85, 2.0), (0.5, 1.85), (0.36, 2.5), (0, 3.1), (-0.36, 2.5),
            (-0.5, 1.85), (-0.85, 2.0), (-0.6, 1.3)]
    p.pxz(back, 1.62, 1.75, SH, ch=0.03, off=(0, 0, 1.6))
    red = [(-0.38, 0.62), (0.38, 0.62), (0.4, 1.3), (0.25, 1.9), (0, 2.45), (-0.25, 1.9), (-0.4, 1.3)]
    p.pxz(red, 1.585, 1.63, BA, ch=0.015, off=(0, 0, 1.6))
    p.leaf(frame((0, 1.6, 4.1), (0, 0, 1), (0, -1, 0)), 0.46, 0.2, AG, th=0.025, droop=0.0)
    for s in (-1, 1):
        p.box((0.47 * s, 0.97, 1.98), (0.1, 0.1, 0.76), SH, b=0.02)
        p.sweep(spline([(0.5 * s, 1.64, 2.78), (0.52 * s, 1.3, 2.52), (0.54 * s, 0.98, 2.44), (0.56 * s, 0.84, 2.32),
                        (0.55 * s, 0.9, 2.2)], 4), rect(0.09, 0.09, 0.02), SH, sc=lambda t: 1.15 - 0.6 * t,
                up=(1, 0, 0), smooth=False)
        p.thorn((0.56 * s, 0.86, 2.36), (0, -1, 0.5), 0.2, 0.035, FE)
        p.vine([(0.5 * s, 1.59, 1.7), (0.56 * s, 1.58, 2.5), (0.5 * s, 1.58, 3.1), (0.68 * s, 1.58, 3.45),
                (0.5 * s, 1.58, 3.9), (0.2 * s, 1.58, 4.45)], 0.022, rg, n=4, thorn=0.09, out=(0, -1, 0))
        p.thorn((0.85 * s, 1.68, 3.58), (s * 0.5, 0, 1), 0.3, 0.035, FE)
    # iron thorn halo behind the seat back
    hc = V((0, 1.78, 4.15))
    for k in range(7):
        a = (k - 3) * 0.36
        d = V((math.sin(a), 0, math.cos(a)))
        p.thorn(hc + d * 0.3, d, 1.1 - 0.13 * abs(k - 3) ** 1.3, 0.045, FE, 5)
    p.ring(hc, (0, 1, 0), 0.34, 0.03, FE, 4, 12)

    # ---- canopy of five ribs (pointed vault), purlins, veins, thorn crockets, hanging chains
    ribs = []; nseg = 4
    for i in range(5):
        x0 = -2.4 + 1.2 * i; h = 5.85 - 0.3 * abs(i - 2)
        ctrl = [(x0, 1.76, 1.15), (x0 * 1.08, 1.86, 2.7), (x0 * 1.03, 1.68, h - 1.3), (x0 * 0.86, 1.05, h - 0.3),
                (x0 * 0.7, 0.2, h - 0.15), (x0 * 0.62, -0.45, h - 0.58), (x0 * 0.6, -0.62, h - 1.0)]
        pts = spline(ctrl, nseg); N = len(pts); ribs.append(pts)
        p.sweep(pts, rect(0.2, 0.12, 0.028), EI, sc=[1.25 - 0.85 * (k / (N - 1)) for k in range(N)], up=(1, 0, 0),
                smooth=False)
        p.thorn(pts[-1], pts[-1] - pts[-2], 0.22, 0.035, FE)
        for k in (9, 12, 15, 18, 21):
            t = (pts[k + 1] - pts[k - 1]).normalized(); n = V((1, 0, 0)).cross(t)
            if n.z < 0 and k < 20:
                n = -n
            if k >= 20 and n.y > 0:
                n = -n
            p.thorn(pts[k] + n * 0.06, n + t * 0.5, 0.26, 0.035, FE, bend=tuple(t * 0.07))
        p.box((x0, 1.76, 1.3), (0.3, 0.26, 0.24), SH, b=0.04)
    for k, w in ((nseg * 1, 0.1), (nseg * 2, 0.1), (nseg * 3, 0.09), (nseg * 4, 0.08)):
        p.sweep(spline([ribs[i][k] for i in range(5)], 3), rect(w, w, 0.02), EI, up=(0, 0, 1), smooth=False)
    for i in range(4):
        for a, b in ((nseg * 2, nseg * 3), (nseg * 3, nseg * 4)):
            p.sweep([ribs[i][a], ribs[i + 1][b]], rect(0.05, 0.05), SH, smooth=False)
            p.sweep([ribs[i + 1][a], ribs[i][b]], rect(0.05, 0.05), SH, smooth=False)
    for i, ln in enumerate((0.95, 0.55, 1.25, 0.7, 0.85)):
        tip = ribs[i][-1] + V((0, 0, -0.2))
        p.chain([tip, tip + V((0, 0, -ln))], 0.15, 0.09, 0.017, FE, 3, 6, a0=(1, 0, 0))
        shackle(p, T(tip.x + 0.1, tip.y, tip.z - ln - 0.1) @ MXZ, 0.1, 0.017, 0.9)

    # red backdrop between the three middle ribs
    def bfn(u, v):
        lf = 0.9 + 0.1 * (1 - abs(2 * ((u * 4) % 1.0) - 1))
        return (-1.25 + 2.5 * u, 1.86 + 0.05 * math.sin(u * 22) * (0.3 + v) + 0.12 * (1 - v) * 0.3,
                3.75 - v * 2.3 * lf)
    p.cloth(bfn, 16, 8, BA, 0.016)

    # ---- two leaning thorn masts with yards and long banners
    for s in (-1, 1):
        pts = spline([(3.6 * s, 1.5, 0.9), (3.78 * s, 1.48, 2.4), (4.22 * s, 1.38, 3.9), (4.2 * s, 1.2, 5.2),
                      (3.85 * s, 1.0, 6.1), (3.62 * s, 0.88, 6.5)], 5)
        N = len(pts); sc = [1.0 - 0.86 * (k / (N - 1)) for k in range(N)]; sc[-1] = 0.0
        p.sweep(pts, ngon(8, 0.18), EI, sc=sc, up=(0, 1, 0))
        p.lathe([(0.2, 1.2), (0.26, 1.2), (0.26, 1.3), (0.2, 1.34)], 8, FE, T(3.61 * s, 1.5, 0), smooth=False)
        dirs = ((-0.7 * s, -0.6, 0.5), (0.25 * s, 0.7, 0.6), (-0.6 * s, 0.5, 0.6), (0.3 * s, -0.8, 0.5),
                (-0.8 * s, 0.1, 0.5), (0.2 * s, 0.6, 0.7))
        for j, k in enumerate((4, 7, 10, 13, 16, 19)):
            d = V(dirs[j]).normalized(); L = (0.75 - 0.06 * j) * (0.55 if d.x * s > 0 else 1.0)
            b = pts[k] + d * (0.12 * sc[k])
            p.thorn(b, d, L, 0.085 * sc[k] + 0.03, EI, 5, bend=(0, 0, 0.16 * L))
            p.thorn(b + d * (L * 0.8) + V((0, 0, 0.1 * L)), d + V((0, 0, 0.45)), L * 0.26, 0.022, FE)
        # yard (a thorn bough) lashed to the mast
        yd = spline([(2.6 * s, 0.93, 5.82), (2.84 * s, 0.95, 5.6), (3.5 * s, 0.97, 5.5), (4.34 * s, 1.0, 5.45)], 4)
        Ny = len(yd)
        p.sweep(yd, ngon(6, 0.06), EI, sc=[0.0] + [0.55 + 0.45 * min(1.0, k / 5) for k in range(1, Ny)], up=(0, 1, 0))
        for k in range(3):
            p.ring((4.17 * s, 1.1, 5.4 + 0.05 * k), (0.2 * s, -0.75 + 0.3 * k, 1), 0.15, 0.016, SE, 4, 10)
        p.sweep([(2.86 * s, 0.95, 5.62), (3.9 * s, 1.03, 6.02)], ngon(4, 0.012), SE)
        ph = 1.3 * s

        def fn(u, v, s=s, ph=ph):
            lf = 0.9 + 0.1 * (1 - abs(2 * ((u * 3) % 1.0) - 1))
            x = 3.36 * s + (u - 0.5) * 1.0 * (1 - 0.05 * v)
            y = 0.9 + 0.1 * v * math.sin(5.5 * v + 2.4 * u + ph) + 0.05 * v * math.sin(u * 6.3 + ph)
            return (x, y, 5.47 - v * 3.7 * lf)
        p.cloth(fn, 12, 18, BA, 0.016)
        for k in range(4):
            p.ring((3.36 * s - 0.42 + 0.28 * k, 0.93, 5.5), (1, 0, 0), 0.065, 0.011, SE, 4, 8)
        p.pxz(holly(0.46, 0.72), 0.838, 0.852, AG, off=(3.36 * s, 0, 4.72))
        # chain swag from mast head to the canopy
        a = V((3.93 * s, 1.03, 5.95)); b = ribs[4 if s > 0 else 0][nseg * 3]
        sw = [a + (b - a) * (k / 10) + V((0, 0, -0.55 * math.sin(PI * k / 10))) for k in range(11)]
        p.chain(sw, 0.16, 0.095, 0.018, FE, 3, 6)
        p.ivy([(3.5 * s, 1.36, 1.2), (3.78 * s, 1.32, 1.9), (3.6 * s, 1.36, 2.5), (3.95 * s, 1.26, 3.1)], rg, 14, 0.13)

    # ---- spear racks on the deck
    for s in (-1, 1):
        xc = 1.95 * s
        for e in (-0.52, 0.52):
            p.box((xc + e, 1.56, 1.78), (0.08, 0.08, 1.16), EI, b=0.018)
            p.thorn((xc + e, 1.56, 2.34), (0, 0, 1), 0.2, 0.04, SH)
        p.beam((xc - 0.6, 1.56, 1.42), (xc + 0.6, 1.56, 1.42), 0.07, 0.07, SH, b=0.015)
        p.beam((xc - 0.6, 1.56, 2.2), (xc + 0.6, 1.56, 2.2), 0.07, 0.07, SH, b=0.015)
        for j in range(5):
            spear(p, (xc - 0.4 + 0.2 * j, 1.49, 1.22), (rg.u(-.02, .02), 0.03, 1), 2.4 + 0.15 * rg.r(), j % 2 == 0)
        leaf_shield(p, T(xc, 1.45, 1.78) @ RX(-0.08) @ MXZ, 0.46, 0.72, th=0.04)

    # ---- the great empty yoke (front left), waiting for the dragon's neck
    My = T(-2.95, 0.05, 2.22) @ RX(-0.16) @ MXZ
    R = 0.85
    yn = My.to_3x3() @ ZV
    arc = lambda a0, a1, n, rr=R, z=0.0: [My @ V((rr * math.cos(a0 + (a1 - a0) * k / n),
                                                 rr * math.sin(a0 + (a1 - a0) * k / n), z)) for k in range(n + 1)]
    A0 = -52 * PI / 180; A1 = PI - A0
    p.sweep(arc(A0, A1, 20), rect(0.3, 0.26, 0.04), EI, up=yn, smooth=False)
    for a in (-40, 15, 62, 118, 165, 220):
        a = a * PI / 180
        p.sweep(arc(a - 0.07, a + 0.07, 2), rect(0.33, 0.29, 0.012), FE, up=yn, smooth=False)
        for rr in (0.75, 0.95):
            p.thorn(My @ V((rr * math.cos(a), rr * math.sin(a), 0.14)), yn, 0.05, 0.022, AG)
    p.lathe([(0.07, -0.19), (0.07, 0.19)], 6, FE, My @ T(0, R + 0.17, 0))
    for k in range(10):
        a = A0 + (A1 - A0) * (k + 0.5) / 10
        c = V((math.cos(a), math.sin(a), 0))
        p.thorn(My @ (c * 0.71), My.to_3x3() @ (-c), 0.24, 0.05, FE)
    for a0, a1 in ((20, 58), (66, 114), (122, 160)):
        p.sweep(arc(a0 * PI / 180, a1 * PI / 180, 5, R, 0.13), rect(0.07, 0.03), SH, sc=[0.3, 1, 1, 1, 1, 0.3], up=yn,
                smooth=False)
    for a in (A0, A1):
        c = V((math.cos(a), math.sin(a), 0)); tg = V((math.sin(a), -math.cos(a), 0)) * (1 if a < 0 else -1)
        e = My @ (c * R)
        p.thorn(e, My.to_3x3() @ (tg - c * 0.6), 0.34, 0.07, FE, 5)
    for s in (-1, 1):
        q = My @ V((s * (R + 0.2), 0.0, 0))
        p.ring(q, yn, 0.11, 0.022, FE, 4, 10)
        p.chain([q + V((0, 0, -0.1)), V((q.x + 0.05 * s, q.y - 0.05, 1.3)), V((q.x + 0.3 * s, q.y - 0.3, 1.26))],
                0.15, 0.09, 0.017, FE, 3, 6)
    p.beam((-3.85, -0.05, 1.29), (-2.05, -0.05, 1.29), 0.3, 0.14, SH, b=0.03)
    for s in (-1, 1):
        p.box((-2.95 + 0.52 * s, -0.05, 1.42), (0.2, 0.3, 0.16), SH, b=0.03)
        p.beam((-2.95 + 0.7 * s, 0.24, 2.5), (-2.95 + 0.7 * s, 1.0, 1.24), 0.09, 0.09, EI, b=0.02, up=(1, 0, 0))

    # ---- chain bollard (front right): the dragon chain runs over the deck edge to the ground
    Mb = T(2.9, -0.1, 0)
    p.lathe([(0.2, 1.2), (0.2, 1.3), (0.15, 1.36), (0.15, 2.0), (0.21, 2.08), (0.21, 2.16), (0.12, 2.24),
             (0.16, 2.34), (0.08, 2.5), (0, 2.64)], 8, SH, Mb, smooth=False)
    p.lathe([(0.2, 2.09), (0.235, 2.09), (0.235, 2.15), (0.2, 2.15)], 8, FE, Mb, closed=True, smooth=False)
    for k in range(4):
        a = k * PI / 2 + 0.4
        p.thorn((2.9 + 0.2 * math.cos(a), -0.1 + 0.2 * math.sin(a), 2.12), (math.cos(a), math.sin(a), 0.7), 0.24,
                0.035, FE, bend=(0, 0, 0.1))
    path = []
    for k in range(33):
        u = k / 32.0; a = 1.2 + u * 2.0 * TAU
        path.append(V((2.9 + 0.245 * math.cos(a), -0.1 + 0.245 * math.sin(a), 1.82 - 0.34 * u)))
    path += spline([path[-1], (3.22, -0.4, 1.33), (3.28, -0.72, 1.3), (3.3, -0.86, 1.0), (3.32, -0.98, 0.45),
                    (3.35, -1.2, 0.12), (3.15, -1.62, 0.1), (2.6, -1.88, 0.1)], 4)[1:]
    p.chain(path, 0.27, 0.165, 0.03, FE, 4, 8, a0=ZV)
    p.ivy([(4.05, -0.76, 0.0), (3.9, -0.74, 0.5), (4.08, -0.74, 0.9), (3.8, -0.78, 1.15)], rg, 14, 0.13)
    p.ivy([(-4.1, 0.2, 0.0), (-4.12, 0.6, 0.6), (-4.1, 1.1, 1.0), (-4.12, 1.5, 1.4)], rg, 12, 0.13, out=(-1, 0, 0))
    return p.finish()


# ----------------------------------------------------------------------------- entry points
def build():
    """returns [Kettenbuehne, Kettenwinde, Waldtor, Waldhalle, Kaefigwagen, Speerstaender]"""
    return [kettenbuehne(), kettenwinde(), waldtor(), waldhalle(), kaefigwagen(), speerstaender()]


if __name__ == "__main__":
    objs = build()
    place = {'Kettenbuehne': (0.0, 7.0, 0.0), 'Kettenwinde': (-3.4, 0.0, 0.0), 'Waldtor': (-8.0, 0.5, 0.0),
             'Waldhalle': (8.2, 0.0, 0.0), 'Kaefigwagen': (0.2, 0.0, 0.0), 'Speerstaender': (3.6, 0.0, 0.0)}
    for ob in objs:
        ob.location = place.get(ob.name, (0.0, 0.0, 0.0))