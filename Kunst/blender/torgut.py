# Lampenschmiede river gate props -- Blender 5.x, procedural (bpy, bmesh, mathutils, math only)
# build() -> [Torbruch, Signalfeuer, Barrikade, Schmiedekarren]; front = -Y, Z up, metres.
import bpy
import bmesh
import math
from math import sin, cos, pi, radians, sqrt
from mathutils import Vector, Matrix, Euler

MATS = ['Marmor', 'Eiche', 'Schiffsholz', 'Silber', 'Eisen', 'Bronze', 'Glut', 'Seil', 'Fahne', 'Ruine']
MI = {n: i for i, n in enumerate(MATS)}
PAL = {  # name: (colour, metallic, roughness, emission strength)
    'Marmor': ((0.80, 0.80, 0.76), 0.0, 0.45, 0.0), 'Eiche': ((0.16, 0.09, 0.05), 0.0, 0.75, 0.0),
    'Schiffsholz': ((0.55, 0.45, 0.31), 0.0, 0.7, 0.0), 'Silber': ((0.82, 0.84, 0.88), 1.0, 0.28, 0.0),
    'Eisen': ((0.10, 0.10, 0.11), 1.0, 0.5, 0.0), 'Bronze': ((0.55, 0.33, 0.13), 1.0, 0.38, 0.0),
    'Glut': ((1.0, 0.22, 0.03), 0.0, 0.6, 4.0), 'Seil': ((0.42, 0.33, 0.20), 0.0, 0.9, 0.0),
    'Fahne': ((0.05, 0.13, 0.42), 0.0, 0.85, 0.0), 'Ruine': ((0.11, 0.10, 0.095), 0.0, 0.9, 0.0)}
V = Vector


# ----------------------------------------------------------------------------- utilities
class Rng:
    """Small deterministic Park-Miller generator (no 'random' module needed)."""
    def __init__(self, seed):
        self.s = (seed * 7919 + 104729) % 2147483647 or 1
        for _ in range(4):
            self.u()

    def u(self):
        self.s = (self.s * 48271) % 2147483647
        return self.s / 2147483647.0

    def r(self, a, b):
        return a + (b - a) * self.u()


def TR(x=0.0, y=0.0, z=0.0, rx=0.0, ry=0.0, rz=0.0):
    return Matrix.Translation((x, y, z)) @ Euler((radians(rx), radians(ry), radians(rz)), 'XYZ').to_matrix().to_4x4()


def m_dir(p0, p1, roll=0.0):
    """Rigid matrix: local X runs p0 -> p1, origin at the midpoint. Returns (M, length)."""
    p0 = V(p0); p1 = V(p1); d = p1 - p0; L = d.length; x = d / L
    up = V((0, 0, 1)) if abs(x.z) < 0.95 else V((0, 1, 0))
    y = up.cross(x).normalized(); z = x.cross(y)
    M = Matrix((x, y, z)).transposed().to_4x4()
    M.translation = (p0 + p1) / 2
    if roll:
        M = M @ Matrix.Rotation(roll, 4, 'X')
    return M, L


def m_face(th, r, z):
    """Frame on a round tower: local -Y points outward at angle th, local X is the tangent."""
    o = V((cos(th), sin(th), 0.0))
    M = Matrix(((-o.y, -o.x, 0.0), (o.x, -o.y, 0.0), (0.0, 0.0, 1.0))).to_4x4()
    M.translation = o * r + V((0, 0, z))
    return M


def crom(P, sub=3):
    """Catmull-Rom resampling (works for Vectors and floats)."""
    out = []; n = len(P)
    for i in range(n - 1):
        p0 = P[max(i - 1, 0)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(i + 2, n - 1)]
        for k in range(sub):
            t = k / sub
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (3 * p1 - p0 - 3 * p2 + p3) * t * t * t))
    out.append(P[-1])
    return out


def _bevel(b, off, seg=1):
    bmesh.ops.bevel(b, geom=b.edges[:], offset=off, offset_type='OFFSET', segments=seg,
                    profile=0.5, affect='EDGES', clamp_overlap=True)


def _skin(b, rings, loop=False, mats=None):
    n = len(rings)

    def band(r0, r1, mi):
        if len(r0) == 1 and len(r1) == 1:
            return
        m = max(len(r0), len(r1))
        for i in range(m):
            j = (i + 1) % m
            if len(r0) == 1:
                vs = (r0[0], r1[i], r1[j])
            elif len(r1) == 1:
                vs = (r0[i], r0[j], r1[0])
            else:
                vs = (r0[i], r0[j], r1[j], r1[i])
            b.faces.new(vs).material_index = mi
    for k in range(n - 1):
        band(rings[k], rings[k + 1], mats[k] if mats else 0)
    if loop:
        band(rings[-1], rings[0], mats[n - 1] if mats else 0)
    else:
        if len(rings[0]) > 2:
            b.faces.new(rings[0]).material_index = mats[0] if mats else 0
        if len(rings[-1]) > 2:
            b.faces.new(rings[-1]).material_index = mats[n - 2] if mats else 0


# ----------------------------------------------------------------------------- bmesh primitives
def box_bm(sx, sy, sz, bev=0.0, jit=0.0, rng=None):
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1.0)
    for v in b.verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
        if jit:
            v.co += V((rng.r(-jit, jit), rng.r(-jit, jit), rng.r(-jit, jit)))
    if bev > 0:
        _bevel(b, bev)
    return b


def hexa_bm(c, bev=0.0):
    """Hexahedron from 8 corners: 0-3 bottom loop, 4-7 top loop."""
    b = bmesh.new()
    v = [b.verts.new(p) for p in c]
    for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        b.faces.new([v[i] for i in q])
    if bev > 0:
        _bevel(b, bev)
    return b


def prism_bm(poly, y0, y1, bev=0.0):
    """Extrude an (x, z) outline along Y."""
    b = bmesh.new()
    a = [b.verts.new((x, y0, z)) for x, z in poly]
    c = [b.verts.new((x, y1, z)) for x, z in poly]
    n = len(poly)
    b.faces.new(a); b.faces.new(c[::-1])
    for i in range(n):
        j = (i + 1) % n
        b.faces.new((a[i], c[i], c[j], a[j]))
    if bev > 0:
        _bevel(b, bev)
    return b


def lathe_bm(prof, segs, rfun=None, twist=None, zfun=None, loop=False, mats=None, a0=0.0):
    """Revolve an (r, z) profile about Z. r = 0 gives a pole. rfun/zfun(i, k, a, z) modulate."""
    b = bmesh.new(); rings = []
    for k, (r, z) in enumerate(prof):
        if r < 1e-5:
            rings.append([b.verts.new((0, 0, z))]); continue
        ring = []
        for i in range(segs):
            a = a0 + 2 * pi * i / segs
            rr = r * (rfun(i, k, a, z) if rfun else 1.0)
            zz = z + (zfun(i, k, a, z) if zfun else 0.0)
            aa = a + (twist(z) if twist else 0.0)
            ring.append(b.verts.new((rr * cos(aa), rr * sin(aa), zz)))
        rings.append(ring)
    _skin(b, rings, loop, [MI[m] for m in mats] if mats else None)
    return b


def tube_bm(pts, rad, segs=6, loop=False):
    """Sweep a circle along a path with parallel-transport frames. radius 0 gives a point."""
    b = bmesh.new(); n = len(pts)
    pts = [V(p) for p in pts]
    rad = list(rad) if isinstance(rad, (list, tuple)) else [rad] * n
    T = []
    for i in range(n):
        t = (pts[(i + 1) % n] - pts[i - 1]) if loop else (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
        T.append(t.normalized())
    ref = V((0, 0, 1)) if abs(T[0].z) < 0.9 else V((1, 0, 0))
    nrm = (ref - T[0] * ref.dot(T[0])).normalized()
    rings = []
    for i in range(n):
        if i > 0:
            nrm = T[i - 1].rotation_difference(T[i]) @ nrm
            nrm = (nrm - T[i] * nrm.dot(T[i])).normalized()
        bn = T[i].cross(nrm)
        if rad[i] < 1e-5:
            rings.append([b.verts.new(pts[i])])
        else:
            rings.append([b.verts.new(pts[i] + (nrm * cos(2 * pi * j / segs) + bn * sin(2 * pi * j / segs)) * rad[i])
                          for j in range(segs)])
    _skin(b, rings, loop)
    return b


def leaf_bm(spine, widths, thick, side, cup=0.0):
    """Leaf / blade solid: diamond cross-section along a spine, pointed where width = 0."""
    b = bmesh.new(); n = len(spine); rings = []
    spine = [V(p) for p in spine]; side = V(side); wmax = max(widths)
    for i in range(n):
        t = (spine[min(i + 1, n - 1)] - spine[max(i - 1, 0)]).normalized()
        s = (side - t * side.dot(t)).normalized()
        nn = t.cross(s); w = widths[i]; p = spine[i]
        if w < 1e-5:
            rings.append([b.verts.new(p)])
        else:
            th = thick * (0.45 + 0.55 * w / wmax)
            rings.append([b.verts.new(p - s * w + nn * cup * w), b.verts.new(p + nn * th * 0.5),
                          b.verts.new(p + s * w + nn * cup * w), b.verts.new(p - nn * th * 0.5)])
    _skin(b, rings)
    return b


def rock_bm(rng, sx, sy, sz, n=9):
    """Angular rubble stone: convex hull of a jittered point shell."""
    b = bmesh.new()
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n; r = sqrt(max(0.0, 1 - z * z)); a = i * 2.39996 + rng.r(-0.5, 0.5)
        k = rng.r(0.7, 1.0)
        b.verts.new((0.5 * sx * k * r * cos(a), 0.5 * sy * k * r * sin(a), 0.5 * sz * k * z))
    bmesh.ops.convex_hull(b, input=b.verts[:])
    loose = [v for v in b.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(b, geom=loose, context='VERTS')
    return b


def cloth_bm(w, h, nx, nz, rng, wave=0.05, tear=0.5, thick=0.012, drop=0.0):
    """Torn hanging cloth (thin closed solid). Top edge on z = 0 (sheared by 'drop'), faces -Y."""
    b = bmesh.new(); F = []; B = []
    ph = rng.r(0, 6.28)
    lens = []
    for i in range(nx + 1):
        f = 0.45 * rng.u() + (0.55 if rng.u() < 0.28 else 0.0)
        lens.append(h * (1 - tear * f))
    for i in range(nx + 1):
        u = i / nx; x = (u - 0.5) * w; top = -drop * u
        fc = []; bc = []
        for j in range(nz + 1):
            t = j / nz
            y = wave * t * sin(u * 7.5 + ph + 2.0 * t) + 0.35 * wave * sin(u * 17.0 + ph * 2 + 5 * t) * t - 0.06 * t * t * h
            z = top - lens[i] * t
            xx = x * (1 - 0.06 * t * sin(u * 3.1 + ph))
            fc.append(b.verts.new((xx, y, z))); bc.append(b.verts.new((xx, y + thick, z)))
        F.append(fc); B.append(bc)
    for i in range(nx):
        for j in range(nz):
            b.faces.new((F[i][j], F[i + 1][j], F[i + 1][j + 1], F[i][j + 1]))
            b.faces.new((B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j]))
        b.faces.new((F[i][0], B[i][0], B[i + 1][0], F[i + 1][0]))
        b.faces.new((F[i][nz], F[i + 1][nz], B[i + 1][nz], B[i][nz]))
    for j in range(nz):
        b.faces.new((F[0][j], F[0][j + 1], B[0][j + 1], B[0][j]))
        b.faces.new((F[nx][j], B[nx][j], B[nx][j + 1], F[nx][j + 1]))
    return b


def shield_bm(h=1.0, w=0.56, dome=0.06, field='Fahne'):
    """Elven leaf shield, front towards -Y: silver rim, cloth-faced field, bronze boss, oak back."""
    b = bmesh.new(); N = 22
    d = (h * h - w * w) / (4 * w); Rv = d + w / 2
    out = []
    for i in range(N):
        t = 2 * pi * i / N
        u = cos(t); sg = 1 if sin(t) >= 0 else -1
        out.append((sg * (sqrt(max(0.0, Rv * Rv - (u * h / 2) ** 2)) - d), h / 2 * (u + 0.16 * (1 - u * u))))
    zc = 0.08 * h
    fy = lambda k: -dome * (1 - k * k)
    spec = [(0.0, fy(0) - 0.045), (0.09, fy(0) - 0.036), (0.19, fy(0.19) - 0.012), (0.23, fy(0.23)),
            (0.86, fy(0.86)), (0.90, fy(0.90) - 0.014), (1.0, -0.004), (1.0, 0.024),
            (0.5, 0.024 - 0.7 * dome * 0.75), (0.0, 0.024 - 0.7 * dome)]
    rings = []
    for k, y in spec:
        if k == 0.0:
            rings.append([b.verts.new((0, y, zc))])
        else:
            rings.append([b.verts.new((x * k, y, zc + (z - zc) * k)) for x, z in out])
    _skin(b, rings, False, [MI[m] for m in ('Bronze', 'Bronze', 'Bronze', field, 'Silber', 'Silber', 'Silber', 'Eiche', 'Eiche')])
    return b


# ----------------------------------------------------------------------------- assembler
class Asm:
    """Collects finished bmesh pieces into one mesh: local box-UVs in metres, outward normals."""
    def __init__(self, name, seed, lim=None):
        self.name = name; self.rng = Rng(seed); self.lim = lim   # lim: (xmin, xmax, ymin, ymax, zmin, zmax)
        self.Vs = []; self.Fs = []; self.Ms = []; self.UV = []; self.Sm = []; self.Sharp = []

    def add(self, b, mat=None, M=None, smooth=0.0):
        if len(b.faces) == 0:
            b.free(); return
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        if M is None:
            M = Matrix.Identity(4)
        mi = MI[mat] if isinstance(mat, str) else mat
        base = len(self.Vs)
        b.verts.index_update()
        co = [M @ v.co for v in b.verts]
        if self.lim:   # nudge stray pieces (rubble, splinters) back inside the footprint
            sh = V((0, 0, 0))
            for ax in range(3):
                lo = min(c[ax] for c in co); hi = max(c[ax] for c in co)
                a, z = self.lim[2 * ax], self.lim[2 * ax + 1]
                if lo < a and hi + (a - lo) <= z:
                    sh[ax] = a - lo
                elif hi > z and lo - (hi - z) >= a:
                    sh[ax] = z - hi
            if sh.length_squared > 0:
                co = [c + sh for c in co]
        for c in co:
            self.Vs.append(c[:])
        ou = self.rng.r(0, 3); ov = self.rng.r(0, 3)
        for f in b.faces:
            n = f.normal; ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            loops = list(f.loops)
            self.Fs.append([base + l.vert.index for l in loops])
            self.Ms.append(f.material_index if mi is None else mi)
            self.Sm.append(smooth > 0)
            for l in loops:
                c = l.vert.co
                if az >= ax and az >= ay:
                    self.UV += (c.x + ou, c.y + ov)
                elif ay >= ax:
                    self.UV += (c.x + ou, c.z + ov)
                else:
                    self.UV += (c.y + ou, c.z + ov)
        if smooth > 0:
            lim = radians(smooth)
            for e in b.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim:
                    self.Sharp.append((base + e.verts[0].index, base + e.verts[1].index))
        b.free()

    # --- convenience wrappers
    def box(self, size, M, mat, bev=0.012, jit=0.0):
        self.add(box_bm(size[0], size[1], size[2], bev, jit, self.rng), mat, M)

    def beam(self, p0, p1, w, h, mat, bev=0.012, roll=0.0, jit=0.0):
        M, L = m_dir(p0, p1, roll)
        self.add(box_bm(L, w, h, bev, jit, self.rng), mat, M)

    def tube(self, pts, rad, mat, segs=6, M=None, loop=False, smooth=65.0):
        self.add(tube_bm(pts, rad, segs, loop), mat, M, smooth)

    def lathe(self, prof, segs, mat=None, M=None, smooth=40.0, **kw):
        self.add(lathe_bm(prof, segs, **kw), mat, M, smooth)

    def leaf(self, spine, widths, thick, side, mat, M=None, cup=0.0, smooth=0.0):
        self.add(leaf_bm(spine, widths, thick, side, cup), mat, M, smooth)

    def rock(self, loc, size, mat, n=9):
        r = self.rng
        M = Matrix.Translation(loc) @ Euler((r.r(0, 6.28), r.r(0, 6.28), r.r(0, 6.28))).to_matrix().to_4x4()
        self.add(rock_bm(r, size[0], size[1], size[2], n), mat, M)

    def ring(self, c, axis, r, tr, mat, n=10, segs=4):
        axis = V(axis).normalized(); ref = V((0, 0, 1)) if abs(axis.z) < 0.9 else V((1, 0, 0))
        u = axis.cross(ref).normalized(); w = axis.cross(u)
        self.tube([V(c) + (u * cos(2 * pi * i / n) + w * sin(2 * pi * i / n)) * r for i in range(n)],
                  tr, mat, segs=segs, loop=True, smooth=80)

    def wrap(self, c, axis, r, mat, turns=3, tr=0.012, n=10, segs=4):
        axis = V(axis).normalized()
        for k in range(turns):
            self.ring(V(c) + axis * (k - (turns - 1) / 2) * tr * 1.9, axis, r + self.rng.r(0, 0.004), tr, mat, n, segs)

    def spike(self, p, d, length, r, mat):
        p = V(p); d = V(d).normalized()
        self.add(tube_bm([p, p + d * length], [r, 0.0], 3), mat)

    def splinters(self, p, d, spread, mat, n=4, lmin=0.15, lmax=0.5, r=0.03):
        R = self.rng; p = V(p); d = V(d).normalized()
        for _ in range(n):
            o = V((R.r(-1, 1), R.r(-1, 1), R.r(-1, 1)))
            self.spike(p + o * spread, d + o * 0.25, R.r(lmin, lmax), R.r(0.6, 1.0) * r, mat)

    def tris(self):
        return sum(len(f) - 2 for f in self.Fs)

    def to_object(self, coll):
        old = bpy.data.objects.get(self.name)
        if old is not None:
            om = old.data
            bpy.data.objects.remove(old, do_unlink=True)
            if om is not None and om.users == 0:
                bpy.data.meshes.remove(om)
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.Vs, [], self.Fs)
        me.polygons.foreach_set('material_index', self.Ms)
        me.polygons.foreach_set('use_smooth', self.Sm)
        uvl = me.uv_layers.new(name='UVMap')
        uvl.data.foreach_set('uv', self.UV)
        for n in MATS:
            me.materials.append(get_mat(n))
        me.update(calc_edges=True)
        if self.Sharp:
            sh = set((min(a, b), max(a, b)) for a, b in self.Sharp)
            flags = [((min(e.vertices[0], e.vertices[1]), max(e.vertices[0], e.vertices[1])) in sh) for e in me.edges]
            try:
                at = me.attributes.get('sharp_edge') or me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE')
                at.data.foreach_set('value', flags)
            except Exception:
                pass
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        ob['triangles'] = self.tris()
        coll.objects.link(ob)
        return ob


def get_mat(name):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    col, metal, rough, emit = PAL[name]
    m.diffuse_color = (col[0], col[1], col[2], 1.0); m.metallic = metal; m.roughness = rough
    try:
        if m.node_tree is None:
            m.use_nodes = True
        bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf is not None:
            bsdf.inputs['Base Color'].default_value = (col[0], col[1], col[2], 1.0)
            bsdf.inputs['Metallic'].default_value = metal
            bsdf.inputs['Roughness'].default_value = rough
            if emit > 0:
                bsdf.inputs['Emission Color'].default_value = (col[0], col[1], col[2], 1.0)
                bsdf.inputs['Emission Strength'].default_value = emit
    except Exception:
        pass
    return m


# ----------------------------------------------------------------------------- shared parts
def anvil(A, M, s=1.0):
    """Anvil, base centre at local origin, horn towards +X."""
    P = [(-0.17, 0), (0.17, 0), (0.17, 0.045), (0.10, 0.085), (0.075, 0.15), (0.17, 0.19), (0.17, 0.27),
         (-0.27, 0.27), (-0.27, 0.225), (-0.12, 0.19), (-0.075, 0.15), (-0.10, 0.085), (-0.17, 0.045)]
    A.add(prism_bm([(x * s, z * s) for x, z in P], -0.07 * s, 0.07 * s, 0.009 * s), 'Eisen', M)
    A.box((0.38 * s, 0.2 * s, 0.045 * s), M @ TR(0, 0, 0.0225 * s), 'Eisen', bev=0.009 * s)
    A.tube([V((0.16, 0, 0.222)) * s, V((0.29, 0, 0.232)) * s, V((0.37, 0, 0.248)) * s, V((0.43, 0, 0.262)) * s],
           [0.05 * s, 0.038 * s, 0.024 * s, 0.006 * s], 'Eisen', segs=8, M=M, smooth=60)


def hammer(A, p_end, p_head, s=1.0, head='Eisen'):
    M, L = m_dir(p_end, p_head)
    A.tube([V((-L / 2, 0, 0)), V((0, 0, 0)), V((L / 2 + 0.03 * s, 0, 0))], [0.017 * s, 0.014 * s, 0.016 * s], 'Eiche', segs=6, M=M)
    A.box((0.055 * s, 0.15 * s, 0.055 * s), M @ TR(L / 2, 0, 0), head, bev=0.008 * s)
    A.box((0.04 * s, 0.045 * s, 0.04 * s), M @ TR(L / 2, -0.09 * s, 0), head, bev=0.012 * s)


def tongs(A, M):
    """Smith's tongs lying in the local XY plane, handles at x = 0, jaws at x = 0.55."""
    for sg in (1, -1):
        pts = [V((0, 0.04 * sg, 0)), V((0.2, 0.022 * sg, 0)), V((0.37, 0.004 * sg, 0)), V((0.41, -0.012 * sg, 0)),
               V((0.47, -0.03 * sg, 0)), V((0.55, -0.008 * sg, 0))]
        A.tube(pts, [0.008, 0.009, 0.011, 0.012, 0.011, 0.009], 'Eisen', segs=4, M=M @ TR(0, 0, 0.006 * sg), smooth=95)
    A.tube([V((0.395, 0, -0.02)), V((0.395, 0, 0.02))], 0.012, 'Eisen', segs=6, M=M)


def spearhead(A, pb, pt, mat='Silber'):
    M, L = m_dir(pb, pt); k = L / 0.34
    xs = (-0.5, -0.42, -0.2, 0.05, 0.3, 0.5); ws = (0.012, 0.03, 0.046, 0.036, 0.02, 0.0)
    A.leaf([V((x * L, 0, 0)) for x in xs], [w * k for w in ws], 0.022 * k, V((0, 1, 0)), mat, M)
    A.tube([V((-0.5 * L - 0.13 * k, 0, 0)), V((-0.5 * L + 0.04 * k, 0, 0))], [0.025 * k, 0.013 * k], mat, segs=6, M=M)


def spear(A, p0, p1, head=0.34, shaft='Schiffsholz'):
    p0 = V(p0); p1 = V(p1); d = (p1 - p0).normalized()
    A.tube([p0, p1 - d * (head + 0.05)], 0.02, shaft, segs=6)
    spearhead(A, p1 - d * head, p1)


def leaf_hinge(A, M, L=1.25):
    """Silver leaf strap hinge on the plane y = 0, strap along +X, standing out towards -Y."""
    k = L / 1.25
    xs = (0, 0.25, 0.5, 0.75, 0.9, 1.05, 1.18, 1.25); ws = (0.05, 0.055, 0.04, 0.03, 0.055, 0.085, 0.05, 0.0)
    A.leaf([V((x * k, -0.013, 0)) for x in xs], ws, 0.026, V((0, 0, 1)), 'Silber', M)
    for sg in (1, -1):
        pts = crom([V((0.40 * k, -0.014, 0)), V((0.52 * k, -0.014, 0.10 * sg)), V((0.66 * k, -0.014, 0.22 * sg)),
                    V((0.63 * k, -0.014, 0.31 * sg)), V((0.54 * k, -0.014, 0.29 * sg)), V((0.555 * k, -0.014, 0.225 * sg))], 2)
        n = len(pts)
        A.tube(pts, [0.015 - 0.008 * i / (n - 1) for i in range(n)], 'Silber', segs=4, M=M, smooth=95)
        A.leaf([V((0.50 * k, -0.012, 0.085 * sg)), V((0.44 * k, -0.012, 0.15 * sg)), V((0.37 * k, -0.012, 0.19 * sg)),
                V((0.31 * k, -0.012, 0.2 * sg))], (0.008, 0.036, 0.028, 0.0), 0.018, V((1, 0, 0.6 * sg)), 'Silber', M)
    A.tube([V((-0.035, -0.02, -0.09)), V((-0.035, -0.02, 0.09))], 0.036, 'Silber', segs=8, M=M)


def swan_neck(A, M, mat='Silber', broken=False):
    """Swan-neck corbel growing out of a wall (wall behind +Y), curving up to a bowed head."""
    P = [V((0, 0.03, 0)), V((0, -0.2, 0.02)), V((0, -0.34, 0.2)), V((0, -0.28, 0.42)), V((0, -0.2, 0.56)),
         V((0, -0.22, 0.68)), V((0, -0.31, 0.725)), V((0, -0.39, 0.67)), V((0, -0.435, 0.585))]
    Rr = [0.062, 0.057, 0.05, 0.043, 0.038, 0.04, 0.05, 0.034, 0.006]
    if broken:
        P = P[:4]; Rr = Rr[:4]
    A.tube(crom(P, 3), crom(Rr, 3), mat, segs=7, M=M, smooth=60)
    for sg in (1, -1):
        A.leaf([V((0.04 * sg, -0.03, 0.0)), V((0.14 * sg, -0.05, 0.08)), V((0.27 * sg, -0.04, 0.22)), V((0.36 * sg, -0.02, 0.4))],
               (0.03, 0.07, 0.055, 0.0), 0.03, V((sg, 0, -0.7)), mat, M, cup=0.2)


def lancet_outline(w, h0, n=4):
    pts = [(-w / 2, 0.0), (w / 2, 0.0)]
    for j in range(n):
        ph = radians(60) * j / n
        pts.append((-w / 2 + w * cos(ph), h0 + w * sin(ph)))
    pts.append((0.0, h0 + w * 0.866))
    for j in range(n - 1, -1, -1):
        ph = radians(60) * j / n
        pts.append((w / 2 - w * cos(ph), h0 + w * sin(ph)))
    return pts


def lancet(A, M, w=0.3, h0=0.85):
    """Slender pointed window: dark opening, stone roll frame, silver sill."""
    o = lancet_outline(w, h0)
    A.add(prism_bm(o, -0.02, 0.05), 'Ruine', M)
    A.tube([V((x * 1.12, -0.035, z * 1.02 + 0.0)) for x, z in o[1:] + o[:1]], 0.036, 'Marmor', segs=5, M=M, smooth=80)
    A.box((w + 0.16, 0.09, 0.05), M @ TR(0, -0.03, -0.02), 'Silber', bev=0.012)


# ----------------------------------------------------------------------------- 1 Torbruch
ZS = 2.9   # springing height of the gate arch


MCX, MCY = 1.2, -0.1   # centre of the rubble fan


def mound_edge(th):
    """Irregular outline radius of the rubble fan in direction th."""
    c = cos(th); s_ = sin(th); rb = 1e9
    if c > 1e-6: rb = min(rb, (4.3 - MCX) / c)
    if c < -1e-6: rb = min(rb, (-1.9 - MCX) / c)
    if s_ > 1e-6: rb = min(rb, (1.9 - MCY) / s_)
    if s_ < -1e-6: rb = min(rb, (-1.98 - MCY) / s_)
    return rb * (0.88 + 0.09 * sin(3 * th + 1.0) + 0.03 * sin(7 * th))


def hm(x, y):
    """Height of the rubble slope in the breach."""
    g = lambda cx, cy, sx, sy, a: a * math.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
    h = (g(0.9, -0.1, 1.3, 0.9, 1.25) + g(2.2, -0.9, 1.0, 0.8, 0.7) + g(-0.3, -1.1, 0.9, 0.6, 0.38)
         + g(0.7, 1.1, 1.2, 0.7, 0.8) + g(3.4, -1.25, 0.8, 0.5, 0.42))
    h += 0.06 * sin(3.1 * x + 1.0) * cos(2.7 * y) + 0.04 * sin(7.3 * x + y * 5.1)
    t = sqrt((x - MCX) ** 2 + (y - MCY) ** 2) / mound_edge(math.atan2(y - MCY, x - MCX))
    m = max(0.0, min(1.0, (1.0 - t) / 0.45))
    return max(0.0, h * m * m * (3 - 2 * m))


def on_slope(x, y, yaw, lift=0.0):
    e = 0.15
    n = V((-(hm(x + e, y) - hm(x - e, y)) / (2 * e), -(hm(x, y + e) - hm(x, y - e)) / (2 * e), 1.0)).normalized()
    xa = V((cos(yaw), sin(yaw), 0.0)); xa = (xa - n * xa.dot(n)).normalized(); ya = n.cross(xa)
    M = Matrix((xa, ya, n)).transposed().to_4x4()
    M.translation = V((x, y, hm(x, y) + lift))
    return M


def tower(A, cx, cy, zlow, ncr, ch, th_hi, windows):
    """Round gate tower: flared plinth, ribs, blind arcade, hollow shattered top of loose courses."""
    R = A.rng; M = TR(cx, cy, 0)
    rad = lambda z: 1.0 - 0.012 * z

    def lim(th):
        d = 0.5 + 0.5 * cos(th - th_hi)
        v = ncr * d ** 0.7 + 0.7 * (0.6 * sin(3 * th + 1.3) + 0.4 * sin(7 * th + 0.4))
        if d > 0.955:
            v = ncr
        return max(0, min(ncr, int(v + 0.5)))
    top = lambda th: zlow + ch * lim(th)
    prof = [(1.17, 0), (1.17, 0.2), (1.12, 0.3), (1.05, 0.5), (1.0, 0.78)]
    if zlow > 3.2:
        prof += [(1.0, 2.8), (1.05, 2.86), (1.05, 2.98), (1.0, 3.04)]
    prof = [(r * rad(z), z) for r, z in prof]
    ro = rad(zlow); ri = ro - 0.34
    prof += [(ro, zlow), (ri, zlow), (ri, zlow - 0.75), (0, zlow - 0.68)]
    A.lathe(prof, 24, M=M, mats=['Marmor'] * (len(prof) - 3) + ['Ruine', 'Ruine'], smooth=40, a0=radians(7.5))
    # silver inlay bands
    bands = [0.6] + ([2.89] if zlow > 3.2 else [])
    for zb in bands:
        r0 = (1.03 if zb < 1 else 1.05) * rad(zb)
        A.lathe([(r0 - 0.02, zb), (r0 + 0.012, zb), (r0 + 0.012, zb + 0.06), (r0 - 0.02, zb + 0.06)], 24, 'Silber', M, loop=True, a0=radians(7.5))
    # shattered top: individual bevelled blocks in broken courses
    nb = 12
    for c in range(ncr):
        z0 = zlow + c * ch
        for i in range(nb):
            th0 = (i + 0.5 * (c % 2)) * 2 * pi / nb; th1 = th0 + 2 * pi / nb
            if c >= lim((th0 + th1) / 2):
                continue
            r1 = rad(z0) + R.r(-0.015, 0.015); r0 = r1 - 0.34; a0 = th0 + 0.012; a1 = th1 - 0.012
            zt = z0 + ch - (R.r(0.0, 0.12) if (c + 1 >= lim((th0 + th1) / 2) and c < ncr - 1) else 0.0)
            crn = [(r0 * cos(a0), r0 * sin(a0), z0 + 0.006), (r1 * cos(a0), r1 * sin(a0), z0 + 0.006),
                   (r1 * cos(a1), r1 * sin(a1), z0 + 0.006), (r0 * cos(a1), r0 * sin(a1), z0 + 0.006),
                   (r0 * cos(a0), r0 * sin(a0), zt), (r1 * cos(a0), r1 * sin(a0), zt),
                   (r1 * cos(a1), r1 * sin(a1), zt), (r0 * cos(a1), r0 * sin(a1), zt)]
            A.add(hexa_bm(crn, 0.03), 'Ruine' if R.u() < 0.12 else 'Marmor', M)
    # ribs with bud capitals
    for k in range(8):
        th = radians(22.5 + 45 * k); t = top(th)
        zt = 3.5 if t >= 3.6 else t - R.r(0.15, 0.7)
        p = lambda z: V((1.075 * rad(z) * cos(th), 1.075 * rad(z) * sin(th), z))
        A.tube([p(0.7), p((0.7 + zt) / 2), p(zt)], 0.065, 'Marmor', segs=6, M=M)
        A.lathe([(0.09, 0), (0.1, 0.07), (0.072, 0.13)], 6, 'Marmor', M @ Matrix.Translation(p(0.66)), smooth=50)
        o = V((cos(th), sin(th), 0))   # root fin flaring into the plinth
        A.leaf([o * 1.06, o * 1.065 + V((0, 0, 0.3)), o * 1.07 + V((0, 0, 0.7)), o * 1.07 + V((0, 0, 1.1)), o * 1.07 + V((0, 0, 1.55))],
               (0.235, 0.17, 0.1, 0.055, 0.0), 0.11, o, 'Marmor', M, smooth=50)
        if zt == 3.5:
            A.lathe([(0, -0.03), (0.085, 0.0), (0.108, 0.07), (0.07, 0.16), (0, 0.22)], 6, 'Marmor', M @ Matrix.Translation(p(3.5)), smooth=50)
    # blind arcade of pointed arches between ribs
    w = radians(22.5) * 1.03
    for k in range(8):
        tha = radians(22.5 + 45 * k); thb = tha + radians(45)
        if top(tha) < 3.6 or top(thb) < 3.6 or top((tha + thb) / 2) < 4.25:
            continue
        for t0, sg in ((tha, 1), (thb, -1)):
            pts = []
            for j in range(6):
                ph = radians(60) * j / 5; z = 3.62 + 2 * w * sin(ph); rr = 1.06 * rad(z)
                th = t0 + sg * 2 * w * (1 - cos(ph)) / 1.03
                pts.append(V((rr * cos(th), rr * sin(th), z)))
            A.tube(pts, 0.05, 'Marmor', segs=5, M=M, smooth=80)
    for th, zb in windows:
        lancet(A, M @ m_face(th, rad(zb + 0.5) - 0.005, zb))
    return top


def gate_wing(A, M):
    """The hanging oak wing. Local: hinge edge at x = 0, width +X, inner face towards -Y."""
    R = A.rng; npl = 7; pw = 2.0 / npl
    ztop = lambda u: 2.72 + sqrt(max(0.0, 9.0 - (u - 3.0) ** 2))
    cuts = {5: 3.3, 6: 2.1}
    for i in range(npl):
        u0 = i * pw + 0.004; u1 = (i + 1) * pw - 0.004
        za = ztop(u0); zb = ztop(u1)
        if i in cuts:
            za = cuts[i] + R.r(-0.2, 0.2); zb = cuts[i] + R.r(-0.2, 0.2)
        dy = R.r(-0.006, 0.006); ya = -0.07 + dy; yb = 0.07 + dy
        A.add(hexa_bm([(u0, ya, 0), (u1, ya, 0), (u1, yb, 0), (u0, yb, 0), (u0, ya, za), (u1, ya, zb), (u1, yb, zb), (u0, yb, za)], 0.014), 'Eiche', M)
        if i in cuts:
            for k in range(5):
                uu = u0 + (u1 - u0) * (k + 0.5) / 5
                p = M @ V((uu, dy + R.r(-0.04, 0.04), min(za, zb) - 0.06))
                A.spike(p, M.to_3x3() @ V((R.r(-0.25, 0.25), R.r(-0.2, 0.2), 1)), R.r(0.2, 0.75), 0.035, 'Eiche')
    for z, ua, ub in ((0.35, 0.03, 1.97), (1.75, 0.03, 1.97), (2.6, 0.03, 1.68), (3.9, 0.42, 1.42)):
        A.box((ub - ua, 0.05, 0.16), M @ TR((ua + ub) / 2, -0.097, z), 'Eiche', bev=0.012)
        for k in range(int((ub - ua) / 0.28)):   # iron studs
            A.lathe([(0.024, 0), (0.017, 0.014), (0, 0.02)], 5, 'Eisen', M @ TR(ua + 0.15 + k * 0.28, -0.122, z, rx=90), smooth=0)
    A.splinters(M @ V((1.72, -0.097, 2.6)), M.to_3x3() @ V((1, 0, 0.1)), 0.04, 'Eiche', n=3, r=0.025)
    leaf_hinge(A, M @ TR(0, -0.072, 1.05))
    leaf_hinge(A, M @ TR(0, -0.072, 2.2))
    # bronze ring pull
    A.lathe([(0.06, 0), (0.05, 0.02), (0.025, 0.035), (0, 0.04)], 8, 'Bronze', M @ TR(1.57, -0.072, 1.38, rx=90))
    A.ring(M @ V((1.57, -0.1, 1.27)), M.to_3x3() @ V((0, 1, 0.25)), 0.1, 0.014, 'Bronze', n=12, segs=5)


def build_torbruch(coll):
    A = Asm('Torbruch', 11, (-4.5, 4.5, -2.0, 2.0, 0.0, 6.5)); R = A.rng
    # --- towers: left stands to 6.5 m, right is cut down to a burnt stump
    tower(A, -3.3, 0.6, 4.3, 5, 0.44, radians(128), [(radians(-45), 1.5), (radians(-135), 1.5), (radians(-90), 1.25)])
    tower(A, 3.3, 0.6, 2.7, 4, 0.42, radians(38), [(radians(-90), 1.2), (radians(-45), 1.2)])
    # --- piers, bases, imposts, colonnettes
    for sg in (-1, 1):
        A.box((0.52, 1.3, 2.74), TR(sg * 2.26, 0.15, 1.37), 'Marmor', bev=0.04)
        A.box((0.64, 1.42, 0.22), TR(sg * 2.26, 0.15, 0.11), 'Marmor', bev=0.05)
        A.box((0.62, 1.4, 0.2), TR(sg * 2.26, 0.15, 2.8), 'Marmor', bev=0.045)
        A.tube([V((sg * 2.03, -0.52, 0.2)), V((sg * 2.03, -0.52, 2.7))], 0.075, 'Marmor', segs=8)
        for zb in (0.34, 2.52):
            A.lathe([(0.07, zb), (0.095, zb), (0.095, zb + 0.06), (0.07, zb + 0.06)], 8, 'Silber', TR(sg * 2.03, -0.52, 0), loop=True)
    swan_neck(A, TR(-2.3, -0.5, 2.0))
    swan_neck(A, TR(2.3, -0.5, 2.0), broken=True)
    # --- the broken pointed arch (voussoirs with silver bead and roll moulding)
    y0, y1 = -0.45, 0.75; Ri, Re = 3.0, 3.5; da = radians(70.53) / 9

    def vouss(cx, a0, a1, mat, dz=0.0, dx=0.0, sag=0.0):
        P = lambda a, r, y: (cx + dx + r * cos(a), y, ZS + dz + r * sin(a) - sag * abs(cos(a)))
        crn = [P(a0, Ri, y0), P(a0, Re, y0), P(a0, Re, y1), P(a0, Ri, y1), P(a1, Ri, y0), P(a1, Re, y0), P(a1, Re, y1), P(a1, Ri, y1)]
        A.add(hexa_bm(crn, 0.03), mat)
    nL = 7
    for k in range(nL):
        a0 = pi - k * da - 0.004; a1 = pi - (k + 1) * da + 0.004
        vouss(1.0, a0, a1, 'Marmor', dz=(0.0, -0.03, -0.13)[max(0, k - 4)], dx=(0.0, 0.01, 0.05)[max(0, k - 4)])
    for k in range(3):
        a0 = k * da + 0.004; a1 = (k + 1) * da - 0.004
        vouss(-1.0, a0, a1, 'Marmor', dz=(-0.05 if k == 2 else 0.0), dx=(0.04 if k == 2 else 0.0))
    arcL = lambda r, y, a: V((1.0 + r * cos(a), y, ZS + r * sin(a)))
    arcR = lambda r, y, a: V((-1.0 + r * cos(a), y, ZS + r * sin(a)))
    A.tube([arcL(Ri + 0.035, y0 - 0.02, pi - da * 5 * j / 10) for j in range(11)], 0.06, 'Marmor', segs=6)
    A.tube([arcL(Ri + 0.3, y0 - 0.012, pi - da * 5 * j / 10) for j in range(11)], 0.022, 'Silber', segs=4, smooth=95)
    A.tube([arcR(Ri + 0.035, y0 - 0.02, da * 2 * j / 5) for j in range(6)], 0.06, 'Marmor', segs=6)
    A.tube([arcR(Ri + 0.3, y0 - 0.012, da * 2 * j / 5) for j in range(6)], 0.022, 'Silber', segs=4, smooth=95)
    # spandrel blocks stepping up between left tower and arch
    for c in range(3, 7):
        z0 = ZS + 0.44 * c; xr = 1 - sqrt(max(0.0, Re * Re - (z0 - ZS) ** 2)) - 0.02
        xl = -2.5 if c < 6 else -2.2
        if c == 6:
            xr = min(xr, -1.5)
        nbk = 2 if xr - xl > 0.7 else 1
        for j in range(nbk):
            xa = xl + (xr - xl) * j / nbk; xb = xl + (xr - xl) * (j + 1) / nbk
            for yc in (-0.15, 0.45):
                A.box((xb - xa - 0.015, 0.575 + R.r(-0.03, 0.02), 0.425), TR((xa + xb) / 2, yc + R.r(-0.02, 0.02), z0 + 0.22, rz=R.r(-2, 2)), 'Marmor', bev=0.03)
    # --- gate wings: left one hanging crooked, right one smashed on the slope
    MW = TR(-2.0, 0.15, 0.34) @ TR(rz=-38) @ TR(ry=9) @ TR(rx=8)
    gate_wing(A, MW)
    for z in (0.9, 2.3):   # torn pintles left on the pier
        A.tube([V((-2.0, 0.05, z)), V((-2.0, -0.1, z)), V((-2.0, -0.13, z + 0.12))], 0.03, 'Eisen', segs=5)
    # --- rubble slope
    b = bmesh.new(); nth, nr = 30, 8
    rings = [[b.verts.new((MCX, MCY, hm(MCX, MCY)))]]
    for k in range(1, nr + 1):
        ring = []
        for i in range(nth):
            th = 2 * pi * i / nth; t = (k / nr) ** 0.85
            if k < nr:
                th += R.r(-0.05, 0.05); t += R.r(-0.03, 0.03)
            rr = t * mound_edge(th); x = MCX + rr * cos(th); y = MCY + rr * sin(th)
            ring.append(b.verts.new((x, y, hm(x, y) + (R.r(-0.04, 0.05) if k < nr - 1 else 0.0))))
        rings.append(ring)
    rings.append([b.verts.new((MCX, MCY, 0.0))])
    _skin(b, rings)
    A.add(b, 'Ruine', smooth=50)

    def free_spot(x, y):
        return ((x + 3.3) ** 2 + (y - 0.6) ** 2 > 1.5 and (x - 3.3) ** 2 + (y - 0.6) ** 2 > 1.5
                and not (2.0 < abs(x) < 2.56 and -0.55 < y < 0.85))
    n = 0
    while n < 185:   # rubble on the slope
        x = R.r(-1.8, 4.2); y = R.r(-1.9, 1.8); s = R.r(0.14, 0.46)
        if not free_spot(x, y) or R.u() > 0.25 + hm(x, y):
            continue
        A.rock((x, y, hm(x, y) + 0.22 * s), (s * R.r(0.8, 1.4), s * R.r(0.8, 1.3), s * R.r(0.5, 0.9)), 'Marmor' if R.u() < 0.42 else 'Ruine')
        n += 1
    n = 0
    while n < 60:    # scattered debris on the arena floor
        x = R.r(-4.3, 4.3); y = R.r(-1.88, -0.55); s = R.r(0.1, 0.3)
        if not free_spot(x, y):
            continue
        A.rock((x, y, 0.3 * s), (s * R.r(0.8, 1.4), s * R.r(0.8, 1.3), s * R.r(0.6, 0.9)), 'Marmor' if R.u() < 0.5 else 'Ruine', n=8)
        n += 1
    n = 0
    while n < 18:    # fallen ashlar blocks
        x = R.r(-1.6, 4.1); y = R.r(-1.75, 1.0)
        if not free_spot(x, y):
            continue
        s = (R.r(0.4, 0.62), R.r(0.3, 0.42), R.r(0.3, 0.44))
        A.box(s, TR(x, y, hm(x, y) + 0.13, R.r(-30, 30), R.r(-30, 30), R.r(0, 180)), 'Marmor' if R.u() < 0.75 else 'Ruine', bev=0.03, jit=0.02)
        n += 1
    for (x, y, rz, ry) in ((-0.9, -1.55, 20, 12), (0.35, -1.7, 75, -20), (2.9, -1.5, -30, 10), (1.6, 0.9, 50, 25)):   # fallen voussoirs
        a0 = pi * 0.5 - da / 2; a1 = pi * 0.5 + da / 2
        P = lambda a, r, yy: (r * cos(a), yy, r * sin(a) - 3.25)
        crn = [P(a0, Ri, -0.3), P(a0, Re, -0.3), P(a0, Re, 0.3), P(a0, Ri, 0.3), P(a1, Ri, -0.3), P(a1, Re, -0.3), P(a1, Re, 0.3), P(a1, Ri, 0.3)]
        A.add(hexa_bm(crn, 0.03), 'Marmor', TR(x, y, hm(x, y) + 0.2, 70 + ry, ry, rz))
    for (x, y, rz, L) in ((-1.5, -1.3, 15, 1.1), (3.6, -1.0, 100, 0.8), (2.2, -1.75, -10, 1.3)):   # snapped ribs
        d = V((cos(radians(rz)), sin(radians(rz)), 0)) * L / 2; c = V((x, y, hm(x, y) + 0.06))
        A.tube([c - d, c + d + V((0, 0, 0.1))], 0.065, 'Marmor', segs=6)
    # --- the smashed right wing on the slope
    MA = on_slope(1.45, -0.95, radians(-72), 0.12)
    pw = 2.0 / 7
    for i in range(4):
        xa = -1.3 + R.r(-0.3, 0.2); xb = 0.85 + R.r(-0.4, 0.2); yc = (i - 1.5) * pw
        A.box((xb - xa, pw - 0.01, 0.14), MA @ TR((xa + xb) / 2, yc, 0, rz=R.r(-1.5, 1.5)), 'Eiche', bev=0.014)
        for e, sgn in ((xa, -1), (xb, 1)):
            A.splinters(MA @ V((e, yc, 0)), MA.to_3x3() @ V((sgn, 0, 0.1)), 0.07, 'Eiche', n=4, lmin=0.15, lmax=0.55)
    for xr in (-0.8, 0.35):
        A.box((0.16, 4 * pw - 0.06, 0.05), MA @ TR(xr, 0, 0.095), 'Eiche', bev=0.012)
    MH = Matrix(((0, 0, -1, 0), (1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
    leaf_hinge(A, MA @ TR(-0.25, -0.57, 0.072) @ MH, 1.1)
    for (x, y, yaw, L, mat) in ((0.2, -1.45, 25, 1.9, 'Eiche'), (2.85, -1.0, 100, 1.3, 'Eiche'), (0.6, -0.55, -20, 1.2, 'Eiche'),
                                (3.1, -1.5, 10, 0.9, 'Eiche'), (-0.9, -0.75, 70, 0.9, 'Eiche')):
        Mp = on_slope(x, y, radians(yaw), 0.1) @ TR(rx=R.r(-12, 12), ry=R.r(-10, 10))
        A.box((L, pw - 0.01, 0.14), Mp, mat, bev=0.014)
        for sgn in (-1, 1):
            A.splinters(Mp @ V((sgn * L / 2, 0, 0)), Mp.to_3x3() @ V((sgn, 0, 0)), 0.06, mat, n=3, lmin=0.12, lmax=0.45)
    # --- what the defenders jammed into the gap
    b1 = (V((-0.15, -1.72, 0.12)), V((1.82, -0.42, 3.02)))
    b2 = (V((2.75, -1.75, 0.3)), V((0.25, -0.5, 2.75)))
    A.beam(b1[0], b1[1], 0.2, 0.2, 'Eiche', bev=0.02, roll=0.3)
    A.beam(b2[0], b2[1], 0.18, 0.18, 'Eiche', bev=0.02, roll=0.7)
    A.splinters(b2[1], b2[1] - b2[0], 0.05, 'Eiche', n=4)
    A.beam(V((-0.78, -1.02, 2.4)), V((2.25, -0.6, 1.78)), 0.3, 0.07, 'Schiffsholz', bev=0.014, roll=1.45)
    A.beam(V((-0.55, -1.0, 1.32)), V((2.3, -0.62, 1.1)), 0.28, 0.07, 'Schiffsholz', bev=0.014, roll=1.6)
    A.beam(V((0.05, -0.85, 0.75)), V((2.1, -0.66, 2.5)), 0.26, 0.06, 'Schiffsholz', bev=0.014, roll=1.5)
    for (bb, t) in ((b1, 0.52), (b2, 0.5)):
        c = bb[0].lerp(bb[1], t)
        A.wrap(c, bb[1] - bb[0], 0.155, 'Seil', turns=4, tr=0.016)
    for (p, rz) in ((b1[0] + V((0.2, 0.25, -0.02)), 35), (b2[0] + V((-0.3, 0.2, -0.1)), 150), (V((-0.6, -1.25, 0.1)), 80)):   # wedges
        A.add(prism_bm([(-0.25, 0), (0.25, 0), (0.25, 0.04), (-0.25, 0.2)], -0.09, 0.09, 0.012), 'Eiche', TR(p.x, p.y, p.z + 0.05, 0, R.r(-10, 10), rz))
    A.add(shield_bm(1.05, 0.58), None, TR(0.72, -1.12, 1.9, rx=-14, ry=-9, rz=8), 45)
    A.add(shield_bm(0.95, 0.54), None, TR(1.72, -0.82, 1.35, rx=-8, ry=24, rz=-12), 45)
    A.add(shield_bm(1.0, 0.56), None, on_slope(-0.55, -1.6, radians(200), 0.1) @ TR(rx=-82), 45)
    spear(A, V((0.55, -0.35, 1.0)), V((0.2, 0.55, 3.85)))
    spear(A, V((1.25, -0.45, 1.0)), V((1.55, 0.35, 3.5)))
    spear(A, V((-0.2, -0.7, 0.4)), V((-0.75, -0.3, 3.2)))
    # --- torn banner on the left tower
    rodA = V((-3.98, -0.6, 4.22)); rodB = V((-2.66, -0.63, 3.98))
    A.tube([rodA, rodB], 0.028, 'Silber', segs=6)
    for p in (rodA, rodB):
        A.lathe([(0, -0.07), (0.045, -0.03), (0.03, 0.0), (0, 0.06)], 6, 'Silber', m_dir(p - V((0.05, 0, 0)), p + V((0.05, 0, 0)))[0] @ TR(ry=90) @ TR(0, 0, (0.04 if p is rodB else -0.04)))
    A.tube([rodA + V((0.12, 0, 0)), rodA + V((0.12, 0.28, 0.05))], 0.03, 'Silber', segs=5)
    A.add(cloth_bm(1.12, 2.25, 12, 14, R, wave=0.07, tear=0.62, drop=0.2), 'Fahne', TR(-3.32, -0.635, 4.19), 60)
    for k in range(3):   # silver wing emblem stitched to the cloth
        a = radians(55 + 28 * k)
        A.leaf([V((0, 0, 0)), V((0.1 * cos(a), -0.004, 0.1 * sin(a))), V((0.26 * cos(a), -0.008, 0.26 * sin(a))), V((0.34 * cos(a), -0.01, 0.34 * sin(a)))],
               (0.012, 0.04, 0.03, 0.0), 0.012, V((sin(a), 0, -cos(a))), 'Silber', TR(-3.42, -0.648, 3.55))
    A.tube(crom([V((-3.9, -0.62, 4.2)), V((-3.97, -0.66, 3.6)), V((-3.93, -0.7, 3.0)), V((-3.98, -0.68, 2.55))], 3), 0.014, 'Seil', segs=4, smooth=95)
    # --- fire: charred beams in the burnt tower, embers in the rubble
    for (p0, p1) in ((V((3.0, 0.4, 2.0)), V((3.95, 0.95, 3.75))), (V((3.7, 0.2, 2.0)), V((2.9, 1.05, 3.2))), (V((-3.5, 0.8, 3.6)), V((-3.0, 0.3, 5.1)))):
        A.beam(p0, p1, 0.17, 0.15, 'Ruine', bev=0.02, roll=0.4, jit=0.015)
        A.splinters(p1, p1 - p0, 0.05, 'Ruine', n=3, lmin=0.15, lmax=0.4)
        A.rock(p1 - (p1 - p0).normalized() * 0.08, (0.14, 0.14, 0.14), 'Glut', n=7)
    for k in range(9):
        a = k * 2.4; rr = 0.25 + 0.06 * k
        A.rock((3.3 + rr * cos(a), 0.6 + rr * sin(a), 2.06), (0.16, 0.14, 0.09), 'Glut' if k % 3 else 'Ruine', n=7)
    for (x, y) in ((0.35, -1.25), (1.2, -0.75), (2.5, -1.3), (1.9, -1.6), (0.9, -0.2), (2.9, -0.75), (-0.5, -0.9), (1.45, 0.5), (0.1, -0.45)):
        for k in range(3):
            xx = x + R.r(-0.18, 0.18); yy = y + R.r(-0.18, 0.18)
            A.rock((xx, yy, hm(xx, yy) + 0.04), (R.r(0.07, 0.15), R.r(0.07, 0.13), 0.07), 'Glut', n=7)
    return A.to_object(coll)


# ----------------------------------------------------------------------------- 2 Signalfeuer
def build_signalfeuer(coll):
    A = Asm('Signalfeuer', 23, (-0.7, 0.7, -0.7, 0.7, 0.0, 2.3)); R = A.rng
    A.lathe([(0, 0), (0.5, 0), (0.5, 0.065), (0.465, 0.1), (0, 0.1)], 8, 'Marmor', smooth=0, a0=radians(22.5))
    A.lathe([(0.40, 0.09), (0.41, 0.15), (0.365, 0.2), (0.27, 0.235), (0.215, 0.27), (0.2, 0.31), (0.19, 0.36)], 32, 'Marmor',
            rfun=lambda i, k, a, z: 1 + (0.06 * cos(8 * a) if k < 3 else 0.0), smooth=50)
    A.lathe([(0.19, 0.3), (0.226, 0.3), (0.238, 0.322), (0.226, 0.345), (0.19, 0.345)], 20, 'Silber', loop=True, smooth=50)
    # twisted fluted shaft
    prof = []
    nr = 9
    for k in range(nr):
        t = k / (nr - 1)
        prof.append((0.166 * (1 - t) + 0.122 * t + 0.008 * sin(pi * t), 0.35 + 0.63 * t))
    fl = (0.0, 0.7, 1.0, 0.7)
    A.lathe(prof, 48, 'Marmor', smooth=50,
            rfun=lambda i, k, a, z: 1 - 0.14 * fl[i % 4] * (0.0 if k in (0, nr - 1) else 1.0),
            twist=lambda z: 1.0 * (z - 0.35) / 0.63)
    A.lathe([(0.112, 0.925), (0.148, 0.925), (0.16, 0.95), (0.148, 0.975), (0.112, 0.975)], 20, 'Silber', loop=True, smooth=50)
    A.lathe([(0.12, 0.96), (0.125, 1.03), (0.16, 1.11), (0.215, 1.185), (0.235, 1.23)], 16, 'Marmor', smooth=50)
    # stone leaves opening around the bowl
    big = crom([V((0.10, 0, 0.97)), V((0.19, 0, 1.02)), V((0.33, 0, 1.17)), V((0.43, 0, 1.32)), V((0.49, 0, 1.45)), V((0.555, 0, 1.52)), V((0.625, 0, 1.495))], 2)
    bw = crom([0.05, 0.09, 0.15, 0.17, 0.14, 0.075, 0.0], 2); bw[-1] = 0.0
    small = crom([V((0.11, 0, 0.955)), V((0.2, 0, 0.975)), V((0.31, 0, 1.06)), V((0.38, 0, 1.16)), V((0.43, 0, 1.2)), V((0.47, 0, 1.165))], 2)
    sw = crom([0.04, 0.07, 0.09, 0.075, 0.04, 0.0], 2); sw[-1] = 0.0
    for k in range(6):
        Mz = TR(rz=60 * k)
        if k == 2:   # one leaf was struck off; its stump remains, the leaf lies at the foot
            A.leaf(big[:5], bw[:4] + [0.0], 0.05, V((0, 1, 0)), 'Marmor', Mz, cup=0.22, smooth=50)
            A.leaf([p - big[4] for p in big[4:]], [0.0] + bw[5:], 0.05, V((0, 1, 0)), 'Marmor',
                   TR(-0.3, 0.42, 0.14, rx=100, ry=-8, rz=200), cup=0.22, smooth=50)
        else:
            A.leaf(big, bw, 0.05, V((0, 1, 0)), 'Marmor', Mz, cup=0.22, smooth=50)
        if k != 5:   # the silver arm rises through the slot at -30 degrees
            A.leaf(small, sw, 0.04, V((0, 1, 0)), 'Marmor', TR(rz=60 * k + 30), cup=0.2, smooth=50)
    # silver bowl, rim at z = 1.55
    A.lathe([(0, 1.2), (0.16, 1.215), (0.3, 1.27), (0.4, 1.37), (0.452, 1.47), (0.476, 1.515), (0.476, 1.55), (0.446, 1.55),
             (0.43, 1.48), (0.375, 1.385), (0.28, 1.305), (0.15, 1.26), (0, 1.25)], 24, 'Silber', smooth=40)
    A.lathe([(0.445, 1.44), (0.468, 1.44), (0.474, 1.455), (0.468, 1.47), (0.445, 1.47)], 24, 'Silber', loop=True, smooth=50)
    # embers and stacked logs
    A.lathe([(0, 1.38), (0.41, 1.38), (0.415, 1.43), (0.33, 1.465), (0.18, 1.485), (0, 1.5)], 14, None, smooth=0,
            mats=['Ruine', 'Ruine', 'Ruine', 'Glut', 'Glut'],
            zfun=lambda i, k, a, z: (0.03 * sin(i * 2.3 + k * 1.7) if k > 1 else 0.0))
    for k in range(12):   # ash and dead coals around the glowing heart
        a = k * 0.55 + 0.2; rr = 0.3 + 0.07 * (k % 3) / 2
        A.rock((rr * cos(a), rr * sin(a), 1.47), (R.r(0.07, 0.12), R.r(0.06, 0.1), 0.06), 'Ruine', n=7)
    Ms = TR(rz=22)
    for lay in range(4):
        z = 1.535 + 0.108 * lay
        for sgn in (-1, 1):
            o = 0.13 * sgn + R.r(-0.02, 0.02); L = R.r(0.27, 0.31); r = R.r(0.05, 0.058)
            if lay % 2 == 0:
                p0, p1 = V((-L, o, z)), V((L, o + R.r(-0.03, 0.03), z))
            else:
                p0, p1 = V((o, -L, z)), V((o + R.r(-0.03, 0.03), L, z))
            pm = (p0 + p1) / 2 + V((R.r(-0.008, 0.008), R.r(-0.008, 0.008), 0))
            A.tube([p0, p0.lerp(pm, 0.7), p1.lerp(pm, 0.6), p1], [r * 0.94, r * 1.05, r, r * 0.9], 'Eiche', segs=7, M=Ms)
    A.tube([V((-0.2, -0.24, 1.5)), V((0.02, 0.0, 1.78)), V((0.14, 0.13, 1.93))], [0.05, 0.047, 0.042], 'Eiche', segs=7, M=Ms)
    for k in range(7):
        a = k * 0.9 + 0.3
        A.rock((0.2 * cos(a) * (0.5 + 0.1 * k), 0.2 * sin(a) * (0.5 + 0.1 * k), 1.5 + 0.03 * (k % 3)), (0.09, 0.08, 0.07), 'Glut', n=7)
    # swan-neck arm in silver, whiplash curve from the collar up over the leaves
    cyl = [(0.13, -30, 0.95), (0.31, -30, 0.985), (0.53, -29, 1.13), (0.625, -29, 1.38), (0.615, -31, 1.64), (0.555, -36, 1.9),
           (0.5, -46, 2.1), (0.49, -58, 2.225), (0.515, -70, 2.272), (0.56, -80, 2.262), (0.595, -86, 2.21), (0.612, -89, 2.14), (0.615, -90, 2.07)]
    P = [V((r * cos(radians(a)), r * sin(radians(a)), z)) for r, a, z in cyl]
    Rr = [0.042, 0.04, 0.037, 0.034, 0.031, 0.028, 0.026, 0.024, 0.024, 0.03, 0.033, 0.022, 0.004]
    A.tube(crom(P, 3), crom(Rr, 3), 'Silber', segs=8, smooth=60)
    for sg in (1, -1):   # wing leaves where the arm leaves the collar
        Mw = TR(rz=-30)
        A.leaf([V((0.15, 0.02 * sg, 0.95)), V((0.2, 0.1 * sg, 1.0)), V((0.25, 0.2 * sg, 1.1)), V((0.27, 0.27 * sg, 1.24))],
               (0.02, 0.05, 0.04, 0.0), 0.02, V((0.3, -sg, 0.4)), 'Silber', Mw, cup=0.15)
    # bronze alarm bell with clapper and pull rope
    bx, by = 0.0, -0.6
    A.ring((bx, by, 2.055), (1, 0, 0), 0.022, 0.006, 'Silber', n=8)
    A.lathe([(0, 0), (0.02, -0.002), (0.034, -0.02), (0.044, -0.085), (0.056, -0.145), (0.078, -0.19), (0.086, -0.205), (0.076, -0.205),
             (0.05, -0.15), (0.036, -0.07), (0, -0.045)], 12, 'Bronze', TR(bx, by, 2.035), smooth=40)
    A.lathe([(0.03, -0.06), (0.047, -0.06), (0.047, -0.075), (0.03, -0.075)], 12, 'Bronze', TR(bx, by, 2.035), loop=True)
    A.tube([V((bx, by, 1.99)), V((bx + 0.01, by, 1.84))], 0.006, 'Eisen', segs=4)
    A.lathe([(0, -0.03), (0.022, -0.012), (0.022, 0.012), (0, 0.03)], 6, 'Eisen', TR(bx + 0.01, by, 1.82), smooth=50)
    rope = crom([V((bx + 0.01, by, 1.8)), V((bx + 0.0, by - 0.01, 1.55)), V((bx - 0.02, by - 0.03, 1.3)), V((bx - 0.01, by - 0.035, 1.08))], 3)
    A.tube(rope, 0.009, 'Seil', segs=4, smooth=95)
    A.lathe([(0, -0.035), (0.022, -0.015), (0.022, 0.015), (0, 0.03)], 6, 'Seil', TR(bx - 0.01, by - 0.035, 1.06), smooth=50)
    # war damage at the foot: chips, soot-black fragments
    for k in range(9):
        a = 0.6 + k * 0.72; rr = 0.5 + 0.02 * (k % 4)
        A.rock((rr * cos(a), rr * sin(a), 0.03 + 0.08 * (k % 2) * 0), (R.r(0.08, 0.16), R.r(0.06, 0.12), R.r(0.05, 0.09)), 'Ruine' if k % 3 == 0 else 'Marmor', n=7)
    return A.to_object(coll)


# ----------------------------------------------------------------------------- 3 Barrikade
def build_barrikade(coll):
    A = Asm('Barrikade', 37, (-2.0, 2.0, -0.25, 0.25, 0.0, 3.3)); R = A.rng
    # sill and iron-bound posts (clean box so it can sink into its slot)
    A.box((3.5, 0.4, 0.2), TR(0, 0, 0.1), 'Eiche', bev=0.02)
    for x in (-1.3, 0.0, 1.3):
        A.box((0.12, 0.44, 0.215), TR(x, 0, 0.1075), 'Eisen', bev=0.01)
    for sg in (-1, 1):
        A.box((0.24, 0.44, 3.0), TR(sg * 1.86, 0, 1.5), 'Eiche', bev=0.025)
        for z in (0.12, 1.5, 2.72):
            A.box((0.275, 0.475, 0.1 if z > 0.2 else 0.24), TR(sg * 1.86, 0, z), 'Eisen', bev=0.01)
        A.lathe([(0.19, 0), (0.19, 0.03), (0.06, 0.1), (0.0, 0.24)], 4, 'Eisen', TR(sg * 1.86, 0, 3.0), smooth=0, a0=radians(45),
                rfun=lambda i, k, a, z: 1.0)
    # left: an elven house door with pointed head and leaf hinges
    for i in range(5):
        x0 = -1.70 + 0.3 * i + 0.004; x1 = x0 + 0.292; xc = -0.95
        zt = lambda x: 1.7 + sqrt(max(0.0, 2.25 - (abs(x - xc) + 0.75) ** 2))
        dy = R.r(-0.005, 0.005)
        A.add(hexa_bm([(x0, 0.02 + dy, 0.2), (x1, 0.02 + dy, 0.2), (x1, 0.1 + dy, 0.2), (x0, 0.1 + dy, 0.2),
                       (x0, 0.02 + dy, zt(x0)), (x1, 0.02 + dy, zt(x1)), (x1, 0.1 + dy, zt(x1)), (x0, 0.1 + dy, zt(x0))], 0.012), 'Eiche')
    leaf_hinge(A, TR(-1.70, 0.02, 1.05), 1.1)
    leaf_hinge(A, TR(-1.70, 0.02, 1.9), 0.95)
    # right: door planks laid flat, ship planks stood on top
    for i in range(4):
        xa = -0.16 + R.r(-0.05, 0.08); z = 0.2 + 0.27 * i
        A.box((1.72 - xa, 0.08, 0.262), TR((1.72 + xa) / 2, 0.06 + R.r(-0.005, 0.005), z + 0.135), 'Eiche', bev=0.012)
    tops = (2.52, 2.9, 2.66, 2.96, 2.58, 2.36)
    for i in range(6):
        x0 = -0.16 + 0.313 * i + 0.004; x1 = x0 + 0.305; sk = R.r(-0.03, 0.03); dy = R.r(-0.006, 0.006); t = tops[i]
        A.add(hexa_bm([(x0, 0.02 + dy, 1.285), (x1, 0.02 + dy, 1.285), (x1, 0.09 + dy, 1.285), (x0, 0.09 + dy, 1.285),
                       (x0 + sk, 0.02 + dy, t + R.r(-0.08, 0.08)), (x1 + sk, 0.02 + dy, t + R.r(-0.08, 0.08)),
                       (x1 + sk, 0.09 + dy, t), (x0 + sk, 0.09 + dy, t)], 0.012), 'Schiffsholz')
    A.splinters(V((1.25, 0.055, 2.5)), V((0, 0, 1)), 0.1, 'Schiffsholz', n=4, lmin=0.12, lmax=0.3, r=0.02)
    # back rails
    for z in (0.62, 1.62, 2.3):
        A.box((3.5, 0.07, 0.13), TR(0, 0.137, z), 'Eiche', bev=0.012)
    for x in (-1.0, 0.75):
        A.box((0.1, 0.03, 2.3), TR(x, 0.19, 1.35), 'Eisen', bev=0.006)
    # front: crossed ship strakes with bronze ship nails
    d1 = (V((-1.72, -0.012, 0.47)), V((1.72, -0.012, 2.36))); d2 = (V((-1.72, -0.05, 2.28)), V((1.72, -0.05, 0.62)))
    for (p0, p1), w in ((d1, 0.24), (d2, 0.21)):
        A.beam(p0, p1, w, 0.045, 'Schiffsholz', bev=0.01, roll=pi / 2)
        for k in range(7):
            p = p0.lerp(p1, 0.06 + 0.147 * k)
            A.lathe([(0.026, 0), (0.019, 0.012), (0, 0.018)], 5, 'Bronze', TR(p.x, p.y - 0.022, p.z + (0.05 if k % 2 else -0.05), rx=90), smooth=0)
    # iron bars, riveted and still glowing where they were welded minutes ago
    for z in (0.66, 2.02):
        A.box((3.6, 0.026, 0.09), TR(0, -0.087, z, ry=R.r(-0.8, 0.8)), 'Eisen', bev=0.006)
        for k in range(9):
            A.lathe([(0.022, 0), (0.016, 0.012), (0, 0.017)], 5, 'Eisen', TR(-1.6 + 0.4 * k, -0.1, z, rx=90), smooth=0)
        for sg in (-1, 1):
            A.rock((sg * 1.73, -0.1, z), (0.1, 0.045, 0.12), 'Glut', n=7)
    A.rock((0.42, -0.08, 0.66), (0.09, 0.04, 0.1), 'Glut', n=7)
    A.rock((-0.62, -0.08, 2.02), (0.08, 0.04, 0.1), 'Glut', n=7)
    # the anvil on its ledge: the boss of the whole barricade
    A.box((0.92, 0.2, 0.05), TR(0.06, -0.15, 1.095), 'Schiffsholz', bev=0.01)
    for x in (-0.28, 0.4):
        A.add(prism_bm([(-0.02, 0), (0.02, 0), (0.02, -0.3), (-0.02, -0.3)], -0.24, -0.06, 0.004), 'Eisen', TR(x, 0, 1.07))
        A.beam(V((x, -0.23, 1.06)), V((x, -0.07, 0.8)), 0.03, 0.03, 'Eisen', bev=0.005)
    anvil(A, TR(0, -0.15, 1.12))
    A.wrap((-0.01, -0.15, 1.265), (1, 0, 0), 0.08, 'Seil', turns=3, tr=0.009, n=8)
    A.tube(crom([V((-0.02, -0.15, 1.36)), V((-0.02, -0.12, 1.6)), V((0.0, -0.1, 1.9)), V((0.0, -0.1, 2.0))], 2), 0.011, 'Seil', segs=4, smooth=95)
    # carved marble slab used as ballast
    A.add(hexa_bm([(-0.45, -0.11, 0.21), (0.45, -0.11, 0.21), (0.45, -0.02, 0.21), (-0.45, -0.02, 0.21),
                   (-0.45, -0.11, 0.52), (0.28, -0.11, 0.52), (0.28, -0.02, 0.52), (-0.45, -0.02, 0.52)], 0.015), 'Marmor')
    A.leaf([V((-0.36, -0.112, 0.36)), V((-0.2, -0.112, 0.42)), V((0.0, -0.112, 0.4)), V((0.18, -0.112, 0.33))], (0.02, 0.06, 0.05, 0.0), 0.03, V((0, 0, 1)), 'Marmor')
    A.tube([V((-0.4, -0.115, 0.26)), V((0.0, -0.115, 0.275)), V((0.34, -0.115, 0.26))], 0.012, 'Silber', segs=4, smooth=95)
    # two elven shields
    A.add(shield_bm(0.98, 0.56), None, TR(-0.98, -0.128, 2.05, ry=13), 45)
    A.add(shield_bm(0.92, 0.53), None, TR(1.02, -0.128, 1.52, ry=-22), 45)
    # spear shafts lashed on as a crest
    for (x, tip, lean) in ((-1.52, 3.18, 1.5), (-0.43, 3.3, -1.0), (0.5, 3.1, 2.0), (1.5, 3.24, -1.5)):
        p0 = V((x, -0.118, 0.26)); p1 = V((x + (tip - 0.26) * math.tan(radians(lean)), -0.118, tip))
        spear(A, p0, p1)
        for z in (0.66, 2.02):
            c = p0.lerp(p1, (z - 0.26) / (tip - 0.26))
            A.wrap(c, p1 - p0, 0.027, 'Seil', turns=2, tr=0.009, n=7, segs=3)
    A.beam(V((-1.6, -0.13, 2.85)), V((-0.2, -0.13, 2.6)), 0.04, 0.04, 'Schiffsholz', bev=0.008)   # broken shaft tied across
    A.splinters(V((-0.2, -0.13, 2.6)), V((1, 0, -0.18)), 0.01, 'Schiffsholz', n=2, lmin=0.08, lmax=0.2, r=0.015)
    return A.to_object(coll)


# ----------------------------------------------------------------------------- 4 Schmiedekarren
def wheel(A, M, broken=None):
    A.lathe([(0.345, -0.028), (0.41, -0.028), (0.41, -0.034), (0.43, -0.034), (0.43, 0.034), (0.41, 0.034), (0.41, 0.028), (0.345, 0.028)],
            24, None, M, loop=True, smooth=50, mats=['Eiche', 'Eisen', 'Eisen', 'Eisen', 'Eisen', 'Eisen', 'Eiche', 'Eiche'])
    A.lathe([(0, -0.085), (0.05, -0.085), (0.078, -0.05), (0.078, 0.05), (0.056, 0.078), (0.036, 0.1), (0, 0.105)], 12, None, M, smooth=40,
            mats=['Eiche', 'Eiche', 'Eiche', 'Eiche', 'Bronze', 'Bronze'])
    for k in range(8):
        a = 2 * pi * k / 8 + 0.2
        d = V((cos(a), sin(a), 0))
        if k == broken:
            A.tube([d * 0.07, d * 0.2], [0.027, 0.024], 'Eiche', segs=5, M=M)
            A.splinters(M @ (d * 0.2), M.to_3x3() @ d, 0.01, 'Eiche', n=2, lmin=0.05, lmax=0.1, r=0.012)
        else:   # gently curved, leaf-like spokes
            t = V((-d.y, d.x, 0))
            A.tube([d * 0.07, d * 0.2 + t * 0.018, d * 0.35], [0.028, 0.03, 0.022], 'Eiche', segs=5, M=M)


def build_schmiedekarren(coll):
    A = Asm('Schmiedekarren', 53, (-1.1, 1.1, -0.55, 0.55, 0.0, 3.0)); R = A.rng
    wx, wz = -0.30, 0.43
    wheel(A, TR(wx, -0.44, wz, rx=90), broken=5)
    wheel(A, TR(wx, 0.44, wz, rx=-90) @ TR(rz=17))
    A.tube([V((wx, -0.47, wz)), V((wx, 0.47, wz))], 0.028, 'Eisen', segs=6)
    for sg in (-1, 1):
        y = 0.30 * sg
        A.box((1.44, 0.07, 0.09), TR(-0.36, y, 0.56), 'Eiche', bev=0.012)
        A.box((0.16, 0.075, 0.1), TR(wx, y, 0.468), 'Eiche', bev=0.012)
        # handles sweeping up to a turned grip
        hp = crom([V((0.3, y, 0.56)), V((0.6, y, 0.565)), V((0.88, y + 0.012 * sg, 0.62)), V((1.05, y + 0.02 * sg, 0.67))], 3)
        A.tube(hp, [0.034 - 0.008 * i / (len(hp) - 1) for i in range(len(hp))], 'Eiche', segs=7)
        A.lathe([(0, -0.035), (0.03, -0.022), (0.036, 0.0), (0.028, 0.022), (0, 0.032)], 7, 'Silber', m_dir(hp[-2], hp[-1])[0] @ TR(0.045, 0, 0, ry=90), smooth=50)
        A.beam(V((0.27, y, 0.53)), V((0.35, y + 0.03 * sg, 0.03)), 0.06, 0.06, 'Eiche', bev=0.01)
        A.box((0.1, 0.09, 0.03), TR(0.352, y + 0.03 * sg, 0.015), 'Eisen', bev=0.006)
        # side boards rising to the rear in a wave, with silver curl finials on the corner posts
        poly = [(-1.09, 0.64), (0.36, 0.64), (0.36, 0.76), (0.05, 0.8), (-0.4, 0.8), (-0.75, 0.85), (-0.97, 0.95), (-1.09, 1.08)]
        A.add(prism_bm(poly, 0.35 * sg, 0.38 * sg, 0.008), 'Schiffsholz')
        A.box((0.05, 0.05, 0.6), TR(-1.065, 0.365 * sg, 0.8), 'Eiche', bev=0.01)
        cp = crom([V((-1.065, 0.365 * sg, 1.08)), V((-1.075, 0.365 * sg, 1.17)), V((-1.03, 0.365 * sg, 1.25)), V((-0.96, 0.365 * sg, 1.235)),
                   V((-0.95, 0.365 * sg, 1.175)), V((-0.99, 0.365 * sg, 1.165))], 2)
        A.tube(cp, [0.022 - 0.014 * i / (len(cp) - 1) for i in range(len(cp))], 'Silber', segs=5, smooth=80)
        for xs in (-0.75, 0.1):   # iron straps on the boards
            A.box((0.04, 0.012, 0.15), TR(xs, 0.386 * sg, 0.715), 'Eisen', bev=0.004)
    A.beam(V((0.33, -0.3, 0.2)), V((0.33, 0.3, 0.2)), 0.045, 0.045, 'Eiche', bev=0.008)
    for x in (-1.0, 0.3):
        A.box((0.06, 0.62, 0.07), TR(x, 0, 0.55), 'Eiche', bev=0.01)
    for i in range(5):
        L = 1.44 + R.r(-0.03, 0.0)
        A.box((L, 0.136, 0.035), TR(-1.08 + L / 2, -0.28 + 0.14 * i, 0.6225), 'Schiffsholz', bev=0.008)
    A.box((0.03, 0.7, 0.36), TR(-1.075, 0, 0.82), 'Schiffsholz', bev=0.008)
    A.box((0.03, 0.7, 0.11), TR(0.345, 0, 0.695), 'Schiffsholz', bev=0.008)
    # coal basin
    bx = -0.80
    A.lathe([(0, 0.7), (0.1, 0.7), (0.185, 0.775), (0.215, 0.89), (0.228, 0.94), (0.208, 0.94), (0.195, 0.89), (0.168, 0.8), (0, 0.765)],
            14, 'Eisen', TR(bx, 0, 0), smooth=40)
    for k in range(3):
        a = radians(90 + 120 * k)
        A.tube([V((bx + 0.16 * cos(a), 0.16 * sin(a), 0.64)), V((bx + 0.13 * cos(a), 0.13 * sin(a), 0.76))], 0.014, 'Eisen', segs=4)
    for sg in (-1, 1):
        A.ring((bx, 0.235 * sg, 0.9), (1, 0, 0), 0.03, 0.007, 'Eisen', n=8)
    A.lathe([(0, 0.84), (0.19, 0.84), (0.195, 0.885), (0.13, 0.905), (0, 0.915)], 10, 'Glut', TR(bx, 0, 0), smooth=0,
            zfun=lambda i, k, a, z: (0.012 * sin(i * 2.1 + k) if k > 1 else 0.0))
    for k in range(8):
        a = k * 0.83
        A.rock((bx + 0.11 * cos(a) * (0.4 + 0.1 * (k % 4)), 0.11 * sin(a), 0.915 + 0.015 * (k % 2)), (0.075, 0.065, 0.055), 'Glut' if k % 2 else 'Ruine', n=7)
    A.tube([V((bx + 0.05, 0.1, 0.9)), V((bx + 0.28, 0.27, 1.12))], 0.008, 'Eisen', segs=4)   # poker in the coals
    # anvil on an oak block
    A.lathe([(0, 0.64), (0.175, 0.64), (0.168, 0.76), (0.172, 0.88), (0, 0.88)], 10, 'Eiche', TR(-0.22, 0.02, 0), smooth=50,
            rfun=lambda i, k, a, z: 1 + 0.05 * sin(i * 1.9))
    A.lathe([(0.168, 0.7), (0.182, 0.7), (0.182, 0.74), (0.168, 0.74)], 10, 'Eisen', TR(-0.22, 0.02, 0), loop=True)
    anvil(A, TR(-0.22, 0.02, 0.88, rz=8))
    hammer(A, V((-0.36, -0.36, 1.18)), V((-0.3, 0.02, 1.18)))
    hammer(A, V((0.02, -0.14, 1.2)), V((-0.02, -0.26, 0.685)), 1.35)
    # tongs hung on a peg outside the front board
    Mt = Matrix(((0, 1, 0, 0.21), (0, 0, 1, -0.4), (1, 0, 0, 0.33), (0, 0, 0, 1)))
    tongs(A, Mt)
    A.tube([V((0.21, -0.37, 0.735)), V((0.21, -0.425, 0.745))], 0.009, 'Eisen', segs=4)
    # bundle of spear heads tied with rope
    for k, (dy, dz) in enumerate(((0, 0), (0.07, 0), (0.14, 0), (0.21, 0), (0.035, 0.045), (0.105, 0.045), (0.175, 0.045), (0.105, 0.09))):
        x0 = 0.0 + R.r(-0.03, 0.03)
        spearhead(A, V((x0, 0.02 + dy, 0.665 + dz)), V((x0 + 0.3, 0.02 + dy + R.r(-0.01, 0.01), 0.665 + dz)))
    for x in (-0.07, 0.05):
        A.wrap((x, 0.125, 0.695), (1, 0, 0), 0.115 if x < 0 else 0.13, 'Seil', turns=2, tr=0.009)
    # blue rag over the front board, arrow in the far board (war has passed over this cart)
    A.add(cloth_bm(0.34, 0.4, 7, 6, R, wave=0.035, tear=0.6, thick=0.01), 'Fahne', TR(-0.84, -0.395, 0.9, ry=14), 60)
    A.box((0.36, 0.06, 0.02), TR(-0.84, -0.375, 0.905, ry=14), 'Fahne', bev=0.006)
    a0, a1 = V((0.12, 0.37, 0.76)), V((0.3, 0.5, 1.16))
    A.tube([a0, a1], 0.007, 'Ruine', segs=4)
    for sg in (-1, 1):
        d = (a1 - a0).normalized()
        A.leaf([a1 - d * 0.13, a1 - d * 0.08, a1 - d * 0.02, a1], (0.0, 0.022, 0.018, 0.0), 0.004, V((sg, 0.3, 0)), 'Ruine')
    return A.to_object(coll)


# ----------------------------------------------------------------------------- entry points
def build():
    """Builds the four props at the world origin and returns them as separate mesh objects."""
    coll = bpy.data.collections.get('LampenschmiedeFlusstor')
    if coll is None:
        coll = bpy.data.collections.new('LampenschmiedeFlusstor')
    scene = bpy.context.scene if bpy.context.scene is not None else bpy.data.scenes[0]
    if coll.name not in scene.collection.children:
        scene.collection.children.link(coll)
    return [build_torbruch(coll), build_signalfeuer(coll), build_barrikade(coll), build_schmiedekarren(coll)]


def preview(objs):
    """Lays the props out side by side for inspection (Torbruch behind, small props in front)."""
    spots = {'Torbruch': (0.0, 0.0), 'Signalfeuer': (-4.2, -5.5), 'Barrikade': (0.0, -5.5), 'Schmiedekarren': (4.4, -5.5)}
    for ob in objs:
        x, y = spots.get(ob.name, (0.0, 0.0))
        ob.location = (x, y, 0.0)
        print('%-15s %6d tris' % (ob.name, ob['triangles']))


if __name__ == '__main__':
    preview(build())
