# Orc siege camp props ("Aschenhaeute") - Blender 5.x, deterministic, bpy/bmesh/mathutils/math only.
# build() -> [Neunbanner, Wurfmaschine, Zelt, Pfahltor, Waffenstapel]; front = -Y, Z up, metres.
import bpy, bmesh, math
from math import sin, cos, pi, radians
from mathutils import Vector, Matrix, Euler

MATS = [('Eiche', (0.21, 0.13, 0.075), 0.0, 0.85), ('Leder', (0.34, 0.21, 0.12), 0.0, 0.8),
        ('Knochen', (0.80, 0.75, 0.62), 0.0, 0.6), ('Eisen', (0.07, 0.07, 0.08), 0.9, 0.55),
        ('Seil', (0.50, 0.40, 0.24), 0.0, 0.9), ('Banner', (0.42, 0.03, 0.025), 0.0, 0.9),
        ('Asche', (0.56, 0.56, 0.54), 0.0, 0.95), ('Silber', (0.78, 0.82, 0.86), 1.0, 0.3),
        ('Fels', (0.25, 0.24, 0.23), 0.0, 0.9)]
EI, LE, KN, FE, SE, BA, AS, SI, FL = range(9)
FRONT = pi / 2          # Euler X rotation that turns local +Z towards -Y (local +Y becomes up)


def V(*a):
    return Vector(a)


def TM(loc=(0, 0, 0), rot=(0, 0, 0), sc=1.0):
    if not hasattr(sc, '__len__'):
        sc = (sc, sc, sc)
    return Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((sc[0], sc[1], sc[2], 1.0))


def RZ(a):
    return Matrix.Rotation(a, 4, 'Z')


def frame(o, x, z):
    """Matrix with local Z along z, local X near x, origin o."""
    z = Vector(z).normalized()
    x = Vector(x)
    x = x - z * x.dot(z)
    if x.length < 1e-6:
        x = z.orthogonal()
    x.normalize()
    y = z.cross(x)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2], M[i][3] = x[i], y[i], z[i], o[i]
    return M


class Rng:
    def __init__(self, seed):
        self.s = (seed * 2654435761 + 12345) & 0xFFFFFFFF
        for _ in range(4):
            self.r()

    def r(self):
        self.s = (1664525 * self.s + 1013904223) & 0xFFFFFFFF
        return ((self.s >> 8) & 0xFFFFFF) / 16777216.0

    def u(self, a, b):
        return a + (b - a) * self.r()

    def s_(self, a):
        return (self.r() * 2.0 - 1.0) * a


class Bld:
    """Mesh builder: every part is a closed shell, so normals can be made consistent at the end."""

    def __init__(self, name, seed):
        self.name = name
        self.bm = bmesh.new()
        self.rng = Rng(seed)

    # ---------------------------------------------------------------- primitives
    def add(self, co, fs, mat, smooth=True, M=None):
        bm = self.bm
        vs = [bm.verts.new((M @ Vector(c)) if M is not None else c) for c in co]
        for k, f in enumerate(fs):
            try:
                fa = bm.faces.new([vs[i] for i in f])
            except ValueError:
                continue
            fa.material_index = mat[k] if isinstance(mat, list) else mat
            fa.smooth = smooth

    def box(self, sx, sy, sz, M, mat, ch=0.02, tp=(1.0, 1.0), smooth=False):
        """Chamfered box; tp scales X/Y at the +Z end (taper)."""
        h = (sx / 2, sy / 2, sz / 2)

        def tap(c):
            t = (c[2] / h[2] + 1) * 0.5
            return (c[0] * (1 + (tp[0] - 1) * t), c[1] * (1 + (tp[1] - 1) * t), c[2])
        if ch <= 0:
            co = [tap(((1 if k & 1 else -1) * h[0], (1 if k & 2 else -1) * h[1], (1 if k & 4 else -1) * h[2]))
                  for k in range(8)]
            fs = [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]]
            self.add(co, fs, mat, smooth, M)
            return
        ch = min(ch, min(h) * 0.45)
        co, fs = [], []
        for k in range(8):
            sg = [1 if (k >> i) & 1 else -1 for i in range(3)]
            for a in range(3):
                co.append(tap(tuple(sg[i] * (h[i] - (0 if i == a else ch)) for i in range(3))))
        for a in range(3):
            b, c = (a + 1) % 3, (a + 2) % 3
            for sa in (0, 1):
                ks = [(sa << a) | (sb << b) | (sc << c) for sb, sc in ((0, 0), (1, 0), (1, 1), (0, 1))]
                fs.append([3 * k + a for k in ks])
            for sb in (0, 1):
                for sc in (0, 1):
                    k0 = (sb << b) | (sc << c)
                    k1 = k0 | (1 << a)
                    fs.append([3 * k0 + b, 3 * k1 + b, 3 * k1 + c, 3 * k0 + c])
        for k in range(8):
            fs.append([3 * k, 3 * k + 1, 3 * k + 2])
        self.add(co, fs, mat, smooth, M)

    def tube(self, pts, rad, n, mat, caps=True, smooth=True, jit=0.0, flat=1.0, fx=1.0, rot=0.0,
             hint=None, closed=False):
        """Sweep an n-gon along a path (parallel transport frame)."""
        P = [Vector(p) for p in pts]
        m = len(P)
        if not isinstance(rad, (list, tuple)):
            rad = [rad] * m

        def tan(i):
            if closed:
                t = P[(i + 1) % m] - P[(i - 1) % m]
            elif i == 0:
                t = P[1] - P[0]
            elif i == m - 1:
                t = P[-1] - P[-2]
            else:
                t = (P[i + 1] - P[i]).normalized() + (P[i] - P[i - 1]).normalized()
            return t.normalized()
        t0 = tan(0)
        if hint is None:
            hint = Vector((0, 0, 1)) if abs(t0.z) < 0.8 else Vector((1, 0, 0))
        nx = Vector(hint)
        co, fs = [], []
        for i in range(m):
            t = tan(i)
            nx = nx - t * nx.dot(t)
            if nx.length < 1e-6:
                nx = t.orthogonal()
            nx.normalize()
            ny = t.cross(nx)
            for j in range(n):
                a = rot + 2 * pi * j / n
                r = rad[i] * (1 + self.rng.s_(jit))
                co.append(P[i] + nx * (cos(a) * r * fx) + ny * (sin(a) * r * flat))
        for i in range(m if closed else m - 1):
            i2 = (i + 1) % m
            for j in range(n):
                j2 = (j + 1) % n
                fs.append([i * n + j, i * n + j2, i2 * n + j2, i2 * n + j])
        if caps and not closed:
            fs.append([n - 1 - j for j in range(n)])
            fs.append([(m - 1) * n + j for j in range(n)])
        self.add(co, fs, mat, smooth)

    def lathe(self, prof, n, mat, M=None, smooth=True, jit=0.0, rot=0.0, out=None):
        """Revolve (r, z) profile around local Z; 'out' = optional unit outline replacing the circle."""
        co, fs, mats = [], [], []
        m = len(prof)
        for (r, z) in prof:
            for j in range(n):
                k = 1 + self.rng.s_(jit)
                if out:
                    x, y = out[j]
                else:
                    a = rot + 2 * pi * j / n
                    x, y = cos(a), sin(a)
                co.append((x * r * k, y * r * k, z))
        for i in range(m - 1):
            for j in range(n):
                j2 = (j + 1) % n
                fs.append([i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j])
                mats.append(mat[i] if isinstance(mat, list) else mat)
        mb, mt = mats[0], mats[-1]
        fs.append([n - 1 - j for j in range(n)])
        mats.append(mb)
        fs.append([(m - 1) * n + j for j in range(n)])
        mats.append(mt)
        self.add(co, fs, mats, smooth, M)

    def sheet(self, G, th, mat, smooth=True):
        """Grid of points -> thin closed slab (cloth, hide)."""
        R, C = len(G), len(G[0])
        G = [[Vector(p) for p in row] for row in G]
        fr, bk = [], []
        for i in range(R):
            for j in range(C):
                du = G[min(i + 1, R - 1)][j] - G[max(i - 1, 0)][j]
                dv = G[i][min(j + 1, C - 1)] - G[i][max(j - 1, 0)]
                nn = du.cross(dv)
                nn = nn.normalized() if nn.length > 1e-9 else Vector((0, 0, 1))
                fr.append(G[i][j] + nn * (th * 0.5))
                bk.append(G[i][j] - nn * (th * 0.5))
        N = R * C
        fs = []
        for i in range(R - 1):
            for j in range(C - 1):
                a, b, c, d = i * C + j, i * C + j + 1, (i + 1) * C + j + 1, (i + 1) * C + j
                fs.append([a, b, c, d])
                fs.append([N + d, N + c, N + b, N + a])
        for j in range(C - 1):
            fs.append([j + 1, j, N + j, N + j + 1])
            a, b = (R - 1) * C + j, (R - 1) * C + j + 1
            fs.append([a, b, N + b, N + a])
        for i in range(R - 1):
            a, b = i * C, (i + 1) * C
            fs.append([a, b, N + b, N + a])
            a, b = i * C + C - 1, (i + 1) * C + C - 1
            fs.append([b, a, N + a, N + b])
        self.add(fr + bk, fs, mat, smooth)

    # ---------------------------------------------------------------- building blocks
    def log(self, p0, p1, r, mat=EI, n=7, r1=None, bend=0.0, tip=0.0, jit=0.06, mid=2):
        """Rough log with chamfered ends; tip>0 sharpens the p1 end over that length."""
        p0, p1 = Vector(p0), Vector(p1)
        r1 = r if r1 is None else r1
        d = p1 - p0
        L = d.length
        ax = d / L
        s1 = ax.orthogonal().normalized()
        s2 = ax.cross(s1)
        ph = self.rng.u(0, 6.283)
        side = s1 * cos(ph) + s2 * sin(ph)
        c = min(r * 0.35, L * 0.1)
        ts = [0.0, c / L] + [(k + 1) / (mid + 1) for k in range(mid)] + [1 - c / L, 1.0]
        pts, rad = [], []
        for k, t in enumerate(ts):
            pts.append(p0 + d * t + side * (sin(t * pi) * bend))
            rr = r + (r1 - r) * t
            rad.append(rr * 0.78 if k in (0, len(ts) - 1) else rr)
        if tip > 0:
            tl = min(tip, L * 0.3)
            pts[-2] = p0 + d * (1 - tl / L)
            rad[-2] = r1
            rad[-1] = r1 * 0.07
        self.tube(pts, rad, n, mat, jit=jit, rot=self.rng.u(0, 1))

    def blob(self, M, mat, n=7, rings=4, jit=0.12):
        prof = []
        for i in range(rings + 1):
            th = 0.2 + (pi - 0.4) * i / rings
            prof.append((sin(th), -cos(th)))
        self.lathe(prof, n, mat, M=M, jit=jit, rot=self.rng.u(0, 6))

    def spike(self, p, d, ln, r, mat=FE, n=4, flat=1.0):
        p = Vector(p)
        d = Vector(d).normalized()
        self.tube([p, p + d * ln * 0.55, p + d * ln], [r, r * 0.62, r * 0.06], n, mat, flat=flat, smooth=False)

    def bone(self, p0, p1, r=0.022, n=5):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        ts = (0, 0.07, 0.2, 0.8, 0.93, 1.0)
        rs = (1.3, 1.8, 1.0, 1.0, 1.8, 1.3)
        self.tube([p0 + d * t for t in ts], [r * k for k in rs], n, KN, jit=0.08)

    def wrap(self, c, axis, r, turns=3.0, rr=0.016, mat=SE):
        """Rope lashing: helix around an axis."""
        c = Vector(c)
        ax = Vector(axis).normalized()
        u = ax.orthogonal().normalized()
        v = ax.cross(u)
        k = 7
        N = int(turns * k)
        pts = []
        for i in range(N + 1):
            a = 2 * pi * i / k
            pts.append(c + ax * ((i / k - turns / 2) * rr * 2.1) + (u * cos(a) + v * sin(a)) * (r + rr * 0.6))
        self.tube(pts, rr, 4, mat, hint=ax)

    def rope(self, p0, p1, sag=0.1, r=0.014, seg=6, mat=SE):
        p0, p1 = Vector(p0), Vector(p1)
        pts = [p0.lerp(p1, i / seg) - Vector((0, 0, sag * 4 * (i / seg) * (1 - i / seg))) for i in range(seg + 1)]
        self.tube(pts, r, 4, mat)

    def ring(self, M, R, r, seg, n, mat, flat=1.0, fx=1.0, rot=pi / 4):
        """Torus in the local XZ plane."""
        pts = [M @ Vector((R * cos(2 * pi * i / seg), 0, R * sin(2 * pi * i / seg))) for i in range(seg)]
        self.tube(pts, r, n, mat, closed=True, hint=M.to_3x3() @ Vector((0, 1, 0)), flat=flat, fx=fx, rot=rot,
                  smooth=n > 4)

    def chain(self, p0, p1, sag=0.2, link=0.11, wr=0.013, n=3):
        p0, p1 = Vector(p0), Vector(p1)

        def P(t):
            return p0.lerp(p1, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
        L = sum((P((i + 1) / 12) - P(i / 12)).length for i in range(12))
        cnt = max(2, int(L / (link * 0.7)))
        for i in range(cnt):
            a, b = P(i / cnt), P((i + 1) / cnt)
            d = (b - a).normalized()
            s = d.orthogonal().normalized()
            if i % 2:
                s = d.cross(s)
            nrm = d.cross(s)
            mid = (a + b) * 0.5
            hl, hw = link * 0.5, link * 0.3
            loop = [mid + d * (hl * x) + s * (hw * y) for x, y in
                    ((1, 0), (0.5, 1), (-0.5, 1), (-1, 0), (-0.5, -1), (0.5, -1))]
            self.tube(loop, wr, n, FE, closed=True, hint=nrm, smooth=False)

    def cloth(self, a, c, ln, mat, cols=4, rows=6, tat=0.5, wav=0.07, th=0.014, sway=0.0):
        """Torn banner hanging from the edge a-c."""
        a, c = Vector(a), Vector(c)
        r = self.rng
        w = c - a
        nrm = Vector((w.y, -w.x, 0))
        nrm = nrm.normalized() if nrm.length > 1e-6 else Vector((0, -1, 0))
        wd = w.normalized()
        ph = r.u(0, 6.283)
        lens = [ln * (1 - tat * r.r() ** 1.4) for _ in range(cols + 1)]
        G = []
        for i in range(rows + 1):
            t = i / rows
            row = []
            for j in range(cols + 1):
                u = j / cols
                p = a + w * u + Vector((sway * t * t, 0, -lens[j] * t))
                p += nrm * (wav * sin(ph + t * 4.5 + u * 2.6) * t) + wd * ((0.5 - u) * 0.1 * t * w.length)
                row.append(p)
            G.append(row)
        self.sheet(G, th, mat)

    def drape(self, path, wdir, hw, mat, cols=3, th=0.022, rag=0.05, wav=0.012):
        """Hide / cloth strip following a path, ragged long edges."""
        wd = Vector(wdir).normalized()
        r = self.rng
        G = []
        for p in path:
            p = Vector(p)
            row = []
            for j in range(cols + 1):
                u = j / cols * 2 - 1
                e = r.s_(rag) if j in (0, cols) else 0.0
                row.append(p + wd * (u * (hw + e)) + Vector((0, 0, r.s_(wav))))
            G.append(row)
        self.sheet(G, th, mat)

    # ---------------------------------------------------------------- props inside props
    def shield(self, M, r=0.33, n=10):
        """Orc round shield: planks, iron rim and boss. Local +Z = face."""
        prof = [(r * 0.3, -0.025), (r * 0.97, -0.025), (r, 0.0), (r * 0.97, 0.03), (r * 0.86, 0.036),
                (r * 0.3, 0.058), (r * 0.26, 0.075), (r * 0.15, 0.125), (r * 0.03, 0.135)]
        self.lathe(prof, n, [EI, FE, FE, FE, EI, FE, FE, FE], M=M, jit=0.025, rot=self.rng.u(0, 1))

    def elfshield(self, M, h=0.5, n=12):
        """Looted elven leaf shield (silver). Local +Y = tip up, +Z = face."""
        out = []
        for j in range(n):
            t = 2 * pi * j / n
            y = cos(t)
            out.append((0.5 * sin(t) * abs(sin(t)) ** 0.8 * (1 + 0.3 * y), y))
        prof = [(h * 0.25, -0.02), (h * 0.96, -0.02), (h, 0.0), (h * 0.95, 0.022), (h * 0.84, 0.018),
                (h * 0.42, 0.055), (h * 0.05, 0.07)]
        self.lathe(prof, n, SI, M=M, out=out)
        self.tube([M @ V(0, -h * 0.8, 0.045), M @ V(0, 0, 0.075), M @ V(0, h * 0.85, 0.045)],
                  [0.008, 0.02, 0.008], 4, SI, smooth=False)

    def skull(self, M, hi=False, jaw=True):
        """Orc skull with lower tusks. Local -Y = face, +Z = up, about 0.25 m."""
        n, rg = (8, 4) if hi else (6, 3)
        ch = 0.012 if hi else 0.0
        self.blob(M @ TM((0, 0.02, 0.02), (0, 0, 0), (0.105, 0.125, 0.1)), KN, n=n, rings=rg, jit=0.04)
        self.box(0.17, 0.06, 0.04, M @ TM((0, -0.085, 0.0), (0.3, 0, 0)), KN, ch=ch)
        self.box(0.1, 0.09, 0.09, M @ TM((0, -0.085, -0.085)), KN, ch=ch, tp=(0.65, 0.8))
        if hi:
            for sx in (-1, 1):
                self.box(0.04, 0.07, 0.035, M @ TM((sx * 0.078, -0.06, -0.055)), KN, ch=0.008)
        if jaw:
            self.box(0.13, 0.1, 0.035, M @ TM((0, -0.07, -0.148)), KN, ch=ch)
            for sx in (-1, 1):
                self.tube([M @ V(sx * 0.055, -0.11, -0.14), M @ V(sx * 0.07, -0.135, -0.08),
                           M @ V(sx * 0.076, -0.13, -0.015)], [0.018, 0.014, 0.003], 4 if hi else 3, KN)

    def beast(self, M, sc=1.0, horn=1.0):
        """Horned beast skull trophy. Local -Y = snout."""
        M = M @ TM((0, 0, 0), (0, 0, 0), sc)
        self.blob(M @ TM((0, 0.03, 0), (0, 0, 0), (0.16, 0.2, 0.14)), KN, n=8, rings=4, jit=0.05)
        self.box(0.2, 0.13, 0.36, M @ TM((0, -0.3, -0.06), (FRONT + 0.25, 0, 0)), KN, ch=0.02, tp=(0.5, 0.6))
        self.box(0.3, 0.07, 0.06, M @ TM((0, -0.13, 0.05), (0.35, 0, 0)), KN, ch=0.015)
        for sx in (-1, 1):
            pts = [(sx * 0.12, 0.03, 0.07), (sx * 0.33, 0.05, 0.14), (sx * 0.5, 0.0, 0.36),
                   (sx * 0.5, -0.08, 0.62 * horn), (sx * 0.4, -0.14, 0.82 * horn)]
            self.tube([M @ Vector(p) for p in pts], [k * sc for k in (0.06, 0.055, 0.044, 0.028, 0.005)], 6, KN)
            for k in range(3):
                p = M @ V(sx * (0.075 - 0.012 * k), -0.22 - 0.08 * k, -0.13 - 0.02 * k)
                self.spike(p, M.to_3x3() @ V(0, -0.2, -1), 0.07 * sc, 0.014 * sc, KN, n=3)

    def helmet(self, M):
        """Elven helmet (silver) with crest."""
        self.lathe([(0.105, 0), (0.118, 0.08), (0.1, 0.17), (0.055, 0.225), (0.012, 0.3)], 8, SI, M=M)
        self.box(0.012, 0.2, 0.09, M @ TM((0, 0.02, 0.24), (0.5, 0, 0)), SI, ch=0.004, tp=(1, 0.4))
        for sx in (-1, 1):
            self.box(0.012, 0.07, 0.11, M @ TM((sx * 0.1, -0.05, -0.04)), SI, ch=0.004, tp=(1, 0.5))

    def spear(self, p0, p1, head=0.3):
        p0, p1 = Vector(p0), Vector(p1)
        d = (p1 - p0).normalized()
        b = p1 - d * head
        self.log(p0, b + d * 0.04, 0.02, EI, n=5, jit=0.03, mid=1)
        self.tube([b, b + d * head * 0.25, b + d * head * 0.5, p1], [0.02, 0.055, 0.045, 0.004], 4, FE,
                  flat=0.28, smooth=False)
        self.wrap(b - d * 0.03, d, 0.02, turns=2, rr=0.008)

    def axe(self, p0, p1, blade=0.26, side=(1, 0, 0), double=False):
        p0, p1 = Vector(p0), Vector(p1)
        d = (p1 - p0).normalized()
        self.log(p0, p1, 0.024, EI, n=5, jit=0.03, mid=1)
        sd = Vector(side)
        sd = (sd - d * sd.dot(d)).normalized()
        hp = p1 - d * 0.13
        for sg in ((1, -1) if double else (1,)):
            M = frame(hp + sd * sg * 0.015, d.cross(sd * sg), sd * sg)
            self.box(0.045, 0.12, blade, M @ TM((0, 0, blade * 0.5)), FE, ch=0.008, tp=(0.1, 2.1))
        self.wrap(hp, d, 0.026, turns=2.5, rr=0.009)

    def chair(self, M, broken=1):
        """Slender elven chair (wood, silver top rail), partly broken."""
        self.box(0.44, 0.42, 0.045, M @ TM((0, 0, 0.45)), EI, ch=0.012)
        k = 0
        for sx in (-1, 1):
            for sy in (-1, 1):
                k += 1
                if k == broken:
                    self.box(0.045, 0.045, 0.16, M @ TM((sx * 0.18, sy * 0.17, 0.35), (0.2, 0.3, 0)), EI, ch=0.008)
                    continue
                self.box(0.045, 0.045, 0.45, M @ TM((sx * 0.18, sy * 0.17, 0.225)), EI, ch=0.008, tp=(1.3, 1.3))
            self.box(0.04, 0.04, 0.62, M @ TM((sx * 0.19, 0.19, 0.77), (-0.1, 0, 0)), EI, ch=0.008)
        self.box(0.46, 0.035, 0.1, M @ TM((0, 0.225, 1.06), (-0.1, 0, 0)), SI, ch=0.01)
        for x in (-0.09, 0.02, 0.11):
            self.box(0.03, 0.02, 0.5, M @ TM((x, 0.2, 0.76), (-0.1, 0, 0)), EI, ch=0)

    def table(self, M):
        self.box(1.3, 0.7, 0.06, M @ TM((0, 0, 0.72)), EI, ch=0.015)
        self.box(1.34, 0.05, 0.035, M @ TM((0, -0.34, 0.72)), SI, ch=0.008)
        for sx, sy in ((-1, -1), (1, -1), (1, 1)):
            self.box(0.07, 0.07, 0.7, M @ TM((sx * 0.55, sy * 0.27, 0.35)), EI, ch=0.012, tp=(1.4, 1.4))

    def chest(self, M, w=0.6):
        self.box(w, 0.36, 0.26, M @ TM((0, 0, 0.13)), EI, ch=0.015)
        self.box(w + 0.02, 0.38, 0.09, M @ TM((0, 0.05, 0.31), (-0.35, 0, 0)), EI, ch=0.03)
        for x in (-w * 0.3, w * 0.3):
            self.box(0.05, 0.385, 0.275, M @ TM((x, 0, 0.133)), SI, ch=0.006)

    # ---------------------------------------------------------------- finish
    def finish(self, coll, mats):
        bm = self.bm
        for v in bm.verts:                      # nothing below the ground plane
            if v.co.z < 0.0:
                v.co.z = 0.0
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.normal_update()
        uv = bm.loops.layers.uv.new('UVMap')
        for f in bm.faces:                      # box projection, 1 UV unit = 1 m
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
        old = bpy.data.objects.get(self.name)
        if old is not None:
            om = old.data
            bpy.data.objects.remove(old, do_unlink=True)
            if om is not None and om.users == 0:
                bpy.data.meshes.remove(om)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        try:
            me.set_sharp_from_angle(angle=radians(38))
        except Exception:
            pass
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        return ob


# ==================================================================== 4  Pfahltor
def make_gate():
    b = Bld('Pfahltor', 7)
    r = b.rng
    H = [2.75, 3.05, 2.6, 3.3, 2.9, 3.12, 2.55, 3.2, 2.7, 3.3, 2.95, 2.62, 3.1]
    xs = []
    for i, h in enumerate(H):                                   # sharpened stakes, flat feet at z=0
        x = -1.8 + 3.6 * i / (len(H) - 1) + r.s_(0.015)
        rad = 0.13 + r.u(0, 0.02)
        y = 0.04 + r.s_(0.012)
        xs.append(x)
        b.log((x, y, 0), (x + r.s_(0.04) * (0 if i in (0, 12) else 1), y, h), rad, EI, n=7, r1=rad * 0.92,
              bend=0.02, tip=0.5, jit=0.06)
    for z, dz in ((0.72, 0.02), (2.2, -0.03)):                  # cross logs + lashings + rear iron straps
        b.log((-1.97, -0.15, z), (1.97, -0.15, z + dz), 0.06, EI, n=7, bend=0.008, jit=0.04)
        for i in (1, 6, 11):
            b.wrap((xs[i], -0.15, z + dz * (i / 12)), (1, 0, 0), 0.062, turns=2, rr=0.012)
        b.box(3.9, 0.025, 0.09, TM((0, 0.2, z)), FE, ch=0.006)
    # wagon wheel, one spoke broken
    W = TM((0.1, -0.155, 1.47), (FRONT, 0, 0)) @ RZ(0.2)
    WY = W @ TM((0, 0, 0), (-FRONT, 0, 0))                      # ring() works in local XZ
    b.ring(WY, 0.56, 0.06, 16, 4, EI)
    for k in range(8):
        a = 2 * pi * k / 8
        d = V(cos(a), sin(a), 0)
        if k == 5:
            b.log(W @ (d * 0.08), W @ (d * 0.27), 0.028, EI, n=5, mid=0)
            continue
        b.log(W @ (d * 0.07), W @ (d * 0.53), 0.028, EI, n=5, mid=0, jit=0.03)
    b.lathe([(0.04, -0.05), (0.1, -0.05), (0.11, 0.03), (0.07, 0.08), (0.03, 0.088)], 8, [EI, EI, FE, FE], M=W)
    for k in (0, 2, 3, 6):
        a = 2 * pi * (k + 0.5) / 8
        b.box(0.13, 0.15, 0.096, W @ RZ(a) @ TM((0, 0.56, 0)), FE, ch=0.008)
    # looted elven shields nailed on
    for (x, z, rot, h) in ((-1.2, 1.3, 0.25, 0.42), (1.28, 1.42, -0.4, 0.38)):
        b.elfshield(TM((x, -0.15, z), (FRONT, 0, 0)) @ RZ(rot), h=h)
        b.spike((x, -0.2, z + 0.1), (0, -1, 0), 0.045, 0.02, FE)
    # chains draped to the wheel
    b.chain((-1.75, -0.2, 2.24), (-0.32, -0.2, 1.93), sag=0.3, link=0.125)
    b.chain((0.52, -0.2, 1.95), (1.8, -0.2, 2.2), sag=0.26, link=0.125)
    # skulls spitted on the short stakes
    for i in (2, 6, 11):
        b.skull(TM((xs[i], 0.03, H[i] - 0.1), (0.15, 0, r.s_(0.4)), 1.12), hi=True)
    # scrap blades and plates
    for (x, rz) in ((-1.5, 0.25), (-0.62, -0.2), (0.5, 0.15), (0.78, -0.3), (1.52, 0.3)):
        b.box(0.075, 0.02, 0.55, TM((x, -0.105, 2.42), (0, rz, 0)), FE, ch=0.005, tp=(0.08, 1))
    for (x, z, w, h, rz) in ((-1.2, 0.33, 0.62, 0.34, 0.08), (0.2, 0.3, 0.5, 0.3, -0.1), (1.35, 0.38, 0.55, 0.4, 0.05)):
        b.box(w, 0.022, h, TM((x, -0.112, z), (0, rz, 0)), FE, ch=0.008, tp=(0.85, 1))
        for sx in (-1, 1):
            for sz in (-1, 1):
                b.box(0.03, 0.02, 0.03, TM((x + sx * w * 0.36, -0.128, z + sz * h * 0.36)), FE, ch=0)
    # rags
    b.cloth((-0.98, -0.215, 2.15), (-0.62, -0.215, 2.15), 0.75, BA, cols=3, rows=5, wav=0.012, th=0.012)
    b.cloth((0.9, -0.215, 2.14), (1.12, -0.215, 2.14), 0.5, AS, cols=2, rows=4, wav=0.012, th=0.012)
    return b


# ==================================================================== 5  Waffenstapel
def make_rack():
    b = Bld('Waffenstapel', 11)
    r = b.rng
    for sx in (-1, 1):                                          # crossed end frames
        x = sx * 0.62
        b.log((x, -0.42, 0), (x + sx * 0.02, 0.27, 1.44), 0.05, EI, n=6, bend=0.012)
        b.log((x + sx * 0.085, 0.42, 0), (x + sx * 0.07, -0.27, 1.4), 0.05, EI, n=6, bend=0.012)
        b.wrap((x + sx * 0.04, 0.0, 0.865), (1, 0, 0), 0.085, turns=3, rr=0.014)
        b.wrap((x + sx * 0.02, -0.34, 0.31), (0, 1, 0.3), 0.06, turns=2, rr=0.012)
    b.log((-0.86, 0, 0.99), (0.86, 0, 1.0), 0.045, EI, n=7, bend=0.012)            # top rail
    b.log((-0.84, -0.34, 0.3), (0.84, -0.34, 0.32), 0.035, EI, n=6)                # front rail
    b.log((-0.8, 0.36, 0.31), (0.84, 0.36, 0.29), 0.035, EI, n=6)                  # rear rail
    # spears leaning on the top rail
    tops = [1.47, 1.6, 1.4, 1.55, 1.44]
    for i, zt in enumerate(tops):
        x = -0.52 + 0.13 * i + r.s_(0.015)
        p0 = V(x, -0.55 + r.s_(0.02), 0)
        d = (V(x + r.s_(0.03), -0.073, 1.0) - p0).normalized()
        b.spear(p0, p0 + d * (zt / d.z), head=0.3 + r.u(-0.04, 0.05))
        if i == 1:
            q = p0 + d * (1.22 / d.z)
            b.cloth(q + V(-0.01, -0.03, 0), q + V(0.13, -0.03, 0.01), 0.42, BA, cols=2, rows=4, wav=0.03, th=0.012)
        if i == 3:
            q = p0 + d * (1.2 / d.z)
            b.rope(q, q + V(0.03, -0.03, -0.14), 0.0, 0.007, 2)
            b.bone(q + V(0.0, -0.03, -0.13), q + V(0.07, -0.03, -0.3), 0.014)
    # axes
    b.axe((0.16, 0.56, 0), (0.15, 0.0, 1.3), blade=0.25, side=(1, 0, 0))
    b.axe((0.5, -0.56, 0), (0.44, -0.02, 1.26), blade=0.2, side=(-1, 0, 0), double=True)
    # shields
    b.shield(TM((-0.42, -0.45, 0.335), (FRONT - 0.5, 0, 0)), r=0.34, n=11)
    b.shield(TM((0.2, -0.47, 0.28), (FRONT - 0.42, 0, 0.1)), r=0.27)
    b.shield(TM((0.745, 0.02, 0.6), (0, pi / 2, 0)), r=0.3)
    b.rope((0.7, 0.02, 0.9), (0.7, 0.02, 1.38), 0.0, 0.009, 2)
    # looted elven sword, hilt up
    S = frame(V(-0.79, -0.42, 0.0), (1, 0, 0), V(0.0, 0.36, 1.1))
    b.box(0.055, 0.014, 0.82, S @ TM((0, 0, 0.41), (pi, 0, 0)), SI, ch=0.004, tp=(0.15, 1))
    b.box(0.2, 0.03, 0.03, S @ TM((0, 0, 0.835)), SI, ch=0.008)
    b.box(0.028, 0.028, 0.17, S @ TM((0, 0, 0.93)), LE, ch=0.006)
    b.blob(S @ TM((0, 0, 1.035), (0, 0, 0), 0.03), SI, n=5, rings=3, jit=0)
    # hide over the rear rail, skull, bones, rag, whetstone
    b.drape([(0.32, 0.27, 0.03), (0.32, 0.325, 0.2), (0.32, 0.36, 0.355), (0.32, 0.41, 0.3), (0.32, 0.45, 0.06)],
            (1, 0, 0), 0.27, LE, cols=3, rag=0.04)
    b.skull(TM((-0.6, 0.25, 1.46), (0.1, 0, -0.5), 0.92), hi=True)
    for (x, ln) in ((-0.74, 0.3), (0.4, 0.22)):
        b.rope((x, 0, 0.99), (x, 0.03, 0.99 - ln), 0.0, 0.007, 2)
        b.bone((x - 0.07, 0.03, 0.98 - ln), (x + 0.09, 0.03, 0.96 - ln), 0.016)
    b.cloth((-0.3, 0.045, 1.0), (-0.12, 0.045, 1.0), 0.34, AS, cols=2, rows=4, wav=0.02, th=0.012)
    b.blob(TM((0.02, -0.76, 0.055), (0, 0, 0.4), (0.13, 0.08, 0.06)), FL, n=7, rings=3, jit=0.1)
    return b


# ==================================================================== 3  Zelt
def tent_surf(phi, t, off=0.0):
    """phi=0 is the front (-Y); t=0 hem .. 1 smoke hole ring."""
    ridge = 0.5 - 0.5 * cos(7 * phi)
    k = (1 - 0.10 * sin(pi * t)) * (1 - 0.08 * sin(pi * t) * (1 - ridge))
    rx = (1.36 + (0.2 - 1.36) * t) * k + off
    ry = (1.15 + (0.2 - 1.15) * t) * k + off
    return Vector((rx * sin(phi), 0.05 + 0.05 * t - ry * cos(phi), 0.02 + 1.96 * t))


def make_tent():
    b = Bld('Zelt', 23)
    r = b.rng
    C, R = 30, 7
    G = []
    for i in range(R + 1):                                      # hide shell with A-shaped door and smoke hole
        t = i / R
        p0 = 0.42 * max(0.0, 1 - t / 0.62) + 0.03
        row = []
        for j in range(C + 1):
            p = tent_surf(p0 + (2 * pi - 2 * p0) * j / C, t)
            if i == 0:
                p.z += r.u(0, 0.05)
            row.append(p + V(r.s_(0.012), r.s_(0.012), r.s_(0.012)))
        G.append(row)
    b.sheet(G, 0.03, LE)
    for k in range(1, 6):                                       # poles crossing above the smoke hole
        phi = (k + 0.5) * 2 * pi / 7
        a, c = tent_surf(phi, 0, -0.05), tent_surf(phi, 1, -0.05)
        d = (c - a).normalized()
        a.z = 0
        b.log(a, c + d * (0.22 + 0.08 * ((k * 3) % 5)), 0.04, EI, n=6, r1=0.028, bend=0.02, mid=2)
    b.wrap((0, 0.1, 2.14), (0, 0, 1), 0.09, turns=3, rr=0.016)
    for sx, top in ((1, 2.42), (-1, 2.3)):                      # crossed tusks framing the door
        pts = [(sx * 0.68, -1.12, 0), (sx * 0.63, -1.0, 0.7), (sx * 0.43, -0.76, 1.3), (sx * 0.13, -0.42, 1.84),
               (-sx * 0.1, -0.2, top - 0.17), (-sx * 0.2, -0.12, top)]
        b.tube(pts, [0.1, 0.095, 0.08, 0.06, 0.034, 0.006], 7, KN, jit=0.03)
        b.ring(TM((sx * 0.655, -1.06, 0.36), (0.12, -sx * 0.08, 0)) @ TM((0, 0, 0), (FRONT, 0, 0)), 0.105, 0.022, 8, 4, FE)
    b.wrap((0.0, -0.33, 1.95), (0.3, 1, 0.4), 0.075, turns=2.5, rr=0.014)
    b.skull(TM((0, -0.55, 1.72), (0.2, 0, 0.1), 1.25), hi=True)
    # seams: stitches, and patches sewn over holes
    for phi in (1.35, 2.25, 3.14, 4.05, 4.94):
        for i in range(8):
            t = 0.06 + i * 0.105
            b.tube([tent_surf(phi - 0.04 / (1.1 - t), t - 0.012, 0.028), tent_surf(phi + 0.04 / (1.1 - t), t + 0.012, 0.028)],
                   0.008, 3, SE, smooth=False)
    for j in range(22):
        phi = 0.75 + j * (2 * pi - 1.5) / 21
        b.tube([tent_surf(phi, 0.43, 0.028), tent_surf(phi + 0.02, 0.5, 0.028)], 0.008, 3, SE, smooth=False)
    for (pa, pb, ta, tb, m) in ((0.75, 1.2, 0.12, 0.38, LE), (5.0, 5.5, 0.5, 0.78, AS), (2.5, 2.95, 0.55, 0.8, LE),
                                (1.5, 1.85, 0.6, 0.85, LE)):
        Gp = [[tent_surf(pa + (pb - pa) * j / 3 + r.s_(0.02), ta + (tb - ta) * i / 3 + r.s_(0.01), 0.03)
               for j in range(4)] for i in range(4)]
        b.sheet(Gp, 0.016, m)
        for i in range(4):
            for j in range(4):
                if i in (0, 3) or j in (0, 3):
                    q = Gp[i][j]
                    b.tube([q + V(0, 0, 0.035), q + V(0.0, 0, -0.035)], 0.008, 3, SE, smooth=False)
    # door flap pushed aside, rags
    b.cloth((-0.02, -0.76, 1.3), (0.52, -0.99, 0.98), 0.95, AS, cols=4, rows=6, tat=0.3, wav=0.05, th=0.02, sway=0.12)
    top = tent_surf(3.5 * 2 * pi / 7, 1, -0.05)
    b.cloth(top + V(0.0, -0.03, 0.4), top + V(0.3, -0.05, 0.36), 0.55, BA, cols=3, rows=5, wav=0.05, th=0.012)
    # hem stones
    for k in range(9):
        phi = 0.85 + k * 0.6 + r.s_(0.1)
        p = tent_surf(phi, 0, 0.03)
        s = r.u(0.07, 0.11)
        b.blob(TM((p.x, p.y, s * 0.55), (r.s_(0.3), r.s_(0.3), r.u(0, 3)), (s * 1.2, s, s * 0.75)), FL, n=6, rings=3)
    # spear with a looted helmet and a leaning elven shield by the door
    b.spear((1.02, -1.1, 0), (1.12, -1.0, 1.75), head=0.3)
    b.helmet(TM((1.105, -1.02, 1.35), (0.2, 0.25, 0.3)))
    b.elfshield(TM((-1.02, -1.02, 0.42), (FRONT - 0.45, 0, 0)) @ RZ(0.15) @ RZ(pi * 0), h=0.42)
    b.bone((-0.75, -1.2, 0.03), (-0.45, -1.24, 0.03), 0.02)
    return b


# ==================================================================== 2  Wurfmaschine
def make_catapult():
    b = Bld('Wurfmaschine', 5)
    r = b.rng
    for sx in (-1, 1):
        b.log((sx * 0.55, -1.22, 0.52), (sx * 0.55, 1.22, 0.52), 0.1, EI, n=8, bend=0.01)      # side beams
        for sy in (-1, 1):                                                                        # solid wheels
            W = TM((sx * 0.85, sy * 0.78, 0.42), (0, sx * pi / 2, 0))
            b.lathe([(0.05, -0.07), (0.4, -0.07), (0.42, -0.045), (0.42, 0.045), (0.4, 0.07), (0.13, 0.07),
                     (0.11, 0.1), (0.04, 0.1)], 11, [EI, EI, EI, EI, EI, FE, FE], M=W, jit=0.02, rot=r.u(0, 1))
            a = r.u(0, 3)
            for off in (-0.17, 0.17):
                b.box(0.07, 0.74, 0.03, W @ RZ(a) @ TM((off, 0, 0.082)), EI, ch=0.008)
            b.box(0.2, 0.2, 0.012, W @ RZ(a + 0.8) @ TM((0.22, 0.05, 0.076)), FE, ch=0.004)
        # uprights, braces, winch posts
        b.log((sx * 0.55, -0.3, 0.55), (sx * 0.5, -0.53, 1.82), 0.085, EI, n=7, r1=0.07)
        b.log((sx * 0.56, -1.16, 0.6), (sx * 0.52, -0.5, 1.42), 0.055, EI, n=6)
        b.log((sx * 0.56, 0.45, 0.6), (sx * 0.52, -0.42, 1.25), 0.05, EI, n=6)
        b.wrap((sx * 0.5, -0.525, 1.62), (0.1, 0, 1), 0.1, turns=3, rr=0.016)
        b.log((sx * 0.55, 0.95, 0.55), (sx * 0.55, 0.97, 1.0), 0.07, EI, n=6)
        # torsion washers with tightening bars
        Wm = TM((sx * 0.66, -0.15, 0.62), (0, sx * pi / 2, 0))
        b.lathe([(0.05, 0), (0.15, 0), (0.15, 0.035), (0.09, 0.06), (0.04, 0.06)], 8, FE, M=Wm)
        b.box(0.035, 0.46, 0.035, Wm @ RZ(0.6 * sx) @ TM((0, 0, 0.08)), FE, ch=0.008)
        # scrap plates on the beams
        b.box(0.02, 0.5, 0.2, TM((sx * 0.655, 0.25 * sx - 0.6, 0.53), (0.0, 0, 0.0)), FE, ch=0.006, tp=(1, 0.8))
    for y in (-0.78, 0.78):
        b.log((-0.94, y, 0.42), (0.94, y, 0.42), 0.055, EI, n=6, jit=0.03)                       # axles
    b.log((-0.7, -1.05, 0.69), (0.7, -1.05, 0.69), 0.08, EI, n=7)                                # frame cross logs
    b.log((-0.7, 1.12, 0.68), (0.7, 1.12, 0.68), 0.075, EI, n=7)
    b.log((-0.68, 0.2, 0.68), (0.68, 0.22, 0.68), 0.065, EI, n=6)
    for k in range(4):                                                                           # rear deck planks
        b.box(0.26, 0.82, 0.045, TM((-0.4 + 0.265 * k, 0.66, 0.765), (0, 0, r.s_(0.03))), EI, ch=0.01)
    # stop beam with hide padding
    b.log((-0.72, -0.53, 1.62), (0.72, -0.53, 1.64), 0.08, EI, n=7)
    b.lathe([(0.085, -0.22), (0.125, -0.2), (0.135, 0), (0.125, 0.2), (0.085, 0.22)], 8, LE,
            M=TM((0, -0.53, 1.63), (0, pi / 2, 0)), jit=0.04)
    for x in (-0.17, 0.17):
        b.wrap((x, -0.53, 1.63), (1, 0, 0), 0.128, turns=2, rr=0.012)
    # twisted rope bundle
    for k in range(3):
        pts = []
        for i in range(13):
            u = i / 12
            a = u * 2 * pi * 2.5 + k * 2 * pi / 3
            pts.append((-0.62 + 1.24 * u, -0.15 + 0.05 * cos(a), 0.62 + 0.05 * sin(a)))
        b.tube(pts, 0.045, 4, SE)
    # throwing arm, raised against the stop beam
    A0, A1 = V(0, -0.1, 0.42), V(0, -0.6, 2.5)
    ad = (A1 - A0).normalized()
    b.log(A0, A1, 0.08, EI, n=8, r1=0.05, bend=0.015, jit=0.04)
    for t in (0.5, 1.25, 1.95):
        c = A0 + ad * t
        b.lathe([(0.07, -0.03), (0.092, -0.025), (0.092, 0.025), (0.07, 0.03)], 8, FE, M=frame(c, (1, 0, 0), ad))
    b.tube([A1 - ad * 0.04, A1 + ad * 0.04 + V(0, 0.0, 0), A1 + V(0, -0.07, 0.085), A1 + V(0, -0.14, 0.03)],
           [0.022, 0.02, 0.016, 0.005], 4, FE, smooth=False)
    b.cloth(A1 - ad * 0.45 + V(-0.03, 0.06, 0), A1 - ad * 0.45 + V(0.12, 0.1, 0), 0.5, AS, cols=2, rows=4, wav=0.04,
            th=0.012)
    # sling with boulder
    Bc = V(0, -0.86, 1.14)
    b.blob(TM(Bc, (0.3, 0.2, 0), (0.18, 0.17, 0.155)), FL, n=8, rings=4, jit=0.1)
    b.lathe([(0.03, -0.185), (0.12, -0.15), (0.185, -0.06), (0.2, 0.03)], 8, LE, M=TM(Bc, (0, 0, 0.3)), jit=0.05)
    for sx in (-1, 1):
        b.rope(A1 + V(sx * 0.015, -0.02, -0.02), Bc + V(sx * 0.19, 0, 0.03), 0.0, 0.013, 4)
    # winch with handspikes and haul rope
    b.log((-0.66, 0.96, 0.9), (0.66, 0.96, 0.9), 0.07, EI, n=8, jit=0.03)
    b.wrap((0.05, 0.96, 0.9), (1, 0, 0), 0.075, turns=3, rr=0.018)
    for sx, a in ((-1, 0.5), (1, 1.4)):
        for k in range(2):
            d = V(0, cos(a + k * pi / 2), sin(a + k * pi / 2))
            c = V(sx * 0.74, 0.96, 0.9)
            b.log(c - d * 0.24, c + d * 0.24, 0.02, EI, n=5, mid=0, jit=0.02)
    hp = A0 + ad * 1.25
    b.rope((0.05, 0.93, 0.975), hp + V(0, 0.09, 0), 0.22, 0.014, 7)
    # front: scrap spikes, looted shield, skull, bones
    for (x, rz, ln) in ((-0.3, -0.25, 0.28), (-0.12, 0.1, 0.32), (0.04, -0.05, 0.25), (0.6, 0.3, 0.3)):
        b.box(0.07, 0.02, ln, TM((x, -1.12 - ln * 0.2, 0.74 + ln * 0.25), (FRONT - 0.9, 0, rz)), FE, ch=0.005, tp=(0.08, 1))
    b.elfshield(TM((0.3, -1.165, 0.56), (FRONT - 0.08, 0, 0)) @ RZ(-0.3), h=0.33)
    b.skull(TM((-0.55, -1.11, 0.76), (0.1, 0, -0.15), 1.05), hi=True)
    for (x, ln) in ((-0.64, 0.3), (0.62, 0.22)):
        b.rope((x, -0.53, 1.6), (x, -0.56, 1.6 - ln), 0.0, 0.008, 2)
        b.bone((x - 0.02, -0.56, 1.62 - ln), (x + 0.03, -0.57, 1.36 - ln), 0.018)
    b.cloth((0.44, -0.6, 1.82), (0.58, -0.62, 1.8), 0.45, BA, cols=2, rows=4, wav=0.04, th=0.012)
    # spare boulders on the deck
    for (x, y, s) in ((-0.24, 0.5, 0.15), (0.14, 0.42, 0.13), (-0.02, 0.7, 0.11)):
        b.blob(TM((x, y, 0.79 + s * 0.8), (r.s_(0.5), r.s_(0.5), r.u(0, 3)), (s * 1.1, s, s * 0.85)), FL, n=7, rings=3)
    return b


# ==================================================================== 1  Neunbanner
MPROF = [(1.0, 0.0), (0.95, 0.22), (0.8, 0.6), (0.62, 1.0), (0.46, 1.3), (0.36, 1.45), (0.05, 1.52)]


def mound_pt(a, z):
    for k in range(len(MPROF) - 1):
        (r0, z0), (r1, z1) = MPROF[k], MPROF[k + 1]
        if z <= z1 or k == len(MPROF) - 2:
            rho = r0 + (r1 - r0) * max(0.0, min(1.0, (z - z0) / (z1 - z0)))
            break
    return Vector((3.95 * rho * cos(a), 0.05 + 0.233 * z + 1.62 * rho * sin(a), z))


def emblem(b, i, M):
    """Nine tribal emblems; M = frame at the pole top (Z along the pole, -Y front)."""
    R3 = M.to_3x3()
    if i == 0:                                                  # horned beast skull
        b.beast(M @ TM((0, -0.05, 0.16)), sc=0.78)
    elif i == 1:                                                # iron crescent
        pts, rad = [], []
        for k in range(11):
            a = pi * (0.82 + 1.46 * k / 10)
            pts.append(M @ V(0.3 * cos(a + 0.3), 0, 0.36 + 0.3 * sin(a + 0.3)))
            rad.append(0.012 + 0.085 * sin(pi * k / 10))
        b.tube(pts, rad, 4, FE, hint=R3 @ V(0, 1, 0), fx=0.3, smooth=False)
        b.spike(M @ V(0, 0, 0.05), R3 @ V(0, 0, 1), 0.3, 0.025)
    elif i == 2:                                                # bone hand
        b.box(0.17, 0.06, 0.15, M @ TM((0, 0, 0.1)), KN, ch=0.015)
        for a in (-0.95, -0.42, 0.0, 0.4, 0.9):
            d = V(sin(a), 0, cos(a))
            p0 = V(0, 0, 0.13) + d * 0.06
            p1 = p0 + d * 0.23
            b.bone(M @ p0, M @ p1, 0.018)
            b.bone(M @ p1, M @ (p1 + (d + V(0, -0.45, 0)) * 0.19), 0.014)
            b.spike(M @ (p1 + (d + V(0, -0.45, 0)) * 0.19), R3 @ (d + V(0, -0.8, 0)), 0.09, 0.012, KN, n=3)
    elif i == 3:                                                # crossed tusks
        for sx in (-1, 1):
            pts = [(-sx * 0.24, 0, 0.0), (-sx * 0.08, -0.03, 0.2), (sx * 0.14, -0.04, 0.45), (sx * 0.3, 0, 0.66),
                   (sx * 0.36, 0.03, 0.84)]
            b.tube([M @ Vector(p) for p in pts], [0.05, 0.048, 0.04, 0.026, 0.004], 6, KN)
        b.wrap(M @ V(0, -0.03, 0.27), R3 @ V(0, 1, 0), 0.07, turns=2.5, rr=0.014)
    elif i == 4:                                                # ash crown: spiked iron ring, skull, tusks
        C = M @ TM((0, 0, 0.5))
        b.ring(C, 0.4, 0.035, 18, 4, FE)
        b.ring(C @ TM((0, -0.01, 0)), 0.27, 0.02, 12, 4, FE)
        for k, ln in enumerate((0.2, 0.3, 0.24, 0.38, 0.52, 0.34, 0.28, 0.36, 0.18)):
            a = radians(-30 + 30 * k)
            d = V(cos(a), 0, sin(a))
            b.spike(C @ (d * 0.38), R3 @ d, ln + 0.02, 0.038, FE, flat=0.5)
        b.skull(C @ TM((0, -0.04, 0.03), (0, 0, 0), 1.9), hi=True)
        for sx in (-1, 1):
            pts = [(sx * 0.36, 0, -0.1), (sx * 0.56, -0.03, -0.2), (sx * 0.66, -0.06, -0.45), (sx * 0.58, -0.1, -0.7)]
            b.tube([C @ Vector(p) for p in pts], [0.05, 0.045, 0.03, 0.004], 5, KN)
    elif i == 5:                                                # double axe
        b.log(M @ V(0, 0, -0.05), M @ V(0, 0, 0.5), 0.045, EI, n=6, mid=0)
        for sx in (-1, 1):
            Mb = M @ TM((sx * 0.03, 0, 0.3), (0, sx * pi / 2, 0))
            b.box(0.3 * 0.42, 0.04, 0.34, Mb @ TM((0, 0, 0.17)), FE, ch=0.008, tp=(2.6 if sx > 0 else 1.9, 0.12))
        b.spike(M @ V(0, 0, 0.48), R3 @ V(0, 0, 1), 0.26, 0.03)
    elif i == 6:                                                # spine and ribs with skull
        b.tube([M @ V(0, 0, -0.05), M @ V(0, 0.02, 0.35), M @ V(0, 0, 0.72)], [0.04, 0.035, 0.03], 5, KN, jit=0.15)
        for k in range(4):
            z = 0.12 + 0.16 * k
            s = 1.0 - 0.13 * k
            for sx in (-1, 1):
                pts = [(0, 0, z), (sx * 0.2 * s, -0.07, z + 0.04), (sx * 0.28 * s, -0.22 * s, z - 0.03),
                       (sx * 0.17 * s, -0.35 * s, z - 0.1)]
                b.tube([M @ Vector(p) for p in pts], [0.024, 0.021, 0.016, 0.005], 4, KN)
        b.skull(M @ TM((0, -0.03, 0.84), (0.2, 0, 0), 1.1), hi=True)
    elif i == 7:                                                # spiked wheel
        C = M @ TM((0, 0, 0.4))
        b.ring(C, 0.29, 0.04, 12, 4, EI)
        for a in (0.3, 0.3 + pi / 2):
            d = V(cos(a), 0, sin(a))
            b.log(C @ (d * -0.27), C @ (d * 0.27), 0.022, EI, n=5, mid=0)
        for k in range(8):
            a = 2 * pi * k / 8 + 0.15
            d = V(cos(a), 0, sin(a))
            b.spike(C @ (d * 0.3), R3 @ d, 0.16 + 0.08 * (k % 3), 0.028, FE, flat=0.5)
        b.blob(C @ TM((0, -0.03, 0), (0, 0, 0), (0.07, 0.05, 0.07)), FE, n=6, rings=3, jit=0.0)
    else:                                                       # jawbone arch
        pts = [(-0.3, 0, 0.0), (-0.37, 0, 0.28), (-0.27, -0.02, 0.56), (0, -0.04, 0.7), (0.27, -0.02, 0.56),
               (0.37, 0, 0.28), (0.3, 0, 0.0)]
        b.tube([M @ Vector(p) for p in pts], [0.03, 0.045, 0.052, 0.058, 0.052, 0.045, 0.03], 6, KN, fx=0.7)
        for k in range(7):
            a = pi * (0.12 + 0.76 * k / 6)
            p = V(0.3 * cos(a), -0.03, 0.2 + 0.42 * sin(a))
            b.spike(M @ p, R3 @ V(-cos(a), -0.2, -sin(a)), 0.1, 0.02, KN, n=3)
        for sx in (-1, 1):
            b.chain(M @ V(sx * 0.3, -0.02, 0.0), M @ V(sx * 0.33, -0.04, -0.4), sag=0.0, link=0.1, wr=0.011)


def make_neunbanner():
    b = Bld('Neunbanner', 3)
    r = b.rng
    # ---- mound core (rubble under the loot)
    Mm = Matrix(((3.95, 0, 0, 0), (0, 1.62, 0.233, 0.05), (0, 0, 1, 0), (0, 0, 0, 1)))
    b.lathe(MPROF, 30, FL, M=Mm, jit=0.045)
    # ---- throne (local origin at seat base)
    T = TM((0, 0.4, 1.5))
    b.box(1.9, 1.4, 0.6, T @ TM((0, 0, -0.08)), FL, ch=0.09)
    b.box(1.3, 0.55, 0.32, T @ TM((0.03, -0.86, -0.21), (0, 0, 0.04)), FL, ch=0.07)
    for k in range(5):                                           # split-log seat
        x = -0.44 + 0.22 * k
        b.log(T @ V(x, -0.56 - 0.03 * (k % 2), 0.36), T @ V(x, 0.46, 0.36), 0.115, EI, n=7, jit=0.05)
    b.drape([T @ V(0, y, z) for y, z in ((0.42, 0.5), (0.1, 0.49), (-0.3, 0.49), (-0.6, 0.47), (-0.69, 0.3), (-0.7, 0.08))],
            (1, 0, 0), 0.47, LE, cols=4, rag=0.06, th=0.03)
    for sx in (-1, 1):                                           # armrests
        x = sx * 0.72
        for y in (-0.4, 0.34):
            b.log(T @ V(x, y, 0.15), T @ V(x, y, 0.95), 0.09, EI, n=6)
        b.log(T @ V(x, -0.64, 1.0), T @ V(x, 0.52, 1.02), 0.12, EI, n=8, jit=0.05)
        for y in (-0.42, 0.3):
            b.lathe([(0.11, -0.04), (0.135, -0.035), (0.135, 0.035), (0.11, 0.04)], 8, FE,
                    M=T @ TM((x, y, 1.01), (FRONT, 0, 0)))
        b.skull(T @ TM((x, -0.74, 1.04), (0.1, 0, sx * 0.25), 1.25), hi=True)
        for k in range(3):
            b.spike(T @ V(x + sx * 0.1, -0.3 + 0.3 * k, 1.03), (sx, 0, 0.5), 0.22, 0.03)
        b.chain(T @ V(x, -0.55, 0.88), T @ V(sx * 1.25, -1.25, -0.62), sag=0.18, link=0.17, wr=0.02)
    # backrest: slab between two unequal sharpened logs, cross tie, trophies
    b.box(0.64, 0.16, 2.25, T @ TM((0, 0.66, 1.35), (-0.1, 0, 0.0)), EI, ch=0.035, tp=(0.8, 1))
    b.log(T @ V(-0.5, 0.6, 0.1), T @ V(-0.6, 0.86, 2.15), 0.14, EI, n=8, tip=0.45)
    b.log(T @ V(0.52, 0.6, 0.1), T @ V(0.66, 0.92, 2.7), 0.13, EI, n=8, tip=0.5)
    b.log(T @ V(-0.92, 0.66, 1.72), T @ V(0.98, 0.7, 1.86), 0.07, EI, n=6)
    for x in (-0.56, 0.6):
        b.wrap(T @ V(x, 0.7, 1.75 + (x + 0.56) * 0.07), (1, 0, 0.07), 0.075, turns=3, rr=0.016)
    b.box(0.72, 0.03, 0.1, T @ TM((0, 0.6, 0.85), (-0.1, 0, 0)), FE, ch=0.01)
    b.elfshield(T @ TM((0, 0.5, 1.55), (FRONT - 0.1, 0, 0)), h=0.5, n=14)
    b.beast(T @ TM((0, 0.72, 2.55), (0.25, 0, 0.06)), sc=1.3)
    for pts, rad in (                                            # great tusks: crooked cage around the seat
            ([(-1.05, 0.1, -0.3), (-1.42, 0.05, 0.7), (-1.46, -0.05, 1.5), (-1.2, -0.2, 2.2), (-0.86, -0.3, 2.62)],
             [0.14, 0.125, 0.1, 0.065, 0.008]),
            ([(-1.0, -0.5, -0.5), (-1.32, -0.6, 0.2), (-1.33, -0.7, 0.8), (-1.1, -0.82, 1.28)], [0.095, 0.085, 0.06, 0.008]),
            ([(1.1, 0.15, -0.3), (1.52, 0.1, 0.8), (1.52, 0.0, 1.75), (1.22, -0.15, 2.55), (0.82, -0.25, 2.98)],
             [0.15, 0.13, 0.105, 0.07, 0.008]),
            ([(1.02, -0.5, -0.5), (1.27, -0.6, 0.15), (1.33, -0.66, 0.52)], [0.1, 0.092, 0.08])):
        b.tube([T @ Vector(p) for p in pts], rad, 8, KN, jit=0.03)
    b.chain(T @ V(1.5, 0.02, 1.6), T @ V(0.66, 0.85, 2.2), sag=0.35, link=0.13, wr=0.016)
    b.chest(T @ TM((0.12, -0.86, -0.05), (0, 0, 0.2)))
    b.helmet(T @ TM((-0.36, -0.86, -0.05), (0.1, 0.2, 0.6)))
    # ash-grey runner down the front of the mound
    run = [(-0.6, -0.03), (-1.12, -0.03), (-1.17, -0.3), (-1.33, -0.62), (-1.67, -0.98), (-1.91, -1.26), (-2.06, -1.47)]
    b.drape([T @ V(0.03, y, z) for y, z in run], (1, 0, 0), 0.4, AS, cols=3, rag=0.05, th=0.025)
    # ---- nine standards: crooked fan / crown behind the seat
    SX = [-3.15, -2.45, -1.72, -0.98, 0.0, 0.92, 1.68, 2.5, 3.12]
    PT = [3.45, 4.35, 3.5, 4.95, 5.08, 4.75, 5.1, 3.55, 4.05]      # pole top heights
    HW = [0.3, 0.36, 0.3, 0.42, 0.62, 0.4, 0.44, 0.32, 0.34]       # half width of cross bar
    CL = [1.2, 1.7, 1.1, 1.9, 2.3, 1.6, 2.0, 1.15, 1.5]            # cloth length
    CM = [BA, AS, BA, BA, AS, BA, BA, AS, BA]
    for i in range(9):
        xb = SX[i]
        base = V(xb, 0.55 + 0.75 * (1 - (xb / 3.3) ** 2), 0.25)
        lean = xb / 3.3 * radians(21) + r.s_(0.035)
        lim = math.atan2(3.85 - abs(xb), PT[i] - base.z)
        lean = max(-lim, min(lim, lean))
        d = V(sin(lean), r.s_(0.035), cos(lean)).normalized()
        L = (PT[i] - base.z) / d.z
        top = base + d * L
        M = frame(top, (1, 0, 0), d)
        sx = M.col[0].xyz
        b.tube([base, base + d * L * 0.35 + sx * r.s_(0.07), base + d * L * 0.7 + sx * r.s_(0.06), top],
               [0.09, 0.08, 0.068, 0.052], 6, EI, jit=0.06)
        C = base + d * (L * (0.86 if i != 4 else 0.9))
        bx = (sx + d * r.s_(0.16)).normalized()
        fo = V(0, -0.1, 0)
        a, c = C - bx * HW[i] + fo, C + bx * HW[i] + fo
        b.log(a, c, 0.042, EI, n=5, jit=0.04)
        b.wrap(C + fo * 0.5, d, 0.1, turns=2, rr=0.016)
        cols = 6 if i == 4 else 4
        b.cloth(a + bx * 0.05 + V(0, -0.03, -0.03), c - bx * 0.05 + V(0, -0.03, -0.03), CL[i], CM[i], cols=cols,
                rows=7, tat=0.5, wav=0.09, th=0.016, sway=r.s_(0.15))
        if i == 4:                                               # leading tribe: red tongue over the ash cloth
            b.cloth(C - bx * 0.16 + V(0, -0.17, -0.02), C + bx * 0.16 + V(0, -0.17, -0.02), 1.25, BA, cols=3, rows=6,
                    tat=0.35, wav=0.05, th=0.014)
        elif i % 2 == 0:                                         # ragged streamer of the other colour
            e = a if i < 4 else c
            b.cloth(e + V(-0.07, -0.05, 0.0), e + V(0.07, -0.05, 0.0), CL[i] * 0.55, AS if CM[i] == BA else BA,
                    cols=2, rows=5, tat=0.3, wav=0.05, th=0.012)
        if i in (1, 3, 5, 7):                                    # dangling trophies
            e = c if i < 4 else a
            ln = 0.3 + 0.08 * (i % 3)
            b.rope(e, e + V(0, -0.02, -ln), 0.0, 0.009, 2)
            if i in (3, 5):
                b.skull(TM(e + V(0, -0.03, -ln - 0.1), (0.1, 0, r.s_(0.6)), 0.95))
            else:
                b.bone(e + V(-0.03, -0.02, -ln), e + V(0.04, -0.02, -ln - 0.28), 0.018)
        emblem(b, i, M)
    # ---- loot on the mound: shields, skulls, bones
    n_it = 0
    for k in range(260):
        a = r.u(pi, 2 * pi) if r.r() < 0.74 else r.u(0, pi)
        z = 0.04 + (r.r() ** 1.25) * 1.34
        kind = r.r()
        spin, tilt, sc = r.u(0, 6.283), r.s_(0.45), r.u(0.9, 1.2)
        p = mound_pt(a, z)
        if (abs(p.x) < 0.78 and p.y < 0.3) or (z > 1.15 and abs(p.x) < 1.5):
            continue
        if p.y > 0.9 and r.r() < 0.5:
            continue
        da = mound_pt(a + 0.05, z) - mound_pt(a - 0.05, z)
        dz = mound_pt(a, min(z + 0.05, 1.5)) - mound_pt(a, max(z - 0.05, 0.0))
        nrm = da.cross(dz).normalized()
        if nrm.dot(V(cos(a), sin(a), 0.2)) < 0:
            nrm = -nrm
        Mi = frame(p + nrm * 0.03, da, nrm) @ RZ(spin)
        if kind < 0.27:
            b.shield(Mi @ TM((0, 0, 0.02), (tilt * 0.6, tilt * 0.4, 0)), r=r.u(0.28, 0.4), n=9)
        elif kind < 0.42:
            b.elfshield(Mi @ TM((0, 0, 0.03), (tilt * 0.6, 0, 0)), h=r.u(0.34, 0.5), n=10)
        elif kind < 0.86:
            b.skull(Mi @ TM((0, 0, 0.1), (tilt - FRONT * 0.6, tilt, 0), sc), jaw=kind < 0.7)
        else:
            b.bone(Mi @ V(-0.25, 0, 0.04), Mi @ V(0.25, 0.05, 0.06 + abs(tilt) * 0.3), 0.024 * sc)
        n_it += 1
        if n_it >= 88:
            break
    # ---- broken elven furniture and stuck weapons (hand placed)
    b.table(TM((-2.3, -0.72, 0.3), (0.95, 0.25, 0.5)))
    b.chair(TM((2.15, -1.15, 0.3), (-0.5, 0.5, -0.5)), broken=2)
    b.chair(TM((-1.5, -0.95, 0.62), (1.9, 0.2, 0.9)), broken=3)
    b.chair(TM((3.3, -0.35, 0.12), (0.3, -1.2, 0.4)), broken=1)
    b.chest(TM((1.35, -1.3, 0.62), (-0.45, 0.15, -0.4)), w=0.7)
    b.chest(TM((-3.2, -0.5, 0.2), (0.2, 0.5, 1.0)), w=0.55)
    b.box(1.5, 0.75, 0.07, TM((2.75, -0.8, 0.42), (0.6, -0.35, -0.3)), EI, ch=0.02)          # table top
    b.box(1.55, 0.05, 0.04, TM((2.75, -0.8, 0.42), (0.6, -0.35, -0.3)) @ TM((0, -0.36, 0)), SI, ch=0.008)
    b.box(0.9, 0.08, 1.9, TM((-2.9, 0.15, 0.75), (-0.6, 0.9, 0.2)), EI, ch=0.02)             # broken door leaf
    for z in (-0.6, 0.55):
        b.box(0.95, 0.1, 0.09, TM((-2.9, 0.15, 0.75), (-0.6, 0.9, 0.2)) @ TM((0, 0, z)), SI, ch=0.01)
    for (x, y, z, lx, ly, h) in ((-1.9, -0.55, 0.95, -0.25, -0.2, 2.0), (1.85, -0.45, 1.0, 0.3, -0.25, 2.2),
                                 (-3.6, -0.2, 0.2, -0.22, -0.1, 1.7), (2.6, 0.2, 0.8, 0.2, -0.1, 1.9),
                                 (-0.95, -1.35, 0.5, -0.15, -0.3, 1.5)):
        p0 = V(x, y, z)
        d = V(lx, ly, 1).normalized()
        b.spear(p0, p0 + d * h, head=0.34)
    b.helmet(TM(V(-1.9, -0.55, 0.95) + V(-0.25, -0.2, 1).normalized() * 1.62, (0.2, -0.25, 0.4)))
    b.cloth(V(1.85, -0.45, 1.0) + V(0.3, -0.25, 1).normalized() * 1.75 + V(0, -0.03, 0),
            V(1.85, -0.45, 1.0) + V(0.3, -0.25, 1).normalized() * 1.75 + V(0.22, -0.05, 0.0), 0.55, BA, cols=2,
            rows=4, wav=0.04, th=0.012)
    b.axe((-1.2, -1.3, 0.35), (-1.45, -1.5, 1.05), blade=0.3, side=(1, 0, 0.2), double=True)
    return b


# ==================================================================== scene glue
def get_materials():
    out = []
    for name, col, metal, rough in MATS:
        m = bpy.data.materials.get(name)
        if m is None:
            m = bpy.data.materials.new(name)
            m.diffuse_color = (col[0], col[1], col[2], 1.0)
            m.metallic = metal
            m.roughness = rough
            nt = getattr(m, 'node_tree', None)
            if nt is None or len(nt.nodes) == 0:
                try:
                    m.use_nodes = True
                except Exception:
                    pass
                nt = getattr(m, 'node_tree', None)
            if nt is not None:
                for nd in nt.nodes:
                    if nd.type == 'BSDF_PRINCIPLED':
                        nd.inputs['Base Color'].default_value = (col[0], col[1], col[2], 1.0)
                        nd.inputs['Metallic'].default_value = metal
                        nd.inputs['Roughness'].default_value = rough
        out.append(m)
    return out


def build():
    """Create the five props at the world origin; returns the list of mesh objects."""
    mats = get_materials()
    coll = bpy.data.collections.get('Orklager')
    if coll is None:
        coll = bpy.data.collections.new('Orklager')
        bpy.context.scene.collection.children.link(coll)
    objs = []
    for fn in (make_neunbanner, make_catapult, make_tent, make_gate, make_rack):
        objs.append(fn().finish(coll, mats))
    return objs


def preview():
    lay = {'Neunbanner': (0, 6.5, 0), 'Wurfmaschine': (-6.2, -1.0, 0), 'Zelt': (-2.5, -1.0, 0),
           'Pfahltor': (2.2, -1.0, 0), 'Waffenstapel': (5.8, -1.0, 0)}
    objs = build()
    for o in objs:
        o.location = lay[o.name]
    scn = bpy.context.scene
    if bpy.data.objects.get('Vorschau_Sonne') is None:
        sun = bpy.data.objects.new('Vorschau_Sonne', bpy.data.lights.new('Vorschau_Sonne', 'SUN'))
        sun.data.energy = 3.5
        sun.rotation_euler = (radians(50), 0, radians(-35))
        scn.collection.objects.link(sun)
    if bpy.data.objects.get('Vorschau_Kamera') is None:
        cd = bpy.data.cameras.new('Vorschau_Kamera')
        cd.type = 'ORTHO'
        cd.ortho_scale = 19.0
        cam = bpy.data.objects.new('Vorschau_Kamera', cd)
        cam.rotation_euler = (radians(55), 0, 0)                # high isometric view from the -Y side
        cam.location = Vector((0, 3.2, 2.2)) + Vector((0, -sin(radians(55)), cos(radians(55)))) * 40
        scn.collection.objects.link(cam)
        scn.camera = cam
    return objs


if __name__ == "__main__":
    preview()
