"""Bausätze für Akt VI „Die Stillen“: N_ Mornosto, die brennende Dunkelfeste (Jahr 2152), O_ die Stollen und die Schlundpforte (Jahr 2160).
Gleiche Maße und Namen wie die M_-Teile in messer.py: Hallen.cs tauscht die Teile nach Gebiet aus. Auf der Traufe der N_-Wände (Höhe 4.46) stehen Schützen.
blender -b --factory-startup -P stille.py [-- [Ziel ORDNER] [Bild [N_|O_|Teilname] | Szene N_|O_]]
(Ziel: Ausgabeordner statt des Bausatzes, Bild: Vorschau nach /tmp/stille_<Name>.png, Szene: Raum aus den Teilen nach /tmp/stille_szene_<Satz>.png)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hallen as H, messer as S
from hallen import *
from ufer import brocken
from feste import platte, tuch
from messer import lanze, scheibe, bogen, ring, quader, leiste, laterne, kerze, weich, schale
H.MATS.update({'Basalt': (.030, .032, .040), 'Schlacke': (.10, .035, .018), 'Aschegrund': (.20, .19, .185), 'Tiefenfels': (.17, .215, .275), 'Tiefenboden': (.12, .145, .18), 'Stollenholz': (.23, .215, .20), 'Banner': (.30, .025, .02), 'Pfuetze': (.02, .03, .045), 'Rinde': (.11, .085, .065)})
grad = math.degrees

# ---------------------------------------------------------------- Werkzeug: Flächen mit Löchern, Fugen, Schrift, Schmelze
def karten(Q, mat, mx=None, hin=(0, -1, 0)):
    """Viele einzelne Vielecke in einem Netz, alle nach `hin` gewandt."""
    bm = bmesh.new(); hin = Vector(hin)
    for q in Q:
        f = bm.faces.new([bm.verts.new(p) for p in q]); f.normal_update()
        if f.normal.dot(hin) < 0: f.normal_flip()
    return ab(bm, mat, mx)
def keile(L, mat, mx=None):
    """Mehrere Keilkörper aus Ringen gleicher Punktzahl, geschlossen."""
    bm = bmesh.new()
    for R in L:
        V = [[bm.verts.new(p) for p in r] for r in R]; n = len(V[0])
        for a, b in zip(V, V[1:]): [bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])) for k in range(n)]
        bm.faces.new(V[0]); bm.faces.new(V[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return ab(bm, mat, mx)
def umriss(cx, zb, w, h0, h1, n=6):
    """Spitzbogen als Höhenstufen (z, links, rechts), von unten nach oben."""
    return [(zb + z, cx + x, cx - x) for x, z in spitzbogen(w, h0, h1, n)[:n + 2]]
def weite(u, z):
    """Loch auf Höhe z: (links, rechts) oder None."""
    for (z0, a0, b0), (z1, a1, b1) in zip(u, u[1:]):
        if z0 <= z <= z1 and z1 > z0: t = (z - z0) / (z1 - z0); return a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
def lochfeld(xa, xb, za, zo, u, y, tief, mat, hinten):
    """Rechteck der Wand mit einem Loch: Leibung bis y+tief, dahinter die Fläche `hinten`."""
    Q = [((xa, y, za), (xb, y, za), (xb, y, u[0][0]), (xa, y, u[0][0]))] if u[0][0] > za + .001 else []; Q.append(((xa, y, u[-1][0]), (xb, y, u[-1][0]), (xb, y, zo), (xa, y, zo)))
    for (z0, a0, b0), (z1, a1, b1) in zip(u, u[1:]): Q += [((xa, y, z0), (a0, y, z0), (a1, y, z1), (xa, y, z1)), ((b0, y, z0), (xb, y, z0), (xb, y, z1), (b1, y, z1))]
    karten(Q, mat); P = [(a, z) for z, a, b in u] + [(b, z) for z, a, b in u[::-1]]; P = [p for i, p in enumerate(P) if i == 0 or (Vector(p) - Vector(P[i - 1])).length > .002]; n = len(P); bm = bmesh.new(); mitte = Vector((sum(p[0] for p in P) / n, y, sum(p[1] for p in P) / n))
    for i in range(n):
        (x0, z0), (x1, z1) = P[i], P[(i + 1) % n]; f = bm.faces.new([bm.verts.new(p) for p in ((x0, y, z0), (x1, y, z1), (x1, y + tief, z1), (x0, y + tief, z0))]); f.normal_update()
        if f.normal.dot(mitte - f.calc_center_median()) < 0: f.normal_flip()
    ab(bm, mat); karten([[(x, y + tief, z) for x, z in P]], hinten) if hinten else None
def fugen(saat, xa, xb, za, zo, y, loecher=(), lage=.56, mat='Silber', d=.011):
    """Feine Silberfugen auf glattem Stein, Löcher bleiben frei."""
    r = random.Random(saat); Q = []; n = max(1, round((zo - za) / lage)); dz = (zo - za) / n
    def frei(z, a, b):
        L = [(a, b)]
        for u in loecher:
            for q in (weite(u, z),):
                if q: L = [s for x0, x1 in L for s in ((x0, min(x1, q[0] - .07)), (max(x0, q[1] + .07), x1)) if s[1] - s[0] > .05]
        return L
    for k in range(n + 1):
        z = za + k * dz
        if 0 < k < n: Q += [((a, y, z - d), (b, y, z - d), (b, y, z + d), (a, y, z + d)) for a, b in frei(z, xa, xb)]
        if k < n:
            x = xa + (.35 if k % 2 else .7) * r.uniform(.8, 1.2)
            while x < xb - .2:
                if all(any(a <= x <= b for a, b in frei(q, xa, xb)) for q in (z + .02, z + dz / 2, z + dz - .02)): Q.append(((x - d * .8, y, z), (x + d * .8, y, z), (x + d * .8, y, z + dz), (x - d * .8, y, z + dz)))
                x += r.uniform(.55, .95)
    if Q: karten(Q, mat)
def schrift(r, x0, x1, z, h, y):
    """Eine gemeißelte Namenszeile: Stäbe, Bögen, Häkchen darüber, in zwei Wörtern."""
    Q = []; x = x0; luecke = x0 + (x1 - x0) * r.uniform(.42, .6); d = h * .085
    def strich(a, b, c, e, w): n = Vector((e - b, a - c)).normalized() * w; Q.append(((a - n.x, y, b - n.y), (c - n.x, y, e - n.y), (c + n.x, y, e + n.y), (a + n.x, y, b + n.y)))
    while x < x1 - h * .5:
        o = r.choice((0, 0, .45)) * h; u = r.choice((0, 0, .35)) * h; strich(x, z - u, x, z + h * .7 + o, d); w = h * r.uniform(.42, .6); art = r.randrange(3)
        if art < 2: strich(x, z + h * .66, x + w, z + h * .36, d); strich(x + w, z + h * .36, x + w * .35, z + h * .02, d * .9)
        else: strich(x, z + h * .1, x + w, z + h * .6, d)
        if r.random() < .3: strich(x + w * .3, z + h * .98, x + w * .75, z + h * 1.14, d * .8)
        x += w + h * .38
        if luecke and x > luecke: x += h * .6; luecke = None
    return Q
def riss(P, b, y=0., mx=None, saat=0, aeste=1):
    """Gezackter Riss mit Restglut: breiter Schlackenrand, innen ein heller Faden. P in (x, z)."""
    r = random.Random(saat); S_, G_ = [], []
    def zug(P, b, tiefe):
        W = []; P = [Vector((p[0], p[1], 0)) for p in P]
        for a, c in zip(P, P[1:]):
            q = Vector((-(c - a).y, (c - a).x, 0)).normalized(); W += [a, a.lerp(c, .5) + q * r.uniform(-.5, .5) * (c - a).length * .38]
        W.append(P[-1]); n = len(W); V = []
        for i, p in enumerate(W): q = W[min(i + 1, n - 1)] - W[max(i - 1, 0)]; q = Vector((-q.y, q.x, 0)).normalized(); w = b * (sin(pi * (.10 + .88 * i / (n - 1))) ** .7) * r.uniform(.6, 1.2); V.append((p - q * w, p + q * w, p - q * w * .20, p + q * w * .20))
        for a, c in zip(V, V[1:]): S_.append([(p.x, y, p.y) for p in (a[0], a[1], c[1], c[0])]); G_.append([(p.x, y - .006, p.y) for p in (a[2], a[3], c[3], c[2])])
        if tiefe:
            for _ in range(aeste): i = r.randrange(1, n - 1); q = Vector((r.choice((-1, 1)) * r.uniform(.15, .30), r.uniform(-.1, .32), 0)); zug([W[i], W[i] + q, W[i] + q * 1.7 + Vector((0, .1, 0))], b * .55, 0)
    zug(P, b, 1); karten(S_, 'Schlacke', mx); karten(G_, 'Glut', mx)
def schmelze(xa, xb, y, z, L, saat, mat='Basalt', mx=None, spitze='Schlacke', n=12):
    """Geschmolzene Kante: der Stein ist in Zungen herabgelaufen, die Spitzen glühen noch."""
    r = random.Random(saat); bm = bmesh.new(); V = []; hell = []
    for i in range(n + 1): x = xa + (xb - xa) * i / n; l = L * (.18 + .82 * r.random() ** 1.6) * (.35 if i in (0, n) else 1); d = .035 + .05 * l / L; V.append([bm.verts.new(p) for p in ((x, y + .05, z + .02), (x, y - d * .8, z - .02), (x, y - d, z - l * .5), (x, y - d * .75, z - l * .9), (x, y + .02, z - l))]); hell.append((x, l, d))
    for a, c in zip(V, V[1:]): [bm.faces.new((a[k], a[k + 1], c[k + 1], c[k])) for k in range(4)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    if sum(f.normal.y for f in bm.faces) > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    ab(bm, mat, mx, True); m = mx or Matrix()
    for x, l, d in hell:
        if l > L * .5: dreh([(0, -.05), (.030, -.01), (.026, .05), (0, .13)], 5, spitze, m @ M(x, y - d * .72, z - l * .93))
def aschehaufen(b, t, h, mx, saat, mat='Aschegrund', n=6):
    """Flache Wehe aus Asche oder Geröll."""
    bm = bmesh.new(); r = random.Random(saat); mitte = bm.verts.new((r.uniform(-.1, .1) * b, 0, h)); R = []
    for k, (q, hh) in enumerate(((.5, .66), (1, 0))): R.append([bm.verts.new((b * q * cos(a) * r.uniform(.8, 1.1), t * q * sin(a) * r.uniform(.8, 1.1), h * hh * r.uniform(.8, 1.2) - (.02 if k else 0))) for a in [i / (n + 4) * 2 * pi for i in range(n + 4)]])
    for i in range(n + 4): bm.faces.new((mitte, R[0][i], R[0][(i + 1) % (n + 4)])); bm.faces.new((R[0][i], R[1][i], R[1][(i + 1) % (n + 4)], R[0][(i + 1) % (n + 4)]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return ab(bm, mat, mx, True)
def splitter(r, mat, mx, saat=0):
    """Kantiger Bruchstein aus wenigen Flächen."""
    q = random.Random(saat); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x * q.uniform(.7, 1.3), v.co.y * q.uniform(.7, 1.2), v.co.z * q.uniform(.5, 1.0)))
    bmesh.ops.dissolve_limit(bm, angle_limit=radians(24), verts=bm.verts, edges=bm.edges); return ab(bm, mat, mx)
def bohle(a, b, w, d, mat='Stollenholz', saat=0, rau=.012, mx=None):
    """Vierkantbalken von a nach b, grob behauen; w quer (in x, bei liegenden Balken senkrecht), d in der Tiefe."""
    q = random.Random(saat); a, b = Vector(a), Vector(b); l = (b - a).normalized(); tief = Vector((0, 1, 0)) if abs(l.y) < .8 else Vector((0, 0, 1)); quer = l.cross(tief).normalized(); tief = quer.cross(l).normalized()
    R = [[a.lerp(b, t) + quer * (s * w / 2 + q.uniform(-rau, rau)) + tief * (v * d / 2 + q.uniform(-rau, rau)) for s, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t in (0, .36, .7, 1)]; return keile([R], mat, mx)
def schild(mx, mat='Basalt', rand='Silber', zeichen='Silber', w=.30, h=.62):
    """Blattförmiger Elbenschild, Schauseite nach -Y, Mitte im Ursprung."""
    P = [(w * sin(pi * t) ** .75 * (1.12 - .3 * t) * s, h * (.5 - t)) for s, T in ((1, [i / 6 for i in range(6)]), (-1, [1 - i / 6 for i in range(6)])) for t in T]; bm = bmesh.new()
    A = [bm.verts.new((x, 0, z)) for x, z in P]; I = [bm.verts.new((x * .5, -.055, z * .55)) for x, z in P]; n = len(P); [bm.faces.new((A[i], A[(i + 1) % n], I[(i + 1) % n], I[i])) for i in range(n)]; bm.faces.new(I); bm.faces.new([bm.verts.new((x, .012, z)) for x, z in P[::-1]])
    bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.y > 0 and f.calc_center_median().y < .005]; ab(bm, mat, mx, True); rohr([(x, 0, z) for x, z in P + P[:1]], .016, rand, 4, mx); lanze(h * .62, w * .16, zeichen, mx @ M(0, -.058, -h * .33), .010, 0, 4)
def zeichen(mx, g=1., mat='Asche'):
    """Zeichen der Stillen: ein aufrechtes Blatt, quer darüber ein geschlossener Mund."""
    lanze(.70 * g, .085 * g, mat, mx @ M(0, 0, -.35 * g), .008, 0, 4); [lanze(.30 * g, .030 * g, mat, mx @ M(s * .06 * g, -.004, .03 * g, 0, 0, s * 98), .007, 0, 3) for s in (-1, 1)]
def brandsaum(b, z, y, saat, mx=None):
    """Angesengter Saum eines Tuchs: Glutpunkte und Kohlefetzen."""
    r = random.Random(saat); m = mx or Matrix(); [lanze(r.uniform(.12, .24), .045, 'Kohle', m @ M(-b / 2 + b * (k + .5) / 6, y - .01, z + r.uniform(-.02, .14), 0, 0, 180 + r.uniform(-14, 14)), .006, 0, 3) for k in range(6)]; [fels(.020, 'Glut', m @ M(-b / 2 + b * (k + .5) / 4, y - .035, z + r.uniform(.02, .12)), 1, .3, k) for k in range(4)]
def glied(m, g, d=.013, mat='Eisen'): return rohr([m @ Vector((g * .34 * cos(a), 0, g * .62 * sin(a))) for a in [i / 6 * 2 * pi + .52 for i in range(7)]], d, mat, 3)
def kette(P, g=.19, d=.014, mat='Eisen'):
    """Kette aus flachen Gliedern entlang der Punkte P."""
    P = [Vector(p) for p in P]; L = [0]; [L.append(L[-1] + (b - a).length) for a, b in zip(P, P[1:])]; n = max(1, round(L[-1] / g))
    for k in range(n):
        s = (k + .5) / n * L[-1]; i = max(j for j in range(len(P) - 1) if L[j] <= s); l = (P[i + 1] - P[i]).normalized(); p = P[i] + l * (s - L[i]); glied(Matrix.Translation(p) @ l.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ M(0, 0, 0, 45 + 90 * (k % 2)), L[-1] / n * 1.02, d, mat)

# ---------------------------------------------------------------- N_: schwarzer Basalt, Silberfugen, Blattzinnen, Restglut
WY = .10 # Vorderkante der Mauer
def grat(x, y0, y1, z0, z1, b, mat='Basalt'):
    """Strebe mit scharfem Grat, läuft oben spitz in die Mauer."""
    keile([[[(x - b, y1, z0), (x, y0, z0), (x + b, y1, z0)], [(x - b * .8, y1, lerp(z0, z1, .72)), (x, y0 + (y1 - y0) * .25, lerp(z0, z1, .72)), (x + b * .8, y1, lerp(z0, z1, .72))], [(x - .004, y1, z1), (x, y1 - .006, z1), (x + .004, y1, z1)]]], mat)
def blattzinnen(z, y, weg=(), zahl=4, h=.42, b=.145):
    for k in range(zahl):
        if k in weg: continue
        x = -1 + (k + .5) * 2 / zahl; lanze(h, b, 'Basalt', M(x, y, z - .10), .055, -.10, 5); lanze(h * .62, b * .22, 'Silber', M(x, y - .058, z + .015), .008, -.10, 3)
def festung(saat, loecher=(), hinten=(), tief=.18, weg=(), feld=True):
    """Wand der Dunkelfeste: Sockel, glatte Quader mit Silberfugen, Traufe zum Begehen, Blattzinnen. Löcher teilen die Breite gleichmäßig."""
    leiste(.70, .30, .23, 0, 'Basalt'); leiste(.58, .10, .25, .30, 'Basalt'); n = max(1, len(loecher))
    if loecher: [lochfeld(-1 + 2 * k / n, -1 + 2 * (k + 1) / n, .38, 4.28, u, WY, tief, 'Basalt', hinten[k]) for k, u in enumerate(loecher)]
    else: karten([((-1, WY, .38), (1, WY, .38), (1, WY, 4.28), (-1, WY, 4.28))], 'Basalt')
    [karten([((s, WY, .1), (s, .62, .1), (s, .62, 4.3), (s, WY, 4.3))], 'Basalt', None, (s, 0, 0)) for s in (-1, 1)]; karten([((-1, .62, 0), (1, .62, 0), (1, .62, 4.3), (-1, .62, 4.3))], 'Basalt', None, (0, 1, 0))
    if feld: fugen(saat, -1, 1, .42, 3.86, WY - .008, loecher)
    leiste(.62, .12, .27, 3.86, 'Basalt'); leiste(.98, .20, .20, 4.26, 'Basalt'); quader(2.0, .014, .028, 'Silber', M(0, -.294, 4.40)); [lanze(.40, .075, 'Basalt', M(-.80 + k * .4, .0, 4.27, 0, 0, 180), .05, -.12, 4) for k in range(5)]
    [grat(x, -.08, WY, .38, 3.9, .085) for x in (-.957, .957)]; blattzinnen(4.36, -.23, weg)
def lanzette(u, y=WY, r=.035, silber=True):
    P = [(a, z) for z, a, b in u] + [(b, z) for z, a, b in u[::-1][1:]]; rohr([(x, y - .01, z) for x, z in P], r, 'Basalt', 5)
    if silber: rohr([(x, y - .045, z) for x, z in P], r * .36, 'Silber', 4)
def N_WandA(): # zwei hohe Lanzetten, hinter einer brennt es
    U = [umriss(x, 1.25, .175, 1.75, 2.42, 5) for x in (-.5, .5)]; festung(61, U, ('Leere', 'Fenster')); [lanzette(u) for u in U]; [rohr([(x, WY + .10, 1.25), (x, WY + .10, 3.6)], .014, 'Silber', 4) for x in (-.5, .5)]
    [quader(.50, .16, .07, 'Basalt', M(x, .05, 1.17)) for x in (-.5, .5)]
def N_WandB(): # langes Banner zwischen zwei Graten, der Saum hat gebrannt
    festung(62); [grat(s * .62, -.06, WY, .38, 3.7, .06) for s in (-1, 1)]; rohr([(-.50, -.10, 3.66), (0, -.14, 3.74), (.50, -.10, 3.66)], .026, 'Silber', 5); tuch(.84, 2.5, 'Banner', M(0, -.05, 3.68), .20, 3, 4.1); zeichen(M(0, -.185, 2.75), 1.05); brandsaum(.66, 1.46, -.19, 8); [dreh([(0, -.05), (.04, 0), (0, .10)], 5, 'Silber', M(s * .52, -.10, 3.66)) for s in (-1, 1)]
def namen(r, x0, x1, zo, zeilen, abstand, h, y, mat='Leere', leer=()):
    Q = []
    for k in range(zeilen):
        if k in leer: continue
        b = (x1 - x0) * r.uniform(.66, 1); m = (x0 + x1) / 2; Q += schrift(r, m - b / 2, m + b / 2, zo - (k + 1) * abstand + (abstand - h) / 2, h, y)
    karten(Q, mat)
def N_WandNische(): # Nische mit der Namenstafel, davor eine Kerze in der Asche
    u = umriss(0, .92, .56, 1.55, 2.55, 7); festung(63, [u], ('Basalt',), .30); lanzette(u, WY, .055); v = umriss(0, 1.02, .43, 1.45, 2.22, 6); P = [(a, z) for z, a, b in v] + [(b, z) for z, a, b in v[::-1][1:]]
    keile([[[(x, y, z) for x, z in P] for y in (.36, .29)]], 'Quader'); rohr([(x, .285, z) for x, z in P], .014, 'Silber', 4); namen(random.Random(41), -.36, .36, 2.62, 8, .185, .095, .280); zeichen(M(0, .275, 2.86), .42, 'Basalt')
    quader(1.30, .34, .10, 'Basalt', M(0, .08, .82)); aschehaufen(.26, .10, .05, M(-.2, .04, .92), 4); kerze(.24, .02, .92, .15); kerze(.33, .06, .92, .09)
def N_WandBruch(): # Drachenfeuer hat die Mauer aufgeschmolzen
    r = random.Random(64); u = [(.62, -.10, .08), (.85, -.34, .22), (1.25, -.26, .44), (1.6, -.52, .36), (2.05, -.44, .58), (2.5, -.62, .46), (2.9, -.40, .55), (3.25, -.30, .22), (3.5, -.02, .10)]; festung(64, [u], (None,), .20, (1, 2))
    [splitter(r.uniform(.20, .34), 'Schlacke', M(r.uniform(-.42, .42), .46, z, r.uniform(0, 360)), k) for k, z in enumerate((.8, 1.1, 1.4, 1.7, 2.0, 2.3, 2.6, 2.9, 3.2))]; karten([((-.7, .50, .5), (.7, .50, .5), (.7, .50, 3.6), (-.7, .50, 3.6))], 'Schlacke'); [fels(r.uniform(.06, .11), 'Glut', M(r.uniform(-.3, .35), .25, r.uniform(1.0, 2.9)), 1, .5, k) for k in range(6)]
    schmelze(-.42, .52, .02, 3.42, .62, 5, n=10); schmelze(-.55, .62, -.27, 4.38, .50, 6); schmelze(-.30, .38, .04, 1.0, .5, 7, n=7); riss([(.42, 1.3), (.60, .95), (.52, .62), (.70, .42)], .035, WY - .016, None, 4); riss([(-.5, 2.5), (-.68, 2.9), (-.60, 3.3), (-.74, 3.7)], .035, WY - .016, None, 6)
    aschehaufen(.75, .30, .16, M(.05, -.12, 0), 6); [splitter(r.uniform(.07, .15), 'Basalt', M(r.uniform(-.8, .8), r.uniform(-.32, -.05), .06, r.uniform(0, 360)), k + 20) for k in range(6)]
def N_WandNiedrig(): # Brüstung zur Kamera hin: niedrige Blattzinnen
    leiste(.50, .30, .27, 0, 'Basalt'); leiste(.40, .10, .27, .42, 'Basalt'); quader(2.0, .30, .14, 'Basalt', M(0, .27, .29)); quader(2.0, .012, .024, 'Silber', M(0, .066, .46)); [(lanze(.52, .19, 'Basalt', M(-.75 + k * .5, .27, .46), .075, 0, 5), lanze(.30, .035, 'Silber', M(-.75 + k * .5, .19, .60), .008, .0, 3)) for k in range(4)]
def steinboden(saat, felder, r=None):
    """Große Platten aus verbranntem Stein auf dunklem Grund."""
    q = random.Random(saat); quader(2.02, 2.02, .05, 'Basalt', M(0, 0, -.085)); [quader(w - .020, d - .020, .08, 'Aschegrund', M(x, y, -.08 + q.uniform(-.006, .005), 0, q.uniform(-.35, .35), q.uniform(-.35, .35))) for x, y, w, d in felder]
def N_BodenA(): steinboden(1, [(-.34, 0, 1.32, 2), (.66, -.5, .68, 1), (.66, .5, .68, 1)])
def N_BodenB(): steinboden(2, [(-.5, -.5, 1, 1), (.5, -.5, 1, 1), (0, .5, 2, 1)])
def N_BodenC(): steinboden(3, [(0, -.62, 2, .76), (-.5, .38, 1, 1.24), (.5, .38, 1, 1.24)])
def flach(P, b, saat, z=.004): riss(P, b, 0, Matrix.Translation((0, 0, z)) @ Matrix.Rotation(-pi / 2, 4, 'X'), saat)
def N_BodenD(): steinboden(4, [(-.5, -.5, 1, 1), (.5, 0, 1, 2), (-.5, .5, 1, 1)]); flach([(-.75, -.6), (-.25, -.2), (.05, .15), (.55, .3), (.8, .72)], .055, 9); r = random.Random(3); [splitter(r.uniform(.03, .07), 'Basalt', M(r.uniform(-.8, .8), r.uniform(-.8, .8), .01), k) for k in range(5)]
def N_BodenSiegel(): # siebenzackiger Stern aus Silber im Basaltring, das Feuer hat ihn gesprengt
    keile([[[(r * cos(a), r * sin(a), z) for r, z in ((2.94, -.10), (2.94, .045), (2.90, .068), (2.62, .068), (2.58, .045), (2.58, -.10))] for a in (w, w + pi / 21)] for w in [k * pi / 21 for k in range(42)]], 'Basalt')
    ring(2.76, .062, .022, 'Silber', 42, 4); ring(1.12, .030, .05, 'Basalt', 40, 5); ring(1.12, .075, .016, 'Silber', 40, 4); E = [(2.60 * cos(pi / 2 + k * 2 * pi / 7), 2.60 * sin(pi / 2 + k * 2 * pi / 7)) for k in range(7)]
    for k in range(7):
        a, b = Vector(E[k]), Vector(E[(k + 3) % 7]); q = Vector((-(b - a).y, (b - a).x)).normalized() * .034; karten([[(p.x, p.y, .058 + .002 * (k % 3)) for p in (a - q, b - q, b + q, a + q)]], 'Silber', None, (0, 0, 1)); lanze(.86, .13, 'Basalt', M(0, 0, .055, k * 360 / 7) @ M(0, 1.72, 0, 0, -90), .035, 0, 5); dreh([(.10, 0), (.085, .05), (0, .065)], 7, 'Silber', M(2.76 * cos(pi / 2 + k * 2 * pi / 7), 2.76 * sin(pi / 2 + k * 2 * pi / 7), .045))
    flach([(-2.7, -1.0), (-2.0, -.85), (-1.5, -1.2), (-1.15, -.7)], .06, 12, .074); flach([(2.3, 1.7), (1.9, 1.2), (1.3, 1.1), (1.0, .6)], .055, 14, .074)
def N_Pfeiler(): # Bündel aus scharfen Graten, oben ein Kelch aus vier Klingen
    dreh([(.46, 0), (.46, .16), (.38, .24), (.36, .44), (.29, .52)], 8, 'Basalt'); dreh([(.27, .5), (.22, 1.4), (.19, 3.2), (.23, 3.85), (.30, 4.05)], 16, 'Basalt', None, .20, 4); ring(.265, .56, .022, 'Silber', 16, 4); ring(.245, 3.80, .026, 'Silber', 16, 4)
    for k in range(4): lanze(1.62, .20, 'Basalt', M(0, 0, 3.80, k * 90) @ M(0, .20, 0, 0, -9), .055, .16, 6); lanze(1.15, .040, 'Silber', M(0, 0, 3.98, k * 90) @ M(0, .27, 0, 0, -9), .010, .16, 4)
    lanze(1.55, .11, 'Basalt', M(0, 0, 3.88), .07, 0, 5); rohr([(-.36, -.28, 3.52), (.36, -.28, 3.52)], .022, 'Silber', 5); rohr([(0, -.12, 3.52), (0, -.30, 3.52)], .020, 'Silber', 4); tuch(.62, 2.1, 'Banner', M(0, -.24, 3.52), .16, 2, 7.7); zeichen(M(0, -.36, 2.75), .72)
def N_PfeilerBruch(): # der Schaft ist durchgeschmolzen, die Bruchfläche glüht
    dreh([(.46, 0), (.46, .16), (.38, .24), (.36, .44), (.29, .52)], 8, 'Basalt'); ring(.265, .56, .022, 'Silber', 16, 4)
    bm = bmesh.new(); R = [[bm.verts.new((r * (1 + .2 * cos(4 * a)) * cos(a), r * (1 + .2 * cos(4 * a)) * sin(a), z if z < 1 else z + .22 * cos(a - .8) + .05 * (i % 3))) for i, a in enumerate([i / 16 * 2 * pi for i in range(16)])] for r, z in ((.27, .5), (.235, 1.12))]; [bm.faces.new((R[0][i], R[0][(i + 1) % 16], R[1][(i + 1) % 16], R[1][i])) for i in range(16)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, 'Basalt', None, True)
    splitter(.20, 'Schlacke', M(.02, .02, 1.14, 0, -10, 14), 5); [fels(.05, 'Glut', M(.10 * cos(k * 2.1), .10 * sin(k * 2.1), 1.24), 1, .4, k) for k in range(3)]; schmelze(-.17, .17, -.22, 1.06, .42, 8, n=5); schmelze(-.16, .16, -.22, 1.10, .5, 9, mx=M(rz=100), n=5)
    dreh([(.20, 0), (.19, .55), (.22, 1.0)], 12, 'Basalt', M(-.10, .72, .19, -76, 90), .2, 4); ring(.22, .82, .022, 'Silber', 14, 4, M(-.10, .72, .19, -76, 90)); aschehaufen(.40, .34, .07, M(.45, -.35, 0), 8); r = random.Random(6); [splitter(r.uniform(.07, .14), 'Basalt', M(r.uniform(.3, .8), r.uniform(-.6, .2), .05, k * 50), k) for k in range(4)]
def N_Saeule(): # schwarze Nadel mit einer Laterne, eine der wenigen, die noch jemand entzündet hat
    dreh([(.26, 0), (.26, .12), (.17, .20), (.14, .40)], 8, 'Basalt'); dreh([(.12, .36), (.10, 1.6), (.075, 2.75), (0, 3.34)], 8, 'Basalt', None, .16, 4); ring(.125, .46, .016, 'Silber', 12, 4); rohr([(0, -.04, 2.62), (.06, -.26, 3.02), (.14, -.52, 3.10), (.17, -.64, 2.96)], lambda t: .034 * (1.2 - .5 * t), 'Eisen', 6)
    [lanze(.72, .085, 'Basalt', M(0, 0, .40, k * 90 + 45) @ M(0, .10, 0, 0, -4), .03, .04, 4) for k in range(4)]; lanze(.42, .05, 'Silber', M(.08, -.30, 2.66, 14), .010, -.1, 4); laterne(M(.17, -.64, 2.40, 0, 0, 0, 1.2), 5)
def N_Feuerbecken(): # Wachfeuer: Eisenschale zwischen drei Klingen aus Basalt
    schale(1.12, .40, 'Eisen', 14); dreh([(.30, 0), (.30, .07), (.10, .15), (.06, .5), (.10, .86)], 8, 'Basalt'); [(lanze(1.12, .10, 'Basalt', M(0, 0, .06, k * 120) @ M(0, .22, 0, 0, -10), .03, .10, 5), lanze(.55, .026, 'Silber', M(0, 0, .34, k * 120) @ M(0, .315, 0, 0, -11), .008, .10, 3)) for k in range(3)]; ring(.405, 1.11, .014, 'Silber', 18, 4)
    [fels(.075 + .012 * (k % 3), 'Glut' if k % 3 else 'Kohle', M(.18 * cos(k * 2.4) * (k > 0), .18 * sin(k * 2.4) * (k > 0), 1.04), 1, .4, k) for k in range(7)]
def N_Bogentor(): # hoher Spitzbogen zwischen zwei Strebepfeilern, darüber der Wehrgang
    for s in (-1, 1):
        stein(.66, .80, .36, 'Basalt', M(s * 2.30, 0, 0), .04, .004); quader(.50, .60, 2.65, 'Basalt', M(s * 2.36, 0, .34)); grat(s * 2.36, -.46, -.30, .36, 4.2, .14); fugen(70 + s, s * 2.36 - .25, s * 2.36 + .25, .36, 2.95, -.308); dreh([(.17, .34), (.10, .48), (.09, 2.2), (.18, 2.52)], 6, 'Basalt', M(s * 2.06, -.20, 0))
        lanze(1.55, .20, 'Basalt', M(s * 2.36, 0, 3.55), .08, 0, 6); lanze(1.0, .04, 'Silber', M(s * 2.36, -.09, 3.80), .010, 0, 4)
    for r, y, m in ((.17, 0, 'Basalt'), (.07, -.24, 'Basalt'), (.07, .24, 'Basalt'), (.022, -.31, 'Silber')): rohr([(x, y, z + .3) for x, z in spitzbogen(2.06, 2.3, 4.25, 12)], r, m, 6 if r > .03 else 4)
    rohr([(-2.45, 0, 4.42), (0, 0, 4.66), (2.45, 0, 4.42)], .11, 'Basalt', 6); [lanze(.54, .13, 'Basalt', M(-1.68 + k * .42, 0, 4.46 + .18 * (1 - abs(k - 4) / 4)), .04, 0, 4) for k in range(9)]
    schmelze(.35, 1.75, -.10, 4.50, .55, 14, n=9); rohr([(0, -.05, 4.5), (0, -.05, 4.14)], .012, 'Silber', 4); laterne(M(0, -.05, 3.52, 0, 0, 0, 1.2), 6)
def halbtuer(w, h0, h1, d, mat, mx, seite, n=12):
    """Ein Flügel mit halbem Spitzbogen, Angel im Ursprung, reicht nach innen bis zur Mitte."""
    P = [(0, 0)] + [(seite * (w + x), z) for x, z in spitzbogen(w, h0, h1, n)[1:n + 2]] + [(seite * w, 0)]; P = [p for i, p in enumerate(P) if i == 0 or p != P[i - 1]]; keile([[[(x, y, z) for x, z in P] for y in (0, d)]], mat, mx); return P
def N_Siegeltuer(): # schweres schwarzes Doppeltor, auf der Fuge ein geschlossenes Blatt mit sieben Glutpunkten
    for s in (-1, 1):
        halbtuer(1.82, 2.5, 4.55, .20, 'Basalt', M(s * 1.82, 0, 0), -s, 14)
        for x, z0, h in ((1.45, .42, 1.95), (1.05, .42, 2.75)): P = [(s * x + a, -.012, z0 + z) for a, z in spitzbogen(.15, h * .82, h, 4)]; rohr(P + P[:1], .022, 'Eisen', 4)
        for z in (.26, 2.0): rohr([(s * 1.78, -.02, z), (s * 1.0, -.045, z + .06), (s * .16, -.03, z)], lambda t: .055 * (1.1 - .5 * t), 'Eisen', 5); [dreh([(.045, 0), (.03, .03), (0, .04)], 5, 'Eisen', M(s * x, -.045, z + .03, 0, 90)) for x in (1.6, 1.25, .9, .55)]
        rohr(weich([(s * .02, -.02, .75), (s * .30, -.035, 1.45), (s * .50, -.04, 2.25), (s * .34, -.035, 3.05), (s * .02, -.02, 3.95)]), .034, 'Silber', 5); rohr([(s * .46, -.03, 2.25), (s * .20, -.045, 2.12), (s * .02, -.05, 2.09)], .022, 'Silber', 4)
    bogen(1.75, 2.46, 4.44, .050, 'Eisen', M(0, -.01, 0), 5, 12); rohr([(0, -.02, .03), (0, -.02, 4.45)], .026, 'Silber', 5)
    for x, z in ((0, .72), (.40, 1.72), (-.40, 1.72), (.45, 2.72), (-.45, 2.72), (.0, 2.09), (0, 3.98)): dreh([(0, 0), (.085, 0), (.05, .045), (0, .06)], 7, 'Glut', M(x, -.045, z, 0, 90))
def nadelturm(x, y, r, h, ecken=8):
    m = M(x, y, 0); dreh([(r * 1.3, 0), (r * 1.3, .3), (r * 1.05, .5), (r, .7), (r * .86, h * .74), (r * 1.12, h * .80), (r * 1.12, h * .85)], ecken, 'Basalt', m); ring(r * 1.10, h * .85, .022, 'Silber', ecken, 4, m); dreh([(r * .72, h * .84), (r * .62, h * .90), (0, h * 1.10)], ecken, 'Basalt', m); [lanze(h * .11, r * .32, 'Basalt', M(x, y, h * .84, k * 360 / 6) @ M(0, r * .95, 0, 0, -6), .03, .1, 4) for k in range(6)]
def tafel(x0, x1, z0, z1, y, r, zeilen, spalten=1, leer=()):
    """Namenstafel aus hellerem Stein im Silberrahmen; `leer` ist die Zeile, auf die noch niemand geschrieben hat."""
    quader(x1 - x0, .10, z1 - z0, 'Quader', M((x0 + x1) / 2, y + .05, z0)); rohr([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), (x0, y, z0)], .030, 'Silber', 4); a = (z1 - z0 - .16) / zeilen; b = (x1 - x0) / spalten; [namen(r, x0 + b * k + .11, x0 + b * (k + 1) - .11, z1 - .08, zeilen, a, a * .56, y - .006, 'Leere', leer if k == spalten - 1 else ()) for k in range(spalten)]
    for k in leer: z = z1 - .08 - (k + 1) * a; quader(x1 - x0 - .16, .012, a * .86, 'Marmor', M((x0 + x1) / 2, y - .004, z + a * .07)); rohr([(x0 + .08, y - .012, z + a * .04), (x1 - .08, y - .012, z + a * .04)], .010, 'Silber', 4)
def N_Siegelring(): # Portal des Bergfrieds, darüber und daneben einundvierzig Namen, die zweiundvierzigste Zeile ist leer
    r = random.Random(2152); u = umriss(0, .48, 1.05, 2.15, 3.75, 9); lochfeld(-1.50, 1.50, 0, 4.86, u, .06, .62, 'Basalt', None); karten([((-1.3, 1.25, .3), (1.3, 1.25, .3), (1.3, 1.25, 4.3), (-1.3, 1.25, 4.3))], 'Schlacke'); [quader(2.0, 1.36, 4.86, 'Basalt', M(s * 2.50, .86, 0)) for s in (-1, 1)]; quader(3.0, .9, .5, 'Basalt', M(0, .95, 4.36)); quader(2.2, .85, .47, 'Basalt', M(0, .72, 0))
    leiste(1.62, .18, .74, 4.84, 'Basalt', 7.0); quader(7.0, .012, .03, 'Silber', M(0, -.078, 4.96)); quader(4.0, 1.20, 1.85, 'Basalt', M(0, .84, 5.0)); leiste(1.5, .16, .76, 6.80, 'Basalt', 4.2); quader(4.2, .012, .03, 'Silber', M(0, .002, 6.90))
    # Tafeln: links 14, oben 2 x 7, rechts 13 und die leere
    tafel(-3.36, -1.66, .72, 4.62, .06, r, 14); tafel(-1.80, 1.80, 5.10, 6.70, .14, r, 7, 2); tafel(1.66, 3.36, .72, 4.62, .06, r, 14, 1, (13,)); [leiste(.30, .14, .10, .52, 'Basalt', 1.86).data.transform(M(s * 2.51, 0, 0)) for s in (-1, 1)]
    P = [(b if q else a, z) for q in (0, 1) for z, a, b in (u if not q else u[::-1][1:])]
    for g, d, m, y in ((1.05, .10, 'Basalt', 0), (1.17, .085, 'Basalt', -.03), (1.10, .024, 'Silber', -.10)): rohr([(x * g, y, .48 + (z - .48) * (1 + (g - 1) * .5)) for x, z in P], d, m, 6 if d > .03 else 4)
    # Torflügel: der linke steht noch, der rechte ist nach innen aufgesprungen
    for s, w in ((-1, 0), (1, 66)):
        m = M(s * 1.03, .40, .48, -s * w); halbtuer(1.03, 2.15, 3.70, .12, 'Kohle', m, -s, 9); [rohr([m @ Vector(p) for p in ((0, -.02, z), (-s * .5, -.045, z + .05), (-s * .96, -.03, z))], .042, 'Eisen', 5) for z in (.40, 1.45, 2.35)]; lanze(1.5, .10, 'Silber', m @ M(-s * .62, -.03, .72), .012, 0, 5)
    [fels(q, 'Glut', M(x, y, z), 2, .5, k) for k, (x, y, z, q) in enumerate(((.30, 1.0, .64, .26), (.62, .85, .58, .20), (.05, 1.05, .56, .20), (.40, 1.12, 1.05, .18)))]; [splitter(q, 'Schlacke', M(x, y, .5, k * 50), k) for k, (x, y, q) in enumerate(((.55, .62, .16), (.2, .75, .2), (.85, .7, .18), (-.4, .9, .24)))]
    [quader(3.9 - k * .5, .46, .16, 'Basalt', M(0, -.76 + k * .34, k * .16)) for k in range(3)]; [quader(3.9 - k * .5, .010, .022, 'Silber', M(0, -.992 + k * .34, .125 + k * .16)) for k in range(3)]
    for s in (-1, 1): nadelturm(s * 3.80, .30, .345, 6.1); rohr([(s * 3.80 - .30, -.18, 4.32), (s * 3.80 + .30, -.18, 4.32)], .024, 'Silber', 5); tuch(.52, 2.7, 'Banner', M(s * 3.80, -.14, 4.32), .16, 2, s * 3.3); zeichen(M(s * 3.80, -.27, 3.45), .74)
    for k in (-2, -1, 0, 1, 2): lanze(1.0 - .16 * abs(k), .30, 'Basalt', M(k * .78, .40, 6.86), .10, 0, 6); lanze(.62 - .1 * abs(k), .05, 'Silber', M(k * .78, .29, 7.0), .010, 0, 4)
    [lanze(.62, .20, 'Basalt', M(s * x, .22, 4.96), .07, 0, 5) for s in (-1, 1) for x in (2.45, 3.05)]; [grat(s * 1.50, -.20, .06, .4, 4.8, .11) for s in (-1, 1)]
    schmelze(.9, 2.1, .02, 6.92, .85, 21, n=9); schmelze(-3.4, -2.1, -.06, 4.98, .42, 23, n=9); riss([(-1.52, 4.75), (-1.40, 4.3), (-1.55, 3.9), (-1.38, 3.3)], .045, .045, None, 5); riss([(1.62, 5.05), (1.3, 4.72), (1.42, 4.35), (1.22, 4.05)], .045, .045, None, 7)
    aschehaufen(.8, .42, .14, M(2.9, -.35, 0), 3); aschehaufen(.7, .38, .11, M(-2.7, -.38, 0), 5); [splitter(q, 'Basalt', M(x, y, .08, k * 60), k + 9) for k, (x, y, q) in enumerate(((2.5, -.6, .16), (3.3, -.5, .12), (-3.1, -.6, .13), (-2.2, -.7, .09)))]
def N_Glutschrein(): # Signalfeuer: hoher Dreifuß mit Eisenkorb, darin geschichtete Scheite
    for q, h, z in ((1.02, .14, 0), (.76, .12, .14)): dreh([(q, z), (q, z + h - .03), (q - .03, z + h)], 24, 'Basalt')
    ring(.89, .142, .018, 'Silber', 28, 4); dreh([(.30, .26), (.20, .36), (.09, .60), (.07, 1.30), (.16, 1.48)], 8, 'Basalt')
    for k in range(3):
        m = M(0, 0, 0, k * 120 + 60); rohr([m @ Vector(p) for p in weich([(0, .72, .20), (0, .50, .85), (0, .42, 1.45), (0, .60, 2.05), (0, .74, 2.55)])], lambda t: .062 * (1.15 - .35 * t), 'Eisen', 6); lanze(.92, .115, 'Basalt', m @ M(0, .70, 2.36, 0, -4), .035, -.10, 6); lanze(.62, .030, 'Silber', m @ M(0, .655, 2.50, 0, -4), .010, -.10, 4); dreh([(.14, 0), (.10, .08), (.05, .14)], 6, 'Eisen', m @ M(0, .72, .24)); lanze(.70, .13, 'Basalt', m @ M(0, 0, .26, 60) @ M(0, .34, 0, 0, -14), .03, -.1, 5)
        dreh([(0, 0), (.055, .02), (.038, .10), (0, .16)], 5, 'Kristall', m @ M(0, 0, 0, 60) @ M(0, .60, .26))
    for q, z in ((.30, 1.44), (.47, 1.62), (.54, 1.86)): ring(q, z, .026 if z < 1.8 else .036, 'Eisen', 18, 4)
    [rohr([(q * cos(a), q * sin(a), z) for q, z in ((.08, 1.42), (.30, 1.44), (.47, 1.62), (.54, 1.86), (.60, 2.02))], .018, 'Eisen', 4) for a in [k * pi / 5 for k in range(10)]]
    [rohr([(.40 * cos(a + e), .40 * sin(a + e), z), (-.40 * cos(a + e), -.40 * sin(a + e), z + .04)], .062, 'Kohle', 6) for a, e, z in ((0, .1, 1.56), (1.05, 0, 1.62), (2.1, .1, 1.68), (.5, 0, 1.74))]
def N_Kokon(): # Schilde an der Wand, darüber ist ein Banner zusammengesunken
    schild(M(-.32, .20, .42, 6, -16), w=.32, h=.82); schild(M(.22, .26, .44, -8, -14), 'Kohle', w=.32, h=.86); schild(M(-.02, -.02, .36, 14, -26), w=.30, h=.74); schild(M(.42, -.34, .07, 40, -86), 'Eisen', w=.28, h=.68)
    rohr([(-.70, -.30, .05), (-.10, .26, .62), (.10, .45, .84)], .026, 'Eisen', 5); bm = bmesh.new(); n = 8; r = random.Random(4); G = [[bm.verts.new((-.72 + .95 * i / n + .06 * sin(j * 1.7), -.62 + .62 * j / 5 + .05 * sin(i * 1.3), max(.012, .20 * sin(pi * i / n) ** .7 * sin(pi * min(1, (j + .4) / 5)) + .05 * sin(i * 2.2 + j) + .02))) for i in range(n + 1)] for j in range(6)]
    [bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i])) for j in range(5) for i in range(n)]; ab(bm, 'Banner', None, True); aschehaufen(.62, .30, .05, M(.1, -.15, 0), 5); lanze(.62, .035, 'Silber', M(-.52, -.40, .20, 70, 86), .008, 0, 4)
def N_Netz(): # straff gespannte Ketten, 2 m breit; an ihnen hing jemand
    kette([(-1, -.05, .70), (0, -.05, .60), (1, -.05, .70)], .23); kette([(-.42, -.055, .62), (-.42, -.055, .10)], .20); kette([(.46, -.055, .62), (.46, -.055, .22)], .17); [rohr([(x + .065 * cos(a), -.05 + .018 * sin(a), z + .065 * sin(a)) for a in [i / 8 * 2 * pi for i in range(9)]], .017, 'Eisen', 4) for x, z in ((-.42, .02), (.46, .15))]
def N_Gras(): # Ascheflocken, Splitter, Eisenreste
    aschehaufen(.24, .17, .022, M(-.03, .06, 0), 2, n=4); r = random.Random(9); [splitter(r.uniform(.025, .055), 'Basalt', M(r.uniform(-.25, .25), r.uniform(-.28, .3), .012, k * 70), k) for k in range(5)]; [lanze(r.uniform(.05, .09), .022, 'Asche', M(r.uniform(-.24, .24), r.uniform(-.28, .32), .010 + .004 * k, r.uniform(0, 360), -86), .003, .2, 3) for k in range(5)]
    lanze(.30, .030, 'Eisen', M(.05, -.22, .02, 62, -89), .008, 0, 3); fels(.022, 'Glut', M(-.05, .05, .022), 1, .4, 3)
def N_Schutt(): # ein Stück Mauerkrone, umgestürzt, darunter glüht es
    m = M(-.05, .22, .10, 16, -34, 12); keile([[[(x, y, z) for x, z in ((-.62, 0), (.55, 0), (.66, .42), (.42, .78), (.50, 1.05), (.12, 1.22), (-.25, 1.02), (-.58, 1.12), (-.70, .5))] for y in (0, .30)]], 'Basalt', m); karten([((-.6, -.008, z - .011), (.52, -.008, z - .011), (.52, -.008, z + .011), (-.6, -.008, z + .011)) for z in (.36, .74)] + [((x - .009, -.008, a), (x + .009, -.008, a), (x + .009, -.008, b), (x - .009, -.008, b)) for x, a, b in ((-.2, 0, .36), (.22, .36, .74), (-.32, .36, .74), (.05, .74, 1.1))], 'Silber', m, m.to_3x3() @ Vector((0, -1, 0)))
    lanze(.62, .21, 'Basalt', M(.62, -.35, .10, 60, -72), .07, 0, 5); lanze(.40, .04, 'Silber', M(.60, -.32, .175, 60, -72), .008, 0, 3); r = random.Random(12); [splitter(r.uniform(.10, .24), 'Basalt' if k % 4 else 'Schlacke', M(.72 * cos(k * 1.3) * r.uniform(.5, 1), -.12 + .62 * sin(k * 1.3) * r.uniform(.5, 1), .09, k * 47), k) for k in range(12)]
    rohr([(-.72, -.40, .06), (.1, .0, .62), (.62, .42, 1.30)], lambda t: .072 * (1 + .1 * sin(t * 19)), 'Kohle', 6); rohr([(.95, -.10, .06), (.15, .25, .50), (-.4, .45, .95)], .055, 'Kohle', 6); [fels(.055, 'Glut', M(x, y, z), 1, .5, k) for k, (x, y, z) in enumerate(((-.2, -.26, .16), (.1, -.30, .12), (.30, -.12, .30), (-.42, -.18, .18)))]; aschehaufen(.95, .72, .12, M(.05, -.08, 0), 7)
def schwert(m, L=1.1): lanze(L, .040, 'Silber', m, .012, 0, 4); rohr([m @ Vector(p) for p in ((-.15, 0, -.03), (0, 0, .02), (.15, 0, -.03))], .018, 'Silber', 4); rohr([m @ Vector((0, 0, 0)), m @ Vector((0, 0, -.24))], .020, 'Leder', 5); dreh([(0, -.05), (.035, 0), (0, .05)], 5, 'Silber', m @ M(0, 0, -.27))
def N_Grab(): # Grab eines Verbannten: Sarkophag, am Kopf eine Tafel, auf dem Deckel sein Schwert
    stein(1.10, 1.78, .16, 'Basalt', M(), .03, .002); stein(.84, 1.52, .46, 'Basalt', M(0, -.06, .15), .03, .002, .96); stein(1.0, 1.66, .13, 'Basalt', M(0, -.06, .60), .04, .002); [quader(.012, 1.5, .022, 'Silber', M(s * .502, -.06, .655)) for s in (-1, 1)]; quader(.9, .012, .022, 'Silber', M(0, -.892, .655))
    [lanze(.40, .10, 'Basalt', M(s * .415, -.62 + k * .38, .18, s * 90), .035, 0, 4) for s in (-1, 1) for k in range(4)]; schwert(M(0, .32, .755, 0, 90), 1.02); P = [(x, z + .16) for x, z in spitzbogen(.42, 1.30, 1.94, 6)]; keile([[[(x, y, z) for x, z in P] for y in (.72, .86)]], 'Basalt'); rohr([(x * .9, .715, .16 + (z - .16) * .97) for x, z in P], .016, 'Silber', 4); Q = P[:]; keile([[[(x * .74, y, .80 + (z - .16) * .56) for x, z in P] for y in (.73, .705)]], 'Quader'); namen(random.Random(8), -.24, .24, 1.50, 3, .17, .09, .698)
    kerze(-.34, -.62, .73, .13); kerze(-.24, -.70, .73, .08); aschehaufen(.3, .2, .05, M(.45, -.75, 0), 3)
def N_Haus(): # Turm des Wehrgangs: glatte Mauer, Lanzetten mit Feuerschein, darüber ein steiler Helm
    quader(3.4, 2.6, 6.95, 'Basalt', M(0, 1.5, -1)); U = [(-1.0, 4.7), (0, 4.95), (1.0, 4.7)]; fugen(81, -1.7, 1.7, 3.95, 5.9, .192, [umriss(x, z, .17, .55, .88, 5) for x, z in U], .50, d=.013)
    for i, (x, z) in enumerate(U): scheibe(.17, .55, .88, 'Leere' if i == 0 else 'Fenster', M(x, .185, z), 5); bogen(.20, .55, .92, .036, 'Basalt', M(x, .18, z), 5, 5); rohr([(x, .165, z), (x, .165, z + .84)], .012, 'Silber', 4)
    [quader(3.9 - .14 * k, 3.0 - .10 * k, .16, 'Basalt', M(0, 1.45, 5.93 - .15 * k)) for k in range(2)]; quader(3.9, .012, .035, 'Silber', M(0, -.055, 6.0)); quader(.012, 3.0, .035, 'Silber', M(-1.955, 1.45, 6.0)); [(lanze(.62, .20, 'Basalt', M(-1.68 + k * .56, .08, 6.0), .07, 0, 5), lanze(.36, .036, 'Silber', M(-1.68 + k * .56, .0, 6.12), .008, 0, 3)) for k in range(7)]; [lanze(.62, .20, 'Basalt', M(-1.80, .62 + k * .56, 6.0, -90), .07, 0, 5) for k in range(4)]
    keile([[[(sx * w, 1.55 + sy * d, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, d, z in ((1.05, .95, 6.0), (1.0, .9, 7.0))]], 'Basalt'); keile([[[(sx * w, 1.55 + sy * w * .92, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, z in ((1.20, 6.98), (1.16, 7.08), (.62, 7.65), (.26, 8.25), (.004, 8.9))]], 'Dach'); [rohr([(sx * w, 1.55 + sy * w * .92, z) for w, z in ((1.20, 7.03), (.62, 7.66), (.26, 8.26), (.01, 8.86))], .026, 'Silber', 4) for sx, sy in ((-1, -1), (1, -1), (-1, 1))]; scheibe(.18, .42, .72, 'Fenster', M(-.42, .635, 6.15), 5); scheibe(.18, .42, .72, 'Fenster', M(.42, .635, 6.15), 5)
    schmelze(.4, 1.9, -.06, 5.97, .75, 31, n=9); riss([(1.35, 5.75), (1.5, 5.2), (1.25, 4.7), (1.42, 4.2)], .05, .180, None, 6)
def N_HausB(): # der aufgebrochene Turm: vorn weggesprengt, innen läuft Schlacke
    n = 14; r = random.Random(5); c = Vector((0, 1.2)); H_ = []
    for i in range(n): a = i / n * 2 * pi - pi / 2; q = (1 - cos(a + pi / 2)) / 2; H_.append(5.15 + 4.7 * q ** 1.35 + r.uniform(-.38, .45) * (.3 + q))
    def rohling(R, z0, mat, innen):
        bm = bmesh.new(); V = [[bm.verts.new((R * w * cos(a), 1.2 + R * w * sin(a), z)) for w, z in ((1.12, z0), (1.0, 1.2), (.97, (H_[i] + 1.2) / 2), (.95, H_[i]))] for i, a in enumerate([i / n * 2 * pi - pi / 2 for i in range(n)])]
        for i in range(n): [bm.faces.new((V[i][k], V[(i + 1) % n][k], V[(i + 1) % n][k + 1], V[i][k + 1])) for k in range(3)]
        bm.normal_update(); [f.normal_flip() for f in bm.faces if (f.normal.dot(f.calc_center_median() - Vector((0, 1.2, f.calc_center_median().z))) > 0) == innen]; ab(bm, mat)
    rohling(1.20, 0, 'Basalt', False); rohling(.98, 3.6, 'Schlacke', True); P = lambda i, R: (R * .95 * cos(i / n * 2 * pi - pi / 2), 1.2 + R * .95 * sin(i / n * 2 * pi - pi / 2), H_[i % n]); karten([(P(i, 1.2), P(i + 1, 1.2), P(i + 1, .98), P(i, .98)) for i in range(n)], 'Basalt', None, (0, 0, 1))
    dreh([(1.52, 0), (1.52, .4), (1.24, .7)], 14, 'Basalt', M(0, 1.2, 0)); ring(1.20, 3.4, .06, 'Basalt', 14, 5, M(0, 1.2, 0)); [ring(1.205, z, .016, 'Silber', 14, 4, M(0, 1.2, 0)) for z in (3.95, 4.5)]
    [splitter(r.uniform(.28, .46), 'Schlacke', M(.55 * cos(k * 1.1), 1.2 + .55 * sin(k * 1.1), 4.95 + .14 * (k % 3), k * 50), k) for k in range(6)]; [fels(.17, 'Glut', M(.42 * cos(k * 1.9 + .4), 1.0 + .40 * sin(k * 1.9 + .4), 5.16), 1, .5, k) for k in range(5)]; schmelze(-.62, .62, .04, 5.24, 1.5, 33, n=9); [rohr([(x, 1.9, z), (x * .4, 1.1, z + .25), (x * -.6, .35, z - .5)], .07, 'Kohle', 6) for x, z in ((.6, 7.0), (-.7, 6.3))]
    # was vom Zinnenkranz blieb: hinten stehen noch zwei Blätter und eine Rippe des Helms
    for w in (28, -8, -38): a = radians(90 + w); lanze(1.0, .24, 'Basalt', M(1.10 * cos(a), 1.2 + 1.10 * sin(a), 9.36 - .012 * abs(w) ** 1.25, w), .08, .05, 5)
    for i in range(n):
        q = i / n * 2 * pi - pi / 2
        if .15 < q < 3.0: x, y = 1.18 * cos(q), 1.2 + 1.18 * sin(q); stein(.30, .22, .16, 'Basalt', M(x, y, 6.55, grad(q) + 90), .02, 0)
    riss([(.62, 4.9), (.45, 4.4), (.66, 3.9)], .05, .165, None, 8)
def N_Banner(): # Feldzeichen der Stillen, steckt im Boden oder wird getragen
    rohr([(0, 0, 0), (0, .01, 1.3), (0, 0, 2.55)], .028, 'Kohle', 6); lanze(.42, .06, 'Silber', M(0, 0, 2.50), .018, 0); rohr([(-.42, -.02, 2.22), (0, -.05, 2.30), (.42, -.02, 2.22)], .020, 'Silber', 5); tuch(.74, 1.35, 'Banner', M(0, -.02, 2.24), .26, 2, 5.2); zeichen(M(0, -.135, 1.70), .82); [dreh([(0, -.04), (.03, 0), (0, .08)], 5, 'Silber', M(s * .42, -.02, 2.22)) for s in (-1, 1)]

# ---------------------------------------------------------------- O_: gehauener Fels, nasses Holz, das Lager der acht Jahre
BAND = [0, .30, .64, .95, 1.30, 1.64, 1.98, 2.34, 2.70, 3.02, 3.38, 3.74, 4.08, 4.36]; SP = [-1, -.75, -.5, -.25, 0, .25, .5, .75, 1]
def felsprofil(x, z, saat, wild=1.):
    """Tiefe der Stollenwand. An den Rändern (x=±1) für alle Teile gleich, damit die Wand durchläuft."""
    f = max(0, 1 - abs(x) ** 3); return .13 - .15 * (z / 4.4) ** 1.6 - .10 * max(0, 1 - z / .5) + .05 * sin(z * 2.9 + 1) + wild * f * (.17 * noise.noise(Vector((x * 1.5 + saat * 3.1, z * .8, saat))) + .07 * noise.noise(Vector((x * 4 + saat, z * 3, saat * 2))))
def hauwand(saat, loch=None, tief=.42, hinten='Leere', wild=1.5):
    """Mit dem Meißel gehauene Wand: Bänder, deren Oberkanten vorstehen. loch = (Spalte0, Spalte1, Band0, Band1) bleibt offen."""
    r = random.Random(saat); bm = bmesh.new(); n = len(BAND) - 1; F = lambda x: max(0, 1 - abs(x) ** 4); lz = {(i, b): r.uniform(-.13, .13) * F(SP[i]) for i in range(9) for b in range(n + 1)}
    if loch: c0, c1, b0, b1 = loch; lz.update({(i, b): 0 for i in range(c0, c1 + 1) for b in range(b0, b1 + 1)})
    def P(i, b, oben): x = SP[i]; z = BAND[b + oben] + lz[i, b + oben] * (0 < b + oben < n); return (x + r.uniform(-.03, .03) * F(x) * (loch is None), felsprofil(x, z, saat, wild) - ((.055 + F(x) * (r.choice((-.055, -.02, .03, .06)))) if oben else 0) + F(x) * ((i * 7 + b * 5 + saat) % 3 - 1) * .035, z)
    V = {(i, b, o): bm.verts.new(P(i, b, o)) for i in range(9) for b in range(n) for o in (0, 1)}; drin = lambda i, b: loch and loch[0] <= i < loch[1] and loch[2] <= b < loch[3]
    for b in range(n):
        for i in range(8):
            if not drin(i, b): bm.faces.new((V[i, b, 0], V[i + 1, b, 0], V[i + 1, b, 1], V[i, b, 1]))
            if b < n - 1 and not (drin(i, b) or drin(i, b + 1)): bm.faces.new((V[i, b, 1], V[i + 1, b, 1], V[i + 1, b + 1, 0], V[i, b + 1, 0]))
    K = [bm.verts.new((x, .69, 4.52 + .16 * noise.noise(Vector((x * 1.7, saat, 1))) * F(x))) for x in SP]; W = [bm.verts.new((x, .22, 4.44 + .20 * noise.noise(Vector((x * 2.3, saat, 5))) * F(x))) for x in SP]
    for i in range(8): bm.faces.new((V[i, n - 1, 1], V[i + 1, n - 1, 1], W[i + 1], W[i])); bm.faces.new((W[i], W[i + 1], K[i + 1], K[i]))
    bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.y > .15 or (abs(f.normal.y) <= .15 and f.normal.z < 0)]; ab(bm, 'Tiefenfels'); karten([((-1, .69, 0), (1, .69, 0), (1, .69, 4.52), (-1, .69, 4.52))], 'Tiefenfels', None, (0, 1, 0))
    [karten([[(s, felsprofil(s, z, 0), z) for z in BAND] + [(s, .69, 4.5), (s, .69, 0)]], 'Tiefenfels', None, (s, 0, 0)) for s in (-1, 1)]
    if loch:
        xa, xb, za, zo = SP[loch[0]], SP[loch[1]], BAND[loch[2]], BAND[loch[3]]; y = -.10; h = y + tief + .22
        for q, hin in ((((xa, y, za), (xa, h, za), (xa, h, zo), (xa, y, zo)), (1, 0, 0)), (((xb, y, za), (xb, h, za), (xb, h, zo), (xb, y, zo)), (-1, 0, 0)), (((xa, y, zo), (xb, y, zo), (xb, h, zo), (xa, h, zo)), (0, 0, -1)), (((xa, y, za), (xb, y, za), (xb, h, za), (xa, h, za)), (0, 0, 1))): karten([q], 'Tiefenfels', None, hin)
        karten([((xa, h, za), (xb, h, za), (xb, h, zo), (xa, h, zo))], hinten); return xa, xb, za, zo, h
def keil(x, y, z, rz=0, ry=0, g=1.): keile([[[(-.05, -.07, 0), (.05, -.07, 0), (.05, .07, 0), (-.05, .07, 0)], [(-.02, -.06, .26), (.012, -.06, .26), (.012, .06, .26), (-.02, .06, .26)]]], 'Stollenholz', M(x, y, z, rz, 0, ry, g))
def ruestung_(x, y, h, w=.24, neig=0., saat=0):
    """Stützbalken mit Kopfholz und zwei Keilen."""
    bohle((x, y, -.04), (x + neig, y, h), w, w * .92, saat=saat); bohle((x + neig - .30, y, h + .06), (x + neig + .30, y, h + .06), .13, w * 1.05, saat=saat + 1); [keil(x + neig + s * .13, y - .08, h + .02, 0, s * 72, .8) for s in (-1, 1)]
def kerben(x, y, z, zahl, saat, h=.13, mat='Asche', mx=None):
    """Tage in Fünferbündeln, in den Fels geritzt."""
    r = random.Random(saat); Q = []
    for k in range(zahl):
        q = x + (k // 5) * .20 + (k % 5) * .030; e = r.uniform(-.01, .01)
        if k % 5 < 4: Q.append(((q - .005, y, z), (q + .005, y, z), (q + .005 + e, y, z + h * r.uniform(.85, 1.1)), (q - .005 + e, y, z + h)))
        else: Q.append(((q - .135, y - .002, z + .02), (q - .125, y - .002, z + .01), (q + .015, y - .002, z + h * .9), (q + .005, y - .002, z + h)))
    karten(Q, mat, mx)
def kerbtafel(x, y, z, w, reihen, saat): # geglättete Fläche, auf der jemand die Tage zählt
    keile([[[(x + a, yy, z + b) for a, b in ((-w * k, -.05 * k), (w * k, 0), (w * .94 * k, reihen * .19 * k), (-w * .97 * k, reihen * .19 * k + .03))] for yy, k in ((y + .10, 1.1), (y, 1))]], 'Tiefenfels'); [kerben(x - w + .06, y - .006, z + .03 + k * .19, int(w * 2 / .20) * 5 - (3 if k == 0 else 0), saat + k) for k in range(reihen)]
def wurzel(P, r, saat=0):
    q = random.Random(saat); P = weich(P); rohr(P, lambda t: r * (1.1 - .95 * t), 'Rinde', 5)
    for i in (len(P) // 3, len(P) * 2 // 3): p = P[i]; rohr([p, p + Vector((q.uniform(-.12, .12), -.03, -.14)), p + Vector((q.uniform(-.2, .2), -.01, -.34))], lambda t: r * .5 * (1.05 - t), 'Rinde', 4)
def zapfen(x, y, z, L, r=.05): dreh([(r, .04), (r * .8, -L * .25), (r * .4, -L * .65), (0, -L)], 6, 'Tiefenfels', M(x, y, z, x * 90))
def decke(b, t, h, mat, mx, saat, n=6, m=4):
    """Wolldecke über etwas Weichem: Buckel, Falten, ungerader Saum."""
    r = random.Random(saat); bm = bmesh.new(); G = [[bm.verts.new((b * (i / n - .5) + r.uniform(-.02, .02), t * (j / m - .5) + r.uniform(-.03, .03), h * max(0, sin(pi * i / n)) ** .45 * max(0, sin(pi * j / m)) ** .45 * r.uniform(.8, 1.1) + .012)) for i in range(n + 1)] for j in range(m + 1)]
    [bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i])) for j in range(m) for i in range(n)]; bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.z < 0]; return ab(bm, mat, mx, True)
def deckenrolle(L, r, mat, mx): dreh([(r * .25, -.01), (r * .9, 0), (r, .04), (r * .95, L * .5), (r, L - .04), (r * .9, L), (r * .25, L + .01)], 8, mat, mx, .05, 3); [ring(r * 1.02, z, .012, 'Leder', 8, 4, mx) for z in (L * .25, L * .75)]
def napf(x, y, z=0, rx=0, rz=0, g=1., mat='Eiche'): dreh([(.04, 0), (.09, .03), (.115, .085), (.10, .085), (.07, .035), (0, .025)], 8, mat, M(x, y, z, rz, rx, 0, g))
def grubenlampe(m, glas='Kristall', g=1.):
    """Kleine Lampe der Grenzwacht: vier Silberstäbe, Glas, Haube, Ring."""
    m = m @ M(s=g); dreh([(.075, 0), (.085, .02), (.075, .045)], 7, 'Eisen', m); dreh([(.055, .045), (.072, .12), (.055, .21), (0, .22)], 7, glas, m); dreh([(.09, .22), (.06, .28), (.02, .33), (0, .34)], 7, 'Eisen', m); [rohr([m @ Vector((.08 * cos(a), .08 * sin(a), z)) for z in (.03, .23)], .008 * g, 'Silber', 3) for a in (.8, 2.37, 3.94, 5.5)]; rohr([m @ Vector((.04 * cos(a), 0, .37 + .04 * sin(a))) for a in [i / 6 * 2 * pi for i in range(7)]], .007 * g, 'Eisen', 3)
def O_WandA(): # Türstock vor der gehauenen Wand
    hauwand(1); ruestung_(-.74, -.17, 3.30, .24, .04, 1); ruestung_(.76, -.16, 3.30, .22, -.05, 3); bohle((-1.03, -.18, 3.53), (1.03, -.18, 3.50), .26, .27, saat=5); [bohle((x, -.26, 3.72), (x + .03, .45, 3.80), .16, .07, saat=int(x * 9) + 9) for x in (-.62, -.12, .42)]; [splitter(q, 'Tiefenfels', M(x, -.22, .05, x * 90), int(x * 7) + 9) for x, q in ((-.35, .12), (.1, .08), (.42, .14))]
def O_WandB(): # Meißelwand mit Kerben für die Tage, Wurzeln hängen herein
    hauwand(2); kerbtafel(-.12, -.17, 1.30, .46, 3, 5); wurzel([(.62, -.12, 4.30), (.70, -.24, 3.7), (.52, -.20, 3.1), (.62, -.16, 2.5)], .040, 2); wurzel([(.30, -.12, 4.34), (.24, -.22, 3.85), (.36, -.18, 3.35)], .026, 4); [zapfen(x, -.20, 4.26, L) for x, L in ((-.62, .52), (-.44, .30), (-.80, .24))]; [splitter(q, 'Tiefenfels', M(x, -.18, .05, x * 90), int(x * 7) + 19) for x, q in ((-.6, .13), (.55, .10))]
def O_WandNische(): # Schlafnische: Decken, ein Schild als Tür, die Lampe brennt noch
    xa, xb, za, zo, h = hauwand(3, (1, 7, 2, 5), .46, 'Tiefenfels', .7); y = -.13; bohle((-.98, y, zo + .08), (.98, y, zo + .06), .20, .20, saat=2); [bohle((x, y, 0), (x, y, zo), .16, .18, saat=int(x * 5) + 6) for x in (-.80, .80)]; bohle((-.84, y - .01, za - .05), (.84, y - .01, za - .05), .13, .18, saat=8); [keil(s * .66, y - .02, zo - .05, 0, s * 75, .8) for s in (-1, 1)]
    decke(1.30, .60, .20, 'Fahne', M(-.05, .20, za), 3); decke(.55, .56, .24, 'Asche', M(.42, .18, za + .02), 5); dreh([(.02, 0), (.10, .03), (.11, .20), (.10, .36), (.02, .39)], 7, 'Leder', M(-.70, .16, za + .11, 90, 90)); schild(M(-.36, -.24, .33, 8, -14), 'Schiffsholz', w=.27, h=.64); grubenlampe(M(.52, -.23, zo - .52), 'Fenster', 1.15); rohr([(.52, -.23, zo - .10), (.52, -.24, zo + .06)], .010, 'Eisen', 4)
    kerbtafel(0, -.16, 2.62, .50, 2, 15); quader(.42, .20, .30, 'Tiefenfels', M(.45, -.20, 0))
def O_WandBruch(): # Seitenstollen, halb verstürzt
    xa, xb, za, zo, h = hauwand(4, (2, 6, 0, 7), .56, 'Leere', .9); ruestung_(-.62, -.17, zo - .06, .22, -.02, 11); bohle((.60, -.16, 0), (.56, -.15, 1.35), .22, .21, saat=13); bohle((-.98, -.17, zo + .16), (.30, -.18, zo + .12), .24, .24, saat=14); bohle((.22, -.12, zo + .10), (.80, -.26, .95), .22, .22, saat=15); bohle((.60, -.30, .10), (-.35, .18, 1.10), .14, .10, saat=17)
    r = random.Random(4); [splitter(q, 'Tiefenfels', M(x, y, z, k * 57), k) for k, (x, y, z, q) in enumerate(((.25, .22, .20, .34), (-.18, .24, .14, .28), (.40, .05, .48, .24), (.05, -.12, .10, .20), (.52, -.22, .12, .18), (-.32, -.20, .06, .12), (.20, -.30, .05, .10), (.10, .30, .62, .22)))]; [zapfen(x, -.20, 4.26, L) for x, L in ((.5, .44), (.66, .26))]; wurzel([(-.30, -.12, 4.3), (-.38, -.24, 3.75), (-.22, -.22, 3.2)], .032, 6)
def O_WandNiedrig(): # Felsrippe zur Kamera hin, darauf eine Haltebohle
    bm = bmesh.new(); r = random.Random(5); X = [-1 + i * .25 for i in range(9)]; Y = (.03, .06, .14, .40, .52); V = [[bm.verts.new((x, y + r.uniform(-.03, .03) * (abs(x) < 1), z * (1 + (r.uniform(-.22, .22) if abs(x) < 1 else 0)))) for y, z in zip(Y, (0, .30, .54, .58, 0))] for x in X]; [bm.faces.new((V[i][k], V[i + 1][k], V[i + 1][k + 1], V[i][k + 1])) for i in range(8) for k in range(4)]; [bm.faces.new(V[i]) for i in (0, 8)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, 'Tiefenfels')
    [bohle((x, .27, .30), (x + .02, .27, .98), .13, .13, saat=int(x * 9) + 3) for x in (-.72, .70)]; bohle((-.99, .25, .86), (.99, .27, .84), .10, .09, saat=7); [rohr([(x + .09 * cos(a), .27 + .10 * sin(a), .85 + .03 * sin(a * 2)) for a in [i / 6 * 2 * pi for i in range(7)]], .014, 'Seil', 4) for x in (-.71, .71)]
def O_BodenA(): platte(51, 'Tiefenboden', .035)
def kies(n, saat, a=.03, b=.075): r = random.Random(saat); [splitter(r.uniform(a, b), 'Tiefenfels', M(r.uniform(-.85, .85), r.uniform(-.85, .85), .012, r.uniform(0, 360)), k + saat) for k in range(n)]
def O_BodenB(): platte(52, 'Tiefenboden', .045); kies(5, 52)
def O_BodenC(): platte(53, 'Tiefenboden', .035)
def O_BodenD(): # Trittbohlen über einer Pfütze
    platte(54, 'Tiefenboden', .05); dreh([(0, .030), (.80, .030)], 20, 'Pfuetze', M(0, 0, 0, 0, 0, 0, (1, .82, 1))); [bohle((x, -.96, .055), (x + e, .96, .055), .26, .045, saat=k + 3, rau=.008) for k, (x, e) in enumerate(((-.30, .03), (.02, -.02), (.33, .04)))]; [bohle((-.52, y, .02), (.55, y + .03, .02), .06, .12, saat=k + 9) for k, y in enumerate((-.6, .55))]; kies(4, 54)
def O_BodenSiegel(): # acht Bogenstücke für acht Jahre, jedes mit seinen Kerben
    for k in range(8):
        a0 = k * pi / 4 + .035; a1 = (k + 1) * pi / 4 - .035; W = [a0 + (a1 - a0) * i / 5 for i in range(6)]; r = random.Random(k); keile([[[(q * cos(a), q * sin(a), z) for q, z in ((2.94, -.12), (2.93, .055), (2.88, .080), (2.24, .080), (2.19, .055), (2.18, -.12))] for a in W]], 'Tiefenfels'); Q = []
        for i in range(24):
            if k == 7 and i > 16: break # das achte Jahr ist noch nicht zu Ende
            a = a0 + (a1 - a0) * (i + 1.5) / 26; l = (2.42, 2.74) if i % 6 != 5 else (2.34, 2.82); e = r.uniform(-.006, .006); Q.append([(q * cos(w), q * sin(w), .086) for q, w in ((l[0], a - .005), (l[1], a - .005 + e), (l[1], a + .005 + e), (l[0], a + .005))])
        karten(Q, 'Asche', None, (0, 0, 1))
    ring(2.06, .045, .030, 'Silber', 48, 4); ring(1.12, .010, .075, 'Tiefenfels', 32, 5); [lanze(.72, .10, 'Silber', M(0, 0, .055, k * 45 + 22.5) @ M(0, 1.26, 0, 0, -90), .020, 0, 5) for k in range(8)]
def rauhsaeule(h, r, saat, seg=9, mat='Tiefenfels', mx=None, stufen=None, fuss=.25, kopf=.10, krone=.35):
    """Stehengelassener Fels, in Bändern behauen."""
    q = random.Random(saat); bm = bmesh.new(); n = stufen or max(3, round(h / .42)); V = []; kr = [q.uniform(0, krone) for _ in range(seg)]
    for b in range(n):
        for o in (0, 1):
            f = (b + o) / n; W = []
            for i in range(seg): a = i / seg * 2 * pi; R = r * (1 + fuss * (1 - f) ** 3 + kopf * f ** 2 + .07 * o + .18 * noise.noise(Vector((cos(a) * 1.4 + 5 * o, sin(a) * 1.4, b * .6 + saat)))) * (.86 if f == 1 else 1); W.append(bm.verts.new((R * cos(a), R * sin(a), h * f + (.07 * sin(a * 2 + b * 1.7) if 0 < f < 1 else 0) - (kr[i] if f == 1 else 0))))
            V.append(W)
    for a, b in zip(V, V[1:]): [bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i])) for i in range(seg)]
    s = bm.verts.new((r * .2, r * .15, h + krone * .15)); [bm.faces.new((V[-1][i], V[-1][(i + 1) % seg], s)) for i in range(seg)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return ab(bm, mat, mx)
def seilring(r, z, n=3): [ring(r + .01 * (k % 2), z + k * .05, .026, 'Seil', 10, 4, M(0, 0, 0, k * 11, 3 * (k - 1))) for k in range(n)]
def O_Pfeiler(): # stehengelassener Felspfeiler, mit Bohlen geschient
    rauhsaeule(4.9, .42, 3, 9); [bohle((.44 * cos(a), .44 * sin(a), .02), (.40 * cos(a), .40 * sin(a), 3.0 + .3 * sin(a * 3)), .17, .10, saat=int(a * 5), mx=None) for a in (-1.57, .5, 2.6)]; seilring(.485, 1.05); seilring(.455, 2.35); [keil(.50 * cos(a), .50 * sin(a), 2.42, grad(a), 6, .8) for a in (-1.2, .9)]; [splitter(q, 'Tiefenfels', M(.60 * cos(a), .60 * sin(a), .06, a * 50), int(a * 5)) for a, q in ((.2, .15), (2.0, .12), (4.0, .16))]
    [zapfen(.42 * cos(a), .42 * sin(a), 4.55, L) for a, L in ((-1.0, .45), (-2.2, .32), (2.0, .4))]
def O_PfeilerBruch(): # der Pfeiler ist gerissen, die Schienen sind geborsten
    rauhsaeule(1.32, .44, 8, 9, stufen=3, krone=.62); bohle((.10, -.46, .02), (.16, -.40, 1.42), .18, .11, saat=3); bohle((-.36, .30, .02), (-.52, .40, .92), .17, .10, saat=5); bohle((.85, -.55, .07), (-.30, .72, .16), .17, .12, saat=6); seilring(.50, .46, 2); [splitter(q, 'Tiefenfels', M(x, y, q * .5, k * 60), k + 5) for k, (x, y, q) in enumerate(((.62, .10, .24), (.25, .62, .20), (-.62, -.10, .16), (.55, .45, .13), (-.30, -.62, .11)))]
def O_Saeule(): # Stützbalken mit der blauen Lampe der Grenzwacht
    bohle((0, 0, 0), (.02, 0, 3.02), .25, .24, saat=3); bohle((-.46, 0, 3.10), (.50, 0, 3.12), .17, .25, saat=4); [bohle((s * .10, 0, 2.45), (s * .40, 0, 3.03), .11, .12, saat=7 + s) for s in (-1, 1)]; [keil(s * .16, -.10, 3.17, 0, s * 80, .75) for s in (-1, 1)]; bohle((.05, -.08, 2.78), (.15, -.72, 2.86), .08, .08, saat=9); rohr([(.17, -.64, 2.84), (.17, -.64, 2.66)], .010, 'Eisen', 4); grubenlampe(M(.17, -.64, 2.02), 'Kristall', 1.75); [splitter(q, 'Tiefenfels', M(.20 * cos(a), .20 * sin(a), .04, a * 40), int(a * 3)) for a, q in ((.6, .14), (2.4, .12), (4.4, .15))]; kerben(-.10, -.135, 1.45, 5, 3, .15); kerben(-.10, -.135, 1.22, 5, 4, .15); wurzel([(-.38, .02, 3.2), (-.44, -.08, 2.9), (-.36, -.04, 2.5)], .022, 3)
def O_Feuerbecken(): # Grubenlampe auf einem Steinsockel, offene Schale mit Docht
    rauhsaeule(.86, .27, 6, 8, stufen=3, krone=0); quader(.50, .46, .07, 'Tiefenfels', M(0, 0, .84, 12)); dreh([(.10, .90), (.17, .93), (.215, 1.04), (.22, 1.10), (.195, 1.10), (.16, 1.03), (0, 1.02)], 14, 'Eisen'); [fels(.052, 'Glut', M(.09 * cos(k * 1.57), .09 * sin(k * 1.57), 1.055), 1, .4, k) for k in range(4)]
    P = lambda a, q, z: (q * cos(a), q * sin(a), z); [rohr([P(a, .215, 1.06), P(a, .27, 1.16), P(a, .25, 1.26)], .012, 'Eisen', 4) for a in (.5, 2.6, 4.7)]; ring(.25, 1.265, .014, 'Eisen', 14, 4); [splitter(q, 'Tiefenfels', M(.38 * cos(a), .38 * sin(a), .05, a * 40), int(a * 3)) for a, q in ((.3, .11), (2.2, .13), (4.1, .09))]
def O_Bogentor(): # dreiteiliger Türstock, vier Meter weit, darüber drückt der Berg
    for s in (-1, 1):
        rauhsaeule(4.25, .30, 20 + s, 8, mx=M(s * 2.44, .14, 0, 0, 0, 0, (.62, 1.1, 1)), krone=.2); bohle((s * 2.18, -.08, -.03), (s * 2.10, -.08, 3.12), .30, .30, saat=12 + s); bohle((s * 2.16, -.08, 3.04), (s * 1.22, -.08, 4.24), .28, .29, saat=15 + s); [keil(s * 2.02, -.10, 3.10, 0, -s * 40, 1.0), keil(s * 1.32, -.10, 4.06, 0, -s * 70, .9)]; bohle((s * 2.38, -.09, 2.2), (s * 2.40, -.09, 3.9), .15, .2, saat=18 + s)
        bohle((s * 2.42, -.20, 3.72), (s * 1.2, -.18, 4.62), .09, .16, saat=30 + s)
    bohle((-1.42, -.08, 4.34), (1.42, -.08, 4.36), .30, .32, saat=22); r = random.Random(7); [splitter(q, 'Tiefenfels', M(x, .10, z, k * 47), k + 40) for k, (x, z, q) in enumerate(((-2.12, 4.22, .40), (-1.62, 4.50, .46), (-.98, 4.70, .44), (-.32, 4.74, .50), (.38, 4.72, .47), (1.02, 4.70, .45), (1.62, 4.48, .46), (2.14, 4.2, .40)))]
    [bohle((x, -.32, 4.52), (x + .04, .40, 4.55), .20, .06, saat=k + 50) for k, x in enumerate((-1.1, -.55, .05, .6, 1.1))]; rohr([(.0, -.27, 4.2), (.0, -.27, 3.98)], .010, 'Eisen', 4); grubenlampe(M(0, -.27, 3.42), 'Kristall', 1.55); [zapfen(x, -.12, 4.2, L) for x, L in ((-.8, .3), (.72, .38), (.86, .22))]
def O_Siegeltuer(): # Bohlentor mit Eisen, von innen verrammelt
    U = lambda x: 4.52 if abs(x) < 1.12 else 4.52 - (abs(x) - 1.12) * 1.72; n = 9; r = random.Random(6)
    for k in range(n): a = -1.81 + 3.62 * k / n; b = a + 3.62 / n; y = r.uniform(-.012, .012); keile([[[(x, yy, z) for x, z in ((a + .010, .0), (b - .010, .0), (b - .010, U(b)), (a + .010, U(a)))] for yy in (y, .20)]], 'Stollenholz')
    karten([((-1.75, .10, .05), (1.75, .10, .05), (1.75, .10, 3.2), (-1.75, .10, 3.2))], 'Leere'); [(quader(3.5, .045, .17, 'Eisen', M(0, -.030, z)), [dreh([(.045, 0), (.03, .03), (0, .04)], 5, 'Eisen', M(-1.6 + i * .4, -.05, z + .085, 0, 90)) for i in range(9)]) for z in (.45, 3.05)]
    bohle((-1.7, -.04, .62), (1.55, -.04, 2.98), .20, .07, saat=3); bohle((-1.72, -.06, 1.84), (1.72, -.06, 1.80), .24, .08, saat=5); [rohr([(x + .13 * c, y, 1.82 + .20 * d) for c, d, y in ((-1, -1, 0), (-1, -1, -.10), (-1, 1, -.10), (1, 1, -.10), (1, -1, -.10), (1, -1, 0))], .024, 'Eisen', 4) for x in (-1.2, 1.2)]; rohr([(0, -.02, .0), (0, -.02, 4.5)], .020, 'Eisen', 4)
    kette([(-.55, -.095, 2.02), (0, -.095, 1.62), (.55, -.095, 2.02)], .17, .016); schild(M(0, -.085, 2.50), 'Eisen', w=.30, h=.72); [dreh([(0, 0), (.055, .0), (.035, .05), (0, .07)], 5, 'Kristall', M(.62 * cos(a), -.03, 2.50 + .62 * sin(a), 0, 90)) for a in [pi / 2 + k * 2 * pi / 7 for k in range(7)]]
def O_Siegelring(): # die Schlundpforte: ein Spalt im Berg, die Stufen führen hinab, dahinter ist nichts
    r = random.Random(2160); Z = [0, .45, .9, 1.4, 1.85, 2.4, 2.8, 3.35, 3.8, 4.35, 4.8, 5.3, 5.75, 6.25, 6.7, 7.2, 7.55, 7.8]
    L = [-1.75, -1.95, -1.70, -1.98, -1.62, -1.78, -1.36, -1.55, -1.12, -1.22, -.78, -.92, -.42, -.50, -.10, .06, .16, .2]; R = [1.72, 1.55, 1.92, 1.66, 1.94, 1.50, 1.66, 1.22, 1.42, .98, 1.16, .66, .80, .40, .52, .20, .22, .2]
    for s, K in ((-1, L), (1, R)):
        bm = bmesh.new(); V = []; m = len(Z) - 1
        for i, z in enumerate(Z):
            t = z / 7.8; aus = s * (4.22 - 2.35 * t ** 2.4 + .28 * noise.noise(Vector((z * 1.1, s, 3)))); k = K[i]; e = .10 if i % 2 else 0; W = []
            for j, (q, y) in enumerate(((0, 1.5), (.02, .6), (.10, -.05), (.26, -.30), (.44, -.52), (.62, -.44), (.80, -.56), (.93, -.36), (1.0, -.20), (.985, .5), (.95, 2.5 - .9 * max(0, z - 4.5) / 3.3))):
                y += .75 * t ** 1.5 * (y < 1) + (.55 * noise.noise(Vector((q * 4 + s * 9, z * .9, 2))) + ((i * 5 + j * 3) % 4 - 1.5) * .09 - e) * (0 < j < 9); W.append(bm.verts.new((aus + (k - aus) * q + (r.uniform(-.13, .13) if 1 < j < 7 else 0), max(y, -.98), z + (r.uniform(-.14, .14) if 0 < j < 8 and 0 < i < len(Z) - 1 else 0))))
            V.append(W)
        for a, b in zip(V, V[1:]): [bm.faces.new(f) for j in range(10) for f in (((a[j], a[j + 1], b[j + 1]), (a[j], b[j + 1], b[j])) if (j + int(a[j].co.z * 7)) % 2 else ((a[j], a[j + 1], b[j]), (a[j + 1], b[j + 1], b[j])))]
        bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update(); f = max(bm.faces, key=lambda f: -f.calc_center_median().y)
        if f.normal.y > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        ab(bm, 'Tiefenfels')
    karten([((-2.3, 2.46, 0), (2.3, 2.46, 0), (2.2, 2.46, 4.5), (-2.2, 2.46, 4.5)), ((-2.2, 2.46, 4.5), (2.2, 2.46, 4.5), (.3, 1.55, 7.75), (.1, 1.55, 7.75))], 'Leere'); karten([((-2.1, 1.30, .10), (2.1, 1.30, .10), (2.1, 2.46, .10), (-2.1, 2.46, .10))], 'Leere', None, (0, 0, 1))
    # vier Stufen hinauf auf die Schwelle, dann hinab; die letzte verschwindet schon im Schwarzen
    def stufe(y, z, b, t, saat):
        q = random.Random(saat); X = [-b + 2 * b * i / 8 for i in range(9)]; durch = [.075 * max(0, 1 - (x / (b * .72)) ** 2) for x in X]; keile([[[(x, y - t / 2 + q.uniform(-.03, .03), 0), (x, y - t / 2 + q.uniform(-.02, .02) + d * .4, z - d - .03), (x, y - t / 2 + .05 + d * .5, z - d), (x, y + t / 2, z - d * .8), (x, y + t / 2, 0)] for x, d in zip(X, durch)]], 'Tiefenfels')
    for k, (y, z, b, t) in enumerate(((-.88, .22, 2.02, .24), (-.68, .44, 1.94, .26), (-.46, .66, 1.86, .28), (-.16, .88, 1.80, .38), (.20, .76, 1.78, .36), (.54, .64, 1.78, .36), (.88, .52, 1.78, .36), (1.22, .40, 1.78, .36), (1.56, .28, 1.78, .36), (1.90, .16, 1.78, .36))): stufe(y, z, b, t, k)
    # die beiden Pfeiler: links bis zum Kapitell gehauen, rechts hat einer mitten im Schlag aufgehört
    for s, hoch in ((-1, 3.55), (1, 2.15)):
        m = M(s * 2.55, -.62, 0); dreh([(.36, 0), (.36, .22), (.30, .30), (.27, .42)], 8, 'Quader', m); dreh([(.25, .40), (.225, hoch * .6), (.215, hoch)], 16, 'Quader', m, .075, 8); ring(.27, .46, .024, 'Silber', 16, 4, m); rauhsaeule(5.6 - hoch, .34, 9 + s, 8, mx=m @ M(0, .08, hoch - .04, 0, -9), fuss=.12, kopf=-.25, krone=.6)
        if s < 0: [lanze(.70, .13, 'Quader', m @ M(0, 0, hoch - .62, k * 60) @ M(0, .19, 0, 0, -10), .03, .25, 4) for k in range(6)]
        [splitter(q, 'Quader', M(s * 2.55 + x, -.80, .04, k * 60), k + 3) for k, (x, q) in enumerate(((-.42, .08), (.46, .10), (.30, .06)))]
    bohle((2.98, -.92, .02), (2.72, -.70, 2.05), .07, .07, saat=3); bohle((3.24, -.90, .02), (3.02, -.70, 2.05), .07, .07, saat=4); [bohle((2.94 - .035 * k * 2, -.90 + .036 * k * 2, .3 + k * .42), (3.26 - .035 * k * 2, -.88 + .036 * k * 2, .3 + k * .42), .05, .05, saat=k) for k in range(4)]
    [splitter(q, 'Tiefenfels', M(x, y, q * .4, k * 53), k + 60) for k, (x, y, q) in enumerate(((-3.5, -.62, .34), (-3.05, -.80, .18), (3.65, -.62, .32), (-1.95, -.82, .14), (2.05, -.84, .13), (-4.0, -.3, .3)))]; wurzel([(-1.0, .05, 5.0), (-.75, -.12, 4.5), (-.95, -.1, 3.9), (-.80, .0, 3.3)], .05, 5); wurzel([(.72, .12, 5.6), (.55, -.02, 5.0), (.70, .0, 4.3)], .04, 7)
    for s, x in ((-1, -1.52), (1, 1.50)): grubenlampe(M(x, -.46, .66), 'Kristall', 1.35)
def O_Glutschrein(): # die Rückweglampe: blaues und klares Glas in Silber, damit man von unten heimfindet
    for q, h, z, w in ((1.02, .16, 0, 0), (.74, .16, .16, 12)): dreh([(q, z), (q * .99, z + h - .04), (q * .95, z + h)], 11, 'Tiefenfels', M(0, 0, 0, w))
    rauhsaeule(1.02, .30, 12, 8, mx=M(0, 0, .30), stufen=3, krone=0); quader(.70, .70, .10, 'Tiefenfels', M(0, 0, 1.30, 20)); dreh([(.42, 1.40), (.44, 1.44), (.40, 1.48), (0, 1.48)], 14, 'Silber')
    for k in range(8):
        a = k * pi / 4; b = a + pi / 4; Pq = ((.36, 1.50), (.46, 1.80), (.44, 2.22), (.34, 2.50)); rohr([(q * cos(a), q * sin(a), z) for q, z in (*Pq, (.42, 2.62))], .022, 'Silber', 4)
        if k % 2 == 0: karten([[(q * .97 * cos(w), q * .97 * sin(w), z) for q, z, w in ((*p, a + .07), (*p, b - .07), (*o, b - .07), (*o, a + .07))] for p, o in zip(Pq, Pq[1:])], 'Kristall', None, (cos(a + pi / 8), sin(a + pi / 8), 0))
        else: w = (a + b) / 2; lanze(.80, .115, 'Mondglas', M(0, 0, 1.52, grad(w) - 90) @ M(0, .40, 0, 0, -6), .012, .02, 5)
        lanze(.72, .085, 'Silber', M(0, 0, 2.50, grad(a) - 90) @ M(0, .36, 0, 0, 24), .012, .22, 5)
    ring(.36, 2.50, .030, 'Silber', 16, 4); ring(.45, 1.80, .016, 'Silber', 16, 4); rohr([(.0, .13 * cos(a), 3.14 + .12 * sin(a)) for a in [i / 10 * 2 * pi for i in range(11)]], .020, 'Silber', 4)
    [(dreh([(0, 0), (.055, .02), (.038, .10), (0, .16)], 5, 'Kristall', M(.60 * cos(a), .60 * sin(a), .31)), kerben(-.20, 0, 0, 10, k, .09, 'Asche', M(.985 * cos(a), .985 * sin(a), .035, grad(a) + 90))) for k, a in enumerate((.3, 1.87, 3.44, 5.01))]
def O_Kokon(): # Lager an der Wand: Decken, Rollen, ein Schild als Tisch
    decke(1.20, .62, .17, 'Asche', M(-.10, .28, 0, 4), 3); decke(.62, .56, .20, 'Fahne', M(-.34, .26, .03, -6), 6); deckenrolle(.60, .13, 'Leder', M(.02, -.10, .13, 96, 90)); deckenrolle(.52, .115, 'Asche', M(.02, .22, .30, 80, 90)); splitter(.17, 'Tiefenfels', M(-.10, -.42, .08), 3); schild(M(-.10, -.42, .235, 20, 90), 'Schiffsholz', w=.29, h=.70); napf(-.02, -.36, .27); napf(-.22, -.50, .27, g=.8); schild(M(.12, .52, .46, -6, -12), 'Eisen', w=.29, h=.80)
def O_Netz(): # Seil von Wand zu Wand, Wurzeln, Tropfstein, 2 m breit
    f = lambda t: (-1 + 2 * t, -.06, .70 - .24 * sin(t * pi)); rohr([f(i / 8) for i in range(9)], .020, 'Seil', 4); rohr([(-.52, -.06, .50), (-.50, -.07, .20), (-.54, -.06, -.02)], .014, 'Seil', 4); [dreh([(.028, 0), (.034, .04), (.02, .08)], 5, 'Seil', M(-.54, -.06, -.05))]; wurzel([(.28, -.05, .73), (.34, -.08, .42), (.24, -.07, .14)], .024, 3); wurzel([(-.12, -.05, .73), (-.06, -.08, .50), (-.16, -.07, .28)], .017, 8); [zapfen(x, -.05, .70, L, .05) for x, L in ((.66, .52), (.80, .30), (-.80, .40))]
def O_Gras(): # leere Schale, Lederreste, Geröll
    napf(-.04, .06, .055, 62, 40); r = random.Random(5); [splitter(r.uniform(.03, .06), 'Tiefenfels', M(r.uniform(-.24, .24), r.uniform(-.28, .32), .014, k * 80), k) for k in range(6)]; decke(.26, .15, .025, 'Leder', M(.12, -.14, 0, 35), 4, 4, 2); rohr([(-.20, -.18, .012), (-.08, -.24, .014), (.02, -.18, .012), (.08, -.25, .012)], .009, 'Leder', 3)
def O_Schutt(): # Verbruch: Blöcke, geborstener Stempel, eine umgekippte Trage
    r = random.Random(3); [splitter(q, 'Tiefenfels', M(x, y, q * .45, k * 61), k + 30) for k, (x, y, q) in enumerate(((-.10, .30, .46), (.42, .22, .36), (-.52, .10, .32), (.12, -.20, .28), (.62, -.25, .22), (-.35, -.32, .20), (.85, .10, .16), (-.62, .45, .22), (.35, .62, .24), (.02, -.55, .12), (.95, .45, .12)))]; splitter(.28, 'Tiefenfels', M(.10, .26, .62, 20), 77)
    bohle((-.66, -.30, .04), (.34, .52, 1.42), .19, .18, saat=4); bohle((.98, -.30, .10), (-.10, .10, .78), .17, .16, saat=6); bohle((-.55, .60, .1), (.7, .72, .46), .15, .13, saat=9); [keil(-.30 + k * .5, -.60, .05, 40 + k * 70, 84, .8) for k in range(2)]; rohr([(.30, .46, 1.32), (.34, .30, 1.05), (.26, .24, .72)], .016, 'Seil', 4)
def O_Grab(): # Tisch der Eingeschlossenen: ein Turmschild auf Steinen, Näpfe, die Karte der Gänge, Lager ringsum
    [splitter(q, 'Tiefenfels', M(x, y, .16, k * 50), k + 3) for k, (x, y, q) in enumerate(((0, -.36, .28), (.02, .36, .28), (.0, 0, .24)))]; schild(M(0, 0, .43, 0, 90), 'Schiffsholz', w=.50, h=1.66); quader(.40, .50, .006, 'Asche', M(.02, -.02, .505, 8)); [quader(.055, .055, .03, m, M(x, y, .51, 20)) for x, y, m in ((-.06, .10, 'Banner'), (.10, -.12, 'Silber'), (.05, .06, 'Silber'))]; napf(-.12, -.42, .485); napf(.10, .44, .485, g=.9); napf(.55, -.62, .05, 100, 30); kerze(.20, -.32, .485, .09); grubenlampe(M(-.16, .34, .49), 'Kristall', .95)
    decke(.50, 1.05, .13, 'Fahne', M(-.66, -.20, 0), 3, 4, 6); decke(.48, .95, .12, 'Asche', M(.67, .22, 0), 8, 4, 6); deckenrolle(.46, .115, 'Leder', M(-.88, .50, .115, 90, 90)); deckenrolle(.44, .11, 'Leder', M(.46, .74, .11, 90, 90))
def felsmasse(saat, B, zahl, r0, y0=1.45, zmax=8.9):
    for k, (x, y, z, r) in enumerate(B): brocken(r, M(x, y, z, k * 73), 'Tiefenfels', saat * 10 + k, 1.05, 3, .35)
def stollenmund(x, y, z, w, h, saat): # dunkler Seitenstollen im Türstock
    quader(w * 2, .30, h, 'Leere', M(x, y + .17, z)); [bohle((x + s * (w + .05), y, z - .1), (x + s * w * .92, y, z + h), .19, .20, saat=saat + s) for s in (-1, 1)]; bohle((x - w - .28, y - .01, z + h + .08), (x + w + .28, y - .01, z + h + .06), .22, .24, saat=saat + 5); [keil(x + s * w * .72, y - .06, z + h - .02, 0, s * 74, .9) for s in (-1, 1)]
def O_Haus(): # Felsmasse mit zwei Seitenstollen übereinander
    felsmasse(5, ((-.72, 1.6, .6, 1.12), (.72, 1.6, .8, 1.12), (0, 1.75, 2.6, 1.30), (-.80, 1.6, 3.9, 1.06), (.82, 1.6, 4.3, 1.06), (.1, 1.9, 5.7, 1.35), (-.62, 1.8, 6.8, 1.0), (.60, 1.8, 7.0, .92)), 8, 1); stollenmund(-.35, .30, 4.55, .48, 1.25, 3); stollenmund(.75, .42, 6.30, .36, .95, 13); bohle((-.95, .10, 4.44), (.30, .10, 4.44), .10, .34, saat=21); rohr([(.75, .22, 6.3), (.55, -.02, 5.6), (.50, -.06, 4.7)], .022, 'Seil', 4); grubenlampe(M(.32, .02, 4.62), 'Kristall', 1.3)
def O_HausB(): # schmaler Felsturm mit einem Förderloch, daran ein Balken mit Seil
    felsmasse(7, ((-.35, 1.35, .8, 1.15), (.40, 1.45, 1.6, 1.10), (-.15, 1.4, 3.2, 1.18), (.22, 1.45, 4.9, 1.18), (-.22, 1.5, 6.6, 1.08), (.12, 1.55, 7.9, .92), (0, 1.6, 8.9, .70)), 7, 1); stollenmund(0, .20, 5.0, .42, 1.15, 5); bohle((.30, 1.0, 6.62), (.34, -.28, 6.78), .15, .15, saat=9); rohr([(.34, -.22, 6.70), (.34, -.24, 5.4), (.36, -.22, 4.75)], .020, 'Seil', 4); dreh([(.12, 0), (.17, .26), (.15, .26), (0, .10)], 8, 'Eiche', M(.36, -.13, 4.48))
def O_Banner(): # das Blutbanner, in den Fels gerammt; man soll es umreißen wollen
    P = [(0, .10, 0), (.02, .06, 1.4), (0, 0, 2.70)]; rohr(P, .048, 'Eiche', 7); lanze(.40, .085, 'Eisen', M(0, 0, 2.64), .024, 0, 5); rohr([(-.72, -.02, 2.42), (0, -.06, 2.52), (.74, -.02, 2.38)], .034, 'Eisen', 5); [rohr([(.0 + .075 * cos(a), -.02 + .075 * sin(a), z + .02 * sin(2 * a)) for a in [i / 6 * 2 * pi for i in range(7)]], .016, 'Seil', 4) for z in (2.40, 2.46, 2.52)]
    tuch(1.28, 1.85, 'Banner', M(0, -.03, 2.46), .46, 3, 5.2); tuch(.34, 1.1, 'Banner', M(.66, .02, 2.40, 24), .5, 2, 2.2); [lanze(.62, .070, 'Asche', M(0, -.165, 1.50, 0, 0, k * 26 - 26), .008, 0, 4) for k in range(3)]; kette([(-.70, -.02, 2.40), (-.74, -.02, 1.75)], .15, .015)
    [splitter(q, 'Tiefenfels', M(.33 * cos(a), .10 + .30 * sin(a), q * .55, a * 60, 0, 0, (1, 1, 1.25)), k + 2) for k, (a, q) in enumerate(((.2, .25), (1.3, .20), (2.5, .26), (3.7, .21), (4.8, .24), (5.6, .16)))]; [keil(.09 * cos(a), .10 + .09 * sin(a), .16, grad(a), 10, 1.0) for a in (.8, 2.9, 5.0)]
def O_Stuetze(): # freistehender Stützrahmen, 2,2 m hoch, Durchgang nach ±Y
    [(bohle((s * .96, 0, 0), (s * .90, 0, 1.94), .24, .24, saat=5 + s), bohle((s * .84, 0, 1.38), (s * .46, 0, 1.92), .12, .14, saat=9 + s), keil(s * .72, -.09, 1.93, 0, s * 82, .85), [splitter(q, 'Tiefenfels', M(s * .96 + x, y, .04, k * 60), k + 12) for k, (x, y, q) in enumerate(((.15, -.12, .12), (-.12, .14, .11), (.10, .16, .08)))]) for s in (-1, 1)]; bohle((-1.24, 0, 2.06), (1.24, 0, 2.08), .23, .27, saat=17); kerben(-1.03, -.130, 1.12, 5, 2, .13); seil = [ring(.17, z, .018, 'Seil', 8, 4, M(-.92, 0, 0)) for z in (1.70, 1.74)]

# ---------------------------------------------------------------- Ansicht und Ausgabe
def stoffe():
    """Nur für die Vorschau: Schlacke bekommt glühende Risse, Leuchtendes leuchtet."""
    for m in bpy.data.materials:
        t = m.node_tree; b = t.nodes['Principled BSDF']; c = b.inputs['Base Color'].default_value
        if m.name in ('Fenster', 'Glut', 'Kristall', 'Mondglas'): b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = {'Glut': 3, 'Fenster': 2}.get(m.name, .7)
        if m.name in ('Basalt', 'Pfuetze'): b.inputs['Roughness'].default_value = .38 if m.name == 'Basalt' else .1
        if m.name == 'Schlacke': k = t.nodes.new('ShaderNodeTexCoord'); v = t.nodes.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 5; r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (1, .22, .03, 1); r.color_ramp.elements[1].color = (.02, .003, 0, 1); r.color_ramp.elements[1].position = .11; t.links.new(k.outputs['Object'], v.inputs['Vector']); t.links.new(v.outputs['Distance'], r.inputs['Fac']); t.links.new(r.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.6
def kamera(ziel, richtung, weit, linse, pfad, groesse, himmel):
    s = bpy.context.scene; cam = bpy.data.objects.new('K', bpy.data.cameras.new('K')); s.collection.objects.link(cam); cam.data.lens = linse; s.camera = cam; cam.location = ziel + Vector(richtung).normalized() * weit; cam.rotation_euler = (ziel - cam.location).to_track_quat('-Z', 'Y').to_euler(); s.world = bpy.data.worlds.new('W'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (*himmel, 1); s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = groesse; s.render.filepath = pfad; bpy.ops.render.render(write_still=True)
def licht(x, y, z, c, e, art='POINT', dreh_=None):
    l = bpy.data.objects.new('L', bpy.data.lights.new('L', art)); l.data.energy = e; l.data.color = c; l.location = (x, y, z); bpy.context.scene.collection.objects.link(l)
    if dreh_: l.rotation_euler = [radians(w) for w in dreh_]
    else: l.data.shadow_soft_size = .25
def szene(v, T):
    """Stellt einen Raum wie Hallen.cs, Flammen auf den Höhen des Spiels (Becken 1,12 m, Schrein 1,92 m)."""
    s = bpy.context.scene; r = random.Random(5); N = v == 'N_'; n = 9
    for o in T.values(): o.location = (0, 0, -60)
    def S_(t, x, y, rz=0, g=1., z=0):
        if t in T: o = T[t].copy(); o.location = (x, y, z); o.rotation_euler = (0, 0, radians(rz)); o.scale = (g, g, g); s.collection.objects.link(o)
    def flamme(x, y, z, g, c): lanze(.62 * g, .15 * g, 'Glut' if c else 'Kristall', M(x, y, z - .08), .11 * g); teile.clear(); licht(x, y, z + .9, (1, .62, .32) if c else (.55, .78, 1), 380 * g)
    waende = ('WandA', 'WandB', 'WandA', 'WandNische', 'WandBruch', 'WandB', 'WandA', 'WandB', 'WandNische')
    for i in range(n):
        for j in range(n): S_(r.choice(('BodenA', 'BodenA', 'BodenB', 'BodenC', 'BodenC')) if (i, j) not in ((1, 2), (6, 2)) else 'BodenD', i * 2 + 1, j * 2 + 1, r.randrange(4) * 90)
        S_(waende[i], i * 2 + 1, n * 2) if not 2 < i < 6 else 0; S_(waende[(i * 2 + 1) % 9], n * 2, i * 2 + 1, -90)
    S_('Siegelring', 9, 18.2 if N else 17.9); S_('Pfeiler', 17.2, 17.2); S_('BodenSiegel', 9, 8, 0, 1, -.04); S_('Glutschrein', 9, 8); S_('Saeule', 1.4, 16.8); S_('Pfeiler', 4, 4); S_('PfeilerBruch', 14, 4); S_('Saeule', 14.3, 12.4, 20); S_('Grab', 16.3, 8.4, -90); S_('Kokon', 16.9, 13.5, -90); S_('Schutt', 4.5, 9.5, 30); S_('Feuerbecken', 3, 14); S_('Feuerbecken', 15.5, 2.5); S_('Banner', 12, 13, -20); S_('Banner', 5.6, 13.6, -30); S_('Stuetze', 13.2, 9.2, -30)
    for k in range(5): S_('Gras', r.uniform(1, 17), r.uniform(1, 17), k * 60)
    S_('Netz', 17.4, 5, -90, 1, 2.9); S_('Netz', 3, 17.4, 0, 1, 2.9)
    for t, x, y, w in (('Haus', 2.5, 19.5, 0), ('HausB', 15, 19.5, 0), ('Haus', 19.5, 4, -90), ('HausB', 19.5, 10, -90), ('Haus', 19.5, 15, -90)): S_(t, x, y, w) if N else 0
    flamme(3, 14, 1.12, .85, 1); flamme(15.5, 2.5, 1.12, .85, 1); flamme(9, 8, 1.92, 1, N); licht(9, 14, 3.6, (1, .55, .3) if N else (.62, .8, 1), 520); licht(16, 13, 3, (1, .6, .3), 260); licht(0, 0, 0, (.62, .68, .9), 1.5 if N else 1.2, 'SUN', (48, 0, 30)); licht(0, 0, 0, (1, .5, .28) if N else (.4, .55, .8), .5, 'SUN', (62, 0, -25))
    kamera(Vector((10.5, 11.5, 1.2)), (-.55, -.78, .98), 27, 42, f'/tmp/stille_szene_{v}.png', (1500, 950), (.035, .022, .020) if N else (.012, .017, .026))

TEILE = [f for n, f in list(globals().items()) if n.startswith(('N_', 'O_')) and callable(f)]
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; ziel = H.OUT
    if 'Ziel' in arg: i = arg.index('Ziel'); ziel = os.path.join(arg[i + 1], ''); del arg[i:i + 2]
    nur = [a for a in arg if a not in ('Bild', 'Szene')]; H.neu(); stoffe(); fertig = []
    for i, f in enumerate(TEILE):
        if nur and not any(f.__name__.startswith(a) for a in nur): continue
        rnd.seed(i); f(); o = H.fuege(f.__name__); fertig.append(o)
        for q in o.data.polygons: q.use_smooth = True
        o.data.set_sharp_from_angle(angle=radians(40))
    for o in fertig: print('##', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(x, 2) for x in o.dimensions], [m.name for m in o.data.materials])
    if 'Szene' in arg: szene(nur[0], {o.name[2:]: o for o in fertig})
    elif 'Bild' in arg:
        if len(fertig) == 1: o = fertig[0]; z = o.dimensions.z; ort = Vector((0, 0, sum(q[2] for q in o.bound_box) / 8)); w = max(o.dimensions) * 1.75 + .8
        else: # Kontaktbogen: nach Größe geordnet, die hohen hinten
            fertig.sort(key=lambda o: -o.dimensions.z); x = y = 0; tiefe = 0
            for o in fertig:
                b = o.dimensions.x + .9
                if x + b > 31: x = 0; y -= tiefe + 1.6; tiefe = 0
                o.location = (x + b / 2, y, 0); x += b; tiefe = max(tiefe, o.dimensions.y, o.dimensions.z * .75)
            ort = Vector((15.5, y / 2 + 1.5, 1.5)); w = 43
        for e, r, c in ((3.4, (50, 0, 35), (1, .90, .76)), (1.6, (60, 0, -120), (.6, .75, 1)), (1.0, (70, 0, -20), (1, 1, 1))): licht(0, 0, 0, c, e, 'SUN', r)
        kamera(ort, (.10 if len(fertig) > 1 else -.42, -1, .72 if len(fertig) > 1 else .55), w, 40, f"/tmp/stille_{nur[0] if nur else 'alles'}.png", (1900, 1150) if len(fertig) > 1 else (1000, 850), (.20, .22, .25))
    else:
        os.makedirs(ziel, exist_ok=True)
        for o in fertig:
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.transform(Matrix.Rotation(pi, 4, 'Z'))
            bpy.ops.export_scene.fbx(filepath=ziel + o.name + '.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
