"""Elbische Schmiede: modelliert Gewänder, Rüstungen und Waffen auf die Elbenkörper von Quaternius.
Maße in Metern, +z oben, -y vorn, T-Pose. Jede Fläche trägt Material-Nummer und Musterkoordinaten,
aus denen malen.py die Texturen macht."""
import bpy, bmesh, os, glob, math, random
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

Q = os.path.expanduser('~/Projekte/Miam/_downloads/quaternius/')
STOFF, STOFF2, SILBER, GOLD, LEDER, HOLZ, KETTE, KRISTALL, FEDER, DUNKEL, SACK, SEIL, FELL, EISEN, KNOCHEN = range(1, 16)
pi, sin, cos = math.pi, math.sin, math.cos
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def smooth(a, b, x): t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def leaf(t, peak=.35):
    return sin(t / peak * pi / 2) if t < peak else max(0, cos((t - peak) / (1 - peak) * pi / 2)) ** .85

def src(p):
    r = glob.glob(Q + p.replace('[', '[[]')); assert r, p; return r[0]

def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]

class Teil:
    """Sammelt Flächen mit Material, Musterkoordinaten (u, v, Randabstand) und Knochengewichten."""
    def richten(s, ab, ref):
        """Flächen ab Nummer ab nach außen drehen; ref liefert zu einem Punkt die Außenrichtung"""
        t = 0
        for f in s.f[ab:]:
            a, b, c = s.v[f[0]], s.v[f[1]], s.v[f[2]]; t += (b - a).cross(c - a).dot(ref((a + c) / 2))
        if t < 0:
            for k in range(ab, len(s.f)): s.f[k].reverse(); s.uv[k].reverse()
        return t < 0
    def __init__(s): s.v = []; s.f = []; s.m = []; s.uv = []; s.w = []; s.smooth = []; s.haut = []; s.innen = []
    def add(s, verts, faces, mat, uvs, weights, flat=False, haut=False, innen=False):
        n = len(s.v); s.v += [Vector(p) for p in verts]; s.w += weights
        for f in faces:
            s.f.append([i + n for i in f]); s.m.append(mat); s.uv.append([uvs[i] for i in f]); s.smooth.append(not flat); s.haut.append(haut); s.innen.append(innen)

class Figur:
    def __init__(s, weiblich, volk='Elf'):
        s.weib = weiblich; s.volk = volk; s.spinne = False
        name = volk + ('_Female' if weiblich else '_Male')
        obs = load(src('races/*/Exports/GLB*/' + name + '.glb') if volk != 'Mensch' else [f for f in glob.glob(Q + 'base/**/Superhero_%s_FullBody.gltf' % ('Female' if weiblich else 'Male'), recursive=True)][0])
        if volk == 'Mensch':
            for o in obs:
                if o.type == 'MESH' and 'uper' in o.name: o.name = 'Body'
            h = bpy.data.objects.new('Hair', bpy.data.meshes.new('Hair')); bpy.context.scene.collection.objects.link(h); h.parent = next(o for o in obs if o.type == 'ARMATURE'); m = h.modifiers.new('A', 'ARMATURE'); m.object = h.parent
        s.arm = next(o for o in obs if o.type == 'ARMATURE')
        for o in obs:
            if 'Icosphere' in o.name or 'Horns' in o.name: bpy.data.objects.remove(o)
        obs = [o for o in s.arm.children_recursive if o.type == 'MESH' and 'Eyebrow' not in o.name]; s.brauen = next((o for o in s.arm.children_recursive if 'Eyebrow' in o.name), None)
        s.body = next(o for o in obs if 'Body' in o.name); s.eyes = next(o for o in obs if 'Eyes' in o.name); s.hair = next(o for o in obs if 'Hair' in o.name)
        if volk == 'Mensch' or (volk == 'Elf' and not weiblich):
            f = [o for o in load(src('races/*/Exports/GLB*/Elf_Female.glb'))]; fa = next(o for o in f if o.type == 'ARMATURE'); fh = next(o for o in f if o.type == 'MESH' and 'Hair' in o.name); fb = next(o for o in f if o.type == 'MESH' and 'Body' in o.name)
            kopf = lambda o, a: [v.co for v in o.data.vertices if v.co.z > a.data.bones['Head'].head_local.z + .08 and abs(v.co.x) < .085]
            A, B = kopf(fb, fa), kopf(s.body, s.arm); box = lambda P: [(min(p[k] for p in P), max(p[k] for p in P)) for k in range(3)]; a, b = box(A), box(B); hz, nz = fa.data.bones['Head'].head_local.z + .08, s.arm.data.bones['Head'].head_local.z + .08
            sk = [(b[k][1] - b[k][0]) / (a[k][1] - a[k][0]) * 1.01 for k in (0, 1)] + [(b[2][1] - nz) / (a[2][1] - hz)]
            me = fh.data.copy()
            for v in me.vertices: v.co = Vector((v.co.x * sk[0], (v.co.y - (a[1][0] + a[1][1]) / 2) * sk[1] + (b[1][0] + b[1][1]) / 2, (v.co.z - hz) * sk[2] + nz))
            s.hair.data = me
            for o in f: bpy.data.objects.remove(o)
            s.hair.vertex_groups.clear(); g = s.hair.vertex_groups.new(name='Head'); g.add(range(len(me.vertices)), 1, 'REPLACE')
        if s.body.data.shape_keys: s.body.shape_key_clear()
        s.B = {b.name: b.head_local.copy() for b in s.arm.data.bones}
        me = s.body.data; names = [g.name for g in s.body.vertex_groups]
        s.bw = [{names[g.group]: g.weight for g in v.groups if g.weight > .01} for v in me.vertices]
        s.bv = [v.co.copy() for v in me.vertices]; s.bn = [v.normal.copy() for v in me.vertices]
        s.bf = [list(p.vertices) for p in me.polygons]
        s.dom = [max(w, key=w.get) if w else 'pelvis' for w in s.bw]
        s.kd = KDTree(len(s.bv)); [s.kd.insert(p, i) for i, p in enumerate(s.bv)]; s.kd.balance()
        core = lambda n: n.startswith(('pelvis', 'spine', 'neck', 'clavicle', 'thigh'))
        s.torso = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(core(s.dom[i]) for i in f)])
        s.all = BVHTree.FromPolygons(s.bv, s.bf)
        s.seite = {b: BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(s.dom[i].endswith('_' + b) for i in f)]) for b in 'lr'}
        s.teil = Teil()
        s.huelle = []; s.lagen = []
        s.taille = s.B['spine_01'].z - .02

    # ---- Gewichte ----
    def weights(s, p, only=None):
        acc = {}; 
        for co, i, d in s.kd.find_n(p, 6):
            k = 1 / (d + .01)
            for n, w in s.bw[i].items():
                if only and not n.startswith(only): continue
                acc[n] = acc.get(n, 0) + w * k
        t = sum(acc.values()) or 1
        return {n: w / t for n, w in sorted(acc.items(), key=lambda x: -x[1])[:4]} or {'pelvis': 1}
    def skirt_w(s, p):
        z = p.z; hip = s.B['thigh_l'].z; knee = s.B['calf_l'].z
        leg = smooth(hip + .02, hip - .22, z) * .94; calf = smooth(knee + .1, knee - .14, z) * .62
        l = smooth(-.13, .13, p.x)
        w = {'pelvis': 1 - leg, 'thigh_l': leg * l * (1 - calf), 'thigh_r': leg * (1 - l) * (1 - calf), 'calf_l': leg * l * calf, 'calf_r': leg * (1 - l) * calf}
        return {k: x for k, x in w.items() if x > .01}

    # ---- Bausteine ----
    def grid(s, f, nu, nv, mat, weight, closed=False, thick=0., su=1., sv=1., edge=None, rim=None, rim_r=.004, rim_sides='nvab'):
        """Fläche f(u,v). thick gibt der Platte Stärke nach innen, rim legt eine Goldkante um den Rand."""
        P = [[Vector(f(i / nu, j / nv)) for i in range(nu + (0 if closed else 1))] for j in range(nv + 1)]
        cols = len(P[0]); V = [p for r in P for p in r]
        idx = lambda i, j: j * cols + (i % cols)
        F = [[idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)] for j in range(nv) for i in range(nu)]
        def uv(i, j):
            u, v = i / nu * su, j / nv * sv
            d = [v, sv - v] + ([] if closed else [u, su - u])
            return (u, v, edge(i / nu, j / nv) if edge else min(d))
        UV = [uv(i, j) for j in range(nv + 1) for i in range(cols)]
        if closed: # Naht: letzte Spalte mit eigenen Koordinaten
            for j in range(nv + 1): V.append(P[j][0]); UV.append(uv(nu, j))
        W = [weight(p) for p in V]
        if closed or not thick: # um die Reihenmitte nach außen
            mid = [sum(q, Vector()) / len(q) for q in P]; ref = lambda p: p - min(mid, key=lambda m: (m - p).length_squared)
        elif s.arm:
            def ref(p): l, n, _, d = s.all.find_nearest(p); return n
        else: ref = lambda p: Vector((0, -1, 0)) if abs(p.x) + abs(p.z) > .2 else Vector((p.x, p.y - .001, 0))
        ab = len(s.teil.f); s.teil.add(V, F, mat, UV, W)
        probe = Teil(); probe.v = V; probe.f = [list(q) for q in F]; probe.uv = [[0] * 4 for _ in F]
        if probe.richten(0, ref): F = [q[::-1] for q in F]; dreh = True
        else: dreh = False
        if closed: # Musterkoordinaten der Nahtflächen berichtigen
            k = len(s.teil.uv) - len(F)
            for j in range(nv):
                q = k + j * nu + nu - 1; a = s.teil.uv[q]; s.teil.uv[q] = [a[0], (su, a[1][1], a[1][2]), (su, a[2][1], a[2][2]), a[3]]
        if dreh:
            for k in range(ab, len(s.teil.f)): s.teil.f[k].reverse(); s.teil.uv[k].reverse()
        if thick:
            N = [Vector() for _ in V]
            for q in F:
                n = (V[q[1]] - V[q[0]]).cross(V[q[3]] - V[q[0]]) + (V[q[3]] - V[q[2]]).cross(V[q[1]] - V[q[2]])
                for a in q: N[a] += n
            V2 = [p - n.normalized() * thick if n.length > 1e-12 else p for p, n in zip(V, N)]
            s.teil.add(V2, [q[::-1] for q in F], mat, [UV[q] for q in range(len(UV))], W, innen=True)
            if not closed:
                b = [idx(i, 0) for i in range(nu)] + [idx(nu, j) for j in range(nv)] + [idx(i, nv) for i in range(nu, 0, -1)] + [idx(0, j) for j in range(nv, 0, -1)]
                both = [V[a] for a in b] + [V2[a] for a in b]; n = len(b)
                s.teil.add(both, [([(k + 1) % n, k, k + n, (k + 1) % n + n] if not dreh else [k, (k + 1) % n, (k + 1) % n + n, k + n]) for k in range(n)], mat, [UV[a] for a in b] * 2, [W[a] for a in b] * 2)
        if rim:
            if closed:
                for j in ([0] if 'v' in rim_sides else []) + ([nv] if 'n' in rim_sides else []): s.cord([P[j][i] for i in range(cols)], rim_r, rim, weight, True)
            else:
                loop = [P[0][i] for i in range(nu + 1)] + [P[j][nu] for j in range(1, nv + 1)] + [P[nv][i] for i in range(nu - 1, -1, -1)] + [P[j][0] for j in range(nv - 1, 0, -1)]
                s.cord(loop, rim_r, rim, weight, True)
        return P

    def cord(s, pts, r, mat, weight, closed=False, seg=5, flat=1.):
        pts = [p for i, p in enumerate(pts) if i == 0 or (p - pts[i - 1]).length > 1e-4]
        if closed and (pts[0] - pts[-1]).length < 1e-4: pts.pop()
        n = len(pts)
        if n < 2: return
        rad = r if callable(r) else (lambda t: r)
        V, UV, W, up, L = [], [], [], None, 0
        for i, p in enumerate(pts):
            a = pts[(i - 1) % n] if closed or i > 0 else p; b = pts[(i + 1) % n] if closed or i < n - 1 else p
            d = (b - a).normalized() if (b - a).length > 1e-9 else Vector((0, 0, 1))
            if up is None: up = d.orthogonal().normalized()
            up = (up - d * up.dot(d)); up = up.normalized() if up.length > 1e-6 else d.orthogonal().normalized()
            sd = d.cross(up); w = weight(p)
            if i: L += (p - pts[i - 1]).length
            for k in range(seg):
                q = k / seg * 2 * pi; V.append(p + (up * cos(q) + sd * sin(q) * flat) * rad(i / max(1, n - 1))); UV.append((L, k / seg * .02, .1)); W.append(w)
        F = [[i * seg + k, i * seg + (k + 1) % seg, ((i + 1) % n) * seg + (k + 1) % seg, ((i + 1) % n) * seg + k] for i in range(n if closed else n - 1) for k in range(seg)]
        if not closed: F += [list(range(seg))[::-1], [(n - 1) * seg + k for k in range(seg)]]
        ab = len(s.teil.f); s.teil.add(V, F, mat, UV, W); s.teil.richten(ab, lambda p: p - min(pts, key=lambda m: (m - p).length_squared))

    def plate(s, f, nu, nv, weight, mat=SILBER, rim=GOLD, thick=.004, rim_r=.0035, vein=True, scale=.12):
        P = s.grid(f, nu, nv, mat, weight, thick=thick, su=scale, sv=scale * 1.6, rim=rim, rim_r=rim_r)
        if vein and rim: # erhabene Mittelrippe wie eine Blattader
            c = [Vector(f(.5, j / nv)) for j in range(nv + 1)]
            n = [((Vector(f(.55, clamp(j / nv, .02, .98))) - Vector(f(.45, clamp(j / nv, .02, .98)))).cross(Vector(f(.5, clamp(j / nv + .02, 0, 1))) - Vector(f(.5, clamp(j / nv - .02, 0, 1))))) for j in range(nv + 1)]
            s.cord([p + (m.normalized() * rim_r * .4 if m.length > 1e-12 else Vector()) for p, m in zip(c, n)], lambda t: rim_r * (1.1 - .8 * t), rim, weight)

    def skin_layer(s, test, off, it, mat, cut=(), subdiv=0, flare=None, rim=GOLD, rim_r=.004, relax=.6):
        """Stofflage aus der Haut selbst: gleiche Topologie, nach außen versetzt, geglättet, sauber beschnitten."""
        bm = bmesh.new(); lay = bm.verts.layers.int.new('i')
        used = {i for f in s.bf if all(test(i) for i in f) for i in f}; mp = {}
        for i in used: v = bm.verts.new(s.bv[i]); v[lay] = i; mp[i] = v
        for f in s.bf:
            if all(i in used and test(i) for i in f):
                try: bm.faces.new([mp[i] for i in f])
                except ValueError: pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        for co, no in cut:
            bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=co, plane_no=no, clear_outer=True)
        if subdiv: bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=subdiv, use_grid_fill=True, smooth=.3)
        bm.normal_update()
        for v in bm.verts: v.co += v.normal * off
        for _ in range(it):
            new = {}
            for v in bm.verts:
                if v.is_boundary:
                    nb = [e.other_vert(v).co for e in v.link_edges if e.is_boundary]
                else: nb = [e.other_vert(v).co for e in v.link_edges]
                new[v] = v.co.lerp(sum(nb, Vector()) / len(nb), relax * (.5 if v.is_boundary else 1)) if nb else v.co
            for v, c in new.items(): v.co = c
        # nie unter die Haut geraten
        for v in bm.verts:
            loc, n, _, d = s.all.find_nearest(v.co)
            if loc is not None and (v.co - loc).dot(n) < off * .8: v.co = loc + n * off * .8
            for lage in s.lagen:
                loc, n, _, d = lage.find_nearest(v.co, .05)
                if loc is not None and (v.co - loc).dot(n) < .006: v.co = loc + n * .006
        if flare:
            for v in bm.verts: v.co = flare(v.co.copy())
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.verts.index_update(); bm.verts.ensure_lookup_table()
        V = [v.co.copy() for v in bm.verts]; bnd = [v for v in bm.verts if v.is_boundary]
        kd = KDTree(max(1, len(bnd))); [kd.insert(v.co, v.index) for v in bnd]; kd.balance()
        UV = []
        for p in V:
            arm = abs(p.x) > s.B['upperarm_l'].x + .02
            u = math.atan2(p.z - 1.43, p.y - .05) * .06 if arm else math.atan2(p.x, -p.y) * .16
            UV.append((u, abs(p.x) if arm else p.z, kd.find(p)[2] if bnd else 1))
        W = [s.weights(p) for p in V]
        s.teil.add(V, [[v.index for v in f.verts] for f in bm.faces], mat, UV, W, haut=True)
        if rim: # Kordel entlang aller offenen Ränder
            todo = {e for e in bm.edges if e.is_boundary}
            while todo:
                e = todo.pop(); chain = [e.verts[0], e.verts[1]]
                while True:
                    nx = next((q for q in chain[-1].link_edges if q in todo), None)
                    if not nx: break
                    todo.discard(nx); chain.append(nx.other_vert(chain[-1]))
                closed = chain[0] is chain[-1]
                if len(chain) > 5: s.cord([v.co.copy() for v in chain], rim_r, rim, s.weights, closed)
        verts = V; faces = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); tr = BVHTree.FromPolygons(verts, faces); s.lagen.append(tr)
        return tr

    def radius(s, tree, z, a, cy=.0):
        d = Vector((sin(a), -cos(a), 0)); h = tree.ray_cast(Vector((0, cy, z)) + d * .8, -d)
        return (h[0], h[1]) if h[0] is not None else (None, None)

    # ---- Kleidungsstücke ----
    def oberteil(s, mat, off=.012, sleeve=1., vneck=.0, collar=None, armlen=None, flare=0., it=6, rim=GOLD, low=None):
        """Eng anliegendes Oberteil mit Ärmeln bis armlen (0..1 des Unterarms)"""
        ex = s.B['lowerarm_l'].x; hx = s.B['hand_l'].x; ux = s.B['upperarm_l'].x
        end = lerp(ux, hx, sleeve) if armlen is None else armlen
        top = s.B['neck_01'].z + .020 if collar is None else collar
        low = low if low is not None else s.taille - .014
        ok = lambda i: s.dom[i].startswith(('pelvis', 'spine', 'clavicle', 'upperarm', 'lowerarm', 'hand', 'neck', 'thigh')) and s.bv[i].z > low - .08
        ax = Vector((0, .06, 1.43 if not s.weib else s.B['lowerarm_l'].z))
        def fl(p):
            if flare and abs(p.x) > ex:
                k = smooth(ex, end, abs(p.x)) ** 1.5; q = Vector((p.x, s.B['lowerarm_l'].y, s.B['lowerarm_l'].z)); d = p - q
                d.z *= 1 + flare * k * (1.6 if d.z < 0 else .3); d.y *= 1 + flare * k * .5; return q + d
            return p
        cuts = [(Vector((0, 0, low)), Vector((0, 0, -1))), (Vector((end, 0, 0)), Vector((1, 0, 0))), (Vector((-end, 0, 0)), Vector((-1, 0, 0))), (Vector((0, .03, top)), Vector((0, -.45, 1)).normalized())]
        return s.skin_layer(ok, off, it, mat, cuts, subdiv=0, flare=fl, rim=rim)

    def rock(s, mat, saum, weite, off=.014, offen=0., spalt=0., falten=15, tiefe=.022, z0=None, rim=GOLD, saat=1, nu=112, nv=26, hinten=0., zacken=0.):
        """Rock oder Mantelschoß mit Faltenwurf. offen: Öffnungswinkel vorn oben, spalt: Zuwachs bis zum Saum."""
        rnd = random.Random(saat); ph = [rnd.uniform(0, 2 * pi) for _ in range(6)]; z0 = z0 or s.taille + .012
        hipz = s.B['thigh_l'].z
        def base(a, z):
            zz = max(z, hipz - .03); h, _ = s.radius(s.torso, zz, a); r = (h - Vector((0, 0, zz))).length if h is not None else .14
            e = 1 / math.sqrt((sin(a) / (.185 if not s.weib else .19)) ** 2 + (cos(a) / .135) ** 2) # Hülle um beide Beine
            return lerp(r, max(r, e), smooth(z0 - .01, hipz - .08, z))
        cache = {}
        def f(u, v):
            unten = saum + (zacken * (.5 + .5 * sin(u * 61 + ph[5]) * sin(u * 23 + ph[1])) + zacken * .9 * abs(sin(u * 97 + ph[2])) ** 6 if zacken else 0); z = lerp(z0, unten, v ** .9); half = offen + spalt * v
            a = lerp(half, 2 * pi - half, u) if offen or spalt else u * 2 * pi
            t = smooth(z0, saum, z); key = (round(a, 4), round(z, 4))
            if key not in cache: cache[key] = base(a, z)
            r = cache[key] + off
            k = smooth(.12, 1, v) ** 1.1
            fold = .5 + .5 * sin(a * falten + ph[0] + 1.3 * sin(a * 3 + ph[1]) + v * .8 * sin(a * 2 + ph[2]))
            fold = fold ** .7 + .25 * sin(a * falten * 2.1 + ph[3]) * v
            r += weite * k + tiefe * (fold - .5) * (.35 + 1.3 * k) * (1 if v > .02 else 0)
            return Vector((sin(a) * r, -cos(a) * r * lerp(1, 1.06, k), z + .006 * sin(a * falten + ph[4]) * k))
        L = z0 - saum
        s.huelle.append(lambda a, z: 0 if z > z0 or z < saum - .02 else base(a, z) + off + (weite * smooth(.12, 1, ((z0 - z) / L) ** (1 / .9)) ** 1.1 + tiefe * .9) * 1.06 + .012)
        s.grid(f, nu, nv, mat, s.skirt_w, closed=not (offen or spalt), su=1.7, sv=L, edge=(lambda u, v: min((1 - v) * L, (min(u, 1 - u) * 1.7) if (offen or spalt) else 9)), rim=rim, rim_r=.004, rim_sides='n')
        return f

    def guertel(s, z=None, breite=.045, mat=LEDER, schliesse=True, off=.026):
        z = z or s.taille + .005
        def f(u, v):
            a = u * 2 * pi; zz = z + (v - .5) * breite - .022 * math.exp(-min(a, 2 * pi - a) ** 2 * 6); h, _ = s.radius(s.torso, zz, a); d = Vector((sin(a), -cos(a), 0))
            return (h if h is not None else Vector((0, 0, zz)) + d * .14) + d * (off + .003 * sin(v * pi))
        s.grid(f, 64, 4, mat, lambda p: {'spine_01': .5, 'pelvis': .5}, closed=True, su=1., sv=breite, rim=GOLD, rim_r=.0035)
        if schliesse: # Blattschließe mit Kristall
            c = Vector(f(0, .5)) + Vector((0, -.006, 0)); w = lambda p: {'spine_01': .5, 'pelvis': .5}
            for sd in (-1, 1):
                s.plate(lambda u, v: c + Vector((sd * (.004 + v * .07), -.006 * sin(v * pi) * (1 - abs(u - .5)), (u - .5) * .05 * leaf(v))) , 4, 7, w, GOLD, GOLD, .003, .002, True)
            s.plate(lambda u, v: c + Vector(((u - .5) * .045 * leaf(v, .3), -.006 - .006 * sin(v * pi) * (1 - abs(u - .5)), .028 - v * .13)), 4, 8, w, GOLD, GOLD, .003, .002, True)
            s.stein(c + Vector((0, -.014, 0)), .012, w)

    def stein(s, c, r, w, mat=KRISTALL):
        s.grid(lambda u, v: c + Vector((sin(u * 2 * pi) * sin(v * pi) * r, -cos(v * pi) * r * .7, cos(u * 2 * pi) * sin(v * pi) * r * 1.35)), 8, 5, mat, w, closed=True)

    def stern(s, c, right, up, r, w, mat=GOLD, n=8, dick=.006):
        nrm = right.cross(up).normalized() * -1
        nrm = -nrm if s.arm and nrm.dot(s.all.find_nearest(c)[1]) < 0 else nrm
        if getattr(s, 'spinne', False): # Zeichen Loths
            for sd in (1, -1):
                for k in range(4): a = .5 + k * .62; s.cord([c + nrm * .003, c + (right * sd * sin(a) + up * cos(a)) * r * .5 + nrm * (dick + .008), c + (right * sd * sin(a + (.35 if k > 1 else -.35)) + up * cos(a + (.35 if k > 1 else -.35))) * r], lambda t: r * .055 * (1.2 - t), mat, w)
            for o, g in ((-.16, .20), (.10, .12)): s.stein(c + up * r * o + nrm * .006, r * g, w, mat)
            return
        for k in range(n):
            a = k * 2 * pi / n; L = r if k % 2 == 0 else r * .6; d = right * sin(a) + up * cos(a); q = right * cos(a) - up * sin(a)
            tip = c + d * L; sidea = c + d * L * .24 + q * r * .085; sideb = c + d * L * .24 - q * r * .085; mid = c + d * L * .22 + nrm * dick
            ab = len(s.teil.f); s.teil.add([c + nrm * dick * 1.2, sidea, tip, sideb, mid], [[0, 1, 4], [4, 1, 2], [4, 2, 3], [0, 4, 3]], mat, [(0, 0, .1)] * 5, [w(c)] * 5, True); s.teil.richten(ab, lambda p: nrm)

    def umhang(s, mat, laenge=1.18, breite=1., saat=3, auf=.036):
        ns = s.B['neck_01']; sh = s.B['upperarm_l'].x; rnd = random.Random(saat); ph = [rnd.uniform(0, 6) for _ in range(4)]
        top = ns.z + .005
        def f(u, v):
            x = (u - .5) * 2; fall = smooth(0, .16, v)
            ang = x * lerp(1.75, 1.15, smooth(0, .5, v)); w = lerp(.105, (sh + .055) * breite, smooth(0, .14, v)) + .07 * v
            px = sin(ang) * w; z = top - v ** 1.25 * laenge - .035 * abs(x) ** 2 * (1 - v)
            back = lerp(.075, .165, smooth(.02, .2, v)) + .05 * v
            y = .035 + cos(ang) * back
            k = smooth(.08, .9, v); fo = sin(x * 11 + ph[0] + sin(x * 3 + ph[1]) + v * .7); y += .026 * k * fo; px += .010 * k * cos(x * 11 + ph[2])
            p = Vector((px, y, z))
            if s.huelle and p.z < s.taille + .03:
                a = math.atan2(p.x, -p.y); R = max(h(a, p.z) for h in s.huelle); R = R + .012 + .010 * fo * k; c = p.xy.length; q = smooth(s.taille + .03, s.taille - .06, p.z)
                if c < R: e = lerp(c, R, q) / c; p.x *= e; p.y *= e
            if v < .5: # auf Schultern und Rücken aufliegen
                l, n, _, d = s.all.find_nearest(p)
                if l is not None and (p - l).dot(n) < auf: p = p + n * (auf - (p - l).dot(n)) * (1 - smooth(.35, .5, v))
            return p
        def w(p):
            k = smooth(top - .25, top - .75, p.z); a = s.weights(p, ('spine', 'clavicle', 'neck')) if k < 1 else {}
            o = {n: x * (1 - k) for n, x in a.items()}; o['pelvis'] = o.get('pelvis', 0) + k * .7; l = smooth(-.12, .12, p.x)
            o['thigh_l'] = k * .3 * l; o['thigh_r'] = k * .3 * (1 - l)
            return {n: x for n, x in sorted(o.items(), key=lambda q: -q[1])[:4] if x > .01}
        s.grid(f, 44, 26, mat, w, thick=.005, su=1.1, sv=laenge, rim=GOLD, rim_r=.004)
        # Schließen auf den Schlüsselbeinen, mit Kettchen verbunden
        pts = []
        for sd in (0, 1):
            p = Vector(f(sd, .03)); l, n, _, d = s.all.find_nearest(p); c = l + n * (auf + .002); ww = lambda q: {'spine_03': 1}
            s.stern(c + n * .006, Vector((1, 0, 0)), Vector((0, 0, 1)), .032, ww, GOLD); s.stein(c + Vector((0, -.010, 0)), .007, ww); pts.append(c)
        m = [pts[0].lerp(pts[1], t / 14) for t in range(15)]
        for t, p in enumerate(m):
            h = s.torso.ray_cast(Vector((p.x, -.6, p.z - .035 * sin(t / 14 * pi))), Vector((0, 1, 0)))[0]
            if h is not None: m[t] = Vector((p.x, h.y - .034, p.z - .035 * sin(t / 14 * pi)))
        s.cord(m, .003, GOLD, lambda q: {'spine_03': 1})

    # ---- Rüstung ----
    def schuppen(s, tree, z0, z1, reihen, spalten, w=None, groesse=.075, wf=None, a0=0., a1=2 * pi, mat=SILBER, cone=0.):
        """Einzelne Blattplättchen in versetzten Reihen, jedes mit Mittelgrat und starr an seine Stelle gebunden."""
        for r in range(reihen):
            z = lerp(z0, z1, r / max(1, reihen - 1))
            for c in range(spalten):
                a = a0 + (a1 - a0) * (c + (.5 if r % 2 else 0)) / spalten
                if a > a1 + 1e-6: continue
                h, n = s.radius(tree, z, a)
                if h is None: continue
                n = Vector((n.x, n.y, n.z * .3)).normalized(); n = n if n.dot(Vector((sin(a), -cos(a), 0))) > 0 else -n
                sd = Vector((0, 0, 1)).cross(n).normalized(); dn = sd.cross(n).normalized(); dn = dn if dn.z < 0 else -dn
                hw = (h.xy.length * 2 * pi / spalten) * .56; L = groesse
                o = h + n * .007; pts = []
                prof = [(0, .75), (.35, 1), (.62, .82), (.84, .42), (1, 0)]
                V, UV = [], []
                for t, k in prof:
                    lift = n * (.002 + .012 * t)
                    for q in (-1, 0, 1): V.append(o + dn * (t * L) + sd * (q * hw * k) + lift + n * (.0055 * (1 - abs(q)) * (1 - t * .3))); UV.append((q * k * .5 + .5, t, min((1 - abs(q)) * k, 1 - t) * .04))
                F = [[i * 3 + q, i * 3 + q + 1, i * 3 + q + 4, i * 3 + q + 3] for i in range(4) for q in (0, 1)]
                W = (wf(h) if wf else s.weights(h)); ab = len(s.teil.f); s.teil.add(V, F, mat, UV, [W] * len(V)); s.teil.richten(ab, lambda p, n=n: n)

    def schulter(s, lagen=3, mat=SILBER, rim=GOLD, g=1.):
        for sd, b in ((1, 'l'), (-1, 'r')):
            j = s.B['upperarm_' + b]; r0 = .088 if not s.weib else .072
            for k in reversed(range(lagen)):
                L = (.215 - .02 * k) * g; W = (1.05 - .1 * k); r = (r0 + .034 - .008 * k) * g
                def f(u, v, k=k, L=L, W=W, r=r):
                    x = (u - .5) * 2; t = lerp(-.20, 1, v); wd = leaf(clamp(lerp(.16, 1, v)), .4)
                    ph = x * 1.35 * W * wd; along = -.065 + .035 * k + v * L; lift = .012 + .014 * (1 - k / 3) + .02 * sin(v * pi) - .035 * (1 - v) ** 2
                    flick = .03 * v ** 3 # Spitze schwingt nach außen
                    return Vector((sd * (abs(j.x) + along), j.y - .01 + sin(ph) * (r + lift), j.z + cos(ph) * (r + lift + flick) - .012 - .05 * max(0, v - .55)))
                fm = f if sd > 0 else (lambda u, v, f=f: f(1 - u, v))
                s.plate(fm, 10, 9, lambda p, b=b: {'upperarm_' + b: .55, 'clavicle_' + b: .45}, mat, rim, .005, .0042)

    def armschiene(s, mat=SILBER, rim=GOLD):
        for sd, b in ((1, 'l'), (-1, 'r')):
            e = s.B['lowerarm_' + b]; h = s.B['hand_' + b]; x0, x1 = abs(e.x) + .035, abs(h.x) - .012
            def ring(x, ph, off, b=b, sd=sd, e=e, h=h):
                c = Vector((sd * x, e.y + (h.y - e.y) * (x - abs(e.x)) / (abs(h.x) - abs(e.x)), e.z)); d = Vector((0, sin(ph), cos(ph))); hit = s.seite[b].ray_cast(c + d * .16, -d)[0]
                return (hit if hit is not None else c + d * .035) + d * off
            w = lambda p, b=b: {'lowerarm_' + b: 1}
            f = lambda u, v: ring(lerp(x0, x1, v), (u if sd > 0 else 1 - u) * 2 * pi, .012 + .004 * cos(v * pi) ** 2)
            s.grid(f, 20, 6, LEDER if mat == LEDER else DUNKEL, w, closed=True, su=.3, sv=.2, rim=rim, rim_r=.0035)
            for k, (o, wd) in enumerate(((0, 1.25), (pi, .8))): # große Außenplatte, kleine Innenplatte, Spitze über den Ellbogen
                def g(u, v, o=o, wd=wd, k=k):
                    x = (u - .5) * 2; vv = lerp(-.38 if k == 0 else 0, .97, v); xx = lerp(x0, x1, vv)
                    p = ring(max(xx, x0), o + x * wd * leaf(clamp(lerp(.05, .8, v)), .5) * (1 if sd > 0 else -1), .019 + .006 * (1 - abs(x)))
                    if xx < x0: p.x = sd * xx; p.z += .10 * (x0 - xx)
                    return p
                s.plate(g, 8, 10, w, mat, rim, .003, .003)

    def beinschiene(s, mat=SILBER, rim=GOLD):
        merk = {}
        def mitte(b, z): # Mitte des Beinquerschnitts, über die Höhe geglättet
            k = (b, round(z, 3))
            if k not in merk:
                w = .03; P = []
                while len(P) < 14: w += .01; P = [p for i, p in enumerate(s.bv) if s.dom[i] in ('calf_' + b, 'thigh_' + b, 'foot_' + b) and abs(p.z - z) < w]
                merk[k] = Vector(((min(p.x for p in P) + max(p.x for p in P)) / 2, (min(p.y for p in P) + max(p.y for p in P)) / 2, z))
            return merk[k].copy()
        for sd, b in ((1, 'l'), (-1, 'r')):
            kn = s.B['calf_' + b]; ft = s.B['foot_' + b]
            def ring(z, a, off, b=b, kn=kn, ft=ft):
                q = clamp((z - ft.z) / (kn.z - ft.z)); c = mitte(b, z); d = Vector((sin(a), -cos(a), 0)); hit = s.seite[b].ray_cast(c + d * .2, -d)[0]
                return (hit if hit is not None and (hit - c).length < .14 else c + d * .06) + d * off
            w = lambda p, b=b: {'calf_' + b: 1}
            s.plate(lambda u, v: ring(lerp(kn.z - .045, ft.z + .055, v), (u - .5) * 2 * 1.6 * (1 - .25 * v), .030 + .008 * (1 - abs(u - .5) * 2)), 12, 12, w, mat, rim, .004, .004)
            s.plate(lambda u, v: ring(lerp(kn.z + .115, kn.z - .11, v), (u - .5) * 2 * 1.0 * leaf(lerp(.12, .9, v), .5), .040 + .016 * sin(v * pi) * (1 - abs(u - .5))), 8, 9, lambda p, b=b: {'calf_' + b: .6, 'thigh_' + b: .4}, mat, rim, .004, .0035)

    def stiefel(s, hoch=.30, mat=LEDER, rim=GOLD):
        z = s.B['foot_l'].z + hoch
        s.skin_layer(lambda i: s.dom[i].startswith(('foot', 'calf')), .011, 6, mat, [(Vector((0, 0, z)), Vector((0, .25, 1)).normalized()), (Vector((0, 0, .062)), Vector((0, 0, -1)))], rim=rim)
        for sd, b in ((1, 'l'), (-1, 'r')):
            bl = s.B['ball_' + b]; vs = [p for i, p in enumerate(s.bv) if s.dom[i] in ('foot_' + b, 'ball_' + b)]; y1 = max(p.y for p in vs) + .010; y0 = min(p.y for p in vs) - .030; cx = sum(p.x for p in vs) / len(vs)
            w = lambda p, b=b: {'foot_' + b: 1} if p.y > bl.y + .01 else {'foot_' + b: .5, 'ball_' + b: .5} if p.y > bl.y - .01 else {'ball_' + b: 1}
            def f(u, v):
                t = v; y = lerp(y1, y0, t); a = u * 2 * pi; near = [p for p in vs if abs(p.y - y) < .018]
                c = sum(p.x for p in near) / len(near) if near else cx; hw = max([abs(p.x - c) for p in near] + [0]) + .010; top = max([p.z for p in near] + [.02]) + .010; top = min(top, .105)
                e = math.sqrt(max(0, 1 - (1 - min(1, t / .13)) ** 2)) * (1 - smooth(.70, 1, t)) ** .8 if t < 1 else 0
                hw = min(hw, .056) * e; top = lerp(.030, lerp(top, .045, smooth(.55, .9, t)), max(e, .001) ** .5); z0 = .001 + .022 * smooth(.84, 1, t) # Spitze leicht gehoben
                c = lerp(c, bl.x, smooth(.6, 1, t)); x = -sin(a); h = -cos(a); return Vector((c + x * hw * (1 if h < .2 else 1 - .25 * (h - .2)), y, lerp(z0, max(top, z0 + .004), (h * .5 + .5) ** (1.25 if h > 0 else 1.6))))
            P = s.grid(f, 20, 22, mat, w, closed=True, su=.2, sv=.28)
            s.cord([Vector((p.x, p.y, .010 + .020 * smooth(.84, 1, i / 40))) + Vector((0, 0, 0)) for i, p in [(i, f(.30, i / 40)) for i in range(1, 39)]] + [Vector((p.x, p.y, .010 + .020 * smooth(.84, 1, i / 40))) for i, p in [(i, f(.70, i / 40)) for i in range(38, 0, -1)]], .005, DUNKEL, w, True)
    def hose(s, mat=DUNKEL):
        s.skin_layer(lambda i: s.dom[i].startswith(('pelvis', 'thigh', 'calf', 'spine_01')) , .008, 4, mat, [(Vector((0, 0, s.taille + .02)), Vector((0, 0, 1)))], rim=None)

    def panzer(s, mat=SILBER, schuppig=True):
        """Brustpanzer: glatte obere Platte mit Kiel und Stern, darunter Reihen von Blattschuppen"""
        core = lambda i: s.dom[i].startswith(('pelvis', 'spine', 'clavicle', 'neck', 'upperarm', 'thigh')) and abs(s.bv[i].x) < s.B['upperarm_l'].x + .06
        ax = s.B['upperarm_l'].x
        chest = s.B['spine_03'].z + .0
        cuts = [(Vector((0, 0, s.taille - .05)), Vector((0, 0, -1))), (Vector((0, .03, s.B['neck_01'].z - .02)), Vector((0, -.5, 1)).normalized())] + [(Vector((sd * (ax - .012), 0, s.B['upperarm_l'].z)), Vector((sd, 0, .12)).normalized()) for sd in (1, -1)]
        tree = s.skin_layer(core, .020, 14, KETTE, cuts, rim=GOLD, rim_r=.0045)
        s.schuppen(tree, chest + .035, s.taille + .02, 7, 26, groesse=.066, mat=mat)
        # Brust- und Rückenplatte, unten in Blattspitzen auslaufend
        nz = s.B['neck_01'].z
        for vorn in (1, 0):
            def f(u, v):
                x = (u - .5) * 2; a = x * lerp(.62, 1.30, smooth(0, .45, v)) * lerp(1, .82, smooth(.7, 1, v)); a = a if vorn else pi - a
                tipz = .055 * math.exp(-(x * 2.6) ** 2) + .028 * math.exp(-((abs(x) - .62) * 6) ** 2)
                z = lerp(nz - .055 - .022 * (1 - abs(x)) * vorn, chest + .01 - tipz, v); h, n = s.radius(tree, z, a)
                d = Vector((sin(a), -cos(a), 0)); h = h if h is not None else Vector((0, 0, z)) + d * .15
                return h + d * (.012 + .012 * math.exp(-(x * 7) ** 2) * smooth(0, .3, v))
            s.plate(f, 20, 12, lambda p: s.weights(p, ('spine', 'clavicle')), mat, GOLD, .004, .0045, vein=False, scale=.3)
        h, n = s.radius(tree, chest + .065, 0); s.stern(h + Vector((0, -.030, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), .072, lambda p: {'spine_03': 1}, GOLD, 8, .010); s.stein(h + Vector((0, -.042, 0)), .012, lambda p: {'spine_03': 1})
        # Halsberge
        def g(u, v):
            a = u * 2 * pi; r = lerp(.098, .072, v ** .6) * (1.0 if not s.weib else .9); return Vector((sin(a) * r, s.B['neck_01'].y - .012 - cos(a) * r * 1.02, nz - .038 + v * .068 + (.022 * (1 - v) * -max(0, cos(a))) + .02 * v * max(0, -cos(a))))
        s.grid(g, 32, 5, mat, lambda p: {'neck_01': .4, 'spine_03': .6}, closed=True, thick=0, su=.6, sv=.1, rim=GOLD, rim_r=.0042, rim_sides='nv')
        return tree

    def schoss(s, mat=SILBER, lagen=2):
        """Hüftblätter: lange, überlappende Platten rundum, vorn und hinten offen für den Schritt"""
        z = s.taille - .012
        s.huelle.append(lambda a, h: 0 if h > z else max((lambda q: q[0].xy.length if q[0] is not None else .16)(s.radius(s.torso, max(h, s.B['thigh_l'].z - .02), a)), .165 * smooth(0, .4, (z - h) / .3)) + .05 + min(1, (z - h) / .3) * .09)
        for k in reversed(range(lagen)):
            wo = [(.50, .30), (1.05, .33), (1.62, .33), (2.2, .32), (2.78, .26)] if k == 0 else [(.24, .24), (.78, .31), (1.33, .33), (1.9, .33), (2.5, .31)]
            for a0, half in wo:
                for sd in (1, -1):
                    L = (.235 if k == 0 else .36)
                    def f(u, v):
                        x = (u - .5) * 2 * sd; a = sd * (a0 + x * sd * half * leaf(lerp(.22, 1, v), .4)); zz = z - v * L; h, n = s.radius(s.torso, max(zz, s.B['thigh_l'].z - .02), a); d = Vector((sin(a), -cos(a), 0))
                        r = (h.xy.length if h is not None else .16); e = 1 / math.sqrt((sin(a) / .185) ** 2 + (cos(a) / .135) ** 2); r = max(r, e * smooth(0, .4, v))
                        p = d * (r + .034 - .009 * k + v * (.07 + .012 * (1 - k)) + .010 * (1 - abs(x))); p.z = zz; return p
                    s.plate(f, 6, 8, s.skirt_w, mat, GOLD, .003, .0032)

    def helm(s, mat=SILBER, feder=True):
        """Hoher Schwingenhelm. Gesicht frei, Ohren treten durch die seitliche Aussparung."""
        hv = [s.bv[i] for i in range(len(s.bv)) if s.dom[i] == 'Head']
        zt = max(p.z for p in hv); fy = min(p.y for p in hv); br = [p for p in hv if p.z > zt - .10 and abs(p.x) < .1]
        rx = max(abs(p.x) for p in br) + .016; y0, y1 = min(p.y for p in br) - .014, max(p.y for p in br) + .016; cy = (y0 + y1) / 2; ry = (y1 - y0) / 2
        zb = zt - .088; w = lambda p: {'Head': 1}; s.haar_unter_helm = True
        def rim(a):
            a = abs((a + pi) % (2 * pi) - pi)
            brow = -.020 * math.exp(-(a * 6) ** 2) + .010 * math.exp(-((a - .5) * 4) ** 2); ohr = .012 * math.exp(-((a - 1.62) * 3.5) ** 2); nack = -.115 * smooth(2.05, 2.7, a)
            return zb + brow + ohr + nack
        s.haar_schnitt(lambda p: p.z > rim(math.atan2(p.x, -(p.y - cy))) + .004)
        def shell(a, t, g=0.):
            z0 = rim(a); top = zt + .165; z = lerp(z0, top, t ** .95); k = clamp((z - zb) / (top - zb)); r = (1 - k ** 1.75) ** .62 if k < 1 else 0
            fl = .02 * smooth(zb - .02, zb - .12, z)
            return Vector((sin(a) * (rx * r + fl + g), cy - cos(a) * (ry * r + fl + g) + .075 * k ** 2.2, z))
        s.grid(lambda u, v: shell(u * 2 * pi, v), 40, 14, mat, w, closed=True, su=.6, sv=.3, rim=GOLD, rim_r=.0045, rim_sides='v')
        s.grid(lambda u, v: shell((1 - u) * 2 * pi, v * .97, -.005), 24, 7, DUNKEL, w, closed=True)
        # Stirnband aus verschlungenen Ranken
        for ph in (0, pi): s.cord([shell(a, .10 + .035 * sin(a * 9 + ph), .004) for a in [i / 100 * 2 * pi for i in range(100)]], .0028, GOLD, w, True)
        # Stirnblatt und Kamm
        s.plate(lambda u, v: shell((u - .5) * .62 * leaf(lerp(.1, 1, v), .35), lerp(.02, .62, v), .006 + .010 * (1 - abs(u - .5) * 2)), 6, 10, w, GOLD, GOLD, .002, .0025)
        for sd in (1, -1):
            # Wangenblatt vor dem Ohr
            def ch(u, v):
                x = (u - .5) * 2; a = sd * (1.12 + x * .23 * leaf(lerp(.22, 1, v), .4) - .22 * v * v); z = lerp(zb + .012, zb - .150, v); r = lerp(1.0, .80, v ** 1.3)
                return Vector((sin(a) * rx * r * 1.05, cy - cos(a) * ry * r * lerp(1.04, 1.02, v), z))
            s.plate(ch if sd > 0 else lambda u, v: ch(1 - u, v), 6, 9, w, mat, GOLD, .003, .003)
            # Schwingen: fünf gestaffelte Federblätter, nach hinten oben gefächert
            for k in range(5):
                el = lerp(.30, 1.12, k / 4); L = lerp(.17, .27, sin(k / 4 * pi * .8 + .3)); st = Vector((sd * (rx + .004), cy - .012 + .010 * k, zb + .040 + .013 * k)); d = Vector((sd * .10, cos(el), sin(el))).normalized(); n = Vector((sd, 0, 0)); q = d.cross(n).normalized()
                def wing(u, v): x = (u - .5) * 2; return st + d * (v * L) + q * (x * .024 * leaf(lerp(.18, 1, v), .5)) + n * (.012 + .020 * v ** 2 - .003 * k + .004 * (1 - abs(x))) + q * (-.05 * v * v)
                s.plate(wing if sd > 0 else lambda u, v: wing(1 - u, v), 4, 9, w, mat, GOLD, .0025, .0022)
            s.stern(Vector((sd * (rx + .024), cy - .012, zb + .046)), Vector((0, sd, 0)), Vector((0, 0, 1)), .026, w, GOLD, 8, .006)
        if feder: # Rossschweif, seidig nach hinten fallend
            tip = shell(0, .985)
            for k in range(7):
                o = (k - 3) / 3; s.grid(lambda u, v: tip + Vector((o * .030 * v + (u - .5) * .030 * leaf(lerp(.2, 1, v), .5), .02 + .16 * sin(v * 1.9) + .02 * abs(o), .055 * sin(v * 2.2) - .42 * v ** 2.1 + .01 * o)), 2, 12, FEDER, lambda p: {'Head': 1} if p.z > zb - .1 else {'Head': .5, 'spine_03': .5}, thick=.003, su=.05, sv=.5)
            s.cord([tip + Vector((0, .0, -.012)), tip + Vector((0, .006, .012)), tip + Vector((0, .016, .03))], lambda t: .013 - .005 * t, GOLD, w, seg=8)

    def stirnreif(s, mat=GOLD):
        hv = [s.bv[i] for i in range(len(s.bv)) if s.dom[i] == 'Head']; zt = max(p.z for p in hv); z = zt - .062; w = lambda p: {'Head': 1}
        br = [p for p in hv if abs(p.z - z) < .02 and abs(p.x) < .1]; rx = max(abs(p.x) for p in br) + .009; y0, y1 = min(p.y for p in br) - .006, max(p.y for p in br) + .02; cy, ry = (y0 + y1) / 2, (y1 - y0) / 2
        P = lambda a, dz, g=0.: Vector((sin(a) * (rx + g), cy - cos(a) * (ry + g), z + dz + .012 * (1 - cos(a))))
        for ph in (0, pi): s.cord([P(a, .006 * sin(a * 8 + ph)) for a in [i / 90 * 2 * pi for i in range(90)]], .0022, mat, w, True)
        for sd in (1, -1):
            for k in range(3):
                a0 = .10 + .20 * k; s.plate(lambda u, v: P(sd * (a0 + v * .24), (u - .5) * .018 * leaf(v) + (.010 + .006 * k) * v, .004), 2, 6, w, mat, mat, .002, .0014)
        s.plate(lambda u, v: P((u - .5) * .16 * leaf(v, .5), .030 - .055 * v, .004), 4, 8, w, mat, mat, .002, .0018, vein=False); s.stein(P(0, .004, .010), .0085, w)

    def blattkragen(s, mat=STOFF2, n=13, L=.17, rim=GOLD, hoch=.10):
        """Schultertuch aus überlappenden Blättern, dahinter ein aufgestellter Kragen"""
        rumpf = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(not s.dom[i].startswith(('Head', 'neck')) for i in f)]); nk = s.B['neck_01']; top = nk.z + .0
        for lage in (1, 0):
            for k in range(n):
                a0 = (k + .5 * lage) / n * 2 * pi
                def f(u, v):
                    x = (u - .5) * 2; r = .062 + v * (L + .055 * lage); a = a0 + x * (pi / n) * 1.25 * leaf(lerp(.2, 1, v), .4)
                    ex = 1.08; px, py = sin(a) * r * ex, nk.y - .015 - cos(a) * r * .95
                    h = rumpf.ray_cast(Vector((px, py, top + .12)), Vector((0, 0, -1)))[0]; z = h.z if h is not None else top - 1; z = max(z, top - .012 - max(0, r - .075) * 1.0)
                    return Vector((px, py, z + .034 - .010 * lage + .006 * (1 - abs(x)) + .008 * v))
                s.plate(f, 4, 8, lambda p: s.weights(p, ('spine', 'clavicle', 'upperarm')), mat, rim, .003, .0026)
        if hoch:
            def g(u, v):
                x = (u - .5) * 2; a = pi + x * 1.9; r = .073 + .05 * v ** 1.3; return Vector((sin(a) * r, nk.y - .012 - cos(a) * r, top - .012 + v * hoch * (1 - .75 * abs(x) ** 2.2)))
            s.grid(g, 24, 6, mat, lambda p: {'neck_01': .3, 'spine_03': .7}, thick=.004, su=.4, sv=hoch, rim=rim, rim_r=.0035)

    def koecher(s):
        """Köcher schräg über dem Rücken, mit gefiederten Pfeilen und Schulterriemen"""
        w = lambda p: {'spine_03': 1}; o = Vector((.02, s.B['spine_03'].y + .175, s.B['spine_03'].z - .16)); d = Vector((-.36, .02, 1)).normalized(); q = d.cross(Vector((0, 1, 0))).normalized(); n = q.cross(d)
        P = lambda a, h, r: o + d * h + (q * cos(a) * 1.15 + n * sin(a) * .85) * r
        s.grid(lambda u, v: P(u * 2 * pi, v * .46, .040 + .016 * v), 18, 6, LEDER, w, closed=True, su=.33, sv=.46, rim=GOLD, rim_r=.0045, rim_sides='nv')
        s.grid(lambda u, v: P(u * 2 * pi, -.05 * (1 - v ** 2), .040 * v), 18, 3, GOLD, w, closed=True)
        for k in range(4): s.plate(lambda u, v: P(k * pi / 2 + (u - .5) * 1.1 * leaf(v), .44 - v * .22, .062 - .006 * v), 4, 7, w, GOLD, GOLD, .002, .0016)
        rnd = random.Random(4)
        for k in range(9):
            a = k * 2.4; r = .030 * math.sqrt((k + .5) / 9) * 1.3; h = .60 + rnd.uniform(-.02, .03); s.cord([P(a, .3, r), P(a, h, r * 1.25)], .0032, HOLZ, w)
            for m in range(3):
                b = m * 2.1 + a; e = q * cos(b) + n * sin(b); s.grid(lambda u, v: P(a, h - .11 + v * .10, r * 1.2) + e * u * .017 * leaf(clamp(v * .9 + .1), .5), 1, 4, FEDER, w)
        pts = []
        for i in range(33):
            a = i / 32 * 2 * pi; dr = Vector((sin(a), -cos(a), 0)); z = s.B['spine_03'].z + .01 + .15 * -sin(a); hh = s.torso.ray_cast(Vector((0, .02, z)) + dr * .7, -dr)[0]
            pts.append((hh if hh is not None else Vector((0, .02, z)) + dr * .15) + dr * .034)
        s.cord(pts, .015, LEDER, lambda p: s.weights(p, ('spine', 'clavicle')), True, 6, .35)

    # ---- Seevolk, Gebundene, Orks ----
    def lumpen(s, saum=.52, aermel=.30, mat=SACK, off=.012, saat=3, zacken=.07):
        """Schlichtes, zerrissenes Hemdkleid mit ausgefranstem Saum"""
        rnd = random.Random(saat); s.oberteil(mat, off, aermel, flare=.35, it=8, collar=s.B['neck_01'].z - (.035 if s.weib else .004), rim=None); s.rock(mat, saum, .055, off + .004, falten=11, tiefe=.022, saat=saat, rim=None, zacken=zacken)
    def seil(s, pts, r=.009, w=None, closed=False):
        """Zwei umeinander gedrehte Stränge"""
        fein = []
        for a, b in zip(pts, pts[1:] + (pts[:1] if closed else [])): n = max(1, int((b - a).length / .006)); fein += [a.lerp(b, i / n) for i in range(n)]
        if not closed: fein.append(pts[-1])
        for ph in (0, pi):
            q = []
            for i, p in enumerate(fein):
                d = (fein[min(i + 1, len(fein) - 1)] - fein[max(i - 1, 0)]).normalized(); u = d.cross(Vector((.3, .5, .8))).normalized(); v = d.cross(u); k = i * .62 + ph; q.append(p + (u * cos(k) + v * sin(k)) * r * .5)
            s.cord(q[::2], r * .62, SEIL, w or s.weights, closed, 5)
    def seilguertel(s, off=.030):
        z = s.taille; R = lambda a, dz=0: (lambda h: (h if h is not None else Vector((sin(a) * .14, -cos(a) * .14, z))) + Vector((sin(a), -cos(a), 0)) * off + Vector((0, 0, dz)))(s.radius(s.torso, z, a)[0]); w = lambda p: s.skirt_w(p) if p.z < z - .05 else {'spine_01': .5, 'pelvis': .5}
        s.seil([R(a, .008 * sin(a * 2)) for a in [i / 40 * 2 * pi for i in range(40)]], .010, w, True); k = R(.25)
        for dx, L in ((-.012, .24), (.018, .17)): s.seil([k + Vector((dx * t * 2, -.012 - .012 * t, -L * t)) for t in [i / 8 for i in range(9)]], .008, w)
        s.stein(k + Vector((0, -.012, 0)), .017, w, SEIL)
    def handseil(s, ende=.20, mat=SEIL, hals=False, fuss=False):
        """Gelockerte Stricke an den Handgelenken, wie auf der Alquarámë"""
        def binde(c, ax, tr, w, lagen, off=.007):
            u = ax.orthogonal().normalized(); v = ax.cross(u); P = []
            for i in range(lagen * 22): a = i / 22 * 2 * pi; d = u * cos(a) + v * sin(a); o = c + ax * (i / 22 * .017); h = tr.ray_cast(o + d * .11, -d)[0]; P.append((h if h is not None and (h - o).length < .10 else o + d * .03) + d * off)
            if mat == EISEN: s.grid(lambda x, y: (lambda d: (lambda h: (h if h is not None and (h - c).length < .12 else c + d * .035) + d * (off + .003) + ax * (y - .5) * .04)(tr.ray_cast(c + d * .12, -d)[0]))(u * cos(x * 2 * pi) + v * sin(x * 2 * pi)), 20, 3, EISEN, w, closed=True, rim=EISEN, rim_r=.005)
            else: s.seil(P, .0075, w)
            return P[-1]
        for sd, b in ((1, 'l'), (-1, 'r')):
            h = s.B['hand_' + b]; w = lambda p, b=b: {'lowerarm_' + b: .7, 'hand_' + b: .3}; e = binde(h + Vector((-sd * .045, 0, 0)), Vector((sd, 0, 0)), s.seite[b], w, 3)
            if ende and mat != EISEN: s.seil([e + Vector((-sd * .02 * t, -.02 * sin(t * 4), 0)) + Vector((sd * ende * t, 0, -.02 * t)) for t in [i / 8 for i in range(9)]], .0065, w)
            if fuss: f = s.B['foot_' + b]; binde(Vector((f.x, f.y - .0, f.z + .06)), Vector((0, 0, 1)), s.seite[b], lambda p, b=b: {'calf_' + b: 1}, 2)
        if hals: n = s.B['neck_01']; s.grid(lambda u, v: Vector((sin(u * 2 * pi) * .083, n.y - .012 - cos(u * 2 * pi) * .083, n.z + .012 + (v - .5) * .034 + .012 * -cos(u * 2 * pi))), 28, 3, EISEN, lambda p: {'neck_01': .5, 'spine_03': .5}, closed=True, rim=EISEN, rim_r=.005)
    def perlen(s, n=26, tief=.10, mat=FEDER, r=.0085, off=.030):
        nk = s.B['neck_01']
        for k in range(n):
            a = k / n * 2 * pi; vorn = max(0, cos(a)); z = nk.z - .02 - tief * vorn ** 1.5 - .012 * (1 - vorn); d = Vector((sin(a), -cos(a), 0)); h = s.all.ray_cast(Vector((0, .02, z)) + d * .6, -d)[0]
            if h is None or abs(h.x) > .13: h = Vector((sin(a) * .085, nk.y - cos(a) * .085, z))
            s.stein(h + d * off, r * (1.7 if k == 0 else 1), lambda p: s.weights(p, ('spine', 'neck', 'clavicle')), mat)
    def fell(s, f, nu, nv, weight, L=.05, saat=1, dicht=1):
        """Zotteliges Fell: Grundfläche und viele spitze Strähnen"""
        rnd = random.Random(saat); s.grid(f, nu, nv, FELL, weight, thick=.008)
        for j in range(nv * dicht):
            for i in range(nu * dicht):
                u, v = clamp((i + rnd.random()) / (nu * dicht)), clamp((j + rnd.random()) / (nv * dicht), 0, .97); p = Vector(f(u, v)); q = Vector(f(u, min(1, v + .03))); dn = (q - p).normalized() if (q - p).length > 1e-6 else Vector((0, 0, -1)); l, n, _, d = s.all.find_nearest(p); sd = dn.cross(n).normalized(); b = L * rnd.uniform(.12, .2); LL = L * rnd.uniform(.7, 1.3); w = weight(p)
                V = [p - sd * b, p + sd * b, p + dn * LL * .5 + n * L * .30 + sd * b * .6, p + dn * LL * .5 + n * L * .30 - sd * b * .6, p + dn * LL + n * L * .12 + sd * rnd.uniform(-1, 1) * b]
                ab = len(s.teil.f); s.teil.add(V, [[0, 1, 2, 3], [3, 2, 4]], FELL, [(0, 0, .1), (.02, 0, .1), (.02, .03, .1), (0, .03, .1), (.01, .06, .1)], [w] * 5); s.teil.richten(ab, lambda c, n=n: n)
    def fellkragen(s, L=.07, breit=.17):
        nk = s.B['neck_01']; rumpf = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(not s.dom[i].startswith(('Head', 'neck')) for i in f)])
        def f(u, v):
            a = u * 2 * pi; r = .075 + v * breit; px, py = sin(a) * r * 1.15, nk.y - .01 - cos(a) * r * .8; h = rumpf.ray_cast(Vector((px, py, nk.z + .12)), Vector((0, 0, -1)))[0]; z = h.z if h is not None else 0; return Vector((px, py, max(z, nk.z - .012 - max(0, r - .09) * .9) + .028))
        s.fell(f, 30, 6, lambda p: s.weights(p, ('spine', 'clavicle', 'upperarm')), L)
    def fellschurz(s, laenge=.30, L=.06):
        z = s.taille
        def f(u, v):
            a = u * 2 * pi; zz = z - v * laenge; h = s.radius(s.torso, max(zz, s.B['thigh_l'].z - .02), a)[0]; r = (h.xy.length if h is not None else .16); e = 1 / math.sqrt((sin(a) / .195) ** 2 + (cos(a) / .145) ** 2); r = max(r, e * smooth(0, .4, v)); return Vector((sin(a) * (r + .024 + .03 * v), -cos(a) * (r + .024 + .03 * v), zz))
        s.fell(f, 34, 6, s.skirt_w, L, 5)
    def riemen(s, von=1, mat=LEDER, breit=.017, off=.022):
        P = []
        for i in range(41):
            a = i / 40 * 2 * pi; d = Vector((sin(a), -cos(a), 0)); z = s.B['spine_03'].z + .02 - von * .16 * sin(a); h = s.torso.ray_cast(Vector((0, .02, z)) + d * .7, -d)[0]; P.append((h if h is not None else Vector((0, .02, z)) + d * .15) + d * off)
        s.cord(P, breit, mat, lambda p: s.weights(p, ('spine', 'clavicle')), True, 6, .35)
    def zahnkette(s):
        nk = s.B['neck_01']; w = lambda p: s.weights(p, ('spine', 'clavicle')); c = []
        for k in range(11):
            a = (k - 5) * .20; d = Vector((sin(a), -cos(a), 0)); z = nk.z - .075 - .05 * cos(a * 1.3); h = s.all.ray_cast(Vector((0, .02, z)) + d * .6, -d)[0]
            if h is None: continue
            p = h + d * .012; c.append(p); L = .035 + .018 * (k % 2); s.cord([p, p + Vector((0, -.006, -L * .5)), p + Vector((0, 0, -L))], lambda t: .0065 * (1.05 - t), KNOCHEN, w)
        s.cord(c, .003, LEDER, w)
    def eisenplatte(s, z0, z1, a0, half, off=.030, w=None, mat=EISEN):
        """Grob gehämmertes Blech mit Nieten"""
        def f(u, v): a = a0 + (u - .5) * 2 * half; z = lerp(z0, z1, v) + .012 * sin(u * 9 + a0 * 5); h = s.radius(s.torso, z, a)[0]; d = Vector((sin(a), -cos(a), 0)); return (h if h is not None else Vector((0, 0, z)) + d * .15) + d * (off + .010 * sin(u * pi) + .003 * sin(u * 17 + v * 11))
        s.grid(f, 14, 9, mat, w or (lambda p: s.weights(p, ('spine', 'pelvis'))), thick=.006, su=.3, sv=.2, rim=mat, rim_r=.006)
        for u in (.06, .5, .94):
            for v in (.08, .92): s.stein(Vector(f(u, v)), .010, w or (lambda p: s.weights(p, ('spine', 'pelvis'))), mat)
    def bart(s, laenge=.30):
        """Zwergenbart: drei breite, geflochtene Zöpfe mit Silberringen"""
        k = min(p.y for i, p in enumerate(s.bv) if s.dom[i] == 'Head' and abs(p.x) < .03 and p.z < s.B['Head'].z + .06); z = s.B['Head'].z + .035; w = lambda p: {'Head': 1} if p.z > z - .08 else {'Head': .5, 'spine_03': .5}
        kinn = min(p.z for i, p in enumerate(s.bv) if s.dom[i] == 'Head' and p.y < -.05) + .012
        def f(u, v):
            a = (u - .5) * 2 * 1.45; zz = z + .035 * abs(u * 2 - 1) ** 2 - v * .15; d = Vector((sin(a), -cos(a), 0)); h = s.all.ray_cast(Vector((0, .0, max(zz, kinn))) + d * .4, -d)[0]; h = h if h is not None else Vector((0, 0, zz)) + d * .10
            q = h + d * (.006 + .012 * sin(v * 2.6)); q.z = zz; q.x *= 1 - .25 * smooth(.4, 1, v); q.y = lerp(q.y, k + .012, .5 * smooth(.4, 1, v)); return q
        s.fell(f, 16, 7, w, .05, 7)
        for x in (-.045, 0, .045):
            L = laenge * (1 if x == 0 else .8)
            for ph in range(3): s.cord([Vector((x + .012 * sin(t * 22 + ph * 2.1), k - .008 - .035 * t + .008 * cos(t * 22 + ph * 2.1), z - .11 - L * t)) for t in [i / 30 for i in range(31)]], lambda t: .013 * (1.05 - .45 * t), FELL, w)
            for t in (.35, .9): c = Vector((x, k - .008 - .035 * t, z - .11 - L * t)); s.grid(lambda u, v: c + Vector((sin(u * 2 * pi) * .024, -cos(u * 2 * pi) * .020, (v - .5) * .022)), 14, 2, SILBER, w, closed=True, rim=GOLD, rim_r=.003)

    # ---- Haar ----
    def haar_schnitt(s, weg):
        bm = bmesh.new(); bm.from_mesh(s.hair.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(weg(v.co) for v in f.verts)], context='FACES'); bm.to_mesh(s.hair.data); bm.free()
    def langes_haar(s, laenge=.42, auf=.05):
        """Strähnen am Hinterkopf bis auf den Rücken verlängern und auf Gewand und Umhang auflegen"""
        me = s.hair.data; hz = s.B['Head'].z; low = min(v.co.z for v in me.vertices); z0 = hz + .06; k = (z0 - low + laenge) / max(.02, z0 - low); gr = {n: s.hair.vertex_groups.get(n) or s.hair.vertex_groups.new(name=n) for n in ('Head', 'neck_01', 'spine_03')}
        for v in me.vertices:
            p = v.co
            hinten = 0; hoch = p.z
            if p.z < z0 and p.y > .015 - .02:
                hinten = smooth(.02, .075, p.y); t = (z0 - p.z) * lerp(1, k, hinten); p.z = z0 - t; p.x *= 1 + .12 * smooth(0, .3, t) * hinten; g = lerp(.125, .070, smooth(.12, .42, t)); p.x = max(-g, min(g, p.x)) if hinten > 0 else p.x
                p.x += .007 * sin(t * 17 + p.x * 40) * smooth(.05, .3, t)
            if hinten > 0 and p.z < z0: p.y = lerp(p.y, max(p.y, .105), smooth(.10, .26, z0 - p.z) * hinten ** .3)
            if p.z < s.B['neck_01'].z + .03:
                l, n, _, d = s.all.find_nearest(p); a = auf if p.y > 0 else .03
                if l is not None and (p - l).dot(n) < a: v.co = p + n * (a - (p - l).dot(n))
            z = v.co.z; a = smooth(hz + .02, hz - .14, z); b = smooth(hz - .10, hz - .26, z)
            for n, x in (('Head', 1 - a), ('neck_01', a * (1 - b)), ('spine_03', a * b)): gr[n].add([v.index], x, 'REPLACE')
        me.update()

    # ---- Zusammenbau ----
    def haut_beschneiden(s, behalten):
        """Verdeckte Haut entfernen, damit nichts durch den Stoff sticht"""
        bm = bmesh.new(); bm.from_mesh(s.body.data); bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not any(behalten(s, v.index) for v in f.verts)], context='FACES'); bm.to_mesh(s.body.data); bm.free()

    def mesh(s, name):
        t = s.teil; me = bpy.data.meshes.new(name); me.from_pydata(t.v, [], t.f); 
        a = me.attributes.new('mat', 'FLOAT_COLOR', 'CORNER'); b = me.attributes.new('muster', 'FLOAT_COLOR', 'CORNER')
        A, B = [], []
        for m, uv in zip(t.m, t.uv):
            for q in uv: A += [m / 16, 0, 0, 1]; B += [q[0] * .1 + .5, q[1] * .1 + .5, min(q[2], 1) , 1]
        a.data.foreach_set('color', A); b.data.foreach_set('color', B)
        me.polygons.foreach_set('use_smooth', t.smooth); me.validate(); me.update()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        for i, w in enumerate(t.w):
            tot = sum(w.values()) or 1
            for n, x in w.items():
                g = o.vertex_groups.get(n) or o.vertex_groups.new(name=n); g.add([i], x / tot, 'ADD')
        me.uv_layers.new(name='UVMap')
        if not s.arm: return o
        o.parent = s.arm; m = o.modifiers.new('Skelett', 'ARMATURE'); m.object = s.arm
        return o

class Waffe(Figur):
    """Waffen und Geräte: Griff im Ursprung, Schaft entlang z, Schauseite -y"""
    def __init__(s): s.teil = Teil(); s.arm = None; s.weib = False
W1 = lambda p: {'w': 1}
def schaft(s, z0, z1, r=.0125, mat=HOLZ, n=24):
    s.cord([Vector((0, 0, lerp(z0, z1, i / n))) for i in range(n + 1)], lambda t: r * (1 - .18 * t), mat, W1, seg=10)
def ring(s, z, r=.017, h=.012, mat=GOLD): s.grid(lambda u, v: Vector((sin(u * 2 * pi) * (r + .005 * sin(v * pi)), -cos(u * 2 * pi) * (r + .005 * sin(v * pi)), z + (v - .5) * h)), 14, 4, mat, W1, closed=True)
def klinge(s, z0, L, breite, bieg=0., dick=.007, peak=.35, mat=SILBER, voll=.0):
    """Zweischneidige Blattklinge mit Mittelgrat"""
    n = 22; V, UV = [], []
    for j in range(n + 1):
        t = j / n; w = breite * (leaf(lerp(voll, 1, t), peak)); c = Vector((bieg * (t * t - .35 * sin(t * pi)), 0, z0 + t * L)); d = dick * (1 - .75 * t)
        for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1)): V.append(c + Vector((x * w, y * d, 0))); UV.append((x * .05, t * L, .0 if x else .05))
    s.teil.add(V, [[j * 4 + k, j * 4 + (k + 1) % 4, j * 4 + 4 + (k + 1) % 4, j * 4 + 4 + k] for j in range(n) for k in range(4)], mat, UV, [{'w': 1}] * len(V), True); s.teil.richten(len(s.teil.f) - n * 4, lambda p: Vector((0, p.y, 0)))
def blatt(s, c, d, n, L, b, mat=GOLD, krumm=.0, rim=.0014):
    d = d.normalized(); q = d.cross(n).normalized(); s.plate(lambda u, v: c + d * v * L + q * (u - .5) * 2 * b * leaf(lerp(.08, 1, v), .4) + n * (krumm * v * v + .004 * (1 - abs(u - .5) * 2)), 4, 7, W1, mat, GOLD if mat != GOLD else mat, .0018, rim)
def ranke(s, r, z0, z1, umd=2.5, mat=GOLD, d=.0026):
    for ph in (0, pi): s.cord([Vector((sin(i / 60 * umd * 2 * pi + ph) * r, -cos(i / 60 * umd * 2 * pi + ph) * r, lerp(z0, z1, i / 60))) for i in range(61)], d, mat, W1, seg=4)

def speer(s):
    schaft(s, -.95, 1.12); klinge(s, 1.20, .36, .034, voll=.10); klinge(s, -.93, -.12, .012, voll=.4); ring(s, 1.12, .016, .05); ring(s, 1.19, .013, .02); ranke(s, .0135, .72, 1.10); ranke(s, .0145, -.16, .16, 3, LEDER, .004); ring(s, .19); ring(s, -.19)
    for sd in (1, -1): blatt(s, Vector((sd * .008, 0, 1.13)), Vector((sd * .75, 0, 1)), Vector((0, -1, 0)), .13, .014, SILBER)
def schwert(s):
    schaft(s, -.10, .10, .0135, LEDER); ranke(s, .0145, -.09, .09, 3, GOLD, .0018); klinge(s, .125, .80, .027, bieg=-.05, dick=.0065, peak=.62, voll=.45)
    ring(s, .115, .020, .03); klinge(s, .13, .40, .008, bieg=-.014, dick=.0082, mat=GOLD, voll=.3)
    for sd in (1, -1):
        for ny in (1, -1): blatt(s, Vector((0, ny * .008, .115)), Vector((sd, 0, .28 if sd > 0 else -.28)), Vector((0, ny, 0)), .105, .017)
    s.grid(lambda u, v: Vector((sin(u * 2 * pi) * sin(v * pi) * .020, -cos(u * 2 * pi) * sin(v * pi) * .016, -.118 - cos(v * pi) * .026)), 12, 7, GOLD, W1, closed=True); s.stein(Vector((0, -.014, -.118)), .009, W1); s.stein(Vector((0, -.022, .115)), .010, W1)
def schild(s):
    """Hohes Blattschild, gewölbt, mit achtstrahligem Stern und Ranken"""
    H, B = 1.08, .29
    def f(u, v, g=0.):
        x = (u - .5) * 2; b = B * (math.sqrt(max(0, 1 - (1 - min(1, v / .42)) ** 2.1)) if v < .42 else max(0, cos((v - .42) / .58 * pi / 2)) ** .72) ; z = H * .5 - v * H + .03 * (1 - x * x) * (1 - v) ** 6
        return Vector((x * b, -.085 + .115 * (x * b / B) ** 2 + .07 * (v - .45) ** 2 - g - .010 * math.exp(-(x * b / .02) ** 2), z))
    s.grid(f, 20, 26, STOFF, W1, thick=.012, su=.58, sv=H, rim=SILBER, rim_r=.011)
    fr = [f(.5 + .43 * sin(a), .47 - .40 * cos(a), .006) for a in [i / 80 * 2 * pi for i in range(80)]]; s.cord(fr, .004, GOLD, W1, True)
    c = f(.5, .40, .008); s.stern(c, Vector((1, 0, 0)), Vector((0, 0, 1)), .165, W1, SILBER, 8, .016); s.stern(c + Vector((0, -.004, 0)), Vector((.924, 0, .383)), Vector((-.383, 0, .924)), .085, W1, GOLD, 8, .016); s.stein(c + Vector((0, -.022, 0)), .020, W1)
    for sd in (1, -1):
        s.cord([f(.5 + sd * (.10 + .20 * sin(t * 3.0)), .66 + t * .24 - .05 * sin(t * 6), .007) for t in [i / 24 for i in range(25)]], lambda t: .0048 * (1.1 - .7 * t), GOLD, W1)
        s.cord([f(.5 + sd * (.06 + .24 * sin(t * 2.6)), .20 - t * .13 + .03 * sin(t * 6), .007) for t in [i / 24 for i in range(25)]], lambda t: .0048 * (1.1 - .7 * t), GOLD, W1)
        for v0, x0, dz in ((.70, .20, -1), (.77, .26, -1), (.15, .16, 1), (.11, .24, 1)): blatt(s, f(.5 + sd * x0, v0, .009), Vector((sd * .6, 0, dz)), Vector((0, -1, 0)), .075, .013)
    s.cord([Vector((x, .035 - .3 * x * x, 0)) for x in (-.11, -.06, 0, .06, .11)], .010, LEDER, W1)
def bogen(s):
    def pt(t, sd): return Vector((0, -.02 + .20 * sin(t * 2.0) ** 1.5 * 1.0 - .17 * smooth(.72, 1, t) , sd * (.06 + t * .70)))
    for sd in (1, -1):
        s.cord([pt(i / 26, sd) for i in range(27)], lambda t: .0135 * (1.05 - .72 * t), HOLZ, W1, seg=8); s.cord([pt(i / 26, sd) + Vector((0, -.006, 0)) for i in range(3, 22)], lambda t: .0055 * (1.1 - .6 * t), GOLD, W1)
        blatt(s, pt(.05, sd) + Vector((0, -.012, 0)), Vector((0, .25, sd)), Vector((0, -1, 0)), .17, .017); blatt(s, pt(1, sd), Vector((0, -.8, sd)), Vector((1, 0, 0)), .05, .010)
    s.cord([Vector((0, -.02, z / 100)) for z in range(-7, 8)], .015, LEDER, W1, seg=8); ring(s, .075, .014); ring(s, -.075, .014); s.cord([pt(.95, 1), pt(.95, -1)], .0016, FEDER, W1, seg=4)
def sternstab(s):
    schaft(s, -.92, .86, .0135, HOLZ); ranke(s, .0150, .45, .85, 2.5, GOLD); ring(s, .44); ring(s, .87, .017, .04); klinge(s, -.90, -.08, .012, mat=GOLD, voll=.5)
    c = Vector((0, 0, 1.06)); s.cord([c + Vector((sin(a) * .15, 0, -cos(a) * .15)) for a in [lerp(-2.55, 2.55, i / 48) for i in range(49)]], lambda t: .003 + .015 * sin(t * pi), SILBER, W1, seg=8)
    for ny in (1, -1): s.stern(c + Vector((0, 0, .02)), Vector((1, 0, 0)), Vector((0, 0, ny)), .105, W1, GOLD, 8, .016) if ny > 0 else s.stern(c + Vector((0, 0, .02)), Vector((-1, 0, 0)), Vector((0, 0, 1)), .105, W1, GOLD, 8, .016)
    s.stein(c + Vector((0, -.016, .02)), .022, W1); s.stein(c + Vector((0, .016, .02)), .022, W1); s.cord([c + Vector((0, 0, -.16)), c + Vector((0, 0, -.08))], .006, GOLD, W1)
    for sd in (1, -1): blatt(s, Vector((sd * .008, -.004, .88)), Vector((sd, 0, .9)), Vector((0, -1, 0)), .14, .017, SILBER)
def kristallstab(s):
    schaft(s, -.92, .80, .015, HOLZ); ring(s, .10, .019); ring(s, -.16, .020); ranke(s, .017, -.15, .09, 3, LEDER, .004)
    for k in range(4): # vier Äste umschließen den Kristall wie eine Knospe
        a0 = k * pi / 2; s.cord([Vector((sin(a0 + t * 1.5) * (.012 + .072 * sin(t * pi) ** .8), -cos(a0 + t * 1.5) * (.012 + .072 * sin(t * pi) ** .8), .72 + t * .44)) for t in [i / 30 for i in range(31)]], lambda t: .0115 * (1.1 - .85 * t), HOLZ, W1, seg=7)
        a = a0 + .5; blatt(s, Vector((sin(a) * .02, -cos(a) * .02, .77)), Vector((sin(a), -cos(a), 1.1)), Vector((sin(a), -cos(a), -.8)).normalized(), .12, .017, SILBER)
    ranke(s, .0165, .25, .72, 2, SILBER)
    V = [Vector((0, 0, .83)), Vector((0, 0, 1.07))] + [Vector((sin(a) * r, -cos(a) * r, z)) for z, r in ((.90, .036), (.98, .040)) for a in [i / 6 * 2 * pi for i in range(6)]]
    s.teil.add(V, [[0, 2 + (i + 1) % 6, 2 + i] for i in range(6)] + [[2 + i, 2 + (i + 1) % 6, 8 + (i + 1) % 6, 8 + i] for i in range(6)] + [[1, 8 + i, 8 + (i + 1) % 6] for i in range(6)], KRISTALL, [(0, 0, .1)] * 14, [{'w': 1}] * 14, True)
def axt(s):
    s.cord([Vector((0, .02 * sin(t * 5), lerp(-.28, .44, t))) for t in [i / 16 for i in range(17)]], .014, HOLZ, W1, seg=8); ring(s, .40, .020, .06)
    s.grid(lambda u, v: Vector((lerp(.011, .001, v ** .7) * (1 if u < .5 else -1), -.012 - v * .16, .40 + ((u * 2 if u < .5 else 2 - u * 2) - .5) * lerp(.05, .20, v ** 1.6) - .02 * v)), 12, 8, SILBER, W1, closed=True); blatt(s, Vector((0, .01, .41)), Vector((0, 1, .5)), Vector((1, 0, 0)), .09, .016)
def hammer(s):
    s.cord([Vector((0, 0, lerp(-.20, .24, t))) for t in [i / 8 for i in range(9)]], .013, HOLZ, W1, seg=8); ring(s, .225, .018, .05)
    s.cord([Vector((0, y, .235)) for y in (-.075, -.07, -.035, 0, .035, .07, .10)], lambda t: .030 * (1 - .55 * smooth(.55, 1, t)), SILBER, W1, seg=8)
WAFFEN = dict(speer=speer, schwert=schwert, schild=schild, bogen=bogen, sternstab=sternstab, kristallstab=kristallstab, axt=axt, hammer=hammer)

def beil(s): # grobes Orkbeil
    s.cord([Vector((0, .012 * sin(t * 7), lerp(-.30, .50, t))) for t in [i / 16 for i in range(17)]], .017, HOLZ, W1, seg=7); s.seil([Vector((sin(i * .9) * .020, -cos(i * .9) * .020, .37 + i * .0022)) for i in range(50)], .006, W1)
    for sd in (1, -.55): s.grid(lambda u, v: Vector((lerp(.014, .001, v) * (1 if u < .5 else -1), sd * (-.012 - v * .19), .44 + ((u * 2 if u < .5 else 2 - u * 2) - .5) * lerp(.07, .27, v ** 1.3) + .012 * sin(u * 40) * v)), 16, 7, EISEN, W1, closed=True)
def keule(s):
    s.cord([Vector((.01 * sin(t * 6), .012 * sin(t * 5), lerp(-.22, .55, t))) for t in [i / 18 for i in range(19)]], lambda t: .016 + .034 * smooth(.45, .95, t), HOLZ, W1, seg=9)
    for k in range(12): a = k * 2.4; z = .33 + k * .016; d = Vector((sin(a), -cos(a), .2)); s.cord([Vector((0, 0, z)) + d * .035, Vector((0, 0, z)) + d * .085], lambda t: .009 * (1.05 - t), KNOCHEN if k % 3 else EISEN, W1)
def ruder(s):
    s.cord([Vector((0, 0, lerp(-.95, .75, t))) for t in [i / 14 for i in range(15)]], .017, HOLZ, W1, seg=9)
    s.grid(lambda u, v: Vector(((u - .5) * 2 * .085 * leaf(lerp(.15, .97, v), .6), -.004 - .010 * (1 - abs(u - .5) * 2), lerp(-.70, -1.25, v))), 8, 12, HOLZ, W1, thick=.018, su=.2, sv=.55); s.seil([Vector((sin(i * .8) * .020, -cos(i * .8) * .020, .28 + i * .0022)) for i in range(70)], .006, W1)
def korb(s):
    for k in range(14): z = k * .018; s.cord([Vector((sin(a) * (.13 + .05 * sin(k / 13 * 2)), -cos(a) * (.10 + .04 * sin(k / 13 * 2)), z + .004 * sin(a * 12 + k * pi))) for a in [i / 36 * 2 * pi for i in range(36)]], .010, SEIL, W1, True)
    s.grid(lambda u, v: Vector((sin(u * 2 * pi) * .13 * v, -cos(u * 2 * pi) * .10 * v, 0)), 20, 2, SEIL, W1, closed=True); s.cord([Vector((cos(t * pi) * .17, 0, .22 + .20 * sin(t * pi))) for t in [i / 16 for i in range(17)]], .010, SEIL, W1)
def spinnenstab(s):
    s.spinne = True; schaft(s, -.92, .86, .0135, DUNKEL); ranke(s, .0150, .35, .85, 3, SILBER)
    for k in range(4): a = k * pi / 2 + .4; s.cord([Vector((sin(a) * r, -cos(a) * r, z)) for r, z in ((.01, .84), (.07, .92), (.10, 1.02), (.055, 1.15))], lambda t: .011 * (1.1 - .85 * t), SILBER, W1)
    s.grid(lambda u, v: Vector((sin(u * 2 * pi) * sin(v * pi) * .048, -cos(u * 2 * pi) * sin(v * pi) * .048, 1.0 - cos(v * pi) * .055)), 14, 9, KRISTALL, W1, closed=True)
WAFFEN.update(beil=beil, keule=keule, ruder=ruder, korb=korb, spinnenstab=spinnenstab)
