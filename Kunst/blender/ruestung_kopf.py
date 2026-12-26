"""Köpfe der Klassen: eigenes Gesicht, eigene Augen, Brauen und Haartracht auf den beiden Elbenkörpern.
Nur Klassen mit gesicht=… in GRUND bekommen eigene Netze (haut_voll, haut_ohne, augen in K_<Klasse>.fbx) und eigene Bilder.
blender -b --factory-startup -P ruestung_kopf.py -- [Klasse ...]   malt Figuren/T_Haut_<Klasse>_farbe.png und T_Auge_<Klasse>.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ruestung import *
FIGUREN = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'Assets/Nachtjahre/Figuren/')
# Orte im Gesicht je Körper (Mann, Frau): Auge, Nasenspitze, Mund, Kinn, Kieferwinkel, Wangenbein, Brauenmitte
ORTE = {False: dict(auge=(.028, -.066, 1.6845), nase=(0, -.118, 1.645), mund=(0, -.099, 1.626), kinn=(0, -.088, 1.592), eck=(.050, -.020, 1.606), wange=(.054, -.062, 1.660), braue=(.033, -.088, 1.700)),
        True: dict(auge=(.0315, -.026, 1.616), nase=(0, -.066, 1.578), mund=(0, -.050, 1.563), kinn=(0, -.044, 1.534), eck=(.046, .030, 1.550), wange=(.054, -.014, 1.594), braue=(.035, -.038, 1.635))}
def glocke(d, r): return math.exp(-(d / r) ** 2)
def verform(w, g):
    """Gibt die Abbildung p -> p' zurück. Schädel und Ohransatz bleiben, damit Helme und Reife passen."""
    O = {k: Vector(v) for k, v in ORTE[w].items()}; A, N, M, K, E, B, R = (O[k] for k in ('auge', 'nase', 'mund', 'kinn', 'eck', 'wange', 'braue')); G = g.get; H = O['kinn'].z - .022
    def f(p):
        sd = 1 if p.x >= 0 else -1; q = Vector((abs(p.x), p.y, p.z)); d = Vector()
        vorn = smooth(E.y + .035, E.y - .005, q.y) # nur das Gesicht, nicht Nacken und Ohr
        unten = smooth(A.z - .012, M.z, q.z) * smooth(H - .030, H + .004, q.z) * vorn
        d.x += q.x * G('kiefer', 0) * unten * (1 - .45 * glocke((q - K).length, .034)); d.x += q.x * G('kinnbreit', 0) * glocke((q - K).length, .034)
        ky, kz = G('kinn', (0, 0)); k = glocke((Vector((q.x * .7, q.y, q.z)) - K).length, .034); d.y += ky * k; d.z += kz * k * smooth(M.z - .004, M.z - .024, q.z)
        k = glocke((q - B).length, .024); d.x += G('wange', 0) * k; d.y -= G('wange', 0) * k * .4
        ns = glocke(q.x, .021) * smooth(N.y + .036, N.y + .012, q.y) * smooth(M.z + .003, M.z + .012, q.z) * smooth(A.z + .016, A.z - .004, q.z); d.x += q.x * G('nasebreit', 0) * ns
        ny, nz = G('nase', (0, 0)); k = glocke((q - N).length, .017); d.y += ny * k; d.z += nz * k; ru = Vector((0, (N.y + A.y - .030) / 2 - .001, (N.z + A.z) / 2 + .002)); d.y -= G('hoecker', 0) * glocke((q - ru).length, .012)
        k = glocke((q - M).length, .026) * smooth(N.z - .001, N.z - .010, q.z); d.x += q.x * G('mundbreit', 0) * k; d.z += G('mundwinkel', 0) * glocke((q - M - Vector((.023, .008, 0))).length, .012); d.y -= G('lippen', 0) * glocke(q.x, .018) * glocke(q.z - M.z, .010) * smooth(M.y + .02, M.y + .005, q.y)
        dv = q - A; k = 1 - smooth(.019, .034, dv.length); gr = G('auge', 0); c, s_ = cos(G('schraeg', 0)), sin(G('schraeg', 0)); e = Vector((dv.x * c - dv.z * s_, dv.y, dv.x * s_ + dv.z * c)) * (1 + gr); d += (e - dv + Vector((G('augenweit', 0), 0, 0))) * k # der Augapfel dreht sich mit den Lidern
        k = glocke((q - R).length, .020) * vorn; d.y -= G('wulst', 0) * k; d.z += G('brauehoch', 0) * k; inn = glocke((q - Vector((.012, R.y, R.z - .006))).length, .013); d.z += G('zorn', 0) * inn # zorn > 0 hebt die inneren Brauen
        ohr = smooth(.078, .100, q.x) * smooth(H, H + .05, q.z) # Ohren länger, kürzer, höher
        if ohr: d.x += (q.x - .078) * G('ohr', 0) * ohr; d.z += (q.x - .078) * G('ohrhoch', 0) * ohr; d.y += (q.x - .078) * G('ohrhinten', 0) * ohr
        if G('kerbe') and sd > 0: # ein erfrorenes Stück am linken Ohr
            c = Vector(G('kerbe')); k = glocke((Vector((q.x, 0, q.z)) - Vector((c.x, 0, c.z))).length, .0065); d.z -= .010 * k
        q += d; return Vector((sd * q.x, q.y, q.z))
    return f
def inseln(bm):
    offen, I = set(bm.verts), []
    while offen:
        w = [offen.pop()]; ins = list(w)
        while w: v = w.pop(); neu = [x for e in v.link_edges if (x := e.other_vert(v)) in offen]; offen.difference_update(neu); w += neu; ins += neu
        I.append(ins)
    return sorted(I, key=lambda q: -len(q))
# ---------------- Haar ----------------
class Friseur:
    """Strähnen auf dem Schädel. Ein Ort ist (Winkel um den Kopf, 0 = Stirn, + = links; Höhe über dem Reifen in Bogenmaß; Abstand)"""
    def __init__(f, s):
        f.s = s; f.c = Vector((0, s.cy, s.zb - .012)); f.baum = BVHTree.FromPolygons(s.bv, [q for q in s.bf if all(s.dom[i] == 'Head' and abs(s.bv[i].x) < .086 for i in q)]); s.neu(1)
    def P(f, a, e, h=0.):
        d = Vector((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); q = f.baum.ray_cast(f.c + d * .4, -d)[0]
        if q is None or (q - f.c).length < .062: q = f.c + d * .078
        return q + d * h, d
    def kappe(f, rand, h=.0035, mat=STOFF, nu=28, nv=7, rippen=0., n=0):
        """Haaransatz: rand(a) ist die Höhe des Ansatzes"""
        def g(u, v): a = u * 2 * pi; e = lerp(rand(a), pi / 2, v); r = rippen * sin(a * n) * sin(min(1, v * 1.4) * pi); return f.P(a, e, h * smooth(-.02, .12, v) + r)[0]
        f.s.grid(g, nu, nv, mat, f.s.KOPF, closed=True)
    def strahn(f, K, b, dick=.007, mat=STOFF, n=9, nu=4, w=None, wurzel=.55, spitz=.55, frei=None):
        """Gewölbte Strähne über Orte K (a, e, h); frei: weitere Punkte im Raum, wenn sie den Schädel verlässt"""
        Q = [f.P(*k) for k in K]; L = bogenlinie(*([q for q, _ in Q] + [Vector(x) for x in frei or []]), n=6); N = [d for _, d in Q] + [Vector((x[0], x[1] - f.c.y, .25 * (x[2] - f.c.z))).normalized() for x in frei or []]; m = len(L) - 1
        def g(u, v):
            t = v * m; i = min(m - 1, int(t)); q = L[i].lerp(L[i + 1], t - i); r = (L[i + 1] - L[i]).normalized(); k = t / 6; j = min(len(N) - 2, int(k)); d = N[j].lerp(N[j + 1], clamp(k - j)).normalized(); sd = r.cross(d).normalized(); x = (u - .5) * 2; br = lerp(wurzel, 1, smooth(0, .3, v)) * (1 - smooth(spitz, 1, v) ** 1.5 * .96); return q + sd * x * b * br + d * dick * (1 - x * x) * (.35 + .65 * br)
        f.s.grid(g, nu, n, mat, w or f.s.KOPF)
    def rein(f, me):
        """Ersetzt die alte Haube in me durch die gebaute; Brauen und Wimpern bleiben"""
        s = f.s; bm = bmesh.new(); bm.from_mesh(me); I = inseln(bm); 
        if len(I) > 5: # an Nähten getrennt: alles hinter dem Gesicht oder groß ist Haube
            weg = [v for ins in I if not braue_wimper(s, ins) for v in ins]
        else: weg = I[0]
        bmesh.ops.delete(bm, geom=weg, context='VERTS'); setz(s, bm, lambda q: {'Head': 1}); bm.to_mesh(me); bm.free(); me.update()
def braue_wimper(s, ins): A = ORTE[s.weib]['auge']; return all(abs(v.co.x) < .067 and abs(v.co.z - A[2]) < .034 and v.co.y < A[1] + .045 for v in ins)
def setz(s, bm, w=None):
    """s.teil als Haar an das Netz hängen, Farbton nach Werkstoff"""
    dl = bm.verts.layers.deform.verify(); uv = bm.loops.layers.uv.active; gr = {x: (s.hair.vertex_groups.get(x) or s.hair.vertex_groups.new(name=x)).index for x in ('Head', 'neck_01', 'spine_03')}; N = []
    for q, ww in zip(s.teil.v, s.teil.w):
        v = bm.verts.new(q); N.append(v)
        for x, y in ww.items():
            if y > .001: v[dl][gr[x]] = y
    for f, m in zip(s.teil.f, s.teil.m):
        try: g = bm.faces.new([N[i] for i in f])
        except ValueError: continue
        g.smooth = True; u, v = TON.get(m, TON[STOFF])
        for l in g.loops: l[uv].uv = (u + (l.vert.co.x * 3 % 1) * .004, v + (l.vert.co.z * 3 % 1) * .004)
def fr_kurz(f, s):
    """Türschatten: kurz und selbst geschnitten, die Fransen fallen in die Stirn"""
    rand = lambda a: (lambda x: .26 - .10 * smooth(.5, 1.1, x) - .62 * smooth(1.75, 2.5, x))(abs((a + pi) % (2 * pi) - pi)); f.kappe(rand, .005, LEDER, 26, 6); rnd = random.Random(6)
    for k in range(9): # Fransen, zur Seite gestrichen
        a = lerp(-.62, .70, k / 8); f.strahn([(a - .30, 1.02, .006), (a - .16, .66, .013), (a + .02, .34, .014), (a + .20, .10 - .12 * rnd.random() - .10 * (k % 2), .010)], .0125, .006, STOFF if k % 3 else LEDER, 8)
    for sd in (1, -1):
        for k in range(3): a = sd * (.98 + .16 * k); f.strahn([(a - sd * .1, .75, .008), (a, .30, .012), (a + sd * .02, -.02, .010), (a - sd * .05, -.34 + .10 * k, .006)], .0115, .005, STOFF if k % 2 else LEDER, 7)
    for r in range(2): # Wirbel und Nacken
        for k in range(9): a = lerp(1.9, 2 * pi - 1.9, k / 8); e = .75 - .62 * r; f.strahn([(a + .1, e + .55, .006), (a, e, .013), (a - .05, e - .46 - .1 * rnd.random(), .013 + .006 * (k % 2))], .0185, .008, STOFF if (k + r) % 3 else LEDER, 6)
def zurueck(f, rand, toene, b=.0195, m=11):
    """Straffe Strähnen von der Stirn über den Scheitel in den Nacken"""
    for k in range(m):
        o = (k - (m - 1) / 2) / ((m - 1) / 2); K = []
        for i in range(8): # im Bogen über den Kopf; o rückt sie zur Seite, im Nacken laufen sie zusammen
            t = i / 7; q = lerp(.42, pi + .46, t); x = o * .92 * sin(clamp(.30 + .62 * t) * pi) ** .6 * (1 if t < .75 else lerp(1, .35, (t - .75) / .25)); d = Vector((x, -cos(q) * math.sqrt(1 - x * x * .8), sin(q) * math.sqrt(1 - x * x * .8))); d.normalize(); a, e = math.atan2(d.x, -d.y), math.asin(clamp(d.z, -1, 1)); K.append((a, max(e, rand(a) - .02) if t < .4 else e, .001 if i == 0 else .0125))
        f.strahn(K, b * (1 - .15 * abs(o)), .0085, toene[k % len(toene)], 17, 3, wurzel=.55, spitz=.86)
def seit(a): return abs((a + pi) % (2 * pi) - pi)
def fr_alt(f, s):
    """Nachtschuldner: grau, hohe Stirn, zurückgekämmt, an den Schläfen fast weiß"""
    rand = lambda a: (lambda x: .66 + .10 * glocke(x - .62, .22) - .10 * glocke(x, .25) - .52 * smooth(.80, 1.2, x) - .62 * smooth(1.75, 2.45, x))(seit(a)); f.kappe(rand, .003, LEDER, 28, 7); zurueck(f, rand, (STOFF, LEDER, STOFF, DUNKEL))
    for sd in (1, -1):
        for k in range(2): f.strahn([(sd * (1.02 + .1 * k), .34 - .18 * k, .002), (sd * (1.36 + .1 * k), .38 - .2 * k, .010), (sd * 1.9, .26 - .2 * k, .013), (sd * 2.5, -.06 - .1 * k, .013), (sd * (pi - .14), -.46, .012)], .0110, .008, STOFF2, 11, wurzel=.3, spitz=.86)
def fr_locken(f, s):
    """Waldrufer: dichte Locken, die weit abstehen; oben flacher, damit das Geweih sitzt"""
    rand = lambda a: (lambda x: .36 - .12 * smooth(.6, 1.1, x) - .60 * smooth(1.75, 2.5, x))(seit(a)); f.kappe(rand, .012, DUNKEL, 26, 7); rnd = random.Random(11); nz = s.B['neck_01'].z
    for r, (e0, n, h) in enumerate(((1.0, 9, .017), (.58, 15, .026), (.22, 17, .034), (1.32, 5, .012))):
        for k in range(n):
            a = (k + .5 * (r % 2)) / n * 2 * pi + rnd.uniform(-.06, .06); x = seit(a)
            if e0 < rand(a) + .06 and x < 1.2: continue
            if x < .72 and r == 2: continue
            g = 1 if rnd.random() < .5 else -1; w = .13 * g; tief = (.30, .46 if x > .8 else .18, .62, .25)[r]; h_ = h * (1 - .30 * smooth(1.3, .8, x)); f.strahn([(a - w * .4, e0 + .34, h * .4), (a + w, e0 + .14, h_ + .006), (a - w, e0 - .06, h_ + .002), (a + w * .9, e0 - .06 - tief * .5, h_ + .010), (a - w * .6, max(-.62, e0 - .10 - tief), h_ + .001)], .0175, .0125, (STOFF, LEDER, DUNKEL, STOFF)[rnd.randrange(4)], 9, 3, wurzel=.6, spitz=.62)
    for sd in (1, -1): # zwei Locken fallen vor den Ohren bis zum Kinn
        for k in range(2):
            p = f.P(sd * (.98 + .2 * k), .02, .018)[0]; f.strahn([(sd * .75, .62, .010), (sd * (.98 + .1 * k), .34, .022), (sd * (.94 + .2 * k), .02, .018)], .0135, .009, STOFF if k else LEDER, 14, 3, wurzel=.6, spitz=.7, frei=[p + Vector((sd * .012, -.006, -.034)), p + Vector((-sd * .002, .0, -.066)), p + Vector((sd * .010, -.004, -.098))])
def fr_bob(f, s):
    """Nebelrufer: glatt und nass, gerade abgeschnitten, schwerer Scheitel über dem linken Auge"""
    rand = lambda a: (lambda x: .36 - .16 * smooth(.6, 1.1, x) - .60 * smooth(1.75, 2.5, x))(seit(a)); f.kappe(rand, .010, LEDER, 28, 8); nz = s.B['neck_01'].z; sch = .30; un = nz + .072
    for k in range(20):
        a = sch + .10 + (k + .5) / 20 * (2 * pi - .20); x = seit(a)
        if x < .80: continue
        p = f.P(a, .0, .020)[0]; d = Vector((p.x, p.y - s.cy, 0)).normalized(); hint = smooth(1.9, 2.8, x); vor = smooth(1.25, .85, x); lo = lerp(un, nz + .100, hint) - .010 * vor
        f.strahn([(a, 1.565, .013), (a, 1.12, .021), (a, .55, .024), (a, .0, .020)], .0215, .008, (LEDER, STOFF, LEDER, STOFF, DUNKEL)[k % 5], 13, 3, wurzel=.6, spitz=.97, frei=[Vector((p.x, p.y, (p.z + lo) / 2)) + d * .004, Vector((p.x, p.y, lo)) - d * (.004 + .012 * hint)])
    for k in range(6): # die Stirn halb verdeckt
        a = sch - .06 - .16 * k; f.strahn([(sch, .98, .010), (lerp(sch, a, .7), .66, .018), (a - .06, .34, .016), (a - .12 - .02 * k, .10 - .030 * k, .012)], .0150, .006, (LEDER, STOFF, DUNKEL)[k % 3], 9, 3, wurzel=.5, spitz=.80)
def fr_kraus(f, s):
    """Schwurhüter: kurz geschorenes krauses Haar mit scharfem Ansatz"""
    rand = lambda a: (lambda x: .42 + .02 * glocke(x - .5, .3) - .10 * smooth(.62, .80, x) - .22 * smooth(.95, 1.2, x) - .58 * smooth(1.75, 2.4, x))(seit(a)); nu, nv = 46, 14; rnd = random.Random(3); B = [[rnd.random() for _ in range(nu + 1)] for _ in range(nv + 1)]
    def g(u, v): a = u * 2 * pi; e = lerp(rand(a), pi / 2, v); i, j = round(u * nu), round(v * nv); return f.P(a, e, (.0035 + .0105 * smooth(0, .22, v)) + .0095 * B[j][i % nu] ** 1.5 * smooth(.0, .12, v) * smooth(1, .85, v))[0]
    f.s.grid(g, nu, nv, LEDER, s.KOPF, closed=True)
def fr_buerste(f, s):
    """Breschenschmied: seitlich geschoren, oben ein breiter kurzer Streifen, vom Funkenflug ungleich"""
    rand = lambda a: (lambda x: .40 + .10 * glocke(x - .55, .2) - .20 * smooth(.85, 1.2, x) - .58 * smooth(1.75, 2.4, x))(seit(a)); f.kappe(rand, .0035, DUNKEL, 30, 7); rnd = random.Random(8)
    for r in range(8): # Reihen von der Stirn bis zum Wirbel
        t = r / 7
        for k in range(5):
            o = (k - 2) / 2; q = lerp(.40, 2.55, t) + .05 * (k % 2); x = o * .040 * (1 - .15 * t); d = Vector((x / .09, -cos(q), sin(q))).normalized(); a = math.atan2(d.x, -d.y); e = math.asin(d.z); h = lerp(.034, .018, t) * rnd.uniform(.75, 1.1) * (1 - .35 * abs(o)); d2 = Vector((x / .09 * 1.1, -cos(q + .34), sin(q + .34))).normalized(); f.strahn([(a, e, .001), (math.atan2(d2.x, -d2.y), math.asin(d2.z), h * .75), (math.atan2(d2.x, -d2.y), math.asin(d2.z) - .02, h)], .0135, .007, (STOFF, LEDER, STOFF, STOFF2)[rnd.randrange(4)], 5, 3, wurzel=.9, spitz=.35)
    for sd in (1, -1): f.strahn([(sd * 1.16, .36, .003), (sd * 1.13, .08, .006), (sd * 1.07, -.36, .003)], .011, .004, STOFF2, 5, 3) # Koteletten
def fr_krone(f, s):
    """Drachenwacht: ein Zopf wie ein Reif um den Kopf gelegt, der Rest fällt als langer Zopf"""
    rand = lambda a: (lambda x: .42 - .20 * smooth(.72, 1.15, x) - .62 * smooth(1.75, 2.45, x))(seit(a)); f.kappe(rand, .003, DUNKEL, 28, 7); zurueck(f, rand, (LEDER, STOFF, DUNKEL))
    R = lambda a: f.P(a, .62 - .16 * cos(a) * -1 - .22 * smooth(1.6, pi, seit(a)), .019)
    for ph in range(3): s.cord([(lambda q, i: q[0] + q[1] * .0070 * sin(2 * t_(i) + ph * 4 * pi / 3) + Vector((0, 0, 1)) * .0105 * sin(t_(i) + ph * 2 * pi / 3))(R(i / 60 * 2 * pi), i) for i in range(60)], .0095, (LEDER, STOFF, STOFF2)[ph], s.KOPF, True, 5)
def t_(i): return i / 60 * 2 * pi * 9
def fr_wind(f, s):
    """Segelhand: salzhell, vom Wind nach hinten und zur Seite gezogen"""
    rand = lambda a: (lambda x: .38 - .14 * smooth(.6, 1.1, x) - .62 * smooth(1.75, 2.5, x))(seit(a)); f.kappe(rand, .006, LEDER, 26, 7); rnd = random.Random(5)
    for r, (e0, n) in enumerate(((.52, 9), (.95, 9), (1.30, 5))):
        for k in range(n):
            a = lerp(-1.15, 1.15, k / (n - 1)) * (1 + .3 * r); h = .020 + .012 * rnd.random(); q = a + .55 + .25 * rnd.random(); e1 = min(1.5, e0 + .40); f.strahn([(a, max(rand(a), e0 - .10) , .003), (a + .18, e0 + .24, h * .8), (lerp(a, q, .6) * 1.5, e1 - .25 * abs(a), h + .008), (q * 1.9, e1 - .62 - .2 * rnd.random(), h + .014 + .010 * rnd.random())], .0170, .009, (STOFF2, STOFF, LEDER, STOFF2)[rnd.randrange(4)], 10, 3, wurzel=.5, spitz=.45)
    for r in range(3):
        for k in range(9): a = lerp(1.45, 2 * pi - 1.45, k / 8) + .1 * (r % 2); e = .85 - .46 * r; f.strahn([(a - .10, e + .45, .008), (a, e, .021), (a + .14, e - .32, .025), (a + .26, e - .58 - .14 * rnd.random(), .019 + .016 * rnd.random())], .0190, .010, (STOFF2, STOFF, LEDER)[rnd.randrange(3)], 8, 3, wurzel=.6, spitz=.5)
    for sd in (1, -1): f.strahn([(sd * .95, .50, .008), (sd * 1.10, .18, .014), (sd * 1.14, -.14, .012), (sd * 1.2, -.40, .012)], .0125, .007, STOFF2, 8, 3, spitz=.4)
def fr_zotteln(f, s):
    """Grundhorcher: graue gedrehte Strähnen, nach hinten gebunden, einige hängen frei neben dem Gesicht"""
    rand = lambda a: (lambda x: .46 - .20 * smooth(.7, 1.15, x) - .62 * smooth(1.75, 2.45, x))(seit(a)); f.kappe(rand, .004, DUNKEL, 28, 7); rnd = random.Random(4); nz = s.B['neck_01'].z
    dreh = lambda L, r, m, n: s.cord(L, lambda t: r * (1 + .16 * sin(t * n * 2.4)) * (1 - .35 * t), m, s.KOPF, seg=5)
    for k in range(13):
        o = (k - 6) / 6; K = []
        for i in range(8):
            t = i / 7; q = lerp(.44, pi + .40, t); x = o * .92 * sin(clamp(.30 + .62 * t) * pi) ** .6 * (1 if t < .75 else lerp(1, .40, (t - .75) / .25)); d = Vector((x, -cos(q) * math.sqrt(1 - x * x * .8), sin(q) * math.sqrt(1 - x * x * .8))).normalized(); a, e = math.atan2(d.x, -d.y), math.asin(clamp(d.z, -1, 1)); K.append(f.P(a, max(e, rand(a)) if t < .4 else e, .002 if i == 0 else .012 + .003 * (k % 2))[0])
        dreh(bogenlinie(*K, n=2), .0125, (STOFF2, STOFF, LEDER, STOFF)[rnd.randrange(4)], 9)
    for sd in (1, -1):
        for k in range(3): a = sd * (1.02 + .22 * k); p = f.P(a, .10, .018)[0]; dreh(bogenlinie(f.P(a * .8, .75, .010)[0], f.P(a, .42, .019)[0], p, p + Vector((sd * .008, .002, -.050)), p + Vector((sd * (.006 + .004 * k), .004 * k, -.118 + .012 * k)), n=4), .0082, (STOFF2, STOFF, LEDER)[k], 8)
def fr_zopf(f, s):
    """Winteraxt: straff nach hinten gelegte Strähnen, an den Schläfen zwei schmale Zöpfe, im Nacken ein dicker. Vom Ansatz her weiß wie Reif."""
    rand = lambda a: (lambda x: .50 + .06 * glocke(x - .45, .2) - .38 * smooth(.72, 1.15, x) - .62 * smooth(1.75, 2.45, x))(abs((a + pi) % (2 * pi) - pi)); f.kappe(rand, .003, DUNKEL, 28, 7)
    zurueck(f, rand, (DUNKEL, LEDER, STOFF, LEDER))
    for sd in (1, -1): f.strahn([(sd * 1.05, .30, .002), (sd * 1.30, .40, .010), (sd * 1.80, .34, .012), (sd * 2.4, .02, .012), (pi * sd - sd * .16, -.42, .012)], .0105, .008, STOFF2, 13, wurzel=.3, spitz=.86) # der Reif geht nicht mehr heraus
def fr_wellen(f, s):
    """Liedträger: rechts gescheitelt, schwere Wellen, eine fällt über die Stirn bis zum Kinn"""
    rand = lambda a: (lambda x: .30 - .16 * smooth(.6, 1.1, x) - .55 * smooth(1.8, 2.5, x))(abs((a + pi) % (2 * pi) - pi)); f.kappe(rand, .006, LEDER, 28, 7); sch = -.34; nz = s.B['neck_01'].z
    def welle(seite, k, b, mat, tief):
        an = seite * (.92 + .11 * k); p = f.P(an, .02, .020)[0]; e0 = .47 + .25 * k; r = [Vector((p.x * (1.04 + .02 * k), p.y - .004, p.z - .040)), Vector((p.x * (.92 + .04 * k), p.y - .008 + .004 * k, p.z - .078)), Vector((p.x * (1.00 + .05 * k), p.y + .006 * k, max(nz + .045, p.z - tief)))]
        f.strahn([(sch - seite * .03, e0 - .03, .006), (lerp(sch, an, .30), e0 + .11, .020 - .002 * k), (lerp(sch, an, .66), lerp(e0, .52, .5), .023), (an, .02, .020)], b, .010, mat, 14, wurzel=.6, spitz=.74, frei=r)
    for k, (m, t) in enumerate(((STOFF, .108), (LEDER, .120), (STOFF, .112), (LEDER, .100))): welle(1, k, .0200, m, t)
    for k, (m, t) in enumerate(((LEDER, .100), (STOFF, .112), (LEDER, .098))): welle(-1, k, .0180, m, t)
    for k in range(11): # Hinterkopf
        a = lerp(1.45, 2 * pi - 1.45, k / 10); f.strahn([(a * .7 + .3 * pi, 1.50, .012), (a, 1.05, .020), (a + .03, .62, .021), (a + .06, .22, .020), (lerp(pi, a - .05, .85), -.18, .017), (lerp(pi, a, .62), -.52, .014), (lerp(pi, a, .50), -.80, .012)], .0230, .010, STOFF if k % 2 else LEDER, 10, wurzel=.5, spitz=.8)
def zum(f, a, e, ziel, h, m=5, h0=.002, h1=None):
    """Orte auf dem Großkreis von (a, e) nach ziel = (a, e): so läuft gebundenes Haar"""
    r = lambda a, e: Vector((sin(a) * cos(e), -cos(a) * cos(e), sin(e))); A, Z = r(a, e), r(*ziel); w = A.angle(Z); K = []
    for i in range(m): t = i / (m - 1); d = (A * sin((1 - t) * w) + Z * sin(t * w)) / sin(w); K.append((math.atan2(d.x, -d.y), math.asin(clamp(d.z, -1, 1)), h0 if i == 0 else h if i < m - 1 or h1 is None else h1))
    return K
def knoten(f, s, ziel, R, dick, toene, lagen=3, hoch=1.):
    """Gewundener Knoten auf dem Ort ziel"""
    o, d = f.P(*ziel, .012); x = d.orthogonal().normalized(); y = d.cross(x)
    for k in range(lagen): r = R * (1 - .26 * k); n = 22 - 4 * k; s.cord([o + d * (dick * (.55 + 1.05 * k) * hoch) + (x * cos(a) + y * sin(a)) * r * (1 + .05 * sin(a * 3 + k)) + d * dick * .28 * sin(a * 2 + k) for a in [i / n * 2 * pi for i in range(n)]], dick * (1 - .08 * k), toene[k % len(toene)], s.KOPF, True, 7)
    s.grid(lambda u, v: o + (x * cos(u * 2 * pi) + y * sin(u * 2 * pi)) * R * .62 * cos(v * pi / 2) + d * dick * ((lagen - .1) * 1.05 * hoch + .35 * sin(v * pi / 2)), 12, 3, toene[0], s.KOPF, closed=True); return o, d, x, y
def fr_wacht(f, s):
    """Schildwacht: dunkel und straff zurückgelegt; links ein Zopf, den niemand mehr löst"""
    rand = lambda a: (lambda x: .52 + .08 * glocke(x - .60, .20) - .34 * smooth(.80, 1.18, x) - .60 * smooth(1.75, 2.45, x))(seit(a)); f.kappe(rand, .003, DUNKEL, 28, 7); zurueck(f, rand, (LEDER, DUNKEL, STOFF, DUNKEL, LEDER), .0190, 13)
    for sd in (1, -1):
        for k in range(2): f.strahn([(sd * (1.00 + .1 * k), .36 - .16 * k, .002), (sd * (1.34 + .1 * k), .40 - .18 * k, .010), (sd * 1.88, .26 - .18 * k, .013), (sd * 2.5, -.06 - .1 * k, .013), (sd * (pi - .14), -.46, .012)], .0105, .008, STOFF2, 11, wurzel=.3, spitz=.86)
    p = f.P(1.02, .10, .016)[0]; L = bogenlinie(f.P(.72, .66, .012)[0], f.P(.92, .38, .018)[0], p, p + Vector((.006, -.002, -.045)), p + Vector((.004, .002, -.098)), n=6) # der eine Zopf vor dem Ohr
    for ph in range(3): s.cord([q + Vector((sin(i * .9 + ph * 2.09) * .0042, 0, 0)) + Vector((0, sin(i * 1.8 + ph * 4.19) * .0026, 0)) for i, q in enumerate(L)], lambda t: .0044 * (1.05 - .4 * t), (LEDER, STOFF, DUNKEL)[ph], s.KOPF, seg=4)
    s.stein(L[-1], .0062, s.KOPF, STOFF2)
def fr_knoten(f, s):
    """Fackelklinge: kurz gebunden wegen der Funken, vorn versengte Fransen"""
    rand = lambda a: (lambda x: .40 - .16 * smooth(.6, 1.1, x) - .60 * smooth(1.75, 2.5, x))(seit(a)); f.kappe(rand, .004, DUNKEL, 28, 7); z = (pi, .62); rnd = random.Random(12)
    for k in range(24):
        a = (k + .5) / 24 * 2 * pi - pi; e = rand(a) + .01; K = zum(f, a, e, z, .013 + .003 * (k % 2)); f.strahn(K, .0185 if seit(a) < 2 else .0155, .0085, (STOFF, STOFF, DUNKEL, STOFF, LEDER)[k % 5], 11, 3, wurzel=.7, spitz=.92)
    knoten(f, s, z, .024, .0125, (STOFF, LEDER, STOFF2)); o, d = f.P(*z, .03)
    for k in range(5): w = Vector((sin(k * 1.26), .15, cos(k * 1.26))); s.cord(bogenlinie(o + w * .010 + d * .010, o + w * .034 + d * .022, o + w * (.050 + .012 * (k % 2)) + d * (.030 + .010 * rnd.random()), n=3), lambda t: .0052 * (1.05 - .95 * t), (STOFF, STOFF2)[k % 2], s.KOPF, seg=4)
    for a0, a1, L in ((.10, -.42, .30), (.02, -.24, .20), (.22, .34, .24), (.30, .62, .36), (-.10, -.66, .38)): f.strahn([(a0, .92, .010), (lerp(a0, a1, .45), .62, .021), (a1, .42 - .3 * L, .018), (a1 * 1.12, .42 - L, .010)], .0125, .006, (STOFF, LEDER, STOFF2)[rnd.randrange(3)], 8, 3, wurzel=.5, spitz=.5)
    for sd in (1, -1): f.strahn([(sd * .92, .50, .008), (sd * 1.10, .14, .015), (sd * 1.12, -.20, .012), (sd * 1.04, -.46 - .08 * sd, .008)], .0095, .006, STOFF, 8, 3, spitz=.4)
def fr_lauf(f, s):
    """Grenzläufer: dunkel, lose im Nacken, das meiste unter der Kapuze"""
    rand = lambda a: (lambda x: .36 - .14 * smooth(.6, 1.1, x) - .62 * smooth(1.75, 2.5, x))(seit(a)); f.kappe(rand, .004, DUNKEL, 26, 7); zurueck(f, rand, (LEDER, DUNKEL, STOFF, DUNKEL), .0200, 11); rnd = random.Random(7)
    for a0, a1, L in ((.16, .52, .34), (.06, .26, .20), (.28, .80, .44), (-.08, -.50, .30)): f.strahn([(a0, .88, .010), (lerp(a0, a1, .45), .58, .017), (a1, .36 - .3 * L, .015), (a1 * 1.10, .36 - L, .008)], .0115, .006, (LEDER, STOFF)[rnd.randrange(2)], 8, 3, wurzel=.5, spitz=.5)
    for sd in (1, -1):
        for k in range(2): f.strahn([(sd * (.95 + .12 * k), .48, .008), (sd * (1.08 + .1 * k), .12, .013), (sd * (1.08 + .12 * k), -.24, .011), (sd * (1.12 + .1 * k), -.52, .007)], .0100, .006, (LEDER, DUNKEL)[k], 8, 3, spitz=.4)
    for k in range(7): a = lerp(2.1, 2 * pi - 2.1, k / 6); f.strahn([(a, .10, .012), (a, -.28, .014), (a + .04, -.62, .010)], .0175, .008, (LEDER, DUNKEL, STOFF)[k % 3], 6, 3, wurzel=.6, spitz=.5)
def fr_glatt(f, s):
    """Elementarmagier: lang und glatt, in der Mitte gescheitelt, hinter die Ohren gestrichen"""
    rand = lambda a: (lambda x: .50 + .08 * glocke(x, .30) - .34 * smooth(.62, 1.15, x) - .60 * smooth(1.75, 2.5, x))(seit(a)); f.kappe(rand, .004, LEDER, 28, 7)
    for sd in (1, -1):
        for k in range(8): # vom Scheitel nach unten und hinten
            q = k / 7; h = .0016 * k; e0 = lerp(.62, 1.50, q); a0 = sd * lerp(.04, .30, q); a1 = sd * lerp(1.18, 2.35, q); f.strahn([(a0, e0, .006 + h * .5), (sd * lerp(.55, 1.1, q), lerp(.62, 1.02, q), .010 + h), (a1 * .96, lerp(.32, .46, q), .011 + h), (sd * lerp(1.72, 2.65, q), lerp(.02, .02, q), .010 + h), (sd * lerp(2.5, 2.85, q), -.40, .010 + h * .4)], .0160, .006, (STOFF, LEDER, STOFF)[k % 3], 14, 3, wurzel=.7, spitz=.92)
        for k in range(2): p = f.P(sd * (1.00 + .10 * k), .02, .017)[0]; f.strahn([(sd * .05, .66 + .10 * k, .008), (sd * .52, .56, .019), (sd * (.98 + .08 * k), .30, .020), (sd * (1.00 + .10 * k), .02, .017)], .0095, .007, (STOFF2, STOFF)[k], 16, 3, wurzel=.5, spitz=.72, frei=[p + Vector((sd * .002, -.002, -.045)), p + Vector((-sd * .002, .0, -.090 + .012 * k)), p + Vector((sd * .001, .006, -.128 + .020 * k))]) # zwei Strähnen neben dem Gesicht
    f.kappe(lambda a: 1.05, .0185, STOFF, 24, 4); hinten(f, (STOFF, LEDER, STOFF, STOFF), 11, .019, .0205, 1.35)
def hinten(f, toene, n=9, h=.018, b=.0200, breit=1.05):
    """Der Hinterkopf: Strähnen vom Wirbel in den Nacken"""
    for k in range(n): o = (k - (n - 1) / 2) / ((n - 1) / 2); a = pi + o * breit; f.strahn([(pi + o * 1.9, 1.40, h * .6), (pi + o * breit * 1.05, 1.02, h), (a, .62, h + .003), (a, .18, h + .001), (lerp(pi, a, .75), -.22, h * .75), (lerp(pi, a, .45), -.52, h * .6)], b, .008, toene[k % len(toene)], 12, 3, wurzel=.6, spitz=.90)
def fr_turm(f, s):
    """Glutwahrerin: in schmalen Reihen nach oben geflochten, hoch auf dem Kopf zu einem Knoten gewunden"""
    rand = lambda a: (lambda x: .46 - .02 * glocke(x - .5, .3) - .24 * smooth(.72, 1.15, x) - .60 * smooth(1.75, 2.45, x))(seit(a)); f.kappe(rand, .002, DUNKEL, 28, 7); z = (pi, 1.12)
    for k in range(26):
        a = (k + .5) / 26 * 2 * pi - pi; L = bogenlinie(*[f.P(*q)[0] for q in zum(f, a, rand(a) + .01, z, .0075, 5, .001)], n=3); s.cord(L, lambda t: .0078 * (1 + .16 * sin(t * 50)) * lerp(.75, 1, smooth(0, .15, t)), (LEDER, STOFF, DUNKEL)[k % 3], s.KOPF, seg=5)
    knoten(f, s, z, .036, .0165, (STOFF, LEDER, STOFF, LEDER), 4, 1.05)
    for sd in (1, -1): f.strahn([(sd * 1.02, .30, .003), (sd * 1.10, .06, .007), (sd * 1.06, -.12, .005)], .0060, .004, LEDER, 6, 3, spitz=.4)
def fr_garn(f, s):
    """Fadenheilerin: weich zurückgenommen, damit nichts in die Wunde fällt"""
    rand = lambda a: (lambda x: .42 - .18 * smooth(.6, 1.1, x) - .62 * smooth(1.75, 2.5, x))(seit(a)); f.kappe(rand, .006, LEDER, 28, 7); rnd = random.Random(9)
    for sd in (1, -1):
        for k in range(7): q = k / 6; h = .0018 * k; f.strahn([(sd * lerp(.10, .06, q), lerp(.58, 1.46, q), .006 + h * .5), (sd * lerp(.58, 1.0, q), lerp(.50, 1.02, q), .015 + h * .8), (sd * lerp(1.12, 2.05, q), lerp(.28, .50, q), .016 + h * .8), (sd * lerp(1.75, 2.5, q), lerp(.02, .04, q), .014 + h * .7), (sd * lerp(2.7, 2.9, q), -.42, .012)], .0190, .010, (STOFF, LEDER, STOFF)[k % 3], 14, 3, wurzel=.65, spitz=.92)
        for k in range(2): p = f.P(sd * (.98 + .12 * k), .04, .017)[0]; f.strahn([(sd * .20, .62, .010), (sd * .62, .50, .024), (sd * (.98 + .12 * k), .04, .017)], .0075, .006, (STOFF, LEDER)[k], 12, 3, wurzel=.5, spitz=.5, frei=[p + Vector((sd * .008, -.004, -.030)), p + Vector((sd * (.001 + .004 * k), .0, -.066 + .014 * k))])
    f.kappe(lambda a: 1.05, .0225, STOFF, 24, 4); hinten(f, (LEDER, STOFF, STOFF), 11, .021, .0215, 1.35)
def fr_schnitt(f, s):
    """Schattenweberin: links selbst geschoren, seit sie gegangen ist, rechts fällt es noch lang"""
    rand = lambda a: (lambda x: .38 - .16 * smooth(.6, 1.1, x) - .60 * smooth(1.75, 2.5, x))(seit(a)); f.kappe(rand, .0040, LEDER, 30, 8); sch = .52; nz = s.B['neck_01'].z; rnd = random.Random(14)
    for r in range(4): # kurze Stoppeln links
        for k in range(10): a = lerp(.75, 3.7, (k + .5 * (r % 2)) / 9.5); e = lerp(rand(a) + .08, .98, r / 3); f.strahn([(a, e + .10, .003), (a + .05, e, .008), (a + .10, e - .13, .004)], .0125, .004, (LEDER, STOFF, DUNKEL)[rnd.randrange(3)], 4, 3, wurzel=.8, spitz=.4)
    for k in range(13): # rechts herüber, vorn bis unter das Kinn, hinten schräg abgeschnitten
        q = k / 12; an = -lerp(.80, 3.25, q); p = f.P(an, .02, .022)[0]; d = Vector((p.x, p.y - s.cy, 0)).normalized(); lo = nz + lerp(-.005, .070, smooth(0, .9, q)); e0 = lerp(.62, 1.50, min(1, q * 1.5)); lang = p.z - lo; h = .0014 * min(k, 7)
        f.strahn([(sch - .1 * q, e0, .006 + h * .5), (lerp(sch, an, .38), lerp(.86, 1.22, q), .013 + h), (lerp(sch, an, .74), lerp(.56, .66, q), .016 + h), (an, .02, .022)], .0190, .009, (STOFF2, STOFF, STOFF2, STOFF, LEDER)[k % 5], 16, 3, wurzel=.55, spitz=.86, frei=[p + d * .004 - Vector((0, 0, lang * .5)), p - d * (.004 + .010 * q) - Vector((0, 0, lang))])
    for k in range(3): f.strahn([(sch, .84, .008), (sch - .36 - .12 * k, .66, .021), (-.18 - .20 * k, .40 - .06 * k, .020), (-.46 - .20 * k, .10 - .14 * k, .014)], .0130, .007, (STOFF2, STOFF, LEDER)[k], 11, 3, wurzel=.5, spitz=.7)
def braue(s, g):
    """Brauen und Wimpern der Klasse: stärker, schmaler, gerade oder geschwungen"""
    A = Vector(ORTE[s.weib]['auge']); dick, bogen, lang = g.get('brauen', (1, 0, 1)); me = s.hair.data; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.active
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if abs(v.co.x) < .067 and v.co.y < A.y + .045 and abs(v.co.z - A.z) < .034], dist=1e-5)
    for ins in inseln(bm):
        if not braue_wimper(s, ins) or max(v.co.z for v in ins) < A.z + .018: continue
        sd = 1 if ins[0].co.x > 0 else -1; X = sorted(ins, key=lambda v: abs(v.co.x)); x0, x1 = abs(X[0].co.x), abs(X[-1].co.x); mitte = lambda x: (lambda W: sum(v.co.z * b for v, b in W) / sum(b for _, b in W))([(v, glocke(abs(v.co.x) - x, .005) + 1e-9) for v in ins]); Z = {v: mitte(abs(v.co.x)) for v in ins}
        for l in {l for v in ins for l in v.link_loops}: l[uv].uv = TON[LEDER if s.eigenhaar else STOFF]
        for v in ins: t = (abs(v.co.x) - x0) / (x1 - x0); v.co.z = Z[v] + (v.co.z - Z[v]) * dick + bogen * sin(t * pi) + g.get('brauegerade', 0) * (.5 - t) * .012; v.co.x = sd * (x0 + (abs(v.co.x) - x0) * lang)
    bm.to_mesh(me); bm.free(); me.update()
def eigen(s, art):
    """Gesicht und Haartracht der Klasse auf den frischen Körper s legen, vor allem anderen"""
    g = GRUND[art].get('gesicht')
    if not g: return
    if GRUND[art].get('frisur'): s.eigenhaar = True; f = Friseur(s); globals()['fr_' + GRUND[art]['frisur']](f, s); f.rein(s.hair.data); s.neu(1)
    braue(s, g); v = verform(s.weib, g); hz = s.B['Head'].z
    for o in (s.body, s.eyes): 
        for q in o.data.vertices:
            if q.co.z > hz - .06 and abs(q.co.x) < .2: q.co = v(q.co)
        o.data.update()
    for q in s.hair.data.vertices:
        if q.co.y < s.cy - .02 and abs(q.co.x) < .078: q.co = v(q.co)
    s.hair.data.update()

# ---------------- Haut und Augen malen ----------------
def fleck(P, c, r, spiegel=True): # Abstand zu einem Ort, auf beiden Seiten gleich
    q = P.copy(); q[..., 0] = np.abs(q[..., 0]) if spiegel else q[..., 0]; return np.exp(-(((q - np.array(c)) / np.array(r)) ** 2).sum(-1))
def rausch(P, k, saat): # weiches Rauschen aus Wellen
    r = np.random.default_rng(saat); return sum(np.sin((P @ r.normal(size=3)) * k * (1 + .6 * i) + r.uniform(0, 6)) for i in range(5)) / 5
def mische(C, f, k): return C + (np.array(f) - C) * np.clip(k, 0, 1)[..., None]
def linie(P, a, b, br, tief=.03): # feine Linie von a nach b in der Ansicht von vorn, spiegelbildlich
    q = np.stack([np.abs(P[..., 0]), P[..., 2]], -1); a, b = np.array(a), np.array(b); d = b - a; t = np.clip(((q - a) @ d) / (d @ d), 0, 1); return np.exp(-(((q - a - t[..., None] * d) ** 2).sum(-1)) / br ** 2) * np.sin(np.clip(.12 + t * .76, 0, 1) * np.pi)
def falten(P, C, O, k, ton=(.50, .32, .27)):
    """Alter: Stirn, Augenwinkel, Tränensack, Nase zum Mund"""
    A, N, M, B = (np.array(O[n]) for n in ('auge', 'nase', 'mund', 'braue')); v = P[..., 1] < O['eck'][1] - .005; L = 0
    for j in range(3): z = B[2] + .014 + .0085 * j; L = L + .55 * np.exp(-((P[..., 2] - z - .0016 * np.sin(np.abs(P[..., 0]) * 190 + j)) / .00085) ** 2) * (np.abs(P[..., 0]) < .036 - .004 * j)
    for dz, l in ((.006, .012), (.000, .014), (-.006, .011)): L = L + .60 * linie(P, (A[0] + .020, A[2] + dz * .5), (A[0] + .020 + l, A[2] + dz * 1.9), .0008)
    L = L + .75 * linie(P, (N[0] + .014, N[2] + .004), (M[0] + .029, M[2] - .004), .0013) + .60 * linie(P, (A[0] - .012, A[2] - .013), (A[0] + .012, A[2] - .0145), .0010) + .4 * linie(P, (M[0] + .027, M[2] - .006), (M[0] + .024, M[2] - .022), .0012) + .5 * linie(P, (.0055, B[2] - .004), (.0065, B[2] + .008), .0009)
    return mische(C, ton, k * np.clip(L, 0, 1) * v)
def m_nacht(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G, .55 * fleck(P, N, (.022, .03, .022))); C = mische(C, (.42, .29, .29), .55 * fleck(P, A + (0, -.006, -.012), (.020, .03, .010)) + .30 * fleck(P, A, (.026, .03, .020))); C = mische(C, (.62, .45, .40), .45 * fleck(P, W + (-.004, 0, -.022), (.014, .03, .014))); C = mische(C, (.60, .42, .38), .5 * fleck(P, M, (.024, .02, .007)))
    r = np.random.default_rng(5); C = falten(P, C, O, .80)
    for _ in range(9): x, z = r.normal(0, .040), r.uniform(M[2], A[2] + .05); C = mische(C, (.60, .42, .32), .35 * np.exp(-(((P[..., 0] - x) ** 2 + (P[..., 2] - z) ** 2) / r.uniform(.0012, .0026) ** 2)) * (P[..., 1] < O['eck'][1])) # Altersflecken
    x, z = P[..., 0] - .012, P[..., 2] - (A[2] + .036); return mische(C, (.12, .11, .16), .55 * (np.exp(-((np.hypot(x, z * 1.4) - .006) / .0014) ** 2)) * (P[..., 1] < A[1] + .02)) # Tinte vom Handrücken, an die Stirn gewischt
def m_wald(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G, .55 * fleck(P, N, (.022, .03, .022))); C = mische(C, (.72, .40, .34), .55 * fleck(P, M, (.024, .02, .008))); C = mische(C, (.98, .80, .64), .30 * fleck(P, W + (0, 0, .004), (.016, .03, .008))); v = P[..., 1] < W[1] + .03
    for a, b in (((.026, W[2] - .002), (.050, W[2] + .004)), ((.028, W[2] - .010), (.050, W[2] - .006)), ((.031, W[2] - .018), (.049, W[2] - .016))): C = mische(C, (.96, .86, .62), .85 * linie(P, a, b, .0014) * v) # Fährten aus heller Erde
    C = mische(C, (.96, .86, .62), .85 * np.exp(-(P[..., 0] / .0013) ** 2) * (P[..., 2] > O['braue'][2] + .004) * (P[..., 2] < O['braue'][2] + .030) * v); return mische(C, (.96, .86, .62), .8 * np.exp(-(P[..., 0] / .0016) ** 2) * (P[..., 2] < M[2] - .010) * (P[..., 2] > O['kinn'][2] - .012) * v)
def m_nebel(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G * np.array((.96, 1.02, 1.04)), .75 * fleck(P, N, (.030, .04, .030))); C = mische(C, (.44, .38, .46), .50 * fleck(P, A + (0, -.006, -.006), (.023, .03, .014))); C = mische(C, (.60, .40, .46), .60 * fleck(P, M, (.020, .02, .006))); C = falten(P, C, O, .34, (.52, .42, .44))
    z = P[..., 2]; x = P[..., 0] - A[0]; return mische(C, (.30, .52, .60), .75 * np.exp(-((x - .0015 * np.sin(z * 500)) / .0011) ** 2) * (z < A[2] - .014) * (z > M[2] - .004) * (P[..., 1] < W[1] + .02) * (P[..., 0] > 0)) # eine Spur vom Auge abwärts, die nie ganz trocknet
def m_schwur(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G, .55 * fleck(P, N, (.022, .03, .022))); C = mische(C, (.78, .46, .40), .50 * fleck(P, M, (.025, .02, .009))); C = mische(C, (.50, .40, .36), .42 * np.clip((M[2] + .012 - P[..., 2]) / .02, 0, 1) * (P[..., 2] > O['kinn'][2] - .022) * (P[..., 1] < O['eck'][1] + .015)); C = falten(P, C, O, .26, (.40, .28, .24))
    return mische(C, (1., .84, .70), .55 * np.exp(-((P[..., 0] + .030 - (P[..., 2] - O['braue'][2]) * .45) / .0016) ** 2) * (np.abs(P[..., 2] - O['braue'][2]) < .013) * (P[..., 1] < W[1])) # Narbe durch die rechte Braue
def m_schmied(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, (.78, .40, .28), .22 * fleck(P, (0, W[1], W[2]), (.07, .06, .035))); C = falten(P, C, O, .52); r = np.random.default_rng(12); x = P[..., 0]
    C = mische(C, (.45, .34, .30), .45 * np.clip((M[2] + .016 - P[..., 2]) / .02, 0, 1) * (P[..., 2] > O['kinn'][2] - .024) * (P[..., 1] < O['eck'][1] + .015)) # grauer Dreitagebart
    for _ in range(26): a, z, g = r.uniform(.022, .070), r.uniform(M[2] - .01, A[2] + .035), r.uniform(.0010, .0026); C = mische(C, (.94, .66, .56), .70 * np.exp(-(((x - a) ** 2 + (P[..., 2] - z) ** 2) / g ** 2)) * (P[..., 1] < O['eck'][1] + .03)) # Funken, alle von links
    o = np.abs(x); C = mische(C, (.72, .36, .30), .55 * np.clip((o - .084) / .012 + .5 * rausch(P, 80, 3), 0, 1) * (P[..., 2] > A[2] - .05)); return mische(C, (.96, .76, .68), .62 * np.clip(rausch(P, 62, 8) * 2.4 + .1, 0, 1) * (o > .088) * (P[..., 2] > A[2] - .05)) # Brandnarben an den Ohren
def m_drache(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G, .5 * fleck(P, N, (.022, .03, .022))); C = mische(C, (.66, .32, .30), .55 * fleck(P, M, (.022, .02, .007))); C = mische(C, (.92, .55, .40), .35 * fleck(P, W, (.020, .03, .012))); v = P[..., 1] < W[1] + .025
    C = mische(C, (.13, .10, .10), .80 * np.clip(linie(P, (A[0] - .016, A[2] - .0085), (A[0] + .034, A[2] + .004), .0026) * 1.3, 0, 1) * v); return mische(C, (.30, .20, .18), .22 * np.clip(rausch(P, 45, 4) * 2 + .4, 0, 1) * fleck(P, (.0, W[1], O['braue'][2] + .03), (.05, .06, .020))) # Ruß gegen das Blenden, ein Streifen unter jedem Auge
def m_segel(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, (.86, .40, .30), .50 * fleck(P, (0, N[1], (N[2] + A[2]) / 2), (.055, .06, .014)) + .25 * fleck(P, N, (.016, .02, .014))); r = np.random.default_rng(21); k = np.zeros(P.shape[:-1])
    for _ in range(80): x, z = r.normal(0, .030), r.normal((N[2] + A[2]) / 2, .012); k = np.maximum(k, np.exp(-(((P[..., 0] - x) ** 2 + (P[..., 2] - z) ** 2) / r.uniform(.0007, .0013) ** 2)))
    C = mische(C, (.60, .32, .20), .55 * k * (P[..., 1] < W[1] + .015)); C = mische(C, (.96, .72, .62), .7 * linie(P, (.016, M[2] + .006), (.021, M[2] - .012), .0011) * (P[..., 0] < 0)); return mische(C, (.98, .90, .82), .16 * np.clip(rausch(P, 60, 6) * 2, 0, 1) * (P[..., 1] < O['eck'][1])) # Salz auf der Haut
def m_grund(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G, .5 * fleck(P, N, (.022, .03, .022))); C = mische(C, (.60, .36, .32), .45 * fleck(P, M, (.022, .02, .007))); C = falten(P, C, O, 1., (.44, .27, .22)); C = mische(C, (.52, .36, .32), .35 * fleck(P, A + (0, -.006, -.010), (.020, .03, .010))); z = P[..., 2]; v = P[..., 1] < W[1] + .02
    for j in range(4): C = mische(C, (.98, .62, .34), .85 * np.exp(-(((np.abs(P[..., 0]) - .0) ** 2 + (z - O['kinn'][2] - .004 - .0062 * j) ** 2) / .0016 ** 2)) * v) # vier Punkte aus rotem Lehm am Kinn, die Zahl der Schläge
    x = np.abs(P[..., 0]); return mische(C, (.98, .62, .34), .80 * (np.exp(-((z - O['braue'][2] - .0095 - .20 * (x - .03)) / .0013) ** 2) * (np.abs(x - .036) < .017) * (np.sin(x * 1500) > -.4)) * v)
def m_tuer(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G, .55 * fleck(P, N, (.022, .03, .022))) # weniger rote Nase
    C = mische(C, (.36, .23, .26), .62 * fleck(P, A + (.002, -.006, -.014), (.019, .03, .0075)) + .25 * fleck(P, A, (.024, .03, .018))) # er schläft nicht in Betten
    C = mische(C, (.58, .36, .31), .55 * fleck(P, M, (.024, .02, .008))); s = P - (W + (-.012, 0, .001)); t = (s[..., 0] * .5 + s[..., 2] * .87); q = s[..., 0] * .87 - s[..., 2] * .5; C = mische(C, (.93, .74, .66), .85 * np.exp(-(q / .0013) ** 2) * (np.abs(t) < .016) * (P[..., 1] < W[1] + .03)) # alter Schnitt auf der linken Wange
    return mische(C, (.45, .33, .30), .20 * np.clip((M[2] + .010 - P[..., 2]) / .02, 0, 1) * (P[..., 2] > O['kinn'][2] - .02) * (P[..., 1] < O['eck'][1] + .01)) # Bartschatten
def m_winter(P, C, O, G):
    A, N, W = (np.array(O[k]) for k in ('auge', 'nase', 'wange')); C = mische(C, G, .5 * fleck(P, N, (.022, .03, .022))); C = mische(C, (.80, .38, .31), .30 * fleck(P, N, (.016, .022, .014)) + .34 * fleck(P, W + (-.006, -.01, .002), (.022, .03, .014)) * (1 + .5 * rausch(P, 160, 2))) # der Frost hat Farbe dagelassen
    x = np.abs(P[..., 0]); C = mische(C, (.93, .84, .82), .85 * np.clip((x - .108) / .012 + .5 * rausch(P, 240, 5), 0, 1) * (P[..., 2] > A[2] - .04)); C = mische(C, (.50, .22, .28), .5 * np.exp(-((x - .100) / .007) ** 2) * (P[..., 2] > A[2] - .02)) # Narben an den Ohrspitzen
    C = mische(C, (.95, .84, .80), .28 * (rausch(P, 210, 9) > .42) * fleck(P, W + (.002, 0, -.004), (.018, .03, .012))) # helle Flecken auf den Wangen
    return mische(C, (.50, .40, .37), .30 * np.clip((O['mund'][2] + .012 - P[..., 2]) / .02, 0, 1) * (P[..., 2] > O['kinn'][2] - .022) * (P[..., 1] < O['eck'][1] + .015))
def m_lied(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G, .60 * fleck(P, N, (.020, .03, .020))); C = mische(C, (.74, .43, .30), .45 * fleck(P, (0, N[1], (N[2] + A[2]) / 2 - .002), (.050, .05, .012))) # Sonne auf dem Wasser
    r = np.random.default_rng(3); k = np.zeros(P.shape[:-1])
    for _ in range(46): x, z = r.normal(0, .024), r.normal((N[2] + A[2]) / 2 - .003, .008); k = np.maximum(k, np.exp(-(((P[..., 0] - x) ** 2 + (P[..., 2] - z) ** 2) / (r.uniform(.0007, .0012)) ** 2)))
    C = mische(C, (.50, .27, .17), .60 * k * (P[..., 1] < W[1] + .012)); C = mische(C, (.74, .26, .25), .60 * fleck(P, M, (.020, .02, .006)))
    x = P[..., 0] - (A[0] + .003) # drei feine Wellen unter dem linken Auge, mit Tinte gestochen
    for j in range(3): z = A[2] - .0215 - .0048 * j + .0014 * np.sin(x * 620 + j); C = mische(C, (.10, .24, .36), .85 * np.exp(-((P[..., 2] - z) / .00095) ** 2) * (np.abs(x - .004 * j) < .0125 - .0025 * j) * (P[..., 1] < W[1] + .03))
    return C
def m_wacht(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G, .55 * fleck(P, N, (.022, .03, .022))); C = mische(C, (.62, .38, .33), .45 * fleck(P, M, (.025, .02, .008))); C = falten(P, C, O, .46); C = mische(C, (.42, .34, .31), .40 * np.clip((M[2] + .013 - P[..., 2]) / .02, 0, 1) * (P[..., 2] > O['kinn'][2] - .022) * (P[..., 1] < O['eck'][1] + .015)); v = P[..., 1] < W[1] + .025
    s = P - np.array((-.040, 0, A[2] - .004)); q = s[..., 0] * .93 + s[..., 2] * .36; t = -s[..., 0] * .36 + s[..., 2] * .93; k = np.exp(-((q - .0012 * np.sin(t * 260)) / .0015) ** 2) * (t > -.034) * (t < .034) * (np.abs(t - .002) > .0085) * v; C = mische(C, (.98, .72, .62), .85 * k); return mische(C, (.50, .28, .24), .35 * np.exp(-((q - .0026) / .0011) ** 2) * (t > -.032) * (t < .032) * (np.abs(t - .002) > .0085) * v) # Schnitt über das rechte Auge, das er behalten hat
def m_fackel(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G, .45 * fleck(P, N, (.022, .03, .022))); C = mische(C, (.92, .50, .40), .30 * fleck(P, (0, N[1], (N[2] + A[2]) / 2), (.055, .06, .014))); r = np.random.default_rng(31); k = np.zeros(P.shape[:-1])
    for _ in range(90): x, z = r.normal(0, .030), r.normal((N[2] + A[2]) / 2 + .002, .013); k = np.maximum(k, np.exp(-(((P[..., 0] - x) ** 2 + (P[..., 2] - z) ** 2) / r.uniform(.0007, .0013) ** 2)))
    v = P[..., 1] < W[1] + .02; C = mische(C, (.56, .30, .18), .55 * k * v); C = mische(C, (.76, .32, .28), .55 * fleck(P, M, (.022, .02, .007))); s = P - np.array((.040, 0, W[2] - .004)); q = s[..., 2] * .90 - s[..., 0] * .44; t = s[..., 0] * .90 + s[..., 2] * .44
    C = mische(C, (.13, .11, .11), .85 * np.exp(-(q / .0070) ** 2) * np.clip((.022 - np.abs(t)) / .010, 0, 1) * np.clip(.75 + rausch(P, 85, 5), 0, 1) * v); s = P[..., 0] + .012; return mische(C, (.13, .11, .11), .45 * np.exp(-((s / .010) ** 2 + ((P[..., 2] - O['braue'][2] - .014) / .0050) ** 2)) * np.clip(.7 + rausch(P, 80, 8), 0, 1) * v) # Ruß vom Handrücken auf Wange und Stirn
def m_grenz(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G, .5 * fleck(P, N, (.022, .03, .022))); C = mische(C, (.60, .36, .32), .45 * fleck(P, M, (.024, .02, .008))); C = falten(P, C, O, .22, (.42, .27, .22)); C = mische(C, (.44, .34, .30), .26 * np.clip((M[2] + .010 - P[..., 2]) / .02, 0, 1) * (P[..., 2] > O['kinn'][2] - .02) * (P[..., 1] < O['eck'][1] + .012)); v = P[..., 1] < W[1] + .03; x = np.abs(P[..., 0])
    for j, (z, l) in enumerate(((A[2] - .019, .020), (A[2] - .0265, .014))): C = mische(C, (.24, .30, .20), .72 * np.exp(-((P[..., 2] - z - .10 * (x - .04)) / .0024) ** 2) * np.clip((l - np.abs(x - .044)) / .006, 0, 1) * np.clip(.8 + rausch(P, 80, 3 + j), 0, 1) * v) # Farbe aus Laub: bricht die Umrisse im Unterholz
    return mische(C, (.24, .30, .20), .60 * np.exp(-((P[..., 2] - O['braue'][2] - .017) / .0055) ** 2) * (x < .030) * np.clip(.65 + rausch(P, 80, 9), 0, 1) * v)
def m_adern(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G, .55 * fleck(P, N, (.022, .03, .022))); C = mische(C, (.56, .40, .46), .42 * fleck(P, A + (0, -.006, -.010), (.021, .03, .010))); C = mische(C, (.66, .44, .44), .45 * fleck(P, M, (.022, .02, .006))); x, z = P[..., 0], P[..., 2]; v = P[..., 1] < O['eck'][1] - .002
    for j, f in enumerate(((.98, .42, .16), (.30, .66, 1.), (.62, .50, 1.), (.48, .74, .30), (1., .86, .42))): # fünf Adern an der linken Schläfe, jede in ihrem Element
        t = (z - A[2] - .004 - .0088 * j); k = np.exp(-((t - .0022 * np.sin(x * 190 + j * 1.7) - .22 * (x - .06)) / .00125) ** 2) * np.clip((x - .046 + .003 * j) / .010, 0, 1); C = mische(C, f, .90 * k * v)
    return C
def m_glut(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G, .5 * fleck(P, N, (.022, .03, .022))); C = mische(C, (.76, .38, .33), .55 * fleck(P, M, (.023, .02, .008))); C = falten(P, C, O, .30, (.46, .30, .24)); x, z = np.abs(P[..., 0]), P[..., 2]; v = P[..., 1] < W[1] + .025; gold = (1., .80, .36); b = O['braue'][2]
    C = mische(C, gold, .95 * np.exp(-((P[..., 0] ** 2 + (z - b - .012) ** 2) / .0030 ** 2)) * v) # Goldstaub: die Sonne auf der Stirn, ein Strich unter den Augen
    for a in (-1.05, -.52, 0, .52, 1.05): p = np.array((sin(a), cos(a))); d = P[..., 0] * p[0] + (z - b - .012) * p[1]; q = P[..., 0] * p[1] - (z - b - .012) * p[0]; C = mische(C, gold, .90 * np.exp(-(q / .0009) ** 2) * (d > .0055) * (d < .0125) * v)
    return mische(C, gold, .80 * np.exp(-((z - A[2] + .0165 - .16 * (x - .03)) / .0011) ** 2) * (np.abs(x - .036) < .015) * v)
def m_garn(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G, .45 * fleck(P, N, (.022, .03, .022))); C = mische(C, (.94, .56, .48), .34 * fleck(P, W + (-.010, -.01, -.008), (.018, .03, .014))); C = mische(C, (.76, .42, .38), .50 * fleck(P, M, (.022, .02, .007))); C = mische(C, (.60, .42, .42), .30 * fleck(P, A + (0, -.006, -.012), (.019, .03, .008))); C = falten(P, C, O, .52)
    v = P[..., 1] < W[1] + .02; r = np.random.default_rng(17); k = np.zeros(P.shape[:-1])
    for _ in range(26): x, z = r.normal(0, .026), r.normal((N[2] + A[2]) / 2, .010); k = np.maximum(k, np.exp(-(((P[..., 0] - x) ** 2 + (P[..., 2] - z) ** 2) / r.uniform(.0007, .0011) ** 2)))
    C = mische(C, (.62, .38, .26), .45 * k * v); q = P[..., 0] + .026; z = P[..., 2] - O['kinn'][2] - .012; C = mische(C, (.98, .76, .68), .75 * np.exp(-((q - .3 * z) / .0011) ** 2) * (np.abs(z) < .011) * v) # am Kinn einmal selbst genäht
    return mische(C, (.72, .44, .38), .7 * np.exp(-((q - .3 * z) / .0040) ** 2) * (np.abs(z) < .011) * (np.sin(z * 1900) > .55) * v)
def m_netz(P, C, O, G):
    A, N, M, W = (np.array(O[k]) for k in ('auge', 'nase', 'mund', 'wange')); C = mische(C, G, .60 * fleck(P, N, (.022, .03, .022))); C = mische(C, (.52, .30, .42), .55 * fleck(P, M, (.022, .02, .007))); C = mische(C, (.40, .30, .42), .55 * fleck(P, A + (0, -.006, .002), (.024, .03, .014))); v = P[..., 1] < O['eck'][1]; x, z = P[..., 0], P[..., 2]; r = np.random.default_rng(6); b = O['braue'][2] + .016
    for _ in range(9): a, dx, dz, l = r.uniform(.5, 1.1) * r.choice((-1, 1)), r.normal(0, .004), r.normal(0, .004), r.uniform(.007, .013); p = (x - dx) * cos(a) + (z - b - dz) * sin(a); q = -(x - dx) * sin(a) + (z - b - dz) * cos(a); C = mische(C, (1., .80, .84), .72 * np.exp(-(q / .0009) ** 2) * (np.abs(p) < l) * v) # was auf der Stirn stand, hat sie ausgekratzt
    for j in range(3): C = mische(C, (1., .92, 1.), .80 * np.exp(-((np.hypot(np.abs(x) - A[0] - .021 - .0052 * j, z - A[2] + .013 + .0042 * j)) / (.0017 - .0003 * j)) ** 2) * (P[..., 1] < W[1] + .03))
    return C
MALE = dict(Krieger=(m_wacht, (.40, .52, .60)), Klinge=(m_fackel, (.80, .56, .18)), Bogenschuetze=(m_grenz, (.42, .46, .22)), Magier=(m_adern, (.62, .66, 1.)), Priesterin=(m_glut, (.86, .52, .16)), Heilerin=(m_garn, (.30, .56, .46)), Nachtelbpriesterin=(m_netz, (1., .42, .62)),
    Nachtschuldner=(m_nacht, (.80, .62, .30)), Waldrufer=(m_wald, (.50, .72, .22)), Nebelrufer=(m_nebel, (.72, .86, .92)), Schwurhueter=(m_schwur, (.62, .36, .14)), Breschenschmied=(m_schmied, (.46, .56, .62)), Drachenwacht=(m_drache, (.95, .50, .14)), Segelhand=(m_segel, (.20, .70, .72)), Grundhorcher=(m_grund, (.44, .26, .16)),
    Tuerschatten=(m_tuer, (.62, .56, .40)), Winteraxt=(m_winter, (.55, .80, 1.)), Liedtraeger=(m_lied, (.10, .46, .70)))
def lade(n): im = bpy.data.images.load(FIGUREN + n); im.colorspace_settings.name = 'Non-Color'; w = im.size[0]; a = np.empty(w * w * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(w, w, 4)
def sichere(a, n):
    w = a.shape[0]; im = bpy.data.images.new('aus', w, w); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(a.astype(np.float32).ravel()); im.filepath_raw = FIGUREN + n; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); print('BILD', n)
def malen(art):
    f, iris = MALE[art]; w = GRUND[art]['weib']; s = Schneider(w); a = lade('T_Haut_Elf_%s_farbe.png' % ('Female' if w else 'Male')); a = a.reshape(1024, 2, 1024, 2, 4).mean((1, 3))
    if art.startswith('Nachtelb'): a[..., :3] = mische(a[..., :3], a[..., :3].mean(-1)[..., None] * np.array((.90, 1., 1.14)), .55) # weniger Rot, am ganzen Körper
    n = 1024; me = s.body.data; uv = me.uv_layers.active.data; P = np.zeros((n, n, 3)); da = np.zeros((n, n), bool); hz = s.B['Head'].z
    for q in me.polygons:
        if max(me.vertices[i].co.z for i in q.vertices) < hz - .03 or s.dom[q.vertices[0]].startswith(('upper', 'lower', 'hand')): continue
        L = list(q.loop_indices)
        for k in range(1, len(L) - 1):
            T = [L[0], L[k], L[k + 1]]; U = np.array([uv[i].uv[:] for i in T]) * n - .5; V = np.array([me.vertices[me.loops[i].vertex_index].co[:] for i in T]); x0, y0 = np.floor(U.min(0)).astype(int) - 1; x1, y1 = np.ceil(U.max(0)).astype(int) + 2; X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); M = np.array([U[1] - U[0], U[2] - U[0]]).T; dt = np.linalg.det(M)
            if abs(dt) < 1e-9: continue
            I = np.linalg.inv(M); D = np.stack([X - U[0][0], Y - U[0][1]], -1) @ I.T; b = np.stack([1 - D.sum(-1), D[..., 0], D[..., 1]], -1); ok = (b > -.35).all(-1); innen = (b > -1e-3).all(-1); Yk, Xk = Y[ok] % n, X[ok] % n; nimm = innen[ok] | ~da[Yk, Xk]; P[Yk[nimm], Xk[nimm]] = (b[ok] @ V)[nimm]; da[Yk[nimm], Xk[nimm]] = True
    C = a[..., :3].copy(); G = np.median(C[da], 0); neu = f(P, C, ORTE[w], G); C[da] = neu[da]; a[..., :3] = np.clip(C, 0, 1); sichere(a, 'T_Haut_%s_farbe.png' % art)
    e = lade('T_Auge_Green.png'); m = e.shape[0]; Y, X = np.mgrid[0:m, 0:m]; r = np.hypot(X - m * .4985, Y - m * .5005) / m; k = np.clip((.112 - r) * 60, 0, 1); hell = e[..., :3].min(-1); l = e[..., :3].max(-1); q = np.clip((l * 1.75)[..., None] * np.array(iris) + np.clip((.095 - r) / .05, 0, 1)[..., None] * .06 * np.array(iris), 0, 1); q = np.where((hell > .45)[..., None], e[..., :3], q); q *= np.where(r < .040, .10, 1)[..., None] * 1. + (r < .040)[..., None] * (hell > .45)[..., None] * .9; e[..., :3] += (q - e[..., :3]) * k[..., None]; sichere(e, 'T_Auge_%s.png' % art)
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]
    for n in A or MALE: bpy.ops.wm.read_factory_settings(use_empty=True); malen(n)
    print('FERTIG')
