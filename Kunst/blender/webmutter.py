import math

import bpy
import bmesh
from mathutils import Vector, Matrix, noise

# ----------------------------------------------------------------------------
#  THE WEAVER MOTHER  -  boss spider of shadow and black glass
#  Objects : Body, Abdomen, LegCoxa, LegFemur, LegTibia
#  Axes    : faces -Y, Z up, units = metres
#  Legs    : every leg part runs along +X from its origin joint, +Z = dorsal
#  Slots   : 0 'Panzer'  1 'Glut'  2 'Fleisch'
# ----------------------------------------------------------------------------

BODY_Z = 1.00                 # height of the cephalothorax centre above ground
WAIST_Y = 0.60                # waist joint, in Body space
LEN_COXA, LEN_FEMUR, LEN_TIBIA = 0.35, 1.50, 2.10
PARENT_HIERARCHY = True       # Body > Abdomen, Body > LegCoxa > LegFemur > LegTibia
PREVIEW_POSE = True           # pose the single leg at a hip socket (mesh data stays along +X)

M_PANZER, M_GLUT, M_FLEISCH = 0, 1, 2
OBJECT_NAMES = ("Body", "Abdomen", "LegCoxa", "LegFemur", "LegTibia")
SEED = Vector((11.3, 4.7, 23.1))
TAU = math.tau


# ------------------------------------------------------------------ math ----
def rnd(i, k=0.0):
    v = math.sin(i * 12.9898 + k * 78.233 + 1.2345) * 43758.5453
    return v - math.floor(v)


def smoothstep(a, b, x):
    if a == b:
        return 0.0 if x < a else 1.0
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


def crack_distance(p, scale):
    """Warped Voronoi: (rough distance to the nearest cell wall in m, id of the cell)."""
    q = p * scale
    warp = Vector((fbm(q * 1.7, 2), fbm(q * 1.7 + Vector((5.2, 1.3, 8.1)), 2),
                   fbm(q * 1.7 + Vector((2.7, 9.4, 3.3)), 2)))
    dist, _pts = noise.voronoi(q + warp * 0.35 + SEED)
    c = _pts[0]
    return (dist[1] - dist[0]) / scale, (round(c.x, 3), round(c.y, 3), round(c.z, 3))


# -------------------------------------------------------------- building ----
def loft(bm, rings, mats=None, pole0=None, pole1=None, mat0=None, mat1=None):
    """Skin a list of equally sized point rings, closing both ends with a pole."""
    n = len(rings[0])
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    for i in range(len(vr) - 1):
        m = mats[i] if mats else M_PANZER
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
            f.material_index = M_PANZER if m is None else m
            f.smooth = True


def section(axis, a, cu, cz, ru, zu, zd, n, e=1.0, ridge=0.0):
    """Super-elliptic cross section perpendicular to 'X' or 'Y' at position a."""
    pts = []
    for j in range(n):
        ang = TAU * j / n
        c, s = math.cos(ang), math.sin(ang)
        u = ru * math.copysign(abs(c) ** e, c)
        w = (zu if s >= 0.0 else zd) * math.copysign(abs(s) ** e, s)
        if ridge and s > 0.0:
            u *= 1.0 - ridge * s * s          # pinch the top into a keel
        if axis == 'Y':
            pts.append(Vector((cu + u, a, cz + w)))
        else:
            pts.append(Vector((a, cu + u, cz + w)))
    return pts


def tube(bm, pts, radii, n=8, mat=M_PANZER, flat=1.0, pole0=None, pole1=None):
    """Sweep a (flattened) circle along a poly-line using parallel transport."""
    rings, nrm = [], None
    last = len(pts) - 1
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, last)] - pts[max(i - 1, 0)]).normalized()
        if nrm is None:
            up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            nrm = up
        nrm = (nrm - t * nrm.dot(t)).normalized()
        bi = t.cross(nrm)
        r = radii[i]
        rings.append([p + (nrm * math.cos(TAU * j / n) +
                           bi * (math.sin(TAU * j / n) * flat)) * r for j in range(n)])
    loft(bm, rings, [mat] * last, pole0, pole1, mat, mat)


def spike(bm, base, direction, length, radius, bend=Vector(), n=6, steps=5,
          mat=M_PANZER, flat=1.0):
    """Curved, tapering thorn. 'bend' is added quadratically along the length."""
    d = direction.normalized()
    base = base - d * radius * 0.6            # sink the root into the host
    length += radius * 0.6

    def at(t):
        return base + d * (length * t) + bend * (length * t * t)

    ts = [0.92 * i / steps for i in range(steps + 1)]
    pts = [at(t) for t in ts]
    radii = [radius * (1.0 - t) ** 0.85 + 0.002 for t in ts]
    tube(bm, pts, radii, n, mat, flat, pole0=None, pole1=at(1.0))


def blob(bm, center, normal, r, squash=1.0, subdiv=2, mat=M_FLEISCH, lump=0.0):
    """Organic lump: displaced icosphere, flattened along 'normal'."""
    rot = normal.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    mtx = Matrix.Translation(center) @ rot @ Matrix.Diagonal((1.0, 1.0, squash, 1.0))
    res = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r, matrix=mtx)
    faces = set()
    for v in res['verts']:
        if lump:
            out = (v.co - center).normalized()
            v.co += out * (fbm(v.co * (1.6 / r) * 0.35 + center, 3) * lump * r)
        faces.update(v.link_faces)
    for f in faces:
        f.material_index = mat
        f.smooth = True


def subdivided(bm, levels):
    """Catmull-Clark the bmesh through a throw-away modifier (baked, nothing left)."""
    me = bpy.data.meshes.new("_wm_tmp")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("_wm_tmp", me)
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
    """Append bmesh 'src' to 'dst' (material indices are kept) and free it."""
    me = bpy.data.meshes.new("_wm_tmp")
    src.to_mesh(me)
    src.free()
    dst.from_mesh(me)
    bpy.data.meshes.remove(me)


def weather(bm, amp, freq, crack_scale, crack_w, crack_depth, plate=0.0,
            patch_freq=0.0, patch_lo=0.0, patch_hi=0.1, extra=None):
    """Procedural sculpt pass: noise relief, raised shards and recessed glowing cracks.
    Cracks follow the walls of a warped Voronoi pattern; the vertices next to a wall are
    slid onto a constant offset (crack_w) so the glowing channel gets clean, even edges."""
    bm.normal_update()
    dist, cell, mask = {}, {}, {}
    for v in bm.verts:
        if any(f.material_index != M_PANZER for f in v.link_faces):
            cell[v] = None
            continue
        m = 1.0
        if patch_freq:
            m = smoothstep(patch_lo, patch_hi,
                           fbm(v.co * patch_freq + Vector((3.1, 7.7, 1.9)), 3))
        mask[v] = m
        dist[v], cid = crack_distance(v.co, crack_scale)
        cell[v] = cid if m > 0.5 else None

    # faces that straddle a cell wall become the crack
    crack_verts = set()
    for f in bm.faces:
        if f.material_index == M_PANZER:
            ids = {cell[v] for v in f.verts}
            if None not in ids and len(ids) > 1:
                f.material_index = M_GLUT
                crack_verts.update(f.verts)

    # slide the crack rim onto the iso-line  distance == crack_w  (one Newton step)
    eps = 0.003
    for v in crack_verts:
        n = v.normal
        t1 = n.orthogonal().normalized()
        t2 = n.cross(t1)
        c = dist[v]
        g = (t1 * (crack_distance(v.co + t1 * eps, crack_scale)[0] - c) +
             t2 * (crack_distance(v.co + t2 * eps, crack_scale)[0] - c)) / eps
        g2 = g.length_squared
        if g2 > 0.04:
            step = g * ((crack_w - c) / g2)
            limit = 0.85 * min(e.calc_length() for e in v.link_edges)
            if step.length > limit:
                step *= limit / step.length
            v.co += step
            dist[v] = crack_w

    for v in bm.verts:
        p = v.co.copy()
        if cell[v] is None and v not in mask:
            v.co += v.normal * (amp * 0.4 * fbm(p * freq * 1.5))
            continue
        c, m = dist[v], mask[v]
        d = amp * fbm(p * freq) + amp * 0.35 * fbm(p * freq * 4.1, 3)
        d += plate * m * (smoothstep(crack_w, crack_w * 6.0, c) - 0.5)
        if v in crack_verts:
            d -= crack_depth
        else:
            d -= crack_depth * m * (1.0 - smoothstep(crack_w, crack_w * 3.5, c))
        if extra:
            d += extra(p, v.normal)
        v.co += v.normal * d
    bmesh.ops.dissolve_degenerate(bm, dist=0.0015, edges=bm.edges[:])
    bm.normal_update()


def snap(bm, p):
    """Nearest hull vertex to p -> (position, normal)."""
    best = min(bm.verts, key=lambda v: (v.co - p).length_squared)
    return best.co.copy(), best.normal.copy()


# ------------------------------------------------------------- materials ----
def make_material(name, base, rough, metallic=0.0, emission=None, strength=0.0,
                  coat=0.0, sss=0.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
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
    put('IOR', 1.5)
    put('Coat Weight', coat)
    put('Coat Roughness', 0.04)
    put('Subsurface Weight', sss)
    put('Subsurface Radius', (0.6, 0.15, 0.3))
    if emission:
        put('Emission Color', (*emission, 1.0))
        put('Emission Strength', strength)
    mat.diffuse_color = (*(emission or base), 1.0)
    mat.roughness = rough
    mat.metallic = metallic
    return mat


def make_materials():
    return [
        make_material('Panzer', (0.010, 0.009, 0.016), 0.14, metallic=0.25, coat=1.0),
        make_material('Glut', (0.20, 0.02, 0.55), 0.35,
                      emission=(0.52, 0.10, 1.0), strength=14.0),
        make_material('Fleisch', (0.17, 0.035, 0.075), 0.42, sss=0.35),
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
            uv[li].uv = ((co[a] * 0.2 + 0.5) % 1.0, (co[b] * 0.2 + 0.5) % 1.0)


def smart_uv(objs):
    layer = bpy.context.view_layer
    try:
        if bpy.context.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')
    except Exception:
        pass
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
    for name in OBJECT_NAMES + ("_wm_tmp",):
        ob = bpy.data.objects.get(name)
        if ob:
            me = ob.data
            bpy.data.objects.remove(ob)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)
        me = bpy.data.meshes.get(name)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)


# ------------------------------------------------------------------ BODY ----
# (y, half width, height up, height down, centre z) from the waist to the snout
BODY_PROFILE = [
    (0.60, 0.13, 0.11, 0.10, 0.02),
    (0.52, 0.27, 0.20, 0.15, 0.02),
    (0.36, 0.50, 0.34, 0.21, 0.03),
    (0.12, 0.62, 0.43, 0.24, 0.04),
    (-0.14, 0.60, 0.41, 0.24, 0.03),
    (-0.36, 0.47, 0.35, 0.22, 0.02),
    (-0.50, 0.35, 0.31, 0.20, 0.03),     # neck
    (-0.62, 0.31, 0.35, 0.20, 0.06),     # crowned skull
    (-0.76, 0.29, 0.34, 0.19, 0.08),
    (-0.88, 0.25, 0.28, 0.17, 0.07),
    (-0.97, 0.18, 0.19, 0.14, 0.05),
    (-1.02, 0.10, 0.10, 0.09, 0.03),
]
LEG_YAWS = (-52.0, -18.0, 16.0, 50.0)     # right side, degrees about Z (0 = +X)
LEG_Y = (-0.30, -0.08, 0.15, 0.37)


def body_point(y, ang):
    """Analytic point on the un-sculpted body hull; ang measured from +X towards +Z."""
    prof = BODY_PROFILE
    for a, b in zip(prof, prof[1:]):
        if a[0] >= y >= b[0]:
            t = (a[0] - y) / (a[0] - b[0])
            rx, zu, zd, cz = (a[i] + (b[i] - a[i]) * t for i in range(1, 5))
            c, s = math.cos(ang), math.sin(ang)
            return Vector((rx * c, y, cz + (zu if s >= 0 else zd) * s))
    return Vector((0.0, y, 0.0))


def build_body(mats):
    n = 24
    hull = bmesh.new()
    rings = [section('Y', y, 0.0, cz, rx, zu, zd, n, e=0.88) for y, rx, zu, zd, cz in BODY_PROFILE]
    band_mats = [M_FLEISCH] + [M_PANZER] * (len(rings) - 2)
    loft(hull, rings, band_mats, pole0=Vector((0, WAIST_Y + 0.03, 0.02)),
         pole1=Vector((0, -1.05, 0.02)), mat0=M_FLEISCH, mat1=M_PANZER)
    hull = subdivided(hull, 2)

    def grooves(p, nrm):
        # radial furrows around the dorsal pit, plus a heavy brow over the eyes
        top = smoothstep(0.15, 0.7, nrm.z) * smoothstep(-0.50, -0.30, p.y)
        rad = math.hypot(p.x, p.y - 0.10)
        ang = math.atan2(p.x, p.y - 0.10)
        g = -0.022 * top * (1.0 - abs(math.sin(ang * 4.0))) ** 5 * smoothstep(0.03, 0.2, rad)
        g -= 0.03 * top * (1.0 - smoothstep(0.0, 0.07, rad))
        brow = smoothstep(-0.70, -0.82, p.y) * smoothstep(-1.0, -0.9, p.y)
        g += 0.035 * brow * smoothstep(0.25, 0.8, nrm.z)
        return g

    weather(hull, amp=0.030, freq=2.4, crack_scale=1.9, crack_w=0.009, crack_depth=0.016,
            plate=0.016, patch_freq=1.3, patch_lo=-0.10, patch_hi=0.02, extra=grooves)

    parts = bmesh.new()

    # crown: a fan of back-swept glass horns over the skull, plus a lower brow tier
    for k in range(-3, 4):
        co, nr = snap(hull, body_point(-0.64, math.radians(90.0 - 25.0 * k)))
        d = (nr + Vector((0.0, 0.35, 0.55))).normalized()
        length = 0.52 - 0.075 * abs(k) + 0.03 * rnd(k, 1)
        spike(parts, co, d, length, 0.055 - 0.004 * abs(k),
              bend=Vector((0.0, 0.42, -0.05)), n=6, steps=6, flat=0.7)
    for k in (-2, -1, 1, 2):
        co, nr = snap(hull, body_point(-0.80, math.radians(90.0 - 24.0 * k)))
        d = (nr + Vector((0.0, -0.1, 0.5))).normalized()
        spike(parts, co, d, 0.2, 0.034, bend=Vector((0.0, 0.35, 0.0)), n=5, steps=4)

    # eight eyes
    eyes = [((0.075, -1.01, 0.115), 0.058), ((0.165, -0.955, 0.19), 0.044),
            ((0.225, -0.885, 0.115), 0.034), ((0.115, -0.905, 0.285), 0.032)]
    for (x, y, z), r in eyes:
        for sx in (1.0, -1.0):
            co, nr = snap(hull, Vector((x * sx, y, z)))
            blob(parts, co + nr * r * 0.25, nr, r, squash=0.75, subdiv=2, mat=M_GLUT)

    # chelicerae with curved fangs, and pedipalps
    for sx in (1.0, -1.0):
        root = Vector((0.085 * sx, -0.90, -0.05))
        tipc = Vector((0.105 * sx, -1.03, -0.30))
        mid = (root + tipc) * 0.5 + Vector((0.02 * sx, -0.05, 0.0))
        tube(parts, [root, mid, tipc], [0.085, 0.082, 0.058], n=8)
        blob(parts, tipc, Vector((0, 0, 1)), 0.062, subdiv=2, mat=M_FLEISCH)
        spike(parts, tipc + Vector((0, 0, -0.02)), Vector((0.15 * sx, -0.45, -1.0)), 0.34, 0.046,
              bend=Vector((-0.38 * sx, 0.5, 0.1)), n=6, steps=6, flat=0.75)
        palp = [Vector((0.21 * sx, -0.84, -0.06)), Vector((0.27 * sx, -1.00, -0.10)),
                Vector((0.26 * sx, -1.08, -0.22)), Vector((0.22 * sx, -1.10, -0.36))]
        tube(parts, palp, [0.05, 0.045, 0.036, 0.012], n=6, pole1=Vector((0.20 * sx, -1.10, -0.43)))
        blob(parts, palp[1], Vector((0, 0, 1)), 0.05, subdiv=1, mat=M_FLEISCH)

    # hip sockets (soft joint membrane) and the positions handed to the animator
    sockets = []
    for side in (1.0, -1.0):
        for y, yaw in zip(LEG_Y, LEG_YAWS):
            co, nr = snap(hull, body_point(y, math.radians(-28.0)).reflect(Vector((1, 0, 0)))
                          if side < 0 else body_point(y, math.radians(-28.0)))
            blob(parts, co - nr * 0.02, nr, 0.15, squash=0.6, subdiv=2, lump=0.25)
            p = co + nr * 0.06
            sockets += [p.x, p.y, p.z, yaw if side > 0 else 180.0 - yaw]

    # thorns along the carapace rim and spine
    for sx in (1.0, -1.0):
        for i in range(5):
            y = 0.40 - 0.17 * i
            co, nr = snap(hull, Vector((sx, 1, 1)) * body_point(y, math.radians(38.0)))
            d = (nr + Vector((0.25 * sx, 0.5, 0.35))).normalized()
            spike(parts, co, d, 0.20 + 0.10 * rnd(i, 3), 0.04,
                  bend=Vector((0.0, 0.3, 0.1)), n=5, steps=4)
    for i in range(3):
        co, nr = snap(hull, body_point(0.38 - 0.2 * i, math.radians(90.0)))
        spike(parts, co, (nr + Vector((0, 0.6, 0.2))).normalized(), 0.24 + 0.05 * i, 0.045,
              bend=Vector((0, 0.3, 0.0)), n=5, steps=4, flat=0.6)

    merge(hull, parts)
    ob = finish("Body", hull, mats, Vector((0.0, 0.0, BODY_Z)))
    ob["leg_sockets"] = sockets            # 8 x (x, y, z, yaw_deg) in Body space
    ob["leg_lengths"] = [LEN_COXA, LEN_FEMUR, LEN_TIBIA]
    return ob


# --------------------------------------------------------------- ABDOMEN ----
# local space: origin = waist joint, the abdomen grows towards +Y
ABDOMEN_PROFILE = [
    (0.00, 0.13, 0.11, 0.10, 0.00),
    (0.08, 0.26, 0.23, 0.19, 0.02),
    (0.19, 0.47, 0.43, 0.32, 0.07),
    (0.34, 0.65, 0.59, 0.42, 0.13),
    (0.52, 0.77, 0.70, 0.48, 0.18),
    (0.70, 0.82, 0.75, 0.51, 0.20),
    (0.89, 0.80, 0.73, 0.50, 0.19),
    (1.05, 0.70, 0.65, 0.46, 0.15),
    (1.18, 0.54, 0.51, 0.38, 0.09),
    (1.28, 0.36, 0.34, 0.27, 0.03),
    (1.33, 0.18, 0.17, 0.15, -0.02),
]


def abdomen_point(y, ang):
    prof = ABDOMEN_PROFILE
    for a, b in zip(prof, prof[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            rx, zu, zd, cz = (a[i] + (b[i] - a[i]) * t for i in range(1, 5))
            c, s = math.cos(ang), math.sin(ang)
            return Vector((rx * c, y, cz + (zu if s >= 0 else zd) * s))
    return Vector((0.0, y, 0.0))


def build_abdomen(mats):
    n = 32
    hull = bmesh.new()
    rings = [section('Y', y, 0.0, cz, rx, zu, zd, n, e=0.93) for y, rx, zu, zd, cz in ABDOMEN_PROFILE]
    band_mats = [M_FLEISCH] + [M_PANZER] * (len(rings) - 2)
    loft(hull, rings, band_mats, pole0=Vector((0, -0.03, 0.0)),
         pole1=Vector((0, 1.36, -0.04)), mat0=M_FLEISCH, mat1=M_PANZER)
    hull = subdivided(hull, 2)

    def swell(p, nrm):
        # heavy lobes, as if the brood were pressing against the shell from inside
        return 0.05 * fbm(p * 1.5 + Vector((9.0, 2.0, 4.0)), 2) * smoothstep(0.1, 0.4, p.y)

    weather(hull, amp=0.028, freq=2.2, crack_scale=1.25, crack_w=0.013, crack_depth=0.03,
            plate=0.05, extra=swell)

    parts = bmesh.new()

    # dorsal crest and two flank rows of back-swept spines
    for i in range(8):
        y = 0.22 + 0.137 * i
        co, nr = snap(hull, abdomen_point(y, math.radians(90.0)))
        length = 0.34 + 0.30 * math.sin(math.pi * (i + 0.5) / 8.0) + 0.05 * rnd(i, 5)
        spike(parts, co, (nr + Vector((0, 0.25, 0.3))).normalized(), length, 0.065,
              bend=Vector((0.0, 0.5, -0.05)), n=6, steps=5, flat=0.6)
    for sx in (1.0, -1.0):
        for i in range(6):
            y = 0.32 + 0.155 * i
            ang = math.radians(48.0 + 8.0 * rnd(i, 7))
            co, nr = snap(hull, Vector((sx, 1, 1)) * abdomen_point(y, ang))
            length = 0.24 + 0.20 * math.sin(math.pi * (i + 0.5) / 6.0) + 0.05 * rnd(i, 9)
            spike(parts, co, (nr + Vector((0.1 * sx, 0.5, 0.1))).normalized(), length, 0.045,
                  bend=Vector((0.0, 0.4, 0.1)), n=5, steps=4)
        for i in range(4):
            co, nr = snap(hull, Vector((sx, 1, 1)) * abdomen_point(0.47 + 0.2 * i, math.radians(8.0)))
            spike(parts, co, (nr + Vector((0, 0.6, 0))).normalized(), 0.16 + 0.06 * rnd(i, 11),
                  0.036, bend=Vector((0, 0.3, 0.0)), n=5, steps=3)

    # egg sacs: clusters hanging from the lower flanks and the underside
    idx = 0
    for sx in (1.0, -1.0):
        for i in range(9):
            idx += 1
            y = 0.38 + 0.75 * (i + 0.6 * rnd(idx, 13)) / 9.0
            ang = math.radians(-18.0 - 60.0 * rnd(idx, 15))
            co, nr = snap(hull, Vector((sx, 1, 1)) * abdomen_point(y, ang))
            r = 0.10 + 0.075 * rnd(idx, 17)
            blob(parts, co + nr * r * 0.45, nr, r, squash=0.9, subdiv=3, lump=0.22)
            side = nr.cross(Vector((0, 1, 0))).normalized()
            for j in range(2):                         # small satellites
                off = (side * (rnd(idx, 19 + j) - 0.5) * 2.0 + Vector((0, rnd(idx, 23 + j) - 0.5, 0)) * 2.0)
                co2, nr2 = snap(hull, co + off.normalized() * r * 1.15)
                r2 = r * (0.42 + 0.2 * rnd(idx, 29 + j))
                blob(parts, co2 + nr2 * r2 * 0.4, nr2, r2, subdiv=2, lump=0.2)
    for i in range(5):                                 # brood under the belly
        co, nr = snap(hull, abdomen_point(0.42 + 0.18 * i, math.radians(-90.0 + 22.0 * (rnd(i, 31) - 0.5))))
        r = 0.11 + 0.05 * rnd(i, 33)
        blob(parts, co + nr * r * 0.5, nr, r, squash=1.1, subdiv=2, lump=0.2)

    # spinnerets
    for k in (-1, 0, 1):
        base = Vector((0.07 * k, 1.29, -0.09 - 0.03 * abs(k)))
        tube(parts, [base, base + Vector((0.02 * k, 0.09, -0.05)), base + Vector((0.03 * k, 0.15, -0.13))],
             [0.06, 0.05, 0.022], n=6, mat=M_FLEISCH,
             pole1=base + Vector((0.03 * k, 0.17, -0.19)))

    merge(hull, parts)
    return finish("Abdomen", hull, mats, Vector((0.0, WAIST_Y, BODY_Z + 0.02)))


# ------------------------------------------------------------------ LEGS ----
# (x, half width, height up, height down, material of the band that starts here)
COXA_PROFILE = [
    (-0.07, 0.075, 0.075, 0.075, M_FLEISCH),
    (0.00, 0.125, 0.125, 0.125, M_FLEISCH),
    (0.06, 0.120, 0.120, 0.120, M_FLEISCH),
    (0.09, 0.150, 0.165, 0.150, M_PANZER),
    (0.19, 0.148, 0.175, 0.140, M_PANZER),
    (0.28, 0.130, 0.150, 0.125, M_PANZER),
    (0.33, 0.095, 0.105, 0.095, M_PANZER),
]
FEMUR_PROFILE = [
    (-0.07, 0.070, 0.070, 0.070, M_FLEISCH),
    (0.00, 0.118, 0.118, 0.118, M_FLEISCH),
    (0.07, 0.110, 0.110, 0.110, M_FLEISCH),
    (0.11, 0.138, 0.165, 0.130, M_PANZER),
    (0.30, 0.130, 0.195, 0.120, M_PANZER),
    (0.60, 0.110, 0.155, 0.105, M_PANZER),
    (0.95, 0.095, 0.125, 0.090, M_PANZER),
    (1.25, 0.088, 0.110, 0.085, M_PANZER),
    (1.40, 0.108, 0.150, 0.098, M_PANZER),     # knee flare
    (1.47, 0.082, 0.098, 0.080, M_PANZER),
]
TIBIA_PROFILE = [
    (-0.06, 0.060, 0.060, 0.060, M_FLEISCH),
    (0.00, 0.100, 0.100, 0.100, M_FLEISCH),
    (0.06, 0.094, 0.094, 0.094, M_FLEISCH),
    (0.10, 0.116, 0.150, 0.114, M_PANZER),
    (0.30, 0.100, 0.172, 0.108, M_PANZER),
    (0.70, 0.080, 0.142, 0.090, M_PANZER),
    (1.10, 0.062, 0.112, 0.070, M_PANZER),
    (1.50, 0.045, 0.080, 0.050, M_PANZER),
    (1.80, 0.030, 0.050, 0.033, M_PANZER),
    (2.00, 0.014, 0.022, 0.015, M_PANZER),
]


def build_leg_part(name, mats, profile, length, arch, ridge, thorns):
    n = 16
    dense = []                                   # resample so the faces stay near-square
    for a, b in zip(profile, profile[1:]):
        k = max(1, round((b[0] - a[0]) / 0.055))
        for i in range(k):
            t = i / k
            dense.append(tuple(a[j] + (b[j] - a[j]) * t for j in range(4)) + (a[4],))
    dense.append(profile[-1])
    profile = dense

    def cz(x):                                   # arch that returns to the axis at both joints
        return arch * math.sin(math.pi * min(1.0, max(0.0, x / length)))

    hull = bmesh.new()
    rings = [section('X', x, 0.0, cz(x), ry, zu, zd, n, e=0.95,
                     ridge=ridge if m == M_PANZER else 0.0)
             for x, ry, zu, zd, m in profile]
    band = [p[4] for p in profile[:-1]]
    loft(hull, rings, band, pole0=Vector((profile[0][0] - 0.035, 0, 0)),
         pole1=Vector((length + (0.0 if name == "LegTibia" else 0.02), 0, 0)),
         mat0=M_FLEISCH, mat1=M_PANZER)
    hull = subdivided(hull, 1)
    if name == "LegTibia":                       # subdivision rounds the tip: restore exact length
        x0 = length - 0.4
        far = max(v.co.x for v in hull.verts)
        for v in hull.verts:
            if v.co.x > x0:
                v.co.x = x0 + (v.co.x - x0) * (length - x0) / (far - x0)
    weather(hull, amp=0.007, freq=7.0, crack_scale=4.0, crack_w=0.004, crack_depth=0.006,
            plate=0.006, patch_freq=1.6, patch_lo=0.0, patch_hi=0.10)

    parts = bmesh.new()
    for x, side, ln, rad in thorns:              # side: +1 dorsal, -1 ventral
        co, nr = snap(hull, Vector((x, 0.0, cz(x) + side * 0.3)))
        d = Vector((0.55, 0.0, side)).normalized()
        spike(parts, co, d, ln, rad, bend=Vector((0.35, 0.0, -0.15 * side)), n=5, steps=4, flat=0.6)
    merge(hull, parts)
    return finish(name, hull, mats, Vector())


def build_leg(mats):
    coxa = build_leg_part("LegCoxa", mats, COXA_PROFILE, LEN_COXA, 0.0, 0.15,
                          [(0.20, 1.0, 0.10, 0.035)])
    femur = build_leg_part("LegFemur", mats, FEMUR_PROFILE, LEN_FEMUR, 0.05, 0.40,
                           [(0.30, 1.0, 0.20, 0.040), (0.62, 1.0, 0.16, 0.034),
                            (0.95, 1.0, 0.13, 0.030), (1.38, 1.0, 0.22, 0.040),
                            (1.36, -1.0, 0.10, 0.028)])
    tibia = build_leg_part("LegTibia", mats, TIBIA_PROFILE, LEN_TIBIA, 0.07, 0.50,
                           [(0.28, 1.0, 0.24, 0.040), (0.60, 1.0, 0.19, 0.034),
                            (0.92, 1.0, 0.15, 0.028), (1.24, 1.0, 0.12, 0.022),
                            (1.52, 1.0, 0.09, 0.016), (0.45, -1.0, 0.11, 0.026),
                            (0.85, -1.0, 0.09, 0.022), (1.25, -1.0, 0.07, 0.016)])
    return coxa, femur, tibia


# ----------------------------------------------------------------- BUILD ----
def build():
    """Create the Weaver Mother and return [Body, Abdomen, LegCoxa, LegFemur, LegTibia]."""
    try:
        if bpy.context.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')
    except Exception:
        pass
    purge_previous()
    mats = make_materials()

    body = build_body(mats)
    abdomen = build_abdomen(mats)
    coxa, femur, tibia = build_leg(mats)
    objs = [body, abdomen, coxa, femur, tibia]

    # place the single leg at the second right-hand hip socket
    s = body["leg_sockets"]
    hip = Vector((s[4], s[5], s[6]))
    yaw = math.radians(s[7])
    lift, knee = math.radians(-36.0), math.radians(94.0)     # rotation about local Y

    if PARENT_HIERARCHY:
        abdomen.parent = body
        abdomen.location = Vector((0.0, WAIST_Y, 0.02))
        coxa.parent = body
        coxa.location = hip
        femur.parent = coxa
        femur.location = Vector((LEN_COXA, 0.0, 0.0))
        tibia.parent = femur
        tibia.location = Vector((LEN_FEMUR, 0.0, 0.0))
        if PREVIEW_POSE:
            coxa.rotation_euler = (0.0, 0.0, yaw)
            femur.rotation_euler = (0.0, lift, 0.0)
            tibia.rotation_euler = (0.0, knee, 0.0)
    else:
        base = body.location + hip
        if PREVIEW_POSE:
            m_c = Matrix.Translation(base) @ Matrix.Rotation(yaw, 4, 'Z')
            m_f = m_c @ Matrix.Translation((LEN_COXA, 0, 0)) @ Matrix.Rotation(lift, 4, 'Y')
            m_t = m_f @ Matrix.Translation((LEN_FEMUR, 0, 0)) @ Matrix.Rotation(knee, 4, 'Y')
            coxa.matrix_world, femur.matrix_world, tibia.matrix_world = m_c, m_f, m_t
        else:
            coxa.location = base
            femur.location = base + Vector((LEN_COXA, 0, 0))
            tibia.location = base + Vector((LEN_COXA + LEN_FEMUR, 0, 0))

    bpy.context.view_layer.update()
    smart_uv(objs)

    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = body

    total = 0
    for ob in objs:
        tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        total += tris
        print("%-9s %6d tris" % (ob.name, tris))
    print("Weaver Mother total: %d tris" % total)
    return objs


if __name__ == "__main__":
    build()