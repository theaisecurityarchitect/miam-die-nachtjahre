"""Die Klassen: wer trägt was, in welchen Farben."""
from schmiede import *
HAENDE = ('hand', 'index', 'middle', 'ring', 'pinky', 'thumb')
def sichtbar(hals=0.):
    return lambda s, i: s.dom[i].startswith(('Head', 'neck') + HAENDE) or (hals and s.bv[i].z > s.B['neck_01'].z - hals and abs(s.bv[i].x) < .13)

def ruestung(s, saum=.42, lagen=3, mat=SILBER, schulter=1.):
    s.hose(); s.stiefel(.34, LEDER, None); s.oberteil(STOFF, .010, 1., rim=None)
    s.rock(STOFF, saum, .085, .012, offen=.05, spalt=.35, falten=13, saat=2)
    s.panzer(mat); s.schoss(mat, 2 if mat == SILBER else 1); s.guertel(off=.040); s.schulter(lagen, mat, g=schulter); s.armschiene(mat)
    if mat == SILBER: s.beinschiene()
    s.haut_beschneiden(sichtbar())
def krieger(s): ruestung(s); s.umhang(STOFF, 1.14, auf=.052); s.langes_haar(.22, .068); s.helm()
def klinge_(s): ruestung(s, .5, 2, schulter=.86); s.umhang(STOFF2, .86, auf=.052); s.langes_haar(.30, .068); s.stirnreif(SILBER)
def bogner(s): ruestung(s, .52, 2, LEDER, .82); s.umhang(STOFF, .95, auf=.045); s.koecher(); s.langes_haar(.26, .060); s.stirnreif(GOLD)

def gewand(s, aermel=.86, weit=.95, saum=.03, umhang=False):
    """Untergewand hell, darüber offener Mantel mit Schleppe und weiten Ärmeln"""
    s.stiefel(.16, LEDER, None); s.oberteil(STOFF2, .009, 1.); s.rock(STOFF2, saum + .015, .11, .010, falten=17, tiefe=.024, saat=5)
    s.oberteil(STOFF, .017, aermel, flare=weit, it=9, collar=s.B['neck_01'].z - .035)
    s.rock(STOFF, saum, .15, .024, offen=.16, spalt=.34, falten=14, tiefe=.034, saat=7); s.guertel(off=.034); s.haut_beschneiden(sichtbar(.05))
def magier(s): gewand(s, .90, 1.15); s.umhang(STOFF, 1.26, 1.05, auf=.045); s.blattkragen(STOFF2, hoch=.12); s.langes_haar(.30, .062); s.stirnreif(SILBER)
def priester(s): gewand(s, .90, 1.2); s.umhang(STOFF2, 1.24, auf=.045); s.blattkragen(GOLD, 11, .11, hoch=.09); s.langes_haar(.34, .062); s.stirnreif(GOLD)
def heiler(s): gewand(s, .62, .55, .06); s.blattkragen(STOFF2, 13, .12, hoch=0); s.langes_haar(.30, .05); s.stirnreif(SILBER)
def bewohnerin(s): gewand(s, .74, .8); s.langes_haar(.32, .035)
def bewohner(s):
    s.hose(); s.stiefel(.32); s.oberteil(STOFF2, .009, 1.); s.oberteil(STOFF, .022, .52, flare=.25, it=9, collar=s.B['neck_01'].z - .03)
    s.rock(STOFF, .56, .075, .020, offen=.10, spalt=.30, falten=13, tiefe=.024, saat=9); s.guertel(off=.032); s.armschiene(LEDER); s.haut_beschneiden(sichtbar(.05)); s.langes_haar(.24, .035)

# ---- Seevolk ----
def gebunden(s): # an Bord und am Strand: helle Kleider, zerrissen; Stricke nur gelockert
    s.lumpen(.40 if s.weib else .56, .26); s.seilguertel(); s.handseil(); s.haut_beschneiden(nackt(.045)); s.langes_haar(.22, .032)
def seefrau(s): gewand(s, .66, 1.0); s.perlen(); s.perlen(30, .17); s.langes_haar(.36, .040); s.stirnreif(SILBER)
def seemann(s):
    s.hose(STOFF2); s.oberteil(STOFF2, .010, .62, flare=.5, it=8); s.rock(STOFF, .66, .06, .018, offen=.10, spalt=.45, falten=11, saat=4); s.guertel(off=.030); s.perlen(24, .09, r=.007, off=.018); s.stiefel(.22)
    s.haut_beschneiden(lambda s, i: s.dom[i].startswith('lowerarm') or sichtbar(.05)(s, i)); s.langes_haar(.22, .032)
# ---- Waldelben ----
def waldlaeufer(s):
    s.hose(LEDER); s.stiefel(.36); s.oberteil(STOFF2, .009, 1., rim=None); s.panzer(LEDER); s.rock(STOFF, .60, .07, .016, offen=.10, spalt=.40, falten=11, saat=6); s.schoss(STOFF, 2); s.guertel(off=.044); s.armschiene(LEDER)
    s.umhang(STOFF, 1.02, auf=.05); s.blattkragen(STOFF, 13, .16, hoch=0); s.koecher(); s.haut_beschneiden(sichtbar()); s.langes_haar(.24, .064)
def waldfrau(s): s.hose(LEDER); s.stiefel(.34); s.oberteil(STOFF, .012, .55, flare=.4, it=8); s.rock(STOFF, .50, .10, .016, falten=13, saat=8); s.schoss(STOFF2, 2); s.guertel(off=.044); s.armschiene(LEDER); s.blattkragen(STOFF2, 13, .13, hoch=0); s.haut_beschneiden(sichtbar(.05)); s.langes_haar(.40, .046); s.stirnreif(HOLZ)
# ---- Orks und Goblins: Fell, Leder, Rüstungsteile, die nicht zusammenpassen ----
def ork(s):
    s.hose(SACK); s.stiefel(.24, LEDER, None); s.fellschurz(.30); s.guertel(off=.030, schliesse=False); s.eisenplatte(s.taille + .27, s.taille + .04, 0, .85); s.riemen(1); s.riemen(-1, off=.027); s.fellkragen(); s.zahnkette()
    j = s.B['upperarm_l']; s.grid(lambda u, v: Vector((j.x - .05 + v * .20, j.y - .01 + sin((u - .5) * 3) * (.125 + .02 * sin(v * 7)), j.z + cos((u - .5) * 3) * (.125 + .02 * sin(v * 7)) - .01 - .03 * v)), 12, 8, EISEN, lambda p: {'upperarm_l': .6, 'clavicle_l': .4}, thick=.007, su=.3, sv=.2, rim=EISEN, rim_r=.007)
    for k in range(3): p = Vector((j.x + .0 + k * .05, j.y - .01, j.z + .115)); s.cord([p, p + Vector((.02, 0, .05)), p + Vector((.045, 0, .085))], lambda t: .013 * (1.05 - t), KNOCHEN, lambda q: {'upperarm_l': .6, 'clavicle_l': .4})
    binden(s); s.haut_beschneiden(lambda s, i: not s.dom[i].startswith(('foot', 'ball', 'pelvis', 'thigh')) and s.bv[i].z > .3)
def binden(s):
    for sd, b in ((1, 'l'), (-1, 'r')):
        e, h = s.B['lowerarm_' + b], s.B['hand_' + b]; c0 = e.lerp(h, .45); P = []
        for i in range(150): a = i / 22 * 2 * pi; c = c0.lerp(h, i / 165); d = Vector((0, sin(a), cos(a))); q = s.seite[b].ray_cast(c + d * .14, -d)[0]; P.append((q if q is not None else c + d * .035) + d * .004)
        s.cord(P, .010, LEDER, lambda p, b=b: {'lowerarm_' + b: 1}, seg=5, flat=.5)
def orkin(s): s.hose(SACK); s.stiefel(.26, LEDER, None); s.oberteil(LEDER, .012, .18, rim=None, it=8, collar=s.B['neck_01'].z - .06); s.fellschurz(.34); s.guertel(off=.034, schliesse=False); s.eisenplatte(s.taille + .20, s.taille + .03, 0, .8, off=.034); s.fellkragen(.06, .13); s.zahnkette(); binden(s); s.haut_beschneiden(lambda s, i: s.dom[i].startswith(('Head', 'neck', 'lowerarm', 'upperarm') + HAENDE) or s.bv[i].z > s.B['neck_01'].z - .10)
def goblin(s): goblinleib(s); s.lumpen(.66, .10, LEDER, saat=8, zacken=.10); s.seilguertel(); s.fellkragen(.05, .10); s.zahnkette(); binden(s); s.haut_beschneiden(nackt(.045))
def goblinknecht(s): goblinleib(s); s.lumpen(.60, .10, SACK, saat=5, zacken=.12); s.seilguertel(); s.handseil(0, EISEN, hals=True, fuss=False); s.haut_beschneiden(nackt(.045))
def kobold(s): # klein, Kapuze, Beutel; mehr Bergnebel als Fleisch
    goblinleib(s); s.lumpen(.58, .22, STOFF, saat=21, zacken=.16); s.blattkragen(STOFF, 9, .17, hoch=.02); s.seilguertel(); s.fellkragen(.04, .09); binden(s); s.haut_beschneiden(nackt(.045))
def goblinleib(s): # großer Kopf, lange Ohren und Nase; die Größe setzt das Spiel
    z = s.B['Head'].z
    for me in (s.body.data, s.eyes.data, s.hair.data):
        for v in me.vertices:
            p = v.co; k = smooth(z - .03, z + .05, p.z) if abs(p.x) < .25 else 0
            if k: p.x *= 1 + .28 * k + 1.6 * k * smooth(.085, .13, abs(p.x)); p.y = p.y * (1 + .22 * k) - (.045 * k * smooth(-.085, -.125, p.y) if abs(p.x) < .03 else 0); p.z = z + (p.z - z) * (1 + .20 * k) + (.5 * k * max(0, abs(p.x) - .12) if abs(p.x) > .12 else 0)
        me.update()
    bpy.data.objects.remove(s.hair); s.hair = None; s.bv = [v.co.copy() for v in s.body.data.vertices]
# ---- Nachtelb ----
def nachtelbkrieger(s): s.spinne = True; ruestung(s, .5, 3); s.umhang(STOFF, 1.10, auf=.052); s.langes_haar(.36, .068); s.stirnreif(SILBER)
def nachtelbpriesterin(s): s.spinne = True; gewand(s, .88, 1.3); s.umhang(STOFF2, 1.24, auf=.045); s.blattkragen(SILBER, 9, .13, hoch=.13); s.langes_haar(.34, .062); s.stirnreif(SILBER)
# ---- Taurosto, die Krieger Morcános: schwarzes Eisen, dunkles Waldgrün, Rot ----
def taurwacht(s): ruestung(s, .46, 3, schulter=1.05); s.fellkragen(.06, .11); s.helm()
def taurklinge(s): ruestung(s, .60, 2, schulter=.9); s.umhang(STOFF2, 1.05, auf=.052); s.fellkragen(.05, .11); s.langes_haar(.30, .068); s.stirnreif(SILBER)
def taurjaeger(s): waldlaeufer(s); s.fellkragen(.05, .10)
def taurmeisterin(s): # Kettenmeisterin und Antreiberin: Lederpanzer über langem Rock, Kettenstücke an der Hüfte
    s.hose(LEDER); s.stiefel(.40); s.oberteil(STOFF2, .009, 1., rim=None); s.panzer(LEDER); s.rock(STOFF, .24, .11, .018, offen=.14, spalt=.42, falten=13, saat=14); s.guertel(off=.044, breite=.075); s.armschiene(SILBER); s.schulter(2, SILBER, g=.82); s.riemen(1); s.blattkragen(STOFF2, 9, .13, hoch=.10); s.haut_beschneiden(sichtbar()); s.langes_haar(.34, .062); s.stirnreif(SILBER)
def morcano(s): ruestung(s, .36, 4, schulter=1.16); s.umhang(STOFF2, 1.24, 1.05, auf=.052); s.fellkragen(.08, .13); s.blattkragen(SILBER, 9, .12, hoch=.12); s.langes_haar(.34, .068); s.stirnreif(GOLD)
# ---- Wüstenelben, Menschen, Zwerge ----
def wueste(s): s.hose(STOFF2); s.stiefel(.26); s.oberteil(STOFF2, .009, 1.); s.oberteil(STOFF, .018, .80, flare=.8, it=9); s.rock(STOFF, .30, .12, .022, offen=.14, spalt=.40, falten=13, saat=12); s.guertel(off=.034); s.blattkragen(STOFF2, 11, .11, hoch=.05); s.umhang(STOFF2, 1.12, auf=.045); s.haut_beschneiden(sichtbar(.05)); s.langes_haar(.20, .060)
def mensch(s):
    if s.weib: gewand(s, .80, .5, .05); s.langes_haar(.20, .036)
    else: s.hose(); s.stiefel(.34); s.oberteil(STOFF2, .009, 1.); s.oberteil(STOFF, .020, .70, flare=.2, it=9); s.rock(STOFF, .48, .07, .020, offen=.10, spalt=.30, falten=11, saat=3); s.guertel(off=.034); s.umhang(STOFF, 1.05, auf=.045); s.haut_beschneiden(sichtbar(.05)); s.langes_haar(0, .055)
def zwerg(s): s.hose(); s.stiefel(.30, LEDER, SILBER); s.oberteil(STOFF, .012, 1., rim=None); s.panzer(EISEN); s.rock(LEDER, .50, .07, .026, offen=.05, spalt=.2, falten=9, saat=2); s.guertel(off=.044, breite=.075); s.schulter(2, EISEN, g=.95); s.armschiene(EISEN); s.haut_beschneiden(sichtbar()); s.bart()
def nackt(hals=0.): return lambda s, i: s.dom[i].startswith(('Head', 'neck', 'lowerarm', 'upperarm', 'clavicle', 'calf', 'foot', 'ball', 'thigh') + HAENDE) or s.bv[i].z > s.B['neck_01'].z - hals

# ---- Akt VII: die Hüter der Flamme und des Buches. Eigene Werkstoffe malt akt7_figuren_export.py, nicht malen.py ----
TUCH, WEISS, SCHWARZ, GLUT, PAPIER, EICHE = range(16, 22)
def schuppen_auf(s, f, w, reihen, spalten, v0=0., v1=1., L=.07, mat=GOLD, saat=1, lose=.07, fehlt=.02, achse=None, breit=.56, rund=False, u0=0., u1=1.):
    """Blattschuppen auf eine Fläche f(u, v) setzen. Einige hängen verdreht und ab, wenige fehlen ganz."""
    rnd = random.Random(saat); e = .004
    for r in range(reihen):
        v = lerp(v0, v1, r / max(1, reihen - 1))
        for c in range(spalten):
            u = u0 + (u1 - u0) * (c + (.5 if r % 2 else .0) + (0 if rund else .25)) / spalten; z = rnd.random(); dreh, ab = rnd.uniform(.35, .85) * rnd.choice((1, -1)), rnd.uniform(.010, .018)
            if not rund and not .004 < u < .996 or z < fehlt: continue
            T = [f(u % 1, v), f((u + e) % 1, v), f((u - e) % 1, v), f(u % 1, min(1, v + .02)), f(u % 1, max(0, v - .02))]
            if any(x is None for x in T): continue
            o, q, dn = Vector(T[0]), Vector(T[1]) - Vector(T[2]), Vector(T[3]) - Vector(T[4])
            if q.length < 1e-6 or dn.length < 1e-6: continue
            hw = min(q.length / (2 * e) * (u1 - u0) / spalten * breit, .040); dn.normalize(); n = q.cross(dn).normalized(); aus = o - (achse(o) if achse else Vector((0, .02, o.z))); n = n if n.dot(aus) > 0 else -n; sd = dn.cross(n).normalized(); los = z < fehlt + lose
            if los: dn, sd = dn * cos(dreh) + sd * sin(dreh), sd * cos(dreh) - dn * sin(dreh); o = o + n * ab
            V, UV = [], []
            for t, k in [(0, .75), (.35, 1), (.62, .82), (.84, .42), (1, 0)]:
                for x in (-1, 0, 1): V.append(o + dn * (t * L) + sd * (x * hw * k) + n * (.006 + (.026 if los else .012) * t + .0055 * (1 - abs(x)) * (1 - t * .3))); UV.append((x * k * .03 + .03, t * L, min((1 - abs(x)) * k, 1 - t) * .04))
            ab_ = len(s.teil.f); s.teil.add(V, [[i * 3 + x, i * 3 + x + 1, i * 3 + x + 4, i * 3 + x + 3] for i in range(4) for x in (0, 1)], mat, UV, [w(o)] * len(V)); s.teil.richten(ab_, lambda p, n=n: n)
def rumpfbaum(s, ab, weit=.03): # Rumpf einer Stofflage ohne die ausgestreckten Ärmel
    x = s.B['upperarm_l'].x + weit; return BVHTree.FromPolygons(s.teil.v, [f for f, h in zip(s.teil.f[ab:], s.teil.haut[ab:]) if h and all(abs(s.teil.v[i].x) < x for i in f)])
def rumpf_f(s, tree, z0, z1):
    def f(u, v):
        a = u * 2 * pi; h, _ = s.radius(tree, lerp(z0, z1, v), a); return h if h is not None and h.x * sin(a) - (h.y - .02) * cos(a) > .04 else None
    return f
def arm_f(s, tree, b, x0, x1, off=0.):
    """Fläche rund um einen Arm von x0 bis x1 (Betrag)"""
    sd = 1 if b == 'l' else -1; P = [s.B[n + b] for n in ('upperarm_', 'lowerarm_', 'hand_')]
    def mitte(x):
        a, c = (P[0], P[1]) if x < abs(P[1].x) else (P[1], P[2]); return a.lerp(c, clamp((x - abs(a.x)) / (abs(c.x) - abs(a.x)), 0, 1.4)) * 1. if x <= abs(P[2].x) else P[2].copy()
    def f(u, v):
        x = lerp(x0, x1, v); c = mitte(x); c.x = sd * x; a = u * 2 * pi; d = Vector((0, sin(a), cos(a))); h = tree.ray_cast(c + d * .30, -d)[0]; return (h if h is not None and (h - c).length < .15 else c + d * .075) + d * off
    return f, mitte
def stehkragen(s, mat, hoch, off=.006, weit=.003, offen=.0, rim=GOLD, vorn=1., tief=.022, rim_r=.003):
    """Kragen, der dem Hals folgt: off Abstand von der Haut, weit Ausstellung nach oben, vorn Anteil der Höhe über der Kehle"""
    nk = s.B['neck_01']; hals = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(s.dom[i].startswith(('neck', 'spine', 'Head')) for i in f)]); R = {}
    def rad(a):
        k = round(a * 24 / pi) % 48
        if k not in R:
            d = Vector((sin(k * pi / 24), -cos(k * pi / 24), 0)); T = [hals.ray_cast(Vector((0, nk.y - .020, nk.z + z)) + d * .3, -d)[0] for z in (.018, .034, .050)]; T = [(t - Vector((0, nk.y - .020, t.z))).length for t in T if t is not None]; R[k] = min(.082, sorted(T)[len(T) // 2]) if T else .06
        return R[k]
    def r_(a): k = a * 24 / pi; i = math.floor(k); return sum(lerp(rad((i + o) * pi / 24), rad((i + 1 + o) * pi / 24), k - i) for o in (-2, -1, 0, 1, 2)) / 5
    def f(u, v):
        a = lerp(offen, 2 * pi - offen, u); k = .5 - .5 * cos(a); r = r_(a) + off + weit * v; return Vector((sin(a) * r, nk.y - .020 - cos(a) * r, nk.z - tief + .018 * k + .010 + v * hoch * lerp(vorn, 1, k)))
    s.grid(f, 36, 5, mat, lambda p: {'neck_01': .55, 'spine_03': .45}, closed=not offen, thick=.003 if offen else 0, su=.45, sv=hoch, rim=rim, rim_r=rim_r, rim_sides='n')
    return f
def haar_straff(s, kante=.010, dick=.013):
    """Haar streng an den Kopf legen: Strähnen vor und auf den Ohren weg, der Nacken endet am Haaransatz"""
    hz = s.B['Head'].z; me = s.hair.data; bm = bmesh.new(); bm.from_mesh(me); offen = set(bm.verts); brauen = set()
    while offen:
        st = [offen.pop()]; g = []
        while st: q = st.pop(); g.append(q); n = [e.other_vert(q) for e in q.link_edges]; st += [x for x in n if x in offen]; offen -= set(n)
        if max(v.co.y for v in g) < 0: brauen |= set(g)
        elif max(v.co.z for v in g) < hz + .05: bmesh.ops.delete(bm, geom=g, context='VERTS')
    vor = lambda p: p.z < hz + .108 - .5 * max(0, p.y - .040) and p.y < .060 # Schläfe und Ohr frei
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.verts[0] not in brauen and all(vor(v.co) for v in f.verts)], context='FACES')
    kopf = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(s.dom[i].startswith(('Head', 'neck')) and abs(s.bv[i].x) < .086 for i in f)]); V = [v for v in bm.verts if v not in brauen]; low = min(v.co.z for v in V); zk, z0 = hz + .15, hz + kante
    for v in V:
        p = v.co.copy()
        if p.z >= zk or p.y < -.01: continue
        t = (p.z - low) / (zk - low); z = lerp(z0, zk, t); m = Vector((0, .040, z)); d = Vector((p.x, p.y - m.y, 0)).normalized(); h = kopf.ray_cast(m + d * .3, -d)[0]
        if h is not None: v.co = p.lerp(h + d * lerp(.0015, dick, smooth(0, .22, t)), smooth(1, .75, t))
        if v.is_boundary: v.co -= d * .004 * smooth(.5, .2, t)
    bm.to_mesh(me); bm.free(); me.update()
def kopfreif(s, z, off=.003):
    """Umfang von Haar und Kopf in Höhe z, die Ohren ausgespart"""
    P = [v.co for v in s.hair.data.vertices]; ha = BVHTree.FromPolygons(P, [list(f.vertices) for f in s.hair.data.polygons]); ko = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(s.dom[i] == 'Head' and abs(s.bv[i].x) < .086 for i in f)]); R = []
    for i in range(48):
        d = Vector((sin(i * pi / 24), -cos(i * pi / 24), 0)); m = Vector((0, .040, 0)); T = [t.ray_cast(m + d * .3 + Vector((0, 0, z + dz)), -d)[0] for t in (ha, ko) for dz in (-.006, .006)]; R.append(max([.05] + [(t - m).xy.length for t in T if t is not None and (t - m).xy.length < .135]))
    R = [max(R[i], sum(R[(i + o) % 48] for o in (-2, -1, 0, 1, 2)) / 5) for i in range(48)]
    def f(a, dz=0., g=0.):
        k = (a % (2 * pi)) * 24 / pi; i = int(k); r = lerp(R[i % 48], R[(i + 1) % 48], k - i) + off + g; return Vector((sin(a) * r, .040 - cos(a) * r, z + dz))
    return f
def haar_dazu(s, straehnen, w):
    """Strähnen als Schläuche an das Haarnetz hängen: (Punkte, Dicke(t))"""
    alt, s.teil, arm = s.teil, Teil(), s.arm
    for P, r, fl in straehnen: s.cord(P, r, 1, w, seg=7, flat=fl)
    o = s.mesh('Strang'); s.teil = alt; me = o.data; [me.attributes.remove(me.attributes[n]) for n in ('mat', 'muster')]; uv = s.hair.data.uv_layers[0].name; me.uv_layers[0].name = uv; n = len(me.loops); me.uv_layers[0].data.foreach_set('uv', [.25, .22] * n)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); s.hair.select_set(True); bpy.context.view_layer.objects.active = s.hair; m0 = len(s.hair.data.materials); bpy.ops.object.join(); s.hair.data.polygons.foreach_set('material_index', [0] * len(s.hair.data.polygons))

def ersterglutwahrer(s): # Der Erste, der sich verneigte: vergoldete Schuppen über tiefem Blau, einzelne Platten hängen schon lose
    s.stiefel(.16, LEDER, None); s.oberteil(STOFF2, .009, 1.); s.rock(STOFF2, .035, .060, .010, falten=17, tiefe=.018, saat=5)
    ux, hx = s.B['upperarm_l'].x, s.B['hand_l'].x; nz = s.B['neck_01'].z; ab = len(s.teil.f); t = s.oberteil(STOFF, .018, .84, flare=.50, it=9, collar=nz - .004); rb = rumpfbaum(s, ab)
    f = s.rock(STOFF, .075, .066, .022, offen=.15, spalt=.17, falten=9, tiefe=.018, saat=7)
    schuppen_auf(s, f, s.skirt_w, 17, 30, .015, .90, .092, saat=3, lose=.06, fehlt=.025)
    schuppen_auf(s, rumpf_f(s, rb, nz - .060, s.taille + .03), lambda p: s.weights(p, ('spine', 'clavicle', 'pelvis')), 9, 28, L=.075, saat=11, rund=True, lose=.05)
    for b in 'lr':
        g, m = arm_f(s, t, b, ux - .035, lerp(ux, hx, .84) - .055); schuppen_auf(s, g, s.weights, 11, 12, L=.100, saat=21 if b == 'l' else 22, rund=True, lose=.07, achse=lambda p, m=m: Vector((p.x, m(abs(p.x)).y, m(abs(p.x)).z)))
    # Stola: blaue Bahn im offenen Mantel, unten drei goldene Flammenzungen
    z0 = s.taille - .02; h = s.huelle[0]
    def bahn(u, v): a = (u - .5) * 2 * (.40 - .10 * v); z = lerp(z0, .15, v); r = h(a, z) * .955 + .012; return Vector((sin(a) * r, -cos(a) * r * lerp(1., 1.03, v), z))
    s.grid(bahn, 8, 22, STOFF, s.skirt_w, thick=.003, su=.16, sv=.95, rim=GOLD, rim_r=.0035)
    for u0, L, b, k in ((.5, .30, .115, 0), (.27, .17, .085, 1), (.73, .17, .085, 2)):
        s.plate(lambda u, v: Vector(bahn(clamp(u0 + (u - .5) * 2 * b * leaf(lerp(.25, 1, v), .34) + (0 if k == 0 else (-.05 if k == 1 else .05) * sin(v * pi)) + .035 * sin(v * 7 + k * 2) * v), .925 - v * L)) + Vector((0, -.006 - .005 * (1 - abs(u - .5) * 2), 0)), 4, 11, s.skirt_w, GOLD, GOLD, .002, .0018)
    s.guertel(off=.036, breite=.060); s.blattkragen(GOLD, 11, .140, hoch=0); hochkragen(s); s.haut_beschneiden(sichtbar(.05)); haar_straff(s); priesterhaar(s); flammenkrone(s); glut(s)
def hochkragen(s):
    """Hoher, vorn offener Kragen aus vergoldeten Blättern, innen blau"""
    nk = s.B['neck_01']; stehkragen(s, STOFF2, .045, .006, .004, 0., GOLD, .8)
    def f(u, v): x = (u - .5) * 2; a = pi + x * 2.25; r = .080 + .048 * max(v, 0) ** 1.3; h = .135 * (1 - .42 * abs(x) ** 2.4); return Vector((sin(a) * r, nk.y - .012 - cos(a) * r * 1.02, nk.z - .012 + v * h))
    w = lambda p: {'neck_01': .3, 'spine_03': .7}; s.grid(f, 30, 6, STOFF, w, thick=.005, su=.42, sv=.135, rim=GOLD, rim_r=.0042)
    for k in range(11):
        u0 = (k + .5) / 11; aus = (lambda q: Vector((q.x, q.y - nk.y, 0)).normalized() * .009)(Vector(f(u0, .5))); s.plate(lambda u, v: Vector(f(clamp(u0 + (u - .5) * .100 * leaf(lerp(.32, 1, v), .4)), lerp(-.04, 1.16, v))) + aus * (1 - .5 * v), 4, 7, w, GOLD, GOLD, .003, .0022)
def priesterhaar(s):
    """Langes weißes Haar, im Nacken gefasst und über den hohen Kragen auf den Rücken gelegt"""
    hz, nk = s.B['Head'].z, s.B['neck_01']; ko = kopfreif(s, hz + .115); y0 = ko(pi).y; S = []; rumpf = BVHTree.FromPolygons(s.teil.v, s.teil.f)
    for lage in (0, 1):
        for k in range(9):
            x = (k - 4) / 4; P = []; L = .50 - .05 * abs(x) - .03 * (k % 3) + .02 * lage
            for i in range(17):
                t = i / 16; z = hz + .138 - L * t ** 1.05; b = lerp(.052, .078, smooth(.05, .35, t)) * lerp(1, .55, smooth(.55, 1, t)); px = x * b + .006 * sin(t * 9 + k * 1.7) * t; y = y0 - .019 - .030 * abs(x) ** 2 * (1 - smooth(.1, .3, t)); h = rumpf.ray_cast(Vector((px, .6, z)), Vector((0, -1, 0)))[0]
                if h is not None and h.y > 0: y = max(y, h.y + .024)
                P.append(Vector((px, y + .010 * lage, z)))
            Y = [p.y for p in P]; Y = [max(Y[j] - (.95 if i < 4 else .34) * abs(P[i].z - P[j].z) for j in range(17)) for i in range(17)] # sanft über Kragen und Schultern
            for _ in range(5): Y = [Y[0]] + [(Y[i - 1] + 2 * Y[i] + Y[i + 1]) / 4 for i in range(1, 16)] + [Y[16]]
            for p, y in zip(P, Y): p.y = y
            S.append((P, lambda t: .0165 * (sin(clamp(.22 + t * .78) * pi) ** .5 + .05), .62))
    def w(p): t, q = smooth(hz + .06, hz - .06, p.z), smooth(hz - .04, hz - .20, p.z); return {n: x for n, x in {'Head': 1 - t, 'neck_01': t * (1 - q), 'spine_03': t * q}.items() if x > .01}
    haar_dazu(s, S, w)
def flammenkrone(s):
    """Stirnreif aus zwei verschlungenen Drähten, darüber fünf Flammenzungen und in der Mitte ein Glutstein"""
    z = s.B['Head'].z + .160; R = kopfreif(s, z); w = lambda p: {'Head': 1}; hoch = lambda a: .010 * (1 - cos(a)) * .6
    for ph in (0, pi): s.cord([R(a, .005 * sin(a * 9 + ph) + hoch(a), .002) for a in [i / 90 * 2 * pi for i in range(90)]], .0026, GOLD, w, True)
    for a, L, b in ((0, .120, .021), (.36, .084, .016), (-.36, .084, .016), (.70, .056, .013), (-.70, .056, .013)):
        q = Vector((cos(a), sin(a), 0)); c = R(a, hoch(a) - .006); n = Vector((sin(a), -cos(a), 0)); sg = -1 if a < 0 else 1
        s.plate(lambda u, v: c + Vector((0, 0, v * L)) + q * ((u - .5) * 2 * b * leaf(lerp(.30, 1, v), .36) + sg * .010 * sin(v * 6.2) * v) + n * (.004 + .008 * sin(v * pi) + .003 * (1 - abs(u - .5) * 2)), 4, 10, w, GOLD, GOLD, .0025, .0018)
    s.stein(R(0, .024, .016), .0105, w, GLUT)
def glut(s): s.teil.m = [GLUT if m == KRISTALL else m for m in s.teil.m]

def kurz(s, z): # verdeckten Teil der letzten Lage oberhalb von z weglassen, damit im Lauf nichts durch den Rock sticht
    t = s.teil; b = [i for i, f in enumerate(t.f) if not all(t.v[k].z > z for k in f)]
    for n in ('f', 'm', 'uv', 'smooth', 'haut', 'innen'): setattr(t, n, [getattr(t, n)[i] for i in b])
    auf = sorted({k for f in t.f for k in f}); neu = {k: i for i, k in enumerate(auf)}; t.v = [t.v[k] for k in auf]; t.w = [t.w[k] for k in auf]; t.f = [[neu[k] for k in f] for f in t.f]
def schmal(s, z0, z1, um=.26): # Hosenbein oben enger, damit das gehobene Schienbein nicht vorn durch den Rock sticht
    for i, p in enumerate(s.teil.v):
        k = um * smooth(z0, z1, p.z); f = s.B['foot_l'].lerp(s.B['calf_l'], clamp((p.z - s.B['foot_l'].z) / (s.B['calf_l'].z - s.B['foot_l'].z))); s.teil.v[i] = Vector((lerp(p.x, f.x if p.x > 0 else -f.x, k), lerp(p.y, f.y + .02, k), p.z))
def zaehlmeister(s): # Tadellos: grauer Rock, Knopfleiste, weißer Kragen, schwarze Ärmelschoner. Vierzehn Ringe quer über der Brust
    nk = s.B['neck_01']; ux, ex, hx = s.B['upperarm_l'].x, s.B['lowerarm_l'].x, s.B['hand_l'].x
    s.hose(SCHWARZ); kurz(s, .37); schmal(s, .25, .34); s.stiefel(.20, LEDER, None); s.oberteil(WEISS, .008, .985, rim=None, collar=nk.z + .012); ab = len(s.teil.f); t = s.oberteil(TUCH, .018, .93, it=9, rim=None, collar=nk.z + .002); rb = rumpfbaum(s, ab)
    saum = .24; f = s.rock(TUCH, saum, .046, .021, falten=7, tiefe=.009, saat=4, rim=None, z0=s.taille + .03); z0 = s.taille + .03
    s.cord([Vector(f(i / 90, 1)) for i in range(90)], .0036, SCHWARZ, s.skirt_w, True)
    vorn = lambda x, z: (lambda h: h if h is not None else Vector((x, -.12, z)))(rb.ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0)))[0])
    oben = nk.z - .020; zs = [lerp(oben, z0 + .012, i / 14) for i in range(15)]; vz = lambda i: i / 18; wt = lambda p: s.weights(p, ('spine', 'pelvis', 'clavicle')) if p.z > z0 else s.skirt_w(p)
    def leiste(u, v): # gerade Kante vom Kragen bis zum Saum
        x = lerp(-.026, .020, u); k = v * 33
        if k <= 14: a, b = int(min(k, 13)), min(k, 13) % 1; p = vorn(x, lerp(zs[a], zs[a + 1], k - a)); return p + Vector((0, -.0055, 0))
        q = (k - 14) / 19; r = Vector(f(0, q)); y = min(Vector(f(.012, q)).y, Vector(f(.988, q)).y, r.y); return Vector((x, y - .0055, r.z))
    s.grid(leiste, 3, 44, TUCH, wt, thick=.006, su=.046, sv=1.1, rim=SCHWARZ, rim_r=.0018)
    for i in range(13): p = Vector(leiste(.5, .012 + i * .069)); s.stein(p + Vector((0, -.004, 0)), .0085, wt, SILBER)
    # weißer Stehkragen, darunter der Kragen des Rocks
    stehkragen(s, WEISS, .070, .0075, .002, .13, None, .80)
    ho = stehkragen(s, TUCH, .030, .013, .004, 0., None, .72, .020)
    leib = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(not s.dom[i].startswith('Head') for i in f)]); unter = [(leib, .020)] + [(l, .007) for l in s.lagen[-2:]]
    def liegt(u, v): # Umlegekragen, vorn offen in zwei Spitzen
        a = lerp(.10, 2 * pi - .10, u); d = Vector((sin(a), -cos(a), 0)); o = Vector(ho(u, 1)) + d * .002; L = .044 + .026 * math.exp(-(min(a, 2 * pi - a) - .30) ** 2 * 9); q = o + d * L * v; H = [(b.ray_cast(Vector((q.x, q.y, nk.z + .11)), Vector((0, 0, -1)))[0], g) for b, g in unter]; return Vector((q.x, q.y, max([o.z + .003 - L * v * lerp(1.0, 1.5, .5 + .5 * cos(a))] + [h.z + g for h, g in H if h is not None and v > .05])))
    s.grid(liegt, 40, 5, TUCH, lambda p: (lambda k: {'neck_01': .55 * k, 'spine_03': 1 - .55 * k})(smooth(nk.z - .03, nk.z + .02, p.z)), thick=.004, su=.6, sv=.07, rim=SCHWARZ, rim_r=.0022)
    s.guertel(off=.030, breite=.036, mat=LEDER, schliesse=False); c = Vector((0, 0, s.taille - .016)); c.y = min(p.y for p in s.teil.v if abs(p.x) < .02 and abs(p.z - c.z) < .015) - .004; wg = lambda p: {'spine_01': .5, 'pelvis': .5}
    s.cord([c + Vector((x, 0, z)) for x, z in ((-.024, -.020), (.024, -.020), (.024, .020), (-.024, .020))], .0040, SILBER, wg, True)
    for b in 'lr': # Ärmelschoner mit Gummizug an beiden Enden
        g, m = arm_f(s, t, b, ex + .015, lerp(ux, hx, .93) - .010); w = lambda p, b=b: {'lowerarm_' + b: 1} if abs(p.x) > ex + .03 else {'lowerarm_' + b: .7, 'upperarm_' + b: .3}
        def schoner(u, v, g=g, m=m, b=b): p = Vector(g(u, v)); c = m(abs(p.x)); c.x = p.x; d = (p - c); k = sin(clamp(v) * pi) ** .45; return p + d.normalized() * (.0035 + .011 * k + .0022 * k * sin(u * 2 * pi * 9 + v * 5))
        s.grid(schoner, 36, 10, SCHWARZ, w, closed=True, su=.3, sv=.2, rim=SCHWARZ, rim_r=.0045)
    # Schulterschnur mit vierzehn Siegelringen, von der linken Schulter über die Brust zur rechten Hüfte und hinten zurück
    A, Z = Vector((ux - .045, nk.y - .012, nk.z - .02)), Vector((-.135, .02, s.taille + .085)); M = (A + Z) / 2; e1 = (A - Z).normalized(); e2 = Vector((0, -1, 0)); P = []
    for i in range(64):
        a = i / 64 * 2 * pi; d = e1 * cos(a) + e2 * sin(a); h = rb.ray_cast(M + d * .6, -d)[0]; P.append((h if h is not None and (h - M).dot(d) > .05 else M + d * .16) + d * .010)
    for _ in range(2): P = [P[i].lerp((P[i - 1] + P[(i + 1) % 64]) / 2, .5) for i in range(64)]
    wr = lambda p: s.weights(p, ('spine', 'clavicle')); s.cord(P, .0050, LEDER, wr, True, 6)
    L = P[4:27]; weg = [0]
    for a, b in zip(L, L[1:]): weg.append(weg[-1] + (b - a).length)
    for k in range(14):
        q = weg[-1] * (k + .5) / 14; i = max(j for j in range(len(weg) - 1) if weg[j] <= q); p = L[i].lerp(L[i + 1], (q - weg[i]) / (weg[i + 1] - weg[i])); n = s.all.find_nearest(p)[1]; n = Vector((n.x, n.y, 0)).normalized(); q = Vector((0, 0, 1)).cross(n).normalized(); R = .0190; c = p + Vector((0, 0, -R * .85)) + n * .006; mt = SILBER if k % 3 else GOLD; ww = (lambda p, w=wr(p): w)
        s.cord([c + (q * cos(a) + Vector((0, 0, 1)) * sin(a)) * R for a in [i / 14 * 2 * pi for i in range(14)]], .0048, mt, ww, True, 5); s.stein(c + Vector((0, 0, -R)) + n * .004, .0112, ww, mt); s.stein(c + Vector((0, 0, -R)) + n * .0100, .0066, ww, SCHWARZ)
    # Taschenklappen am Rock, zwei Federkiele in der Brusttasche, Zählschnur mit Perlen am Gürtel
    for sd in (1, -1):
        def klappe(u, v): p = Vector(f((sd * (.155 + (u - .5) * .085)) % 1, .20 + v * .075 + .012 * (1 - abs(u - .5) * 2) * v)); return p + Vector((p.x, p.y, 0)).normalized() * .006
        s.grid(klappe, 6, 3, TUCH, s.skirt_w, thick=.004, su=.13, sv=.06, rim=SCHWARZ, rim_r=.0018); s.stein(Vector(klappe(.5, .70)) + Vector((sd * .003, -.002, 0)), .0070, s.skirt_w, SILBER)
    tz = nk.z - .165; b0 = vorn(-.085, tz); wb = (lambda p, w=wr(b0): w); s.grid(lambda u, v: vorn(-.085 + (u - .5) * .062, tz - v * .010) + Vector((0, -.004, 0)), 6, 2, SCHWARZ, wb, thick=.003, su=.06, sv=.012)
    for k, (dx, L) in enumerate(((-.012, .115), (.010, .095))):
        c = b0 + Vector((dx, -.007, -.012)); d = Vector((-.10 + .14 * k, -.10, 1)).normalized(); s.cord([c, c + d * L], .0022, EICHE, wb); s.grid(lambda u, v: c + d * (L * (.22 + .85 * v)) + Vector(((u - .5) * .022 * leaf(lerp(.10, 1, v), .5), -.002 * v, 0)), 2, 7, FEDER, wb, thick=.0016, su=.02, sv=.09)
    q = Vector(f(.915, .06)); q += Vector((q.x, q.y, 0)).normalized() * .016
    for x in (0, .017): s.cord([q + Vector((x, -.004 * t, -.17 * t)) for t in [i / 6 for i in range(7)]], .0018, LEDER, s.skirt_w); [s.stein(q + Vector((x, -.004 * t, -.17 * t)), .0072, s.skirt_w, EICHE if k % 5 else GOLD) for k, t in enumerate([.10 + .09 * i for i in range(10) if (i + (x > 0)) % 4])]
    s.haut_beschneiden(sichtbar(-.02)); haar_straff(s, .012, .009); hz = s.B['Head'].z; R = kopfreif(s, hz + .045, 0); y = R(pi).y; w = lambda p: {'Head': 1} if p.z > hz - .02 else {'Head': .5, 'neck_01': .5}
    haar_dazu(s, [([Vector((x * (1 - .35 * sin(min(1, t * 2.4) * pi / 2)), y - .008 - .006 * abs(x / .034) + .034 * t ** .7 + (.004 if k % 2 else 0), hz + .085 - .132 * t)) for t in [i / 9 for i in range(10)]], lambda t: .0115 * (sin(clamp(.10 + t * .9) * pi) ** .5 + .06), .8) for k, x in enumerate((-.034, -.017, 0, .017, .034))], w)
    s.cord([Vector((sin(a) * .027, y + .013 - cos(a) * .0125, hz + .024)) for a in [i / 16 * 2 * pi for i in range(16)]], .0055, SCHWARZ, lambda p: {'Head': 1}, True)

def flammentaenzerin(s): # Hochgeschlossen in Dunkelrot und Gold, weite Hose mit Schlitz über enger Hose, Bänder an den Armen
    nk = s.B['neck_01']; ex, hx, ux = s.B['lowerarm_l'].x, s.B['hand_l'].x, s.B['upperarm_l'].x
    s.hose(STOFF2); s.stiefel(.13, LEDER, GOLD); ab = len(s.teil.f); t = s.oberteil(STOFF, .010, .97, it=6, collar=nk.z + .010); rb = rumpfbaum(s, ab); stehkragen(s, STOFF, .062, .006, .003, 0., GOLD, .85)
    hip, kn, fu = s.B['thigh_l'], s.B['calf_l'], s.B['foot_l']; merk = {}
    for sd, b in ((1, 'l'), (-1, 'r')):
        def mitte(z, b=b):
            k = (b, round(z, 3))
            if k not in merk: P = [p for i, p in enumerate(s.bv) if s.dom[i] in ('calf_' + b, 'thigh_' + b) and abs(p.z - z) < .035]; merk[k] = Vector((sum(p.x for p in P) / len(P), sum(p.y for p in P) / len(P), z)) if P else Vector((sd * hip.x, hip.y, z))
            return merk[k].copy()
        def bein(u, v, sd=sd, b=b): # Schlitz an der Außenseite, am Knöchel gebunden
            z = lerp(hip.z - .19, fu.z + .115, v); c = s.B['thigh_' + b].lerp(s.B['calf_' + b], clamp((hip.z - z) / (hip.z - kn.z))) if z > kn.z else s.B['calf_' + b].lerp(s.B['foot_' + b], (kn.z - z) / (kn.z - fu.z)); c = Vector((c.x + sd * .012 * smooth(kn.z, hip.z, z), c.y - .012 * smooth(kn.z, hip.z, z), z)); sp = .02 + .34 * sin(pi * smooth(-.05, 1., v)) ; a = lerp(sp, 2 * pi - sp, u); d = Vector((sd * cos(a), -sin(a), 0)); r = lerp(lerp(.050, .066, smooth(fu.z + .05, kn.z - .05, z)), .080, smooth(kn.z - .03, hip.z - .05, z))
            bau = sin(pi * clamp(v) ** 1.5) ** .8; innen = max(0, -cos(a)); r += .011 + .076 * bau * (1 - .62 * innen) + .011 * sin(a * 9 + v * 2) * bau; q = c + d * r; lim = .006 + .004 * sin(a * 9)
            q.x = max(q.x, lim) if sd > 0 else min(q.x, -lim); return q
        def wb(p, b=b):
            k = smooth(kn.z + .09, kn.z - .09, p.z); e = smooth(hip.z - .30, hip.z - .46, p.z); o = {n: x * (1 - e) for n, x in s.skirt_w(p).items()}; o['thigh_' + b] = o.get('thigh_' + b, 0) + e * (1 - k); o['calf_' + b] = o.get('calf_' + b, 0) + e * k; return {n: x for n, x in sorted(o.items(), key=lambda q: -q[1])[:4] if x > .01}
        s.grid(bein, 36, 18, STOFF, wb, su=.75, sv=.85, rim=GOLD, rim_r=.0032)
        def ring(z, off): return [mitte(z) + d * ((lambda h: (h - mitte(z)).length if h is not None else .05)(s.seite[b].ray_cast(mitte(z) + d * .2, -d)[0]) + off) for d in [Vector((cos(a), sin(a), 0)) for a in [i / 24 * 2 * pi for i in range(24)]]]
        for k in range(3): s.cord(ring(fu.z + .100 + .016 * k, .020), .0085, GOLD if k != 1 else STOFF2, lambda p, b=b: {'calf_' + b: 1}, True, 6)
    # Hüfttuch mit Flammensaum, darüber eine goldene Kette aus Blättern
    s.rock(STOFF2, .66, .030, .021, falten=9, tiefe=.012, saat=6, zacken=.12, nu=84, nv=11); s.rock(STOFF, .78, .034, .027, falten=9, tiefe=.012, saat=9, zacken=.10, nu=84, nv=9)
    s.guertel(off=.033, breite=.050)
    for k in range(16):
        a = (k + .5) / 16 * 2 * pi; z = s.taille - .025; h, _ = s.radius(s.torso, z, a)
        if h is None: continue
        d = Vector((sin(a), -cos(a), 0)); q = Vector((cos(a), sin(a), 0)); c = h + d * .040; s.plate(lambda u, v: c + q * ((u - .5) * .036 * leaf(lerp(.25, 1, v), .4)) + d * (.012 * v + .004 * (1 - abs(u - .5) * 2)) + Vector((0, 0, -v * .070)), 2, 5, s.skirt_w, GOLD, GOLD, .002, .0018, vein=False)
    # Brust: goldene Flammenborte auf dem geschlossenen Oberteil
    fr = rumpf_f(s, rb, nk.z - .05, s.taille + .02); wc = lambda p: s.weights(p, ('spine', 'clavicle'))
    for x0 in (-1, 1):
        for k in range(4): s.cord([Vector(fr((x0 * (.012 + .030 * k + .040 * sin(v * 3 + k * .5) * (1 - v * .5)) * (1 - .55 * v)) % 1, lerp(.16 + .10 * k, 1, v))) + Vector((0, -.004, 0)) for v in [i / 22 for i in range(23)]], lambda t: .0042 * (1.05 - .7 * abs(t - .4)), GOLD, wc, seg=5)
    s.blattkragen(GOLD, 9, .075, hoch=0); s.schulter(1, GOLD, g=.62); s.armschiene(GOLD)
    # Ärmelbänder: laufen vom Oberarm und vom Handgelenk nach hinten außen aus, hängen bei gesenktem Arm hinter dem Bein
    for sd, b in ((1, 'l'), (-1, 'r')):
        e, h = s.B['lowerarm_' + b], s.B['hand_' + b]
        for k, (o, L, r, wg) in enumerate(((h.lerp(e, .14), .66, Vector((sd * .50, .86, .06)), ('hand_', 'lowerarm_')), (h.lerp(e, .28), .56, Vector((sd * .30, .92, -.22)), ('lowerarm_', 'lowerarm_')), (s.B['upperarm_' + b].lerp(e, .62), .52, Vector((sd * .42, .88, .10)), ('upperarm_', 'upperarm_')))):
            r = r.normalized(); q = r.cross(Vector((0, 0, 1))).normalized(); hoch = q.cross(r); br = .034 - .004 * k; st = o + Vector((0, .030, 0))
            def band(u, v): x = (u - .5) * 2; zu = 1 - smooth(.86, 1, v) * abs(x) * .9; tw = .9 * sin(v * 3.4 + k); return st + r * (L * (v - .10 * smooth(.86, 1, v) * (1 - abs(x)))) + (hoch * cos(tw) + q * sin(tw)) * (x * br * lerp(.55, 1, smooth(0, .25, v))) + hoch * (.050 * sin(v * 7.5 + k * 1.7) * smooth(.05, .5, v)) + q * (.035 * sin(v * 5.2 + k) * v)
            ww = lambda p, wg=wg, b=b, st=st: (lambda t: {wg[0] + b: 1 - .45 * t, wg[1] + b: .45 * t} if wg[0] != wg[1] else {wg[0] + b: 1})(smooth(.05, .6, (p - st).length))
            s.grid(band, 2, 22, STOFF2 if k == 1 else STOFF, ww, thick=.002, su=2 * br, sv=L, rim=GOLD, rim_r=.0022)
            c = o; ax = Vector((sd, 0, 0)); tr = s.seite[b]; s.cord([(lambda d: (lambda x: x if x is not None and (x - c).length < .12 else c + d * .04)(tr.ray_cast(c + d * .14, -d)[0]) + d * (.028 if k < 2 else .0125))(Vector((0, sin(a), cos(a)))) for a in [i / 20 * 2 * pi for i in range(20)]], .0065, GOLD, lambda p, n=wg[1] + b: {n: 1}, True, 6)
    s.haut_beschneiden(sichtbar(.02)); haar_straff(s); hochzopf(s); maske(s); glut(s)
def hochzopf(s):
    """Hoch am Hinterkopf gebunden, ein goldener Reif, dann ein langer Schweif"""
    hz = s.B['Head'].z; R = kopfreif(s, hz + .155, 0); k0 = R(pi) + Vector((0, -.020, 0)); w = lambda p: {'Head': 1} if p.z > hz + .02 else (lambda t: {'Head': 1 - .55 * t, 'spine_03': .55 * t})(smooth(hz + .02, hz - .28, p.z)); S = []
    bahn = [k0 + Vector((0, y, z)) for y, z in ((0, -.004), (.024, .014), (.048, .028), (.072, .030), (.092, .016), (.106, -.014), (.114, -.055), (.117, -.105), (.116, -.165), (.112, -.23), (.107, -.30), (.102, -.37), (.098, -.43))]; n = len(bahn)
    for k in range(13):
        a = k * 2.4; r = math.sqrt((k + .5) / 13); m = n - (k * 5 % 3); P = []
        for i, c in enumerate(bahn[:m]):
            t = i / (n - 1); d = (bahn[min(i + 1, n - 1)] - bahn[max(i - 1, 0)]).normalized(); q = d.cross(Vector((1, 0, 0))).normalized(); b = r * (.016 + .030 * sin(clamp((t - .12) * 1.25) * pi) ** .8 if t > .12 else .016); P.append(c + Vector((1, 0, 0)) * (cos(a) * b + .010 * sin(t * 6 + a) * t) + q * sin(a) * b * .75)
        S.append((P, lambda t: .0150 * (sin(clamp(.20 + t * .80) * pi) ** .5 + .05), .85))
    haar_dazu(s, S, w); d = (bahn[2] - bahn[0]).normalized(); q = Vector((1, 0, 0)); h = d.cross(q)
    for o in (.55, 1.05): s.cord([bahn[0].lerp(bahn[2], o * .8) + (q * cos(a) + h * sin(a)) * .029 for a in [i / 16 * 2 * pi for i in range(16)]], .0075, GOLD, lambda p: {'Head': 1}, True, 6)
def maske(s):
    """Goldene Maske über den Augen, an den Schläfen in Flammen auslaufend. Die Augen liegen im Dunkel."""
    e = s.eyes.data; hoch = [v.co.z for v in e.vertices]; ze = (min(hoch) + max(hoch)) / 2; ax = sum(abs(v.co.x) for v in e.vertices) / len(hoch); w = lambda p: {'Head': 1}; kopf = BVHTree.FromPolygons(s.bv, [f for f in s.bf if all(s.dom[i] == 'Head' for i in f)])
    def auf(x, z, off): # Tiefe über die Umgebung geglättet, damit sie nicht in die Augenhöhle sinkt
        T = [kopf.ray_cast(Vector((x + dx, -.5, z + dz)), Vector((0, 1, 0)))[0] for dx in (-.010, 0, .010) for dz in (-.012, 0, .012)]; T = [t.y for t in T if t is not None and abs(t.x) < .076]; return Vector((x, (min(T) + sum(T) / len(T)) / 2 - off if T else -.0, z))
    def f(u, v):
        x = (u - .5) * 2; k = abs(x); X = x * .074; o = .024 + .016 * k ** 2.2; un = .026 - .012 * k - .010 * math.exp(-(k * 5) ** 2) * -1; return auf(X, ze + lerp(o, -un, v), .0065)
    s.grid(f, 24, 8, GOLD, w, thick=.003, su=.15, sv=.05, rim=GOLD, rim_r=.0024)
    for sd in (1, -1):
        c = lambda a, r=1.: auf(sd * (ax + cos(a) * .0165 * r), ze + (sin(a) * .0070 + cos(a) * .0022) * r, .0085)
        s.grid(lambda u, v: c(u * 2 * pi, max(v, .02)), 16, 2, SCHWARZ, w, closed=True); s.cord([c(i / 18 * 2 * pi) for i in range(18)], .0016, GOLD, w, True, 5); s.stein(c(0, 0) + Vector((0, -.0005, 0)), .0032, w, GLUT)
        for k in range(3): # Flammen an der Schläfe, vor dem Ohr nach hinten oben
            p0 = Vector(f(.5 + sd * (.485 - .02 * k), .10 + .32 * k)); d = Vector((sd * .28, .62, .80 - .42 * k)).normalized(); n = Vector((sd, -.35, 0)).normalized(); q = d.cross(n).normalized(); LL = .062 - .008 * k
            s.plate(lambda u, v: p0 + d * v * LL + q * ((u - .5) * 2 * .010 * leaf(lerp(.25, 1, v), .35) + .006 * sin(v * 5)) + n * (.004 + .008 * sin(v * pi)), 4, 7, w, GOLD, GOLD, .002, .0014)
        s.cord([Vector(f(.5 + sd * .06, .30)), Vector(f(.5 + sd * .22, .04)), Vector(f(.5 + sd * .40, .12))], lambda t: .0022, GOLD, w)
    s.stein(Vector(f(.5, .12)) + Vector((0, -.003, 0)), .0060, w, GLUT)

# Name: (weiblich, Bauplan, Stoff, Zweitstoff, Leder, Federn[, Volk, Metall, Zier])
STAHL, GOLDTON = (.80, .83, .88), (.83, .55, .20); NACHTSTAHL, NACHTZIER = (.085, .080, .115), (.50, .42, .62); SCHWARZEISEN, BLUTZIER = (.13, .13, .14), (.42, .16, .10)
KLASSEN = {
    'Krieger': (False, krieger, (.020, .055, .20), (.62, .66, .72), (.055, .035, .028), (.80, .83, .90)),
    'Klinge': (True, klinge_, (.13, .012, .030), (.60, .60, .62), (.050, .030, .025), (.8, .8, .85)),
    'Bogenschuetze': (False, bogner, (.050, .100, .045), (.42, .44, .33), (.105, .060, .030), (.75, .78, .70)),
    'Magier': (False, magier, (.020, .020, .085), (.24, .28, .48), (.05, .04, .06), (.8, .8, .9)),
    'Priesterin': (True, priester, (.72, .70, .64), (.60, .52, .36), (.16, .10, .06), (.9, .9, .85)),
    'Heilerin': (True, heiler, (.10, .23, .17), (.70, .70, .60), (.12, .075, .045), (.8, .85, .8)),
    'Bewohnerin': (True, bewohnerin, (.045, .19, .21), (.68, .69, .66), (.12, .075, .045), (.8, .85, .8)),
    'Bewohner': (False, bewohner, (.065, .17, .24), (.62, .62, .56), (.10, .060, .035), (.8, .85, .8)),
    'SeevolkGebunden': (False, gebunden, (.48, .52, .52), (.5, .5, .48), (.10, .06, .035), (.8, .85, .8)),
    'SeevolkGebundene': (True, gebunden, (.52, .54, .50), (.5, .5, .48), (.10, .06, .035), (.8, .85, .8)),
    'Seefrau': (True, seefrau, (.060, .26, .30), (.72, .76, .76), (.12, .075, .045), (.90, .88, .84)),
    'Seemann': (False, seemann, (.045, .20, .27), (.66, .70, .70), (.10, .060, .035), (.90, .88, .84)),
    'Waldlaeufer': (False, waldlaeufer, (.040, .085, .030), (.16, .14, .075), (.090, .050, .024), (.55, .50, .40)),
    'Waldfrau': (True, waldfrau, (.085, .115, .040), (.20, .095, .030), (.090, .050, .024), (.55, .50, .40)),
    'Ork': (False, ork, (.10, .07, .05), (.16, .13, .09), (.060, .034, .020), (.3, .25, .2), 'Orc'),
    'Orkin': (True, orkin, (.10, .07, .05), (.16, .13, .09), (.075, .040, .022), (.3, .25, .2), 'Orc'),
    'Goblin': (False, goblin, (.10, .07, .05), (.16, .13, .09), (.070, .042, .022), (.3, .25, .2), 'Orc'),
    'Goblinknecht': (False, goblinknecht, (.20, .16, .11), (.16, .13, .09), (.070, .042, .022), (.3, .25, .2), 'Orc'),
    'Nachtelbkrieger': (False, nachtelbkrieger, (.055, .012, .085), (.10, .09, .13), (.022, .018, .026), (.7, .7, .75), 'Elf', NACHTSTAHL, NACHTZIER),
    'Nachtelbpriesterin': (True, nachtelbpriesterin, (.020, .012, .030), (.10, .010, .035), (.022, .018, .026), (.7, .7, .75), 'Elf', (.42, .40, .52), NACHTZIER),
    'Kobold': (False, kobold, (.050, .070, .105), (.10, .11, .13), (.060, .045, .035), (.20, .22, .26), 'Orc'),
    'Taurwacht': (False, taurwacht, (.018, .034, .020), (.19, .014, .012), (.035, .024, .018), (.10, .085, .07), 'Elf', SCHWARZEISEN, BLUTZIER),
    'Taurklinge': (False, taurklinge, (.022, .038, .024), (.20, .014, .012), (.035, .024, .018), (.10, .085, .07), 'Elf', SCHWARZEISEN, BLUTZIER),
    'Taurjaeger': (False, taurjaeger, (.026, .050, .026), (.10, .085, .055), (.055, .034, .020), (.12, .10, .08), 'Elf', SCHWARZEISEN, BLUTZIER),
    'Taurmeisterin': (True, taurmeisterin, (.024, .036, .024), (.20, .014, .012), (.042, .026, .018), (.10, .085, .07), 'Elf', SCHWARZEISEN, BLUTZIER),
    'Morcano': (False, morcano, (.014, .022, .016), (.24, .012, .010), (.030, .020, .016), (.06, .05, .045), 'Elf', (.15, .15, .17), (.62, .30, .14)),
    'Wuestenelb': (False, wueste, (.50, .34, .17), (.62, .54, .42), (.14, .070, .032), (.8, .7, .6)),
    'Mensch': (False, mensch, (.16, .050, .030), (.50, .46, .38), (.075, .042, .024), (.6, .5, .4), 'Mensch'),
    'Menschenfrau': (True, mensch, (.17, .10, .040), (.56, .52, .44), (.075, .042, .024), (.6, .5, .4), 'Mensch'),
    'Zwerg': (False, zwerg, (.13, .035, .022), (.3, .25, .2), (.080, .044, .024), (.22, .085, .030), 'Mensch'),
    'ErsterGlutwahrer': (False, ersterglutwahrer, (.010, .020, .085), (.008, .014, .055), (.045, .028, .018), (.8, .8, .8), 'Elf', STAHL, (.86, .56, .19)),
    'Zaehlmeister': (False, zaehlmeister, (.088, .092, .100), (.72, .71, .67), (.016, .015, .016), (.8, .8, .8), 'Elf', (.62, .63, .66), (.60, .42, .18)),
    'Flammentaenzerin': (True, flammentaenzerin, (.170, .010, .012), (.060, .008, .016), (.060, .022, .014), (.8, .8, .8), 'Elf', STAHL, (.86, .54, .17)),
}
def farben(n): k = KLASSEN[n]; return (*k[2:6], *(k[7:9] if len(k) > 7 else (STAHL, GOLDTON)))
def baue(name):
    k = KLASSEN[name]; s = Figur(k[0], k[6] if len(k) > 6 else 'Elf'); k[1](s); return s, s.mesh('Kleidung')
