# Echsenvolk - Drachenwaechter.  Blender 5.x, self-contained (bpy, bmesh, mathutils, math).
# Front faces -Y, Z up, metres.  build() returns 11 separate rigid mesh objects,
# every origin sits exactly on its joint.  Run directly for a preview layout.
import math
import bpy
import bmesh
from mathutils import Vector

MATS = ("Schuppen", "Bauch", "Horn", "Glut", "Fleisch", "Gold", "Leder", "Holz")
SCH, BAU, HOR, GLU, FLE, GOL, LED, HOL = range(8)
_COL = {  # base colour, metallic, roughness, emission strength
    "Schuppen": ((0.045, 0.070, 0.028), 0.0, 0.50, 0.0),
    "Bauch": ((0.520, 0.470, 0.300), 0.0, 0.60, 0.0),
    "Horn": ((0.035, 0.032, 0.036), 0.0, 0.22, 0.0),   # horn, claw, obsidian
    "Glut": ((1.000, 0.330, 0.040), 0.0, 0.40, 7.0),
    "Fleisch": ((0.420, 0.070, 0.080), 0.0, 0.45, 0.0),
    "Gold": ((0.830, 0.540, 0.190), 1.0, 0.32, 0.0),   # bronze-gold
    "Leder": ((0.230, 0.040, 0.032), 0.0, 0.75, 0.0),  # woven sashes, straps
    "Holz": ((0.150, 0.085, 0.045), 0.0, 0.65, 0.0),
}
PI, TAU = math.pi, math.tau
UP = Vector((0.0, 0.0, 1.0))
FRONT = Vector((0.0, -1.0, 0.0))
YAX = Vector((0.0, 1.0, 0.0))
BUDGET = {"EchseKoerper": 7000, "EchseKopf": 4000, "EchseKiefer": 900, "EchseOberarm": 1300,
          "EchseUnterarm": 1300, "EchseSchenkel": 1300, "EchseWade": 1300, "EchseSchwanz": 700,
          "EchseSpeer": 1200, "EchseKrone": 5000, "EchseGlaive": 3000}


def V(x, y, z):
    return Vector((x, y, z))


# ----------------------------------------------------------------------------- helpers
def _fix(bm, faces):
    """Closed shell: make the winding consistent and outward (signed volume)."""
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    c = Vector((0.0, 0.0, 0.0))
    n = 0
    for f in faces:
        for v in f.verts:
            c += v.co
            n += 1
    c /= max(n, 1)
    vol = 0.0
    for f in faces:
        vs = [v.co - c for v in f.verts]
        for i in range(1, len(vs) - 1):
            vol += vs[0].dot(vs[i].cross(vs[i + 1]))
    if vol < 0.0:
        bmesh.ops.reverse_faces(bm, faces=faces)


def _face(bm, vs, mat, out):
    f = bm.faces.new(vs)
    f.material_index = mat
    out.append(f)
    return f


def _perp(t):
    a = UP if abs(t.z) < 0.9 else FRONT
    return (a - t * a.dot(t)).normalized()


def _cr(p0, p1, p2, p3, t):
    return 0.5 * ((2.0 * p1) + (p2 - p0) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * (t * t)
                  + (3.0 * p1 - p0 - 3.0 * p2 + p3) * (t * t * t))


class Loft:
    """Organic tube: rings (centre, rx, r_front, r_back) along a path, Catmull-Rom resampled.
    Angle a: cos -> side axis X, sin -> 'front' axis (r_front where sin>0, r_back otherwise)."""

    def __init__(self, spec, front=None, sub=2):
        P = []
        for e in spec:
            rx = e[1]
            rf = e[2] if len(e) > 2 else rx
            rb = e[3] if len(e) > 3 else rf
            P.append((Vector(e[0]), rx, rf, rb))
        n = len(P)
        R = []
        for i in range(n - 1):
            q = (P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, n - 1)])
            for j in range(sub):
                t = j / sub
                R.append(tuple(_cr(q[0][k], q[1][k], q[2][k], q[3][k], t) for k in range(4)))
        R.append(P[-1])
        self.sub, self.n0, self.m = sub, n, len(R)
        self.c = [r[0] for r in R]
        self.rx = [max(r[1], 1e-4) for r in R]
        self.rf = [max(r[2], 1e-4) for r in R]
        self.rb = [max(r[3], 1e-4) for r in R]
        m = self.m
        if front is None:
            front = _perp((self.c[-1] - self.c[0]).normalized())
        self.T, self.X, self.Y = [], [], []
        for i in range(m):
            t = (self.c[min(i + 1, m - 1)] - self.c[max(i - 1, 0)]).normalized()
            y = (front - t * front.dot(t)).normalized()
            self.T.append(t)
            self.Y.append(y)
            self.X.append(y.cross(t).normalized())

    def ring(self, s):
        u = min(max(s * self.sub, 0.0), self.m - 1.0)
        i = min(int(u), self.m - 2)
        f = u - i
        g = 1.0 - f
        return (self.c[i] * g + self.c[i + 1] * f,
                (self.X[i] * g + self.X[i + 1] * f).normalized(),
                (self.Y[i] * g + self.Y[i + 1] * f).normalized(),
                (self.T[i] * g + self.T[i + 1] * f).normalized(),
                self.rx[i] * g + self.rx[i + 1] * f,
                self.rf[i] * g + self.rf[i + 1] * f,
                self.rb[i] * g + self.rb[i + 1] * f)

    def at(self, s, a, off=0.0):
        c, X, Y, T, rx, rf, rb = self.ring(s)
        ca, sa = math.cos(a), math.sin(a)
        ry = rf if sa >= 0.0 else rb
        n = (X * (ca / rx) + Y * (sa / ry)).normalized()
        return c + X * (rx * ca) + Y * (ry * sa) + n * off, n, T

    def skin(self, bm, seg=12, mat=SCH, cap0="round", cap1="round", matfn=None, prof=None, k=0.8):
        if prof is None:
            prof = [(math.cos(TAU * j / seg), math.sin(TAU * j / seg)) for j in range(seg)]
        seg = len(prof)

        def mk(c, X, Y, rx, rf, rb):
            return [bm.verts.new(c + X * (rx * u) + Y * ((rf if v >= 0.0 else rb) * v)) for u, v in prof]

        def cap(i, sign, kind):
            c, X, Y, T = self.c[i], self.X[i], self.Y[i], self.T[i] * sign
            rx, rf, rb = self.rx[i], self.rf[i], self.rb[i]
            d = k * min(rx, 0.5 * (rf + rb))
            rings = []
            if kind == "round":
                angs = (35.0, 65.0)
            elif kind == "dome":
                angs = (50.0,)
                d *= 0.55
            else:
                angs = ()
                d = 0.0
            for an in angs:
                q = math.radians(an)
                cs = math.cos(q)
                rings.append(mk(c + T * (d * math.sin(q)), X, Y, rx * cs, rf * cs, rb * cs))
            return rings, bm.verts.new(c + T * d)

        r0, pole0 = cap(0, -1.0, cap0)
        r1, pole1 = cap(self.m - 1, 1.0, cap1)
        rows = list(reversed(r0))
        ss = [0.0] * len(r0)
        for i in range(self.m):
            rows.append(mk(self.c[i], self.X[i], self.Y[i], self.rx[i], self.rf[i], self.rb[i]))
            ss.append(i / self.sub)
        rows += r1
        ss += [self.n0 - 1.0] * len(r1)
        out = []

        def mi(s, j):
            if matfn is None:
                return mat
            u = prof[j][0] + prof[(j + 1) % seg][0]
            v = prof[j][1] + prof[(j + 1) % seg][1]
            ln = math.hypot(u, v) or 1.0
            return matfn(s, u / ln, v / ln)

        for j in range(seg):
            jn = (j + 1) % seg
            _face(bm, (pole0, rows[0][jn], rows[0][j]), mi(ss[0], j), out)
            _face(bm, (pole1, rows[-1][j], rows[-1][jn]), mi(ss[-1], j), out)
            for i in range(len(rows) - 1):
                _face(bm, (rows[i][j], rows[i][jn], rows[i + 1][jn], rows[i + 1][j]),
                      mi(0.5 * (ss[i] + ss[i + 1]), j), out)
        _fix(bm, out)
        return self

    def band(self, bm, s0, s1, th, mat, seg=14, a0=0.0, a1=TAU, ns=1, sfun=None, base=0.0, sink=0.006):
        """Bevelled strap / ring / cuff that follows the loft surface."""
        full = (a1 - a0) > TAU - 1e-6
        e = (s1 - s0) * (0.5 / (ns + 1))
        pr = [(s0, base - sink), (s0, base + th * 0.5)]
        for j in range(ns + 1):
            pr.append((s0 + e + (s1 - s0 - 2.0 * e) * j / ns, base + th))
        pr += [(s1, base + th * 0.5), (s1, base - sink)]
        na = seg if full else seg + 1
        cols = []
        for i in range(na):
            a = a0 + (a1 - a0) * i / seg
            ds = sfun(a) if sfun else 0.0
            cols.append([bm.verts.new(self.at(s + ds, a, o)[0]) for s, o in pr])
        out = []
        m = len(pr)
        for i in range(seg):
            A, B = cols[i], cols[(i + 1) % na]
            for j in range(m):
                jn = (j + 1) % m
                _face(bm, (A[j], A[jn], B[jn], B[j]), mat, out)
        if not full:
            _face(bm, cols[0], mat, out)
            _face(bm, list(reversed(cols[-1])), mat, out)
        _fix(bm, out)


def ball(bm, c, r, mat, seg=10, rings=6):
    c = Vector(c)
    r = Vector((r, r, r)) if isinstance(r, (int, float)) else Vector(r)
    top = bm.verts.new(c + V(0, 0, r.z))
    bot = bm.verts.new(c - V(0, 0, r.z))
    rows = []
    for i in range(1, rings):
        q = PI * i / rings
        rows.append([bm.verts.new(c + V(r.x * math.sin(q) * math.cos(TAU * j / seg),
                                        r.y * math.sin(q) * math.sin(TAU * j / seg),
                                        r.z * math.cos(q))) for j in range(seg)])
    out = []
    for j in range(seg):
        jn = (j + 1) % seg
        _face(bm, (top, rows[0][j], rows[0][jn]), mat, out)
        _face(bm, (bot, rows[-1][jn], rows[-1][j]), mat, out)
        for i in range(len(rows) - 1):
            _face(bm, (rows[i][j], rows[i + 1][j], rows[i + 1][jn], rows[i][jn]), mat, out)
    _fix(bm, out)


def keel(bm, p, n, d, l, w, h, mat=SCH, lift=0.35):
    """Keeled scale / plate: base centre p, surface normal n, free tip towards d."""
    d = (d - n * d.dot(n)).normalized()
    s = n.cross(d)
    pts = (p - d * (l * 0.5) - n * (h * 0.7),
           p + s * (w * 0.5) - n * (h * 0.6) - d * (l * 0.05),
           p - s * (w * 0.5) - n * (h * 0.6) - d * (l * 0.05),
           p + d * (l * 0.5) + n * (h * lift),
           p - d * (l * 0.22) + n * (h * 0.55),
           p + d * (l * 0.20) + n * h)
    A, L, R, T, K1, K2 = [bm.verts.new(x) for x in pts]
    out = []
    for vs in ((A, K1, L), (A, R, K1), (L, K1, K2), (R, K2, K1), (L, K2, T), (R, T, K2), (A, L, T, R)):
        _face(bm, vs, mat, out)
    _fix(bm, out)


def spike(bm, a, b, r, mat=HOR, seg=5, bend=None, front=None):
    """Curved tapering horn / claw / tooth from a to b."""
    a, b = Vector(a), Vector(b)
    bend = Vector(bend) if bend is not None else Vector((0.0, 0.0, 0.0))
    spec = [(a, r), (a.lerp(b, 0.45) + bend, r * 0.74), (a.lerp(b, 0.8) + bend * 0.55, r * 0.42), (b, r * 0.07)]
    return Loft(spec, front=front, sub=1).skin(bm, seg=seg, mat=mat, cap0="flat", cap1="flat")


def disc(bm, c, n, r, th, mat=GOL, seg=8):
    """Bevelled coin with a domed face towards n."""
    c, n = Vector(c), Vector(n).normalized()
    spec = [(c - n * (th * 0.5), r * 0.80), (c - n * (th * 0.2), r), (c + n * (th * 0.2), r),
            (c + n * (th * 0.5), r * 0.78)]
    Loft(spec, sub=1).skin(bm, seg=seg, mat=mat, cap0="flat", cap1="dome", k=0.9)


def tube(bm, pts, r, mat, seg=6, front=None, caps="dome"):
    """Round bar along a polyline; r is a number or one radius per point."""
    rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
    Loft([(p, q) for p, q in zip(pts, rs)], front=front, sub=1).skin(bm, seg=seg, mat=mat, cap0=caps, cap1=caps)


def slab(bm, grid, th, mat):
    """Thick sheet (cloth, plate, membrane) from a rows x cols grid of points."""
    nr, nc = len(grid), len(grid[0])
    top, bot = [], []
    for i in range(nr):
        ta, ba = [], []
        for j in range(nc):
            du = grid[i][min(j + 1, nc - 1)] - grid[i][max(j - 1, 0)]
            dv = grid[min(i + 1, nr - 1)][j] - grid[max(i - 1, 0)][j]
            n = du.cross(dv)
            n = n.normalized() if n.length > 1e-9 else UP
            ta.append(bm.verts.new(grid[i][j] + n * (th * 0.5)))
            ba.append(bm.verts.new(grid[i][j] - n * (th * 0.5)))
        top.append(ta)
        bot.append(ba)
    out = []
    for i in range(nr - 1):
        for j in range(nc - 1):
            _face(bm, (top[i][j], top[i][j + 1], top[i + 1][j + 1], top[i + 1][j]), mat, out)
            _face(bm, (bot[i][j], bot[i + 1][j], bot[i + 1][j + 1], bot[i][j + 1]), mat, out)
    for j in range(nc - 1):
        _face(bm, (top[0][j], bot[0][j], bot[0][j + 1], top[0][j + 1]), mat, out)
        _face(bm, (top[-1][j], top[-1][j + 1], bot[-1][j + 1], bot[-1][j]), mat, out)
    for i in range(nr - 1):
        _face(bm, (top[i][0], top[i + 1][0], bot[i + 1][0], bot[i][0]), mat, out)
        _face(bm, (top[i][-1], bot[i][-1], bot[i + 1][-1], top[i + 1][-1]), mat, out)
    _fix(bm, out)


def box(bm, c, size, mat, bev):
    """Axis-aligned box with bevelled edges."""
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    for v in tmp.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bmesh.ops.bevel(tmp, geom=tmp.edges[:], offset=bev, offset_type='OFFSET', segments=1,
                    profile=0.5, affect='EDGES')
    c = Vector(c)
    vm = {v: bm.verts.new(v.co + c) for v in tmp.verts}
    out = []
    for f in tmp.faces:
        _face(bm, [vm[v] for v in f.verts], mat, out)
    tmp.free()
    _fix(bm, out)


def _material(name):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    col, metal, rough, emit = _COL[name]
    m = bpy.data.materials.new(name)
    m.diffuse_color = (col[0], col[1], col[2], 1.0)
    m.metallic = metal
    m.roughness = rough
    try:
        if not m.node_tree:
            m.use_nodes = True
        b = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
        if b is not None:
            b.inputs["Base Color"].default_value = (col[0], col[1], col[2], 1.0)
            b.inputs["Metallic"].default_value = metal
            b.inputs["Roughness"].default_value = rough
            if emit > 0.0:
                b.inputs["Emission Color"].default_value = (col[0], col[1], col[2], 1.0)
                b.inputs["Emission Strength"].default_value = emit
    except Exception:
        pass
    return m


def _finish(name, bm):
    """Smooth shading with sharp creases, metric box-projected UVs, 8 material slots."""
    bm.normal_update()
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        f.smooth = True
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            co = lp.vert.co
            if ax >= ay and ax >= az:
                lp[uv].uv = (co.y, co.z)
            elif ay >= az:
                lp[uv].uv = (co.x, co.z)
            else:
                lp[uv].uv = (co.x, co.y)
    hard = (HOR, GOL, HOL)
    for e in bm.edges:
        fs = e.link_faces
        if len(fs) == 2:
            lim = 0.56 if (fs[0].material_index in hard or fs[1].material_index in hard) else 0.95
            e.smooth = e.calc_face_angle(0.0) < lim
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    old = bpy.data.objects.get(name)
    if old is not None:
        om = old.data
        bpy.data.objects.remove(old, do_unlink=True)
        if om is not None and om.users == 0:
            bpy.data.meshes.remove(om)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for mn in MATS:
        me.materials.append(_material(mn))
    me.update()
    ob = bpy.data.objects.new(name, me)
    ob["triangles"] = tris
    col = bpy.data.collections.get("Echsenvolk")
    if col is None:
        col = bpy.data.collections.new("Echsenvolk")
        bpy.context.scene.collection.children.link(col)
    col.objects.link(ob)
    return ob


# ----------------------------------------------------------------------------- 1 torso
_TORSO = None


def _torso():
    global _TORSO
    if _TORSO is None:
        _TORSO = Loft([((0, 0.012, -0.13), 0.100, 0.080, 0.090),
                       ((0, 0.010, -0.05), 0.185, 0.110, 0.130),
                       ((0, 0.005, 0.03), 0.200, 0.115, 0.135),
                       ((0, -0.005, 0.13), 0.165, 0.105, 0.115),
                       ((0, -0.020, 0.24), 0.160, 0.105, 0.110),
                       ((0, -0.040, 0.35), 0.200, 0.125, 0.125),
                       ((0, -0.055, 0.45), 0.245, 0.140, 0.135),
                       ((0, -0.065, 0.53), 0.250, 0.130, 0.130),
                       ((0, -0.100, 0.60), 0.150, 0.100, 0.105),
                       ((0, -0.160, 0.66), 0.085, 0.080, 0.085)], front=FRONT, sub=2)
    return _TORSO


def _torso_y(x, z, back, off):
    """y of the torso surface (front or back) at a given x, z plus clearance."""
    lo = _torso()
    s = 0.0
    for i in range(lo.m - 1):
        z0, z1 = lo.c[i].z, lo.c[i + 1].z
        if z0 <= z <= z1:
            s = (i + (z - z0) / max(z1 - z0, 1e-9)) / lo.sub
            break
    else:
        s = 0.0 if z < lo.c[0].z else lo.n0 - 1.0
    c, X, Y, T, rx, rf, rb = lo.ring(s)
    q = math.sqrt(max(0.0, 1.0 - (x / rx) ** 2))
    return c.y + rb * q + off if back else c.y - rf * q - off


def _koerper():
    bm = bmesh.new()
    lo = _torso()
    lo.skin(bm, seg=24, mat=SCH, matfn=lambda s, u, v: BAU if (v > 0.5 and 0.6 < s < 8.8) else SCH)
    for sx in (1.0, -1.0):
        ball(bm, (sx * 0.255, -0.04, 0.52), 0.055, SCH, seg=10, rings=6)      # shoulder sockets
        ball(bm, (sx * 0.15, 0.0, -0.02), (0.092, 0.10, 0.10), SCH, seg=10, rings=6)  # hip sockets
    ball(bm, (0.0, 0.13, 0.02), (0.125, 0.115, 0.125), SCH, seg=12, rings=6)   # tail root
    # belly scutes, overlapping downwards
    for j in range(9):
        s0 = 2.95 + j * 0.56
        am = 0.95 if 0 < j < 8 else 0.75
        grid = [[lo.at(s0 + 0.66, PI / 2 + am * 0.9 * (k / 4.0 - 1.0), 0.002)[0] for k in range(9)],
                [lo.at(s0, PI / 2 + am * (k / 4.0 - 1.0), 0.015)[0] for k in range(9)]]
        slab(bm, grid, 0.007, BAU)
    # keeled scales: dorsal ridge and staggered rows on back and shoulders
    j = 0
    s = 2.7
    while s < 8.45:
        fade = 1.0 if s < 7.6 else 0.7
        p, n, T = lo.at(s, -PI / 2)
        keel(bm, p, n, -T, 0.105 * fade, 0.042, 0.036 * fade, SCH, lift=0.9)
        for i in range(3 if s < 7.9 else 2):
            da = (0.17 if j % 2 == 0 else 0.33) + 0.31 * i
            f = (1.0 - 0.1 * i) * fade
            for sg in (1.0, -1.0):
                p, n, T = lo.at(s, -PI / 2 + sg * da)
                keel(bm, p, n, -T, 0.085 * f, 0.068 * f, 0.014, SCH)
        j += 1
        s += 0.5
    # woven belt, gold clasps, loincloth
    lo.band(bm, 2.35, 2.9, 0.012, LED, seg=20)
    p = lo.at(2.62, PI / 2, 0.02)[0]
    box(bm, p, (0.078, 0.024, 0.062), GOL, 0.007)
    box(bm, p + V(0, -0.012, 0), (0.036, 0.012, 0.030), GOL, 0.004)
    for sg in (1.0, -1.0):
        p, n, T = lo.at(2.62, PI / 2 + sg * 0.85, 0.014)
        disc(bm, p, n, 0.032, 0.014, GOL, seg=10)
    zs = (0.05, -0.03, -0.13, -0.23, -0.31, -0.37, -0.42)
    hw = (0.074, 0.072, 0.069, 0.065, 0.056, 0.038, 0.012)
    y0 = (-0.128, -0.137, -0.146, -0.151, -0.151, -0.149, -0.146)
    grid = [[V(hw[i] * (k / 2.0 - 1.0), y0[i] - 0.012 * (1.0 - (k / 2.0 - 1.0) ** 2), zs[i]) for k in range(5)]
            for i in range(7)]
    slab(bm, grid, 0.009, LED)
    box(bm, (0.0, -0.160, -0.265), (0.132, 0.012, 0.022), GOL, 0.004)
    box(bm, (0.0, -0.152, -0.075), (0.150, 0.010, 0.014), GOL, 0.003)
    ball(bm, (0.0, -0.148, -0.437), 0.015, GOL, seg=8, rings=4)
    # short sash ends draped over the hips, gold weights
    for a0 in (0.22, PI - 0.22):
        p, n, T = lo.at(2.5, a0)
        nh = V(n.x, n.y, 0.0).normalized()
        t = nh.cross(UP)
        dz = (0.0, -0.06, -0.14, -0.22, -0.30)
        do = (0.012, 0.055, 0.080, 0.086, 0.088)
        grid = [[p + nh * do[i] + UP * dz[i] + t * (0.036 * (1.0 - 0.1 * i) * (k - 1.0)) for k in range(3)]
                for i in range(5)]
        slab(bm, grid, 0.008, LED)
        box(bm, p + nh * 0.088 + UP * -0.315, (0.022, 0.062, 0.026), GOL, 0.005)
    # diagonal woven sash with clasp, neck torque
    lo.band(bm, 5.35, 6.15, 0.008, LED, seg=28, sfun=lambda a: 2.35 * math.cos(a), base=0.017, sink=0.02)
    p, n, T = lo.at(5.75, PI / 2, 0.03)
    disc(bm, p, n, 0.036, 0.014, GOL, seg=10)
    lo.band(bm, 8.5, 8.75, 0.010, GOL, seg=16)
    return _finish("EchseKoerper", bm)


# ----------------------------------------------------------------------------- 2 head
def _kopf():
    bm = bmesh.new()
    neck = Loft([((0, 0.02, -0.05), 0.070), ((0, 0.0, 0.0), 0.085, 0.080, 0.085),
                 ((0, -0.03, 0.07), 0.074, 0.070, 0.076), ((0, -0.05, 0.13), 0.060)], front=FRONT, sub=2)
    neck.skin(bm, seg=12, mat=SCH, matfn=lambda s, u, v: BAU if v > 0.45 else SCH)
    sk = Loft([((0, 0.02, 0.150), 0.055, 0.050, 0.050),
               ((0, -0.04, 0.160), 0.085, 0.075, 0.060),
               ((0, -0.10, 0.165), 0.095, 0.080, 0.050),
               ((0, -0.17, 0.160), 0.085, 0.070, 0.045),
               ((0, -0.25, 0.150), 0.065, 0.050, 0.035),
               ((0, -0.33, 0.140), 0.050, 0.038, 0.030),
               ((0, -0.40, 0.132), 0.040, 0.030, 0.026),
               ((0, -0.42, 0.129), 0.030, 0.023, 0.021)], front=UP, sub=2)
    sk.skin(bm, seg=16, mat=SCH, k=0.6,
            matfn=lambda s, u, v: FLE if (v < -0.6 and s > 2.2) else SCH)
    for sx in (1.0, -1.0):
        ball(bm, (sx * 0.075, -0.165, 0.179), 0.019, GLU, seg=8, rings=5)                 # eye
        tube(bm, [V(sx * 0.046, -0.225, 0.186), V(sx * 0.076, -0.165, 0.207), V(sx * 0.090, -0.09, 0.215),
                  V(sx * 0.082, -0.02, 0.200)], [0.012, 0.019, 0.02, 0.014], HOR, seg=6, front=UP)  # brow
        ball(bm, (sx * 0.017, -0.412, 0.150), 0.009, SCH, seg=6, rings=4)                  # nostril
        disc(bm, (sx * 0.093, -0.10, 0.125), (sx, 0.0, 0.0), 0.029, 0.014, GOL, seg=10)    # hinge disc
        for i in range(7):                                                                 # upper teeth
            s = 3.1 + i * 0.55
            a = -0.32 if sx > 0 else PI + 0.32
            p = sk.at(s, a, -0.004)[0]
            ln = 0.030 - 0.0022 * i if i != 5 else 0.036
            spike(bm, p, p + V(-sx * 0.003, -0.004, -ln), 0.0075, HOR, seg=4)
    spike(bm, (0.012, -0.425, 0.115), (0.012, -0.430, 0.092), 0.006, HOR, seg=4)
    spike(bm, (-0.012, -0.425, 0.115), (-0.012, -0.430, 0.092), 0.006, HOR, seg=4)
    # swept-back crest frill: five horn spines with pale webbing
    sp = [(V(-0.080, 0.000, 0.180), V(-0.145, 0.085, 0.200), 0.013, V(-0.012, 0, 0.010)),
          (V(-0.046, -0.010, 0.212), V(-0.078, 0.105, 0.285), 0.015, V(-0.004, 0, 0.018)),
          (V(0.0, -0.020, 0.222), V(0.0, 0.115, 0.340), 0.018, V(0, 0, 0.024)),
          (V(0.046, -0.010, 0.212), V(0.078, 0.105, 0.285), 0.015, V(0.004, 0, 0.018)),
          (V(0.080, 0.000, 0.180), V(0.145, 0.085, 0.200), 0.013, V(0.012, 0, 0.010))]
    lofts = [spike(bm, a, b, r, HOR, seg=6, bend=bd, front=UP) for a, b, r, bd in sp]
    lofts[2].band(bm, 0.75, 1.0, 0.004, GOL, seg=6, sink=0.002)
    lofts[1].band(bm, 0.6, 0.8, 0.004, GOL, seg=6, sink=0.002)
    lofts[3].band(bm, 0.6, 0.8, 0.004, GOL, seg=6, sink=0.002)
    for i in range(4):
        A, B = lofts[i], lofts[i + 1]
        grid = []
        for t in (0.0, 0.8, 1.6, 2.35):
            pa, pb = A.ring(t)[0], B.ring(t)[0]
            pm = A.ring(max(t - 0.35, 0.0))[0].lerp(B.ring(max(t - 0.35, 0.0))[0], 0.5)
            grid.append([pa, pm, pb])
        slab(bm, grid, 0.006, BAU)
    # keeled scales along snout, skull and neck
    for i in range(7):
        s = 0.9 + i * 0.75
        p, n, T = sk.at(s, PI / 2)
        f = 1.0 - 0.09 * i
        keel(bm, p, n, -T, 0.055 * f, 0.036 * f, 0.011, SCH, lift=0.6)
        if i < 6:
            for sg in (1.0, -1.0):
                p, n, T = sk.at(s + 0.37, PI / 2 + sg * 0.62)
                keel(bm, p, n, -T, 0.046 * f, 0.034 * f, 0.008, SCH)
    for i in range(3):
        p, n, T = neck.at(0.7 + i * 0.8, -PI / 2)
        keel(bm, p, n, -T, 0.07, 0.04, 0.022, SCH, lift=0.8)
        for sg in (1.0, -1.0):
            p, n, T = neck.at(1.0 + i * 0.8, -PI / 2 + sg * 0.7)
            keel(bm, p, n, -T, 0.06, 0.05, 0.011, SCH)
    return _finish("EchseKopf", bm)


# ----------------------------------------------------------------------------- 3 jaw
def _kiefer():
    bm = bmesh.new()
    jw = Loft([((0, 0.030, -0.030), 0.055, 0.020, 0.028),
               ((0, -0.020, -0.030), 0.080, 0.022, 0.040),
               ((0, -0.100, -0.028), 0.062, 0.016, 0.034),
               ((0, -0.180, -0.027), 0.046, 0.013, 0.026),
               ((0, -0.260, -0.026), 0.034, 0.011, 0.020),
               ((0, -0.305, -0.025), 0.024, 0.009, 0.014)], front=UP, sub=2)
    jw.skin(bm, seg=12, mat=SCH, k=0.6,
            matfn=lambda s, u, v: FLE if v > 0.5 else (BAU if v < -0.45 else SCH))
    Loft([((0, -0.03, -0.014), 0.018, 0.008), ((0, -0.12, -0.011), 0.022, 0.011),
          ((0, -0.21, -0.012), 0.015, 0.008), ((0, -0.255, -0.013), 0.008, 0.005)],
         front=UP, sub=1).skin(bm, seg=6, mat=FLE, cap0="dome", cap1="dome")              # tongue
    for sx in (1.0, -1.0):
        for i in range(6):
            s = 1.4 + i * 0.6
            a = 0.85 if sx > 0 else PI - 0.85
            p = jw.at(s, a, -0.003)[0]
            ln = 0.022 - 0.0015 * i if i != 4 else 0.030
            spike(bm, p, p + V(-sx * 0.002, -0.003, ln), 0.0062, HOR, seg=4)
        p, n, T = jw.at(1.6, -0.9 if sx > 0 else PI + 0.9)
        keel(bm, p, n, -T, 0.05, 0.03, 0.016, HOR, lift=1.0)                              # chin barbs
        p, n, T = jw.at(2.8, -1.0 if sx > 0 else PI + 1.0)
        keel(bm, p, n, -T, 0.04, 0.024, 0.012, HOR, lift=1.0)
    return _finish("EchseKiefer", bm)


# ----------------------------------------------------------------------------- 4/5 arm
def _oberarm():
    bm = bmesh.new()
    lo = Loft([((0.005, 0, 0.030), 0.070, 0.070, 0.070),
               ((0.008, 0, -0.030), 0.080, 0.076, 0.080),
               ((0.006, 0, -0.120), 0.064, 0.064, 0.070),
               ((0.003, 0, -0.200), 0.056, 0.058, 0.062),
               ((0.0, 0, -0.280), 0.050, 0.050, 0.054),
               ((0.0, 0, -0.340), 0.054, 0.052, 0.056),
               ((0.0, 0, -0.372), 0.044, 0.042, 0.044)], front=FRONT, sub=2)
    lo.skin(bm, seg=14, mat=SCH, matfn=lambda s, u, v: BAU if (u < -0.75 and 1.5 < s < 4.6) else SCH)
    p, n, T = lo.at(0.55, 0.0)
    keel(bm, p, n, T, 0.10, 0.06, 0.032, SCH, lift=0.9)
    for j in range(4):
        s = 0.75 + j * 0.45
        for a in ((-1.15, -0.55, 0.55, 1.15) if j % 2 == 0 else (-0.85, 0.0, 0.85)):
            if j == 0 and a == 0.0:
                continue
            p, n, T = lo.at(s, a)
            keel(bm, p, n, T, 0.066, 0.054, 0.012, SCH)
    lo.band(bm, 2.75, 3.15, 0.008, GOL, seg=14)
    lo.band(bm, 2.62, 2.72, 0.004, LED, seg=14)
    lo.band(bm, 3.18, 3.28, 0.004, LED, seg=14)
    return _finish("EchseOberarm", bm)


def _unterarm():
    bm = bmesh.new()
    lo = Loft([((0, 0, 0.030), 0.046),
               ((0, 0, 0.0), 0.054, 0.052, 0.056),
               ((0, 0, -0.070), 0.055, 0.054, 0.058),
               ((0, 0, -0.150), 0.047, 0.046, 0.048),
               ((0, 0, -0.220), 0.039, 0.036, 0.038),
               ((0, 0, -0.265), 0.034, 0.028, 0.030),
               ((0, 0, -0.285), 0.035, 0.026, 0.026)], front=FRONT, sub=2)
    lo.skin(bm, seg=10, mat=SCH, cap1="dome")
    lo.band(bm, 4.2, 4.55, 0.004, LED, seg=10)                       # leather wrist strap
    lo.band(bm, 2.15, 4.1, 0.008, GOL, seg=12, ns=2)                 # bronze vambrace
    lo.band(bm, 2.08, 2.32, 0.006, GOL, seg=10, base=0.007)
    lo.band(bm, 3.92, 4.16, 0.006, GOL, seg=10, base=0.007)
    p, n, T = lo.at(2.75, 0.0, 0.010)
    keel(bm, p, n, -T, 0.15, 0.034, 0.05, GOL, lift=1.25)            # elbow fin
    for a in (-0.7, 0.0, 0.7):
        p, n, T = lo.at(1.35, a)
        keel(bm, p, n, T, 0.06, 0.05, 0.011, SCH)
    # hand: palm above the shaft, three fingers and a thumb wrapped round the Y axis
    ball(bm, (0.002, -0.002, -0.292), (0.043, 0.058, 0.0235), SCH, seg=8, rings=5)
    R = 0.039

    def arc(q, y, rr=R):
        return V(rr * math.cos(q), y, -0.34 + rr * math.sin(q))

    def finger(y, q0, q1, r0):
        n = 6
        spec = [(arc(q0 + (q1 - q0) * i / (n - 1), y), r0 * (1.0 - 0.22 * i / (n - 1))) for i in range(n)]
        Loft(spec, front=YAX, sub=1).skin(bm, seg=5, mat=SCH, cap0="flat", cap1="flat")
        dq = 0.75 if q1 > q0 else -0.75
        spike(bm, arc(q1, y), arc(q1 + dq, y, R * 0.80), r0 * 0.74, HOR, seg=3,
              bend=(arc(q1 + dq * 0.5, y) - arc(q1, y).lerp(arc(q1 + dq, y, R * 0.8), 0.45)) * 0.9, front=YAX)

    for y in (-0.014, 0.019, 0.050):
        finger(y, math.radians(72), math.radians(-150), 0.014)
    finger(-0.047, math.radians(108), math.radians(205), 0.014)
    return _finish("EchseUnterarm", bm)


# ----------------------------------------------------------------------------- 6/7 leg
def _schenkel():
    bm = bmesh.new()
    lo = Loft([((0.0, 0.0, 0.030), 0.075, 0.080, 0.085),
               ((0.004, -0.005, -0.060), 0.090, 0.098, 0.100),
               ((0.004, -0.008, -0.160), 0.083, 0.094, 0.088),
               ((0.002, -0.005, -0.270), 0.069, 0.078, 0.068),
               ((0.0, 0.0, -0.380), 0.057, 0.062, 0.055),
               ((0.0, 0.0, -0.460), 0.058, 0.060, 0.060),
               ((0.0, 0.0, -0.495), 0.046, 0.046, 0.048)], front=FRONT, sub=2)
    lo.skin(bm, seg=14, mat=SCH, matfn=lambda s, u, v: BAU if (u < -0.7 and 0.8 < s < 4.4) else SCH)
    for j in range(6):
        s = 0.75 + j * 0.42
        f = 1.0 - 0.06 * j
        for a in ((-0.5, 0.15, 0.8, 1.45) if j % 2 == 0 else (-0.2, 0.47, 1.12)):
            p, n, T = lo.at(s, a)
            keel(bm, p, n, T, 0.074 * f, 0.058 * f, 0.012, SCH)
    lo.band(bm, 3.35, 3.7, 0.006, LED, seg=14)
    p, n, T = lo.at(3.52, 0.1, 0.010)
    disc(bm, p, n, 0.026, 0.012, GOL, seg=8)
    p, n, T = lo.at(4.85, PI / 2)
    keel(bm, p, n, -T, 0.085, 0.05, 0.024, HOR, lift=1.0)            # knee plate
    return _finish("EchseSchenkel", bm)


def _wade():
    bm = bmesh.new()
    lo = Loft([((0, -0.004, 0.045), 0.045),
               ((0, 0.0, 0.0), 0.056, 0.056, 0.058),
               ((0, 0.035, -0.100), 0.054, 0.050, 0.066),
               ((0, 0.075, -0.210), 0.040, 0.038, 0.044),
               ((0, 0.105, -0.310), 0.037, 0.038, 0.040),
               ((0, 0.060, -0.390), 0.035, 0.033, 0.032),
               ((0, -0.030, -0.450), 0.040, 0.026, 0.028),
               ((0, -0.085, -0.474), 0.046, 0.020, 0.024)], front=FRONT, sub=2)
    lo.skin(bm, seg=12, mat=SCH, cap1="dome",
            matfn=lambda s, u, v: BAU if (v < -0.6 and s > 4.6) else SCH)
    for i, (ang, ln, x0) in enumerate(((-26.0, 0.105, 0.026), (0.0, 0.125, 0.0), (26.0, 0.105, -0.026))):
        q = math.radians(ang)
        d = V(-math.sin(q), -math.cos(q), 0.0)
        b = V(x0, -0.090, -0.480)
        e = b + d * ln + V(0, 0, -0.002)
        Loft([(b, 0.022, 0.018, 0.020), (b.lerp(e, 0.5) + V(0, 0, 0.004), 0.020, 0.017, 0.018),
              (e, 0.016, 0.014, 0.018)], front=UP, sub=1).skin(bm, seg=6, mat=SCH, cap0="flat", cap1="dome")
        spike(bm, e + V(0, 0, 0.004), e + d * 0.062 + V(0, 0, -0.0175), 0.0135, HOR, seg=5,
              bend=V(0, 0, 0.013), front=UP)
    b, e = V(0, -0.02, -0.462), V(0, 0.040, -0.486)
    Loft([(b, 0.016), (e, 0.013, 0.012, 0.014)], front=UP, sub=1).skin(bm, seg=6, mat=SCH, cap0="flat", cap1="dome")
    spike(bm, e, e + V(0, 0.045, -0.0135), 0.011, HOR, seg=4, bend=V(0, 0, 0.010), front=UP)
    spike(bm, (0, 0.125, -0.300), (0, 0.200, -0.262), 0.016, HOR, seg=5, bend=V(0, 0, -0.012), front=UP)  # hock spur
    lo.band(bm, 3.25, 3.65, 0.007, GOL, seg=12)
    lo.band(bm, 2.75, 3.2, 0.004, LED, seg=12)
    for j in range(4):
        s = 1.2 + j * 0.42
        for a in ((PI / 2 - 0.45, PI / 2 + 0.45) if j % 2 else (PI / 2,)):
            p, n, T = lo.at(s, a)
            keel(bm, p, n, T, 0.062, 0.046, 0.012, SCH)
    for a in (-0.25, PI + 0.25):
        p, n, T = lo.at(1.7, a)
        keel(bm, p, n, T, 0.07, 0.05, 0.011, SCH)
    return _finish("EchseWade", bm)


# ----------------------------------------------------------------------------- 8 tail
def _schwanz():
    bm = bmesh.new()
    lo = Loft([((0, 0.0, 0), 0.120), ((0, 0.113, 0), 0.112), ((0, 0.227, 0), 0.104), ((0, 0.340, 0), 0.095)],
              front=UP, sub=2)
    lo.skin(bm, seg=14, mat=SCH, k=0.75, matfn=lambda s, u, v: BAU if v < -0.55 else SCH)
    for i in range(3):
        p, n, T = lo.at(0.42 + i * 1.0, PI / 2)
        keel(bm, p, n, T, 0.125, 0.05, 0.040, SCH, lift=1.0)
    for j in range(5):
        s = 0.25 + j * 0.6
        for da in ((0.5, 1.12) if j % 2 == 0 else (0.82, 1.45)):
            for sg in (1.0, -1.0):
                p, n, T = lo.at(s, PI / 2 + sg * da)
                keel(bm, p, n, T, 0.082, 0.066, 0.013, SCH)
    return _finish("EchseSchwanz", bm)


# ----------------------------------------------------------------------------- weapons
def _lathe_y(bm, pts, mat, seg=8):
    """Turned piece along the Y axis from (y, radius) pairs."""
    Loft([((0, y, 0), r) for y, r in pts], front=UP, sub=1).skin(bm, seg=seg, mat=mat, cap0="flat", cap1="flat")


def _grip(bm, y0, y1, r, seg):
    n = max(2, int(round((y1 - y0) / 0.034)))
    pts = [(y0 + (y1 - y0) * i / n, r + (0.0015 if i % 2 else 0.0003)) for i in range(n + 1)]
    _lathe_y(bm, pts, LED, seg)


def _tassel(bm, y, r, n, ln, seg=3):
    _lathe_y(bm, [(y - 0.02, r * 0.9), (y - 0.008, r * 1.5), (y + 0.008, r * 1.5), (y + 0.02, r * 0.9)], LED, 8)
    for i in range(n):
        q = TAU * (i + 0.5) / n
        d = V(math.cos(q), 0.0, math.sin(q))
        f = 1.0 - 0.18 * (i % 2)
        pts = [V(0, y + 0.01, 0) + d * r * 1.2, V(0, y + ln * 0.4 * f, 0) + d * (r * 2.3),
               V(0, y + ln * 0.75 * f, 0) + d * (r * 2.6), V(0, y + ln * f, 0) + d * (r * 2.4)]
        tube(bm, pts, [0.006, 0.010, 0.009, 0.003], LED, seg=seg, front=d, caps="flat")


def _speer():
    bm = bmesh.new()
    _lathe_y(bm, [(-0.94, 0.022), (0.90, 0.022)], HOL, 8)
    _grip(bm, -0.17, 0.17, 0.0222, 8)
    for y in (-0.52, 0.50):
        _lathe_y(bm, [(y - 0.02, 0.0225), (y - 0.014, 0.027), (y + 0.014, 0.027), (y + 0.02, 0.0225)], GOL, 8)
    _lathe_y(bm, [(0.83, 0.0225), (0.85, 0.031), (0.89, 0.034), (0.915, 0.024), (0.95, 0.003)], GOL, 8)
    _lathe_y(bm, [(-0.97, 0.014), (-0.945, 0.021), (-0.87, 0.026), (-0.85, 0.032), (-0.82, 0.032),
                  (-0.80, 0.0235)], GOL, 8)
    for sx in (1.0, -1.0):                                              # hooked lugs
        spike(bm, (sx * 0.018, -0.885, 0), (sx * 0.088, -0.975, 0), 0.013, GOL, seg=5,
              bend=V(sx * 0.024, 0.02, 0), front=UP)
    # leaf blade: obsidian ('Horn' slot) with a gold midrib
    ts = (0.0, 0.07, 0.19, 0.34, 0.50, 0.66, 0.81, 0.93, 1.0)
    ws = (0.026, 0.048, 0.068, 0.076, 0.069, 0.055, 0.037, 0.018, 0.0025)
    prof = [(1, 0), (0.5, 0.62), (0, 1), (-0.5, 0.62), (-1, 0), (-0.5, -0.62), (0, -1), (0.5, -0.62)]
    Loft([((0, -0.93 - 0.42 * t, 0), w, 0.0115 - 0.0085 * t) for t, w in zip(ts, ws)], front=UP, sub=1).skin(
        bm, mat=HOR, cap0="flat", cap1="flat", prof=prof)
    Loft([((0, -0.925, 0), 0.016, 0.017), ((0, -1.05, 0), 0.012, 0.015), ((0, -1.17, 0), 0.007, 0.011),
          ((0, -1.25, 0), 0.002, 0.006)], front=UP, sub=1).skin(
        bm, mat=GOL, cap0="flat", cap1="flat", prof=[(1, 0), (0, 1), (-1, 0), (0, -1)])
    _tassel(bm, -0.775, 0.024, 7, 0.19)
    return _finish("EchseSpeer", bm)


def _crescent(bm, O, Rm, q0, q1, n, wfun, flip):
    """Claw crescent in the XY plane; gold binding on the inner edge, ember line on the spine."""
    O = Vector(O)
    mid, inner, ember, wid, thk = [], [], [], [], []
    for i in range(n + 1):
        u = i / n
        q = q0 + (q1 - q0) * u
        r = V(-math.cos(q) if flip else math.cos(q), math.sin(q), 0.0)
        w = wfun(u)
        th = 0.0025 + 0.017 * math.sqrt(max(w, 0.0) / 0.1)
        mid.append(O + r * Rm)
        inner.append(O + r * (Rm - w * 0.97))
        ember.append(O + r * (Rm - w * 0.3))
        wid.append(w)
        thk.append(th)
    sg = -1.0 if flip else 1.0
    prof = [(sg, 0), (-0.3 * sg, 1), (-sg, 0), (-0.3 * sg, -1)]
    Loft([(m, w, t) for m, w, t in zip(mid, wid, thk)], front=UP, sub=1).skin(
        bm, mat=HOR, cap0="flat", cap1="flat", prof=prof)
    Loft([(p, 0.004 + w * 0.13, 0.004 + t * 0.75) for p, w, t in zip(inner, wid, thk)], front=UP, sub=1).skin(
        bm, seg=6, mat=GOL, cap0="dome", cap1="dome")
    a, b = int(n * 0.1), int(n * 0.9)
    Loft([(p, 0.0065, t + 0.0035) for p, t in zip(ember[a:b + 1], thk[a:b + 1])], front=UP, sub=1).skin(
        bm, mat=GLU, cap0="flat", cap1="flat", prof=[(1, 0), (0, 1), (-1, 0), (0, -1)])


def _glaive():
    bm = bmesh.new()
    _lathe_y(bm, [(-1.70, 0.030), (1.08, 0.030)], HOL, 10)
    _grip(bm, -0.22, 0.22, 0.0302, 10)
    _grip(bm, 0.52, 0.80, 0.0302, 10)
    for y in (-0.72, 0.36, 0.94):
        _lathe_y(bm, [(y - 0.024, 0.0305), (y - 0.016, 0.037), (y + 0.016, 0.037), (y + 0.024, 0.0305)], GOL, 10)
    _lathe_y(bm, [(1.04, 0.0305), (1.06, 0.040), (1.105, 0.045), (1.135, 0.032), (1.2, 0.004)], GOL, 10)
    _lathe_y(bm, [(-1.775, 0.004), (-1.735, 0.024), (-1.71, 0.043), (-1.68, 0.045), (-1.66, 0.036),
                  (-1.25, 0.036), (-1.23, 0.046), (-1.19, 0.046), (-1.17, 0.036), (-1.12, 0.036),
                  (-1.10, 0.044), (-1.08, 0.0305)], GOL, 10)
    _crescent(bm, (-0.10, -1.479, 0), 0.30, math.radians(66), math.radians(-90), 22,
              lambda u: 0.030 * (1.0 - u) + 0.085 * math.sin(PI * u) ** 0.9 + 0.0015, False)
    _crescent(bm, (0.07, -1.47, 0), 0.21, math.radians(62), math.radians(-62), 14,
              lambda u: 0.022 + 0.05 * math.sin(PI * u) ** 0.9, True)
    for z in (1.0, -1.0):                                               # rivet bosses of the gold setting
        for y in (-1.21, -1.69):
            disc(bm, (0.0, y, z * 0.040), (0, 0, z), 0.024, 0.014, GOL, seg=8)
    _tassel(bm, -1.045, 0.032, 6, 0.24, seg=4)
    return _finish("EchseGlaive", bm)


# ----------------------------------------------------------------------------- 10 crown
def _collar_pt(phi, v):
    """High collar surface: phi 0 = back (+Y), v 0 = bottom, 1 = top rim."""
    zt = 0.645 + 0.17 * math.cos(phi * 0.5) ** 4
    f = v ** 0.8
    ax = 0.205 + (0.245 - 0.205) * f + 0.012 * math.sin(PI * v)
    ay = 0.150 + (0.175 - 0.150) * f + 0.012 * math.sin(PI * v)
    cy = -0.085 + 0.055 * f
    return V(ax * math.sin(phi), cy + ay * math.cos(phi), 0.585 + (zt - 0.585) * v)


def _krone():
    bm = bmesh.new()
    pm = math.radians(140.0)
    nc = 20
    grid = [[_collar_pt(-pm + 2.0 * pm * j / nc, v) for j in range(nc + 1)] for v in (0.0, 0.36, 0.7, 1.0)]
    slab(bm, grid, 0.012, GOL)
    tube(bm, grid[3], 0.0095, GOL, seg=6, front=UP)
    tube(bm, grid[0], 0.0075, GOL, seg=5, front=UP)
    for row, (v, cnt, l, w) in enumerate(((0.36, 9, 0.135, 0.100), (0.80, 8, 0.170, 0.104))):
        for i in range(cnt):
            phi = math.radians(118.0) * (2.0 * (i + 0.5) / cnt - 1.0)
            fz = 0.45 + 0.55 * math.cos(phi * 0.5) ** 4
            p = _collar_pt(phi, v)
            du = _collar_pt(phi + 0.02, v) - _collar_pt(phi - 0.02, v)
            dv = _collar_pt(phi, v + 0.03) - _collar_pt(phi, v - 0.03)
            n = dv.cross(du).normalized()
            if n.dot(V(p.x, p.y + 0.08, 0.0)) < 0.0:
                n = -n
            keel(bm, p + n * 0.007, n, dv, l * (0.55 + 0.45 * fz), w, 0.022, HOR, lift=0.9 + 0.5 * row)
    # layered pauldrons
    for sx in (1.0, -1.0):
        C = V(sx * 0.30, -0.04, 0.52)

        def pd(al, be, R):
            return C + V(sx * math.sin(be) * math.cos(al), math.sin(al), math.cos(be) * math.cos(al)) * R

        for i, (b0, b1, R, am, mat) in enumerate(((-28.0, 30.0, 0.108, 72.0, GOL), (16.0, 62.0, 0.121, 66.0, HOR),
                                                   (48.0, 100.0, 0.134, 58.0, HOR))):
            g = []
            for r in range(4):
                t = r / 3.0
                be = math.radians(b0 + (b1 - b0) * t)
                g.append([pd(math.radians(am * (1.0 - 0.12 * t) * (k / 3.0 - 1.0)), be, R + 0.022 * t * t)
                          for k in range(7)])
            slab(bm, g, 0.010, mat)
            tube(bm, g[3], 0.0075, GOL, seg=5, front=UP)
            bm_ = math.radians(b0 + (b1 - b0) * 0.55)
            p = pd(0.0, bm_, R + 0.011)
            n = (p - C).normalized()
            d = pd(0.0, bm_ + 0.3, R) - p
            keel(bm, p, n, d, 0.10, 0.05, 0.024, mat, lift=0.8)
            if i == 2:
                for al in (-36.0, 0.0, 36.0):                           # hanging gold discs
                    e = pd(math.radians(al), math.radians(100.0), R + 0.022)
                    nn = V(e.x - C.x, e.y - C.y, 0.0).normalized()
                    tube(bm, [e, e + V(0, 0, -0.03)], 0.004, GOL, seg=4, caps="flat")
                    disc(bm, e + V(0, 0, -0.05) + nn * 0.004, nn, 0.024, 0.008, GOL, seg=8)
        spike(bm, pd(0.0, math.radians(22.0), 0.105), C + V(sx * 0.15, 0.03, 0.27), 0.026, HOR, seg=6,
              bend=V(sx * 0.03, -0.01, -0.02))
        spike(bm, pd(math.radians(38.0), math.radians(30.0), 0.105), C + V(sx * 0.15, 0.13, 0.19), 0.018, HOR,
              seg=5, bend=V(sx * 0.02, 0.0, -0.015))
    # chain of gold discs across the chest, ember stone in the centre
    ends = _collar_pt(pm, 0.3)
    chain = []
    for i in range(9):
        t = i / 8.0
        x = ends.x * (1.0 - 2.0 * t)
        z = ends.z - 0.17 * math.sin(PI * t) ** 0.8
        chain.append(V(x, _torso_y(x, z, False, 0.045), z))
    tube(bm, chain, 0.005, GOL, seg=4, front=FRONT, caps="flat")
    for i in range(1, 8):
        big = (i == 4)
        r = 0.046 if big else 0.027
        c = chain[i] + V(0, -0.004, -r * 0.8)
        disc(bm, c, (0.0, -1.0, 0.12), r, 0.010, GOL, seg=12 if big else 8)
        if big:
            ball(bm, c + V(0, -0.008, 0), (0.017, 0.010, 0.017), GLU, seg=8, rings=4)
    # short cape of woven gold cloth down the back
    def cape(x, v, off=0.0):
        hw = 0.215 - 0.045 * v
        q = x * hw
        zb = 0.205 - 0.10 * abs(x) ** 1.5
        z = 0.60 + (zb - 0.60) * v
        y = _torso_y(q, z, True, 0.058 + 0.02 * v) + 0.011 * math.cos(x * 4.0 * PI) * (0.3 + 0.7 * v) + off
        return V(q, y, z)

    g = [[cape(k / 6.0 - 1.0, r / 8.0) for k in range(13)] for r in range(9)]
    slab(bm, g, 0.008, GOL)
    for v0 in (0.30, 0.62):
        gb = [[cape(k / 6.0 - 1.0, v0 + dv, 0.006) for k in range(13)] for dv in (0.0, 0.055)]
        slab(bm, gb, 0.006, LED)
    for k in range(0, 13, 2):
        p = g[8][k]
        disc(bm, p + V(0, 0.004, -0.02), (0, 1, 0), 0.017, 0.007, GOL, seg=6)
    return _finish("EchseKrone", bm)


# ----------------------------------------------------------------------------- public
def build():
    """Build all parts at the world origin (each origin = its joint). Returns the 11 objects."""
    global _TORSO
    _TORSO = None
    return [_koerper(), _kopf(), _kiefer(), _oberarm(), _unterarm(), _schenkel(), _wade(), _schwanz(),
            _speer(), _krone(), _glaive()]


def _inst(name, src, parent, loc, rot=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0)):
    ob = bpy.data.objects.new(name, src.data if src is not None else None)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    ob.scale = scale
    bpy.data.collections["Echsenvolk"].objects.link(ob)
    return ob


def assemble(objs, name, loc, champion=False):
    """Preview only: linked copies posed the way the game code would chain the joints."""
    o = {ob.name: ob for ob in objs}
    r = math.radians
    k = 1.22 if champion else 1.0
    root = _inst(name, None, None, loc, scale=(k, k, k))
    body = _inst(name + "_Koerper", o["EchseKoerper"], root, (0, 0, 0.905), (r(-6), 0, 0))
    head = _inst(name + "_Kopf", o["EchseKopf"], body, (0, -0.16, 0.66), (r(8), 0, 0))
    _inst(name + "_Kiefer", o["EchseKiefer"], head, (0, -0.10, 0.12), (r(-14), 0, 0))
    if champion:
        _inst(name + "_Krone", o["EchseKrone"], body, (0, 0, 0))
    for sx in (1.0, -1.0):
        m = (sx, 1.0, 1.0)
        ua = _inst(name + "_Oberarm", o["EchseOberarm"], body, (sx * 0.30, -0.04, 0.52), (r(18), r(-sx * 14), 0), m)
        fa = _inst(name + "_Unterarm", o["EchseUnterarm"], ua, (0, 0, -0.34), (r(-55), 0, 0))
        if sx > 0:
            w = o["EchseGlaive"] if champion else o["EchseSpeer"]
            _inst(name + "_Waffe", w, fa, (0, 0, -0.34), (r(-34 if champion else -28), r(-12), 0))
        th = _inst(name + "_Schenkel", o["EchseSchenkel"], body, (sx * 0.15, 0, -0.02), (r(-26 + sx * 6), 0, 0), m)
        _inst(name + "_Wade", o["EchseWade"], th, (0, 0, -0.46), (r(30), 0, 0))
    par, pos, sc = body, (0, 0.14, 0.02), 1.0
    for i in range(4):
        par = _inst(name + "_Schwanz%d" % i, o["EchseSchwanz"], par, pos, (r(-16 + 5 * i), 0, r(7 * i)),
                    (sc, sc, sc))
        pos, sc = (0, 0.34, 0), 0.79
    return root


def preview(objs):
    """Lay the parts out in a row (front towards -Y) and stand two posed figures behind them."""
    x = 0.0
    for ob in objs:
        w = max(ob.dimensions.x, 0.12)
        ob.location = (x + w * 0.5, 0.0, 1.0)
        x += w + 0.22
    assemble(objs, "Vorschau_Krieger", (x * 0.5 - 1.0, 3.0, 0.0), False)
    assemble(objs, "Vorschau_Champion", (x * 0.5 + 1.0, 3.0, 0.0), True)


if __name__ == "__main__":
    for _o in [q for q in bpy.data.objects if q.name.startswith("Vorschau_")]:
        bpy.data.objects.remove(_o, do_unlink=True)
    _parts = build()
    for _p in _parts:
        print("%-14s %5d / %5d tris" % (_p.name, _p["triangles"], BUDGET[_p.name]))
    preview(_parts)