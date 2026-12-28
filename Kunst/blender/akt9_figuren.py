"""Akt IX: Baupläne der Nachtelben (Schütze, Klinge, Weberin, Wache), der Löscherin, der Amme, Morniels, der Achten, der Versunkenen und der Leute von Nandemar.
Gebaut wird mit der Schmiede aus dem ersten Spiel (schmiede.py), Ausgabe mit akt9_figuren_export.py.
Alle Figuren tragen dasselbe Skelett wie die übrigen Elben, darum laufen auch dieselben Bewegungen."""
from figuren import *
SEIDE, SEIDE2, CHITIN, FADEN, SCHALE, GAZE, WOLLE, LEINEN, JUWEL = range(22, 31)
WS = lambda p: {'spine_03': 1}
WK = lambda p: {'Head': 1}

# ---------- Hilfen ----------
def neu_messen(s):
    """Nach einer Umformung des Körpers alle Suchbäume neu anlegen (wie in Figur.__init__)"""
    me = s.body.data; me.update(); s.bv = [v.co.copy() for v in me.vertices]; s.bn = [v.normal.copy() for v in me.vertices]; s.kd = KDTree(len(s.bv)); [s.kd.insert(p, i) for i, p in enumerate(s.bv)]; s.kd.balance()
    core = lambda n: n.startswith(('pelvis', 'spine', 'neck', 'clavicle', 'thigh')); s.torso = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(core(s.dom[i]) for i in f)]); s.all = BVHTree.FromPolygons(s.bv, s.bf)
    s.seite = {b: BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(s.dom[i].endswith('_' + b) for i in f)]) for b in 'lr'}
def umformen(s, f, kopf=False):
    for o in (s.body, s.eyes, s.hair, s.brauen) if kopf else (s.body,):
        if o:
            for v in o.data.vertices: v.co = f(v.co.copy())
            o.data.update()
    neu_messen(s)
def eigenes(s, name, f):
    """Ein Kleidungsstück als eigenes Netz im selben Texturblatt, damit das Spiel es einzeln ausblenden kann"""
    alt, s.teil = s.teil, Teil(); f(); o = s.mesh(name); t, s.teil = s.teil, alt; return o, t
def dorn(s, p, d, L, r, w, bieg=Vector(), mat=CHITIN, seg=5, n=6): d = d.normalized(); s.cord([p + d * (L * t) + bieg * (L * t * t) for t in [i / n for i in range(n + 1)]], lambda t: r * (1 - t) ** .8 + .0008, mat, w, seg=seg)
def rand_dorn(s, P, w, n, L, r, d, mat=CHITIN): [dorn(s, P((k + .5) / n), d(P((k + .5) / n)), L * (.7 + .5 * sin((k + .5) / n * pi)), r, w, mat=mat) for k in range(n)]
def weste(s, mat, off=.010, aermel=.985, kragen=.012, it=7, rim=None): # Unterkleid mit langen Ärmeln, liefert Baum und Rumpf ohne Ärmel
    ab = len(s.teil.f); t = s.oberteil(mat, off, aermel, it=it, rim=rim, collar=s.B['neck_01'].z + kragen); return t, rumpfbaum(s, ab)
def baender(s, tree, z0, z1, n, mat=CHITIN, rim=GOLD, off=.010, spitz=.022, nu=36):
    """Hinterleibsringe: geschlossene Reifen, jeder schiebt seinen unteren Rand über den nächsten"""
    for k in reversed(range(n)):
        a0, H = z0 - (z0 - z1) * k / n, (z0 - z1) / n * 1.42
        def f(u, v):
            a = u * 2 * pi; x = min(a, 2 * pi - a); z = a0 - v * H - spitz * v * math.exp(-(x * 1.5) ** 2) - spitz * .7 * v * math.exp(-((pi - x) * 1.5) ** 2); h, _ = s.radius(tree, z, a); d = Vector((sin(a), -cos(a), 0)); h = h if h is not None else Vector((0, 0, z)) + d * .14; h = Vector((h.x, h.y, z))
            return h + d * (off + .013 * v + .007 * math.exp(-(x * 5) ** 2) + .004 * sin(v * pi))
        s.grid(f, nu, 3, mat, lambda p: s.weights(p, ('spine', 'pelvis')), closed=True, thick=.003, su=.9, sv=H, rim=rim, rim_r=.0024, rim_sides='n')
def brustschild(s, tree, unten, mat=CHITIN, rim=GOLD, off=.014, breit=1.18, hinten=True, tief=.055):
    """Halsschild wie bei einem Käfer: vorn und hinten je eine gewölbte Platte mit Kiel und zwei Rillen"""
    nz = s.B['neck_01'].z
    for vorn in (1, 0) if hinten else (1,):
        def f(u, v):
            x = (u - .5) * 2; a = x * lerp(.55, breit, smooth(0, .42, v)) * lerp(1, .74, smooth(.62, 1, v)); a = a if vorn else pi - a; z = lerp(nz - .045 - .024 * (1 - abs(x)) * vorn, unten - tief * math.exp(-(x * 2.2) ** 2), v); h, _ = s.radius(tree, z, a); d = Vector((sin(a), -cos(a), 0)); h = h if h is not None else Vector((0, 0, z)) + d * .15
            return Vector((h.x, h.y, z)) + d * (off + .013 * math.exp(-(x * 6) ** 2) * smooth(0, .3, v) + .007 * sin(v * pi) - .006 * math.exp(-((abs(x) - .45) * 14) ** 2))
        s.plate(f, 22, 10, lambda p: s.weights(p, ('spine', 'clavicle')), mat, rim, .004, .0036, vein=False, scale=.3)
def schulterschale(s, b, lagen=3, g=1., dornen=2, mat=CHITIN, rim=GOLD, hoch=.0):
    """Gewölbte Schalen über der Schulter, nach außen gestaffelt, mit Dornen auf dem Grat"""
    sd = 1 if b == 'l' else -1; j = s.B['upperarm_' + b]; r0 = .070 if s.weib else .086; w = lambda p: {'upperarm_' + b: .55, 'clavicle_' + b: .45}
    for k in reversed(range(lagen)):
        L, r, o = (.155 - .010 * k) * g, (r0 + .036 - .006 * k) * g, -.058 + .058 * k * g
        def f(u, v):
            x = (u - .5) * 2; ph = x * lerp(1.15, 1.62, sin(min(1, v * 1.3) * pi / 2)) * (1 - .22 * smooth(.6, 1, v)); rr = r * (.62 + .38 * sin(min(1, v * 1.7) * pi / 2)) + .014 * v ** 4 + .006 * (1 - abs(x)) + hoch * sin(v * pi) * (1 - x * x); return Vector((sd * (abs(j.x) + o + v * L - .018 * x * x), j.y - .010 + sin(ph) * rr, j.z - .010 + cos(ph) * rr - .050 * max(0, v - .45)))
        s.plate(f, 12, 7, w, mat, rim, .004, .0032, vein=False, scale=.18)
        if k < dornen: dorn(s, f(.5, .60) - Vector((0, 0, .004)), Vector((sd * .55, .10, 1)), (.090 - .018 * k) * g, .0125 * g, w, Vector((sd * .45, 0, -.10)))
def stehband(s, mat, hoch=.05, rim=GOLD): stehkragen(s, mat, hoch, .007, .004, 0., rim, .85)
def bahn(s, f, breite, laenge, mat, w, n=14, rim=GOLD, rim_r=.0022, nu=3): s.grid(f, nu, n, mat, w, thick=.0025, su=breite, sv=laenge, rim=rim, rim_r=rim_r)
def rockbahn(s, a0, halb, z0, z1, mat, off=.012, rim=GOLD, schwung=.0, spitz=.0, nu=8, nv=20, dick=.003):
    """Stoffbahn, die auf den Röcken aufliegt (nach s.rock aufrufen). dick=0: ohne Innenseite, die sich beim Gehen nicht durch die Außenseite schieben kann"""
    H = s.huelle
    def f(u, v): x = (u - .5) * 2; a = a0 + x * halb + schwung * v; z = lerp(z0, z1 - spitz * (1 - abs(x)), v); r = max([h(a, z) for h in H] + [s.radius(s.torso, max(z, s.B['thigh_l'].z), a)[0].xy.length + .03]); return Vector((sin(a) * (r + off), -cos(a) * (r + off) * 1.03, z))
    s.grid(f, nu, nv, mat, s.skirt_w, thick=dick, su=halb * .5, sv=z0 - z1, rim=rim, rim_r=.0028); return f
def kopfbaum(s): P = [v.co.copy() for v in s.hair.data.vertices] if s.hair else []; return BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(s.dom[i].startswith(('Head', 'neck')) for i in f)]), (BVHTree.FromPolygons(P, [list(f.vertices) for f in s.hair.data.polygons]) if P else None)
def augen(s): z = [v.co.z for v in s.eyes.data.vertices]; return (min(z) + max(z)) / 2
def seidenmaske(s, mat, oben=.024):
    """Tuch über Nase und Mund, fällt vom Kinn in den Kragen"""
    ko, _ = kopfbaum(s); ze, nk = augen(s), s.B['neck_01']; Z = [ze + .004 - i * .006 for i in range(40)]; cy = .030 + nk.y * .3; T = {}
    def spalte(i, n=28):
        if i not in T:
            a = (i / n - .5) * 2 * 1.42; d = Vector((sin(a), -cos(a), 0)); R, m = [], 0
            for z in Z: h = ko.ray_cast(Vector((0, cy, z)) + d * .3, -d)[0]; r = (h - Vector((0, cy, z))).length if h is not None else .05; r = min(r, .20 if abs(a) < .95 else .115); m = max(m - .0011, r); R.append(m)
            T[i] = (d, R)
        return T[i]
    glatt = {}
    def reihe(i):
        if i not in glatt: N = [spalte(clamp(i + o, 0, 28))[1] for o in (-2, -1, 0, 1, 2)]; glatt[i] = [max(N[2][j], (N[1][j] + N[3][j]) / 2, (N[0][j] + N[4][j]) / 2, max(N[1][j], N[3][j]) - .006) for j in range(len(Z))]
        return glatt[i]
    def f(u, v):
        i = round(u * 28); d, R = spalte(i)[0], reihe(i); x = abs(u - .5) * 2; z = lerp(ze - oben + .014 * x ** 2 + .004 * math.exp(-(x * 6) ** 2), nk.z + .020, v); q = clamp((Z[0] - z) / .006, 0, 38.99); k = int(q); r = lerp(R[k], R[k + 1], q - k) + .0080 + .002 * sin(v * 16 + x * 3); return Vector((0, cy, z)) + d * r
    s.grid(f, 28, 14, mat, lambda p: (lambda t: {'Head': 1 - t, 'neck_01': t})(smooth(ze - .07, nk.z + .03, p.z)), su=.25, sv=.16, rim=GOLD, rim_r=.0016)
def zopf(s, P, r, w, mat=None):
    """Dreisträhniger Zopf entlang P, als Haar angehängt"""
    S = []; n = len(P)
    for ph in range(3):
        Q = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); q = d.cross(Vector((0, 1, 0))); q = q.normalized() if q.length > .05 else Vector((1, 0, 0)); h = d.cross(q); t = i / (n - 1); a = t * n * .62 + ph * 2 * pi / 3; Q.append(p + (q * cos(a) + h * sin(2 * a) * .45) * r * .75 * (1 - .35 * t))
        S.append((Q, lambda t: r * .80 * (1.02 - .55 * t), .9))
    haar_dazu(s, S, w)
def brustzopf(s, seiten, L, r=.019, x1=.082):
    """Zopf vom Ohr über das Schlüsselbein nach vorn, liegt auf der fertigen Kleidung (nach allen Kleidern aufrufen)"""
    K = BVHTree.FromPolygons(s.teil.v, s.teil.f); hz, nk = s.B['Head'].z, s.B['neck_01']
    for sd in seiten:
        P = []; y = nk.y - .070
        for i in range(27):
            t = i / 26; z = lerp(hz + .050, nk.z - L, t); x = sd * lerp(.074, x1, smooth(0, .45, t)); H = [K.ray_cast(Vector((x + dx, -.6, z + dz)), Vector((0, 1, 0)))[0] for dx in (-r, 0, r) for dz in (-.012, .012)]; H = [h.y for h in H if h is not None and h.y < .08]; y = min(H) - r * 1.05 if H else y
            P.append(Vector((x, lerp(.062, y, smooth(hz + .01, nk.z - .01, z)), z)))
        for _ in range(3): P = [P[0]] + [Vector((q.x, min(q.y, (a.y + 2 * q.y + b.y) / 4), q.z)) if q.z < nk.z - .03 else (a + q * 2 + b) / 4 for a, q, b in zip(P, P[1:], P[2:])] + [P[-1]]
        zopf(s, P, r, zopfgewicht(s)); s.cord([P[-3] + Vector((sin(a) * r * .8, cos(a) * r * .8, 0)) for a in [i / 10 * 2 * pi for i in range(10)]], .0042, FADEN, zopfgewicht(s), True, 5)
def ohren_anlegen(s): # unter Schleier und Haube liegen die Ohren nach hinten am Kopf
    for v, p in zip(s.body.data.vertices, s.bv):
        x = abs(p.x) - .072
        if s.dom[v.index] == 'Head' and x > 0 and p.y > .0 and p.z > s.B['Head'].z + .02: v.co.x = math.copysign(.072 + x * .10, p.x); v.co.y += x * .50; v.co.z -= x * .25
    neu_messen(s)
def teile_haar(me):
    """Zusammenhängende Stücke des Haarnetzes als Punktlisten"""
    N = [[] for _ in me.vertices]; [(N[a].append(b), N[b].append(a)) for a, b in (k.vertices for k in me.edges)]; offen = set(range(len(N))); G = []
    while offen:
        st, g = [offen.pop()], []
        while st: q = st.pop(); g.append(q); n = [x for x in N[q] if x in offen]; st += n; offen -= set(n)
        G.append(g)
    return G
def sanfte_brauen(s, k=.62):
    """Die gelieferten Brauen blicken zornig: innen heben, außen senken, auf die Stirn auflegen"""
    ko, _ = kopfbaum(s); z = augen(s)
    for o in {s.brauen, s.hair} - {None}:
        for g in teile_haar(o.data):
            P = [o.data.vertices[i].co for i in g]
            if max(p.y for p in P) > .0 or not z - .004 < min(p.z for p in P) <= max(p.z for p in P) < z + .045: continue
            m = sum(abs(p.x) for p in P) / len(P)
            for p in P: vor = (lambda h: h.y - p.y if h is not None else 0)(ko.ray_cast(Vector((p.x, -.5, p.z)), Vector((0, 1, 0)))[0]); p.z += k * (m - abs(p.x)); h = ko.ray_cast(Vector((p.x, -.5, p.z)), Vector((0, 1, 0)))[0]; p.y = h.y - vor if h is not None else p.y
        o.data.update()
def straff(s):
    """haar_straff, danach den losen Haarstreif entfernen, der sonst quer über der Stirn stehen bleibt"""
    haar_straff(s); z = augen(s); me = s.hair.data; weg = {i for g in teile_haar(me) if min(me.vertices[i].co.z for i in g) > z + .034 and max(me.vertices[i].co.z for i in g) < z + .055 for i in g}
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in weg], context='VERTS'); bm.to_mesh(me); bm.free(); me.update()
def juwel(s): s.teil.m = [JUWEL if m == KRISTALL else m for m in s.teil.m]
def zopfgewicht(s): hz = s.B['Head'].z; return lambda p: (lambda t: {'Head': 1 - t, 'spine_03': t})(smooth(hz + .02, hz - .16, p.z))

# ---------- Die vier Nachtelben: ein Kleidersatz aus Seide und Chitin ----------
def nachtelbgrund(s, beine=.36, kragen=.055):
    s.spinne = True; s.hose(SEIDE); s.stiefel(beine, LEDER, None); t, r = weste(s, SEIDE, kragen=.004); stehband(s, SEIDE2, kragen); return t, r
def beinplatten(s): s.beinschiene(CHITIN, GOLD)
def nachtelbklinge(s): # schlank und offen: Schale am linken Unterarm wie bei einer Fangschrecke, rote Bänder, kurze geteilte Schöße
    nk = s.B['neck_01']; t, r = nachtelbgrund(s); s.rock(SEIDE, .42, .085, .014, offen=.40, spalt=.62, falten=11, saat=3, nu=84, nv=18); s.rock(SEIDE2, .74, .040, .034, offen=.75, spalt=.70, falten=9, saat=6, nu=72, nv=11)
    baender(s, r, s.B['spine_03'].z + .015, s.taille - .010, 4); brustschild(s, r, s.B['spine_03'].z - .015); s.guertel(off=.036, breite=.050, mat=SEIDE2)
    schulterschale(s, 'l', 3, 1.0, 2); schulterschale(s, 'r', 1, .86, 0); s.armschiene(CHITIN); beinplatten(s)
    e, h = s.B['lowerarm_l'], s.B['hand_l']; w = lambda p: {'lowerarm_l': 1}; zo = lambda v: (lambda x: (s.seite['l'].ray_cast(Vector((x, lerp(h.y, e.y, v), e.z + .2)), Vector((0, 0, -1)))[0] or Vector((0, 0, e.z + .04))).z + .010 + .012 * smooth(.75, 1, v))(max(lerp(h.x - .012, e.x - .115, v), e.x - .02)) # Fangklinge: liegt außen auf der Schiene, die Spitze steht über den Ellbogen
    s.grid(lambda u, v: (lambda x, b: Vector((lerp(h.x - .012, e.x - .115, v), lerp(h.y, e.y, v) + x * .0065 * (1 - v), zo(v) + (.012 + .062 * sin(min(1, v * 1.15 + .12) * pi) ** .8) * b)))((1 if u < .5 else -1) * (1 - abs(u - .5) * 2), 1 - abs(u - .5) * 2), 8, 14, CHITIN, w, closed=True, su=.12, sv=.3)
    for k in range(6): v = .18 + .12 * k; dorn(s, Vector((lerp(h.x - .012, e.x - .115, v), lerp(h.y, e.y, v), zo(v) + .004 + .070 * sin(min(1, v * 1.15 + .12) * pi) ** .8)), Vector((-.65, 0, 1)), .032, .0060, w)
    for a0, L, k in ((-1.15, .62, 0), (-1.42, .74, 1), (2.75, .56, 2)): rockbahn(s, a0, .085, s.taille - .01, s.taille - L, SEIDE2, .016 + .005 * k, schwung=-.18 if a0 < 0 else .10, spitz=.05, nu=3, nv=16)
    s.haut_beschneiden(sichtbar()); s.langes_haar(.36, .066); s.stirnreif(GOLD); juwel(s)
def nachtelbschuetze(s): # hell verhülltes Gesicht, Halbmantel über der Bogenschulter, hoher Zopf, Köcher
    nk = s.B['neck_01']; t, r = nachtelbgrund(s, .30, .062); s.rock(SEIDE, .74, .050, .014, offen=.10, spalt=.30, falten=11, saat=5, nu=84, nv=14); baender(s, r, s.taille + .115, s.taille - .015, 3, off=.012)
    brustschild(s, r, s.B['spine_03'].z + .005, hinten=False, breit=1.0); s.guertel(off=.034, mat=LEDER); s.koecher(); s.armschiene(LEDER); schulterschale(s, 'r', 2, .92, 1)
    fu, kn = s.B['foot_l'], s.B['calf_l'] # helle Seidenwickel um Waden und Unterarme
    for sd, b in ((1, 'l'), (-1, 'r')):
        P = []; tr = s.seite[b]
        for i in range(200): q = i / 199; c = s.B['calf_' + b].lerp(s.B['foot_' + b], lerp(.02, .82, q)); a = q * 2 * pi * 12; d = Vector((cos(a), sin(a), 0)); h = tr.ray_cast(c + d * .16, -d)[0]; P.append((h if h is not None and (h - c).length < .11 else c + d * .055) + d * .0125)
        s.cord(P, .0062, SEIDE2, lambda p, b=b: {'calf_' + b: 1}, seg=4, flat=1.8)
        e, h_ = s.B['upperarm_' + b], s.B['lowerarm_' + b]; P = []
        for i in range(100): q = i / 99; c = e.lerp(h_, lerp(.50, .92, q)); a = q * 2 * pi * 7; d = Vector((0, sin(a), cos(a))); h = tr.ray_cast(c + d * .14, -d)[0]; P.append((h if h is not None and (h - c).length < .09 else c + d * .045) + d * .0135)
        s.cord(P, .0050, SEIDE2, lambda p, b=b: {'upperarm_' + b: 1}, seg=5, flat=1.6)
    # Halbmantel: liegt auf der linken Schulter, vorn kurz, hinten bis zur Hüfte
    rumpf = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(not s.dom[i].startswith(('Head', 'neck')) and abs(s.bv[i].x) < s.B['upperarm_l'].x + .07 for i in f)]); lage = s.lagen[0]; top = nk.z + .002
    def m(u, v):
        a = lerp(.12, 3.05, u); x = sin(a); L = lerp(.20, .50, smooth(1.2, 2.8, a)); R0 = .072; r = R0 + .150 * smooth(0, .42, v) * (.55 + .45 * abs(x)) + .030 * v; px, py = x * r * 1.06, nk.y - .012 - cos(a) * r; z = top - .004 - .050 * smooth(.05, .42, v) - L * max(0, v - .30) ** 1.05 * 1.25; h = rumpf.ray_cast(Vector((px, py, top + .15)), Vector((0, 0, -1)))[0]
        if h is not None: z = max(z, h.z + .030) if v < .5 else z
        q = Vector((px, py, z)); l, n, _, d = s.torso.find_nearest(q)
        if l is not None and (q - l).dot(n) < .045: q = q + n * (.045 - (q - l).dot(n))
        fo = sin(a * 8 + 1) * .013 * smooth(.35, 1, v); q.x += x * fo; q.y -= cos(a) * fo; return q
    s.grid(m, 40, 16, SEIDE2, lambda p: s.weights(p, ('spine', 'clavicle')) if p.x < .08 else (lambda k: {'clavicle_l': .55 * k, 'upperarm_l': .22 * k, 'spine_03': 1 - .77 * k})(smooth(.08, .20, p.x)), thick=.004, su=.9, sv=.5, rim=GOLD, rim_r=.0032)
    s.stein(Vector((.055, nk.y - .098, nk.z - .050)), .014, WS); seidenmaske(s, SEIDE2); s.haut_beschneiden(sichtbar()); straff(s); hochzopf(s); juwel(s)
def nachtelbwache(s): # schwer: Deckflügel auf dem Rücken, Hornhelm, breite Schalen, langer heller Waffenrock
    nk = s.B['neck_01']; t, r = nachtelbgrund(s, .34, .040); s.rock(SEIDE, .30, .085, .016, offen=.06, spalt=.30, falten=13, saat=8, nu=96, nv=20); rockbahn(s, 0, .34, s.taille - .01, .34, SEIDE2, .010, spitz=.07)
    baender(s, r, s.B['spine_03'].z + .015, s.taille - .010, 4, off=.014); brustschild(s, r, s.B['spine_03'].z - .02, off=.022, breit=1.26)
    for k in reversed(range(2)): # Hüftschalen
        for a0 in (.95, 1.75, -.95, -1.75):
            def f(u, v): x = (u - .5) * 2; a = a0 + x * .42 * (1 - .35 * v * v); z = s.taille - .015 - (.17 + .12 * k) * v * (1 - .15 * x * x); h = s.radius(s.torso, max(z, s.B['thigh_l'].z - .02), a)[0]; r = max(h.xy.length if h is not None else .16, .175 * smooth(0, .5, v)) + .046 - .010 * k + .075 * v + .008 * (1 - abs(x)); return Vector((sin(a) * r, -cos(a) * r, z))
            s.plate(f, 8, 6, s.skirt_w, CHITIN, GOLD, .004, .003, vein=False)
    s.guertel(off=.046, breite=.062); [schulterschale(s, b, 3, 1.22, 2, hoch=.012) for b in 'lr']; s.armschiene(CHITIN); beinplatten(s)
    # Deckflügel: zwei harte Schalen, oben an den Schulterblättern, unten leicht gespreizt
    for sd in (1, -1):
        def fl(u, v):
            x = u; z = nk.z - .035 - .80 * v; b = .030 + (.205 * sin(min(1, v * 1.9 + .30) * pi / 2) * (1 - .62 * smooth(.50, 1, v) ** 1.5)); sp = .012 + .070 * v; px = sd * (sp + x * b); h = s.radius(s.torso, max(z, s.taille), pi - sd * .25)[0]; R = (h.y if h is not None else .16); y = max(R, .13) + .060 + .055 * sin(v * pi * .8) + .055 * v - .085 * x ** 2.2 + .010 * math.exp(-((x - .5) * 9) ** 2); return Vector((px, y, z + .02 * x))
        def wf(p): k = smooth(nk.z - .30, nk.z - .75, p.z); return {'spine_03': (1 - k) * .75, 'spine_01': (1 - k) * .25 + .45 * k, 'pelvis': .55 * k} if k > .01 else {'spine_03': .75, 'spine_01': .25}
        s.plate(fl, 10, 18, wf, CHITIN, GOLD, .006, .0038, vein=False, scale=.4); [dorn(s, Vector(fl(.55, .05 + .09 * k)), Vector((sd * .25, 1, .55)), .055 - .010 * k, .010, wf) for k in range(3)]
    s.haut_beschneiden(sichtbar()); hornhelm(s); maehne(s); juwel(s)
def hornhelm(s):
    """Käferhelm: glatte Haube mit gegabeltem Horn, die Ohren treten seitlich aus, Kieferzangen rahmen das Gesicht"""
    hv = [s.bv[i] for i in range(len(s.bv)) if s.dom[i] == 'Head']; zt = max(p.z for p in hv); br = [p for p in hv if p.z > zt - .10 and abs(p.x) < .1]; rx = max(abs(p.x) for p in br) + .018; y0, y1 = min(p.y for p in br) - .016, max(p.y for p in br) + .020; cy, ry = (y0 + y1) / 2, (y1 - y0) / 2; zb = zt - .088
    def rand(a): a = abs((a + pi) % (2 * pi) - pi); return zb + .014 * math.exp(-(a * 3) ** 2) + .012 * math.exp(-((a - 1.62) * 3.5) ** 2) - .125 * smooth(2.0, 2.7, a) - .012 * math.exp(-((a - .75) * 5) ** 2)
    s.haar_schnitt(lambda p: p.z > rand(math.atan2(p.x, -(p.y - cy))) + .004)
    def schale(a, t, g=0.): z0 = rand(a); z = lerp(z0, zt + .040, t ** .92); k = clamp((z - zb) / (zt + .040 - zb)); r = math.sqrt(max(0, 1 - k ** 2.3)); fl = .022 * smooth(zb - .02, zb - .13, z); gr = .010 * math.exp(-(((a + pi) % (2 * pi) - pi) * 5) ** 2) + .010 * math.exp(-(((a % (2 * pi)) - pi) * 5) ** 2); return Vector((sin(a) * (rx * r + fl + g), cy - cos(a) * (ry * r + fl + g + gr * r), z + gr))
    s.grid(lambda u, v: schale(u * 2 * pi, v), 40, 12, CHITIN, WK, closed=True, su=.6, sv=.3, rim=GOLD, rim_r=.0042, rim_sides='v'); s.grid(lambda u, v: schale((1 - u) * 2 * pi, v * .97, -.005), 24, 6, DUNKEL, WK, closed=True)
    for a in (.42, -.42, .85, -.85): s.cord([schale(a + (.9 if a > 0 else -.9) * t * .5, .06 + .84 * t, .002) for t in [i / 14 for i in range(15)]], .0026, GOLD, WK)
    st = schale(0, .42, -.012); P = [st + Vector((0, -.150 * t - .035 * sin(t * pi), .235 * t ** 1.35)) for t in [i / 12 for i in range(13)]]; s.cord(P, lambda t: .023 * (1 - t) ** .6 + .004, CHITIN, WK, seg=8)
    for sd in (1, -1):
        dorn(s, P[8], Vector((sd * .8, -.55, .85)), .085, .0095, WK, Vector((0, 0, .5))); dorn(s, P[11], Vector((sd * .55, -.35, 1)), .055, .0075, WK)
        zx = Vector((sd * (rx + .004), cy - ry * .55, zb + .010)); s.cord([zx, zx + Vector((sd * .014, -.032, -.045)), zx + Vector((sd * .004, -.052, -.100)), zx + Vector((-sd * .030, -.058, -.142))], lambda t: .0145 * (1 - t) ** .6 + .002, CHITIN, WK, seg=7) # Kieferzange
        dorn(s, zx + Vector((0, .03, .02)), Vector((sd * .55, .62, .85)), .13, .012, WK, Vector((-sd * .15, .35, 0)))
def maehne(s):
    """Weißes Haar, das unter dem Helm hervorfällt und zwischen den Deckflügeln liegt"""
    hz, nk = s.B['Head'].z, s.B['neck_01']; S = []
    for k in range(9): x = (k - 4) / 4; L = .40 - .06 * abs(x) - .025 * (k % 3); S.append(([Vector((x * lerp(.060, .040, t) + .004 * sin(t * 8 + k), lerp(.100, .185, smooth(0, .50, t)) + .030 * t - .020 * abs(x) + .008 * (k % 2), hz + .085 - (L + .035) * t)) for t in [i / 12 for i in range(13)]], lambda t: .0165 * (sin(clamp(.30 + t * .70) * pi) ** .5 + .05), .7))
    haar_dazu(s, S, zopfgewicht(s))
def nachtelbweberin(s): # bodenlang, weite Ärmel, hinter dem Kopf ein Netzfächer auf acht Rippen
    s.spinne = True; nk = s.B['neck_01']; s.stiefel(.16, LEDER, None); t, r = weste(s, SEIDE2, .009, kragen=.006); s.rock(SEIDE2, .040, .105, .010, falten=17, tiefe=.022, saat=5, nu=96, nv=20)
    s.oberteil(SEIDE, .018, .90, flare=1.25, it=9, collar=nk.z - .030); s.rock(SEIDE, .030, .165, .024, offen=.18, spalt=.36, falten=14, tiefe=.034, saat=7); stehband(s, SEIDE, .058); baender(s, s.lagen[-1], s.taille + .10, s.taille - .020, 3, off=.024); s.guertel(off=.040, mat=CHITIN)
    brustschild(s, s.lagen[-1], s.B['spine_03'].z + .035, off=.014, breit=.86, hinten=False, tief=.075); [schulterschale(s, b, 2, .96, 0) for b in 'lr']; faecher(s); s.haut_beschneiden(sichtbar(.02)); straff(s); brustzopf(s, (1, -1), .30); beinkrone(s); juwel(s)
def faecher(s):
    """Netzfächer: acht Chitinrippen aus dem Rücken, dazwischen durchhängende Seide mit Fadenbögen"""
    nk = s.B['neck_01']; o = Vector((0, nk.y + .075, nk.z - .10)); n = 8; A = [lerp(-1.32, 1.32, k / (n - 1)) for k in range(n)]; L = [.47 - .10 * abs(a / 1.32) ** 1.6 for a in A]
    P = lambda a, r: o + Vector((sin(a) * r, .020 + .20 * r + .16 * r * r, cos(a) * r * .98)); w = lambda p: {'spine_03': 1}
    for a, l in zip(A, L): s.cord([P(a, .06 + (l + .055) * t) for t in [i / 12 for i in range(13)]], lambda t: .0095 * (1 - t) ** .7 + .0016, CHITIN, w, seg=6); s.stein(P(a, .06 + l * .52), .0095, w, CHITIN)
    for i in range(n - 1):
        f = lambda u, v: P(lerp(A[i], A[i + 1], u), .075 + (lerp(L[i], L[i + 1], u) * (1 - .30 * sin(u * pi))) * v) + Vector((0, .018 * sin(u * pi) * v, 0)); s.grid(f, 6, 8, SEIDE2, w, thick=.002, su=.14, sv=.42)
        for v in (.38, .58, .78, .99): s.cord([Vector(f(u, v)) + Vector((0, -.003, 0)) for u in [q / 6 for q in range(7)]], .0024, FADEN, w, seg=4)
def beinkrone(s):
    """Stirnreif, aus dem sechs dünne Glieder nach hinten oben steigen"""
    z = augen(s) + .066; R = kopfreif(s, z); [s.cord([R(a, .004 * sin(a * 9 + ph) + .010 * (1 - cos(a)) * .6, .002) for a in [i / 80 * 2 * pi for i in range(80)]], .0026, GOLD, WK, True) for ph in (0, pi)]
    for sd in (1, -1):
        for k in range(3): a = sd * (.42 + .42 * k); p = R(a, .006, .002); d = Vector((sin(a) * .9, -cos(a) * .35, 0)); s.cord([p, p + d * .034 + Vector((0, -.004, .055)), p + d * .030 + Vector((0, .040, .105 - .012 * k)), p + d * .012 + Vector((0, .098, .130 - .018 * k))], lambda t: .0062 * (1 - t) ** .6 + .0010, CHITIN, WK, seg=6)
    s.stein(R(0, .004, .008), .0115, WK)

# ---------- Die Löscherin ----------
def loescherin(s):
    """Kleid unter dem Schleier. Der Schleier selbst ist ein eigenes Netz, weil er am Ende durchsichtig wird"""
    ohren_anlegen(s); s.spinne = True; nk = s.B['neck_01']; s.stiefel(.16, LEDER, None); t, r = weste(s, SEIDE2, .009, kragen=.006); s.rock(SEIDE2, .030, .110, .012, falten=15, tiefe=.024, saat=5); s.oberteil(SEIDE, .018, .80, flare=1.05, it=9, collar=nk.z - .026); stehband(s, SEIDE2, .050, None); s.guertel(off=.034, mat=SEIDE2, schliesse=False)
    s.haut_beschneiden(sichtbar(.02)); straff(s); schalenfaeden(s); s.dazu = [eigenes(s, 'Schleier', lambda: schleier(s))]
def schalenfaeden(s):
    """Fünf Fäden an jeder Hand. Sie laufen in Verlängerung der Finger, hängen also bei gesenktem Arm und spannen sich, wenn sie die Hand hebt"""
    for sd, b in ((1, 'l'), (-1, 'r')):
        for k, n in enumerate(('thumb', 'index', 'middle', 'ring', 'pinky')):
            p = s.B['%s_04_leaf_%s' % (n, b)]; L = (.17, .36, .25, .42, .30)[k]; d = Vector((sd, (-.62, -.30, -.06, .16, .40)[k], (.10, .30, .16, .34, .20)[k])).normalized()
            def w(q, p=p, n=n, b=b): t = smooth(.0, .10, (q - p).length); return {'%s_03_%s' % (n, b): 1 - t, 'hand_' + b: t} if t < 1 else {'hand_' + b: 1}
            s.cord([p - d * .012 + d * (L * t) for t in [i / 10 for i in range(11)]], .0026, FADEN, w, seg=4); c = p + d * (L + .055); R = .050 + .008 * (k % 3); e1 = d.orthogonal().normalized(); e2 = d.cross(e1)
            P = lambda a, r, h: c + (e1 * cos(a) + e2 * sin(a)) * r + d * h # d zeigt vom Finger weg, das ist bei hängender Hand unten
            for j in range(3): a = j * 2 * pi / 3; s.cord([p + d * (L - .012), P(a, R * .98, -.004)], .0018, FADEN, w, seg=3)
            prof = [(1., -.004), (1.05, .004), (.97, .020), (.74, .038), (.40, .050), (.02, .054)]; inn = [(.94, 0), (.86, .016), (.62, .031), (.30, .040), (.02, .042)]
            for pr, m in ((prof, SCHALE), (inn, DUNKEL)): s.grid(lambda u, v, pr=pr: (lambda i, q: P(u * 2 * pi, R * lerp(pr[i][0], pr[i + 1][0], q), lerp(pr[i][1], pr[i + 1][1], q)))(min(int(v * (len(pr) - 1) + 1e-6), len(pr) - 2), v * (len(pr) - 1) - min(int(v * (len(pr) - 1) + 1e-6), len(pr) - 2)), 14, len(pr) - 1, m, w, closed=True, su=.3, sv=.07, rim=SCHALE if m == SCHALE else None, rim_r=.0032, rim_sides='v')
def schleier(s):
    nk, hz = s.B['neck_01'], s.B['Head'].z; ko, ha = kopfbaum(s); lage = s.lagen; ux = s.B['upperarm_l'].x; cy = .045
    rumpf = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(not s.dom[i].startswith(('Head', 'neck')) and abs(s.bv[i].x) < ux + .055 for i in f)]); top = max(v.co.z for v in s.hair.data.vertices) + .012; N, dz = 72, .010; Z = [top - .006 - i * dz for i in range(110)]; R = [[0] * N for _ in Z]
    for i in range(N):
        a = i / N * 2 * pi; d = Vector((sin(a), -cos(a), 0)); m = 0
        for j, z in enumerate(Z): H = [b.ray_cast(Vector((0, cy, z)) + d * .6, -d)[0] for b in (ko, ha, rumpf)]; r = max([(h - Vector((0, cy, z))).length + (.010 if k < 2 else .044) for k, h in enumerate(H) if h is not None] + [0]); m = max(m, min(r, .30)); R[j][i] = m
    for j in range(len(Z)): k = clamp((top - Z[j]) / .115); R[j] = [max(q, .104 * math.sqrt(1 - (1 - k) ** 2)) for q in R[j]]
    for _ in range(5): R = [[max(q[i], (q[i - 1] + q[i] * 2 + q[(i + 1) % N]) / 4) for i in range(N)] for q in R]
    for _ in range(6): R = [R[0]] + [[max(R[j][i] * .985, (R[j - 1][i] + 2 * R[j][i] + R[min(j + 1, len(Z) - 1)][i]) / 4) for i in range(N)] for j in range(1, len(Z))]
    def rad(a, z): i = (a % (2 * pi)) / (2 * pi) * N; j = clamp((Z[0] - z) / dz, 0, len(Z) - 1.001); i0, j0 = int(i) % N, int(j); q = i - int(i); p = j - j0; return lerp(lerp(R[j0][i0], R[j0][(i0 + 1) % N], q), lerp(R[j0 + 1][i0], R[j0 + 1][(i0 + 1) % N], q), p)
    unten = lambda a: lerp(1.10 if cos(a) > 0 else .90, nk.z - .085, min(1, abs(sin(a)) ** (1.6 if cos(a) > 0 else 3.) * 1.05)) + .012 * sin(a * 11)
    def f(u, v):
        a = u * 2 * pi
        if v < .16: q = v / .16; z = top + .010 - .046 * (1 - cos(q * pi / 2)); r = rad(a, top - .036) * sin(q * pi / 2); return Vector((sin(a) * r, cy - cos(a) * r, z))
        q = (v - .16) / .84; z = lerp(top - .036, unten(a), q ** 1.05); t = smooth(top - .10, nk.z - .12, z); r = rad(a, z) + .002 + (.016 * sin(a * 13 + 1.2 * sin(a * 2)) + .010) * t + .012 * smooth(.8, 1, q); return Vector((sin(a) * r, cy - cos(a) * r, z))
    def w(p): t = smooth(hz + .01, nk.z - .06, p.z); o = {n: x * t for n, x in s.weights(p, ('spine', 'clavicle', 'upperarm') if p.z > nk.z - .12 and p.y < .11 else ('spine',)).items()}; o['Head'] = 1 - t; return {n: x for n, x in sorted(o.items(), key=lambda q: -q[1])[:4] if x > .01}
    s.grid(f, 84, 34, GAZE, w, closed=True, su=1.5, sv=.75, rim=GAZE, rim_r=.0032, rim_sides='n')
    def reif(a): v = next((q / 400 for q in range(400) if f(a / 2 / pi, q / 400).z < augen(s) + .052 + .012 * (1 - cos(a)) * .5), .2); q = Vector(f(a / 2 / pi, v)); return q + Vector((sin(a), -cos(a), 0)) * .0045
    pr = [reif(i / 64 * 2 * pi) for i in range(64)]; s.cord(pr, .0052, SCHALE, WK, True, 6) # Reif hält das Tuch, vorn hängt eine umgedrehte Schale
    s.stein(pr[0] + Vector((0, -.006, -.004)), .013, WK, SCHALE)
    # Von der Hüfte bis zum Boden eine zweite Glocke über dem Kleid. Sie hängt an denselben Knochen wie der Rock, darum sticht beim Gehen nichts durch
    s.rock(GAZE, .012, .200, .034, offen=.16, spalt=.45, falten=16, tiefe=.034, saat=9, z0=s.taille + .045, rim=GAZE, nu=104, nv=22)

# ---------- Die Amme ----------
AMMENSITZ = [(.150, .150, 1.430), (.185, .165, 1.290), (.165, .175, 1.150)] # Ansatz der Seidenarme links, im Raum der Figur, z oben, -y vorn. Rechts gespiegelt
def amme(s): # groß und weich: runde Haube, Krause, Schultertuch, Schürze über einem Glockenrock
    def weich(p):
        k = smooth(.60, .85, p.z) * (1 - smooth(1.40, 1.47, p.z)) * (1 - smooth(.15, .22, abs(p.x)) if p.z > 1.25 else 1); b = math.exp(-((p.z - 1.10) / .16) ** 2); c = math.exp(-((p.z - 1.29) / .09) ** 2); m = .035
        if k > 0: p.x *= 1 + k * (.42 * b + .22 * c); p.y = m + (p.y - m) * (1 + k * ((.75 if p.y < m else .35) * b + (.18 if p.y < m else .25) * c))
        if abs(p.x) > .16 and p.z > 1.2: q = 1 + .42 * (1 - smooth(.42, .58, abs(p.x))) * smooth(.14, .22, abs(p.x)); p.y = .085 + (p.y - .085) * q; p.z = 1.400 + (p.z - 1.400) * q
        if p.z > 1.53 and p.z < 1.62 and abs(p.x) < .09: p.x *= 1 + .14 * smooth(1.54, 1.565, p.z) * (1 - smooth(1.59, 1.62, p.z))
        return p
    umformen(s, weich); ohren_anlegen(s); nk = s.B['neck_01']; s.stiefel(.14, LEDER, None); t, r = weste(s, LEINEN, .012, .97, .008, 10); s.rock(LEINEN, .030, .250, .016, falten=19, tiefe=.040, saat=4)
    ux, ex, hx = s.B['upperarm_l'].x, s.B['lowerarm_l'].x, s.B['hand_l'].x # Puffärmel bis unter den Ellbogen, enge Bündchen
    for sd, b in ((1, 'l'), (-1, 'r')):
        g, m = arm_f(s, s.lagen[0], b, ux - .030, ex + .085)
        def puff(u, v): p = Vector(g(u, v)); c = m(abs(p.x)); c.x = p.x; d = p - c; k = sin(clamp(v * .96 + .02) * pi) ** .55; return p + d.normalized() * (.004 + .046 * k + .005 * k * sin(u * 2 * pi * 11 + v * 3))
        s.grid(puff, 40, 14, SEIDE, lambda p: s.weights(p, ('upperarm', 'lowerarm', 'clavicle')), closed=True, su=.5, sv=.35, rim=SEIDE2, rim_r=.0055)
        g2, _ = arm_f(s, s.seite[b], b, hx - .060, hx - .008, .021); s.grid(g2, 24, 3, SEIDE2, lambda p, b=b: {'lowerarm_' + b: 1}, closed=True, su=.25, sv=.045, rim=GOLD, rim_r=.0022, rim_sides='nv')
    f = rockbahn(s, 0, .62, s.taille + .005, .13, SEIDE, .010, spitz=.0, nu=14, nv=24) # Schürze mit gestickten Wiegen
    for v in (.80, .84): s.cord([Vector(f(u, v)) + Vector((0, -.004, 0)) for u in [i / 24 for i in range(25)]], .0024, FADEN, s.skirt_w, seg=4)
    s.guertel(off=.030, breite=.075, mat=SEIDE2, schliesse=False)
    ob = s.radius(r, s.taille + .015, pi)[0]; ob = ob + Vector((0, .040, 0)) # große Schleife im Rücken
    for sd in (1, -1):
        s.grid(lambda u, v: ob + Vector((sd * (.012 + .150 * sin(v * pi * .5) - .02 * (1 - cos(u * 2 * pi)) * v), .030 * sin(v * pi) + .034 * sin(u * 2 * pi) * sin(v * pi * .9 + .1), .020 * sin(v * pi) + cos(u * 2 * pi) * (.016 + .052 * sin(v * pi * .5)))), 14, 8, SEIDE2, lambda p: {'spine_01': .5, 'pelvis': .5}, closed=True, su=.25, sv=.18)
        bahn(s, lambda u, v: (lambda a, z: Vector((sin(a) * (max(h(a, z) for h in s.huelle) + .016) if z < s.taille else ob.x + sd * .03, 0, z)) + Vector((0, -cos(a) * (max(max(h(a, z) for h in s.huelle), .16) + .016) * 1.03, 0)))(pi - sd * (.06 + .10 * v + (u - .5) * .20), lerp(s.taille - .015, .50, v)), .08, .5, SEIDE2, s.skirt_w)
    s.stein(ob + Vector((0, .012, 0)), .030, lambda p: {'spine_01': .5, 'pelvis': .5}, SEIDE2)
    # weiches Schultertuch in drei Wülsten, vorn mit einer runden Nadel; dahinter die sechs Ansätze der Seidenarme
    lagen = [BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(not s.dom[i].startswith(('Head', 'neck')) for i in f)]), s.lagen[0]]
    for k in reversed(range(3)):
        def tuch(u, v):
            a = u * 2 * pi; r = .070 + (.030 * k + v * .072) * (1 + .10 * abs(sin(a))); px, py = sin(a) * r * 1.10, nk.y - .015 - cos(a) * r * .98; H = [b.ray_cast(Vector((px, py, nk.z + .15)), Vector((0, 0, -1)))[0] for b in lagen]; z = max([h.z for h in H if h is not None] + [nk.z - .012 - max(0, r - .075) * .85]); return Vector((px, py, z + .016 + .030 * sin(v * pi) ** .7 + .004 * sin(a * 16 + k * 2) * v + .006 * (2 - k)))
        s.grid(tuch, 48, 6, WOLLE, lambda p: s.weights(p, ('spine', 'clavicle', 'upperarm')), closed=True, su=1., sv=.12)
    stehkragen(s, SEIDE2, .055, .008, .010, 0., None, .8); s.stein(Vector((0, nk.y - .182, nk.z - .045)), .019, WS, SCHALE)
    for x, y, z in AMMENSITZ:
        for sd in (1, -1):
            c = Vector((sd * x, y, z)); d = Vector((sd * .72, .60, .12)).normalized(); h = s.all.find_nearest(c)[0]; c = h + (c - h).normalized() * .020; e1 = d.orthogonal().normalized(); e2 = d.cross(e1)
            for j in range(3): s.cord([c + d * (.012 * j) + (e1 * cos(q) + e2 * sin(q)) * (.056 - .010 * j) for q in [i / 16 * 2 * pi for i in range(16)]], .0110, SEIDE2 if j % 2 else FADEN, WS, True, 6)
    s.haut_beschneiden(sichtbar(.02)); sanfte_brauen(s, .45); straff(s); haube(s); juwel(s)
def haube(s):
    """Runde weiße Haube mit breiter Krause um das Gesicht, die Ohren treten durch zwei Schlitze"""
    ko, ha = kopfbaum(s); hz = s.B['Head'].z; z0 = augen(s); c = Vector((0, .048, z0 + .012)); w = WK
    def rad(d): H = [b.ray_cast(c + d * .4, -d)[0] for b in (ko, ha)]; return max([(h - c).length for h in H if h is not None and abs(h.x) < .092] + [.075])
    kante = lambda a: Vector((sin(a), -.36, cos(a) * 1.12)).normalized() # Öffnung um das Gesicht
    def f(u, v):
        a = u * 2 * pi; d0 = kante(a); d = d0.lerp(Vector((0, 1, .12)), v); d.normalize(); r = max(rad(d), .098) + .008 + .040 * sin(v * pi) ** .8 * (.55 + .45 * max(0, cos(a) + .2)) + .004 * sin(a * 18) * sin(v * pi); return c + d * r
    s.grid(f, 40, 12, SEIDE, w, closed=True, su=.6, sv=.3)
    def kr(u, v): a = u * 2 * pi; p = Vector(f(u, .0)); d = Vector((sin(a), -.30, cos(a))).normalized(); return p + d * (.074 * v) * (1 - .42 * smooth(.2, -1, cos(a))) + Vector((0, -1, 0)) * (.018 * sin(a * 20) * v + .010 * v)
    s.grid(kr, 100, 4, SEIDE2, w, closed=True, thick=.002, su=1.2, sv=.07, rim=SEIDE, rim_r=.0024, rim_sides='n'); s.cord([Vector(f(i / 40, .015)) + (Vector(f(i / 40, .015)) - c).normalized() * .006 for i in range(40)], .0062, SEIDE2, w, True, 6)
    for sd in (1, -1): p = Vector(f(.5 + sd * .06, .02)); [bahn(s, lambda u, v: p + Vector((sd * (.004 + .020 * v + (u - .5) * .026), -.012 - .055 * smooth(0, .5, v), -.012 - L * v)), .026, L, SEIDE2, lambda q: (lambda t: {'Head': 1 - t, 'spine_03': t})(smooth(hz + .02, hz - .10, q.z)), 8, None) for L in (.17,)]

# ---------- Morniel, die Achte, der Versunkene ----------
def morniel(s): # nichts glänzt an ihr: Wollmantel mit abgelegter Kapuze, einfaches Kleid, Strickgürtel, leere Hände
    nk = s.B['neck_01']; s.stiefel(.20, LEDER, None); t, r = weste(s, LEINEN, .010, .965, .006, 9); stehkragen(s, LEINEN, .040, .006, .002, 0., None, .85); s.rock(LEINEN, .070, .085, .014, falten=13, tiefe=.020, saat=6, nu=96, nv=20, rim=None); 
    s.oberteil(WOLLE, .022, .80, flare=.42, it=10, rim=None, collar=nk.z - .040); s.rock(WOLLE, .110, .125, .030, offen=.42, spalt=.30, falten=9, tiefe=.024, saat=12, rim=None, nu=100, nv=20)
    def kante(sd): # breite Vorderkante des Mantels, schließt Oberteil und Schoß zusammen
        lage = s.lagen[-1]; z0 = s.taille + .03
        def f(u, v): z = lerp(nk.z - .060, z0 - .06, v); a = sd * (lerp(.34, .50, v) + (u - .5) * .20); h, _ = s.radius(lage, z, a); d = Vector((sin(a), -cos(a), 0)); h = h if h is not None else Vector((0, 0, z)) + d * .13; return Vector((h.x, h.y, z)) + d * (.008 + .010 * smooth(.7, 1, v))
        s.grid(f, 4, 14, WOLLE, lambda p: s.weights(p, ('spine', 'clavicle', 'pelvis')), thick=.005, su=.06, sv=.4)
    kante(1); kante(-1); s.seilguertel(.045); kapuze(s); s.haut_beschneiden(sichtbar(.02)); sanfte_brauen(s, .45); straff(s); brustzopf(s, (1,), .20, .023, .075)
def kapuze(s):
    """Abgelegte Kapuze: ein weicher Wulst um den Hals, hinten eine hängende Tasche"""
    nk = s.B['neck_01']; leib = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(not s.dom[i].startswith(('Head', 'neck')) for i in f)]); wg = lambda p: s.weights(p, ('spine', 'clavicle')) if p.z < nk.z else {'spine_03': .8, 'neck_01': .2}
    def f(u, v):
        a = lerp(.30, 2 * pi - .30, u); h = .5 - .5 * cos(a); q = v * 2 * pi; R = .098 + .020 * h; dick = .024 + .020 * h ** 2; lang = 1 + 2.3 * h ** 4 * max(0, -sin(q - .5)); c = Vector((sin(a) * R * 1.08, nk.y - .012 - cos(a) * R, nk.z - .034 + .040 * h)); d = Vector((sin(a), -cos(a), 0)); p = c + d * cos(q) * dick * (1 + .5 * h ** 3) + Vector((0, 0, sin(q) * dick * lang)); H = leib.ray_cast(Vector((p.x, p.y, nk.z + .2)), Vector((0, 0, -1)))[0]
        if H is not None and h < .8: p.z = max(p.z, H.z + .024)
        if h >= .8:
            l, n, _, dd = s.torso.find_nearest(p)
            if l is not None and (p - l).dot(n) < .030: p = p + n * (.030 - (p - l).dot(n))
        return p + d * .004 * sin(a * 9 + q)
    s.grid(f, 40, 14, WOLLE, wg, su=.7, sv=.2)
def achte(s): # ein Kind: gerader Kittel über langem Hemd, dicke Strümpfe, Schultertuch. Größe setzt das Spiel (.74)
    hz, nz = s.B['Head'].z, s.B['neck_01'].z
    def kind(p): # gerader, flacher Rumpf, größerer Kopf
        if p.z > nz - .02 and abs(p.x) < .25:
            k = smooth(nz + .01, hz + .02, p.z); c = Vector((0, .060, nz + .030)); return c + Vector(((p.x - c.x) * (1 + .21 * k), (p.y - c.y) * (1 + .21 * k), (p.z - c.z) * (1 + .21 * k)))
        t = smooth(.98, 1.10, p.z) * (1 - smooth(nz - .05, nz, p.z)) * (1 - smooth(.10, .15, abs(p.x)))
        if t and p.y < .0: p.y = lerp(p.y, max(p.y, -.052 - .010 * (1 - abs(p.x) / .15)), t)
        q = math.exp(-((p.z - 1.10) / .09) ** 2); p.x *= 1 + .14 * q; q = math.exp(-((p.z - .93) / .12) ** 2); p.x *= 1 - .17 * q; p.y = .035 + (p.y - .035) * (1 - .12 * q); return p
    umformen(s, kind, True); nk = s.B['neck_01']; s.hose(WOLLE); s.stiefel(.12, LEDER, None); t, r = weste(s, LEINEN, .012, .96, .004, 12); stehkragen(s, LEINEN, .030, .008, .002, 0., None, .9); s.rock(LEINEN, .30, .060, .014, falten=9, tiefe=.016, saat=3, rim=None, nu=80, nv=16)
    # Kittel aus einem Stück, fällt ab der Achsel gerade
    s.oberteil(WOLLE, .026, .10, it=16, rim=None, collar=nk.z - .045, low=s.taille + .02); z0 = nk.z - .150; lage = s.lagen[-1]
    def k(u, v): a = u * 2 * pi; z = lerp(z0, .42, v); h, _ = s.radius(lage, max(z, s.taille + .05), a); r0 = h.xy.length if h is not None else .13; e = 1 / math.sqrt((sin(a) / (.186 + .010 * v)) ** 2 + (cos(a) / .150) ** 2); r_ = max(r0 + .006, e * smooth(0, .10, v)) + .055 * v + .010 * sin(a * 9 + .6) * smooth(.15, 1, v); r_ = max([r_] + [h(a, z) + .004 for h in s.huelle if z < s.taille]); return Vector((sin(a) * r_, -cos(a) * r_, z))
    def wk(p): q = smooth(s.taille + .08, s.taille - .02, p.z); A, B = s.weights(p, ('spine', 'clavicle')), s.skirt_w(p); o = {n: x * (1 - q) for n, x in A.items()}; [o.__setitem__(n, o.get(n, 0) + x * q) for n, x in B.items()]; return {n: x for n, x in sorted(o.items(), key=lambda q: -q[1])[:4] if x > .01}
    s.grid(k, 64, 22, WOLLE, wk, closed=True, su=1.1, sv=.9); s.cord([Vector(k(i / 64, .985)) for i in range(64)], .0042, FADEN, wk, True, 5)
    for x in (-.055, .055): s.grid(lambda u, v: Vector(k((math.atan2(x + (u - .5) * .066, .15) / (2 * pi)) % 1, .40 + .088 * v)) + Vector((0, -.006 - .004 * sin(v * pi), 0)), 4, 4, WOLLE, wk, thick=.003, su=.07, sv=.07, rim=FADEN, rim_r=.0016) # Taschen
    leib = [BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(not s.dom[i].startswith(('Head', 'neck')) for i in f)]), lage]
    def tuch(u, v): a = u * 2 * pi; r = .070 + .088 * v * (1 + .10 * abs(sin(a))); px, py = sin(a) * r * 1.10, nk.y - .015 - cos(a) * r * .98; H = [b.ray_cast(Vector((px, py, nk.z + .15)), Vector((0, 0, -1)))[0] for b in leib]; z = max([h.z for h in H if h is not None] + [nk.z - .012 - max(0, r - .075) * .85]); return Vector((px, py, z + .019 + .010 * sin(v * pi) + .003 * sin(a * 12) * v))
    s.grid(tuch, 48, 8, LEINEN, lambda p: s.weights(p, ('spine', 'clavicle', 'upperarm')), closed=True, su=1., sv=.12); s.cord([Vector(tuch(i / 60, .97)) + Vector((0, 0, .003)) for i in range(60)], .0036, FADEN, lambda p: s.weights(p, ('spine', 'clavicle', 'upperarm')), True, 5)
    s.haut_beschneiden(sichtbar(.02)); sanfte_brauen(s, .40); s.langes_haar(.02, .034)
r_max = lambda r: max(r(0), r(.5), r(1)) if callable(r) else r
def versunkener(s): # Krieger der Flammenhäuser, lange unter Wasser: zerfetzter Umhang, stumpfer Stahl, Fäden aus jeder Fuge
    cord = s.cord; s.cord = lambda pts, r, mat, weight, closed=False, seg=5, flat=1.: cord(pts, r, mat, weight, closed, 3 if r_max(r) < .006 else seg, flat) # Zierränder dreikantig, aus der Spielkamera gleich
    schoss, plate = s.schoss, s.plate # Hüftblätter unter dem Umhang stächen beim Ducken hindurch: dort weglassen
    def vorn(*a, **k): s.plate = lambda f, *b, **c: None if math.atan2(abs(f(.5, .5).x), -f(.5, .5).y) > 1.95 else plate(f, *b, **c); schoss(*a, **k); s.plate = plate
    s.schoss = vorn
    ruestung(s, .38, 3, SILBER); s.umhang(STOFF, 1.02, auf=.052); s.helm(feder=False); s.haar_schnitt(lambda p: p.y > .0 and p.z < s.B['Head'].z + .13); maehne(s); faeden(s)
def faeden(s):
    haengt = Vector((0, .05, -.85)); rnd = random.Random(77); nk = s.B['neck_01']
    def wickel(c, ax, tr, n, breit, off, w, r=.0032, grob=.06): # lose Windungen in der Fuge
        e1 = ax.orthogonal().normalized(); e2 = ax.cross(e1); P = []
        for i in range(n * 11): a = i / 11 * 2 * pi; d = e1 * cos(a) + e2 * sin(a); q = c + ax * (breit * (sin(i * .54) * .5 + .3 * sin(i * .11))); h = tr.ray_cast(q + d * .3, -d)[0]; P.append((h if h is not None and (h - q).length < .24 else q + d * grob) + d * (off + .004 * sin(i * 1.7)))
        s.cord(P, r, FADEN, w, seg=3)
    def straehnen(c, d, n, L, w, streu=.55, r=.0030, zug=Vector((0, .25, .55))): # treten aus der Fuge und werden nach oben hinten gezogen
        for _ in range(n):
            q = (d.normalized() + Vector([rnd.uniform(-1, 1) * streu for _ in range(3)])).normalized(); l = L * rnd.uniform(.55, 1.15); a = rnd.uniform(0, 6); o = c + q * .015 + Vector([rnd.uniform(-1, 1) * .018 for _ in range(3)])
            s.cord([o + q * (l * t) + zug * (l * t * t) + Vector((sin(a + t * 6), cos(a * 1.7 + t * 5), 0)) * .012 * t for t in [i / 6 for i in range(7)]], lambda t: r * (1.1 - .9 * t), FADEN, w, seg=3)
    for sd, b in ((1, 'l'), (-1, 'r')):
        ob, ell, hnd, kn = s.B['upperarm_' + b], s.B['lowerarm_' + b], s.B['hand_' + b], s.B['calf_' + b]; alles = s.all
        wo = lambda p, b=b: {'upperarm_' + b: 1}; wu = lambda p, b=b: {'lowerarm_' + b: .5, 'upperarm_' + b: .5}; wh = lambda p, b=b: {'lowerarm_' + b: .6, 'hand_' + b: .4}; wk = lambda p, b=b: {'calf_' + b: .5, 'thigh_' + b: .5}
        wickel(ell + Vector((-sd * .005, 0, 0)), Vector((1, 0, 0)), s.seite[b], 4, .045, .016, wu)
        wickel(ob + Vector((sd * .165, 0, 0)), Vector((1, 0, 0)), s.seite[b], 3, .025, .017, wo); straehnen(ob + Vector((-sd * .015, .050, .115)), Vector((sd * .25, .5, 1)), 5, .34, lambda p, b=b: {'clavicle_' + b: .6, 'spine_03': .4}, streu=.22, r=.0042, zug=Vector((sd * .1, .25, .35)))
        wickel(hnd + Vector((-sd * .010, 0, 0)), Vector((1, 0, 0)), s.seite[b], 4, .030, .012, wh); straehnen(hnd + Vector((0, .01, -.02)), Vector((0, .2, -1)), 3, .12, wh, streu=.35, zug=haengt)
    wickel(nk + Vector((0, -.012, .035)), Vector((0, 0, 1)), s.all, 5, .030, .014, lambda p: {'neck_01': .6, 'spine_03': .4}, grob=.075) # was auf dem Umhang läge, bliebe beim Laufen steif stehen: dort keine losen Enden
    wickel(Vector((0, .01, s.taille + .035)), Vector((0, 0, 1)), s.torso, 4, .030, .036, lambda p: {'spine_01': .6, 'pelvis': .4}, grob=.15)
    ko, _ = kopfbaum(s); ze = augen(s) # Gespinst über den Augen
    for k in range(9):
        a0, a1, z0, z1 = -1.05, 1.05, ze + rnd.uniform(-.045, .040), ze + rnd.uniform(-.050, .040); P = []
        for i in range(15): t = i / 14; a = lerp(a0, a1, t); d = Vector((sin(a), -cos(a), 0)); z = lerp(z0, z1, t) - .010 * sin(t * pi); H = [ko.ray_cast(Vector((0, .02, z + dz)) + d * .3, -d)[0] for dz in (-.012, 0, .012)]; R = [(h - Vector((0, .02, h.z))).length for h in H if h is not None]; P.append(Vector((0, .02, z)) + d * ((max(R) if R else .085) + .006))
        s.cord(P, .0021, FADEN, WK, seg=4)

# ---------- Nandemar: der Türklopfer, der Weißhaarige, die Naglerin und die Leute, die Holz tragen ----------
def naht_richten(s): # Musterkoordinaten der Oberteile springen im Rücken und am Arm um (atan2), das gab Flecken im Gewebe: je Fläche stetig machen
    t = s.teil; ux = s.B['upperarm_l'].x + .02
    for k, f in enumerate(t.f):
        if not t.haut[k]: continue
        P = [Vector(t.v[i]) for i in f]; c = sum(P, Vector()) / len(P); arm = abs(c.x) > ux; g = .06 if arm else .16; w = (lambda p: math.atan2(p.z - 1.43, p.y - .05)) if arm else (lambda p: math.atan2(p.x, -p.y)); m = w(c)
        t.uv[k] = [((m + (w(p) - m + pi) % (2 * pi) - pi) * g, abs(p.x) if arm else p.z, q[2]) for p, q in zip(P, t.uv[k])]
def bund(s, mat, off, oben, hoch=.050, offen=0., gurt=True, nu=72):
    """Der Stoff bauscht sich über dem Gürtel und schließt den Spalt dahinter. off: Abstand des Gürtels, oben: seine Oberkante über der Taille"""
    b = aussen(s); W = [lerp(offen, 2 * pi - offen, i / nu) for i in range(nu + (1 if offen else 0))]; n = len(W); A = [auflage(s, a, s.taille + oben + hoch, .003, b).xy.length for a in W]; I = [x - .007 for x in A]; A = [max(A[i - 1], A[i], A[(i + 1) % n]) for i in range(n)]
    G = [(lambda h: h.xy.length if h is not None else .14)(s.radius(s.torso, s.taille + oben, a)[0]) + off for a in W]
    for _ in range(3): A, G = [[(L[i - 1] + 2 * L[i] + L[(i + 1) % n]) / 4 if not offen or 0 < i < n - 1 else L[i] for i in range(n)] for L in (A, G)]
    def f(u, v): i = round(u * nu) % (nu + (1 if offen else 0)); a = W[i]; m = min(a, 2 * pi - a); z = s.taille + oben + hoch * (1 - v) - .004 * sin(v * pi) - (.022 * math.exp(-m * m * 6) if gurt else 0) * v; q = lerp(lerp(I[i], A[i], min(1, v * 6)), G[i], smooth(0, .8, v)) + (.007 + .003 * sin(a * 13)) * sin(v * pi) - .010 * smooth(.8, 1, v); return Vector((sin(a) * q, -cos(a) * q, z))
    zo, zu = s.taille + oben + hoch, s.taille + oben
    def w(p): k = smooth(zu, zo, p.z); o = {n: x * k for n, x in s.weights(p, ('spine', 'pelvis')).items()}; [o.__setitem__(n, o.get(n, 0) + x * (1 - k)) for n, x in HUEFT(p).items()]; return {n: x for n, x in sorted(o.items(), key=lambda q: -q[1])[:4] if x > .001}
    s.grid(f, nu, 6, mat, w, closed=not offen, thick=.003, su=.9, sv=hoch)
def schmale_schenkel(s, z0=.68, z1=.78, k=.70): # gleich nach s.hose: unter dem Mantel dünner, sonst sticht der Schenkel beim Gehen durch den Stoff
    h, n = s.B['thigh_l'], s.B['calf_l']
    for i, p in enumerate(s.teil.v):
        q = smooth(z0, z1, p[2]) * smooth(h.z + .10, h.z - .02, p[2])
        if q > 0: t = clamp((h.z - p[2]) / (h.z - n.z)); c = Vector(((1 if p[0] > 0 else -1) * lerp(h.x, n.x, t), lerp(h.y, n.y, t), p[2])); s.teil.v[i] = c.lerp(Vector(p), 1 - (1 - k) * q)
def mantelkante(s, mat=WOLLE, a0=.34, a1=.50, breit=.20): # wie bei Morniel: schließt Oberteil und offenen Schoß zusammen
    nk = s.B['neck_01']; lage = s.lagen[-1]; z0 = s.taille + .03
    for sd in (1, -1):
        def f(u, v): z = lerp(nk.z - .060, z0 - .06, v); a = sd * (lerp(a0, a1, v) + (u - .5) * breit); h, _ = s.radius(lage, z, a); d = Vector((sin(a), -cos(a), 0)); h = h if h is not None else Vector((0, 0, z)) + d * .13; return Vector((h.x, h.y, z)) + d * (.008 + .010 * smooth(.7, 1, v))
        s.grid(f, 4, 12, mat, lambda p: s.weights(p, ('spine', 'clavicle', 'pelvis')), thick=.005, su=.06, sv=.4)
def schultertuch(s, mat, weit=.105, hang=.05, dick=.018, zipfel=.0, saat=0., nu=56, nv=10, innen=.066, hoch=.014, wulst=.006):
    """Tuch oder Kragen über den Schultern: liegt auf allem auf, was schon angezogen ist, und hängt am Rand herab"""
    nk = s.B['neck_01']; leib = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(not s.dom[i].startswith(('Head', 'neck')) for i in f)]); lagen = [leib] + s.lagen; g = lambda p: s.weights(p, ('spine', 'clavicle', 'upperarm')); R = []
    def heraus(p, d0):
        for b in lagen:
            l, n, _, d = b.find_nearest(p)
            if l is not None and (p - l).dot(n) < d0 and d < .09: p = p + n * (d0 - (p - l).dot(n))
        return p
    for j in range(nv + 1):
        v = j / nv; Q = []
        for i in range(nu):
            a = i / nu * 2 * pi; r = innen + weit * min(1, v / .72); px, py = sin(a) * r * lerp(.92, 1.26, min(1, v * 1.8)), nk.y - .012 - cos(a) * r * (.84 if cos(a) > 0 else .92); H = [b.ray_cast(Vector((px, py, nk.z + .15)), Vector((0, 0, -1)))[0] for b in lagen]; H = [h.z for h in H if h is not None and h.z < nk.z + .02]
            z = max(H + [nk.z - .010 - max(0, r - .075) * .95]); q = max(0, (v - .72) / .28); p = Vector((px, py, z + dick + wulst * sin(v * pi) - q * (hang + zipfel * max(0, cos(a)) ** 6))); Q.append(heraus(p, dick) if v > .15 else p)
        R.append(Q)
    for w_ in (.9, .9, .9, .8, .7, .6, .5, .5): R = [[(R[j][i] * 2 + R[j][i - 1] + R[j][(i + 1) % nu] + R[max(j - 1, 0)][i] + R[min(j + 1, nv)][i]) / 6 for i in range(nu)] for j in range(nv + 1)]; R = [[heraus(p, dick * w_) if j > 1 else p for p in Q] for j, Q in enumerate(R)]
    z = sum(p.z for p in R[0]) / nu; R[0] = [Vector((p.x, p.y, lerp(p.z, z, .6) + hoch)) for p in R[0]]
    F = lambda u, v: R[round(v * nv)][round(u * nu) % nu] + (lambda a, q: Vector((sin(a), -cos(a), 0)) * (.006 * sin(a * 11 + saat) * v + .004 * q))(u * 2 * pi, max(0, (v - .72) / .28))
    s.grid(F, nu, nv, mat, g, closed=True, thick=.004, su=1.1, sv=.17); return F
def kapuze_auf(s, mat=WOLLE, tief=.046):
    """Aufgesetzte Kapuze mit Mittelnaht: der Rand steht vor der Stirn, das Gesicht liegt im Schatten"""
    nk, hz = s.B['neck_01'], s.B['Head'].z; ze = augen(s); cy = .045; top = max([v.co.z for v in s.hair.data.vertices] + [p.z for i, p in enumerate(s.bv) if s.dom[i] == 'Head']) + .018; unten = nk.z + .000; vorn = cy - min(p.y for i, p in enumerate(s.bv) if s.dom[i] == 'Head' and abs(p.x) < .03 and p.z > ze + .02) + tief
    auf = lambda z: .57 * math.sqrt(max(0, 1 - ((z - ze + .030) / (.092 if z > ze - .030 else .118)) ** 2))
    def f(u, v):
        z = top - .125 * (1 - cos(v / .36 * pi / 2)) if v < .36 else lerp(top - .125, unten, (v - .36) / .64); k = clamp((top - z) / .125); s_ = math.sqrt(1 - (1 - k) ** 2) if k < 1 else 1.; o = auf(z); a = lerp(o, 2 * pi - o, u); n = smooth(ze - .075, nk.z + .02, z)
        rx, rv, rh = lerp(.108, .086, n), lerp(vorn, .078, n), lerp(.146, .088, n); c, q = cos(a), sin(a); e = 1 / ((abs(q) / rx) ** 2.3 + (abs(c) / (rv if c > 0 else rh)) ** 2.3) ** (1 / 2.3); r = e * max(s_, .006)
        r += .004 * sin(a * 7 + z * 40) * smooth(.3, .9, v); zz = z - .018 * smooth(.6, 1, -c) * (1 - n) * (1 - k); return Vector((q * r, cy - c * r + .022 * (1 - k) ** 2 * (1 if c < 0 else .3), zz))
    w = lambda p: (lambda t: {'Head': 1 - t, 'neck_01': t * .5, 'spine_03': t * .5})(smooth(hz + .02, nk.z + .015, p.z)); s.grid(f, 44, 24, mat, w, thick=.009, su=.8, sv=.45)
def aermelrolle(s, x0, x1, mat, dick=.012): # hochgekrempelter Ärmel: zwei Wülste rund um den Arm
    for b in 'lr':
        tr = s.lagen[-1]; g, m = arm_f(s, s.seite[b], b, x0, x1)
        def f(u, v): p = Vector(g(u, v)); c = m(abs(p.x)); c.x = p.x; d = (p - c).normalized(); return p + d * (.013 + dick * abs(sin(v * 2 * pi)) ** .6 * sin(min(1, v * 8, (1 - v) * 8) * pi / 2) + .002 * sin(u * 2 * pi * 5 + v * 4))
        s.grid(f, 20, 8, mat, lambda p: s.weights(p, ('upperarm', 'lowerarm')), closed=True, su=.28, sv=.09)
def aussen(s): # Baum über alles, was schon genäht ist
    if getattr(s, 'aussen_n', 0) != len(s.teil.f): s.aussen_n = len(s.teil.f); s.aussen_b = BVHTree.FromPolygons(s.teil.v, s.teil.f)
    return s.aussen_b
def auflage(s, a, z, off=.004, b=None): # Punkt auf der äußersten Lage, gesehen aus Richtung a
    d = Vector((sin(a), -cos(a), 0)); R = [(b or aussen(s)).ray_cast(Vector((0, 0, z + dz)) + (Matrix.Rotation(da, 3, 'Z') @ d) * .62, -(Matrix.Rotation(da, 3, 'Z') @ d))[0] for dz in (-.012, .012) for da in (-.05, 0, .05)]; r = max([h.xy.length for h in R if h is not None] + [.10]) + off; return Vector((sin(a) * r, -cos(a) * r, z))
HUEFT = lambda p: {'spine_01': .5, 'pelvis': .5}
def riemenband(s, P, r=.0095, mat=LEDER, flach=1.5): # Riemen über Schulter und Brust, auf der äußersten Lage
    b = aussen(s); Q = [a.lerp(c, i / 7) for a, c in zip(P, P[1:]) for i in range(7)] + [P[-1]]; rumpf = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(not s.dom[i].startswith(('Head', 'neck', 'lowerarm', 'hand')) for i in f)]); V = []
    for p in Q: l, n, _, _ = rumpf.find_nearest(p); h = b.ray_cast(l + n * .16, -n)[0]; V.append([l, n, max(0, (h - l).dot(n)) if h is not None else .03])
    V = [[l, n, max(x[2] for x in V[max(0, i - 1):i + 2])] for i, (l, n, _) in enumerate(V)]; V = [[l + n * h, n] for l, n, h in V]
    for _ in range(3): V = [V[0]] + [[(x[0] + y[0] * 2 + z[0]) / 4, (x[1] + y[1] + z[1]).normalized()] for x, y, z in zip(V, V[1:], V[2:])] + [V[-1]]
    V = [(p + n * .008, (V[min(i + 1, len(V) - 1)][0] - V[max(i - 1, 0)][0]).normalized().cross(n).normalized(), n) for i, (p, n) in enumerate(V)]
    s.grid(lambda u, v: (lambda t: t[0] + t[1] * (u - .5) * r * 2 * flach + t[2] * .003 * sin(u * pi))(V[round(v * (len(V) - 1))]), 2, len(V) - 1, mat, lambda p: s.weights(p, ('spine', 'clavicle')), thick=.007, su=.04, sv=.8)
def tragegeschirr(s, seil=True):
    """Zwei Riemen und ein Lederpolster im Rücken. Dort hängt das Spiel den Holzbund an (spine_03, 1,30 m hoch)"""
    nk = s.B['neck_01']; zb = 1.30
    for sd in (1, -1): x = sd * .092; riemenband(s, [Vector((x * .95, -.16, s.taille + .05)), Vector((x, -.17, zb - .06)), Vector((x, -.14, nk.z - .10)), Vector((x, -.03, nk.z + .03)), Vector((x, .08, nk.z + .02)), Vector((x, .20, nk.z - .10)), Vector((x * .9, .22, zb - .06)), Vector((x * .8, .20, s.taille + .06))])
    b = aussen(s); yo = max(h.y for h in (b.ray_cast(Vector((x, .6, zb + z)), Vector((0, -1, 0)))[0] for x in (-.09, 0, .09) for z in (-.08, 0, .07)) if h is not None)
    def f(u, v): x = (u - .5) * .25; z = lerp(zb + .085, zb - .095, v); H = [h.y for h in (b.ray_cast(Vector((x + dx, .6, z + dz)), Vector((0, -1, 0)))[0] for dx in (-.03, 0, .03) for dz in (-.03, 0, .03)) if h is not None]; return Vector((x, lerp(max(H + [.08]), yo, .6) + .014 + .014 * (sin(u * pi) * sin(v * pi)) ** .5, z))
    s.grid(f, 8, 7, LEDER, WS, thick=.010, su=.25, sv=.18)
    for z in (zb + .045, zb - .055): s.cord([Vector(f(u, (zb + .085 - z) / .18)) + Vector((0, .010, 0)) for u in [i / 10 for i in range(11)]], .0065, SEIL, WS, seg=5)
def flicken(s, a, z, br, ho, mat=LEINEN, w=None): # aufgenähter Flicken mit groben Stichen
    b = aussen(s); f = lambda u, v: auflage(s, a + (u - .5) * br / .2 + .02 * sin(v * 5), z + (.5 - v) * ho + .006 * sin(u * 6), .005, b); w = w or s.skirt_w; s.grid(f, 5, 5, mat, w, thick=.003, su=br, sv=ho)
    for k in range(10): t = (k + .5) / 10 * 4; i = int(t); q = t - i; u, v = ((q, 0), (1, q), (1 - q, 1), (0, 1 - q))[i]; p, c = Vector(f(u, v)), Vector(f(.5, .5)); d = (p - c).normalized(); s.cord([p - d * .006, p + d * .007], .0016, FADEN, w, seg=3)
def tuerklopfer(s): # von weitem irgendein Heimkehrer: Reisemantel, Kapuze, Umhängetasche. Aus der Nähe weißes Haar, dunkle Haut und eine Klinge im rechten Ärmel
    ohren_anlegen(s); nk = s.B['neck_01']; s.hose(LEDER); schmale_schenkel(s); s.stiefel(.30, LEDER, None); weste(s, LEINEN, .009, .97, .006, 7); s.rock(LEINEN, .62, .014, .008, falten=9, tiefe=.006, saat=3, rim=None, nu=64, nv=10)
    s.oberteil(WOLLE, .022, .88, flare=.55, it=9, rim=None, collar=nk.z - .035); s.rock(WOLLE, .30, .105, .026, offen=.28, spalt=.32, falten=9, tiefe=.024, saat=14, rim=None, nu=84, nv=18); mantelkante(s); s.guertel(off=.035, breite=.036, schliesse=False)
    b0 = aussen(s); [riemenband(s, P) for P in ([Vector((.045, -.17, nk.z - .13)), Vector((-.06, -.17, 1.18)), Vector((-.15, -.09, s.taille + .03))], [Vector((.045, .19, nk.z - .13)), Vector((-.06, .19, 1.18)), Vector((-.15, .09, s.taille + .03))])]; bund(s, WOLLE, .035, .020)
    straff(s); hz = s.B['Head'].z; ko, _ = kopfbaum(s); S = [] # Strähnen, die links und rechts aus der Kapuze gerutscht sind
    for sd, k in ((1, 0), (1, 1), (-1, 0)): L = .165 - .045 * k - (.03 if sd < 0 else 0); S.append(([Vector((sd * (lerp(.070, .050, smooth(0, .8, t)) - .010 * k + .004 * sin(t * 6 + k)), lerp(-.040 - .010 * k, -.094 - .008 * k, smooth(0, .55, t)), hz + .080 - (L + .03) * t)) for t in [i / 9 for i in range(10)]], lambda t: .0075 * (1.05 - .8 * t), .5))
    haar_dazu(s, S, zopfgewicht(s)); kapuze_auf(s); F = schultertuch(s, WOLLE, .100, .060, .028, .03, innen=.078, hoch=.020, wulst=.012)
    e, h = s.B['lowerarm_r'], s.B['hand_r']; w = lambda p: {'hand_r': 1}; c = lambda t: Vector((h.x + .050 - t, h.y - .012, h.z - .040)) # Dolch: Griff im Ärmel, Klinge unter der Handfläche
    s.grid(lambda u, v: c(.02 + .345 * v) + Vector((0, (u - .5) * .044 * (1 - v ** 3) + .006 * v, -.0035 * (1 - abs(u - .5) * 2) * (1 - v))), 4, 9, SILBER, w, thick=.004, su=.03, sv=.24); s.cord([c(-.05), c(.02)], .0095, LEDER, w, seg=6); s.cord([c(.02) + Vector((0, y, 0)) for y in (-.024, 0, .024)], .0055, EISEN, w, seg=5)
    b = aussen(s); T = lambda u, v: auflage(s, -1.75 + (u - .5) * .75, s.taille - .03 - .19 * v, .014 + .040 * (sin(u * pi) * sin(clamp(v * 1.1) * pi)) ** .5, b); s.grid(T, 8, 7, LEDER, s.skirt_w, thick=.012, su=.2, sv=.2); s.grid(lambda u, v: T(u, v * .62) + Vector((sin(-1.75), -cos(-1.75), 0)) * .010, 8, 4, LEDER, s.skirt_w, thick=.005, su=.2, sv=.12)
    s.haut_beschneiden(sichtbar(.02)); naht_richten(s)
def weisshaar(s): # alt und abgetragen: ausgefranster Mantel mit Flicken, Wollschal, langes dünnes Haar, kurzer Bart. Die Haltung kommt aus Idle_Muede_Loop
    nk = s.B['neck_01']; hz = s.B['Head'].z; s.hose(LEDER); schmale_schenkel(s); s.stiefel(.20, LEDER, None); weste(s, LEINEN, .009, .98, .010, 7); s.rock(LEINEN, .50, .018, .008, falten=9, tiefe=.007, saat=8, rim=None, zacken=.04, nu=80, nv=12)
    s.oberteil(WOLLE, .021, .84, flare=.50, it=9, rim=None, collar=nk.z - .035); s.rock(WOLLE, .20, .095, .026, offen=.40, spalt=.34, falten=8, tiefe=.024, saat=17, rim=None, zacken=.09, nu=110, nv=18); mantelkante(s); s.seilguertel(.043); bund(s, WOLLE, .040, .006, gurt=False)
    for a, z, br, ho in ((1.15, .62, .12, .13), (-1.9, .46, .11, .10), (2.7, .78, .13, .12)): flicken(s, a, z, br, ho)
    schultertuch(s, LEINEN, .085, .034, .019, .05, 1.3, innen=.074, hoch=.020, wulst=.012); naht_richten(s)
    s.haut_beschneiden(sichtbar(.02)); sanfte_brauen(s, .75); straff(s); ko, _ = kopfbaum(s); S = []; ze = augen(s)
    for k in range(9): x = (k - 4) / 4; L = .37 - .05 * abs(x) - .03 * (k % 3); S.append(([Vector((x * lerp(.062, .078, t) + .005 * sin(t * 7 + k), lerp(.098, .178, smooth(0, .45, t)) + .020 * t - .028 * abs(x) + .007 * (k % 2), hz + .085 - (L + .035) * t)) for t in [i / 11 for i in range(12)]], lambda t: .0165 * (sin(clamp(.30 + t * .70) * pi) ** .5 + .05), .6))
    for sd in (1, -1): # dünne Strähnen vor den Schultern
        for k in range(2): L = .27 - .05 * k; S.append(([Vector((sd * (lerp(.078, .086 - .016 * k, t) + .006 * sin(t * 6 + k)), lerp(.030 - .012 * k, -.105 + .012 * k, smooth(.1, .75, t)), hz + .070 - (L + .02) * t)) for t in [i / 10 for i in range(11)]], lambda t: .0095 * (1.05 - .8 * t), .6))
    _, ha = kopfbaum(s); c = Vector((0, .040, ze + .030)) # Strähnen vom Scheitel über den Kopf, sonst wirkt das Haar wie ein Helm
    for sd in (1, -1):
        for k in range(12):
            a = lerp(.22, 3.0, k / 11); P = []
            for i in range(9): th = lerp(.10, 1.40 + .06 * (k % 2) + .45 * smooth(1.8, 2.5, a), i / 8); d = Vector((sd * sin(a) * sin(th), -cos(a) * sin(th), cos(th))); h = max([x for x in ((q.ray_cast(c + d * .4, -d)[0]) for q in (ko, ha) if q) if x is not None and abs(x.x) < .1], key=lambda x: (x - c).length, default=c + d * .11); P.append(h + d * .001)
            S.append((P, lambda t: .0135 * (sin(clamp(.12 + t * .84) * pi) ** .5 + .05), .40))
    haar_dazu(s, S, zopfgewicht(s)); S = [] # Bart: dicht am Kiefer, kurz und ungleich, beide Enden spitz
    for reihe in range(3):
        for k in range(19):
            a = lerp(-1.15, 1.15, (k + .33 * reihe) / 18.7); d = Vector((sin(a), -cos(a), 0)); z = ze - .104 + .011 * reihe + .042 * abs(a) ** 1.7; h = next((x for x in (ko.ray_cast(Vector((0, .02, z + q)) + d * .3, -d)[0] for q in (0, .008, .016)) if x is not None), None)
            if h is None: continue
            L = (.072 - .036 * min(1, abs(a)) ** 1.3) * (1 - .13 * ((k * 7 + reihe * 2) % 3)); S.append(([h - d * .006 + d * (.012 * sin(min(1, t * 2) * pi / 2) - .009 * t) + Vector((-.030 * sin(a) * t, 0, .010 - L * t)) for t in [i / 5 for i in range(6)]], lambda t: .0100 * (sin(clamp(.16 + .80 * t) * pi) ** .6 + .06), .75))
    haar_dazu(s, S, WK)
def naglerin(s): # Leinenbluse mit aufgekrempelten Ärmeln, Mieder, Lederschürze mit Latz, Hammer und Nageltasche am Gürtel
    nk = s.B['neck_01']; ex = s.B['lowerarm_l'].x; s.stiefel(.16, LEDER, None); s.oberteil(LEINEN, .017, 1, armlen=ex + .020, it=14, rim=None, collar=nk.z - .004); stehkragen(s, LEINEN, .026, .008, .003, 0., None, .8); aermelrolle(s, ex - .035, ex + .035, LEINEN); s.rock(LEINEN, .10, .060, .010, falten=11, tiefe=.018, saat=4, rim=None, nu=72, nv=14)
    s.oberteil(WOLLE, .027, .06, it=14, rim=None, collar=nk.z - .058); r = s.lagen[-1]; s.rock(WOLLE, .17, .110, .022, falten=12, tiefe=.030, saat=9, rim=None, nu=100, nv=20)
    f = rockbahn(s, 0, .74, s.taille + .034, .30, LEDER, .036, nu=18, nv=24, rim=None, dick=0); lz = nk.z - .125 # Schürze
    def latz(u, v): x = (u - .5) * lerp(.17, .23, v); z = lerp(lz, s.taille, v); H = [q.y for q in (t.ray_cast(Vector((x + dx, -.6, z)), Vector((0, 1, 0)))[0] for t in s.lagen for dx in (-.01, 0, .01)) if q is not None]; return Vector((x, min(H + [-.05]) - .010, z))
    Y = {}; roh = latz; latz = lambda u, v: (lambda p: Vector((p.x, min(p.y, *(roh(u, clamp(v + d)).y * .97 for d in (-.12, .12))), p.z)))(roh(u, v)); s.grid(latz, 8, 9, LEDER, lambda p: s.weights(p, ('spine',)), thick=.004, su=.2, sv=.25)
    for sd in (1, -1): x = sd * .080; riemenband(s, [Vector((x, -.14, lz - .01)), Vector((x, -.09, nk.z - .06)), Vector((x, .0, nk.z + .02)), Vector((x, .07, nk.z)), Vector((x * .8, .16, nk.z - .12)), Vector((-x * .5, .16, 1.15)), Vector((-x, .15, s.taille + .03))], .0075)
    s.guertel(off=.042, breite=.038, schliesse=False); bund(s, WOLLE, .042, .021, offen=.86)
    b = aussen(s); T = lambda u, v: auflage(s, -.62 + (u - .5) * .50, s.taille - .045 - .11 * v, .008 + .026 * (sin(u * pi) * sin(clamp(v * 1.1) * pi)) ** .5, b); s.grid(T, 6, 5, LEDER, s.skirt_w, thick=.008, su=.12, sv=.12) # Nageltasche
    for k in range(5): p = Vector(T(.2 + .15 * k, .03)) + Vector((0, .004, 0)); s.cord([p - Vector((0, 0, .02)), p + Vector((.004 * (k - 2), 0, .028 + .006 * (k % 2)))], .0028, EISEN, s.skirt_w, seg=4); s.cord([p + Vector((.004 * (k - 2), 0, .027 + .006 * (k % 2))), p + Vector((.004 * (k - 2), 0, .031 + .006 * (k % 2)))], .0062, EISEN, s.skirt_w, seg=5)
    a = 1.02; o = auflage(s, a, s.taille - .02, .022); d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); u_ = auflage(s, a + .10, s.taille - .26, .018); st = (u_ - o).normalized() # Hammer: Kopf oben in der Lederschlaufe, Stiel hängt
    s.cord([o + st * (.27 * t - .03) for t in [i / 8 for i in range(9)]], lambda t: .0115 + .003 * t, HOLZ, s.skirt_w, seg=7); k0 = o - st * .018; s.cord([k0 - q * .062, k0 - q * .055, k0 - q * .020, k0 + q * .020, k0 + q * .045, k0 + q * .080], lambda t: (.020, .021, .017, .017, .015, .004)[round(t * 5)], EISEN, s.skirt_w, seg=8)
    s.cord([o + st * .030 + (d * cos(x) * .85 + q * sin(x)) * .022 for x in [i / 12 * 2 * pi for i in range(12)]], .0065, LEDER, s.skirt_w, True, 5)
    s.haut_beschneiden(lambda s, i: s.dom[i].startswith('lowerarm') or sichtbar(.03)(s, i)); naht_richten(s); sanfte_brauen(s, .35); straff(s); brustzopf(s, (-1,), .12, .020, .070); kopftuch(s, WOLLE)
def kopftuch(s, mat, knoten=True, hoch=.004):
    """Im Nacken gebundenes Tuch über dem Haar, Stirnansatz und Ohren bleiben frei"""
    ko, ha = kopfbaum(s); hz = s.B['Head'].z; ze = augen(s); c = Vector((0, .045, ze + .030)); top = Vector((0, .25, 1)).normalized()
    def grenz(a): x = abs((a + pi) % (2 * pi) - pi); return ze + lerp(.070, .058, smooth(0, .8, x)) + .006 * math.exp(-((x - 1.45) / .30) ** 2) - .105 * smooth(1.75, 2.7, x)
    def f(u, v):
        a = u * 2 * pi; g = grenz(a); d1 = Vector((sin(a) * .105, -cos(a) * (.125 if cos(a) > 0 else .115), g - c.z)).normalized(); d = top.lerp(d1, v); d.normalize(); H = [b.ray_cast(c + d * .4, -d)[0] for b in (ko, ha) if b]; r = max([(h - c).length for h in H if h is not None and abs(h.x) < .100] + [.085]); return c + d * (r + hoch * sin(v * pi) + .009 + .003 * sin(a * 9 + v * 6) * v)
    s.grid(f, 40, 11, mat, WK, closed=True, thick=.006, su=.6, sv=.2)
    if knoten:
        k = Vector(f(.5, .97)) + Vector((0, .010, 0)); s.stein(k, .018, WK, mat); wk = zopfgewicht(s)
        for sd in (1, -1): s.grid(lambda u, v: k + Vector((sd * (.010 + .040 * v) + (u - .5) * .040 * (.4 + v), .012 + .022 * sin(v * 2), -.015 - .115 * v)), 3, 6, mat, wk, thick=.004, su=.05, sv=.13)
def handbinden(s, mat=LEINEN): # Lappen um Handteller und Gelenk, gegen Splitter
    for b in 'lr':
        sd = 1 if b == 'l' else -1; hx = abs(s.B['hand_' + b].x); g, _ = arm_f(s, s.seite[b], b, hx - .055, hx + .020)
        s.grid(lambda u, v: Vector(g(u, v)) + (lambda d: d * (.005 + .0035 * abs(sin(v * 3 * pi + u * 2 * pi))))((lambda p: Vector((0, p.y - s.B['hand_' + b].y, p.z - s.B['hand_' + b].z)).normalized())(Vector(g(u, v)))), 16, 8, mat, lambda p, b=b: (lambda t: {'lowerarm_' + b: 1 - t, 'hand_' + b: t})(smooth(hx - .015, hx + .010, abs(p.x))), closed=True, su=.2, sv=.08)
def dorffrau(s): # Wollkleid, Schürze, Kopftuch, Schultertuch; darüber das Tragegeschirr
    nk = s.B['neck_01']; s.stiefel(.20, LEDER, None); weste(s, LEINEN, .010, .96, .004, 8); s.rock(LEINEN, .09, .070, .010, falten=11, tiefe=.018, saat=5, rim=None, nu=72, nv=14); s.oberteil(WOLLE, .020, .72, flare=.10, it=9, rim=None, collar=nk.z - .056); s.rock(WOLLE, .19, .105, .022, falten=11, tiefe=.028, saat=12, rim=None, nu=96, nv=18)
    f = rockbahn(s, 0, .56, s.taille + .010, .32, LEINEN, .034, nu=22, nv=22, rim=None, dick=0); s.seilguertel(.038); F = schultertuch(s, SACK, .092, .045, .022, .07, .4, innen=.070, hoch=.014)
    tragegeschirr(s); bund(s, WOLLE, .035, .006, gurt=False); handbinden(s); s.haut_beschneiden(sichtbar(.02)); naht_richten(s); sanfte_brauen(s, .40); straff(s); brustzopf(s, (1, -1), .05, .015, .070); kopftuch(s, LEINEN)
def dorfmann(s): # kurzer Wollkittel über Hemd und Hose, Lederweste, Filzkappe; darüber das Tragegeschirr
    nk = s.B['neck_01']; s.hose(LEDER); schmale_schenkel(s); s.stiefel(.26, LEDER, None); weste(s, LEINEN, .009, .97, .012, 7); stehkragen(s, LEINEN, .034, .010, .003, 0., None, .8); s.oberteil(WOLLE, .020, .66, flare=.12, it=9, rim=None, collar=nk.z - .018); s.rock(WOLLE, .60, .060, .020, offen=.06, spalt=.22, falten=9, tiefe=.020, saat=6, rim=None, nu=80, nv=13)
    s.oberteil(LEDER, .030, .03, it=12, rim=None, collar=nk.z - .050); s.rock(LEDER, .82, .030, .032, offen=.30, spalt=.25, falten=5, tiefe=.008, saat=2, rim=None, nu=64, nv=6); s.seilguertel(.046); tragegeschirr(s); bund(s, LEDER, .043, .006, gurt=False); handbinden(s); s.haut_beschneiden(sichtbar(.02)); naht_richten(s); sanfte_brauen(s, .40); s.langes_haar(.02, .036); kappe(s)
def kappe(s): # weiche Filzkappe mit umgeschlagenem Rand
    ze = augen(s); kopftuch(s, WOLLE, False, .020); R = kopfreif(s, ze + .072, .012); x_ = lambda u: abs((u * 2 * pi + pi) % (2 * pi) - pi)
    s.grid(lambda u, v: Vector(R(u * 2 * pi, .026 * v - .030 * smooth(1.8, 2.8, x_(u)), .003 + .007 * sin(v * pi) ** .7)), 40, 5, WOLLE, WK, closed=True, thick=.003, su=.6, sv=.05)

# ---------- Waffen und Gerät: Griff im Ursprung, Schaft entlang z, Schauseite -y ----------
def nachtsichel(s): # lange, stark gebogene Klinge mit gezahntem Rücken
    schaft(s, -.12, .10, .0135, LEDER); ranke(s, .0148, -.11, .09, 3, FADEN, .0018); klinge(s, .12, .84, .036, bieg=-.26, dick=.0070, peak=.45, voll=.35); ring(s, .108, .021, .030, CHITIN); dorn(s, Vector((0, 0, -.115)), Vector((.4, 0, -1)), .065, .013, W1)
    for sd, L in ((1, .115), (-1, .075)): dorn(s, Vector((sd * .010, 0, .110)), Vector((sd, 0, -.15)), L, .0115, W1, Vector((0, 0, .75 * sd)))
    for k in range(7): t = .10 + .085 * k; c = Vector((-.26 * (t * t - .35 * sin(t * pi)) + .036 * leaf(lerp(.35, 1, t), .45) - .004, 0, .12 + .84 * t)); dorn(s, c, Vector((1, 0, .75)), .030, .0055, W1, mat=SILBER, n=3)
def dornbogen(s): # zwei Spinnenbeine als Wurfarme
    def pt(t, sd): return Vector((0, -.020 - .055 * sin(clamp(t / .42) * pi * .5) + .235 * smooth(.36, .96, t) - .05 * smooth(.93, 1.05, t), sd * (.05 + .74 * t)))
    for sd in (1, -1):
        s.cord([pt(i / 24, sd) for i in range(25)], lambda t: .0150 * (1 - .55 * t) * (1 + .45 * math.exp(-((t - .42) * 14) ** 2) - .30 * math.exp(-((t - .50) * 18) ** 2)), CHITIN, W1, seg=8); dorn(s, pt(.42, sd), Vector((0, -1, sd * .8)), .085, .010, W1); dorn(s, pt(.98, sd), Vector((0, -.9, sd)), .060, .0065, W1, Vector((0, -.4, 0)))
        for t in (.14, .26, .62, .76): dorn(s, pt(t, sd), Vector((0, -1, sd * .5)), .030, .0055, W1, n=3)
        ring(s, sd * .078, .017, .016, GOLD)
    s.cord([Vector((0, -.022, z / 100)) for z in range(-8, 9)], .0165, LEDER, W1, seg=8); s.cord([pt(.95, 1), pt(.95, -1)], .0022, FADEN, W1, seg=4)
def spindelstab(s): # Spinnrocken: heller Fadenwickel, darüber vier Glieder um einen Stein
    schaft(s, -.92, .66, .0140, DUNKEL); ring(s, .58, .020, .03); s.grid(lambda u, v: Vector((sin(u * 2 * pi), -cos(u * 2 * pi), 0)) * (.016 + .052 * sin(v * pi) ** .75 + .0035 * sin(v * 60 + u * 2 * pi)) + Vector((0, 0, .60 + .34 * v)), 18, 22, FADEN, W1, closed=True, su=.3, sv=.35); s.cord([Vector((0, 0, .92)), Vector((0, 0, 1.0))], .012, CHITIN, W1, seg=8)
    for k in range(4): a = k * pi / 2 + pi / 4; d = Vector((sin(a), -cos(a), 0)); s.cord([Vector((0, 0, .955)) + d * .012, Vector((0, 0, .985)) + d * .085, Vector((0, 0, 1.10)) + d * .098, Vector((0, 0, 1.205)) + d * .030], lambda t: .0105 * (1 - t) ** .5 + .0012, CHITIN, W1, seg=6)
    s.stein(Vector((0, 0, 1.075)), .036, W1); s.cord([Vector((.050 + .012 * sin(t * 9), -.02 - .02 * t, .70 - .52 * t)) for t in [i / 12 for i in range(13)]], .0022, FADEN, W1, seg=4)
def glefe(s): # Stangenwaffe der Wache: breites Sichelblatt und Gegendorn
    schaft(s, -.95, 1.02, .0155, DUNKEL); [ring(s, z, .021, .035, CHITIN) for z in (-.55, .30, .98)]; ranke(s, .0170, .70, .97, 3, FADEN, .0022); klinge(s, 1.00, .56, .058, bieg=-.17, dick=.010, peak=.34, voll=.25); klinge(s, -.93, -.14, .013, mat=CHITIN, voll=.4)
    dorn(s, Vector((.010, 0, 1.03)), Vector((1, 0, .15)), .165, .017, W1, Vector((0, 0, -.55))); dorn(s, Vector((-.012, 0, 1.00)), Vector((-1, 0, -.4)), .075, .012, W1, Vector((0, 0, .6)))
def panzerschild(s): # hoher Rückenpanzer aus fünf überlappenden Schuppen
    H, B = 1.12, .29
    def f(x, v, g=0.): b = B * (sin(min(1, v / .30 + .32) * pi / 2) ** .8) * (1 if v < .55 else cos((v - .55) / .45 * pi / 2 * .93) ** .62); return Vector((x * b, -.105 + .140 * (x * b / B) ** 2 + .10 * (v - .42) ** 2 - g - .014 * math.exp(-(x * 9) ** 2), H * .5 - v * H + .045 * (1 - x * x) * (1 - v) ** 5))
    s.grid(lambda u, v: f((u - .5) * 2, v), 18, 16, DUNKEL, W1, thick=.010, su=.58, sv=H, rim=GOLD, rim_r=.0085)
    for k in reversed(range(5)): s.plate(lambda u, v: f((u - .5) * 1.86, lerp(.030 + .185 * k, min(.965, .030 + .185 * k + .245), v) + .030 * v * (1 - abs(u - .5) * 2) * (1 if k < 4 else 0), .010 + .014 * v - .0015 * k), 14, 6, W1, CHITIN, GOLD, .003, .0026, vein=False, scale=.3)
    for sd in (1, -1): [dorn(s, f(sd * .97, .16 + .15 * k), Vector((sd, -.15, .55 - .30 * k)), .070 - .007 * k, .011, W1) for k in range(5)]
    s.cord([Vector((x, .035 - .3 * x * x, 0)) for x in (-.11, -.06, 0, .06, .11)], .010, LEDER, W1); s.stein(f(0, .33, .040), .022, W1)
WAFFEN9 = dict(nachtsichel=nachtsichel, dornbogen=dornbogen, spindelstab=spindelstab, glefe=glefe, panzerschild=panzerschild)

# Name: (weiblich, Bauplan, Stoff, Zweitstoff, Leder, Federn, Volk, Metall/Chitin, Zier)
OBSIDIAN = (.062, .056, .092)
KLASSEN.update({
    'Nachtelbklinge': (True, nachtelbklinge, (.050, .020, .055), (.120, .007, .016), (.030, .022, .030), (.7, .7, .75), 'Elf', OBSIDIAN, (.52, .42, .60)),
    'Nachtelbschuetze': (False, nachtelbschuetze, (.052, .062, .105), (.215, .220, .285), (.050, .044, .058), (.78, .76, .84), 'Elf', OBSIDIAN, (.44, .44, .58)),
    'Nachtelbweberin': (True, nachtelbweberin, (.085, .018, .150), (.30, .25, .40), (.030, .022, .036), (.7, .7, .75), 'Elf', OBSIDIAN, (.60, .52, .72)),
    'Nachtelbwache': (False, nachtelbwache, (.028, .032, .046), (.40, .36, .33), (.030, .026, .030), (.7, .7, .75), 'Elf', (.060, .074, .082), (.46, .44, .50)),
    'Loescherin': (True, loescherin, (.090, .092, .105), (.052, .052, .062), (.030, .028, .032), (.5, .5, .5), 'Elf', (.10, .10, .11), (.20, .20, .22)),
    'Amme': (True, amme, (.52, .51, .54), (.40, .385, .45), (.16, .13, .13), (.8, .8, .8), 'Elf', (.10, .09, .12), (.62, .56, .60)),
    'Morniel': (True, morniel, (.105, .105, .120), (.200, .230, .290), (.070, .050, .040), (.7, .7, .75), 'Elf', OBSIDIAN, (.40, .38, .42)),
    'Achte': (True, achte, (.150, .175, .165), (.46, .44, .40), (.075, .052, .040), (.7, .7, .75), 'Elf', OBSIDIAN, (.40, .38, .42)),
    'Versunkener': (False, versunkener, (.215, .016, .012), (.30, .32, .32), (.035, .030, .028), (.4, .4, .4), 'Elf', (.40, .44, .45), (.50, .33, .13)),
    'Tuerklopfer': (False, tuerklopfer, (.125, .098, .072), (.26, .24, .21), (.060, .042, .030), (.7, .7, .75), 'Elf', (.42, .44, .48), (.14, .10, .07)),
    'Weisshaar': (False, weisshaar, (.092, .088, .092), (.235, .220, .200), (.055, .042, .034), (.7, .7, .75), 'Elf', (.30, .30, .32), (.12, .10, .08)),
    'Naglerin': (True, naglerin, (.070, .105, .135), (.50, .46, .38), (.150, .088, .048), (.7, .7, .75), 'Elf', (.36, .37, .40), (.14, .10, .07)),
    'Dorffrau': (True, dorffrau, (.205, .078, .045), (.34, .29, .21), (.100, .062, .038), (.7, .7, .75), 'Elf', (.36, .37, .40), (.14, .10, .07)),
    'Dorfmann': (False, dorfmann, (.150, .140, .058), (.40, .36, .28), (.085, .052, .032), (.7, .7, .75), 'Elf', (.36, .37, .40), (.14, .10, .07)),
})
# Leuchtfarbe der Steine und der Fäden je Figur
SCHEIN9 = {'Nachtelbklinge': (.95, .06, .14), 'Nachtelbwache': (.55, .16, 1.), 'Loescherin': (.4, .4, .5)}
