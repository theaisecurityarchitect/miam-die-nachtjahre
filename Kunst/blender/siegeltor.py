import math

import bpy
import bmesh
from mathutils import Vector, Matrix, noise

# ----------------------------------------------------------------------------
#  THE GREAT SEAL  -  elven seal gate, flame shrine and tree pillar
#  Objects : Siegeltor (6 m), Glutschrein (1.8 m), Saeule (5 m)
#  Axes    : front faces -Y, Z up, metres, every origin at ground centre
#  Slots   : 0 'Stein'  1 'Silber'  2 'Glut'
# ----------------------------------------------------------------------------

SPREAD = True                 # False: leave all three objects at the world origin
M_STEIN, M_SILBER, M_GLUT = 0, 1, 2
OBJECT_NAMES = ("Siegeltor", "Glutschrein", "Saeule")
SEED = Vector((3.7, 18.2, 6.4))
TAU = math.tau
UP = Vector((0.0, 0.0, 1.0))

# ring of the gate (stands in the XZ plane)
RING_CZ, RING_R = 3.06, 2.35          # centre height, centre-line radius
RING_A, RING_B = 0.34, 0.25           # half thickness radially / in depth
GAP_C, GAP_W = 64.3, 20.0             # the break: centre angle and width, degrees
SOCKET_ANGLES = [90.0 + 360.0 / 7.0 * j for j in range(7)]
STEP_H = 0.15


# ------------------------------------------------------------------ math ----
def rnd(i, k=0.0):
    v = math.sin(i * 12.9898 + k * 78.233 + 1.2345) * 43758.5453
    return v - math.floor(v)


def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def fbm(p, octaves=4):
    amp, freq, total, norm = 1.0, 1.0, 0.0, 0.0
    for _ in range(octaves):
        total += amp * noise.noise(p * freq + SEED)
        norm += amp
        amp *= 0.5
        freq *= 2.03
    return total / norm


def bezier(p0, p1, p2, p3, n):
    pts = []
    for i in range(n + 1):
        t = i / n
        s = 1.0 - t
        pts.append(p0 * (s * s * s) + p1 * (3 * s * s * t) + p2 * (3 * s * t * t) + p3 * (t * t * t))
    return pts


def leaf_profile(t):
    """0 at both ends, 1 at the widest point (t ~ 0.42)."""
    t = min(1.0, max(0.0, t))
    return (t ** 0.5) * ((1.0 - t) ** 0.7) / 0.442


# -------------------------------------------------------------- building ----
def loft(bm, rings, mats=None, pole0=None, pole1=None, mat0=None, mat1=None):
    """Skin a list of equally sized point rings, closing both ends with a pole."""
    n = len(rings[0])
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    for i in range(len(vr) - 1):
        m = mats[i] if mats else M_STEIN
        for j in range(n):
            k = (j + 1) % n
            f = bm.faces.new((vr[i][j], vr[i][k], vr[i + 1][k], vr[i + 1][j]))
            f.material_index = m
            f.smooth = True
    for ring, pole, m in ((vr[0], pole0, mat0), (vr[-1], pole1, mat1)):
        if pole is None:
            pole = sum((v.co for v in ring), Vector()) / n
        pv = bm.verts.new(pole)
        for j in range(n):
            f = bm.faces.new((pv, ring[j], ring[(j + 1) % n]))
            f.material_index = M_STEIN if m is None else m
            f.smooth = True


def tube(bm, pts, radii, n=8, mat=M_STEIN, flat=1.0, hint=None, pole0=None, pole1=None):
    """Sweep a circle along a poly-line (parallel transport). The section is 'radii' wide
    along 'hint' and radii*flat thick across it, which turns a tube into a blade or leaf."""
    rings, nrm = [], hint
    last = len(pts) - 1
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, last)] - pts[max(i - 1, 0)]).normalized()
        if nrm is None:
            nrm = UP if abs(t.z) < 0.9 else Vector((1, 0, 0))
        nrm = nrm - t * nrm.dot(t)
        if nrm.length < 1e-5:
            nrm = t.orthogonal()
        nrm.normalize()
        bi = t.cross(nrm)
        r = radii[i]
        rings.append([p + (nrm * math.cos(TAU * j / n) +
                           bi * (math.sin(TAU * j / n) * flat)) * r for j in range(n)])
    loft(bm, rings, [mat] * last, pole0, pole1, mat, mat)


def lathe(bm, origin, axis, profile, n=24, mats=None, pole0=None, pole1=None, wave=None):
    """Revolve (radius, height) pairs around 'axis'. Poles are heights on the axis."""
    q = axis.normalized().to_track_quat('Z', 'Y')
    rings = []
    for r, h in profile:
        ring = []
        for j in range(n):
            a = TAU * j / n
            rr = r * (wave(a) if wave else 1.0)
            ring.append(origin + q @ Vector((rr * math.cos(a), rr * math.sin(a), h)))
        rings.append(ring)
    m0 = mats[0] if mats else M_STEIN
    m1 = mats[-1] if mats else M_STEIN
    loft(bm, rings, mats,
         None if pole0 is None else origin + q @ Vector((0, 0, pole0)),
         None if pole1 is None else origin + q @ Vector((0, 0, pole1)), m0, m1)


def leaf(bm, base, direction, side, length, width, curl=Vector(), n=8, steps=9,
         mat=M_STEIN, thick=0.2):
    """Curling leaf blade: wide along 'side', pointed at the tip."""
    d = direction.normalized()
    base = base - d * (0.08 * length)

    def at(t):
        return base + d * (length * t) + curl * (length * t * t)

    ts = [0.96 * i / steps for i in range(steps + 1)]
    pts = [at(t) for t in ts]
    radii = [width * 0.5 * max(0.22 * (1.0 - t), leaf_profile(0.06 + 0.94 * t)) + 0.003 for t in ts]
    tube(bm, pts, radii, n, mat, flat=thick, hint=side, pole1=at(1.0))


def blob(bm, center, normal, r, squash=1.0, subdiv=2, mat=M_STEIN, lump=0.0, smooth=True):
    """Displaced icosphere, flattened along 'normal'."""
    rot = normal.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    mtx = Matrix.Translation(center) @ rot @ Matrix.Diagonal((1.0, 1.0, squash, 1.0))
    res = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r, matrix=mtx)
    faces = set()
    for v in res['verts']:
        if lump:
            out = (v.co - center).normalized()
            v.co += out * (fbm(v.co * (0.56 / r) + center, 3) * lump * r)
        faces.update(v.link_faces)
    for f in faces:
        f.material_index = mat
        f.smooth = smooth


def subdivided(bm, levels):
    """Catmull-Clark the bmesh through a throw-away modifier (baked, nothing left)."""
    me = bpy.data.meshes.new("_gs_tmp")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("_gs_tmp", me)
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new("Subdiv", 'SUBSURF')
    mod.levels = levels
    mod.render_levels = levels
    deps = bpy.context.evaluated_depsgraph_get()
    deps.update()
    baked = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    out = bmesh.new()
    out.from_mesh(baked)
    bmesh.ops.recalc_face_normals(out, faces=out.faces[:])
    out.normal_update()
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    bpy.data.meshes.remove(baked)
    return out


def merge(dst, src):
    """Append bmesh 'src' to 'dst' (materials and sharp edges are kept) and free it."""
    me = bpy.data.meshes.new("_gs_tmp")
    src.to_mesh(me)
    src.free()
    dst.from_mesh(me)
    bpy.data.meshes.remove(me)


def roughen(bm, amp, freq, stretch=Vector((1.0, 1.0, 1.0)), fine=0.35):
    """Procedural stone / bark relief on the stone faces (displacement along normals)."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    for v in bm.verts:
        if all(f.material_index == M_STEIN for f in v.link_faces):
            p = Vector((v.co.x * stretch.x, v.co.y * stretch.y, v.co.z * stretch.z))
            v.co += v.normal * (amp * (fbm(p * freq) + fine * fbm(p * freq * 4.3, 3)))
    bm.normal_update()


def sharpen(bm, degrees=35.0):
    """Keep carved edges crisp under smooth shading."""
    limit = math.radians(degrees)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > limit:
            e.smooth = False


# ------------------------------------------------------------- materials ----
def make_material(name, base, rough, metallic=0.0, emission=None, strength=0.0):
    mat = bpy.data.materials.get(name)
    if mat is not None:                       # shared with other assets: leave it untouched
        return mat
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.location = (300, 0)
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    def put(key, value):
        if key in bsdf.inputs:
            bsdf.inputs[key].default_value = value

    put('Base Color', (*base, 1.0))
    put('Roughness', rough)
    put('Metallic', metallic)
    if emission:
        put('Emission Color', (*emission, 1.0))
        put('Emission Strength', strength)
    mat.diffuse_color = (*(emission or base), 1.0)
    mat.roughness = rough
    mat.metallic = metallic
    return mat


def make_materials():
    return [
        make_material('Stein', (0.74, 0.72, 0.66), 0.72),
        make_material('Silber', (0.88, 0.89, 0.92), 0.22, metallic=1.0),
        make_material('Glut', (0.20, 0.02, 0.55), 0.35,
                      emission=(0.52, 0.10, 1.0), strength=14.0),
    ]


# -------------------------------------------------------------- finishing ---
def finish(name, bm, mats, location):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    me.uv_layers.new(name="UVMap")
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = location
    return ob


def box_uv(me):
    """Fallback unwrap (only used if the smart-project operator is unavailable)."""
    uv = me.uv_layers.active.data
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = ((co[a] * 0.12 + 0.5) % 1.0, (co[b] * 0.12 + 0.5) % 1.0)


def smart_uv(objs):
    layer = bpy.context.view_layer
    for ob in objs:
        try:
            for o in layer.objects:
                o.select_set(False)
            ob.select_set(True)
            layer.objects.active = ob
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.004)
            bpy.ops.object.mode_set(mode='OBJECT')
        except Exception:
            try:
                bpy.ops.object.mode_set(mode='OBJECT')
            except Exception:
                pass
            box_uv(ob.data)


def purge_previous():
    for name in OBJECT_NAMES + ("_gs_tmp",):
        ob = bpy.data.objects.get(name)
        if ob:
            me = ob.data
            bpy.data.objects.remove(ob)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)
        me = bpy.data.meshes.get(name)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)


# ============================================================ SIEGELTOR =====
def ring_frame(deg):
    a = math.radians(deg)
    er = Vector((math.cos(a), 0.0, math.sin(a)))
    return Vector((0, 0, RING_CZ)) + er * RING_R, er, Vector((-math.sin(a), 0.0, math.cos(a)))


def ring_swell(deg):
    """The ring thickens into a boss around each of the seven sockets."""
    s = 1.0
    for sa in SOCKET_ANGLES:
        d = (deg - sa + 180.0) % 360.0 - 180.0
        s += 0.22 * math.exp(-(d / 7.0) ** 2)
    return s


def ring_point(deg, phi, lift=0.0):
    """Point on the carved ring. phi: 0 = outer rim, 90 deg = back (+Y), 180 = inner rim."""
    c, er, _t = ring_frame(deg)
    flute = 1.0 + (0.085 + 0.035 * math.sin(math.radians(deg) * 14.0)) * math.cos(4.0 * phi)
    s = ring_swell(deg) * flute
    return (c + er * ((RING_A * s + lift) * math.cos(phi)) +
            Vector((0, 1, 0)) * ((RING_B * s + lift) * math.sin(phi)))


def build_steps(bm):
    """Three curved, softly scalloped steps."""
    part = bmesh.new()
    sizes = [(3.9, 2.25), (3.35, 1.8), (2.8, 1.35)]
    n = 72
    for i, (rx, ry) in enumerate(sizes):
        z0, z1 = i * STEP_H - (0.0 if i == 0 else 0.03), (i + 1) * STEP_H

        def plan(z, grow):
            pts = []
            for j in range(n):
                a = TAU * j / n
                c, s = math.cos(a), math.sin(a)
                w = 1.0 + 0.012 * math.cos(a * 10.0)            # scalloped edge
                pts.append(Vector(((rx + grow) * w * math.copysign(abs(c) ** 0.82, c),
                                   (ry + grow) * w * math.copysign(abs(s) ** 0.82, s), z)))
            return pts

        loft(part, [plan(z0, 0.0), plan(z1 - 0.045, 0.0), plan(z1 - 0.012, -0.02), plan(z1, -0.06)])
    sharpen(part, 30.0)
    merge(bm, part)


def build_ring(bm):
    """The carved stone ring: an open, fluted loft with shattered ends."""
    a0 = GAP_C + GAP_W * 0.5
    span = 360.0 - GAP_W
    seg, nsec = 112, 14
    part = bmesh.new()
    rings = []
    for i in range(seg + 1):
        deg = a0 + span * i / seg
        rings.append([ring_point(deg, TAU * j / nsec) for j in range(nsec)])
    loft(part, rings)
    part = subdivided(part, 1)

    # shatter the two ends: slabs of stone break off along Voronoi cells
    for v in part.verts:
        rel = (math.degrees(math.atan2(v.co.z - RING_CZ, v.co.x)) - a0) % 360.0
        d0, d1 = rel, span - rel
        if rel > span:
            d0 = d1 = 0.0
            sign = -1.0 if rel > span + GAP_W * 0.5 else 1.0
        else:
            sign = -1.0 if d0 < d1 else 1.0
        d = min(d0, d1)
        if d < 7.0:
            fall = (1.0 - d / 7.0) ** 2
            _dist, cells = noise.voronoi(v.co * 3.2 + SEED)
            c = cells[0]
            chunk = rnd(c.x * 7.1 + c.y * 3.3, c.z)
            ang = math.radians(a0 + min(max(rel, 0.0), span) if rel <= span else
                               (a0 if sign < 0 else a0 + span))
            tan = Vector((-math.sin(ang), 0.0, math.cos(ang)))
            v.co += tan * (sign * fall * (0.30 * chunk - 0.10))
            v.co += v.normal * (-0.05 * fall * rnd(c.z * 5.0, c.x))
    for f in part.faces:
        ctr = f.calc_center_median()
        rel = (math.degrees(math.atan2(ctr.z - RING_CZ, ctr.x)) - a0) % 360.0
        if rel < 4.0 or rel > span - 4.0:
            f.smooth = False
    roughen(part, 0.012, 1.8)
    merge(bm, part)


def build_sockets(bm):
    """Seven stone-rimmed, silver-lipped cups on both faces of the ring."""
    part = bmesh.new()
    centres = []
    profile = [(0.275, -0.07), (0.275, 0.025), (0.240, 0.060), (0.215, 0.066),
               (0.190, 0.048), (0.150, 0.000), (0.085, -0.038)]
    mats = [M_STEIN, M_STEIN, M_SILBER, M_SILBER, M_GLUT, M_GLUT]
    for deg in SOCKET_ANGLES:
        for side in (-1.0, 1.0):
            p = ring_point(deg, side * math.pi * 0.5)
            p.y -= side * 0.015
            lathe(part, p, Vector((0, side, 0)), profile, n=20, mats=mats, pole0=-0.07, pole1=-0.048)
            if side < 0:
                centres += [p.x, p.y, p.z]
    merge(bm, part)
    return centres


def build_filigree(bm):
    """Two pairs of silver strands braided around the ring, crossing over and under."""
    part = bmesh.new()
    a0 = GAP_C + GAP_W * 0.5 + 3.0
    span = 360.0 - GAP_W - 6.0
    k, steps = 7.0, 270
    for strand, phase in ((1.0, 0.0), (-1.0, 0.0), (1.0, math.pi), (-1.0, math.pi)):
        pts, radii = [], []
        for i in range(steps + 1):
            u = i / steps
            deg = a0 + span * u
            wind = k * math.radians(deg - 90.0)
            lift = 0.035 + strand * 0.022 * math.cos(wind)       # over / under at the crossings
            pts.append(ring_point(deg, strand * wind + phase, lift))
            radii.append((0.021 if phase == 0.0 else 0.014) * min(1.0, 12.0 * u + 0.15, 12.0 * (1.0 - u) + 0.15))
        tube(part, pts, radii, n=4, mat=M_SILBER)

    # whiplash tendrils curling into the opening
    for i, (deg, sgn) in enumerate(((116.0, 1.0), (167.0, -1.0), (218.0, 1.0), (322.0, -1.0),
                                    (13.0, 1.0), (243.0, -1.0), (297.0, 1.0), (141.0, -1.0))):
        c, er, tan = ring_frame(deg)
        pos = ring_point(deg, math.pi, 0.01)
        pos.y = (-0.12 if i % 2 else 0.12)
        length = 1.25 + 0.5 * rnd(i, 2)
        n_pts = 46
        pts, radii = [], []
        for j in range(n_pts + 1):
            u = j / n_pts
            head = 1.45 - (6.6 + rnd(i, 4)) * u ** 1.55
            pts.append(pos.copy())
            radii.append(0.030 * (1.0 - u) ** 0.8 + 0.006)
            pos += (-er * math.cos(head) + tan * (sgn * math.sin(head))) * (length / n_pts)
        tube(part, pts, radii, n=5, mat=M_SILBER, hint=Vector((0, 1, 0)))
        blob(part, pts[-1], Vector((0, 1, 0)), 0.03, subdiv=1, mat=M_SILBER)
    merge(bm, part)


def build_buttresses(bm):
    """Root-like stone sweeps that carry the ring, leaves at its foot, a leaf crest."""
    part = bmesh.new()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            hit = ring_point(270.0 + sx * 62.0, 0.0, -0.1)
            p0 = Vector((sx * 3.00, sy * 0.50, 0.10))
            p1 = Vector((sx * 3.60, sy * 0.55, 1.00))
            p2 = Vector((sx * 3.05, sy * 0.20, 2.25))
            pts = bezier(p0, p1, p2, hit + Vector((0, sy * 0.08, 0)), 26)
            radii = [0.20 - 0.11 * (i / 26) + 0.04 * math.sin(math.pi * i / 26) for i in range(27)]
            tube(part, pts, radii, n=10, flat=0.8, hint=Vector((0, 1, 0)))
            # a small shoot that peels off and curls like a fiddlehead
            q0 = pts[11]
            shoot = bezier(q0, q0 + Vector((sx * 0.30, 0, 0.40)), q0 + Vector((sx * 0.62, 0, 0.30)),
                           q0 + Vector((sx * 0.46, 0, 0.02)), 16)
            tube(part, shoot, [0.075 * (1.0 - i / 16) ** 0.7 + 0.012 for i in range(17)], n=7)
            # leaves cradling the foot of the ring
            base = Vector((sx * 0.40, sy * 0.40, 0.42))
            leaf(part, base, Vector((sx, 0.0, 0.12)), UP, 1.25, 0.40,
                 curl=Vector((0.0, sy * 0.22, 0.30)), steps=10, thick=0.25)
    # crest of three leaves over the keystone socket
    for k in (-1, 0, 1):
        base = ring_point(90.0 - 7.5 * k, 0.0, -0.05)
        leaf(part, base, Vector((0.55 * k, 0.0, 1.0)), Vector((0, 1, 0)) if k else Vector((1, 0, 0)),
             0.21 - 0.05 * abs(k), 0.17, curl=Vector((0.25 * k, -0.2, 0.0)), steps=6, thick=0.3)
    roughen(part, 0.010, 2.2)
    merge(bm, part)


def build_shards(bm):
    """Broken pieces of the ring, drifting weightless in the gap."""
    part = bmesh.new()
    for i in range(11):
        deg = GAP_C + ((i + rnd(i, 1)) / 11.0 - 0.5) * (GAP_W + 2.0)
        c, er, tan = ring_frame(deg)
        size = 0.07 + 0.19 * rnd(i, 2) ** 1.6
        pos = (c + er * (0.25 * rnd(i, 3) + 0.55 * rnd(i, 4) ** 2 - 0.12) +
               Vector((0, 1, 0)) * ((rnd(i, 5) - 0.5) * 0.7) + tan * ((rnd(i, 6) - 0.5) * 0.2))
        axis = Vector((rnd(i, 7) - 0.5, rnd(i, 8) - 0.5, rnd(i, 9) - 0.5))
        rot = axis.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        mtx = Matrix.Translation(pos) @ rot @ Matrix.Diagonal(
            (0.6 + 0.7 * rnd(i, 10), 0.5 + 0.5 * rnd(i, 11), 1.0 + 0.8 * rnd(i, 12), 1.0))
        res = bmesh.ops.create_icosphere(part, subdivisions=1, radius=size, matrix=mtx)
        faces = set()
        for j, v in enumerate(res['verts']):
            v.co = pos + (v.co - pos) * (0.62 + 0.75 * rnd(i * 31 + j, 13))
            faces.update(v.link_faces)
        for f in faces:
            f.material_index = M_STEIN
            f.smooth = False
    merge(bm, part)


def build_gate(mats, location):
    bm = bmesh.new()
    build_steps(bm)
    build_ring(bm)
    sockets = build_sockets(bm)
    build_filigree(bm)
    build_buttresses(bm)
    build_shards(bm)
    ob = finish("Siegeltor", bm, mats, location)
    ob["sockets"] = sockets            # 7 x (x, y, z): front cup centres, cups open towards -Y
    ob["socket_radius"] = 0.19
    return ob


# ========================================================== GLUTSCHREIN =====
def bowl_section(s):
    """Leaf bowl at s in 0..1 (stalk end -> tip): (y, half width, rim z, depth, wall)."""
    prof = leaf_profile(0.05 + 0.92 * s)
    y = 0.42 - 0.98 * s
    w = 0.30 * prof + 0.012
    rim = 1.40 + 0.20 * s ** 2.4 + 0.05 * (1.0 - s) ** 2
    return y, w, rim, 0.17 * prof ** 0.8, 0.03 + 0.03 * prof


def build_shrine(mats, location):
    bm = bmesh.new()

    # foot
    part = bmesh.new()
    lathe(part, Vector(), UP, [(0.36, 0.0), (0.37, 0.035), (0.33, 0.065), (0.20, 0.085)],
          n=28, wave=lambda a: 1.0 + 0.05 * math.cos(a * 3.0))
    sharpen(part, 40.0)
    merge(bm, part)

    # three intertwined stems: roots at the foot, fingers cradling the bowl
    part = bmesh.new()

    def stem(j, t, extra=0.0):
        ang = TAU * j / 3.0 + math.radians(430.0) * t
        rho = 0.045 + 0.24 * (1.0 - t) ** 5 + 0.15 * t ** 5 + extra
        return Vector((rho * math.cos(ang), rho * math.sin(ang), 0.08 + 1.18 * t))

    for j in range(3):
        n_pts = 40
        pts = [stem(j, i / n_pts) for i in range(n_pts + 1)]
        radii = [0.048 - 0.016 * (i / n_pts) + 0.035 * (1.0 - i / n_pts) ** 7 for i in range(n_pts + 1)]
        tube(part, pts, radii, n=8)
    part = subdivided(part, 1)
    roughen(part, 0.006, 5.0, Vector((1, 1, 0.35)))
    merge(bm, part)

    # leaf-shaped bowl: lofted crescent sections, hollowed, with a midrib and a raised tip
    part = bmesh.new()
    m, nsec = 5, 17
    rings = []
    for i in range(nsec):
        y, w, rim, depth, wall = bowl_section(i / (nsec - 1))
        ring = []
        for q in range(m + 1):                                   # inner (upper) surface
            v = -1.0 + 2.0 * q / m
            ring.append(Vector((w * v, y, rim - depth * (1.0 - v * v) - 0.012 * math.exp(-(v * 5) ** 2))))
        for q in range(m - 1, 0, -1):                            # outer (lower) surface
            v = -1.0 + 2.0 * q / m
            ring.append(Vector((w * v * 0.96, y, rim - (depth + wall) * (1.0 - v * v) - 0.02)))
        rings.append(ring)
    y0, _w, rim0, _d, _t = bowl_section(0.0)
    y1, _w, rim1, _d, _t = bowl_section(1.0)
    loft(part, rings, pole0=Vector((0, y0 + 0.03, rim0 - 0.01)), pole1=Vector((0, y1 - 0.05, rim1 + 0.04)))
    part = subdivided(part, 2)
    roughen(part, 0.004, 6.0)
    merge(bm, part)

    # stalk of the leaf curling back down into the stems
    part = bmesh.new()
    stalk = bezier(Vector((0, 0.42, 1.43)), Vector((0, 0.62, 1.42)), Vector((0.05, 0.60, 1.18)),
                   Vector((0.04, 0.42, 1.20)), 14)
    tube(part, stalk, [0.035 - 0.022 * (i / 14) for i in range(15)], n=6)

    # silver: rim of the bowl, a strand winding against the stems, curls under the bowl
    for sx in (-1.0, 1.0):
        pts = []
        for i in range(33):
            y, w, rim, _d, _t = bowl_section(0.02 + 0.97 * i / 32)
            pts.append(Vector((sx * w * 0.97, y, rim + 0.004)))
        tube(part, pts, [0.013] * 33, n=5, mat=M_SILBER, pole1=pts[-1] + Vector((0, -0.03, 0.03)))
    for j in range(2):
        pts, radii = [], []
        for i in range(91):
            t = i / 90
            ang = TAU * j / 2.0 - math.radians(560.0) * t
            rho = 0.105 + 0.24 * (1.0 - t) ** 5 + 0.12 * t ** 6
            pts.append(Vector((rho * math.cos(ang), rho * math.sin(ang), 0.09 + 1.10 * t)))
            radii.append(0.011 * min(1.0, 0.3 + 10.0 * t, 0.3 + 10.0 * (1.0 - t)))
        tube(part, pts, radii, n=5, mat=M_SILBER)
    merge(bm, part)

    # the eternal flame: three licking tongues over a bed of embers
    part = bmesh.new()
    for base, tip, r, sway in ((Vector((0.0, -0.02, 1.26)), Vector((0.03, -0.03, 1.80)), 0.125, 0.05),
                               (Vector((0.07, 0.08, 1.27)), Vector((0.13, 0.12, 1.60)), 0.075, 0.03),
                               (Vector((-0.06, -0.14, 1.28)), Vector((-0.11, -0.20, 1.56)), 0.065, 0.03)):
        n_pts = 9
        pts, radii = [], []
        for i in range(n_pts + 1):
            t = 0.96 * i / n_pts
            wob = Vector((math.sin(t * 7.0 + r * 40.0), math.cos(t * 5.5 + r * 25.0), 0.0)) * (sway * t)
            pts.append(base.lerp(tip, t) + wob)
            radii.append(r * math.sin(math.pi * min(1.0, 0.12 + t) ** 0.55) ** 0.9 * (1.0 - 0.25 * t) + 0.004)
        tube(part, pts, radii, n=8, mat=M_GLUT, pole1=tip)
    part = subdivided(part, 1)
    for i in range(6):
        a = TAU * i / 6.0 + 0.4
        blob(part, Vector((0.10 * math.cos(a), -0.02 + 0.13 * math.sin(a), 1.265)), UP,
             0.045 + 0.02 * rnd(i, 40), squash=0.7, subdiv=1,
             mat=M_GLUT if i % 2 else M_STEIN, lump=0.3)
    merge(bm, part)

    ob = finish("Glutschrein", bm, mats, location)
    ob["flame_origin"] = [0.0, -0.02, 1.26]
    return ob


# =============================================================== SAEULE =====
def trunk_center(j, t):
    ang = TAU * j / 3.0 + math.radians(470.0) * t
    rho = 0.19 + 0.24 * (1.0 - t) ** 6 + 0.10 * smoothstep(0.86, 1.0, t)
    return Vector((rho * math.cos(ang), rho * math.sin(ang), 0.20 + 4.25 * t))


def trunk_radius(j, t):
    return 0.20 - 0.03 * t + 0.10 * (1.0 - t) ** 8 + 0.016 * math.sin(11.0 * t + 2.1 * j)


def build_pillar(mats, location):
    bm = bmesh.new()

    # plinth
    part = bmesh.new()
    lathe(part, Vector(), UP, [(0.66, 0.0), (0.66, 0.10), (0.60, 0.13), (0.58, 0.21), (0.50, 0.25)],
          n=36, wave=lambda a: 1.0 + 0.03 * math.cos(a * 6.0))
    sharpen(part, 30.0)
    merge(bm, part)

    # three trunks twisting around a hidden core, flaring into roots
    part = bmesh.new()
    tube(part, [Vector((0, 0, 0.2 + 0.43 * i)) for i in range(11)], [0.20] * 11, n=8)
    n_pts = 46
    for j in range(3):
        pts = [trunk_center(j, i / n_pts) for i in range(n_pts + 1)]
        radii = [trunk_radius(j, i / n_pts) for i in range(n_pts + 1)]
        tube(part, pts, radii, n=8)
    part = subdivided(part, 1)
    roughen(part, 0.034, 13.0, Vector((1.0, 1.0, 0.07)), fine=0.6)      # long bark furrows
    merge(bm, part)

    # silver: two bands hugging the trunks and a fine vine winding against the twist
    part = bmesh.new()
    for z, r in ((1.15, 0.445), (3.98, 0.375)):
        lathe(part, Vector((0, 0, z)), UP,
              [(r - 0.04, -0.05), (r + 0.008, -0.04), (r + 0.014, 0.0), (r + 0.008, 0.04), (r - 0.04, 0.05)],
              n=32, mats=[M_SILBER] * 4)
    for j in range(2):
        pts, radii = [], []
        for i in range(161):
            t = i / 160
            ang = TAU * j / 2.0 - math.radians(700.0) * t
            rho = 0.385 + 0.26 * (1.0 - t) ** 6 + 0.012 * math.sin(t * 40.0)
            pts.append(Vector((rho * math.cos(ang), rho * math.sin(ang), 0.30 + 3.85 * t)))
            radii.append(0.016 * min(1.0, 0.3 + 12.0 * t, 0.3 + 12.0 * (1.0 - t)))
        tube(part, pts, radii, n=5, mat=M_SILBER)
    merge(bm, part)

    # leaf capital: bell, two tiers of curling leaves, glowing buds, abacus
    part = bmesh.new()
    lathe(part, Vector(), UP, [(0.33, 4.22), (0.35, 4.40), (0.44, 4.66), (0.60, 4.80), (0.56, 4.86)], n=24)
    for tier, (count, z, r0, length, width, off) in enumerate(((8, 4.20, 0.30, 0.74, 0.40, 0.0),
                                                              (8, 4.42, 0.34, 0.56, 0.32, 0.5))):
        for i in range(count):
            a = TAU * (i + off) / count
            out = Vector((math.cos(a), math.sin(a), 0.0))
            side = Vector((-math.sin(a), math.cos(a), 0.0))
            leaf(part, out * r0 + Vector((0, 0, z)), out * 0.38 + UP, side, length, width,
                 curl=out * 0.62 - UP * (0.30 + 0.1 * tier), steps=9, thick=0.2)
    part = subdivided(part, 1)
    roughen(part, 0.008, 4.0)
    for i in range(8):
        a = TAU * (i + 0.5) / 8.0
        blob(part, Vector((0.50 * math.cos(a), 0.50 * math.sin(a), 4.60)),
             Vector((math.cos(a), math.sin(a), 0.4)), 0.05, squash=1.3, subdiv=2, mat=M_GLUT)
    merge(bm, part)

    part = bmesh.new()

    def slab(z, half):
        pts = []
        for j in range(40):
            a = TAU * j / 40
            c, s = math.cos(a), math.sin(a)
            pts.append(Vector((half * math.copysign(abs(c) ** 0.42, c),
                               half * math.copysign(abs(s) ** 0.42, s), z)))
        return pts

    loft(part, [slab(4.84, 0.60), slab(4.87, 0.70), slab(4.97, 0.70), slab(5.0, 0.67)])
    sharpen(part, 30.0)
    merge(bm, part)

    return finish("Saeule", bm, mats, location)


# ----------------------------------------------------------------- BUILD ----
def build():
    """Create the Great Seal set and return [Siegeltor, Glutschrein, Saeule]."""
    try:
        if bpy.context.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')
    except Exception:
        pass
    purge_previous()
    mats = make_materials()

    gate = build_gate(mats, Vector((0.0, 0.0, 0.0)))
    shrine = build_shrine(mats, Vector((5.5, -1.5, 0.0)) if SPREAD else Vector())
    pillar = build_pillar(mats, Vector((-5.5, -1.5, 0.0)) if SPREAD else Vector())
    objs = [gate, shrine, pillar]

    bpy.context.view_layer.update()
    smart_uv(objs)
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = gate

    for ob in objs:
        tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        print("%-12s %6d tris" % (ob.name, tris))
    return objs


if __name__ == "__main__":
    build()