# ---------------------------------------------------------------------------
#  THE OLD ONE OF THE SURF  -  original boss creature, Blender 5.x
#  Pure bpy / bmesh / mathutils / math.  Deterministic.  Units: metres.
#  The creature faces -Y, Z is up.  Its RIGHT side is therefore -X:
#  ClawBig mounts at -X, ClawSmall at +X.
#
#  build()   -> [Body, ClawBig, ClawSmall, LegCoxa, LegFemur, LegTibia]
#  preview() -> build() + poses everything (8 legs as linked duplicates,
#               placed with a tiny analytic two-bone IK)
#
#  Design order: 1 silhouette  (overturned-hull carapace with keel and stem
#                               post, giant right crusher, spidery high knees)
#                2 secondary   (clinker strakes, ribs, bosses, margin teeth,
#                               spines, coral fans, barnacle clusters)
#                3 detail      (noise, warts, bevelled glowing cracks, teeth)
#  Every part is a union of closed shells with outward normals.

# ---------------------------------------------------------------------------
import math

import bpy
import bmesh
from mathutils import Vector, noise

PI = math.pi
TAU = math.tau
MAT_NAMES = ('Panzer', 'Glut', 'Fleisch')
PANZER, GLUT, FLEISCH = 0, 1, 2
COLLECTION = "OldOneOfTheSurf"

# joint lengths (origin joint -> next joint / tip), used by meshes and preview
LC, LF, LT = 0.35, 1.5, 2.1


# attachment points in Body space
CLAW_BIG_MOUNT = (-0.80, -0.50, -0.10)
CLAW_SMALL_MOUNT = (0.74, -0.50, -0.10)
LEG_MOUNTS_LEFT = ((0.95, -0.20, -0.10), (1.00, 0.04, -0.11),
                   (0.84, 0.26, -0.11), (0.60, 0.44, -0.12))


def V(x, y, z):
    return Vector((x, y, z))


# ------------------------------------------------------------ small maths --
class Rng:
    """Tiny deterministic LCG (no 'random' module needed)."""

    def __init__(self, seed):

        self.s = (seed * 2654435761 + 12345) & 0xFFFFFFFF
        for _ in range(4):
            self.f()

    def f(self):
        self.s = (1664525 * self.s + 1013904223) & 0xFFFFFFFF
        return ((self.s >> 8) & 0xFFFFFF) / 16777216.0

    def r(self, a, b):
        return a + (b - a) * self.f()

    def i(self, a, b):
        return min(b, a + int(self.f() * (b - a + 1)))


def clamp(x, a, b):

    return a if x < a else b if x > b else x


def sm(a, b, x):
    t = clamp((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def bump(x):
    x = abs(x)
    return 0.0 if x >= 1.0 else (1.0 - x * x) ** 2


def spow(v, e):
    return math.copysign(abs(v) ** e, v)



def ell(a, b, ph):
    """Polar radius of an ellipse, half axis a at ph=0 and b at ph=90deg."""
    c, s = math.cos(ph), math.sin(ph)
    return a * b / math.sqrt((b * c) ** 2 + (a * s) ** 2 + 1e-12)


def kf(keys, t):
    """Smooth (Catmull-Rom) interpolation through (t, value) keys."""
    n = len(keys)
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    for k in range(n - 1):
        if t <= keys[k + 1][0]:

            break
    t0, v1 = keys[k]
    t1, v2 = keys[k + 1]
    v0 = keys[k - 1][1] if k > 0 else v1
    v3 = keys[k + 2][1] if k + 2 < n else v2
    u = (t - t0) / (t1 - t0)
    return 0.5 * (2 * v1 + (v2 - v0) * u + (2 * v0 - 5 * v1 + 4 * v2 - v3) * u * u
                  + (3 * v1 - v0 - 3 * v2 + v3) * u ** 3)


def crom(pts, count):
    """Catmull-Rom curve through control points -> list of Vectors."""
    P = [pts[0] * 2 - pts[1]] + list(pts) + [pts[-1] * 2 - pts[-2]]
    segs = len(pts) - 1
    out = []
    for k in range(count):

        u = k / (count - 1) * segs
        i = min(int(u), segs - 1)
        t = u - i
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        out.append(0.5 * (p1 * 2 + (p2 - p0) * t
                          + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * (t * t)
                          + (p1 * 3 - p0 - p2 * 3 + p3) * (t ** 3)))
    return out


def lin(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def ortho(d):
    d = d.normalized()

    h = V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0)
    n = d.cross(h).normalized()
    return n, d.cross(n).normalized()


def n3(p, f=1.0, off=0.0):
    return noise.noise(V(p.x * f + off, p.y * f + off * 1.7, p.z * f - off * 0.6))


def fbm(p, f, octaves=3, off=0.0):
    a, s, tot = 1.0, 0.0, 0.0
    for o in range(octaves):
        s += a * n3(p, f, off + o * 13.1)
        tot += a
        f *= 2.07
        a *= 0.5

    return s / tot


# ------------------------------------------------------- shell primitives --
def new_bm():
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")
    return bm


def loft(bm, rings, p0=None, p1=None, mat=PANZER, smooth=True):
    """Closed shell: rings of equal vertex count + a pole at either end.
    mat: int or f(i, j) with i=-1 start cap, i=len(rings)-1 end cap.
    Winding is verified through the signed volume -> normals face outward."""
    n = len(rings[0])
    m = len(rings)

    if p0 is None:
        p0 = sum(rings[0], Vector()) / n
    if p1 is None:
        p1 = sum(rings[-1], Vector()) / n
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    v0 = bm.verts.new(p0)
    v1 = bm.verts.new(p1)
    fn = mat if callable(mat) else (lambda i, j: mat)
    faces = []

    def add(vs, i, j):
        f = bm.faces.new(vs)
        f.material_index = fn(i, j)
        f.smooth = smooth
        faces.append(f)


    for j in range(n):
        k = (j + 1) % n
        add((v0, vr[0][k], vr[0][j]), -1, j)
        for i in range(m - 1):
            add((vr[i][j], vr[i][k], vr[i + 1][k], vr[i + 1][j]), i, j)
        add((v1, vr[-1][j], vr[-1][k]), m - 1, j)
    vol = 0.0
    for f in faces:
        vs = f.verts
        a = vs[0].co
        for t in range(1, len(vs) - 1):
            vol += a.dot(vs[t].co.cross(vs[t + 1].co))
    if vol < 0.0:
        bmesh.ops.reverse_faces(bm, faces=faces)
    return {'verts': vr, 'faces': faces}



def tube(bm, path, n, rad, up=None, mat=PANZER, smooth=True,
         cap0=0.0, cap1=0.0, tip0=None, tip1=None):
    """Loft along a path with parallel-transported frames.
    rad(t, phi) -> polar radius, t = 0..1 along the path, phi=0 is 'up'."""
    m = len(path)
    T = [(path[min(i + 1, m - 1)] - path[max(i - 1, 0)]).normalized() for i in range(m)]
    N = up.copy() if up is not None else ortho(T[0])[0]
    rings = []
    for i in range(m):
        N = N - T[i] * N.dot(T[i])
        if N.length < 1e-6:
            N = ortho(T[i])[0]
        N.normalize()
        B = T[i].cross(N)
        t = i / (m - 1)

        ring = []
        for j in range(n):
            ph = TAU * j / n
            ring.append(path[i] + (N * math.cos(ph) + B * math.sin(ph)) * rad(t, ph))
        rings.append(ring)
    p0 = tip0 if tip0 is not None else path[0] - T[0] * cap0
    p1 = tip1 if tip1 is not None else path[-1] + T[-1] * cap1
    return loft(bm, rings, p0, p1, mat, smooth)


def slab(bm, org, A, U, S, ts, upper, lower, thick, n, expo=1.0, disp=None,
         mat=PANZER, tip0=None, tip1=None, smooth=True):
    """Loft along a straight axis A with sections given by an upper and lower
    outline (along U) and a half thickness (along S).  phi = 90deg is +U."""
    rings = []
    for t in ts:

        up, lo, th = upper(t), lower(t), thick(t)
        uc, h = (up + lo) * 0.5, (up - lo) * 0.5
        ring = []
        for j in range(n):
            ph = TAU * j / n
            cs, sn = math.cos(ph), math.sin(ph)
            P = org + A * t + S * (spow(cs, expo) * th) + U * (uc + spow(sn, expo) * h)
            if disp is not None:
                nr = S * (cs * h) + U * (sn * th)
                if nr.length > 1e-9:
                    nr.normalize()
                P = P + nr * disp(t, ph, P)
            ring.append(P)
        rings.append(ring)
    return loft(bm, rings, tip0, tip1, mat, smooth)



def ball(bm, c, r, n=8, m=5, mat=FLEISCH, axis=None):
    axis = (axis or V(0, 0, 1)).normalized()
    N, B = ortho(axis)
    rings = []
    for i in range(1, m):
        th = PI * i / m
        rr, h = r * math.sin(th), -r * math.cos(th)
        rings.append([c + axis * h + (N * math.cos(TAU * j / n) + B * math.sin(TAU * j / n)) * rr
                      for j in range(n)])
    return loft(bm, rings, c - axis * r, c + axis * r, mat)


def thorn(bm, base, d, length, r, n=5, mat=PANZER, bend=None, smooth=True):
    d = d.normalized()
    N, B = ortho(d)

    bend = bend if bend is not None else Vector()
    rings = []
    for t, rr in ((-0.25, 1.0), (0.12, 0.84), (0.46, 0.5), (0.8, 0.2)):
        c = base + d * (length * t) + bend * (max(t, 0.0) ** 2)
        rings.append([c + (N * math.cos(TAU * j / n) + B * math.sin(TAU * j / n)) * (r * rr)
                      for j in range(n)])
    return loft(bm, rings, None, base + d * length + bend, mat, smooth)


def spine(bm, base, d, L, r, rng, n=6, thorns=5):
    """Long curved spine carrying a spiral of thorns."""
    d = d.normalized()
    N, _ = ortho(d)
    bend = (V(0, 0, 1) * 0.14 + N * rng.r(-0.08, 0.08)) * L
    path = crom([base - d * 0.07, base + d * (L * 0.35) + bend * 0.12,
                 base + d * (L * 0.7) + bend * 0.5, base + d * L + bend], 9)


    def rad(t, ph):
        return r * (1.0 - t) ** 0.75 * (1.0 + 0.12 * math.sin(ph * 3 + t * 9)) + 0.006

    tube(bm, path[:-1], n, rad, tip1=path[-1])
    ang = rng.r(0, TAU)
    for k in range(thorns):
        t = 0.16 + 0.62 * k / max(thorns - 1, 1) + rng.r(-0.03, 0.03)
        u = t * 8
        i = min(int(u), 7)
        p = path[i].lerp(path[i + 1], u - i)
        T = (path[i + 1] - path[i]).normalized()
        n2, b2 = ortho(T)
        ang += 2.4
        out = n2 * math.cos(ang) + b2 * math.sin(ang)
        rr = r * (1.0 - t) ** 0.75

        thorn(bm, p + out * (rr * 0.4), out + T * 0.7,
              L * rng.r(0.10, 0.15) * (1.0 - 0.4 * t) + 0.02, rr * 0.55 + 0.005, n=4)


def barnacle(bm, p, nrm, r, h, rng, n=7):
    """Volcano-shaped barnacle; crater walls and floor are 'Fleisch'."""
    nrm = nrm.normalized()
    N, B = ortho(nrm)
    ph0 = rng.r(0, TAU)
    jr = [rng.r(-0.12, 0.12) for _ in range(n)]
    jz = [rng.r(-0.14, 0.10) for _ in range(n)]
    prof = ((-0.40, 1.05, 0.0), (0.25, 0.95, 0.2), (0.95, 0.58, 1.0),
            (1.00, 0.42, 1.0), (0.45, 0.30, 0.0))
    rings = []
    for z, rr, jit in prof:
        ring = []

        for j in range(n):
            ph = ph0 + TAU * j / n
            ring.append(p + nrm * (h * (z + jz[j] * jit))
                        + (N * math.cos(ph) + B * math.sin(ph)) * (r * rr * (1.0 + jr[j])))
        rings.append(ring)
    return loft(bm, rings, p - nrm * (0.4 * h), p + nrm * (0.35 * h),
                lambda i, j: FLEISCH if i >= 3 else PANZER, smooth=False)


def coral(bm, p, up, side, size, rng, depth=4):
    """Flat branching sea fan; the outermost twig ends glow faintly."""
    up = up.normalized()
    side = (side - up * side.dot(up)).normalized()
    pn = side.cross(up).normalized()

    def branch(p, d, L, r, lvl):

        perp = pn.cross(d).normalized()
        d2 = (d + perp * rng.r(-0.3, 0.3) + pn * rng.r(-0.08, 0.08)).normalized()
        mid = p + d * (L * 0.5)
        end = mid + d2 * (L * 0.5)
        pts = (p - d * r, mid, end)
        rs = (1.0, 0.85, 0.66)
        B = pn.cross(d).normalized()
        rings = [[c + (pn * (0.7 * math.cos(TAU * j / 4 + 0.785))
                       + B * math.sin(TAU * j / 4 + 0.785)) * (r * k) for j in range(4)]
                 for c, k in zip(pts, rs)]
        last = lvl >= depth
        loft(bm, rings, None, end + d2 * (r * 1.2),
             (lambda i, j: GLUT if i >= 1 else PANZER) if last else PANZER)
        if last:
            return
        for sg in (-1.0, 1.0):

            if lvl >= 2 and rng.f() < 0.22:
                continue
            a = sg * rng.r(0.28, 0.62)
            pr = pn.cross(d2).normalized()
            dn = (d2 * math.cos(a) + pr * math.sin(a)).normalized()
            branch(end, dn, L * rng.r(0.62, 0.82), r * 0.72, lvl + 1)

    branch(p, up, size * 0.36, size * 0.055, 0)


def cracks(bm, grid, rng, seeds, width=0.011, depth=0.012, jlo=None, jhi=None,
           ilo=2, ihi=None):
    """Random walks over a loft grid, bevelled into thin sunken 'Glut' seams.
    seeds: (i, j, di, dj, steps, lengthwise bias); 8-way walk, diagonals split
    quads.  Grid verts on a crack die afterwards, so call this last for a
    given shell."""

    m, n = len(grid), len(grid[0])
    wrap = jlo is None
    ihi = m - 3 if ihi is None else ihi
    dirs = ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))
    used = set()
    edges = []

    def walk(i, j, home, steps, bias, lvl):
        used.add((i, j))
        h = home
        for _ in range(steps):
            r = rng.f()
            if r < 0.3:
                h = (h + 1) % 8
            elif r < 0.6:
                h = (h - 1) % 8

            dh = (h - home + 4) % 8 - 4
            if abs(dh) > 1:  # meander, but keep heading roughly home
                h = (h - (1 if dh > 0 else -1)) % 8
            di, dj = dirs[h]
            if dj and di and rng.f() < bias * 0.5:
                dj = 0
            ni, nj = i + di, j + dj
            if wrap:
                nj %= n
            elif nj < jlo or nj > jhi:
                break
            if ni < ilo or ni > ihi or (ni, nj) in used:
                break
            v1, v2 = grid[i][j], grid[ni][nj]
            e = bm.edges.get((v1, v2))
            if e is None:  # diagonal step: split the quad

                other = set(v2.link_faces)
                common = [f for f in v1.link_faces if f in other]
                if not common:
                    break
                try:
                    bmesh.utils.face_split(common[0], v1, v2)
                except Exception:
                    break
                e = bm.edges.get((v1, v2))
                if e is None:
                    break
            edges.append(e)
            used.add((ni, nj))
            i, j = ni, nj
            if lvl < 2 and rng.f() < 0.11:
                walk(i, j, (h + (2 if rng.f() < 0.5 else -2)) % 8,

                     max(3, steps // 3), bias, lvl + 1)

    for i, j, di, dj, steps, bias in seeds:
        i = int(clamp(i, ilo, ihi))
        j = j % n if wrap else int(clamp(j, jlo, jhi))
        if (i, j) not in used:
            walk(i, j, dirs.index((di, dj)), steps, bias, 0)
    if not edges:
        return
    try:
        res = bmesh.ops.bevel(bm, geom=edges, offset=width, offset_type='OFFSET',
                              segments=2, profile=0.5, affect='EDGES',
                              clamp_overlap=True)
    except Exception:
        for e in edges:  # fallback: paint the neighbouring faces
            for f in e.link_faces:

                f.material_index = GLUT
        return
    nf = set(res['faces'])
    for f in nf:
        f.material_index = GLUT
        f.smooth = True
    bm.normal_update()
    for v in res['verts']:
        if v.is_valid and v.link_faces and all(f in nf for f in v.link_faces):
            v.co -= v.normal * depth


# ------------------------------------------------- materials / finishing --
def get_material(name):
    mat = bpy.data.materials.get(name)
    if mat is not None:

        return mat
    mat = bpy.data.materials.new(name)
    look = {'Panzer': ((0.028, 0.034, 0.045, 1.0), 0.22, 0.0),
            'Glut': ((0.02, 0.10, 0.16, 1.0), 0.4, 3.5),
            'Fleisch': ((0.20, 0.10, 0.13, 1.0), 0.55, 0.0)}[name]
    col, rough, glow = look
    mat.diffuse_color = (0.1, 0.75, 1.0, 1.0) if glow else col
    try:
        if mat.node_tree is None:
            mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
        bsdf.location = (-300, 0)
        nt.links.new(bsdf.outputs[0], out.inputs[0])


        def put(key, val):
            sock = bsdf.inputs.get(key)
            if sock is not None:
                sock.default_value = val

        put('Base Color', col)
        put('Roughness', rough)
        if name == 'Panzer':
            put('Coat Weight', 0.6)
            put('Coat Roughness', 0.08)
        if glow:
            put('Emission Color', (0.08, 0.62, 1.0, 1.0))
            put('Emission Strength', glow)
    except Exception:
        pass

    return mat


def get_collection():
    col = bpy.data.collections.get(COLLECTION)
    if col is None:
        col = bpy.data.collections.new(COLLECTION)
    scene = bpy.context.scene
    if col.name not in scene.collection.children:
        try:
            scene.collection.children.link(col)
        except RuntimeError:
            pass
    return col



def clear_previous():
    col = bpy.data.collections.get(COLLECTION)
    if col is None:
        return
    meshes = set()
    for ob in list(col.objects):
        if ob.type == 'MESH':
            meshes.add(ob.data)
        bpy.data.objects.remove(ob, do_unlink=True)
    for me in meshes:
        if me.users == 0:
            bpy.data.meshes.remove(me)


def finish(bm, name):
    """n-gon cleanup, box-projected UVs in metres, mesh + object creation."""

    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons)
    bm.normal_update()
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        nx, ny, nz = abs(f.normal.x), abs(f.normal.y), abs(f.normal.z)
        for l in f.loops:
            c = l.vert.co
            if nz >= nx and nz >= ny:
                l[uv].uv = (c.x, c.y)
            elif nx >= ny:
                l[uv].uv = (c.y, c.z)
            else:
                l[uv].uv = (c.x, c.z)
    me = bpy.data.meshes.new(name)

    bm.to_mesh(me)
    bm.free()
    for mn in MAT_NAMES:
        me.materials.append(get_material(mn))
    me.update()
    ob = bpy.data.objects.new(name, me)
    get_collection().objects.link(ob)
    return ob


# ------------------------------------------------------------------ BODY --
def build_body():
    bm = new_bm()
    rng = Rng(7)
    M, N, NT = 76, 52, 33  # rings across X, verts per ring, top-arc segments
    W = 1.14


    # --- silhouette: lens-shaped shell, broad brow, stern drawn to a point
    def outline(a):
        aa = min(abs(a), 1.0)
        yf = -0.80 * (1.0 - aa ** 2.6) ** 0.55
        yb = 0.84 * (1.0 - aa ** 1.7) ** 0.95
        yf *= 1.0 + 0.05 * sm(0.0, -0.3, a)  # heavier shoulder on the big-claw side
        return yf, yb

    def base(a, ph):
        c, s = math.cos(ph), math.sin(ph)
        aa = min(abs(a), 1.0)
        yf, yb = outline(a)
        e = max(1.0 - aa ** 2.3, 0.0)
        ht = 0.33 * e ** 0.6 * (1.0 + 0.12 * c)
        hb = 0.30 * e ** 0.75

        zm = 0.02 - 0.09 * aa * aa + 0.03 * max(0.0, -c) ** 2 * (1.0 - aa)
        z = zm + (ht * abs(s) ** 1.15 if s >= 0.0 else -hb * abs(s) ** 0.85)
        return V(W * a, (yf + yb) * 0.5 + (yb - yf) * 0.5 * c, z)

    def nrm(a, ph):
        h = 1e-3
        da = base(min(a + h, 0.9999), ph) - base(max(a - h, -0.9999), ph)
        dp = base(a, ph + h) - base(a, ph - h)
        n = dp.cross(da)
        return n.normalized() if n.length > 1e-12 else V(0, 0, 1)

    def xk(y):  # wandering keel line, slightly off centre
        return 0.045 * math.sin(2.3 * y + 0.7) + 0.035 * y + 0.02

    # --- secondary forms: bosses and tubercles (x, y, radius, height)
    knobs = []

    for k in range(10):
        y = -0.62 + k * 0.145
        for sg in (-1.0, 1.0):
            knobs.append((xk(y) + sg * (0.15 + 0.03 * rng.f() + 0.05 * abs(y)),
                          y + rng.r(-0.03, 0.03), rng.r(0.04, 0.065), rng.r(0.02, 0.04)))
    knobs += [(-0.34, -0.46, 0.17, 0.06), (0.36, -0.42, 0.15, 0.05),
              (-0.72, 0.02, 0.20, 0.055), (0.70, 0.10, 0.17, 0.045),
              (-0.30, 0.40, 0.16, 0.04)]
    for k in range(46):
        knobs.append((rng.r(-1.05, 1.05), rng.r(-0.72, 0.65),
                      rng.r(0.03, 0.07), rng.r(0.012, 0.04)))

    def surf(a, ph):
        P = base(a, ph)
        n = nrm(a, ph)
        c, s = math.cos(ph), math.sin(ph)

        aa = abs(a)
        x, y = P.x, P.y
        wt = sm(-0.05, 0.45, s)
        d = 0.0
        if wt > 0.0:
            k = xk(y)
            dk = abs(x - k)
            yn = clamp((y + 0.8) / 1.64, 0.0, 1.0)
            # keel: rises towards the stern, notched where it once broke
            kh = 0.06 + 0.17 * yn ** 1.4
            kh *= 1.0 - 0.5 * bump((y - 0.12) / 0.06) - 0.35 * bump((y + 0.38) / 0.05)
            kh *= 0.85 + 0.15 * math.sin(y * 31.0 + 0.5)
            d += kh / (1.0 + (dk / 0.05) ** 2)
            # clinker strakes converging on the stern
            hw = W * math.sqrt(max(0.06, 1.0 - (max(y, 0.0) / 0.9) ** 2))
            pl = 5.5 * dk / hw

            d += 0.032 * (1.0 - (pl - math.floor(pl))) * sm(0.05, 0.14, dk) * (1.0 - sm(0.7, 0.98, aa))
            # hull ribs, stronger on the right flank
            rib = max(0.0, math.sin(y * 9.5 + 2.4 * dk + (0.9 if x < k else 0.0))) ** 5
            d += (0.048 * rib * sm(0.06, 0.25, dk) * (1.0 - sm(0.55, 0.95, aa))
                  * (1.0 if x < k else 0.6))
            for kx, ky, kr, khh in knobs:
                dx = x - kx
                if -kr < dx < kr:
                    dy = y - ky
                    if -kr < dy < kr:
                        d += khh * bump(math.sqrt(dx * dx + dy * dy) / kr)
            d *= wt
        fb = fbm(P, 2.3, 3) * 0.03 + fbm(P, 8.5, 2, 4.0) * 0.009
        P = P + n * (d + fb * (0.6 + 0.4 * wt))
        if s < 0.0:  # sternal plates
            P.z -= 0.012 * abs(math.sin(y * 11.0)) ** 0.6 * sm(0.0, -0.5, s) * (1.0 - aa)

        wm = 1.0 - sm(0.0, 0.28, abs(s))
        if wm > 0.0 and c < 0.25 and aa > 0.38:  # anterolateral margin teeth
            tooth = abs(math.sin(a * PI * 6.5 + 0.6)) ** 2.5
            amp = (0.075 if a < 0.0 else 0.05) * sm(0.38, 0.55, aa) * sm(0.25, -0.2, c)
            o = V(n.x, n.y, 0.0)
            if o.length > 1e-6:
                o.normalize()
            P = P + o * (tooth * amp * wm) + V(0, 0, 0.3 * tooth * amp * wm)
        return P

    rings = []
    for i in range(M):
        ui = (i + 1) / (M + 1)
        a0 = -(0.5 * (1.0 - 2.0 * ui) + 0.5 * math.cos(PI * ui))
        ring = []
        for j in range(N):

            ph = PI * j / NT if j <= NT else PI + PI * (j - NT) / (N - NT)
            a = a0
            if 0 < j < NT and 1 < i < M - 2:  # break up the grid a little
                ph += rng.r(-0.25, 0.25) * PI / NT
                a += rng.r(-0.22, 0.22) * 2.0 / (M + 1)
            ring.append(surf(a, ph))
        rings.append(ring)

    def car_mat(i, j):
        if 0 <= i < M - 1:
            p = rings[i][j]
            if p.z < -0.04 and abs(p.x) < 0.30 and p.y < -0.40:
                return FLEISCH  # buccal cavity behind the mouthparts
        return PANZER

    car = loft(bm, rings, V(-W * 1.012, 0.0, -0.07), V(W * 1.012, 0.0, -0.07), car_mat)

    grid = car['verts']
    bm.normal_update()

    def near(x, y):
        best, bd = (2, 1), 1e9
        for i in range(2, M - 2):
            row = grid[i]
            if abs(row[NT // 2].co.x - x) > 0.12:
                continue
            for j in range(1, NT):
                co = row[j].co
                dd = (co.x - x) ** 2 + (co.y - y) ** 2
                if dd < bd:
                    bd, best = dd, (i, j)
        v = grid[best[0]][best[1]]
        return v.co.copy(), v.normal.copy(), best


    # --- stem post: the nachtelbned keel sweeping up out of the stern
    pp = crom([V(0.03, 0.50, 0.28), V(0.04, 0.78, 0.33), V(0.07, 0.96, 0.42),
               V(0.10, 1.02, 0.52), V(0.11, 0.98, 0.60)], 12)
    tube(bm, pp, 8,
         lambda t, ph: ell(0.036 * (1.0 - 0.6 * t) + 0.008,
                           (0.13 * (1.0 - t) ** 0.7 + 0.012)
                           * (1.0 + 0.2 * math.sin(t * 26.0) * max(0.0, math.sin(ph))), ph),
         up=V(1, 0, 0), cap1=0.03)

    # --- long thorny spines (asymmetric: the tall ones stand on the right-rear)
    for x, y, d, L, r, nth in ((0.62, 0.38, V(0.78, 0.50, 0.30), 0.70, 0.045, 5),
                               (0.28, 0.60, V(0.25, 0.85, 0.34), 0.50, 0.036, 4),
                               (-0.50, 0.50, V(-0.55, 0.70, 0.36), 0.86, 0.050, 6),
                               (-0.92, -0.12, V(-0.85, -0.25, 0.45), 0.40, 0.038, 3),
                               (0.84, -0.26, V(0.80, -0.45, 0.42), 0.36, 0.032, 3)):

        co, n, _ = near(x, y)
        spine(bm, co - n * 0.02, d, L, r, rng, thorns=nth)
    thorn(bm, V(-W + 0.02, 0.0, -0.06), V(-1.0, -0.30, 0.12), 0.24, 0.05, n=6)
    thorn(bm, V(W - 0.02, 0.0, -0.06), V(1.0, -0.25, 0.10), 0.18, 0.042, n=6)

    # --- coral fans, facing the camera side
    for x, y, size, rot, dep in ((-0.38, 0.20, 0.40, 0.15, 4), (0.50, 0.08, 0.28, -0.3, 4),
                                 (0.14, -0.30, 0.20, 0.5, 3)):
        co, n, _ = near(x, y)
        coral(bm, co - n * 0.02, n * 0.6 + V(0.0, 0.2, 1.0),
              V(math.cos(rot), math.sin(rot), 0.0), size, rng, dep)

    # --- barnacle clusters
    for cx, cy, cr, cnt in ((-0.76, -0.34, 0.11, 6), (0.26, 0.40, 0.10, 5),
                            (0.80, 0.22, 0.09, 5), (-0.20, -0.56, 0.08, 4),
                            (-0.64, 0.30, 0.10, 5), (0.46, -0.50, 0.08, 4)):

        taken = set()
        for k in range(cnt):
            ang, dist = rng.r(0, TAU), cr * math.sqrt(rng.f())
            ox, oy = math.cos(ang) * dist, math.sin(ang) * dist
            co, n, idx = near(cx + ox, cy + oy)
            if idx in taken:
                continue
            taken.add(idx)
            r = rng.r(0.030, 0.062) * (1.25 if k == 0 else 1.0)
            barnacle(bm, co, n + V(ox, oy, 0.0) * 2.5, r, r * rng.r(0.9, 1.4), rng)

    # --- rows of small glowing eyes on short stalks
    eyes = [(x, 0.045) for x in (-0.10, -0.19, -0.28, -0.37, -0.46, -0.55, -0.63,
                                 0.09, 0.18, 0.28, 0.39)]
    eyes += [(x, 0.15) for x in (-0.15, -0.33, 0.13, 0.24, 0.36, 0.50)]
    for k, (x, back) in enumerate(eyes):

        co, n, _ = near(x, outline(x / W)[0] + back)
        d = (n * 0.5 + V(x * 0.45, -0.8, 0.55)).normalized()
        re = 0.036 - 0.022 * abs(x) + rng.r(-0.003, 0.004)
        L = (0.13 if abs(x) < 0.12 else rng.r(0.055, 0.10)) * (0.8 if back > 0.1 else 1.0)
        path = [co - d * 0.03, co + d * (L * 0.5) + V(0, 0, 0.01), co + d * L]
        tube(bm, path, 6, lambda t, ph, re=re: re * (0.62 - 0.22 * math.sin(PI * t)), cap1=0.0)
        ball(bm, co + d * (L + re * 0.55), re, n=7, m=4, mat=GLUT, axis=d)

    # --- mouthparts: two maxilliped shutters, mandibles, palps, antennules
    for sg, ajar in ((1.0, 0.0), (-1.0, 0.045)):
        path = crom([V(sg * 0.12, -0.70, 0.0), V(sg * (0.10 + ajar), -0.775 - ajar, -0.12),
                     V(sg * (0.075 + ajar), -0.72 - ajar, -0.27)], 7)
        tube(bm, path, 8,
             lambda t, ph: ell(0.03, 0.09 * (1.0 - 0.5 * t * t) + 0.01, ph)
             * (1.0 + 0.08 * math.sin(t * 16.0)),
             up=V(0, -1, 0), cap0=0.02, cap1=0.04)

        thorn(bm, V(sg * 0.05, -0.70, -0.25), V(-sg * 0.3, -0.3, -1.0), 0.09, 0.03)
        for px, sc in ((0.20, 1.0), (0.27, 0.75)):
            p = V(sg * px, -0.68, -0.05)
            path = crom([p, p + V(sg * 0.05, -0.10, -0.08) * sc,
                         p + V(-sg * 0.02, -0.13, -0.20) * sc], 6)
            tube(bm, path, 5, lambda t, ph, sc=sc: (0.022 * (1.0 - 0.6 * t) + 0.004) * sc,
                 mat=FLEISCH, cap1=0.02)
        p = V(sg * 0.05, -0.74, 0.03)
        path = crom([p, p + V(sg * 0.03, -0.12, 0.08), p + V(sg * 0.10, -0.21, 0.10),
                     p + V(sg * 0.19, -0.24, 0.05)], 7)
        tube(bm, path[:-1], 4, lambda t, ph: 0.011 * (1.0 - 0.75 * t) + 0.002, tip1=path[-1])

    # --- detail: faint glowing seams, spreading from old wounds by the keel
    seeds = []
    for x, y, di, dj, steps, pi_ in ((-0.22, -0.10, -1, 1, 26, 0.6), (-0.30, 0.22, -1, -1, 22, 0.55),
                                     (0.20, 0.28, 1, -1, 22, 0.6), (0.22, -0.34, 1, 1, 18, 0.5),

                                     (-0.62, -0.20, -1, 1, 16, 0.45), (0.05, -0.52, 1, 1, 12, 0.7),
                                     (0.52, -0.12, 1, -1, 16, 0.5), (-0.08, 0.50, -1, -1, 14, 0.4)):
        _, _, (i, j) = near(x, y)
        seeds.append((i, j, di, dj, steps, pi_))
    cracks(bm, grid, rng, seeds, width=0.007, depth=0.012, jlo=3, jhi=NT - 3, ilo=7, ihi=M - 8)
    return finish(bm, "Body")


# ------------------------------------------------------------------ CLAWS --
def build_claw(name, sx, big):
    """Whole cheliped as one mesh.  Origin = shoulder joint, reaching to -Y.
    sx = -1 builds it for the creature's right side (-X), +1 for the left."""
    bm = new_bm()
    rng = Rng(23 if big else 41)
    if big:
        elbow, wrist, tip = V(sx * 0.46, -0.50, 0.20), V(sx * 0.56, -0.90, 0.16), V(sx * 0.14, -2.2, -0.04)

        H, Tk, fp, ra, tilt, opn = 0.30, 0.165, 0.47, 0.15, 0.60, math.radians(13)
        NS, expo = 20, 0.88
    else:
        elbow, wrist, tip = V(sx * 0.34, -0.40, 0.15), V(sx * 0.40, -0.70, 0.12), V(sx * 0.10, -1.5, -0.02)
        H, Tk, fp, ra, tilt, opn = 0.125, 0.068, 0.36, 0.075, 0.50, math.radians(17)
        NS, expo = 16, 1.0
    O = Vector()

    # --- arm: merus and carpus with soft joints
    ball(bm, O, ra * 1.05, n=10, m=6)
    path = crom([O, O.lerp(elbow, 0.5) + V(sx * 0.03, 0.0, 0.07), elbow], 9)
    tube(bm, path, 12,
         lambda t, ph: ra * (0.72 + 0.36 * math.sin(PI * t) ** 0.8)
         * (1.0 + 0.25 * max(0.0, math.cos(ph)) ** 4) * (1.0 + 0.06 * math.sin(t * 17.0 + ph * 2.0)),
         up=V(0, 0, 1), cap0=ra * 0.4, cap1=ra * 0.4)
    for k in range(3 if big else 2):

        p = path[2 + k * 2]
        thorn(bm, p + V(0, 0, ra * 0.9), V(sx * 0.3, -0.35, 1.0), ra * rng.r(0.8, 1.1), ra * 0.2, n=5)
    ball(bm, elbow, ra * 0.98, n=10, m=6)
    mid = elbow.lerp(wrist, 0.5) + V(sx * 0.05, 0.0, 0.03)
    path = crom([elbow, mid, wrist], 7)
    tube(bm, path, 12,
         lambda t, ph: ra * (0.78 + 0.45 * math.sin(PI * t)) * (1.0 + 0.2 * max(0.0, math.cos(ph)) ** 3)
         * (1.0 + 0.1 * math.sin(ph * 4.0 + t * 5.0)),
         up=V(0, 0, 1), cap0=ra * 0.4, cap1=ra * 0.4)
    thorn(bm, mid + V(-sx * ra * 0.6, -ra * 0.3, ra * 0.7), V(-sx * 0.6, -0.5, 0.6),
          ra * (2.1 if big else 2.6), ra * 0.32, n=6, bend=V(0, -ra * 0.5, 0))
    ball(bm, wrist, H * 0.5, n=10, m=6)

    # --- claw frame: A along the claw, U towards the movable finger, S thin axis
    A = tip - wrist
    Lc = A.length

    A.normalize()
    U = V(0, 0, 1) * math.cos(tilt) + V(-sx, 0, 0) * math.sin(tilt)
    U = (U - A * U.dot(A)).normalized()
    S = A.cross(U)
    jface = 0 if S.z > 0.0 else NS // 2  # the face that looks up at the camera

    up_k = ((-0.03, 0.30), (0.0, 0.42), (0.12, 0.80), (0.28, 1.0), (fp - 0.08, 0.97),
            (fp - 0.03, 0.80), (fp + 0.02, 0.25), (fp + 0.07, 0.02), (0.70, -0.14),
            (0.90, -0.02), (0.97, 0.03))
    lo_k = ((-0.03, -0.28), (0.0, -0.40), (0.15, -0.78), (0.30, -0.88), (fp, -0.80),
            (0.70, -0.55), (0.90, -0.24), (0.97, -0.08))
    th_k = ((-0.03, 0.45), (0.0, 0.55), (0.15, 0.90), (0.30, 1.0), (fp, 0.85),
            (fp + 0.10, 0.60), (0.70, 0.42), (0.90, 0.25), (0.97, 0.12))
    fs = lin(-0.03, fp - 0.09, 12) + lin(fp - 0.065, fp + 0.075, 8) + lin(fp + 0.10, 0.97, 16)

    def d_palm(t, ph, P):

        f = t / Lc
        top = max(0.0, math.sin(ph))
        wp = 1.0 - sm(fp - 0.05, fp + 0.05, f)
        d = 0.05 * H * top ** 6 * (0.55 + 0.45 * math.sin(t * 38.0)) * wp * sm(0.02, 0.12, f)
        d += 0.035 * H * max(0.0, -math.sin(ph)) ** 8
        d += max(0.0, n3(P, 2.1 / H, 3.0) - 0.2) * 0.11 * H * (1.0 - sm(0.6, 0.95, f))
        return d + fbm(P, 1.05 / H, 3, 9.0) * 0.05 * H

    palm = slab(bm, wrist, A, U, S, [f * Lc for f in fs],
                lambda t: kf(up_k, t / Lc) * H, lambda t: kf(lo_k, t / Lc) * H,
                lambda t: kf(th_k, t / Lc) * Tk, NS, expo, d_palm,
                tip1=wrist + A * Lc + U * (0.05 * H))
    pg = palm['verts']

    # --- movable finger (dactyl), rotated open about the hinge
    Hp = wrist + A * ((fp - 0.04) * Lc) + U * (0.52 * H)

    A2 = A * math.cos(opn) + U * math.sin(opn)
    U2 = U * math.cos(opn) - A * math.sin(opn)
    Ld = Lc * (1.03 - (fp - 0.04))
    du_k = ((-0.05, 0.20), (0.0, 0.36), (0.12, 0.42), (0.35, 0.30), (0.60, 0.08),
            (0.80, -0.18), (0.96, -0.50))
    dl_k = ((-0.05, -0.25), (0.0, -0.40), (0.15, -0.46), (0.50, -0.52), (0.80, -0.60),
            (0.96, -0.66))
    dt_k = ((-0.05, 0.40), (0.0, 0.60), (0.20, 0.55), (0.60, 0.36), (0.90, 0.16), (0.96, 0.10))
    ND = 14 if big else 12

    def d_dact(t, ph, P):
        g = t / Ld
        d = 0.045 * H * max(0.0, math.sin(ph)) ** 6 * (0.6 + 0.4 * math.sin(t * 34.0)) * (1.0 - sm(0.5, 0.9, g))
        return d + fbm(P, 1.05 / H, 3, 2.0) * 0.04 * H * (1.0 - 0.6 * g)

    dact = slab(bm, Hp, A2, U2, S, [g * Ld for g in lin(-0.05, 0.96, 20)],

                lambda t: kf(du_k, t / Ld) * H, lambda t: kf(dl_k, t / Ld) * H,
                lambda t: kf(dt_k, t / Ld) * Tk, ND, 1.0, d_dact,
                tip1=Hp + A2 * Ld + U2 * (-0.74 * H))
    dg = dact['verts']
    ball(bm, Hp + U * (-0.06 * H), H * 0.36, n=10, m=6)

    # --- teeth: few blunt molars on the crusher, a fine saw on the cutter
    nt = 5 if big else 8
    for k in range(nt):
        f = fp + 0.11 + k * (0.86 - fp - 0.11) / (nt - 1)
        p = wrist + A * (f * Lc) + U * (kf(up_k, f) * H - 0.01 * H)
        sz = (1.0 - 0.45 * k / (nt - 1))
        if big:
            thorn(bm, p, U + A * 0.2, 0.075 * sz, 0.04 * sz, n=6)
        else:
            thorn(bm, p, U + A * 0.5, 0.040 * sz, 0.011, n=4)

        g = 0.16 + (k + 0.5) * 0.66 / nt
        p = Hp + A2 * (g * Ld) + U2 * (kf(dl_k, g) * H + 0.01 * H)
        if big:
            thorn(bm, p, A2 * 0.2 - U2, 0.07 * sz, 0.036 * sz, n=6)
        else:
            thorn(bm, p, A2 * 0.5 - U2, 0.038 * sz, 0.010, n=4)

    # --- crest thorns on the upper palm margin
    for f, ln in (((0.09, 0.50), (0.19, 0.62), (0.31, 0.44)) if big else ((0.10, 0.5), (0.24, 0.4))):
        p = wrist + A * (f * Lc) + U * (kf(up_k, f) * H * 0.95)
        thorn(bm, p, U - A * 0.15 + S * rng.r(-0.25, 0.25), ln * H, 0.13 * H, n=6,
              bend=A * (-0.12 * H))

    # --- barnacles on the camera-facing cheek of the palm
    bm.normal_update()
    taken = set()

    for k in range(7 if big else 3):
        i = rng.i(4, 13)
        j = (jface + rng.i(-3, 3)) % NS
        if (i, j) in taken:
            continue
        taken.add((i, j))
        v = pg[i][j]
        r = rng.r(0.13, 0.21) * H
        barnacle(bm, v.co.copy(), v.normal.copy(), r, r * rng.r(0.9, 1.3), rng)

    # --- glowing seams radiating from the hinge
    cracks(bm, pg, rng,
           [(16, jface + 2, -1, 1, 14, 0.65), (15, jface - 2, -1, -1, 12, 0.6),
            (22, jface + 1, 1, -1, 9, 0.75), (8, jface + NS // 2, 1, 1, 10, 0.6)]
           + ([(10, jface - 1, -1, 1, 8, 0.5), (17, jface + NS // 2 + 2, -1, -1, 11, 0.6)] if big else []),
           width=0.008 if big else 0.005, depth=0.012 if big else 0.006, ilo=2, ihi=len(pg) - 5)

    cracks(bm, dg, rng, [(3, (jface * ND) // NS + 1, 1, 1, 9, 0.75)],
           width=0.007 if big else 0.004, depth=0.009 if big else 0.005, ilo=2, ihi=len(dg) - 6)
    return finish(bm, name)


# ------------------------------------------------------------------- LEGS --
X_, Z_ = V(1, 0, 0), V(0, 0, 1)
S_ = X_.cross(Z_)  # thin axis of the leg sections


def build_coxa():
    bm = new_bm()
    rng = Rng(5)
    up_k = ((-0.07, 0.05), (-0.02, 0.10), (0.08, 0.135), (0.20, 0.14), (0.29, 0.125),
            (0.36, 0.10), (0.41, 0.05))


    def disp(t, ph, P):
        return (0.018 * bump((t - 0.27) / 0.035)
                + 0.02 * max(0.0, math.sin(ph)) ** 4 * bump((t - 0.13) / 0.12)
                + fbm(P, 9.0, 2, 1.0) * 0.012)

    g = slab(bm, Vector(), X_, Z_, S_, lin(-0.07, 0.41, 14),
             lambda t: kf(up_k, t), lambda t: -0.85 * kf(up_k, t),
             lambda t: 0.92 * kf(up_k, t), 14, 1.0, disp)['verts']
    ball(bm, Vector(), 0.115, n=10, m=6, axis=X_)
    thorn(bm, V(0.17, 0.0, 0.13), V(0.3, 0.1, 1.0), 0.09, 0.03)
    bm.normal_update()
    for i, j in ((5, 5), (8, 2)):
        v = g[i][j]
        barnacle(bm, v.co.copy(), v.normal.copy(), 0.032, 0.036, rng, n=6)
    cracks(bm, g, rng, [(4, 2, 1, 1, 7, 0.6)], width=0.007, depth=0.007, ilo=3, ihi=10)
    return finish(bm, "LegCoxa")



def build_femur():
    bm = new_bm()
    rng = Rng(9)
    L = LF
    ru_k = ((-0.05, 0.05), (-0.01, 0.09), (0.04, 0.125), (0.22, 0.168), (0.80, 0.125),
            (1.28, 0.098), (1.39, 0.108), (1.45, 0.125), (1.52, 0.10), (1.56, 0.05))

    def arch(t):
        return 0.05 * math.sin(PI * clamp(t / L, 0.0, 1.0))

    def up(t):
        return arch(t) + kf(ru_k, t)

    def disp(t, ph, P):

        mid = sm(0.05, 0.2, t) * (1.0 - sm(1.3, 1.45, t))
        return (0.03 * max(0.0, math.sin(ph)) ** 6 * (0.6 + 0.4 * math.sin(t * 30.0)) * mid
                + 0.012 * max(0.0, -math.sin(ph)) ** 6
                + max(0.0, n3(P, 8.0, 6.0) - 0.3) * 0.03 + fbm(P, 6.0, 3, 2.0) * 0.012)

    ts = [-0.05, -0.01, 0.04, 0.10] + lin(0.18, 1.28, 18) + [1.34, 1.39, 1.44, 1.48, 1.52, 1.56]
    g = slab(bm, Vector(), X_, Z_, S_, ts, up,
             lambda t: arch(t) - 0.72 * kf(ru_k, t) - 0.012,
             lambda t: 0.60 * kf(ru_k, t) + 0.012, 14, 1.0, disp)['verts']
    ball(bm, Vector(), 0.105, n=10, m=6, axis=X_)
    for k, t in enumerate((0.30, 0.52, 0.74, 0.96, 1.18)):
        thorn(bm, V(t, 0.0, up(t)), V(0.45, rng.r(-0.2, 0.2), 1.0), 0.17 - 0.02 * k, 0.03, n=5)
    thorn(bm, V(1.44, 0.0, up(1.44) - 0.01), V(0.55, 0.0, 1.0), 0.21, 0.04, n=6,
          bend=V(0.05, 0, 0))  # knee spike
    bm.normal_update()
    taken = set()

    for k in range(5):
        i, j = rng.i(5, 10), rng.i(1, 5)
        if (i, j) in taken:
            continue
        taken.add((i, j))
        v = g[i][j]
        r = rng.r(0.026, 0.042)
        barnacle(bm, v.co.copy(), v.normal.copy(), r, r * 1.1, rng, n=6)
    cracks(bm, g, rng, [(12, 5, 1, 1, 11, 0.75), (20, 2, -1, -1, 9, 0.7), (16, 9, 1, -1, 8, 0.7)],
           width=0.006, depth=0.008, ilo=4, ihi=len(ts) - 7)
    return finish(bm, "LegFemur")


def build_tibia():
    bm = new_bm()
    rng = Rng(13)

    L = LT
    ru_k = ((-0.04, 0.05), (0.03, 0.10), (0.20, 0.115), (0.90, 0.085), (1.40, 0.07),
            (1.46, 0.08), (1.50, 0.062), (1.54, 0.074), (1.62, 0.06), (1.90, 0.032),
            (2.05, 0.010))

    def arch(t):  # sabre curve; zero at the knee and at the tip
        return 0.14 * math.sin(PI * clamp(t / L, 0.0, 1.0) ** 0.85)

    def up(t):
        return arch(t) + kf(ru_k, t)

    def disp(t, ph, P):
        w = 1.0 - sm(1.4, 1.6, t)
        return (0.022 * max(0.0, math.sin(ph)) ** 6 * (0.6 + 0.4 * math.sin(t * 36.0)) * w * sm(0.05, 0.2, t)
                + 0.008 * max(0.0, -math.sin(ph)) ** 6
                + (max(0.0, n3(P, 9.0, 8.0) - 0.3) * 0.022 + fbm(P, 7.0, 3, 5.0) * 0.009) * w)


    ts = ([-0.04, 0.0, 0.05, 0.12] + lin(0.20, 1.40, 20)
          + [1.44, 1.47, 1.50, 1.53, 1.56, 1.62] + lin(1.70, 2.05, 8))

    def mat(i, j):
        if 0 <= i < len(ts) - 1 and ts[i] >= 1.465 and ts[i + 1] <= 1.535:
            return FLEISCH  # soft joint before the dactyl
        return PANZER

    g = slab(bm, Vector(), X_, Z_, S_, ts, up,
             lambda t: arch(t) - 0.80 * kf(ru_k, t),
             lambda t: 0.60 * kf(ru_k, t) + 0.004, 12, 1.0, disp, mat=mat,
             tip1=V(L, 0.0, 0.0))['verts']
    ball(bm, Vector(), 0.092, n=10, m=6, axis=X_)
    for k in range(7):
        t = 0.26 + k * 0.17

        thorn(bm, V(t, 0.0, up(t)), V(0.7, rng.r(-0.2, 0.2), 1.0), 0.13 - 0.011 * k, 0.022, n=5)
    for t in (1.63, 1.75, 1.87):
        thorn(bm, V(t, 0.0, arch(t) - 0.80 * kf(ru_k, t) + 0.006), V(0.6, 0.0, -1.0), 0.05, 0.012, n=4)
    bm.normal_update()
    for i, j in ((5, 2), (6, 4), (8, 1)):
        v = g[i][j]
        r = rng.r(0.022, 0.034)
        barnacle(bm, v.co.copy(), v.normal.copy(), r, r * 1.1, rng, n=6)
    cracks(bm, g, rng, [(9, 4, 1, 1, 12, 0.8), (14, 1, 1, -1, 9, 0.75), (19, 8, -1, 1, 8, 0.7)],
           width=0.005, depth=0.007, ilo=4, ihi=22)
    return finish(bm, "LegTibia")


# ------------------------------------------------------------------ BUILD --
def build():
    """Returns [Body, ClawBig, ClawSmall, LegCoxa, LegFemur, LegTibia]."""

    clear_previous()
    noise.seed_set(1)
    return [build_body(),
            build_claw("ClawBig", -1.0, True),
            build_claw("ClawSmall", 1.0, False),
            build_coxa(), build_femur(), build_tibia()]


def preview(clearance=1.05):
    """Builds the parts and assembles a posed preview (legs via 2-bone IK)."""
    body, claw_big, claw_small, coxa, femur, tibia = build()
    col = get_collection()
    body.location = (0.0, 0.0, clearance)
    claw_big.parent = body
    claw_big.location = CLAW_BIG_MOUNT
    claw_big.rotation_euler = (math.radians(-6), 0.0, math.radians(-8))

    claw_small.parent = body
    claw_small.location = CLAW_SMALL_MOUNT
    claw_small.rotation_euler = (math.radians(4), 0.0, math.radians(14))

    left_targets = ((2.35, -1.25), (2.95, -0.20), (2.85, 0.95), (2.05, 1.95))
    right_targets = ((-2.50, -1.05), (-3.00, 0.05), (-2.75, 1.15), (-1.90, 2.05))
    legs = [(m, t) for m, t in zip(LEG_MOUNTS_LEFT, left_targets)]
    legs += [((-m[0], m[1], m[2]), t) for m, t in zip(LEG_MOUNTS_LEFT, right_targets)]
    for k, (mount, (tx, ty)) in enumerate(legs):
        if k == 0:
            cx, fe, ti = coxa, femur, tibia
        else:
            cx, fe, ti = (bpy.data.objects.new("%s.%03d" % (o.name, k), o.data)
                          for o in (coxa, femur, tibia))
            for o in (cx, fe, ti):
                col.objects.link(o)

        mx, my, mz = mount
        yaw = math.atan2(ty - my, tx - mx)
        cx.parent = body
        cx.location = mount
        cx.rotation_euler = (0.0, 0.0, yaw)
        hx, hy = mx + math.cos(yaw) * LC, my + math.sin(yaw) * LC
        dx, dz = math.hypot(tx - hx, ty - hy), -clearance - mz
        d = clamp(math.hypot(dx, dz), abs(LT - LF) + 0.05, LF + LT - 0.05)
        al = math.atan2(dz, dx)
        be = math.acos(clamp((LF * LF + d * d - LT * LT) / (2 * LF * d), -1.0, 1.0))
        ga = math.acos(clamp((LF * LF + LT * LT - d * d) / (2 * LF * LT), -1.0, 1.0))
        fe.parent = cx
        fe.location = (LC, 0.0, 0.0)
        fe.rotation_euler = (0.0, -(al + be), 0.0)
        ti.parent = fe
        ti.location = (LF, 0.0, 0.0)

        ti.rotation_euler = (0.0, PI - ga, 0.0)
    return body


if __name__ == "__main__":
    preview()