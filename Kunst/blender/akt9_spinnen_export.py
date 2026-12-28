"""Die Spinnen von Akt IX und die Seidenarme der Amme in Einzelteilen, die Beine rechnet das Spiel (Gegner.cs, Spinne).
blender -b --factory-startup -P akt9_spinnen_export.py -- [Einbau]                    alle Teile ausgeben
blender -b --factory-startup -P akt9_spinnen_export.py -- Bild Reitspinne|Spiegelspinne|Spiegelkoenigin|Amme|Spiel     Prüfbilder
Reitspinne      ReitspinneBody/Abdomen/LegCoxa/LegFemur/LegTibia: die Teile der Spinne ausgedünnt und gesattelt, ganzes Tier unter 35.000 Dreiecken
Spiegelspinne   SpiegelspinneBody/Abdomen/LegCoxa/LegFemur/LegTibia, glatt und blank
Spiegelkoenigin SpiegelkoeniginBody/Abdomen/LegCoxa/LegFemur/LegTibia, geschliffener schwarzer Kristall
Amme            AmmeArmOben, AmmeArmUnten, AmmeHand: Gelenk im Ursprung, Verlauf entlang +x, Handfläche nach -z
Maße wie bei der Webmutter: Hüfte .35, Schenkel 1.5, Schiene 2.1 entlang +x, +z oben; der Leib blickt nach -y, der Hinterleib sitzt bei (0, .62, .05)."""
import bpy, bmesh, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from math import sin, cos, pi
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/Nachtjahre/Bausatz/')) + '/'; ROH = '/tmp/akt9/kit/'; os.makedirs(ROH, exist_ok=True)
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0., min(1., (x - a) / (b - a)))); lerp = lambda a, b, t: a + (b - a) * t
# Name: Farbe, Metall, Glätte, Leuchten. Dieselben Werte stehen als Vorschlag für HallenBauer.cs im Bericht
FARBEN = dict(KoeniginKristall=((.010, .011, .020), .25, .95, None), KoeniginKante=((.115, .135, .210), .40, .84, None), KoeniginPanzer=((.012, .013, .022), .35, .93, None), KoeniginGlut=((.10, .14, .24), 0, .8, (.45, .62, 1.)), Seide=((.62, .61, .68), 0, .52, None), SattelTuch=((.085, .022, .110), 0, .16, None), Leder=((.075, .048, .032), 0, .30, None), Silber=((.45, .47, .54), 1, .70, None), Panzer=((.050, .040, .068), .15, .80, None), Fleisch=((.26, .06, .13), 0, .55, None), Glut=((.1, .02, .1), 0, .5, (.62, .20, 1.)))
def werkstoff(n):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; f, me, gl, li = FARBEN[n]; p.inputs[0].default_value = (*f, 1); p.inputs['Metallic'].default_value = me; p.inputs['Roughness'].default_value = 1 - gl
    if li: p.inputs['Emission Color'].default_value = (*li, 1); p.inputs['Emission Strength'].default_value = 1.5
    return m

class Bau:
    """Sammelt Flächen mit Werkstoffnamen, macht daraus ein Netz mit einfachen UV"""
    def __init__(s): s.bm = bmesh.new(); s.mat = []
    def m(s, n): s.mat += [] if n in s.mat else [n]; return s.mat.index(n)
    def netz(s, V, F, mat, glatt=False, kante=None, breit=.008):
        """Ein Stück: Normale nach außen, auf Wunsch gefaste Kanten in eigenem Werkstoff"""
        b = bmesh.new(); vs = [b.verts.new(v) for v in V]
        for f in F:
            try: b.faces.new([vs[i] for i in f])
            except ValueError: pass
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces); k = s.m(mat)
        for f in b.faces: f.material_index = k; f.smooth = glatt
        if kante:
            ed = [e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .16]; q = s.m(kante); r = bmesh.ops.bevel(b, geom=ed, offset=breit, offset_type='OFFSET', segments=1, profile=.5, affect='EDGES', clamp_overlap=True, material=q)
            for f in b.faces: f.smooth = glatt
        me = bpy.data.meshes.new('t'); b.to_mesh(me); b.free(); s.bm.from_mesh(me); bpy.data.meshes.remove(me)
    def zug(s, S, n, mat, spitz=(None, None), dreh=True, achse='y', **k):
        """Querschnitte S = [(lage, mitte1, mitte2, breite, oben, unten)] zu einem geschliffenen Körper verbinden. dreh: versetzte Ecken, also Dreiecksschliff"""
        V, F = [], []; P = (lambda l, a, b: Vector((a, l, b))) if achse == 'y' else (lambda l, a, b: Vector((l, a, b)))
        for i, (l, a, b, w, o, u) in enumerate(S):
            for j in range(n): q = (j + (.5 if dreh and i % 2 else 0)) / n * 2 * pi; V.append(P(l, a + sin(q) * w, b + cos(q) * (o if cos(q) > 0 else u)))
        for i in range(len(S) - 1):
            for j in range(n):
                a, b, c, d = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n
                F += ([(a, b, c), (b, d, c)] if i % 2 == 0 else [(a, b, d), (a, d, c)]) if dreh else [(a, b, d, c)]
        for e, (sp, i) in enumerate(zip(spitz, (0, len(S) - 1))):
            R = [i * n + j for j in range(n)]
            if sp is None: F.append(tuple(R))
            else: V.append(Vector(sp)); F += [(R[j], R[(j + 1) % n], len(V) - 1) for j in range(n)]
        s.netz(V, F, mat, **k)
    def splitter(s, p, d, L, r, mat='KoeniginKristall', n=5, bieg=Vector(), flach=.6, kante='KoeniginKante', breit=.0034, saat=0):
        """Kristallsplitter: schmaler Fuß, Bauch im unteren Drittel, lange schräge Spitze"""
        p, d = Vector(p), Vector(d).normalized(); e1 = d.cross(Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((0, 1, 0))).normalized(); e2 = d.cross(e1); V, F = [], []; c = lambda t: p + d * (L * t) + Vector(bieg) * (L * t * t)
        for i, (t, w) in enumerate(((0, .62), (.30, 1.), (.72, .66))):
            for j in range(n): q = (j + saat * .3) / n * 2 * pi; V.append(c(t + .05 * sin(j * 2.4 + saat) * (i > 0)) + (e1 * cos(q) + e2 * sin(q) * flach) * r * w)
        V.append(c(1)); [F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)) for i in range(2) for j in range(n)]; F += [(2 * n + j, 2 * n + (j + 1) % n, 3 * n) for j in range(n)]; F.append(tuple(range(n))); s.netz(V, F, mat, kante=kante, breit=breit)
    def raute(s, p, r, mat='KoeniginGlut', d=(1, 1, 1)): p = Vector(p); s.netz([p + Vector(v) * r for v in ((d[0], 0, 0), (-d[0], 0, 0), (0, d[1], 0), (0, -d[1], 0), (0, 0, d[2]), (0, 0, -d[2]))], [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], mat)
    def kugel(s, p, r, mat, u=10, v=6, d=(1, 1, 1)):
        p = Vector(p); V = [p + Vector((d[0] * sin(b / v * pi) * cos(a / u * 2 * pi), d[1] * sin(b / v * pi) * sin(a / u * 2 * pi), d[2] * cos(b / v * pi))) * r for b in range(1, v) for a in range(u)] + [p + Vector((0, 0, d[2] * r)), p - Vector((0, 0, d[2] * r))]; q = len(V)
        s.netz(V, [(b * u + a, b * u + (a + 1) % u, (b + 1) * u + (a + 1) % u, (b + 1) * u + a) for b in range(v - 2) for a in range(u)] + [(a, (a + 1) % u, q - 2) for a in range(u)] + [((v - 2) * u + a, (v - 2) * u + (a + 1) % u, q - 1) for a in range(u)], mat, glatt=True)
    def schnur(s, P, r, mat, n=5, zu=False, flach=1., auf=None):
        """Schlauch entlang P; auf: Richtung, in der ein flaches Band dünn ist"""
        P = [Vector(p) for p in P]; N = len(P); V, F = [], []; r = r if callable(r) else (lambda t, r=r: r)
        for i, p in enumerate(P):
            d = (P[(i + 1) % N if zu else min(i + 1, N - 1)] - P[(i - 1) % N if zu else max(i - 1, 0)]).normalized(); h = (auf(p) if auf else Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))); e1 = d.cross(h).normalized(); e2 = e1.cross(d); V += [p + (e1 * cos(j / n * 2 * pi) * flach + e2 * sin(j / n * 2 * pi)) * r(i / max(1, N - 1)) for j in range(n)]
        for i in range(N if zu else N - 1): F += [(i * n + j, i * n + (j + 1) % n, (i + 1) % N * n + (j + 1) % n, (i + 1) % N * n + j) for j in range(n)]
        if not zu: F += [tuple(range(n)), tuple(range((N - 1) * n, N * n))]
        s.netz(V, F, mat, glatt=n > 4)
    def blatt(s, f, nu, nv, dick, mat, glatt=True):
        """Dicke Fläche f(u, v); die Dicke geht entgegen der Normalen"""
        P = [[Vector(f(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]; N = lambda i, j: (P[j][min(i + 1, nu)] - P[j][max(i - 1, 0)]).cross(P[min(j + 1, nv)][i] - P[max(j - 1, 0)][i]).normalized(); w = nu + 1; V = [p for r in P for p in r] + [P[j][i] - N(i, j) * dick for j in range(nv + 1) for i in range(w)]; g = w * (nv + 1); F = []
        for j in range(nv):
            for i in range(nu): a = j * w + i; F += [(a, a + 1, a + w + 1, a + w), (g + a, g + a + w, g + a + w + 1, g + a + 1)]
        for i in range(nu): F += [(i, g + i, g + i + 1, i + 1), (nv * w + i, nv * w + i + 1, g + nv * w + i + 1, g + nv * w + i)]
        for j in range(nv): F += [(j * w, (j + 1) * w, g + (j + 1) * w, g + j * w), (j * w + nu, g + j * w + nu, g + (j + 1) * w + nu, (j + 1) * w + nu)]
        s.netz(V, F, mat, glatt)
    def fertig(s, name):
        me = bpy.data.meshes.new(name); uv = s.bm.loops.layers.uv.verify()
        for f in s.bm.faces:
            a = max(range(3), key=lambda i: abs(f.normal[i]))
            for l in f.loops: c = l.vert.co; l[uv].uv = (c[(a + 1) % 3], c[(a + 2) % 3])
        s.bm.to_mesh(me); s.bm.free(); [me.materials.append(werkstoff(n)) for n in s.mat]; o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
        if any(p.use_smooth for p in me.polygons): bpy.context.view_layer.objects.active = o; o.select_set(True); me.set_sharp_from_angle(angle=math.radians(52)); o.select_set(False)
        return o
    def baum(s): return BVHTree.FromBMesh(s.bm)

# ---------- Spiegelkönigin ----------
def koenigin_leib():
    b = Bau(); b.zug([(-1.00, 0, .02, .20, .15, .17), (-.74, 0, .04, .34, .30, .24), (-.40, 0, .04, .50, .42, .28), (-.02, 0, .03, .55, .44, .29), (.32, 0, .02, .40, .30, .25), (.56, 0, .03, .19, .16, .16)], 9, 'KoeniginKristall', ((0, -1.13, -.03), (0, .68, .04)), kante='KoeniginKante', breit=.0050)
    for i, (w, L) in enumerate(((0, .86), (.36, .70), (-.36, .70), (.74, .54), (-.74, .54), (1.12, .36), (-1.12, .36))): b.splitter((sin(w) * .26, -.46 + .06 * abs(w), .26 + cos(w) * .14), (sin(w) * .85, .30, cos(w)), L, .070 - .010 * abs(w), saat=i, bieg=(0, .16, 0)) # Krone: sieben Splitter, der mittlere am höchsten
    for i, w in enumerate((.18, -.18, .55, -.55, .93, -.93)): b.splitter((sin(w) * .25, -.60, .22 + cos(w) * .10), (sin(w) * .9, -.10, cos(w)), .24, .034, saat=i + 9)
    for sd in (1, -1):
        for x, y, z, r in ((.075, -1.055, .095, .048), (.170, -.955, .165, .040), (.240, -.850, .115, .032), (.100, -.950, .245, .028)): b.raute((sd * x, y, z), r, d=(.9, 1, 1.1))
        b.splitter((sd * .11, -1.00, -.08), (sd * .10, -.55, -1), .52, .072, bieg=(-sd * .06, .42, -.10), saat=3); b.splitter((sd * .13, -.98, -.02), (sd * .35, -1, -.05), .20, .055, saat=5) # Kieferklauen
        P = [Vector((sd * .24, -.90, -.10)), Vector((sd * .42, -1.18, .06)), Vector((sd * .36, -1.42, -.22))]; b.splitter(P[0], P[1] - P[0], (P[1] - P[0]).length * 1.15, .042, n=5); b.splitter(P[1], P[2] - P[1], (P[2] - P[1]).length * 1.25, .034, n=5) # Taster
        for k in range(4): w = math.radians((38, 72, 106, 142)[k]); b.splitter((sd * sin(w) * .36, -cos(w) * .50, .06), (sd * sin(w), -cos(w), .75), .20, .055, saat=k) # Hüftkragen
    for k in range(3): b.splitter((0, -.10 + .20 * k, .40 - .05 * k), (0, .55, 1), .30 - .04 * k, .042, saat=k)
    b.schnur([(sin(i / 9 * 2 * pi) * .20, .575, .035 + cos(i / 9 * 2 * pi) * .17) for i in range(9)], .020, 'KoeniginGlut', 4, True); return b.fertig('SpiegelkoeniginBody')
def koenigin_hinterleib():
    b = Bau(); b.zug([(.06, 0, .05, .13, .12, .12), (.26, 0, .11, .44, .38, .28), (.58, 0, .21, .74, .62, .42), (.98, 0, .29, .84, .72, .48), (1.34, 0, .31, .62, .54, .40), (1.62, 0, .28, .30, .28, .24)], 11, 'KoeniginKristall', ((0, -.06, .02), (0, 1.90, .20)), kante='KoeniginKante', breit=.0060); T = b.baum()
    def an(a, y): d = Vector((sin(a), 0, cos(a))); h = T.ray_cast(Vector((0, y, .25)) + d * 2, -d)[0]; return h, d
    for i, (y, a, L) in enumerate([(.34, 0, .44), (.62, 0, .62), (.92, 0, .74), (1.22, 0, .62), (1.50, 0, .42)] + [(y, sd * .62, L) for y, L in ((.46, .32), (.78, .48), (1.10, .48), (1.40, .30)) for sd in (1, -1)] + [(y, sd * 1.22, L) for y, L in ((.60, .20), (.98, .30), (1.32, .20)) for sd in (1, -1)]): h, d = an(a, y); b.splitter(h - d * .05, d + Vector((0, .62, 0)), L, .062 + .05 * L, saat=i, bieg=(0, .12, 0)) # Mantel aus Splittern
    for sd in (1, -1): # Licht im Schliff: Rauten entlang der Flanke, dort sitzt der Kern
        for k in range(6): y = .30 + .22 * k; h, d = an(sd * (1.62 + .10 * sin(k)), y); b.raute(h + d * .004, .050 - .004 * abs(k - 2.5), d=(.45, 1.7, .8))
    for sd in (1, -1): b.splitter((sd * .06, 1.72, .10), (sd * .25, 1, -.35), .24, .034)
    return b.fertig('SpiegelkoeniginAbdomen')
def koenigin_bein(t):
    b = Bau()
    if t == 'Coxa': b.zug([(-.02, 0, 0, .085, .085, .085), (.12, 0, .01, .125, .13, .115), (.30, 0, 0, .080, .085, .08)], 6, 'KoeniginKristall', ((-.09, 0, 0), (.40, 0, 0)), achse='x', kante='KoeniginKante', breit=.0042); b.splitter((.10, 0, .10), (.35, 0, 1), .16, .038)
    if t == 'Femur':
        b.zug([(-.01, 0, 0, .060, .065, .065), (.16, 0, .015, .085, .125, .095), (.62, 0, .015, .070, .110, .075), (1.18, 0, .005, .055, .085, .065), (1.42, 0, .01, .075, .100, .075)], 6, 'KoeniginKristall', ((-.09, 0, 0), (1.57, 0, 0)), achse='x', kante='KoeniginKante', breit=.0042)
        for i, (x, L) in enumerate(((.24, .20), (.52, .26), (.82, .22), (1.10, .16))): b.splitter((x, 0, .09), (.75, 0, 1), L, .040, flach=.35, saat=i)
        b.splitter((1.40, 0, .06), (.42, 0, 1), .44, .058, flach=.5, bieg=(-.15, 0, 0)); b.raute((1.50, 0, 0), .072, d=(.6, 1.05, 1.05))
    if t == 'Tibia':
        b.zug([(.02, 0, 0, .060, .065, .06), (.24, 0, .01, .070, .105, .07), (.80, 0, .005, .048, .075, .055), (1.45, 0, 0, .034, .050, .042)], 5, 'KoeniginKristall', ((-.07, 0, 0), (2.24, 0, 0)), achse="x", kante='KoeniginKante', breit=.005)
        for i, (x, L) in enumerate(((.30, .20), (.62, .16), (.96, .13))): b.splitter((x, 0, .06), (.85, 0, 1), L, .030, flach=.35, saat=i)
        b.splitter((1.30, 0, -.03), (.9, 0, -.55), .16, .020, flach=.5)
    return b.fertig('SpiegelkoeniginLeg' + t)

# ---------- Spiegelspinne: klein, glatt, blank, ohne Dornen ----------
def spiegel_leib():
    b = Bau(); K = lambda S, n, sp, m='KoeniginPanzer': b.zug(S, n, m, sp, dreh=False, glatt=True); K([(-.92, 0, .00, .16, .13, .13), (-.74, 0, .02, .33, .26, .21), (-.42, 0, .03, .47, .36, .27), (-.04, 0, .03, .50, .37, .28), (.32, 0, .02, .38, .27, .23), (.56, 0, .02, .17, .14, .14)], 16, ((0, -1.00, -.02), (0, .66, .03)))
    for sd in (1, -1):
        for x, y, z, r in ((.085, -.905, .125, .052), (.200, -.800, .160, .040), (.075, -.790, .235, .030)): b.kugel((sd * x, y, z), r, 'KoeniginGlut', 8, 5)
        b.schnur([(sd * .10, -.86, -.04), (sd * .12, -.97, -.08), (sd * .13, -1.03, -.16), (sd * .12, -1.045, -.25), (sd * .10, -1.02, -.34), (sd * .07, -.97, -.42)], lambda t: .070 * (1 - t) ** .7 + .006, 'KoeniginPanzer', 10); b.schnur([(sd * .22, -.80, -.08), (sd * .31, -.92, .00), (sd * .36, -1.03, .02), (sd * .37, -1.12, -.03), (sd * .33, -1.20, -.16)], lambda t: .036 * (1 - .5 * t), 'KoeniginPanzer', 8)
    b.schnur([(sin(a) * .505 * (1 + .01), -.22 + .30 * cos(a) ** 2 - .06, .04 + cos(a) * .375) for a in [lerp(-1.45, 1.45, i / 14) for i in range(15)]], .012, 'KoeniginKante', 4); return b.fertig('SpiegelspinneBody')
def spiegel_hinterleib():
    b = Bau(); S = []
    for i in range(1, 11): t = i / 11; r = sin(t ** .82 * pi) ** .62; S.append((lerp(0, 1.62, t), 0, .05 + .24 * smooth(0, .6, t), .74 * r, .68 * r, .56 * r))
    b.zug(S, 18, 'KoeniginPanzer', ((0, -.03, .04), (0, 1.66, .27)), dreh=False, glatt=True); T = b.baum()
    for a0 in (-.42, .42): # zwei feine blanke Nähte über den Rücken
        P = [T.ray_cast(Vector((sin(a0 * sin(t * pi)) * 2, lerp(.14, 1.50, t), .25 + cos(a0 * sin(t * pi)) * 2)), -Vector((sin(a0 * sin(t * pi)), 0, cos(a0 * sin(t * pi)))))[0] for t in [i / 14 for i in range(15)]]; b.schnur(P, .011, 'KoeniginKante', 4)
    for sd in (1, -1): b.schnur([(sd * .04, 1.60, .22), (sd * .07, 1.76, .17)], lambda t: .034 * (1 - .8 * t), 'KoeniginPanzer', 6)
    return b.fertig('SpiegelspinneAbdomen')
def spiegel_bein(t):
    b = Bau(); K = lambda S, sp: b.zug([(x, 0, 0, r, r, r) for x, r in S], 8, 'KoeniginPanzer', sp, dreh=False, glatt=True, achse='x')
    if t == 'Coxa': K([(-.04, .075), (.06, .112), (.20, .095), (.32, .070)], ((-.09, 0, 0), (.38, 0, 0)))
    if t == 'Femur': K([(-.03, .052), (.08, .082), (.40, .086), (.90, .062), (1.32, .050), (1.44, .072), (1.52, .060)], ((-.07, 0, 0), (1.56, 0, 0))); b.schnur([(1.36, .055 * cos(a), .055 * sin(a)) for a in [i / 8 * 2 * pi for i in range(8)]], .010, 'KoeniginKante', 4, True)
    if t == 'Tibia': K([(-.02, .052), (.10, .064), (.55, .048), (1.20, .030), (1.80, .016)], ((-.07, 0, 0), (2.10, 0, 0)))
    return b.fertig('SpiegelspinneLeg' + t)

# ---------- Reitspinne ----------
def lade_teil(n): bpy.ops.import_scene.fbx(filepath=KIT + n + '.fbx'); o = bpy.context.selected_objects[0]; o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4); o.select_set(False); return o
def ausputzen(n, weg):
    """Vorhandenes Teil laden und lose Stücke (Dornen, Eier) entfernen, für die weg(kleinster, größter, Mitte, Werkstoffe) gilt"""
    o = lade_teil(n); bm = bmesh.new(); bm.from_mesh(o.data); offen = set(bm.verts); fort = []
    while offen:
        st = [offen.pop()]; g = []
        while st: q = st.pop(); g.append(q); nn = [x for x in (e.other_vert(q) for e in q.link_edges) if x in offen]; st += nn; offen -= set(nn)
        lo, hi = (Vector([f(v.co[i] for v in g) for i in range(3)]) for f in (min, max))
        if len(g) < 1000 and weg(lo, hi, (lo + hi) / 2, {f.material_index for v in g for f in v.link_faces}): fort += g
    bmesh.ops.delete(bm, geom=fort, context='VERTS'); b = Bau(); b.bm = bm; b.mat = [m.name.split('.')[0] for m in o.data.materials]; bpy.data.objects.remove(o); return b
def leicht(b, ziel, name):
    """Fertigstellen und auf ziel Dreiecke ausdünnen. Leuchtadern und die Grenzen der Werkstoffe zählen dabei mehr als glatter Panzer"""
    bmesh.ops.triangulate(b.bm, faces=b.bm.faces); bmesh.ops.remove_doubles(b.bm, verts=b.bm.verts, dist=1e-5); glut = [i for i, n in enumerate(b.mat) if n.endswith('Glut')]; o = b.fertig(name); me = o.data; W = {}
    bm = bmesh.new(); bm.from_mesh(me); offen = set(bm.verts); klein = {} # lose Dornen: je kleiner das Stück, desto vorsichtiger
    while offen:
        q = [offen.pop()]; st = []
        while q: v = q.pop(); st.append(v); n = [x for x in (e.other_vert(v) for e in v.link_edges) if x in offen]; q += n; offen -= set(n)
        if len(st) < 90: klein.update({v.index: .22 for v in st})
    bm.free()
    for p in me.polygons:
        for v in p.vertices: W.setdefault(v, set()).add(p.material_index)
    g = o.vertex_groups.new(name='halt'); [g.add([v], .10 if m & set(glut) else .55 if len(m) > 1 else klein.get(v, 1.), 'REPLACE') for v, m in W.items()]
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, ziel / len(me.polygons)); d.vertex_group = 'halt'; d.vertex_group_factor = 1.; d.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d'); o.vertex_groups.clear(); me = o.data; me.validate()
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(50)); return o
def reit_bein(t): return leicht(ausputzen('SpinneLeg' + t, lambda *a: False), dict(Coxa=300, Femur=880, Tibia=900)[t], 'ReitspinneLeg' + t)
SITZ = Vector((0, .06, .56)) # Mitte der Sitzfläche im Raum des Leibes (Blender), im Spiel (0, .56, -.06) am Leib
def reit_leib():
    b = ausputzen('SpinneBody', lambda lo, hi, c, m: m == {0} and c.y > -.62 and c.z > .10); T = b.baum()
    auf = lambda x, y: (lambda h: h.z if h is not None else -.05)(T.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1)))[0]); hoch = lambda x, y: max(auf(x + dx, y + dy) for dx in (-.05, 0, .05) for dy in (-.05, 0, .05))
    def decke(u, v): x = (u - .5) * 2; a = x * 1.30; y = lerp(-.36, .52, v) + .05 * (1 - x * x) * (2 * v - 1); d = Vector((sin(a), 0, cos(a))); H = [T.ray_cast(Vector((0, y + dy, .02)) + (Vector((sin(a + da), 0, cos(a + da)))) * 1.2, -Vector((sin(a + da), 0, cos(a + da))))[0] for dy in (-.05, 0, .05) for da in (-.08, 0, .08)]; r = max([(h - Vector((0, h.y, .02))).length for h in H if h is not None] + [.30]); return Vector((0, y, .02)) + d * (min(r, .56) + .030)
    b.blatt(decke, 22, 12, .014, 'SattelTuch'); q = lambda u, v, h: Vector(decke(u, v)) + (Vector(decke(u, v)) - Vector((0, decke(u, v)[1], .02))).normalized() * h
    rand = [q(i / 22, 0, .002) for i in range(23)] + [q(1, i / 12, .002) for i in range(1, 13)] + [q(1 - i / 22, 1, .002) for i in range(1, 23)] + [q(0, 1 - i / 12, .002) for i in range(1, 12)]; b.schnur(rand, .013, 'Silber', 4, True)
    for sd in (0, 1): # Fransen am unteren Rand
        for i in range(9): p = q(sd, (i + .5) / 9, 0); b.schnur([p, p + Vector(((sd * 2 - 1) * .012, 0, -.10))], lambda t: .010 * (1.2 - .5 * t), 'Silber', 4)
    base = max(hoch(x, y) for x in (-.1, 0, .1) for y in (-.1, .06, .2)); top = SITZ.z
    def sitz(u, v): # Sattel: tiefer Sitz, vorn und hinten hochgezogen, Seitenblätter
        x = (u - .5) * 2; y = lerp(-.27, .40, v); bug, heck = math.exp(-((v - .02) / .13) ** 2), smooth(.62, 1., v) ** 1.3; w = lerp(.145, .235, smooth(.05, .75, v)); s_ = abs(x); z = top + .012 + .16 * bug * (1 - .55 * s_ ** 2) + .21 * heck * (1 - .45 * s_ ** 2) - .115 * s_ ** 2.4; return Vector((x * w * (1 + .12 * s_), y - .05 * bug + .07 * heck, z))
    b.blatt(sitz, 14, 16, .045, 'Leder'); b.schnur([sitz(i / 14, 1) for i in range(15)], .020, 'Silber', 5); b.schnur([sitz(i / 14, 0) for i in range(15)], .018, 'Silber', 5)
    kn = Vector(sitz(.5, 0)); b.schnur([kn + Vector((0, .01, -.02)), kn + Vector((0, -.05, .06)), kn + Vector((0, -.045, .125))], lambda t: .026 - .006 * t, 'Leder', 7); b.kugel(kn + Vector((0, -.045, .135)), .034, 'Silber', 8, 5) # Knauf
    b.zug([(y, 0, (top + base) / 2 - .05, .19, max(.03, (top - base) / 2 + .06), .12) for y in (-.24, -.05, .16, .36)], 10, 'Leder', dreh=False, glatt=True) # Unterbau füllt bis zur Decke
    for sd in (1, -1): # Seitenblatt, Kniekissen, Fußschlaufe
        rr = lambda a, y, h: (lambda k: k)(q(.5 + sd * a / 2.60, (y + .36) / .88, h)); b.blatt(lambda u, v: rr(lerp(.36, 1.12, v), .02 + (u - .5) * lerp(.40, .26, v) * (1 - .35 * v ** 6), .022 + .010 * sin(u * pi)), 8, 8, .014, 'Leder')
        b.zug([(-.50, sd * .425, .385, .050, .040, .030), (-.46, sd * .430, .365, .095, .055, .050), (-.36, sd * .440, .335, .105, .042, .070), (-.10, sd * .465, .325, .095, .036, .075), (.12, sd * .495, .320, .080, .036, .060), (.17, sd * .500, .322, .050, .026, .034)], 12, 'Leder', dreh=False, glatt=True) # Kniekissen unter dem Schienbein
        b.schnur([(sd * .345, -.44, .39), (sd * .36, -.47, .43), (sd * .43, -.50, .445), (sd * .51, -.47, .42), (sd * .535, -.43, .37)], .016, 'Silber', 5); m = Vector((sd * .553, .285, .385)); d = Vector((sd * .15, .86, -.42)).normalized(); e1 = d.cross(Vector((0, 0, 1))).normalized(); e2 = e1.cross(d) # Rand vor dem Knie
        b.schnur([m + e1 * .088 * cos(w) + e2 * .072 * sin(w) for w in [i / 14 * 2 * pi for i in range(14)]], .011, 'Silber', 5, True); b.schnur([(sd * .50, .14, .30), (sd * .53, .21, .305), m - e2 * abs(.066) * (1 if e2.z > 0 else -1)], .012, 'Leder', 5, flach=2., auf=lambda p: Vector((0, .2, 1))) # Fußschlaufe hoch über den Hüftgelenken
    def gurt(y, w, m, h): # Bauchgurte rund um den Leib
        P = []
        for i in range(36):
            a = i / 36 * 2 * pi; d = Vector((sin(a), 0, cos(a))); H = [T.ray_cast(Vector((0, y + dy, .02)) + d * 1.2, -d)[0] for dy in (-.04, 0, .04)]; r = max([(t - Vector((0, t.y, .02))).length for t in H if t is not None] + [.2]); P.append(Vector((0, y, .02)) + d * (min(r, .60) + h))
        R = [(p - Vector((0, y, .02))).length for p in P]; R = [max(R[i], (R[i - 1] + R[(i + 1) % 36]) / 2) for i in range(36)]; P = [Vector((0, y, .02)) + (p - Vector((0, y, .02))).normalized() * r for p, r in zip(P, R)]; b.schnur(P, .010, m, 6, True, flach=w, auf=lambda p, y=y: (p - Vector((0, y, .02))).normalized())
    gurt(-.27, 3.0, 'Leder', .046); gurt(.40, 3.0, 'Leder', .046)
    for sd in (1, -1): # Zügel vom Kiefer zum Knauf, Zierscheiben
        K = [Vector((sd * .14, -1.04, -.08)), Vector((sd * .30, -.98, .10)), Vector((sd * .33, -.80, .34)), Vector((sd * .22, -.58, .60)), Vector((sd * .10, -.40, .68)), kn + Vector((sd * .02, -.02, .07))]; C = [Vector(K[0])]
        for i in range(len(K) - 1): p0, p1, p2, p3 = K[max(i - 1, 0)], K[i], K[i + 1], K[min(i + 2, len(K) - 1)]; C += [.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3) for t in (.25, .5, .75, 1.)]
        b.schnur(C, .012, 'Leder', 5); b.kugel(K[1], .036, 'Silber', 8, 5)
    rl = [Vector(((i / 12 - .5) * .52, .53, top + .055)) for i in range(13)]; b.schnur(rl, lambda t: .078 * (1 - .12 * abs(2 * t - 1) ** 6), 'SattelTuch', 10); [b.schnur([Vector((x, .53 + .083 * cos(a), top + .055 + .083 * sin(a))) for a in [i / 12 * 2 * pi for i in range(12)]], .012, 'Leder', 5, True) for x in (-.15, .15)] # Deckenrolle
    return leicht(b, 9900, 'ReitspinneBody')
def reit_hinterleib(): # ohne Eier am Bauch, die vorderen Rückendornen hinter dem Reiter fehlen; zwei Riemen halten eine Satteltasche je Seite
    b = ausputzen('SpinneAbdomen', lambda lo, hi, c, m: m == {2} and hi.y - lo.y < .4 or (m == {0} and c.y < .62 and c.z > .4)); T = b.baum()
    def an(a, y, h): d = Vector((sin(a), 0, cos(a))); H = [T.ray_cast(Vector((0, y + dy, .30)) + d * 2, -d)[0] for dy in (-.03, 0, .03)]; r = max([(t - Vector((0, t.y, .30))).length for t in H if t is not None and (t - Vector((0, t.y, .30))).length < .80] + [.25]); return Vector((0, y, .30)) + d * (r + h)
    y = .34; R = [(an(i / 40 * 2 * pi, y, 0) - Vector((0, y, .30))).length for i in range(40)] # Gurt: straff über die Dellen gespannt
    for _ in range(8): R = [max(R[i], (R[i - 1] + R[(i + 1) % 40]) / 2) for i in range(40)]
    b.schnur([Vector((sin(i / 20 * pi) * (r + .012), y, .30 + cos(i / 20 * pi) * (r + .012))) for i, r in enumerate(R)], .011, 'Leder', 6, True, flach=3.2, auf=lambda p: (p - Vector((0, y, .30))).normalized())
    for sd in (1, -1):
        c = an(sd * 1.40, .36, .075); b.zug([(c.y - .13, c.x, c.z - .06, .060, .11, .14), (c.y - .10, c.x, c.z - .06, .085, .13, .17), (c.y + .10, c.x, c.z - .06, .085, .13, .17), (c.y + .13, c.x, c.z - .06, .060, .11, .14)], 10, 'Leder', dreh=False, glatt=True); b.kugel(c + Vector((sd * .088, 0, -.05)), .022, 'Silber', 8, 5)
    return leicht(b, 7600, 'ReitspinneAbdomen')

# ---------- Seidenarme der Amme ----------
def seide_arm(t):
    b = Bau()
    def rohr(L, r, n=12, m=30, saat=0): # gewickelte Seide: der Rand läuft in flachen Wülsten schraubig um
        V, F = [], []
        for i in range(m + 1):
            x = L * i / m; R = r(i / m)
            for j in range(n): a = j / n * 2 * pi; V.append(Vector((x, 0, 0)) + Vector((0, cos(a), sin(a))) * R * (1 + .085 * sin(x * 62 + a + saat) + .03 * sin(a * 3 + x * 9)))
        F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)] + [tuple(range(n)), tuple(range(m * n, m * n + n))]; b.netz(V, F, 'Seide', True)
    def faden(L, r, umd, d, ph, x0=0.): b.schnur([Vector((x0 + (L - x0) * t, cos(t * umd * 2 * pi + ph) * (r(t) + d * .5), sin(t * umd * 2 * pi + ph) * (r(t) + d * .5))) for t in [i / (umd * 9) for i in range(umd * 9 + 1)]], d, 'Seide', 4)
    if t == 'ArmOben': r = lambda q: .046 + .018 * sin(q * pi) ** .8 - .006 * q; b.kugel((0, 0, 0), .056, 'Seide'); rohr(.62, r); faden(.62, r, 5, .0060, 0); faden(.62, r, 4, .0045, 2)
    if t == 'ArmUnten':
        r = lambda q: .046 + .012 * sin(min(1, q * 1.6) * pi) - .014 * q; b.kugel((0, 0, 0), .054, 'Seide'); rohr(.70, r, m=34, saat=2); faden(.70, r, 6, .0055, 1); faden(.70, r, 5, .0042, 3.4)
        for k in range(5): a = k * 1.3 + 2.2; b.schnur([Vector((.10 + .12 * k + .02 * q, .046 * cos(a) * (1 + .25 * q), .046 * sin(a) - .075 * q ** 1.4)) for q in [i / 4 * 1.6 for i in range(5)]], lambda q: .0045 * (1 - .7 * q), 'Seide', 4) # lose Enden
    if t == 'Hand':
        b.kugel((0, 0, 0), .036, 'Seide', 10, 6); b.zug([(.01, 0, 0, .030, .026, .026), (.05, 0, .002, .044, .024, .024), (.10, 0, .002, .052, .021, .022), (.135, 0, .001, .048, .016, .017)], 12, 'Seide', ((-.01, 0, 0), (.150, 0, 0)), dreh=False, achse='x', glatt=True)
        for k in range(4): y = (k - 1.5) * .027; L = (.17, .20, .19, .15)[k]; b.schnur([Vector((.118 + L * cos(.55 * q) * q, y * (1 + .5 * q), .002 - L * .42 * q ** 1.8)) for q in [i / 7 for i in range(8)]], lambda q: .0135 * (1 - q) ** .45 + .0015, 'Seide', 7) # vier Finger, sanft gekrümmt
        b.schnur([Vector((.040 + .085 * q, .036 + .055 * q - .02 * q * q, -.004 - .045 * q ** 1.5)) for q in [i / 6 for i in range(7)]], lambda q: .0145 * (1 - q) ** .45 + .0015, 'Seide', 7); b.schnur([Vector((.006, .036 * cos(a), .036 * sin(a))) for a in [i / 12 * 2 * pi for i in range(12)]], .0085, 'Seide', 5, True)
    return b.fertig('Amme' + t)

TEILE = dict(Reitspinne=[reit_leib, reit_hinterleib] + [lambda t=t: reit_bein(t) for t in ('Coxa', 'Femur', 'Tibia')], Spiegelspinne=[spiegel_leib, spiegel_hinterleib] + [lambda t=t: spiegel_bein(t) for t in ('Coxa', 'Femur', 'Tibia')], Spiegelkoenigin=[koenigin_leib, koenigin_hinterleib] + [lambda t=t: koenigin_bein(t) for t in ('Coxa', 'Femur', 'Tibia')], Amme=[lambda t=t: seide_arm(t) for t in ('ArmOben', 'ArmUnten', 'Hand')])
def ausgeben(ziel):
    for L in TEILE.values():
        for f in L:
            o = f(); [q.select_set(False) for q in bpy.data.objects]; o.select_set(True); bpy.context.view_layer.objects.active = o; bm = bmesh.new(); bm.from_mesh(o.data); offen = sum(len(e.link_faces) == 1 for e in bm.edges); bm.free(); P = [v.co for v in o.data.vertices]
            bpy.ops.export_scene.fbx(filepath=ziel + o.name + '.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
            print('##', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'Dreiecke', [m.name for m in o.data.materials], 'offene Kanten', offen, 'Maße', [(round(min(p[i] for p in P), 2), round(max(p[i] for p in P), 2)) for i in range(3)])
if __name__ == '__main__':
    if A[:1] == ['Bild']: import akt9_spinnen_schau as Z; Z.zeige(A[1], A[2:])
    else: bpy.ops.wm.read_factory_settings(use_empty=True); ausgeben(KIT if 'Einbau' in A else ROH)
