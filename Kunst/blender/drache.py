# ---------------------------------------------------------------------------
#  Kind des Gold-Feuers - junger, angeketteter Drache (Original-Design)
#  Blender 5.x - nur bpy, bmesh, mathutils, math.  build() -> Liste von Objekten
#  Vorne = -Y, oben = +Z, Einheit Meter.  Beine/Fluegel: rechte Seite (+X).
#  Material-Slots (gleiche Reihenfolge auf jedem Objekt):
#    Schuppen, Bauch, Horn, Glut, Haut, Fleisch, Eisen
#  Hinweis: Zaehne/Krallen liegen auf 'Horn'; die Steinbloecke des Ankers
#  ebenfalls (es gibt keinen Stein-Slot).
# ---------------------------------------------------------------------------
import bpy
import bmesh
import math
from mathutils import Vector, Matrix

MAT_NAMES = ('Schuppen', 'Bauch', 'Horn', 'Glut', 'Haut', 'Fleisch', 'Eisen')
SCH, BAU, HOR, GLU, HAU, FLE, EIS = range(7)
PI = math.pi
TAU = 2.0 * math.pi

BUDGET = {
    'DracheKoerper': 14000, 'DracheHals': 1800, 'DracheKopf': 8000,
    'DracheKiefer': 2000, 'DracheSchwanz': 1200, 'DracheSchwanzspitze': 1500,
    'DracheVornOben': 2200, 'DracheVornUnten': 2200, 'DracheHintenOben': 2200,
    'DracheHintenUnten': 2200, 'DracheFluegelArm': 2500,
    'DracheFluegelHand': 2500, 'Kettenglied': 400, 'Halsfessel': 1500,
    'Kettenanker': 2500,
}

# Gelenke am Rumpf (Rumpf-Koordinaten)
J_NECK = Vector((0.0, -1.10, 0.28))
J_TAIL = Vector((0.0, 1.18, 0.12))
J_SHOULDER = Vector((0.42, -0.75, -0.05))
J_HIP = Vector((0.38, 0.80, -0.05))
J_WING = Vector((0.30, -0.55, 0.42))
JAW_HINGE = Vector((0.0, -0.14, -0.11))


# ------------------------------------------------------------------ helpers
def sgn(x):
    return -1.0 if x < 0.0 else 1.0


def rnd(i, salt=0.0):
    x = math.sin(i * 127.1 + salt * 311.7 + 1.3) * 43758.5453
    return x - math.floor(x)


def ik(keys, x):
    """Hermite interpolation through sorted (x, value) keys."""
    n = len(keys)
    if x <= keys[0][0]:
        return keys[0][1]
    if x >= keys[-1][0]:
        return keys[-1][1]
    for i in range(n - 1):
        x0, v0 = keys[i]
        x1, v1 = keys[i + 1]
        if x <= x1:
            h = x1 - x0
            u = (x - x0) / h
            if i > 0:
                m0 = (v1 - keys[i - 1][1]) / (x1 - keys[i - 1][0])
            else:
                m0 = (v1 - v0) / h
            if i < n - 2:
                m1 = (keys[i + 2][1] - v0) / (keys[i + 2][0] - x0)
            else:
                m1 = (v1 - v0) / h
            u2 = u * u
            u3 = u2 * u
            return ((2 * u3 - 3 * u2 + 1) * v0 + (u3 - 2 * u2 + u) * h * m0 +
                    (-2 * u3 + 3 * u2) * v1 + (u3 - u2) * h * m1)
    return keys[-1][1]


def ev(k, x):
    if callable(k):
        return k(x)
    if isinstance(k, (int, float)):
        return float(k)
    return ik(k, x)


def mk_ring(bm, pts):
    return [bm.verts.new(p) for p in pts]


def new_face(bm, verts, mat):
    seen = []
    for v in verts:
        if v not in seen:
            seen.append(v)
    if len(seen) < 3:
        return None
    try:
        f = bm.faces.new(seen)
    except ValueError:
        return None
    f.material_index = mat
    f.smooth = True
    return f


def bridge(bm, r0, r1, mat):
    n = len(r0)
    for j in range(n):
        k = (j + 1) % n
        m = mat(j) if callable(mat) else mat
        new_face(bm, (r0[j], r0[k], r1[k], r1[j]), m)


def centroid(ring):
    c = Vector()
    for v in ring:
        c += v.co
    return c / len(ring)


def fan(bm, ring, p, mat):
    c = bm.verts.new(p)
    n = len(ring)
    for j in range(n):
        new_face(bm, (ring[j], ring[(j + 1) % n], c), mat)


def dome(bm, ring, axis, m, mat):
    """Rounded cap: quarter-ellipse profile from ring towards centroid+axis."""
    c = centroid(ring)
    base = [v.co.copy() for v in ring]
    prev = ring
    for k in range(1, m):
        ph = (k / m) * PI * 0.5
        cur = mk_ring(bm, [c + (p - c) * math.cos(ph) + axis * math.sin(ph)
                           for p in base])
        bridge(bm, prev, cur, mat)
        prev = cur
    fan(bm, prev, c + axis, mat)


def tube(bm, pts, radii, n, mat, hint=(1.0, 0.0, 0.0)):
    """Swept tube; radius entry float or (ra, rb); radius 0 at an end = tip."""
    pts = [Vector(p) for p in pts]
    hint = Vector(hint)
    rings = []
    cnt = len(pts)
    for i, p in enumerate(pts):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == cnt - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        t.normalize()
        a = hint - t * hint.dot(t)
        if a.length < 1e-5:
            a = t.orthogonal()
        a.normalize()
        b = t.cross(a)
        r = radii[i]
        ra, rb = r if isinstance(r, tuple) else (r, r)
        if ra <= 1e-6:
            rings.append(None)
        else:
            rings.append(mk_ring(bm, [p + a * (ra * math.cos(TAU * j / n)) +
                                      b * (rb * math.sin(TAU * j / n))
                                      for j in range(n)]))
    for i in range(cnt - 1):
        r0, r1 = rings[i], rings[i + 1]
        if r0 is not None and r1 is not None:
            bridge(bm, r0, r1, mat)
        elif r0 is not None:
            fan(bm, r0, pts[i + 1], mat)
        elif r1 is not None:
            fan(bm, r1, pts[i], mat)
    if rings[0] is not None:
        fan(bm, rings[0], pts[0], mat)
    if rings[-1] is not None:
        fan(bm, rings[-1], pts[-1], mat)


def bez(p0, p1, p2, s):
    return p0 * ((1 - s) ** 2) + p1 * (2 * s * (1 - s)) + p2 * (s * s)


def horn(bm, p0, p1, p2, r0, seg, n, mat=HOR, mx=1.0, flat=1.0, hint=(0, 0, 1)):
    """Curved, ringed horn / claw along a quadratic bezier."""
    pts = []
    rad = []
    for k in range(seg + 1):
        s = k / seg
        p = bez(Vector(p0), Vector(p1), Vector(p2), s)
        p.x *= mx
        pts.append(p)
        if k == seg:
            rad.append(0.0)
        else:
            r = r0 * ((1.0 - s) ** 0.8) * (1.06 if k % 2 == 0 else 0.93)
            rad.append((r * flat, r))
    tube(bm, pts, rad, n, mat, hint=hint)


def ellipsoid(bm, c, radii, n, m, mat, mx=1.0):
    c = Vector(c)
    prev = None
    for k in range(1, m):
        th = PI * k / m
        cur = mk_ring(bm, [Vector((mx * (c.x + radii[0] * math.sin(th) * math.cos(TAU * j / n)),
                                   c.y + radii[1] * math.sin(th) * math.sin(TAU * j / n),
                                   c.z + radii[2] * math.cos(th))) for j in range(n)])
        if prev is None:
            fan(bm, cur, Vector((mx * c.x, c.y, c.z + radii[2])), mat)
        else:
            bridge(bm, prev, cur, mat)
        prev = cur
    fan(bm, prev, Vector((mx * c.x, c.y, c.z - radii[2])), mat)


def torus(bm, c, R, r, nu, nv, mat, M=None, squash=1.0):
    c = Vector(c)
    rings = []
    for i in range(nu):
        a = TAU * i / nu
        pts = []
        for j in range(nv):
            b = TAU * j / nv
            p = Vector(((R + r * math.cos(b)) * math.cos(a),
                        (R + r * math.cos(b)) * math.sin(a),
                        r * squash * math.sin(b)))
            if M is not None:
                p = M @ p
            pts.append(c + p)
        rings.append(mk_ring(bm, pts))
    for i in range(nu):
        bridge(bm, rings[i], rings[(i + 1) % nu], mat)


def box(bm, c, size, mat, rot=None, bevel=0.012, seg=1, jitter=0.0, seed=0.0):
    """Bevelled (optionally irregular) block."""
    before = set(bm.faces)
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret['verts']
    c = Vector(c)
    for i, v in enumerate(verts):
        p = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if jitter > 0.0:
            p += Vector((rnd(i, seed) - 0.5, rnd(i, seed + 1.7) - 0.5,
                         rnd(i, seed + 3.1) - 0.5)) * (2.0 * jitter)
        if rot is not None:
            p = rot @ p
        v.co = c + p
    edges = []
    for v in verts:
        for e in v.link_edges:
            if e not in edges:
                edges.append(e)
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=seg,
                        profile=0.5, affect='EDGES', clamp_overlap=True)
    for f in bm.faces:
        if f not in before:
            f.material_index = mat
            f.smooth = True


def scaly_shell(bm, surf, n, rows, h, ov, mat_of, cap0=None, cap1=None,
                mid=False, m0=3, m1=3, capmat=SCH):
    """Closed shell of overlapping scale rows.

    surf(t, af, off) -> point; t 0..1 along the flow of the scales (free
    edges point towards t=1), af 0..1 around, off = outward offset.
    mat_of(t, af) -> (material, kind, groove material)
      kind 0: pointed staggered scales, 1: broad belly band, 2: smooth skin.
    mid=True adds a recessed groove strip in front of every belly band
    (used for the ember light between the plates)."""
    dt = 1.0 / rows
    L = mk_ring(bm, [surf(0.0, j / n, 0.0) for j in range(n)])
    first = L
    for i in range(rows):
        tA = i * dt
        tB = (i + 1) * dt
        tm = 0.5 * (tA + tB)
        last = (i == rows - 1)
        kinds = [mat_of(tm, j / n)[1] for j in range(n)]
        T = []
        for j in range(n):
            k = kinds[j]
            if k == 2:
                tt, off = tB, 0.0
            elif k == 1:
                tt, off = tB + 0.10 * dt, h * 1.25
            elif (j + i) % 2 == 0:
                tt, off = tB + ov * dt, h
            else:
                tt, off = tB - 0.30 * dt, h * 0.5
            if last:
                tt = min(tt, 1.0)
            T.append(bm.verts.new(surf(tt, j / n, off)))

        def fm(j, _tm=tm):
            return mat_of(_tm, (j + 0.5) / n)[0]

        if mid:
            M = []
            for j in range(n):
                if kinds[j] == 1:
                    M.append(bm.verts.new(surf(tA + 0.42 * dt, j / n, -0.25 * h)))
                elif kinds[j] == 2:
                    M.append(bm.verts.new(surf(tA + 0.5 * dt, j / n, 0.0)))
                else:
                    M.append(bm.verts.new(L[j].co.lerp(T[j].co, 0.35)))

            def gm(j, _tm=tm):
                m = mat_of(_tm, (j + 0.5) / n)
                return m[2] if m[1] == 1 else m[0]
            bridge(bm, L, M, gm)
            bridge(bm, M, T, fm)
        else:
            bridge(bm, L, T, fm)
        L2 = []
        for j in range(n):
            if kinds[j] == 2:
                L2.append(T[j])
            else:
                L2.append(bm.verts.new(surf(tB, j / n, 0.0)))
        bridge(bm, T, L2, fm)
        L = L2
    if cap0 is None:
        fan(bm, first, centroid(first), capmat)
    else:
        dome(bm, first, Vector(cap0), m0, capmat)
    if cap1 is None:
        fan(bm, L, centroid(L), capmat)
    else:
        dome(bm, L, Vector(cap1), m1, capmat)


def ysurf(y0, y1, W, TOP, BOT, p=2.0, MID=None, pb=None, extra=None):
    """Surface generator for shells running along Y (cross-section in XZ)."""
    def surf(t, af, off):
        y = y0 + (y1 - y0) * t
        w = ev(W, y)
        zt = ev(TOP, y)
        zb = ev(BOT, y)
        zm = ev(MID, y) if MID is not None else 0.5 * (zt + zb)
        a = TAU * af
        c = math.cos(a)
        s = math.sin(a)
        hh = (zt - zm) if s >= 0.0 else (zm - zb)
        e = 2.0 / (p if (s >= 0.0 or pb is None) else pb)
        x = w * sgn(c) * abs(c) ** e
        z = zm + hh * sgn(s) * abs(s) ** e
        if extra is not None:
            off = off + extra(y, a)
        nx = c / max(w, 1e-4)
        nz = s / max(hh, 1e-4)
        ln = math.hypot(nx, nz)
        return Vector((x + off * nx / ln, y, z + off * nz / ln))
    return surf


def zsurf(d1, RX, RY, CX=None, CY=None):
    """Surface generator for limbs running down -Z (keys over depth d=-z)."""
    def surf(t, af, off):
        d = d1 * t
        a = TAU * af
        cx = ev(CX, d) if CX is not None else 0.0
        cy = ev(CY, d) if CY is not None else 0.0
        return Vector((cx + (ev(RX, d) + off) * math.cos(a),
                       cy + (ev(RY, d) + off) * math.sin(a), -d))
    return surf


def scales_only(t, af):
    return (SCH, 0, SCH)


def scaly_blob(bm, c, radii, n, rows, h, M=None, mx=1.0, mat_of=scales_only):
    """Scaled ellipsoid muscle; scales flow from local +Z pole to -Z pole."""
    c = Vector(c)
    M = M if M is not None else Matrix.Identity(3)
    th0 = 0.13 * PI
    th1 = 0.90 * PI
    avg = (radii[0] + radii[1] + radii[2]) / 3.0

    def at(d, k):
        return Vector((mx * (c.x + radii[0] * d.x * k), c.y + radii[1] * d.y * k,
                       c.z + radii[2] * d.z * k))

    def surf(t, af, off):
        th = th0 + (th1 - th0) * t
        a = TAU * af
        d = M @ Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a),
                        math.cos(th)))
        return at(d, 1.0 + off / avg)
    pole = M @ Vector((0.0, 0.0, 1.0))
    a0 = at(pole, 1.0) - at(pole, math.cos(th0))
    a1 = at(pole, -1.0) - at(pole, math.cos(th1))
    scaly_shell(bm, surf, n, rows, h, 0.32, mat_of, cap0=a0, cap1=a1, m0=1, m1=1)


SHIELD = ((0.0, -0.50), (0.34, -0.40), (0.50, -0.08), (0.42, 0.26), (0.20, 0.47),
          (0.0, 0.60), (-0.20, 0.47), (-0.42, 0.26), (-0.50, -0.08), (-0.34, -0.40))


def plate(bm, mapf, u0, v0, wid, ln, th, tilt, keel, mat=SCH, kmat=HOR):
    """Bevelled, keeled armour plate. mapf(u, v, height) -> point; +v is the
    free (rear) edge, which is lifted by 'tilt' so plates overlap."""
    def ring(su, sv, dv, hf):
        return mk_ring(bm, [mapf(u0 + u * wid * su, v0 + (v * sv + dv) * ln,
                                 hf((v + 0.5) / 1.1)) for u, v in SHIELD])
    r0 = ring(1.0, 1.0, 0.0, lambda q: -0.035)
    r1 = ring(1.0, 1.0, 0.0, lambda q: th * 0.45 + tilt * q)
    r2 = ring(0.76, 0.82, 0.03, lambda q: th + tilt * q)
    r3 = ring(0.11, 0.70, 0.10, lambda q: th + tilt * q + keel * (0.25 + 0.75 * q))
    bridge(bm, r0, r1, mat)
    bridge(bm, r1, r2, mat)
    bridge(bm, r2, r3, mat)
    fan(bm, r3, mapf(u0, v0 + 0.50 * ln, th + tilt + keel * 1.3), kmat)
    fan(bm, r0, mapf(u0, v0, -0.035), mat)


def blade(bm, base, height, sweep, chord, thick, n=6, mat=HOR):
    """Swept-back dorsal spine (base on the body, tip up and back along +Y)."""
    b = Vector(base)
    pts = [b + Vector((0, 0, -0.02)),
           b + Vector((0, sweep * 0.12, height * 0.38)),
           b + Vector((0, sweep * 0.45, height * 0.74)),
           b + Vector((0, sweep, height))]
    rad = [(thick, chord), (thick * 0.8, chord * 0.72), (thick * 0.5, chord * 0.42), 0.0]
    tube(bm, pts, rad, n, mat, hint=(1, 0, 0))


def thicken(bm, faces, th, mat):
    """Give an open sheet a thin closed back side (double sided membrane)."""
    bm.normal_update()
    nrm = {}
    for f in faces:
        for v in f.verts:
            nrm[v] = nrm.get(v, Vector()) + f.normal
    dup = {}
    for v, nv in nrm.items():
        dup[v] = bm.verts.new(v.co - nv.normalized() * th)
    fset = set(faces)
    edges = []
    for f in faces:
        for e in f.edges:
            if e not in edges:
                edges.append(e)
    rim = [e for e in edges if sum(1 for lf in e.link_faces if lf in fset) == 1]
    for f in faces:
        new_face(bm, [dup[v] for v in reversed(f.verts)], mat)
    for e in rim:
        a, b = e.verts
        new_face(bm, (a, b, dup[b], dup[a]), mat)


# --------------------------------------------------------------- finishing
def get_materials():
    spec = {
        'Schuppen': ((0.62, 0.17, 0.045, 1.0), 0.80, 0.30, None),
        'Bauch': ((0.82, 0.63, 0.36, 1.0), 0.35, 0.45, None),
        'Horn': ((0.13, 0.10, 0.085, 1.0), 0.0, 0.42, None),
        'Glut': ((1.0, 0.42, 0.08, 1.0), 0.0, 0.5, ((1.0, 0.33, 0.04, 1.0), 7.0)),
        'Haut': ((0.30, 0.05, 0.035, 1.0), 0.0, 0.62, None),
        'Fleisch': ((0.42, 0.07, 0.08, 1.0), 0.0, 0.35, None),
        'Eisen': ((0.33, 0.35, 0.39, 1.0), 1.0, 0.38, None),
    }
    mats = []
    for name in MAT_NAMES:
        m = bpy.data.materials.get(name)
        if m is None:
            m = bpy.data.materials.new(name)
            col, metal, rough, emi = spec[name]
            m.diffuse_color = col
            m.metallic = metal
            m.roughness = rough
            try:
                if m.node_tree is None:
                    m.use_nodes = True
            except Exception:
                pass
            nt = m.node_tree
            if nt is not None:
                bsdf = None
                for nd in nt.nodes:
                    if nd.type == 'BSDF_PRINCIPLED':
                        bsdf = nd
                if bsdf is None:
                    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
                    out = None
                    for nd in nt.nodes:
                        if nd.type == 'OUTPUT_MATERIAL':
                            out = nd
                    if out is None:
                        out = nt.nodes.new('ShaderNodeOutputMaterial')
                    nt.links.new(bsdf.outputs[0], out.inputs[0])
                vals = {'Base Color': col, 'Metallic': metal, 'Roughness': rough}
                if emi is not None:
                    vals['Emission Color'] = emi[0]
                    vals['Emission Strength'] = emi[1]
                for key, val in vals.items():
                    if key in bsdf.inputs:
                        bsdf.inputs[key].default_value = val
        mats.append(m)
    return mats


def fix_normals(bm):
    """Consistent winding per shell, then flip every shell to face outward."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.faces.index_update()
    seen = set()
    for f in bm.faces:
        if f.index in seen:
            continue
        seen.add(f.index)
        stack = [f]
        isl = []
        while stack:
            g = stack.pop()
            isl.append(g)
            for e in g.edges:
                for o in e.link_faces:
                    if o.index not in seen:
                        seen.add(o.index)
                        stack.append(o)
        vol = 0.0
        for g in isl:
            vs = g.verts
            v0 = vs[0].co
            for i in range(1, len(vs) - 1):
                vol += v0.dot(vs[i].co.cross(vs[i + 1].co))
        if vol < 0.0:
            for g in isl:
                g.normal_flip()


def finish(name, bm, sharp=38.0):
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    fix_normals(bm)
    bm.normal_update()
    lim = math.radians(sharp)
    for e in bm.edges:
        lf = e.link_faces
        if len(lf) == 2:
            e.smooth = lf[0].normal.angle(lf[1].normal, 0.0) < lim
    uv = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        ax, ay, az = abs(f.normal.x), abs(f.normal.y), abs(f.normal.z)
        for lp in f.loops:
            c = lp.vert.co
            if az >= ax and az >= ay:
                lp[uv].uv = (c.x, c.y)
            elif ax >= ay:
                lp[uv].uv = (c.y, c.z)
            else:
                lp[uv].uv = (c.x, c.z)
    old = bpy.data.objects.get(name)
    if old is not None:
        om = old.data
        bpy.data.objects.remove(old, do_unlink=True)
        if om is not None and om.users == 0:
            bpy.data.meshes.remove(om)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in get_materials():
        me.materials.append(m)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ------------------------------------------------------------------- torso
T_Y0, T_Y1 = -1.12, 1.14
T_W = ((-1.12, 0.30), (-0.98, 0.42), (-0.75, 0.525), (-0.45, 0.515), (0.10, 0.43),
       (0.55, 0.44), (0.80, 0.45), (1.00, 0.34), (1.14, 0.28))
T_TOP = ((-1.12, 0.57), (-0.75, 0.50), (-0.45, 0.47), (0.10, 0.42), (0.80, 0.42),
         (1.00, 0.39), (1.14, 0.38))
T_BOT = ((-1.12, -0.02), (-0.98, -0.30), (-0.75, -0.50), (-0.45, -0.52),
         (0.10, -0.42), (0.80, -0.36), (1.00, -0.22), (1.14, -0.14))
T_P = 2.3


def torso_top(x, y):
    w = ik(T_W, y)
    zt = ik(T_TOP, y)
    zm = 0.5 * (zt + ik(T_BOT, y))
    q = min(abs(x) / w, 0.985)
    return zm + (zt - zm) * (1.0 - q ** T_P) ** (1.0 / T_P)


def build_koerper():
    bm = bmesh.new()
    surf = ysurf(T_Y0, T_Y1, T_W, T_TOP, T_BOT, p=T_P)

    def mat(t, af):
        y = T_Y0 + (T_Y1 - T_Y0) * t
        if math.sin(TAU * af) < -0.62:
            return (BAU, 1, GLU if y < -0.22 else BAU)
        return (SCH, 0, SCH)
    scaly_shell(bm, surf, 48, 24, 0.024, 0.34, mat, cap0=(0.0, -0.18, 0.01),
                cap1=(0.0, 0.16, 0.0), mid=True)
    # muscle stumps at the joints
    Mw = Matrix.Rotation(-PI / 2, 3, 'Y')
    for mx in (1.0, -1.0):
        scaly_blob(bm, (0.395, -0.75, -0.07), (0.185, 0.27, 0.31), 14, 5, 0.02, mx=mx)
        scaly_blob(bm, (0.36, 0.80, -0.05), (0.225, 0.33, 0.34), 14, 5, 0.022, mx=mx)
        scaly_blob(bm, (0.28, -0.55, 0.40), (0.19, 0.17, 0.14), 12, 4, 0.016, M=Mw, mx=mx)
        # ridge of muscle from wing root towards the spine
        scaly_blob(bm, (0.15, -0.50, 0.40), (0.20, 0.24, 0.12), 12, 4, 0.016, M=Mw, mx=mx)

    # overlapping armour plates along the back
    def mapf(u, v, h):
        return Vector((u, v, torso_top(u, v) + h))
    size = ((-1.05, 0.72), (-0.60, 1.12), (0.20, 1.0), (0.80, 0.86), (1.10, 0.62))
    nmid = 12
    for i in range(nmid):
        y = -0.96 + i * (1.98 / (nmid - 1))
        f = ik(size, y)
        plate(bm, mapf, 0.0, y, 0.34 * f, 0.33 * f, 0.03, 0.045, 0.085 * f)
    for i in range(nmid - 1):
        y = -0.87 + i * (1.98 / (nmid - 1))
        f = ik(size, y)
        for sx in (1.0, -1.0):
            plate(bm, mapf, sx * 0.245 * f, y, 0.21 * f, 0.26 * f, 0.022, 0.03, 0.035 * f)
    return finish('DracheKoerper', bm)


# ---------------------------------------------------------------- neck/tail
def build_hals():
    bm = bmesh.new()

    def r(y):
        return 0.27 + 0.04 * (y / 0.44)
    surf = ysurf(-0.44, 0.0, r, r, lambda y: -r(y))

    def mat(t, af):
        if math.sin(TAU * af) < -0.5:
            return (BAU, 1, GLU)
        return (SCH, 0, SCH)
    scaly_shell(bm, surf, 24, 8, 0.017, 0.32, mat, cap0=(0, -0.10, 0),
                cap1=(0, 0.12, 0), mid=True, m0=3, m1=3)
    for y, hgt in ((-0.37, 0.15), (-0.15, 0.17)):
        blade(bm, (0.0, y, r(y)), hgt, 0.15, 0.075, 0.022)
    # small lateral thorn row
    for y in (-0.33, -0.11):
        for sx in (1.0, -1.0):
            rr = r(y)
            horn(bm, (rr * 0.93, y, rr * 0.38), (rr + 0.05, y + 0.03, rr * 0.42),
                 (rr + 0.07, y + 0.11, rr * 0.40), 0.022, 3, 4, mx=sx)
    return finish('DracheHals', bm)


def build_schwanz():
    bm = bmesh.new()

    def r(y):
        return 0.25 - 0.04 * (y / 0.52)
    surf = ysurf(0.0, 0.52, r, r, lambda y: -r(y))

    def mat(t, af):
        if math.sin(TAU * af) < -0.5:
            return (BAU, 1, BAU)
        return (SCH, 0, SCH)
    scaly_shell(bm, surf, 24, 7, 0.017, 0.32, mat, cap0=(0, -0.12, 0),
                cap1=(0, 0.10, 0), m0=3, m1=3)
    for y, hgt in ((0.08, 0.13), (0.33, 0.115)):
        blade(bm, (0.0, y, r(y)), hgt, 0.14, 0.07, 0.02)
    return finish('DracheSchwanz', bm)


def build_schwanzspitze():
    bm = bmesh.new()
    rk = ((0.0, 0.21), (0.12, 0.155), (0.26, 0.095), (0.38, 0.058))

    def r(y):
        return ik(rk, y)
    surf = ysurf(0.0, 0.38, r, r, lambda y: -r(y))

    def mat(t, af):
        if math.sin(TAU * af) < -0.5:
            return (BAU, 1, BAU)
        return (SCH, 0, SCH)
    scaly_shell(bm, surf, 18, 6, 0.014, 0.32, mat, cap0=(0, -0.10, 0), cap1=(0, 0.04, 0),
                m0=3, m1=2)
    blade(bm, (0.0, 0.05, r(0.05)), 0.10, 0.12, 0.06, 0.018)
    blade(bm, (0.0, 0.20, r(0.20)), 0.075, 0.10, 0.045, 0.014)
    # leaf-shaped horn blade, flat in the XY plane so it reads from above
    ys = (0.30, 0.335, 0.375, 0.42, 0.47, 0.52, 0.57, 0.62, 0.665, 0.70)
    wd = (0.045, 0.085, 0.135, 0.168, 0.175, 0.158, 0.125, 0.085, 0.042, 0.0)
    tk = (0.040, 0.042, 0.040, 0.036, 0.032, 0.027, 0.022, 0.016, 0.010, 0.0)
    pts = [Vector((0.0, y, 0.0)) for y in ys]
    rad = [(wd[i], tk[i]) if wd[i] > 0 else 0.0 for i in range(len(ys))]
    tube(bm, pts, rad, 10, HOR, hint=(1, 0, 0))
    # mid rib on both faces and two barbs at the blade root
    for sz in (1.0, -1.0):
        tube(bm, [Vector((0, 0.31, sz * 0.03)), Vector((0, 0.45, sz * 0.034)),
                  Vector((0, 0.60, sz * 0.02)), Vector((0, 0.69, 0.0))],
             [(0.016, 0.014), (0.014, 0.012), (0.009, 0.008), 0.0], 5, HOR)
    for sx in (1.0, -1.0):
        horn(bm, (0.05, 0.33, 0.0), (0.16, 0.30, 0.0), (0.20, 0.20, 0.0), 0.028, 4, 5,
             mx=sx, flat=1.0, hint=(0, 0, 1))
    return finish('DracheSchwanzspitze', bm)


# -------------------------------------------------------------------- head
H_W = ((-0.90, 0.088), (-0.84, 0.118), (-0.74, 0.120), (-0.60, 0.128), (-0.45, 0.165),
       (-0.33, 0.215), (-0.18, 0.250), (-0.06, 0.238), (0.0, 0.205))
H_T = ((-0.90, 0.050), (-0.84, 0.092), (-0.74, 0.094), (-0.60, 0.100), (-0.45, 0.140),
       (-0.33, 0.198), (-0.18, 0.235), (-0.06, 0.230), (0.0, 0.200))
H_B = ((-0.90, -0.062), (-0.60, -0.075), (-0.33, -0.085), (-0.22, -0.092),
       (-0.12, -0.165), (0.0, -0.185))
H_M = ((-0.90, -0.020), (-0.60, -0.030), (-0.33, -0.020), (-0.18, 0.0), (0.0, 0.0))


def head_extra(y, a):
    g = math.exp
    brow = 0.030 * g(-((y + 0.37) / 0.085) ** 2) * (
        g(-((a - 0.98) / 0.36) ** 2) + g(-((a - (PI - 0.98)) / 0.36) ** 2))
    ridge = 0.012 * g(-((a - PI / 2) / 0.22) ** 2) * (1.0 if y < -0.25 else 0.4)
    cheek = 0.018 * g(-((y + 0.20) / 0.10) ** 2) * (
        g(-((a - 0.1) / 0.4) ** 2) + g(-((a - (PI - 0.1)) / 0.4) ** 2))
    return brow + ridge + cheek


def build_kopf():
    bm = bmesh.new()
    y0, y1 = -0.90, 0.0
    surf = ysurf(y0, y1, H_W, H_T, H_B, p=2.0, MID=H_M, pb=3.2, extra=head_extra)

    def mat(t, af):
        y = y0 + (y1 - y0) * t
        if math.sin(TAU * af) < -0.40:
            if y < -0.20:
                return (FLE, 2, FLE)
            return (BAU, 1, BAU)
        return (SCH, 0, SCH)
    scaly_shell(bm, surf, 48, 20, 0.011, 0.34, mat, cap0=(0, -0.05, 0.004),
                cap1=(0, 0.10, 0), m0=3, m1=3)
    for sx in (1.0, -1.0):
        # eyes (ember) under a horn brow that runs back into the main horn
        ellipsoid(bm, (0.150, -0.375, 0.100), (0.044, 0.050, 0.036), 10, 6, GLU, mx=sx)
        ellipsoid(bm, (0.187, -0.380, 0.100), (0.009, 0.011, 0.029), 6, 4, HOR, mx=sx)  # slit pupil
        tube(bm, [Vector((sx * 0.100, -0.52, 0.150)), Vector((sx * 0.165, -0.43, 0.178)),
                  Vector((sx * 0.200, -0.34, 0.200)), Vector((sx * 0.200, -0.24, 0.222)),
                  Vector((sx * 0.180, -0.15, 0.225))],
             [0.014, 0.026, 0.034, 0.040, 0.046], 7, HOR, hint=(0, 0, 1))
        # lower eyelid plate
        tube(bm, [Vector((sx * 0.135, -0.445, 0.070)), Vector((sx * 0.190, -0.375, 0.062)),
                  Vector((sx * 0.195, -0.300, 0.085))],
             [0.012, 0.018, 0.012], 5, SCH, hint=(0, 0, 1))
        # crest of swept-back horns
        horn(bm, (0.175, -0.17, 0.215), (0.270, 0.16, 0.400), (0.370, 0.56, 0.420),
             0.060, 9, 8, mx=sx)
        horn(bm, (0.228, -0.11, 0.105), (0.330, 0.10, 0.170), (0.450, 0.36, 0.130),
             0.045, 7, 7, mx=sx)
        horn(bm, (0.215, -0.17, -0.030), (0.300, -0.02, -0.050), (0.350, 0.16, -0.100),
             0.034, 5, 6, mx=sx)
        horn(bm, (0.075, -0.07, 0.228), (0.100, 0.12, 0.330), (0.135, 0.34, 0.370),
             0.036, 6, 6, mx=sx)
        # nostrils
        ellipsoid(bm, (0.058, -0.855, 0.068), (0.036, 0.048, 0.032), 8, 5, SCH, mx=sx)
        ellipsoid(bm, (0.082, -0.872, 0.076), (0.013, 0.022, 0.013), 6, 4, FLE, mx=sx)
        # upper teeth
        ty = (-0.875, -0.83, -0.775, -0.715, -0.655, -0.595, -0.535, -0.475, -0.415,
              -0.355, -0.30, -0.25)
        for i, y in enumerate(ty):
            ln = 0.078 if i in (1, 3) else (0.05 - 0.0015 * i)
            x = sx * (ik(H_W, y) * 0.83 - 0.006)
            zb = ik(H_B, y) + 0.012
            rr = 0.016 if i in (1, 3) else 0.012
            tube(bm, [Vector((x, y, zb)), Vector((x, y + 0.006, zb - ln * 0.55)),
                      Vector((x * 0.97, y + 0.02, zb - ln))], [rr, rr * 0.62, 0.0], 5, HOR)
    # front incisors
    for x in (-0.03, 0.03):
        tube(bm, [Vector((x, -0.915, -0.045)), Vector((x, -0.915, -0.085))], [0.011, 0.0], 5, HOR)
    # crest fins on the skull midline and a nose horn
    for y, hgt in ((-0.56, 0.035), (-0.45, 0.05), (-0.34, 0.07), (-0.23, 0.09), (-0.12, 0.105),
                   (-0.02, 0.09)):
        blade(bm, (0.0, y, ik(H_T, y) + 0.004), hgt, hgt * 1.3, 0.05, 0.014)
    horn(bm, (0.0, -0.80, 0.090), (0.0, -0.80, 0.150), (0.0, -0.73, 0.175), 0.024, 4, 6)
    for y in (-0.70, -0.63):
        ellipsoid(bm, (0.0, y, ik(H_T, y) + 0.012), (0.022, 0.03, 0.014), 6, 4, HOR)
    return finish('DracheKopf', bm)


def build_kiefer():
    bm = bmesh.new()
    y0, y1 = -0.765, 0.075
    rim = ((-0.765, 0.010), (-0.20, 0.018), (-0.02, 0.040), (0.075, 0.030))
    bot = ((-0.765, -0.030), (-0.60, -0.045), (-0.30, -0.068), (-0.10, -0.095),
           (0.075, -0.075))

    def wj(y):
        return ik(H_W, min(y + JAW_HINGE.y, -0.05)) * 0.93

    def surf(t, af, off):
        y = y0 + (y1 - y0) * t
        w = wj(y)
        zr = ik(rim, y)
        zb = ik(bot, y)
        a = TAU * af
        c = math.cos(a)
        s = math.sin(a)
        if s >= 0.0:
            return Vector((w * c, y, zr - 0.030 * s))
        hh = zr - zb
        x = w * sgn(c) * abs(c) ** 0.75
        z = zr - hh * abs(s) ** 0.75
        nx = c / w
        nz = s / hh
        ln = math.hypot(nx, nz)
        return Vector((x + off * nx / ln, y, z + off * nz / ln))

    def mat(t, af):
        s = math.sin(TAU * af)
        if s > 0.03:
            return (FLE, 2, FLE)
        if s < -0.55:
            return (BAU, 1, GLU)
        return (SCH, 0, SCH)
    scaly_shell(bm, surf, 20, 10, 0.009, 0.34, mat, cap0=(0, -0.035, 0), cap1=(0, 0.05, 0),
                mid=True, m0=2, m1=2)
    for sx in (1.0, -1.0):
        ty = (-0.745, -0.70, -0.645, -0.585, -0.525, -0.465, -0.405, -0.345, -0.285,
              -0.225, -0.165)
        for i, y in enumerate(ty):
            ln = 0.062 if i in (1,) else (0.042 - 0.0015 * i)
            x = sx * wj(y) * 0.74
            zb = ik(rim, y) - 0.012
            rr = 0.014 if i == 1 else 0.011
            tube(bm, [Vector((x, y, zb)), Vector((x, y + 0.005, zb + ln * 0.55)),
                      Vector((x * 0.98, y + 0.016, zb + ln))], [rr, rr * 0.62, 0.0], 5, HOR)
        # chin spikes
        horn(bm, (0.045, -0.66, -0.035), (0.055, -0.62, -0.085), (0.06, -0.54, -0.105),
             0.018, 3, 5, mx=sx)
        horn(bm, (0.16, -0.16, -0.07), (0.20, -0.08, -0.11), (0.215, 0.03, -0.12),
             0.022, 3, 5, mx=sx)
        # forked tongue tip
        tube(bm, [Vector((sx * 0.006, -0.60, 0.004)), Vector((sx * 0.02, -0.66, 0.008)),
                  Vector((sx * 0.032, -0.715, 0.018))], [(0.016, 0.008), (0.011, 0.006), 0.0],
             6, FLE)
    tube(bm, [Vector((0, -0.06, -0.006)), Vector((0, -0.22, 0.004)), Vector((0, -0.38, 0.006)),
              Vector((0, -0.52, 0.002)), Vector((0, -0.61, 0.004))],
         [(0.070, 0.022), (0.066, 0.024), (0.052, 0.020), (0.036, 0.014), (0.022, 0.009)],
         8, FLE)
    return finish('DracheKiefer', bm)


# -------------------------------------------------------------------- legs
def limb_plate_map(RX, RY, CX, a0):
    def mapf(u, v, h):
        d = v
        rx = ev(RX, d)
        ry = ev(RY, d)
        a = a0 + u / max(rx, 0.05)
        cx = ev(CX, d) if CX is not None else 0.0
        return Vector((cx + (rx + h) * math.cos(a), (ry + h) * math.sin(a), -d))
    return mapf


def foot(bm, zs, size, toes, back=True):
    """Clawed foot; sole at z = zs. toes: list of angles (deg, 0 = forward -Y)."""
    k = size
    ellipsoid(bm, (0.0, -0.05 * k, zs + 0.066 * k), (0.115 * k, 0.155 * k, 0.066 * k),
              10, 6, SCH)
    for i, ang in enumerate(toes):
        a = math.radians(ang)
        d = Vector((math.sin(a), -math.cos(a), 0.0))
        ln = (1.0 if i in (1, 2) else 0.88) * k
        up = Vector((0, 0, 1))
        base = Vector((0, -0.04 * k, 0))
        tube(bm, [base + d * (0.06 * ln) + up * (zs + 0.070 * k),
                  base + d * (0.17 * ln) + up * (zs + 0.105 * k),
                  base + d * (0.27 * ln) + up * (zs + 0.060 * k),
                  base + d * (0.31 * ln) + up * (zs + 0.040 * k)],
             [0.050 * k, 0.047 * k, 0.040 * k, 0.030 * k], 7, SCH, hint=(0, 0, 1))
        horn(bm, base + d * (0.285 * ln) + up * (zs + 0.050 * k),
             base + d * (0.40 * ln) + up * (zs + 0.085 * k),
             base + d * (0.46 * ln) + up * (zs + 0.0), 0.034 * k, 5, 6, hint=(0, 0, 1))
    if back:
        d = Vector((0.25, 1.0, 0.0)).normalized()
        base = Vector((0, 0.02 * k, 0))
        tube(bm, [base + d * (0.05 * k) + Vector((0, 0, zs + 0.075 * k)),
                  base + d * (0.15 * k) + Vector((0, 0, zs + 0.075 * k)),
                  base + d * (0.19 * k) + Vector((0, 0, zs + 0.050 * k))],
             [0.045 * k, 0.038 * k, 0.028 * k], 6, SCH, hint=(0, 0, 1))
        horn(bm, base + d * (0.17 * k) + Vector((0, 0, zs + 0.055 * k)),
             base + d * (0.25 * k) + Vector((0, 0, zs + 0.075 * k)),
             base + d * (0.29 * k) + Vector((0, 0, zs)), 0.028 * k, 4, 5, hint=(0, 0, 1))


def build_vorn_oben():
    bm = bmesh.new()
    RX = ((0.0, 0.165), (0.15, 0.172), (0.36, 0.138), (0.55, 0.112))
    RY = ((0.0, 0.190), (0.15, 0.200), (0.36, 0.152), (0.55, 0.118))
    CX = ((0.0, 0.0), (0.16, 0.028), (0.40, 0.008), (0.55, 0.0))
    scaly_shell(bm, zsurf(0.55, RX, RY, CX), 20, 9, 0.014, 0.34, scales_only,
                cap0=(0, 0, 0.175), cap1=(0, 0, -0.112), m0=3, m1=3)
    mp = limb_plate_map(RX, RY, CX, 0.0)
    plate(bm, mp, 0.0, 0.08, 0.26, 0.22, 0.020, 0.025, 0.035)
    plate(bm, mp, 0.0, 0.25, 0.20, 0.19, 0.018, 0.022, 0.028)
    return finish('DracheVornOben', bm)


def build_vorn_unten():
    bm = bmesh.new()
    RX = ((0.0, 0.112), (0.12, 0.118), (0.34, 0.082), (0.50, 0.074))
    RY = ((0.0, 0.118), (0.12, 0.128), (0.34, 0.090), (0.50, 0.086))
    CY = ((0.0, 0.0), (0.22, 0.022), (0.50, -0.012))
    scaly_shell(bm, zsurf(0.50, RX, RY, None, CY), 20, 9, 0.011, 0.34, scales_only,
                cap0=(0, 0, 0.114), cap1=(0, 0, -0.06), m0=3, m1=2)
    foot(bm, -0.60, 1.0, (-30.0, -9.0, 12.0, 34.0))
    horn(bm, (0.0, 0.09, -0.03), (0.0, 0.19, 0.0), (0.0, 0.24, 0.10), 0.034, 5, 6)
    mp = limb_plate_map(RX, RY, None, 0.0)
    plate(bm, mp, 0.0, 0.12, 0.15, 0.16, 0.014, 0.016, 0.02)
    return finish('DracheVornUnten', bm)


def build_hinten_oben():
    bm = bmesh.new()
    RX = ((0.0, 0.200), (0.20, 0.205), (0.44, 0.145), (0.58, 0.125))
    RY = ((0.0, 0.270), (0.20, 0.265), (0.44, 0.175), (0.58, 0.135))
    CX = ((0.0, 0.0), (0.20, 0.030), (0.45, 0.008), (0.58, 0.0))
    scaly_shell(bm, zsurf(0.58, RX, RY, CX), 22, 9, 0.016, 0.34, scales_only,
                cap0=(0, 0, 0.215), cap1=(0, 0, -0.125), m0=3, m1=3)
    mp = limb_plate_map(RX, RY, CX, 0.0)
    plate(bm, mp, 0.0, 0.06, 0.34, 0.26, 0.022, 0.028, 0.04)
    plate(bm, mp, 0.0, 0.26, 0.26, 0.22, 0.020, 0.024, 0.03)
    return finish('DracheHintenOben', bm)


def build_hinten_unten():
    bm = bmesh.new()
    RX = ((0.0, 0.125), (0.14, 0.112), (0.34, 0.080), (0.47, 0.080))
    RY = ((0.0, 0.135), (0.14, 0.132), (0.34, 0.092), (0.47, 0.092))
    CY = ((0.0, 0.0), (0.20, 0.050), (0.47, 0.0))
    scaly_shell(bm, zsurf(0.47, RX, RY, None, CY), 20, 9, 0.012, 0.34, scales_only,
                cap0=(0, 0, 0.125), cap1=(0, 0, -0.06), m0=3, m1=2)
    foot(bm, -0.57, 1.12, (-28.0, -8.0, 11.0, 32.0))
    horn(bm, (0.0, 0.14, -0.20), (0.0, 0.24, -0.20), (0.0, 0.30, -0.10), 0.032, 5, 6)
    mp = limb_plate_map(RX, RY, None, 0.0)
    plate(bm, mp, 0.0, 0.10, 0.15, 0.16, 0.014, 0.016, 0.02)
    return finish('DracheHintenUnten', bm)


# ------------------------------------------------------------------- wings
W_LEN = 1.55
W_DEPTH = 1.5
F_ANG = (0.0, 30.0, 61.0, 90.0)
F_LEN = (2.5, 2.36, 1.96, W_DEPTH)
F_BEND = (0.10, 0.10, 0.06, 0.0)
F_DROOP = (0.0, 0.03, 0.05, 0.05)


def arm_arch(u):
    return 0.05 * math.sin(PI * u)


def arm_pt(u, v):
    sc = max(0.0, math.sin(PI * ((2.0 * u) % 1.0))) ** 0.75
    d = 1.12 + (W_DEPTH - 1.12) * u - 0.17 * sc
    z = arm_arch(u) * (1.0 - v) ** 2 - 0.09 * sc * v - 0.05 * v * v
    return Vector((0.03 + (W_LEN - 0.03) * u, v * d, z))


def build_fluegel_arm():
    bm = bmesh.new()
    rk = ((0.0, 0.112), (0.30, 0.100), (0.80, 0.072), (1.55, 0.060))

    def surf(t, af, off):
        x = W_LEN * t
        r = ik(rk, x) + off
        a = TAU * af
        return Vector((x, r * math.cos(a), arm_arch(t) + r * math.sin(a)))
    scaly_shell(bm, surf, 12, 14, 0.010, 0.34, scales_only, cap0=(-0.115, 0, 0),
                cap1=(0.07, 0, 0), m0=3, m1=2)
    # biceps bulge near the root
    scaly_blob(bm, (0.22, 0.02, 0.03), (0.24, 0.12, 0.11), 10, 4, 0.010,
               M=Matrix.Rotation(-PI / 2, 3, 'Y'))
    nu, nv = 20, 9
    rip = {6: 0.90, 14: 0.82}               # two small rips in the rear edge
    grid = [[bm.verts.new(arm_pt(i / nu, rip.get(i, 1.0) * j / nv)) for j in range(nv + 1)]
            for i in range(nu + 1)]
    faces = []
    for i in range(nu):
        for j in range(nv):
            faces.append(new_face(bm, (grid[i][j], grid[i + 1][j], grid[i + 1][j + 1],
                                       grid[i][j + 1]), HAU))
    thicken(bm, faces, 0.012, HAU)
    # cartilage rib to the cusp between the two scallops, and a rim strut
    tube(bm, [arm_pt(0.5, v) + Vector((0, 0, -0.004)) for v in (0.02, 0.3, 0.6, 0.85, 1.0)],
         [0.030, 0.024, 0.018, 0.013, 0.008], 6, SCH, hint=(0, 0, 1))
    tube(bm, [arm_pt(0.0, v) for v in (0.02, 0.35, 0.7, 1.0)],
         [0.034, 0.026, 0.018, 0.010], 6, SCH, hint=(0, 0, 1))
    return finish('DracheFluegelArm', bm)


def finger_pt(i, s):
    th = math.radians(F_ANG[i]) + F_BEND[i] * s * s
    return Vector((F_LEN[i] * s * math.cos(th), F_LEN[i] * s * math.sin(th),
                   -F_DROOP[i] * s * s))


def build_fluegel_hand():
    bm = bmesh.new()
    A, K, S0 = 10, 11, 0.03
    depth = (0.20, 0.22, 0.24)

    # V-shaped tears in the rim: these columns end short
    notch = {3: 0.70, 7: 0.87, A + 5: 0.73, A + 8: 0.90, 2 * A + 4: 0.64, 2 * A + 6: 0.86}

    def mpt(col, k):
        i = min(col // A, 2)
        tt = (col - i * A) / A
        sn = max(0.0, math.sin(PI * tt))
        smax = (1.0 - depth[i] * sn ** 0.8) * notch.get(col, 1.0)
        s = S0 + (smax - S0) * k / K
        p = finger_pt(i, s).lerp(finger_pt(i + 1, s), tt)
        p.z -= 0.07 * sn * s
        return p
    cols = 3 * A
    grid = [[bm.verts.new(mpt(c, k)) for k in range(K + 1)] for c in range(cols + 1)]
    # tears: single holes in the membrane (the rim notches are in mpt)
    torn = {(5, K - 3), (A + 2, K - 4), (2 * A + 2, K - 5), (2 * A + 8, K - 2)}
    faces = []
    for c in range(cols):
        for k in range(K):
            if (c, k) in torn:
                continue
            faces.append(new_face(bm, (grid[c][k], grid[c + 1][k], grid[c + 1][k + 1],
                                       grid[c][k + 1]), HAU))
    for col in grid:
        for v in col:
            if not v.link_faces:
                bm.verts.remove(v)
    thicken(bm, faces, 0.012, HAU)
    r0 = (0.052, 0.040, 0.036, 0.036)
    for i in range(4):
        pts = [finger_pt(i, k / 9.0) for k in range(10)]
        rad = [r0[i] * (1.0 - 0.8 * k / 9.0) * (1.12 if k in (3, 6) else 1.0) for k in range(10)]
        tube(bm, pts, rad, 6, SCH, hint=(0, 0, 1))
        # horn tip on every finger
        horn(bm, finger_pt(i, 0.985), finger_pt(i, 1.02), finger_pt(i, 1.04) +
             Vector((0, 0.03, -0.03)), 0.016, 3, 5, hint=(0, 0, 1))
    ellipsoid(bm, (0.0, 0.0, 0.0), (0.085, 0.085, 0.075), 10, 6, SCH)
    # wrist claw
    horn(bm, (0.0, -0.04, 0.02), (0.06, -0.24, 0.11), (0.20, -0.30, -0.05), 0.042, 7, 7,
         hint=(0, 0, 1))
    return finish('DracheFluegelHand', bm)


# ------------------------------------------------------------------- irons
def build_kettenglied():
    bm = bmesh.new()
    R, hs, r, na = 0.09, 0.08, 0.03, 7
    path = [(Vector((R, -hs, 0)), Vector((1, 0, 0))), (Vector((R, 0, 0)), Vector((1, 0, 0)))]
    for k in range(na + 1):
        a = PI * k / na
        n = Vector((math.cos(a), math.sin(a), 0))
        path.append((Vector((0, hs, 0)) + n * R, n))
    path.append((Vector((-R, 0, 0)), Vector((-1, 0, 0))))
    for k in range(na):
        a = PI + PI * k / na
        n = Vector((math.cos(a), math.sin(a), 0))
        path.append((Vector((0, -hs, 0)) + n * R, n))
    prof = ((-9, 1.0), (0, 0.70), (9, 1.0), (45, 1.16), (90, 1.0), (135, 1.16),
            (180, 1.0), (225, 1.16), (270, 1.0), (315, 1.16))
    rings = []
    zax = Vector((0, 0, 1))
    for c, n in path:
        rings.append(mk_ring(bm, [c + n * (r * q * math.cos(math.radians(a))) +
                                  zax * (r * q * math.sin(math.radians(a))) for a, q in prof]))
    for i in range(len(rings)):
        bridge(bm, rings[i], rings[(i + 1) % len(rings)], EIS)
    for v in bm.verts:                      # slight forged twist along Y
        v.co = Matrix.Rotation(math.radians(13.0) * v.co.y / 0.2, 3, 'Y') @ v.co
    return finish('Kettenglied', bm, sharp=30.0)


def build_halsfessel():
    bm = bmesh.new()
    prof = ((0.300, -0.094), (0.313, -0.110), (0.352, -0.110), (0.365, -0.098),
            (0.365, -0.072), (0.351, -0.060), (0.351, 0.060), (0.365, 0.072),
            (0.365, 0.098), (0.352, 0.110), (0.313, 0.110), (0.300, 0.094))
    seg = 24
    rings = []
    for i in range(seg):
        a = TAU * i / seg
        rings.append(mk_ring(bm, [Vector((rr * math.cos(a), y, rr * math.sin(a)))
                                  for rr, y in prof]))
    for i in range(seg):
        bridge(bm, rings[i], rings[(i + 1) % seg], EIS)
    # spikes pointing inwards
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        d = Vector((math.cos(a), 0, math.sin(a)))
        yy = 0.035 if i % 2 == 0 else -0.035
        tube(bm, [d * 0.306 + Vector((0, yy, 0)), d * 0.245 + Vector((0, yy, 0))],
             [0.024, 0.0], 4, EIS, hint=(0, 1, 0))
    # hinge on top: three knuckles and a pin
    for y0, y1 in ((-0.105, -0.040), (-0.034, 0.034), (0.040, 0.105)):
        tube(bm, [Vector((0, y0, 0.385)), Vector((0, y1, 0.385))], [0.034, 0.034], 8, EIS,
             hint=(1, 0, 0))
    tube(bm, [Vector((0, -0.125, 0.385)), Vector((0, 0.125, 0.385))], [0.014, 0.014], 6, EIS,
         hint=(1, 0, 0))
    # lock below: two flanges and a bolt
    for sx in (1.0, -1.0):
        box(bm, (sx * 0.024, 0.0, -0.405), (0.034, 0.15, 0.10), EIS, bevel=0.008)
        # chain rings left and right, each through an eye block
        box(bm, (sx * 0.392, 0.0, 0.0), (0.075, 0.075, 0.055), EIS, bevel=0.012)
        torus(bm, (sx * 0.468, 0.0, 0.0), 0.076, 0.021, 10, 5, EIS)
    tube(bm, [Vector((-0.075, 0, -0.415)), Vector((-0.055, 0, -0.415)), Vector((-0.054, 0, -0.415)),
              Vector((0.054, 0, -0.415)), Vector((0.055, 0, -0.415)), Vector((0.075, 0, -0.415))],
         [0.030, 0.030, 0.016, 0.016, 0.030, 0.030], 6, EIS, hint=(0, 1, 0))
    # rivets on the raised rims
    for i in range(8):
        a = TAU * (i + 0.25) / 8
        d = Vector((math.cos(a), 0, math.sin(a)))
        if abs(d.x) > 0.93 or abs(d.z) > 0.93:
            continue
        for yy in (-0.085, 0.085):
            tube(bm, [d * 0.360 + Vector((0, yy, 0)), d * 0.372 + Vector((0, yy, 0)),
                      d * 0.378 + Vector((0, yy, 0))], [0.012, 0.009, 0.0], 5, EIS,
                 hint=(0, 1, 0))
    return finish('Halsfessel', bm, sharp=30.0)


def build_kettenanker():
    bm = bmesh.new()
    stones = (((-0.37, 0.10, 0.13), (0.44, 0.42, 0.36), 0.30),
              ((0.38, 0.06, 0.11), (0.42, 0.46, 0.32), -0.22),
              ((0.02, 0.36, 0.15), (0.52, 0.34, 0.40), 0.10),
              ((-0.10, -0.40, 0.06), (0.36, 0.26, 0.22), 0.55),
              ((0.33, -0.36, 0.05), (0.24, 0.22, 0.18), -0.40),
              ((-0.50, -0.30, 0.03), (0.16, 0.14, 0.12), 0.9))
    for i, (c, s, rz) in enumerate(stones):
        box(bm, c, s, HOR, rot=Matrix.Rotation(rz, 3, 'Z') @ Matrix.Rotation(0.08 * (i - 2), 3, 'X'),
            bevel=0.035, seg=2, jitter=0.03, seed=float(i))
    # crossed stakes, hammered heads
    for sx, yy in ((1.0, 0.045), (-1.0, -0.045)):
        p0 = Vector((-0.47 * sx, yy, -0.06))
        p1 = Vector((0.43 * sx, yy, 0.95))
        d = (p1 - p0).normalized()
        tube(bm, [p0 - d * 0.10, p0, p0.lerp(p1, 0.5), p1 - d * 0.07, p1 - d * 0.05, p1,
                  p1 + d * 0.035],
             [0.0, 0.040, 0.050, 0.052, 0.070, 0.074, 0.050], 4, EIS, hint=(0, 1, 0))
        # iron band where the stake enters the stone
        q = p0.lerp(p1, 0.16)
        tube(bm, [q - d * 0.03, q + d * 0.03], [0.062, 0.062], 4, EIS, hint=(0, 1, 0))
    # the huge ring hanging under the crossing
    Mr = Matrix.Rotation(0.22, 3, 'Z') @ Matrix.Rotation(PI / 2, 3, 'Y')
    torus(bm, (0.0, -0.215, 0.305), 0.265, 0.042, 28, 8, EIS, M=Mr)
    # lashing: a small ring binding the crossing
    torus(bm, (0.0, 0.0, 0.475), 0.085, 0.022, 12, 5, EIS,
          M=Matrix.Rotation(PI / 2, 3, 'X'), squash=1.0)
    # wedges driven between the stones
    for i, (x, y, rz) in enumerate(((-0.16, 0.20, 0.5), (0.20, 0.22, -0.7), (0.12, -0.20, 2.2))):
        d = Vector((math.cos(rz) * 0.35, math.sin(rz) * 0.35, 1.0)).normalized()
        p = Vector((x, y, 0.02))
        tube(bm, [p - d * 0.12, p, p + d * 0.26, p + d * 0.29, p + d * 0.32],
             [0.0, 0.022, 0.030, 0.045, 0.034], 4, EIS, hint=(0, 1, 0))
    return finish('Kettenanker', bm, sharp=30.0)


# -------------------------------------------------------------------- build
def build():
    """Create all parts and return them as a list of mesh objects (each at
    the world origin, its origin lying exactly on its joint)."""
    return [
        build_koerper(), build_hals(), build_kopf(), build_kiefer(),
        build_schwanz(), build_schwanzspitze(),
        build_vorn_oben(), build_vorn_unten(), build_hinten_oben(), build_hinten_unten(),
        build_fluegel_arm(), build_fluegel_hand(),
        build_kettenglied(), build_halsfessel(), build_kettenanker(),
    ]


def layout_preview(objs, row_width=11.0, gap=0.6):
    """Spread the parts on the ground in rows; prints the triangle counts."""
    x = 0.0
    y = 0.0
    row_depth = 0.0
    for ob in objs:
        me = ob.data
        xs = [v.co.x for v in me.vertices]
        ys = [v.co.y for v in me.vertices]
        zs = [v.co.z for v in me.vertices]
        w = max(xs) - min(xs)
        d = max(ys) - min(ys)
        if x > 0.0 and x + w > row_width:
            x = 0.0
            y += row_depth + gap
            row_depth = 0.0
        ob.location = (x - min(xs), y - min(ys), -min(zs))
        x += w + gap
        row_depth = max(row_depth, d)
        me.calc_loop_triangles()
        tris = len(me.loop_triangles)
        print('%-22s %6d / %6d Dreiecke%s' % (ob.name, tris, BUDGET.get(ob.name, 0),
                                               '' if tris <= BUDGET.get(ob.name, tris) else '  !'))


if __name__ == '__main__':
    layout_preview(build())