"""Bausatz der Tiefen Hallen: Wände, Pfeiler, Böden, Feuerbecken, Truhe, Netze, Kokons, Treppe, Tor.
Zelle = 2 x 2 m, Texturkoordinaten in Metern (/2), Materialien nach Namen (HallenBauer.cs setzt die echten ein).
blender -b --factory-startup -P hallen.py [-- Bild]   (Bild: nur Vorschau nach /tmp/hallen.png)"""
import bpy, bmesh, math, os, random, sys
from math import sin, cos, pi, radians
from mathutils import Vector, Matrix, noise
HIER = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HIER, '../../Assets/Nachtjahre/Bausatz/')
MATS = {'Mauer': (.30, .29, .28), 'Werkstein': (.52, .49, .44), 'Boden': (.22, .21, .21), 'Fels': (.13, .13, .14), 'Silber': (.65, .67, .72), 'Bronze': (.45, .28, .12), 'Glut': (1, .45, .1), 'Holz': (.12, .06, .03), 'Netz': (.8, .8, .85), 'Kokon': (.62, .60, .55), 'Leere': (.004, .004, .006)}
rnd = random.Random(3000); lerp = lambda a, b, t: a + (b - a) * t; clamp = lambda x: max(0, min(1, x))
teile = []

def neu():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for n, c in MATS.items():
        m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .35 if n in ('Silber', 'Bronze') else .8; b.inputs['Metallic'].default_value = float(n in ('Silber', 'Bronze'))
        if n == 'Glut': b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = 4
def M(x=0, y=0, z=0, rz=0, rx=0, ry=0, s=1): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(rz), 4, 'Z') @ Matrix.Rotation(radians(ry), 4, 'Y') @ Matrix.Rotation(radians(rx), 4, 'X') @ Matrix.Diagonal((s, s, s, 1) if not isinstance(s, tuple) else (*s, 1))
def ab(bm, mat, mx=None, glatt=False):
    me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials[mat])
    if mx is not None: me.transform(mx)
    for p in me.polygons: p.use_smooth = glatt
    o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); teile.append(o); return o

def stein(w, d, h, mat, mx=None, fase=.03, rauh=.012, oben=1., kaputt=0.):
    """Behauener Block, Boden auf z=0, mit abgestoßenen Kanten."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        k = oben if v.co.z > 0 else 1; v.co = Vector((v.co.x * w * k, v.co.y * d * k, (v.co.z + .5) * h)) + Vector([rnd.uniform(-rauh, rauh) for _ in range(3)])
        if kaputt and rnd.random() < kaputt: v.co = v.co.lerp(Vector((0, 0, h * .5)), rnd.uniform(.15, .45))
    if fase: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(fase, w * .3, d * .3, h * .3), segments=2, affect='EDGES', profile=.6)
    return ab(bm, mat, mx)
def dreh(prof, seg, mat, mx=None, welle=0, zahl=0, dreh_=0.):
    """Drehkörper (r, z); welle/zahl: Kehlung, dreh_: Verdrillung je Meter."""
    bm = bmesh.new(); R = []
    for r, z in prof: R.append([bm.verts.new((r * (1 + welle * cos(zahl * a)) * cos(a + dreh_ * z), r * (1 + welle * cos(zahl * a)) * sin(a + dreh_ * z), z)) for a in [i / seg * 2 * pi for i in range(seg)]])
    for a, b in zip(R, R[1:]):
        for i in range(seg): bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    for ring, um in ((R[0], True), (R[-1], False)):
        if prof[0 if um else -1][0] > .002: bm.faces.new(ring[::-1] if um else ring)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return ab(bm, mat, mx, True)
def rohr(P, r, mat, seg=8, mx=None, flach=1.):
    """Rohr entlang P; r(t) oder Zahl."""
    P = [Vector(p) for p in P]; n = len(P); R = r if callable(r) else (lambda t: r); bm = bmesh.new(); ringe = []; up = Vector((.13, .97, .2)).normalized()
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); a = d.cross(up).normalized(); b = d.cross(a); q = max(.001, R(i / (n - 1)))
        ringe.append([bm.verts.new(p + (a * cos(k / seg * 2 * pi) + b * sin(k / seg * 2 * pi) * flach) * q) for k in range(seg)])
    for a, b in zip(ringe, ringe[1:]):
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(ringe[0]); bm.faces.new(ringe[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return ab(bm, mat, mx, True)
def blatt(L, b, mat, mx, dick=.02, biege=.3):
    bm = bmesh.new(); n = 10; V = []
    for i in range(n + 1):
        t = i / n; w = b * sin(pi * t ** .75) * (1 - .25 * t) + .002; y = biege * L * t * t
        V.append([bm.verts.new((x * w, y - abs(x) * w * .35 * (1 if s else -1) * 0 + s * dick + (1 - abs(x)) * dick, t * L)) for s in (0, 1) for x in (-1, 0, 1)])
    for a, b_ in zip(V, V[1:]):
        for q in ((0, 1), (1, 2), (4, 3), (5, 4), (3, 0), (2, 5)): bm.faces.new((a[q[0]], a[q[1]], b_[q[1]], b_[q[0]]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return ab(bm, mat, mx, True)
def fels(r, mat, mx, stufe=3, k=.35, saat=0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=stufe, radius=r)
    for v in bm.verts:
        q = v.co * (1.3 / r) + Vector((saat, saat * 2, 0)); d = noise.noise(q) * .6 + noise.noise(q * 2.3) * .3; v.co *= 1 + k * d; v.co.x = round(v.co.x / (r * .16)) * r * .16 * .35 + v.co.x * .65
    return ab(bm, mat, mx)

def spitzbogen(w, h0, h1, n=12):
    """Elbischer Spitzbogen: Punkte links unten über die Spitze nach rechts unten."""
    L = [(-w, 0)] + [(-w * cos(t / n * pi / 2) ** .8 if t < n else 0, h0 + (h1 - h0) * sin(t / n * pi / 2) ** 1.25) for t in range(n + 1)]
    return L + [(-x, z) for x, z in L[-2::-1]]

# ---------------------------------------------------------------- Wände (Vorderseite nach -Y, Rückseite bei y=+.5, Breite 2)
def mauer(h, saat, kaputt=0., tief=.42, reihen=None):
    """Quadermauer in Lagen, jede Lage versetzt; leicht vor- und zurückspringend."""
    rnd.seed(saat); z = .45
    while z < h - .05:
        dz = min(rnd.choice((.42, .5, .58)), h - z); x = -1.0; f = True
        while x < .999:
            b = rnd.choice((.5, .66, .8, 1.0)) * (.55 if f and int(z * 10) % 2 else 1); b = b if x + b < .8 else 1 - x; f = False
            weg = kaputt and z > 1.6 and rnd.random() < kaputt * (z / h) ** 1.5
            if not weg: stein(b - .012, tief + rnd.uniform(-.03, .05), dz - .012, 'Mauer', M(x + b / 2, .29, z), .022, .008)
            x += b
        z += dz
    stein(1.99, .25, h - .3, 'Fels', M(0, .46, .2), 0, 0) # dunkler Kern hinter den Fugen
def sockel(): stein(2.0, .66, .28, 'Werkstein', M(0, .20, 0), .04, 0); stein(2.0, .56, .19, 'Werkstein', M(0, .24, .27), .05, 0)
def gesims(z): stein(2.0, .62, .16, 'Werkstein', M(0, .22, z), .05, 0); stein(2.0, .74, .20, 'Werkstein', M(0, .17, z + .15), .06, 0)
def WandA(): sockel(); mauer(4.4, 1); gesims(4.4)
def WandB(): sockel(); mauer(4.4, 22); gesims(4.4)
def WandNische():
    sockel(); mauer(4.4, 5, tief=.30); gesims(4.4)
    for w, r, y in ((.72, .075, -.02), (.58, .04, -.05)): rohr([(x, y, z + .47) for x, z in spitzbogen(w, 1.9, 3.35)], r, 'Werkstein', 8)
    for s in (-1, 1): # Ranken, die sich um den Bogen legen
        rohr([(s * (.80 + .07 * sin(t * 9)), -.03 - .05 * cos(t * 9), .5 + t * 3.0) for t in [i / 40 for i in range(41)]], lambda t: .035 * (1.15 - .7 * t), 'Werkstein', 6)
        for k in range(5): blatt(.34, .075, 'Werkstein', M(s * .82, -.05, .9 + k * .55, 0, 0, s * (38 if k % 2 else -30)), .012, -.1)
    blatt(.62, .13, 'Werkstein', M(0, -.05, 3.55), .02, -.12)
    bm = bmesh.new(); V = [bm.verts.new((x, .135, z + .47)) for x, z in spitzbogen(.60, 1.9, 3.3)]; bm.faces.new(V); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, 'Fels')
    rohr([(.32 * cos(a), .06, 2.35 + .32 * sin(a)) for a in [i / 32 * 2 * pi for i in range(33)]], .022, 'Silber', 6)
    for k in range(7): a = pi / 2 + k * 2 * pi / 7; blatt(.24, .05, 'Silber', M(.07 * cos(a), .06, 2.35 + .07 * sin(a), 0, 0, 90 - math.degrees(a)), .01, 0)
def WandBruch():
    sockel(); mauer(4.4, 9, .75)
    for k in range(9): fels(rnd.uniform(.10, .30), 'Mauer', M(rnd.uniform(-.9, .9), rnd.uniform(-.55, -.1), rnd.uniform(.05, .3), rnd.uniform(0, 360)), 2, .4, k)
    for k in range(4): fels(rnd.uniform(.5, .8), 'Fels', M(-1 + k * .65, .75, 2.4 + k % 2 * 1.2), 3, .4, k + 40)
def WandNiedrig(): # Seiten zur Kamera hin bleiben niedrig, damit sie nichts verdecken
    sockel(); rnd.seed(4); x = -1
    for b in (.7, .75, .55): stein(b - .012, .44, rnd.uniform(.22, .34), 'Mauer', M(x + b / 2, .27, .45), .03, .01); x += b
def Schwarz(): stein(2.0, 2.0, .02, 'Leere', M(0, 0, 0), 0, 0)

# ---------------------------------------------------------------- Boden
def boden(saat, kaputt=0.):
    rnd.seed(saat); stein(2.02, 2.02, .1, 'Fels', M(0, 0, -.2), 0, 0)
    for (x, y, w, d) in {1: [(-.5, -.5, 1, 1), (.5, -.5, 1, 1), (-.5, .5, 1, 1), (.5, .5, 1, 1)], 2: [(-.34, 0, 1.32, 2), (.66, -.5, .68, 1), (.66, .5, .68, 1)], 3: [(0, -.62, 2, .76), (-.5, .38, 1, 1.24), (.5, .38, 1, 1.24)], 4: [(-.5, -.5, 1, 1), (.5, 0, 1, 2), (-.5, .5, 1, 1)]}[saat]:
        if kaputt and rnd.random() < kaputt: [fels(rnd.uniform(.12, .3), 'Boden', M(x + rnd.uniform(-.3, .3), y + rnd.uniform(-.3, .3), -.12, rnd.uniform(0, 360), s=(1, 1, .5)), 2, .4, k) for k in range(5)]
        else: stein(w - .022, d - .022, .14, 'Boden', M(x, y, -.14 + rnd.uniform(-.012, .006), 0, rnd.uniform(-.5, .5), rnd.uniform(-.5, .5)), .018, .004)
def BodenA(): boden(1)
def BodenB(): boden(2)
def BodenC(): boden(3)
def BodenD(): boden(4, .55)
def BodenSiegel(): # großes Ornament für Räume mit Schrein, 6 x 6 m
    for r, b, m in ((2.85, .16, 'Werkstein'), (1.7, .10, 'Werkstein'), (2.62, .035, 'Silber'), (1.5, .03, 'Silber')): rohr([(r * cos(a), r * sin(a), .0) for a in [i / 96 * 2 * pi for i in range(97)]], b, m, 8, flach=1)
    for k in range(7):
        a = k * 2 * pi / 7 + pi / 2
        rohr([((1.55 + 1.1 * t) * cos(a + .42 * sin(t * pi)), (1.55 + 1.1 * t) * sin(a + .42 * sin(t * pi)), .012) for t in [i / 16 for i in range(17)]], lambda t: .045 * (1.1 - .5 * t), 'Silber', 6)
        rohr([((1.55 + 1.1 * t) * cos(a - .42 * sin(t * pi)), (1.55 + 1.1 * t) * sin(a - .42 * sin(t * pi)), .012) for t in [i / 16 for i in range(17)]], lambda t: .045 * (1.1 - .5 * t), 'Silber', 6)
        dreh([(.0, .0), (.13, .0), (.12, .05), (.0, .07)], 14, 'Bronze', M(2.15 * cos(a), 2.15 * sin(a), .0))

# ---------------------------------------------------------------- Pfeiler und Einrichtung
def Pfeiler():
    dreh([(.62, 0), (.62, .16), (.55, .24), (.50, .30), (.50, .42), (.43, .50)], 24, 'Werkstein')
    for k in range(5): # verschlungene Stämme
        a0 = k * 2 * pi / 5
        rohr([((.25 + .17 * abs(t - .5) ** 1.4 * 2.2) * cos(a0 + t * 2.3), (.25 + .17 * abs(t - .5) ** 1.4 * 2.2) * sin(a0 + t * 2.3), .42 + t * 3.75) for t in [i / 26 for i in range(27)]], lambda t: .155 - .035 * sin(t * pi), 'Werkstein', 10)
    for k in range(10):
        a = k * 36; blatt(.95 if k % 2 else .75, .17, 'Werkstein', M(0, 0, 3.75, a) @ M(0, .26, 0, 0, -16), .02, .5)
    dreh([(.30, 4.1), (.40, 4.42), (.58, 4.56), (.60, 4.60)], 24, 'Werkstein'); stein(1.3, 1.3, .20, 'Werkstein', M(0, 0, 4.58), .05, .003); rohr([(.38 * cos(a), .38 * sin(a), 3.72) for a in [i / 24 * 2 * pi for i in range(25)]], .035, 'Silber', 6)
def PfeilerBruch():
    dreh([(.62, 0), (.62, .16), (.55, .24), (.50, .30), (.50, .42), (.43, .50)], 24, 'Werkstein')
    for k in range(5): a0 = k * 2 * pi / 5; h = rnd.uniform(.25, .45); rohr([(.36 * cos(a0 + t * 2.3 * h), .36 * sin(a0 + t * 2.3 * h), .42 + t * 3.75 * h) for t in [i / 12 for i in range(13)]], .15, 'Werkstein', 10)
    for k in range(7): fels(rnd.uniform(.12, .32), 'Werkstein', M(rnd.uniform(-.9, .9), rnd.uniform(-.9, .9), .1, rnd.uniform(0, 360)), 2, .4, k)
def Feuerbecken():
    for k in range(3): # drei geschwungene Beine wie Ranken
        a = k * 2 * pi / 3; rohr([((.34 - .30 * sin(t * pi * .8) + .10 * t) * cos(a + t * .9), (.34 - .30 * sin(t * pi * .8) + .10 * t) * sin(a + t * .9), t * 1.12) for t in [i / 20 for i in range(21)]], lambda t: .035 + .012 * cos(t * 6), 'Bronze', 8)
    dreh([(.03, 1.02), (.20, 1.05), (.34, 1.16), (.40, 1.30), (.42, 1.33), (.39, 1.33), (.30, 1.22), (.0, 1.17)], 28, 'Bronze')
    for k in range(9): blatt(.30, .085, 'Bronze', M(0, 0, 1.17, k * 40) @ M(0, .30, 0, 0, -28), .008, .35)
    for k in range(8): fels(rnd.uniform(.06, .11), 'Glut', M(rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), 1.27), 2, .4, k)
def Glutschrein():
    for r, h, z in ((1.05, .16, 0), (.80, .16, .16), (.56, .16, .32)): dreh([(r, z), (r, z + h - .03), (r - .03, z + h)], 40, 'Werkstein')
    for k in range(7):
        a0 = k * 2 * pi / 7; rohr([((.34 - .20 * sin(t * pi) + .05 * t) * cos(a0 + t * 1.5), (.34 - .20 * sin(t * pi) + .05 * t) * sin(a0 + t * 1.5), .46 + t * .95) for t in [i / 20 for i in range(21)]], lambda t: .062 - .012 * t, 'Werkstein', 8)
        blatt(.85, .20, 'Werkstein', M(0, 0, 1.34, k * 360 / 7) @ M(0, .27, 0, 0, -36), .018, .35); blatt(.5, .09, 'Silber', M(0, 0, 1.36, (k + .5) * 360 / 7) @ M(0, .28, 0, 0, -30), .01, .3)
    dreh([(.12, 1.34), (.34, 1.42), (.44, 1.60), (.42, 1.61), (.30, 1.50), (0, 1.47)], 30, 'Silber')
def Truhe():
    for s in (-1, 1): stein(.10, .66, .52, 'Bronze', M(s * .50, 0, .08), .02, 0)
    stein(1.0, .60, .46, 'Holz', M(0, 0, .10), .03, .004)
    for s in (-1, 1):
        for y in (-1, 1): dreh([(.0, 0), (.06, .02), (.035, .07), (.05, .11)], 10, 'Bronze', M(s * .46, y * .26, 0))
    rohr([(x, -.32, .34 + .09 * sin(x * 9)) for x in [-.42 + i * .042 for i in range(21)]], .014, 'Silber', 6); rohr([(x, -.32, .34 - .09 * sin(x * 9)) for x in [-.42 + i * .042 for i in range(21)]], .014, 'Silber', 6)
    dreh([(0, 0), (.09, 0), (.08, .03), (0, .05)], 16, 'Silber', M(0, -.30, .46, 0, 90))
def TruheDeckel(): # Drehpunkt an der hinteren Kante
    bm = bmesh.new(); R = []
    for x in (-.52, .52): R.append([bm.verts.new((x, -.33 - .33 * cos(a) , .24 * sin(a))) for a in [i / 12 * pi for i in range(13)]])
    for i in range(12): bm.faces.new((R[0][i], R[0][i + 1], R[1][i + 1], R[1][i]))
    bm.faces.new(R[0]); bm.faces.new(R[1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, 'Holz', None, False)
    for x in (-.50, -.18, .18, .50): rohr([(x, -.33 - .345 * cos(a), .255 * sin(a)) for a in [i / 14 * pi for i in range(15)]], .022, 'Bronze' if abs(x) > .3 else 'Silber', 6)
def Netz(): # Fläche, Fadenbild kommt aus der Textur; leicht durchhängend, 2 x 2 m, Mitte im Ursprung
    bm = bmesh.new(); n = 10; G = [[bm.verts.new((-1 + 2 * i / n, .28 * (1 - (2 * i / n - 1) ** 2) * (1 - (2 * j / n - 1) ** 2), -1 + 2 * j / n)) for i in range(n + 1)] for j in range(n + 1)]
    uv = bm.loops.layers.uv.new('UVMap')
    for j in range(n):
        for i in range(n):
            fc = bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
            for l in fc.loops: l[uv].uv = ((l.vert.co.x + 1) / 2, (l.vert.co.z + 1) / 2)
    ab(bm, 'Netz', None, True)
def Kokon():
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=36, radius=1)
    for v in bm.verts: q = v.co.copy(); s = 1 + .10 * sin(q.z * 26 + 3 * math.atan2(q.y, q.x)) * .5 + .12 * noise.noise(q * 2.2); v.co = Vector((q.x * .33 * s * (1 + .25 * (q.z < 0) * -q.z), q.y * .30 * s, q.z * .92))
    ab(bm, 'Kokon', M(0, 0, 1.0), True)
    for k in range(9): a = rnd.uniform(0, 6.28); rohr([(.28 * cos(a) * (1 - t) + t * 1.1 * cos(a), .26 * sin(a) * (1 - t) + t * 1.1 * sin(a), lerp(rnd.uniform(.4, 1.6), 0, t) - .25 * sin(t * pi) * 0) for t in (0, .5, 1)], .008, 'Kokon', 4)
def Schutt():
    rnd.seed(12)
    for k in range(16): a, r = rnd.uniform(0, 6.28), rnd.uniform(0, .95); fels(rnd.uniform(.08, .30) * (1.2 - r), 'Mauer' if k % 3 else 'Fels', M(r * cos(a), r * sin(a), .05, rnd.uniform(0, 360)), 2, .4, k)
    for k in range(4): stein(.5, .3, .28, 'Mauer', M(rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), .05, rnd.uniform(0, 360), rnd.uniform(-30, 30), rnd.uniform(-20, 20)), .04, .03, kaputt=.3)
def Grab(): # Steinsarg der namenlosen Gräber
    stein(1.0, 2.2, .18, 'Werkstein', M(), .04, 0); stein(.84, 2.0, .55, 'Werkstein', M(0, 0, .17), .04, .004); stein(1.0, 2.16, .16, 'Werkstein', M(.10, .05, .72, 5), .05, .004)
    rohr([(.1 + .30 * cos(a), .05 + .75 * sin(a), .885) for a in [i / 40 * 2 * pi for i in range(41)]], .022, 'Silber', 6)
def Kette():
    for k in range(16): rohr([((.055 * cos(a) if k % 2 else 0), (0 if k % 2 else .055 * cos(a)), -k * .13 + .085 * sin(a)) for a in [i / 12 * 2 * pi for i in range(13)]], .014, 'Bronze', 5)
def Treppe(): # Abgang zur nächsten Halle, 4 x 4 m, führt nach unten (+Y)
    for k in range(9): stein(2.6, .44, .30, 'Werkstein', M(0, -1.75 + k * .42, -.30 - k * .27), .03, .006)
    for s in (-1, 1): stein(.35, 4.0, 3.2, 'Mauer', M(s * 1.5, 0, -3.1), .04, 0); stein(.46, 4.1, .20, 'Werkstein', M(s * 1.5, 0, .10), .04, 0); dreh([(.24, .3), (.20, .4), (.14, .9), (.22, 1.05), (.10, 1.2), (0, 1.42)], 14, 'Werkstein', M(s * 1.5, -1.85, 0))
    stein(3.4, .3, 3.2, 'Leere', M(0, 2.0, -3.1), 0, 0)
def Bogentor(): # Durchgang zwischen Räumen, 4 m lichte Weite
    for s in (-1, 1): dreh([(.44, 0), (.44, .3), (.34, .42), (.30, .6)], 20, 'Werkstein', M(s * 2.0, 0, 0))
    for r, y in ((.20, 0), (.09, -.24), (.09, .24)): rohr([(x, y, z + .3) for x, z in spitzbogen(2.0, 2.3, 4.6, 18)], r, 'Werkstein', 10)
    for s in (-1, 1):
        for k in range(7): blatt(.55, .12, 'Werkstein', M(s * (2.0 - .02 * k), -.2, .9 + k * .36, 0, 0, s * (30 if k % 2 else -34)), .015, -.12)
    blatt(1.0, .22, 'Werkstein', M(0, -.05, 4.75), .03, 0); blatt(.6, .12, 'Silber', M(0, -.12, 4.85), .02, 0)
def Siegeltuer(): # verschließt das Tor zur Mutterhalle, bis die Flammen brennen
    bm = bmesh.new(); V = [bm.verts.new((x, 0, z)) for x, z in spitzbogen(1.82, 2.5, 4.55, 18)]; f = bm.faces.new(V); g = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in g['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, .22, 0)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, 'Werkstein')
    for r in (.95, .80): rohr([(r * cos(a), -.02, 2.1 + r * sin(a)) for a in [i / 60 * 2 * pi for i in range(61)]], .035, 'Silber', 6)
    for k in range(7):
        a = pi / 2 + k * 2 * pi / 7; blatt(.62, .13, 'Silber', M(.16 * cos(a), -.03, 2.1 + .16 * sin(a), 0, 0, 90 - math.degrees(a)), .02, 0); dreh([(0, 0), (.085, 0), (.06, .04), (0, .055)], 14, 'Glut', M(.875 * cos(a), -.02, 2.1 + .875 * sin(a), 0, 90))
    rohr([(0, -.02, z) for z in (.05, .6, 1.05)], .03, 'Silber', 6); rohr([(0, -.02, z) for z in (3.15, 3.8, 4.4)], .03, 'Silber', 6)

TEILE = [WandA, WandB, WandNische, WandBruch, WandNiedrig, BodenA, BodenB, BodenC, BodenD, BodenSiegel, Pfeiler, PfeilerBruch, Feuerbecken, Glutschrein, Truhe, TruheDeckel, Netz, Kokon, Schutt, Grab, Kette, Treppe, Bogentor, Siegeltuer]
def fuege(name):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in teile: o.select_set(True)
    bpy.context.view_layer.objects.active = teile[0]
    if len(teile) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = name; me = o.data
    if name != 'Netz': # Würfelprojektion in Metern
        uv = me.uv_layers.active or me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            n = p.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            for li in p.loop_indices: c = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = ((c.y, c.z) if ax == 0 else (c.x, c.z) if ax == 1 else (c.x, c.y)); uv.data[li].uv = uv.data[li].uv * .5
    teile.clear(); return o
if __name__ == '__main__':
    neu(); fertig = []
    for i, f in enumerate(TEILE): rnd.seed(i); f(); fertig.append(fuege(f.__name__))
    for o in fertig: print('##', o.name, len(o.data.polygons), [round(x, 2) for x in o.dimensions])
    if 'Bild' in sys.argv:
        s = bpy.context.scene
        for i, o in enumerate(fertig): o.location = ((i % 8) * 5.5, -(i // 8) * 7, 0)
        cam = bpy.data.objects.new('K', bpy.data.cameras.new('K')); s.collection.objects.link(cam); cam.location = (19, -38, 24); cam.rotation_euler = (radians(56), 0, 0); cam.data.lens = 34; s.camera = cam
        for e, r, c in ((3.2, (50, 0, 35), (1, .9, .75)), (1.2, (60, 0, -120), (.5, .6, 1))): l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'SUN')); l.data.energy = e; l.data.color = c; l.rotation_euler = [radians(x) for x in r]; s.collection.objects.link(l)
        s.world = bpy.data.worlds.new('W'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.03, .035, .05, 1); s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = 1900, 1000; s.render.filepath = '/tmp/hallen.png'; bpy.ops.render.render(write_still=True)
    else:
        os.makedirs(OUT, exist_ok=True)
        for o in fertig:
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o
            o.data.transform(Matrix.Rotation(pi, 4, 'Z'))  # Schauseite zeigt in Unity nach -Z
            bpy.ops.export_scene.fbx(filepath=OUT + o.name + '.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
