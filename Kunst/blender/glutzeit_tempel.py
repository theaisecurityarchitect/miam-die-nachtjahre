"""Bausatz für Akt VII „Glutzeit“: G_ der Tempel der Ersten Flamme in Nandemar (Jahr 2600).
Gleiche Maße und Namen wie die N_-Teile in stille.py: Hallen.cs tauscht die Teile nach Gebiet aus. Auf der Traufe der Wände (Höhe 4.46) können Schützen stehen.
blender -b --factory-startup -P glutzeit_tempel.py [-- [Ziel ORDNER] [Bild [Teilname] | Szene | Kampf]]
(Ziel: Ausgabeordner statt des Bausatzes, Bild: Vorschau nach /tmp/tempel_<Name>.png, Szene: Raum, Kampf: runder Hof, nach /tmp/tempel_szene.png und /tmp/tempel_kampf.png)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stille as T
from stille import *
H = T.H
H.MATS.update({'Schuppenstein': (.52, .46, .38), 'Tempelgold': (.78, .52, .18), 'Glutrinne': (1, .36, .06), 'Tempelboden': (.40, .355, .30), 'Bergfels': (.34, .22, .15)})
STEIN, GOLD = 'Schuppenstein', 'Tempelgold'

# ---------------------------------------------------------------- Werkzeug: Schuppen, Drachen, Flammen, Blüten
def lanze(L, b, mat, mx, dick=.018, biege=0., n=5):
    """Wie in messer.py, aber mit festen Außenseiten: Stark gebogene Blätter wendeten sich dort manchmal um."""
    bm = bmesh.new(); V = []
    for i in range(n + 1): t = i / n; w = b * sin(pi * min(1, t * .94 + .06) ** .8) * (1 if i < n else 0) + .001; y = biege * L * t * t; V.append([bm.verts.new(p) for p in ((-w, y, t * L), (0, y - dick, t * L), (w, y, t * L), (0, y + dick, t * L))])
    for a, c in zip(V, V[1:]):
        for k in range(4): bm.faces.new((a[k], a[(k + 1) % 4], c[(k + 1) % 4], c[k]))
    return ab(bm, mat, mx, True)
def netzband(Q, mat, aussen, mx=None):
    """Vielecke in einem Netz, jedes nach aussen(Mitte) gewandt."""
    bm = bmesh.new()
    for q in Q:
        f = bm.faces.new([bm.verts.new(p) for p in q]); f.normal_update()
        if f.normal.dot(aussen(f.calc_center_median())) < 0: f.normal_flip()
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); return ab(bm, mat, mx, True)
def schuppen(xa, xb, za, zo, y, b=.25, h=.23, mat=STEIN, loecher=(), saat=0, d=.045, f=None, gold=0., aussen=None):
    """Schuppenfeld wie Drachenhaut: Blattschuppen mit Mittelgrat, jede Reihe liegt über der unteren. f biegt das Feld (u, z, Tiefe) in den Raum."""
    f = f or (lambda u, z, t: (u, y - t, z)); r = random.Random(saat); n = max(1, round((xb - xa) / b)); b = (xb - xa) / n; m = max(1, round((zo - za) / h)); h = (zo - za) / m; Q, G_ = [], []
    for k in range(m):
        z = za + k * h; oben = min(z + h * 1.42, zo)
        for i in range(n + k % 2):
            x = xa + (i + .5 - .5 * (k % 2)) * b; l, q = max(xa, x - b / 2), min(xb, x + b / 2); frei = True
            for u in loecher:
                for zz in (z, z + h * .6, oben):
                    w = weite(u, zz)
                    if w and l < w[1] + .03 and q > w[0] - .03: frei = False
            if not frei: continue
            t = d * r.uniform(.8, 1.15); ziel = G_ if r.random() < gold and q - l > b * .9 else Q; tal = lambda x_: z + h * (.50 * (abs(x_ - x) / (b / 2)) ** 2.2)
            for a, c in ((l, x), (x, q)):
                if c - a < .02: continue
                m_ = (a + c) / 2; P = [(a, oben, .004), (c, oben, .004 if c != x else .010)]
                P += [(c, tal(c) if c != x else z, t * (.62 if c != x else 1)), (m_, tal(m_), t * .88), (a, tal(a) if a != x else z, t * (.62 if a != x else 1))]; ziel.append([f(*p) for p in P])
    for L, m_ in ((Q, mat), (G_, GOLD)):
        if L: netzband(L, m_, aussen or (lambda c: Vector((0, -1, 0))))
def grat2(f, P, w, d, mat, aussen, glatt=True):
    """Band mit Mittelgrat entlang P (u, z), w(t) halbe Breite, d Höhe; f bildet (u, z, Tiefe) in den Raum ab."""
    P = [Vector((p[0], p[1], 0)) for p in (weich([(a, b, 0) for a, b in P]) if glatt else P)]; n = len(P); V = []
    for i, p in enumerate(P): q = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; q = Vector((-q.y, q.x, 0)).normalized(); b = max(.0015, w(i / (n - 1))); V.append((p - q * b, p, p + q * b, min(1, b / max(w(.5), .001))))
    netzband([[f(p.x, p.y, t) for p, t in ((a[k], 0 if k == 0 else d * (.3 + .7 * a[3])), (a[k + 1], 0 if k == 1 else d * (.3 + .7 * a[3])), (c[k + 1], 0 if k == 1 else d * (.3 + .7 * c[3])), (c[k], 0 if k == 0 else d * (.3 + .7 * c[3])))] for a, c in zip(V, V[1:]) for k in (0, 1)], mat, aussen)
def drachlein(f, g, aussen, mat=GOLD, art=0, d=.045):
    """Drachenrelief, etwa 1.0 g lang, fliegt nach +u; art ändert Schwung und Flügelschlag."""
    F_ = lambda u, z, t: f(u * g, z * g, t); s = (1, -.6, .5, -1, .8)[art % 5]; hub = (.40, .30, .46, .34, .26)[art % 5]
    P = [(-.52, .10 * s), (-.38, -.05 * s), (-.20, .05 * s), (-.02, .0), (.14, -.03), (.26, .05), (.33, .16), (.43, .17)]
    grat2(F_, P, lambda t: .062 * sin(pi * min(1, .06 + t * .92)) ** .8 * (.55 + .75 * t), d, mat, aussen)
    grat2(F_, [(.36, .19), (.44, .185), (.56, .13)], lambda t: .050 * (1 - t) + .008, d * 1.15, mat, aussen, False); grat2(F_, [(.42, .20), (.33, .27), (.27, .28)], lambda t: .014 * (1 - t), d, mat, aussen, False)
    for x0, k, e in ((.10, 1., 1.0), (-.03, .78, .7)): # zwei Flügel, je drei Finger mit eingezogenem Saum
        W = [(x0, .02), (x0 - .02 + .10 * k, hub * .75 * k), (x0 - .06 * k, hub * 1.12 * k), (x0 - .16 * k, hub * .70 * k), (x0 - .32 * k, hub * .82 * k), (x0 - .30 * k, hub * .46 * k), (x0 - .44 * k, hub * .36 * k), (x0 - .22 * k, .04)]
        netzband([[F_(*W[0], d * .7 * e), F_(*a, d * (.9 if i % 2 == 0 else .35) * e), F_(*b, d * (.35 if i % 2 == 0 else .9) * e)] for i, (a, b) in enumerate(zip(W[1:], W[2:]))], mat, aussen)
    [grat2(F_, [(x, -.02), (x + .05, -.10), (x + .11, -.11)], lambda t: .022 * (1.1 - t), d * .8, mat, aussen, False) for x in (.10, -.14)]
def flach_(mx): return lambda u, z, t: mx @ Vector((u, -t, z))
def flamme2(f, g, aussen, mat=GOLD, d=.03):
    """Zeichen des Tempels: drei Zungen über einem Blattkelch, etwa g hoch, Fuß im Ursprung."""
    F_ = lambda u, z, t: f(u * g, z * g, t)
    for P, w in (([(0, .20), (-.075, .38), (.045, .62), (-.02, .82), (.03, 1.0)], .105), ([(-.13, .22), (-.24, .36), (-.15, .52), (-.21, .70)], .066), ([(.13, .22), (.22, .33), (.14, .46), (.20, .60)], .060)): grat2(F_, P, lambda t, w=w: w * sin(pi * (.10 + .90 * t) ** .72), d, mat, aussen)
    for s in (-1, 1): grat2(F_, [(0, 0), (s * .14, .06), (s * .27, .20), (s * .34, .38)], lambda t: .042 * (1.15 - t), d, mat, aussen)
VORN = lambda c: Vector((0, -1, 0))
def flammenzeichen(mx, g, mat=GOLD, d=.03): v = mx.to_3x3() @ Vector((0, -1, 0)); flamme2(flach_(mx), g, lambda c: v, mat, d)
def bluete(mx, g=.05, mat='Asche', mitte=GOLD, n=5):
    """Kleine offene Blüte, schaut nach +Z."""
    bm = bmesh.new(); m = bm.verts.new((0, 0, -.12 * g))
    for k in range(n): a = k * 2 * pi / n; L, S_, R = [bm.verts.new((q * g * cos(a + w), q * g * sin(a + w), z * g)) for q, w, z in ((.72, -.42, .16), (1, 0, .30), (.72, .42, .16))]; bm.faces.new((m, L, S_, R))
    bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.z < 0]; ab(bm, mat, mx, True); dreh([(.20 * g, 0), (0, .16 * g)], 4, mitte, mx)
def stoffbahn(x0, x1, zo, zu, y, falten, mat, mx=None, tiefe=.055, n=20, m=5, zug=None, saum=None):
    """Schwerer Vorhang mit runden Falten; zug(t) = (links, rechts) rafft ihn nach unten hin."""
    bm = bmesh.new(); V = []
    for j in range(m + 1):
        t = j / m; a, b = zug(t) if zug else (x0, x1); V.append([bm.verts.new((lerp(a, b, i / n), y - tiefe * (.45 + .55 * t) * sin(i / n * falten * 2 * pi + .5 * t) - .02 * t, lerp(zo, zu, t) - .025 * (j == m) * cos(i / n * falten * 4 * pi))) for i in range(n + 1)])
    Q = [(a[i], a[i + 1], c[i + 1], c[i]) for a, c in zip(V, V[1:]) for i in range(n)]; [bm.faces.new(q) for q in Q]; P = [(v.co.x, v.co.y - .010, v.co.z + .05) for v in V[-1]]; ab(bm, mat, mx, True)
    if saum: karten([[(p[0], p[1], p[2] + e) for p, e in ((a, -.045), (b, -.045), (b, .045), (a, .045))] for a, b in zip(P, P[1:])], saum, mx)
def glutbett(r, z, n, saat, mx=None, hell=.6, q=(.05, .09), mat='Glut'):
    s = random.Random(saat)
    for k in range(n): a = k * 2.4; e = r * math.sqrt((k + .3) / n); splitter(s.uniform(*q), mat if s.random() < hell else 'Kohle', (mx or Matrix()) @ M(e * cos(a), e * sin(a), z + s.uniform(-.01, .015), k * 50), k + saat)
def korb(mx, r=.26, h=.42, voll=1., saat=0, n=8, einfach=False):
    """Geflochtener Kohlenkorb: Ruten, drei Wülste, zwei Griffe, Kohle darin."""
    dreh([(r * .70, 0), (r * .90, h * .38), (r, h * .97), (r * .86, h * .97), (r * .80, h * .78)], n, 'Seil', mx, .03, 4); [ring(r * q, h * z, .022, 'Leder', n, 3, mx) for q, z in ((.86, .22), (1.0, .95))[einfach:]]
    [rohr([mx @ Vector((s * r * .98, -.10, h * .92)), mx @ Vector((s * r * 1.16, -.05, h * 1.14)), mx @ Vector((s * r * 1.16, .05, h * 1.14)), mx @ Vector((s * r * .98, .10, h * .92))], .016, 'Leder', 4) for s in (-1, 1) if not einfach]
    if voll: dreh([(r * .84, h * .80), (r * .5, h * .95 * voll), (0, h * voll)], 8, 'Kohle', mx); s = random.Random(saat); [splitter(s.uniform(.06, .095), 'Kohle', mx @ M(r * .56 * cos(k * 2.4) * (k > 0), r * .56 * sin(k * 2.4) * (k > 0), h * .97 * voll, k * 50), k + saat) for k in range(3 if einfach else 5)]
def kohlen(n, x0, x1, y0, y1, saat, a=.03, b=.07): r = random.Random(saat); [splitter(r.uniform(a, b), 'Kohle', M(r.uniform(x0, x1), r.uniform(y0, y1), .025, k * 70), k + saat) for k in range(n)]
def kissen(mx, b=.34, t=.30, h=.10, mat='Fahne'):
    bm = bmesh.new(); n = 4; O, U = [[[bm.verts.new((b * (i / n - .5) * (1 - .10 * (j in (1, 2, 3)) * (i in (0, n))), t * (j / n - .5) * (1 - .10 * (i in (1, 2, 3)) * (j in (0, n))), h * (.42 + s * .5 * (sin(pi * i / n) * sin(pi * j / n)) ** .45))) for i in range(n + 1)] for j in range(n + 1)] for s in (1, -1)]
    [bm.faces.new((O[j][i], O[j][i + 1], O[j + 1][i + 1], O[j + 1][i])) for j in range(n) for i in range(n)]; bm.normal_update(); return ab(bm, mat, mx, True)
def opferschale(mx, r=.16, inhalt='bluete', saat=0):
    dreh([(r * .45, 0), (r * .30, r * .22), (r * .35, r * .34), (r * .85, r * .62), (r, r * .95), (r * .90, r * .95), (0, r * .55)], 8, GOLD, mx); q = random.Random(saat)
    if inhalt == 'bluete': [bluete(mx @ M(r * .48 * cos(k * 2.1) * (k > 0), r * .48 * sin(k * 2.1) * (k > 0), r * 1.02, k * 40, 20 * sin(k), 20 * cos(k)), r * .48, ('Banner', 'Asche', 'Goldtuch')[(k + saat) % 3]) for k in range(4)]
    elif inhalt == 'glut': [fels(r * .30, 'Glut' if k % 2 else 'Kohle', mx @ M(r * .42 * cos(k * 2.1) * (k > 0), r * .42 * sin(k * 2.1) * (k > 0), r * .85), 1, .4, k) for k in range(4)]

# ---------------------------------------------------------------- Wände: heller Kalkstein wie Drachenhaut, Goldband, Schuppenzinnen
def zinne(x, y, z, b=.20, h=.36, d=.10, mx=None):
    """Aufrechte Schuppe mit goldenem Grat."""
    P = [(-b, 0), (-b, h * .42), (-b * .78, h * .70), (0, h), (b * .78, h * .70), (b, h * .42), (b, 0)]; m = (mx or Matrix()) @ M(x, y, z)
    keile([[[(q[0], yy, q[1]) for q in P] for yy in (-d / 2, d / 2)]], STEIN, m); grat2(flach_(m @ M(0, -d / 2)), [(0, h * .10), (0, h * .5), (0, h * .86)], lambda t: b * .20 * sin(pi * (.12 + .86 * t)) + .004, .022, GOLD, lambda c: m.to_3x3() @ Vector((0, -1, 0)), False)
def halbsaeule(x, zb=.38, zo=3.90):
    m = M(x, WY + .03, 0); dreh([(.125, zb), (.095, zb + .14), (.082, zo - .32), (.13, zo - .02)], 6, STEIN, m); [rohr([m @ Vector((r * cos(a), r * sin(a), z)) for a in [-pi * i / 4 for i in range(5)]], .020, GOLD, 3) for r, z in ((.096, zb + .17), (.090, zo - .30))]
def tempelwand(saat, loecher=(), hinten=(), tief=.18, feld=(.62, 2.76), fries=True, gold=.0, rand=.10, weg=()):
    leiste(.70, .30, .23, 0, STEIN); leiste(.58, .10, .25, .30, STEIN); quader(2.0, .014, .026, GOLD, M(0, -.046, .335)); n = max(1, len(loecher))
    if loecher: [lochfeld(-1 + 2 * k / n, -1 + 2 * (k + 1) / n, .38, 4.28, u, WY, tief, STEIN, hinten[k]) for k, u in enumerate(loecher)]
    else: karten([((-1, WY, .38), (1, WY, .38), (1, WY, 4.28), (-1, WY, 4.28))], STEIN)
    [karten([((s, WY, .1), (s, .62, .1), (s, .62, 4.3), (s, WY, 4.3))], STEIN, None, (s, 0, 0)) for s in (-1, 1)]; karten([((-1, .62, 0), (1, .62, 0), (1, .62, 4.3), (-1, .62, 4.3))], STEIN, None, (0, 1, 0))
    if feld: schuppen(-1 + rand, 1 - rand, feld[0], feld[1], WY, .36, .34, STEIN, loecher, saat, .095, gold=gold)
    if fries: leiste(.50, .09, .29, 2.78, STEIN); quader(2.0, .012, .030, GOLD, M(0, .030, 2.84)); karten([((-1, WY - .004, 2.87), (1, WY - .004, 2.87), (1, WY - .004, 3.88), (-1, WY - .004, 3.88))], 'Fahne')
    leiste(.62, .12, .27, 3.88, STEIN); leiste(.98, .20, .20, 4.26, STEIN); quader(2.0, .014, .040, GOLD, M(0, -.294, 4.395)); [lanze(.34, .085, STEIN, M(-.80 + k * .4, .0, 4.27, 0, 0, 180), .05, -.12, 3) for k in range(5)]
    [halbsaeule(x) for x in (-1, 1)]; [zinne(-.75 + k * .5, -.22, 4.44, .19, .30) for k in range(4) if k not in weg]
def G_WandA(): # Schuppenrelief, darüber der Fries der fünf Drachen
    tempelwand(71, gold=.16); [drachlein(flach_(M(-.66 + k * .33, WY - .006, 3.54 if k % 2 else 3.05)), .58, VORN, GOLD, k, .06) for k in range(5)]
def G_WandB(): # Vorhang, dahinter ragt ein Kohlenkorb hervor
    u = umriss(0, .40, .72, 2.05, 3.18, 5); tempelwand(72, [u], ('Ruine',), .30, (.62, 3.74), False); lanzette_(u); quader(1.5, .03, .03, GOLD, M(0, -.16, 3.52)); [dreh([(0, -.06), (.045, 0), (0, .09)], 6, GOLD, M(s * .78, -.145, 3.535, 0, 0, s * 90)) for s in (-1, 1)]
    stoffbahn(-.72, .72, 3.50, .40, -.10, 6, 'Fahne', zug=lambda t: (-.74 + .03 * t, .74 - .70 * sin(min(1, t * 1.05) * pi / 2) ** 2.2), n=22, m=5, saum=GOLD); rohr([(-.70, -.20, 1.45), (-.30, -.235, 1.33), (.10, -.21, 1.22), (.20, -.13, 1.22)], .022, GOLD, 5)
    flammenzeichen(M(-.30, -.205, 2.10), .72, GOLD, .02); korb(M(.42, -.18, 0, 20), .28, .66, 1.06, 5); korb(M(.36, .20, .38, 60), .24, .72, 1.05, 9, einfach=True); kohlen(4, .0, .85, -.50, -.30, 4)
    lanze(.95, .055, 'Eiche', M(.72, -.16, .20, 0, 4, -6), .03, 0, 4)
def lanzette_(u, y=WY, r=.045):
    P = [(a, z) for z, a, b in u] + [(b, z) for z, a, b in u[::-1][1:]]; rohr([(x, y - .02, z) for x, z in P], r, STEIN, 5); rohr([(x, y - .065, z) for x, z in P], r * .38, GOLD, 3)
def G_WandNische(): # Opfernische mit Schalen und Blumen
    u = umriss(0, .92, .56, 1.55, 2.55, 5); tempelwand(73, [u], ('Fahne',), .30, (.62, 3.74), False); lanzette_(u, WY, .058); flammenzeichen(M(0, .385, 1.62), 1.15, GOLD, .035)
    quader(1.46, .40, .10, STEIN, M(0, .06, .82)); quader(1.48, .014, .032, GOLD, M(0, -.142, .855)); [lanze(.34, .09, STEIN, M(x, -.06, .84, 0, 0, 180), .05, -.2, 4) for x in (-.52, 0, .52)]
    opferschale(M(0, .06, .92), .19, 'bluete', 0); opferschale(M(-.40, .02, .92), .125, 'glut'); opferschale(M(.38, .04, .92), .14, 'bluete', 1); kerze(-.20, -.05, .92, .15); kerze(.20, -.06, .92, .10); kerze(.57, .0, .92, .19)
    [bluete(M(x, y, .935, k * 50), .05, ('Banner', 'Asche', 'Goldtuch')[k % 3]) for k, (x, y) in enumerate(((-.58, -.04), (-.28, -.09), (.08, -.10), (.50, -.10)))]
    r = random.Random(3); [bluete(M(r.uniform(-.6, .6), r.uniform(-.36, -.16), .02, k * 40), r.uniform(.05, .075), ('Banner', 'Asche', 'Goldtuch')[k % 3]) for k in range(6)]
def G_WandBruch(): # Riss, dahinter glüht der Heizgang
    r = random.Random(64); u = [(.50, -.06, .10), (.80, -.26, .20), (1.15, -.18, .36), (1.5, -.40, .28), (1.95, -.30, .46), (2.4, -.46, .32), (2.75, -.22, .42), (3.1, -.16, .16), (3.45, .02, .10)]; tempelwand(74, [u], (None,), .16, (.62, 3.74), False)
    karten([((-.7, .56, .45), (.7, .56, .45), (.7, .56, 3.6), (-.7, .56, 3.6))], 'Ruine'); karten([((-.6, .52, .45), (.6, .52, .45), (.34, .52, 1.5), (-.30, .52, 1.3))], 'Glutrinne') # die Glut steigt im Schacht hoch
    [rohr([(x, .44, .5), (x + .02, .42, 3.5)], .055, 'Ruine', 6) for x in (-.27, .05, .34)]; [quader(1.2, .10, .09, 'Ruine', M(0, .42, z)) for z in (1.42, 2.25, 3.0)]
    [splitter(r.uniform(.09, .15), 'Glut' if k % 3 else 'Kohle', M(r.uniform(-.28, .34), .32, .60 + .07 * (k % 4), k * 50), k) for k in range(9)]; riss([(-.30, 2.45), (-.52, 2.9), (-.40, 3.25), (-.62, 3.7)], .035, WY - .055, None, 6); riss([(.36, 1.3), (.56, 1.0), (.46, .72), (.68, .50)], .035, WY - .055, None, 4)
    for k in range(7): x = r.uniform(-.75, .75); keile([[[(-.13, 0, 0), (.13, 0, 0), (.13, 0, .16), (0, 0, .27), (-.13, 0, .16)], [(-.13, .06, 0), (.13, .06, 0), (.13, .06, .16), (0, .06, .27), (-.13, .06, .16)]]], STEIN, M(x, r.uniform(-.40, -.16), .05, r.uniform(0, 360), -70 - 20 * (k % 2), r.uniform(-20, 20)))
    aschehaufen(.62, .22, .10, M(.04, -.18, 0), 6, 'Kohle')
def G_WandNiedrig(): # Brüstung zur Kamera hin: niedrige Schuppenzinnen
    leiste(.50, .30, .27, 0, STEIN); leiste(.40, .10, .27, .42, STEIN); quader(2.0, .30, .14, STEIN, M(0, .27, .29)); quader(2.0, .012, .026, GOLD, M(0, .066, .455))
    for k in range(4): zinne(-.75 + k * .5, .27, .50, .225, .46, .13)
    for k in range(3): zinne(-.5 + k * .5, .30, .50, .15, .24, .10)

# ---------------------------------------------------------------- Boden
def boden_(P, saat, grund='Ruine', fuge=.008):
    """Platten als Vielecke über dunklem Grund, jede um die Fugenbreite eingezogen und kaum merklich gekippt."""
    q = random.Random(saat); quader(2.02, 2.02, .05, grund, M(0, 0, -.085)); O, S_ = [], []
    for p in P:
        p = [Vector((x, y)) for x, y in p]; n = len(p); I = []; flaeche = sum(p[i].x * p[(i + 1) % n].y - p[(i + 1) % n].x * p[i].y for i in range(n)); s = 1 if flaeche > 0 else -1
        for i in range(n): a = (p[i] - p[i - 1]).normalized(); b = (p[(i + 1) % n] - p[i]).normalized(); na, nb = Vector((-a.y, a.x)) * s, Vector((-b.y, b.x)) * s; m = na + nb; I.append(p[i] + m * (fuge / max(.35, 1 + na.dot(nb))))
        kx, ky, h = q.uniform(-.005, .005), q.uniform(-.005, .005), q.uniform(-.006, .002); c = sum(I, Vector((0, 0))) / n; z = lambda v: h + kx * (v.x - c.x) + ky * (v.y - c.y); O.append([(v.x, v.y, z(v)) for v in I]); S_ += [((a.x, a.y, z(a)), (b.x, b.y, z(b)), (b.x, b.y, -.036), (a.x, a.y, -.036)) for a, b in zip(I, I[1:] + I[:1])]
    karten(O, 'Tempelboden', None, (0, 0, 1))
def G_BodenA(): # vier Platten, an den Ecken eine kleine Raute, die mit den Nachbarn ganz wird
    e = .20; P = []
    for sx in (-1, 1):
        for sy in (-1, 1): P += [[(0, 0), (sx, 0), (sx, sy * (1 - e)), (sx * (1 - e), sy), (0, sy)], [(sx, sy), (sx, sy * (1 - e)), (sx * (1 - e), sy)]]
    boden_(P, 1)
def G_BodenB(): # Viertelkreise wie große Schuppen, dazwischen ein Blattstern
    P = []; n = 6; B_ = [(.86 * cos(i / n * pi / 2), .86 * sin(i / n * pi / 2)) for i in range(n + 1)]; stern = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        b = [(sx * (1 - x), sy * (1 - y)) for x, y in (B_ if k % 2 else B_[::-1])]; P.append([(sx, sy)] + b); stern += [(b[0][0], b[0][1])] + b[1:]
    P.append(stern); boden_(P, 2)
def G_BodenC(): # Raute im Quadrat, geviertelt
    P = [[(0, 0), (a, b), (c, d)] for (a, b), (c, d) in zip(((1, 0), (0, 1), (-1, 0), (0, -1)), ((0, 1), (-1, 0), (0, -1), (1, 0)))]; boden_([[(-1, 0), (0, -1), (1, 0), (0, 1)]] + [[(sx, sy), (sx, 0), (0, sy)] for sx in (-1, 1) for sy in (-1, 1)], 3)
def G_BodenD(): # Platte mit gerader Glutrinne, 2 m, läuft in Unity-Z durch
    boden_([(( s * .30, a), (s * 1, a), (s * 1, b), (s * .30, b)) for s in (-1, 1) for a, b in ((-1, 0), (0, 1))], 4)
    for s in (-1, 1): karten([((s * .30, -1, .006), (s * .20, -1, .006), (s * .20, 1, .006), (s * .30, 1, .006))], STEIN, None, (0, 0, 1)); karten([((s * .235, -1, .012), (s * .205, -1, .012), (s * .205, 1, .012), (s * .235, 1, .012))], GOLD, None, (0, 0, 1)); karten([((s * .20, -1, .010), (s * .20, 1, .010), (s * .17, 1, -.03), (s * .17, -1, -.03))], 'Ruine', None, (-s, 0, 1))
    glutbahn(.18, -.030, .012, 5, 7, 'Kohle', 4); glutbahn(.18, -.025, .012, 5, 7, 'Glutrinne', 4); r = random.Random(22); [splitter(.05 + .03 * (k % 3) / 2, 'Kohle', M(r.uniform(-.11, .11), -.9 + k * .2, -.012, k * 77, 0, 0, (1, 1, .3)), k) for k in range(10)]
def glutbahn(w, z, hub, nx, ny, mat, saat, loch=0., ende=1.):
    """Kohlenbett entlang Y; vorn und hinten gleiches Profil, damit die Stücke nahtlos aneinanderstoßen. loch: Anteil offener Felder."""
    r = random.Random(saat); H_ = lambda i, j: z + hub * abs(noise.noise(Vector((i * 1.7, (j % ny) * 1.3 + saat, saat * 1.9)))) * 1.8 * (0 < i < nx); bm = bmesh.new(); V = [[bm.verts.new((-w + 2 * w * i / nx, (-1 + 2 * j / ny) * ende, H_(i, j))) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            a, b, c, d = V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]
            for t in (((a, b, c), (a, c, d)) if (i + j) % 2 else ((a, b, d), (b, c, d))):
                if r.random() >= loch: bm.faces.new(t)
    [bm.verts.remove(v) for v in list(bm.verts) if not v.link_faces]; bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.z < 0]; ab(bm, mat)
def G_BodenSiegel(): # Flamme mit acht Strahlen im Schuppenkranz, 6 x 6 m
    keile([[[(r * cos(a), r * sin(a), z) for r, z in ((2.94, -.10), (2.94, .045), (2.90, .066), (2.50, .066), (2.46, .045), (2.46, -.10))] for a in (w, w + pi / 24)] for w in [k * pi / 24 for k in range(48)]], STEIN)
    ring(2.72, .060, .020, GOLD, 48, 4); ring(1.16, .036, .045, STEIN, 40, 5); ring(1.16, .072, .016, GOLD, 40, 4); auf = lambda c: Vector((0, 0, 1))
    for k in range(8):
        w = k * pi / 4; F_ = lambda u, z, t, w=w: Vector((z * cos(w) - u * sin(w), z * sin(w) + u * cos(w), .052 + t)); G2 = lambda u, z, t, w=w: Vector((z * cos(w + pi / 8) - u * sin(w + pi / 8), z * sin(w + pi / 8) + u * cos(w + pi / 8), .050 + t))
        grat2(F_, [(0, 1.24), (.13, 1.50), (-.07, 1.86), (.05, 2.18), (0, 2.42)], lambda t: .165 * sin(pi * (.10 + .90 * t) ** .75), .022, GOLD, auf); grat2(G2, [(0, 1.26), (-.06, 1.42), (.04, 1.62), (0, 1.80)], lambda t: .085 * sin(pi * (.10 + .90 * t) ** .75), .018, STEIN, auf)
        for q in (2.62, 2.84): karten([[(q_ * cos(w + a), q_ * sin(w + a), .0672) for q_, a in ((q - .045, e - .045), (q + .045, e), (q - .045, e + .045))] for e in (.13, .39, .66)], GOLD, None, (0, 0, 1))

# ---------------------------------------------------------------- Säulen und Becken
def wendel(z0, z1, touren, r, phase=0., n=44): return [(r * cos(phase + t * touren * 2 * pi), r * sin(phase + t * touren * 2 * pi), lerp(z0, z1, t)) for t in [i / n for i in range(n + 1)]]
def kopf_(mx, g=1.):
    """Drachenkopf, Schnauze nach -Y: Schädel, Kiefer, zwei Hörner, Augen aus Glut."""
    keile([[[(x * w * g, y * g, (z0 + z * h) * g) for x, z in ((-1, 0), (-.8, .75), (0, 1), (.8, .75), (1, 0))] for y, w, z0, h in ((.12, .10, -.05, .16), (-.04, .125, -.05, .20), (-.16, .085, -.045, .12), (-.32, .055, -.05, .085))]], GOLD, mx)
    keile([[[(x * w * g, y * g, z * g) for x, z in ((-1, z0), (1, z0), (.7, z0 - .05), (-.7, z0 - .05))] for y, w, z0 in ((.08, .09, -.055), (-.12, .07, -.085), (-.28, .042, -.12))]], GOLD, mx)
    for s in (-1, 1): rohr([mx @ Vector(p) * 1 for p in ((s * .07 * g, .04 * g, .12 * g), (s * .12 * g, .20 * g, .20 * g), (s * .10 * g, .38 * g, .19 * g))], lambda t: .030 * g * (1.05 - t), GOLD, 5); dreh([(.022 * g, 0), (0, .014 * g)], 4, 'Glut', mx @ M(s * .098 * g, -.07 * g, .06 * g, 0, 0, s * 80))
def leibkamm(P, saat=0, mat=GOLD):
    """Kleine Zacken entlang der Außenseite des gewundenen Leibs."""
    for p in P: a = math.atan2(p[1], p[0]); keile([[[(-.045, 0, .05), (.045, 0, .05), (.03, 0, -.05), (-.03, 0, -.05)], [(-.004, -.085, .075), (.004, -.085, .075), (.004, -.085, .06), (-.004, -.085, .06)]]], mat, M(p[0] + .07 * cos(a), p[1] + .07 * sin(a), p[2], grad(a) + 90))
def G_Pfeiler(): # Säule, um die sich ein Drache windet, der Kopf schaut herab
    dreh([(.50, 0), (.50, .14), (.42, .20), (.42, .34), (.33, .46)], 12, STEIN); ring(.43, .27, .020, GOLD, 12, 4); dreh([(.27, .44), (.24, 2.0), (.22, 3.9), (.30, 4.12)], 12, STEIN); ring(.235, 3.86, .022, GOLD, 12, 4)
    P = wendel(.42, 3.42, 2.35, .335, -2.6, 38); rohr(P, lambda t: .028 + .085 * sin(pi * min(1, t * .93 + .05)) ** .7, GOLD, 6); leibkamm(P[5:36:2]); q = Vector(P[-1]); a = math.atan2(q.y, q.x); m = M(.44 * cos(a + .30), .44 * sin(a + .30), 3.50, grad(a) + 100, 0, 0, 1.05); rohr([P[-1], m @ Vector((0, .10, 0))], .075, GOLD, 6); kopf_(m, 1.05)
    for k in range(6): lanze(.72, .17, STEIN, M(0, 0, 3.98, k * 60) @ M(0, .20, 0, 0, -8), .045, .22, 5)
    for k in range(6): lanze(.46, .045, GOLD, M(0, 0, 4.04, k * 60) @ M(0, .26, 0, 0, -8), .010, .22, 3)
    dreh([(.30, 4.10), (.40, 4.50), (.52, 4.62), (.52, 4.78)], 12, STEIN); ring(.525, 4.70, .020, GOLD, 12, 4)
def G_PfeilerBruch(): # in der Mitte gerissen: Die Säule ist ein Heizrohr, innen glüht es
    dreh([(.50, 0), (.50, .14), (.42, .20), (.42, .34), (.33, .46)], 12, STEIN); ring(.43, .27, .020, GOLD, 12, 4); bm = bmesh.new(); n = 12; Z_ = [1.22 + .20 * cos(i / n * 2 * pi - .8) + .07 * (i % 3) for i in range(n)]
    R = [[bm.verts.new((q * cos(i / n * 2 * pi), q * sin(i / n * 2 * pi), Z_[i] if z is None else z)) for i in range(n)] for q, z in ((.27, .44), (.25, None), (.17, None), (.17, .95))]; [bm.faces.new((R[k][i], R[k][(i + 1) % n], R[k + 1][(i + 1) % n], R[k + 1][i])) for k in range(3) for i in range(n)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    if sum(f.normal.dot(Vector((f.calc_center_median().x, f.calc_center_median().y, 0))) for f in bm.faces if f.calc_center_median().z < .85) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    ab(bm, STEIN); dreh([(.17, 1.0), (.17, 1.02), (0, 1.05)], 8, 'Kohle'); glutbett(.11, 1.06, 6, 3, None, .75, (.045, .07)); P = wendel(.42, 1.22, .72, .335, -2.6, 14); rohr(P, lambda t: .030 + .088 * t ** .55, GOLD, 6); leibkamm(P[5:14:2])
    m = M(-.18, .74, .24, -62, 90); dreh([(.235, 0), (.225, .55), (.24, 1.0)], 12, STEIN, m); q = [m @ Vector(p) for p in wendel(.08, .92, .62, .30, .4, 12)]; q = [Vector((p.x, p.y, max(.10, p.z))) for p in q]; rohr(q, .095, GOLD, 6)
    kopf_(M(.58, -.30, .10, 38, 0, 24, 1.05), 1.05); r = random.Random(6); [splitter(r.uniform(.07, .14), STEIN, M(r.uniform(.2, .75), r.uniform(-.62, .25), .05, k * 50), k) for k in range(6)]; aschehaufen(.36, .28, .05, M(.42, .2, 0), 8, 'Kohle')
def G_Saeule(): # Kandelaber mit Glutschale zwischen drei Blättern
    dreh([(.26, 0), (.26, .10), (.17, .18), (.15, .30)], 9, STEIN); ring(.20, .165, .016, GOLD, 9, 4); dreh([(.060, .28), (.085, .55), (.045, .80), (.040, 1.55), (.075, 1.68), (.040, 1.82), (.036, 2.35), (.07, 2.48)], 8, GOLD)
    [(lanze(.62, .085, STEIN, M(0, 0, .26, k * 120) @ M(0, .10, 0, 0, -3), .03, -.02, 4), rohr(weich([(.03 * cos(a), .03 * sin(a), 2.08), (.24 * cos(a), .24 * sin(a), 2.22), (.31 * cos(a), .31 * sin(a), 2.55), (.25 * cos(a), .25 * sin(a), 2.80)]), lambda t: .024 * (1.2 - .5 * t), GOLD, 5), lanze(.50, .070, GOLD, M(0, 0, 2.72, k * 120 + 60) @ M(0, .27, 0, 0, -4), .014, .18, 4)) for k in range(3) for a in (radians(k * 120 + 150),)]
    dreh([(.05, 2.44), (.17, 2.52), (.27, 2.68), (.28, 2.76), (.25, 2.76), (.19, 2.66), (0, 2.64)], 12, GOLD); glutbett(.17, 2.72, 7, 5, None, .75, (.05, .075))
def G_Feuerbecken(): # Goldschale auf drei Drachenklauen
    dreh([(.36, 0), (.36, .06), (.30, .10), (.12, .13), (0, .13)], 12, STEIN); dreh([(.04, .74), (.20, .78), (.36, .90), (.42, 1.06), (.43, 1.13), (.39, 1.13), (.31, 1.03), (0, .98)], 16, GOLD, None, .025, 8); ring(.43, 1.12, .018, GOLD, 16, 4)
    for k in range(3):
        m = M(0, 0, 0, k * 120); rohr([m @ Vector(p) for p in weich([(0, .27, .13), (0, .19, .32), (0, .12, .55), (0, .24, .76), (0, .40, .90)])], lambda t: .050 * (1.25 - .55 * t), GOLD, 6)
        [rohr([m @ Vector(p) for p in ((x * .3, .27, .15), (x * .9, .37, .15), (x, .45, .075))], lambda t: .034 * (1.15 - .85 * t), GOLD, 5) for x in (-.09, 0, .09)]
    glutbett(.27, 1.08, 10, 7, None, .7, (.06, .09))

# ---------------------------------------------------------------- Tore
def G_Bogentor(): # Säulenbogen, darüber in Gold der Satz, den alle für ein Lob halten
    for s in (-1, 1):
        stein(.72, .82, .34, STEIN, M(s * 2.27, 0, 0), .04, .004); quader(.54, .62, 3.02, STEIN, M(s * 2.33, 0, .32)); schuppen(s * 2.33 - .27, s * 2.33 + .27, .40, 2.95, -.31, .27, .26, saat=int(5 + s), d=.045); quader(.62, .70, .12, STEIN, M(s * 2.33, 0, 3.0)); quader(.63, .012, .03, GOLD, M(s * 2.33, -.352, 3.04))
        dreh([(.17, .34), (.10, .48), (.09, 2.2), (.18, 2.52)], 8, STEIN, M(s * 2.05, -.22, 0)); P = [(x + s * 2.05, y - .22, z) for x, y, z in wendel(.50, 2.42, 2.2, .105, 0, 22)]; rohr(P, .030, GOLD, 4)
        quader(.50, .56, 1.25, STEIN, M(s * 2.33, .02, 3.12)); drachlein(lambda u, z, t, s=s: Vector((s * 2.33 - s * u, -.262 - t, 3.62 + z)), .56, VORN, GOLD, 0, .045)
    for r, y, m in ((.17, 0, STEIN), (.07, -.24, STEIN), (.07, .24, STEIN), (.024, -.31, GOLD)): rohr([(x, y, z + .3) for x, z in spitzbogen(2.06, 2.3, 4.05, 12)], r, m, 6 if r > .03 else 4)
    # Zwickel zwischen Bogen und Balken
    L = [(x, z + .3) for x, z in spitzbogen(2.10, 2.3, 4.05, 12)]; Q = [((a[0], y, a[1]), (b[0], y, b[1]), (b[0], y, 4.42), (a[0], y, 4.42)) for y in (-.16, .16) for a, b in zip(L, L[1:]) if a[0] != b[0]]; karten(Q[:len(Q) // 2], STEIN); karten(Q[len(Q) // 2:], STEIN, None, (0, 1, 0))
    leiste(.62, .10, .0, 4.36, STEIN, 5.2); quader(4.96, .46, .50, STEIN, M(0, 0, 4.46)); karten([((-2.36, -.236, 4.50), (2.36, -.236, 4.50), (2.36, -.236, 4.92), (-2.36, -.236, 4.92))], 'Basalt'); r = random.Random(2600); karten(schrift(r, -2.20, -.10, 4.61, .20, -.245) + schrift(r, .12, 2.22, 4.61, .20, -.245), GOLD)
    [quader(4.80, .03, .024, GOLD, M(0, -.245, z)) for z in (4.485, 4.915)]; [quader(.024, .03, .43, GOLD, M(s * 2.37, -.245, 4.49)) for s in (-1, 1)]; leiste(.66, .10, .0, 4.95, STEIN, 5.24)
    [zinne(-2.2 + k * .55, -.10, 5.04, .19, .24, .16) for k in range(9) if k != 4]; flammenzeichen(M(0, -.16, 5.02), .62, GOLD, .05); keile([[[(x, y, 5.02 + z) for x, z in ((-.24, 0), (-.26, .24), (0, .66), (.26, .24), (.24, 0))] for y in (-.15, .10)]], STEIN)
def G_Siegeltuer(): # zweiflügelige Goldtür, die Klinke nur außen
    for s in (-1, 1):
        halbtuer(1.82, 2.5, 4.55, .20, GOLD, M(s * 1.82, 0, 0), -s, 14); rand = umriss(0, .10, 1.74, 2.42, 4.42, 9)
        # Schuppen aus Gold, auf jedem Flügel bis an den Bogen
        def innen(u, z): w = weite(rand, z); return w and abs(u) < w[1]
        S.rnd.seed(3); h, b = .36, .38; Q = []
        for k in range(12):
            z = .16 + k * h
            for i in range(5):
                x = .20 + (i + .5 * (k % 2)) * b; u = s * x
                if not (innen(x + b * .40, z + h * 1.0) and innen(x + b * .40, z)) or x < .12: continue
                if x ** 2 + (z + .16 - 2.10) ** 2 < .80: continue
                for a, c in ((x - b / 2, x), (x, x + b / 2)): q = a if c == x else c; Q.append([(s * x, -.012, z + h * 1.3), (s * q, -.012, z + h * 1.3), (s * q, -.050, z + h * .45), (s * (q + x) / 2, -.080, z + h * .12), (s * x, -.10, z)])
        netzband(Q, GOLD, VORN); rohr([(s * 1.80, -.02, .04), (s * 1.80, -.02, 2.5)], .035, GOLD, 5); [quader(1.74, .05, .11, GOLD, M(s * .91, -.02, z)) for z in (.05,)]
        rohr([(s * .30, -.04, 1.05), (s * .30, -.15, 1.06), (s * .30, -.15, 1.52), (s * .30, -.04, 1.53)], .030, 'Eisen', 6); [dreh([(.075, 0), (.05, .03), (0, .04)], 8, 'Eisen', M(s * .30, -.045, z, 0, 90)) for z in (1.05, 1.53)]
    bogen(1.76, 2.46, 4.46, .050, GOLD, M(0, -.01, 0), 5, 12); rohr([(0, -.03, .03), (0, -.03, 4.45)], .024, 'Leere', 4)
    for q, d in ((.76, .040), (.66, .018)): rohr([(q * cos(a), -.05, 2.10 + q * sin(a)) for a in [i / 32 * 2 * pi for i in range(33)]], d, GOLD, 5)
    dreh([(.66, 0), (.62, .02), (0, .02)], 32, 'Basalt', M(0, -.012, 2.10, 0, 90)); flammenzeichen(M(0, -.04, 1.58), 1.02, GOLD, .05)
    for k in range(8): a = k * pi / 4 + pi / 8; dreh([(0, 0), (.050, 0), (.03, .035), (0, .045)], 6, 'Glut', M(.71 * cos(a), -.06, 2.10 + .71 * sin(a), 0, 90))
def bogenring(cx, cy, r0, r1, z0, z1, a0, a1, n, mat, deckel=True):
    """Stufe eines Halbrunds: Vorderseite innen, Trittfläche, Stirnseiten."""
    W = [a0 + (a1 - a0) * i / n for i in range(n + 1)]; P = lambda r, a, z: (cx + r * cos(a), cy + r * sin(a), z); Q = []
    for a, b in zip(W, W[1:]): Q += [(P(r0, a, z0), P(r0, b, z0), P(r0, b, z1), P(r0, a, z1))] + ([(P(r0, a, z1), P(r0, b, z1), P(r1, b, z1), P(r1, a, z1))] if deckel else [])
    netzband(Q, mat, lambda c: Vector((cx - c.x, cy - c.y, 2 * (r0 + .02 < math.hypot(c.x - cx, c.y - cy)) * 4)))
    for a, s in ((W[0], -1), (W[-1], 1)): netzband([(P(r0, a, z0), P(r1, a, z0), P(r1, a, z1), P(r0, a, z1))], mat, lambda c, a=a, s=s: Vector((-sin(a) * s, cos(a) * s, 0)))
def G_Siegelring(): # Halbrund mit leeren Sitzstufen, dahinter der Säulengang und die große Flamme
    cy = -1.36; R0, R1 = 1.50, 3.24; n = 5; dr = (R1 - R0) / n; hs = .40; a0, a1 = -.02, pi + .02; W = 17 # halber Öffnungswinkel der Treppe in Grad
    for k in range(n):
        r = R0 + k * dr
        for b0, b1 in ((a0, pi / 2 - radians(W) * R0 / r), (pi / 2 + radians(W) * R0 / r, a1)):
            bogenring(0, cy, r, r + dr + .02, 0, (k + 1) * hs, b0, b1, 10, STEIN); e = [b0 + (b1 - b0) * i / 10 for i in range(11)]; rohr([(r * cos(a), cy + r * sin(a), (k + 1) * hs - .035) for a in e], .022, GOLD, 3)
            bogenring(0, cy, r - .035, r + .02, (k + 1) * hs - .09, (k + 1) * hs + .004, b0, b1, 10, STEIN)
    for k in range(10): y = cy + R0 - .06 + k * dr / 2; quader(.98, dr * .62, (k + 1) * hs / 2, STEIN, M(0, y + dr * .31, 0)) # Treppe in der Mitte
    [rohr([(s * .53, cy + R0 - .02, .30), (s * .53, cy + R1 - .05, 2.25)], .055, STEIN, 6) for s in (-1, 1)]; [rohr([(s * .53, cy + R0 - .05, .37), (s * .53, cy + R1 - .08, 2.32)], .018, GOLD, 4) for s in (-1, 1)]
    top = n * hs; bogenring(0, cy, R1 + .02, 4.10, 0, top + .10, a0, a1, 24, STEIN); [bogenring(0, cy, 4.10, 4.12, top, 4.62, a0, a1, 24, STEIN, False)]
    # Rückseite und Stirnen
    netzband([[(4.25 * cos(a), cy + (4.25 if y else 4.25) * sin(a), z) for a, z, y in ((b, 0, 1), (c, 0, 1), (c, 5.2, 1), (b, 5.2, 1))] for b, c in [(i * pi / 16, (i + 1) * pi / 16) for i in range(16)]], STEIN, lambda c: Vector((c.x, c.y - cy, 0)))
    [quader(.20, .10, 5.60, STEIN, M(s * 4.16, cy - .11, 0)) for s in (-1, 1)] # Stirn der Rückwand
    # Säulengang: acht Säulen, dazwischen hohe Spitzbögen, in den Feldern Schuppen
    A = [radians(8 + k * 164 / 7) for k in range(8)]; Rs = 3.62
    for a in A:
        m = M(Rs * cos(a), cy + Rs * sin(a), top + .08); dreh([(.17, 0), (.12, .14), (.10, 1.95), (.19, 2.30)], 8, STEIN, m); [ring(q, z, .022, GOLD, 8, 3, m) for q, z in ((.125, .17), (.115, 1.92))]
    for a, b in zip(A, A[1:]):
        w = Rs * sin((b - a) / 2) - .06; c = (a + b) / 2; mitte = abs(c - pi / 2) < .05; q = Rs * cos((b - a) / 2); m = M(q * cos(c), cy + q * sin(c), top + 2.08, grad(c) - 90); m2 = M(4.06 * cos(c), cy + 4.06 * sin(c), top + .2, grad(c) - 90)
        bogen(w, .0, .72, .065, STEIN, m, 4, 5); bogen(w, .0, .72, .020, GOLD, m @ M(0, -.062), 3, 5); L = spitzbogen(w, 0, .72, 5)[1:-1]; karten([((p[0], .0, p[1]), (o[0], .0, o[1]), (o[0], 0, .80), (p[0], 0, .80)) for p, o in zip(L, L[1:])], STEIN, m, m.to_3x3() @ Vector((0, -1, 0)))
        if not mitte: scheibe(.42, 1.62, 2.30, 'Fahne', m2, 5); flammenzeichen(m2 @ M(0, -.02, .52), 1.05, GOLD, .03)
    # Gebälk über dem Säulengang mit dem Fries der Drachen
    for r0, r1, z0, z1 in ((3.46, 4.12, 4.88, 5.04), (3.52, 4.12, 5.04, 5.56), (3.38, 4.25, 5.56, 5.74)): bogenring(0, cy, r0, r1, z0, z1, a0, a1, 24, STEIN)
    [rohr([(q * cos(a), cy + q * sin(a), z) for a in [a0 + (a1 - a0) * i / 24 for i in range(25)]], .022, GOLD, 4) for q, z in ((3.455, 4.97), (3.375, 5.68))]
    for k in range(7):
        if k == 3: continue
        s = 1 if k < 3 else -1; mitte = radians(19.7 + k * 164 / 7); drachlein(lambda u, z, t, s=s, mitte=mitte: Vector(((3.51 - t) * cos(mitte + s * u / 3.5), cy + (3.51 - t) * sin(mitte + s * u / 3.5), 5.20 + z)), .98, lambda c: Vector((-c.x, cy - c.y, 0)), GOLD, k, .06)
    for k in range(13):
        a = radians(6 + k * 14)
        if abs(a - pi / 2) > .30: zinne(0, 0, 0, .24, .46, .13, M(3.62 * cos(a), cy + 3.62 * sin(a), 5.72, grad(a) - 90))
    # in der Mitte das Tor der Glutwahrer, darüber die große Flamme aus Gold
    y = cy + 3.56; quader(1.96, .80, 6.30 - top, STEIN, M(0, y + .22, top)); [quader(.30, .30, 6.52 - top, STEIN, M(s * .98, y - .16, top)) for s in (-1, 1)]; [ring(.20, 0, .02, GOLD, 4, 4, M(s * .98, y - .16, z, 45)) for s in (-1, 1) for z in (top + .3, 6.2)]
    scheibe(.62, 1.70, 2.55, 'Leere', M(0, y - .19, top + .10), 7); bogen(.66, 1.70, 2.62, .070, STEIN, M(0, y - .20, top + .10), 6, 7); bogen(.72, 1.72, 2.72, .026, GOLD, M(0, y - .26, top + .10), 4, 7); keile([[[(x, yy, 6.28 + z) for x, z in ((-1.24, 0), (-1.24, .16), (-.62, .62), (0, 1.72), (.62, .62), (1.24, .16), (1.24, 0))] for yy in (y - .30, y + .62)]], STEIN)
    rohr([(x, y - .31, 6.30 + z) for x, z in ((-1.24, .16), (-.62, .62), (0, 1.72), (.62, .62), (1.24, .16))], .030, GOLD, 4); flammenzeichen(M(0, y - .22, 4.82), 1.45, GOLD, .07); flammenzeichen(M(0, y - .32, 6.42), .95, GOLD, .06); lanze(.50, .09, GOLD, M(0, y + .15, 7.86), .03, 0, 4)
    [stoffbahn(s * .10, s * .60, top + 2.05, top + .12, y - .21, 2.5, 'Goldtuch', zug=lambda t, s=s: (s * (.03 + .30 * t ** 1.6), s * .60), n=10, m=4) for s in (-1, 1)]
    # Endpfosten mit Glutschalen, beide aus
    for s in (-1, 1):
        x = s * 3.70; quader(1.06, .30, 2.42, STEIN, M(x, cy - .13, 0)); schuppen(x - .50, x + .50, .30, 2.15, cy - .28, .25, .25, saat=int(8 + s), d=.045); quader(1.14, .42, .16, STEIN, M(x, cy - .12, 2.36)); quader(1.15, .012, .032, GOLD, M(x, cy - .332, 2.42)); quader(1.12, .40, .22, STEIN, M(x, cy - .14, 0)); m = M(x, cy - .12, 2.52); dreh([(.10, 0), (.07, .10), (.22, .22), (.30, .38), (.26, .38), (.18, .28), (0, .26)], 12, GOLD, m); [splitter(.07, 'Kohle', m @ M(.12 * cos(k * 2.1), .12 * sin(k * 2.1), .34), k) for k in range(4)]
    # was liegen blieb: Kissen, eine Schale, Blüten
    def sitz(k, w, dz=.0): r = R0 + (k + .55) * dr; a = radians(w); return M(r * cos(a), cy + r * sin(a), (k + 1) * hs + dz, w - 90)
    [kissen(sitz(k, w), mat=m) for k, w, m in ((1, 38, 'Fahne'), (3, 52, 'Goldtuch'), (2, 141, 'Fahne'), (0, 150, 'Goldtuch'), (4, 128, 'Fahne'), (4, 24, 'Fahne'))]; opferschale(sitz(2, 47), .13, 'bluete', 2); r = random.Random(5); [bluete(sitz(r.randrange(5), r.choice((r.uniform(12, 66), r.uniform(114, 168))), .015), r.uniform(.05, .08), ('Banner', 'Asche', 'Goldtuch')[k % 3]) for k in range(16)]

# ---------------------------------------------------------------- Herd, Beiwerk
def G_Glutschrein(): # der kleine Herd: gemauert, kniehoch, ringsum eine Bank zum Wärmen
    r = random.Random(12); ringe = 4; n = 13
    for k in range(ringe): # Lagen aus einzelnen Lehmziegeln, von Hand gesetzt
        for i in range(n):
            a = (i + .5 * (k % 2)) / n * 2 * pi; b = 2 * pi / n * .47; ra, ri = .50 + r.uniform(-.012, .016), .34; z0, z1 = k * .125, k * .125 + .115 + r.uniform(-.004, .006)
            L = [[(q * cos(a + s * b), q * sin(a + s * b), z) for q, z in ((ra, z0), (ra, z1), (ri, z1), (ri, z0))] for s in (-1, 1)]; keile([L], 'Leder' if r.random() < .16 else 'Bergfels')
    dreh([(.485, 0), (.485, .47), (.36, .47), (.35, .30)], 13, 'Ruine'); dreh([(.36, .37), (.20, .41), (0, .43)], 10, 'Kohle'); glutbett(.29, .43, 20, 4, None, .74, (.055, .090))
    # Bank in vier Bögen, dazwischen kommt man an die Glut
    for k in range(4):
        W = [radians(k * 90 + 12 + i * 11) for i in range(7)]; keile([[[(q * cos(a), q * sin(a), z) for q, z in ((.80, .22), (.80, .31), (.83, .33), (1.05, .33), (1.08, .31), (1.08, .22))] for a in W]], STEIN); [keile([[[(q * cos(a), q * sin(a), z) for q, z in ((.85, 0), (.84, .22), (1.04, .22), (1.03, 0))] for a in (W[i] - .09, W[i] + .09)]], STEIN) for i in (1, 5)]
    kissen(M(.94 * cos(.62), .94 * sin(.62), .325, 125), .30, .25, .09, 'Fahne'); kissen(M(.94 * cos(2.0), .94 * sin(2.0), .325, 205), .30, .25, .09, 'Goldtuch'); W = [radians(200 + i * 9) for i in range(6)]
    bm = bmesh.new(); V = [[bm.verts.new((q * cos(a), q * sin(a), z + .008 * (i % 2))) for q, z in ((.785, .15 + .02 * (i % 3)), (.785, .335), (.94, .352), (1.095, .335), (1.10, .10 + .025 * (i % 2)))] for i, a in enumerate(W)]; [bm.faces.new((x[j], x[j + 1], y[j + 1], y[j])) for x, y in zip(V, V[1:]) for j in range(4)]; bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.z < -.01 or (abs(f.normal.z) < .3 and f.normal.dot(Vector((*f.calc_center_median().xy, 0)) * (1 if f.calc_center_median().xy.length > .9 else -1)) < 0)]; ab(bm, 'Banner', None, True) # eine Decke, für wen auch immer
    napf(.94 * cos(5.35), .94 * sin(5.35), .33, g=.85); napf(.90 * cos(5.65), .90 * sin(5.65), .33, g=.7); dreh([(.05, 0), (.09, .06), (.085, .16), (.045, .20), (.055, .24)], 8, 'Leder', M(.62, -.05, .0)); [splitter(.045, 'Kohle', M(.62 * cos(a), .62 * sin(a), .03, a * 40), int(a * 9)) for a in (1.6, 3.0, 4.6)]
def G_Kokon(): # Kohlenhaufen unter einem Festtuch
    bm = bmesh.new(); n, m = 14, 9; r = random.Random(4); hoch = lambda x, y: .80 * max(0, 1 - (x / .74) ** 2 - (y / .56) ** 2) ** .62; G_ = []
    K = [[Vector((.74 * q * cos(a), .56 * q * sin(a), hoch(.74 * q * cos(a), .56 * q * sin(a)) * .96)) for a in [i / 14 * 2 * pi for i in range(14)]] for q in (.12, .45, .72, .90, 1.0)]; netzband([(a[i], a[(i + 1) % 14], b[(i + 1) % 14], b[i]) for a, b in zip(K, K[1:]) for i in range(14)], 'Kohle', lambda c: Vector((c.x, c.y, .4)))
    [splitter(r.uniform(.055, .105), 'Kohle', M(x, y, hoch(x, y) * .94 + .02, k * 50), k) for k, (x, y) in enumerate([(.74 * q * cos(a), .56 * q * sin(a)) for a, q in [(3.35 + .165 * i, (.50, .95, .72, 1.12)[i % 4] * r.uniform(.94, 1.06)) for i in range(18)]])]
    for j in range(m + 1): # das Tuch deckt hinten alles, vorn hat es jemand zu kurz gezogen
        y = -.16 + .74 * j / m; G_.append([bm.verts.new((x, y - .10 * (1 - j / m) * sin(i * 1.1), max(.018, hoch(x * .93, y * .9) + .035 + .022 * sin(i * 1.9 + j * .7)))) for i in range(n + 1) for x in (-.78 + 1.56 * i / n,)])
    [bm.faces.new((G_[j][i], G_[j][i + 1], G_[j + 1][i + 1], G_[j + 1][i])) for j in range(m) for i in range(n)]; P = [v.co.copy() for v in G_[0]]; ab(bm, 'Goldtuch', None, True); netzband([(a + Vector((0, -.012, .012)), b + Vector((0, -.012, .012)), b + Vector((0, .055, .055)), a + Vector((0, .055, .055))) for a, b in zip(P, P[1:])], 'Fahne', lambda c: Vector((0, -.5, 1)))
    [bluete(M(x, y, hoch(x * .93, y * .9) + .050, k * 40), .06, ('Banner', 'Asche')[k % 2]) for k, (x, y) in enumerate(((-.3, .12), (.1, .02), (.36, .18), (-.05, .28)))]; rohr([(.30, -.56, .05), (.62, -.12, .92)], .020, 'Eiche', 5)
def G_Netz(): # Festgirlande, 2 m breit
    f = lambda t: Vector((-1 + 2 * t, -.05, .72 - .34 * sin(t * 2 * pi) ** 2)); rohr([f(i / 16) for i in range(17)], .022, 'Gruentuch', 4); r = random.Random(3)
    for k in range(20): t = (k + .5) / 20; p = f(t); lanze(r.uniform(.15, .21), .042, 'Gruentuch', M(p.x, p.y - .015, p.z, r.uniform(-30, 30), r.uniform(0, 30), 180 + (58 if k % 2 else -58)), .010, 0, 3)
    [bluete(M(*f(t), 0, 90) @ M(0, 0, .045, k * 30), .080 if k % 2 else .062, ('Banner', 'Asche', 'Goldtuch')[k % 3]) for k, t in enumerate((.06, .16, .25, .34, .43, .5, .57, .66, .75, .84, .94))]; [stoffbahn(x - .07, x + .07, .72, .06, -.055, 1, m, tiefe=.02, n=4, m=3) for x, m in ((-.97, 'Fahne'), (0, 'Goldtuch'), (.97, 'Fahne'))]
def G_Gras(): # Blütenblätter und Asche
    aschehaufen(.22, .16, .018, M(-.04, .05, 0), 2, 'Asche', 4); r = random.Random(9); [bluete(M(r.uniform(-.24, .24), r.uniform(-.24, .24), .018, k * 70, r.uniform(-20, 20)), r.uniform(.040, .060), ('Banner', 'Goldtuch', 'Asche')[k % 3]) for k in range(5)]; [lanze(r.uniform(.05, .08), .022, ('Banner', 'Goldtuch')[k % 2], M(r.uniform(-.25, .25), r.uniform(-.26, .26), .012 + .003 * k, r.uniform(0, 360), -84), .003, .25, 2) for k in range(9)]; [splitter(.022, 'Kohle', M(r.uniform(-.2, .2), r.uniform(-.2, .2), .012), k) for k in range(3)]
def G_Schutt(): # umgestürzter Opfertisch
    m = M(-.06, .24, .60, 14, -78); keile([[[(x, y, z) for x, y in ((-.78, -.42), (.78, -.42), (.84, 0), (.78, .42), (-.78, .42), (-.84, 0))] for z in (0, .10)]], STEIN, m); rohr([m @ Vector(p) for p in ((-.78, -.43, .05), (.78, -.43, .05), (.85, 0, .05), (.78, .43, .05), (-.78, .43, .05), (-.85, 0, .05), (-.78, -.43, .05))], .020, GOLD, 4); flammenzeichen(m @ M(0, -.36, .105, 0, -90), .70, GOLD, .02)
    [dreh([(.10, 0), (.06, .10), (.055, .42), (.11, .56)], 8, STEIN, q) for q in (m @ M(-.52, .05, -.55), M(.62, -.10, .10, 40, 90))]; stoffbahn(-.36, .36, 0, -.92, 0, 3, 'Fahne', M(-.12, -.12, .30, 18, -62), n=14, m=4, saum=GOLD)
    opferschale(M(.44, -.46, .14, 0, 70, 20), .17, None); opferschale(M(-.62, -.42, .0, 0), .14, 'bluete', 1); r = random.Random(12); [splitter(r.uniform(.05, .12), STEIN, M(r.uniform(-.75, .85), r.uniform(-.6, .55), .05, k * 47), k) for k in range(8)]; [bluete(M(r.uniform(-.6, .8), r.uniform(-.75, -.35), .02, k * 40), r.uniform(.05, .08), ('Banner', 'Asche', 'Goldtuch')[k % 3]) for k in range(9)]
def G_Grab(): # Schrein eines Glutwahrers: Steinbett, am Kopf die Tafel mit der Flamme, darauf sein Schuppenmantel
    stein(1.10, 1.78, .16, STEIN, M(), .03, .002); stein(.84, 1.52, .46, STEIN, M(0, -.06, .15), .03, .002, .96); stein(1.0, 1.66, .13, STEIN, M(0, -.06, .60), .04, .002); [quader(.012, 1.5, .026, GOLD, M(s * .502, -.06, .655)) for s in (-1, 1)]; quader(.9, .012, .026, GOLD, M(0, -.892, .655))
    schuppen(-.40, .40, .20, .60, -.80, .27, .20, saat=3, d=.03); schuppen(-.34, .34, -.72, .40, 0, .23, .20, GOLD, (), 5, .030, lambda u, y_, t: Vector((u, y_, .752 + t + .05 * (1 - (u / .36) ** 2))), aussen=lambda c: Vector((0, 0, 1)))
    P = [(x, z + .16) for x, z in spitzbogen(.46, 1.30, 1.94, 6)]; keile([[[(x, y, z) for x, z in P] for y in (.70, .86)]], STEIN); keile([[[(x * .80, y, .24 + (z - .16) * .92) for x, z in P] for y in (.71, .685)]], 'Fahne'); rohr([(x * .84, .690, .22 + (z - .16) * .95) for x, z in P], .020, GOLD, 4); flammenzeichen(M(0, .685, .88), 1.0, GOLD, .035)
    kerze(-.40, .52, .73, .15); kerze(-.30, .58, .73, .09); kerze(.40, .54, .73, .20); opferschale(M(.36, -1.02 + .12, .0), .13, 'glut'); [bluete(M(x, y, z, k * 50), .06, ('Banner', 'Asche', 'Goldtuch')[k % 3]) for k, (x, y, z) in enumerate(((-.42, -.70, .75), (-.44, -.3, .75), (.43, .1, .75), (-.3, -.93, .02), (.05, -.94, .02)))]

# ---------------------------------------------------------------- hinter der Mauer
def G_Haus(): # Tempelturm: Schuppenmauer, Fries, darüber der Rauchabzug wie eine Knospe
    quader(3.4, 2.6, 6.95, STEIN, M(0, 1.5, -1)); U = [(-1.0, 4.62), (0, 4.62), (1.0, 4.62)]; L = [umriss(x, z, .24, .62, 1.02, 5) for x, z in U]; schuppen(-1.5, 1.5, 4.50, 5.72, .20, .25, .25, loecher=L, saat=81, d=.055)
    for i, (x, z) in enumerate(U): scheibe(.22, .62, 1.0, 'Fenster' if i == 1 else 'Leere', M(x, .16, z), 5); bogen(.25, .62, 1.05, .050, STEIN, M(x, .15, z), 4, 4); bogen(.25, .62, 1.05, .018, GOLD, M(x, .10, z), 3, 4)
    [dreh([(.20, 3.4), (.17, 3.6), (.155, 5.6), (.22, 5.9)], 8, STEIN, M(s * 1.68, .22, 0)) for s in (-1, 1)]; [quader(3.9 - .14 * k, 3.0 - .10 * k, .16, STEIN, M(0, 1.45, 5.93 - .15 * k)) for k in range(2)]; quader(3.92, .012, .05, GOLD, M(0, -.055, 5.98)); quader(.012, 3.0, .05, GOLD, M(-1.955, 1.45, 5.98)); quader(.012, 3.0, .05, GOLD, M(1.955, 1.45, 5.98))
    [zinne(-1.62 + k * .54, .06, 6.08, .22, .42, .12) for k in range(7)]; [zinne(0, 0, 0, .22, .42, .12, M(s * 1.82, .62 + k * .54, 6.08, s * 90)) for k in range(4) for s in (-1, 1)]
    m = M(0, 1.5, 0); dreh([(1.12, 6.05), (1.12, 6.25), (.98, 6.35), (.92, 7.15), (1.08, 7.30), (1.08, 7.42)], 8, STEIN, m); ring(1.08, 7.36, .030, GOLD, 8, 4, m)
    for k in range(8): a = k * 45 + 22.5; scheibe(.17, .34, .60, 'Fenster', m @ M(0, 0, 6.45, a) @ M(0, -.905, 0), 4); lanze(1.62, .44, 'Dach', m @ M(0, 0, 7.30, a) @ M(0, -1.02, 0, 0, 0), .07, .30, 5); lanze(1.55, .035, GOLD, m @ M(0, 0, 7.36, a) @ M(0, -1.09, 0, 0, 0), .014, .30, 5)
    dreh([(.80, 7.40), (.46, 8.30), (.34, 9.05), (.42, 9.20), (.42, 9.32), (.32, 9.32), (.28, 9.0), (0, 8.95)], 8, STEIN, m); ring(.42, 9.26, .026, GOLD, 8, 4, m); fels(.22, 'Glut', m @ M(0, 0, 9.05), 1, .4, 2)
def G_HausB(): # Pilgerhaus: Laube mit Spitzbögen, steiles Schuppendach, ein Licht brennt
    quader(2.7, 2.3, 5.75, STEIN, M(0, 1.35, 0)); quader(2.86, 2.46, .5, STEIN, M(0, 1.35, 0)); [quader(2.94, .5, .14, STEIN, M(0, .20, z)) for z in (3.55, 5.62)]; quader(2.95, .012, .036, GOLD, M(0, -.052, 3.60))
    for x, l in ((-.86, 'Leere'), (0, 'Fenster'), (.86, 'Fenster')): scheibe(.31, 1.0, 1.52, l, M(x, .185, 3.98), 5); bogen(.34, 1.0, 1.58, .055, STEIN, M(x, .15, 3.98), 5, 5); rohr([(x, .165, 3.98), (x, .165, 5.4)], .014, GOLD, 4)
    [dreh([(.10, 3.7), (.065, 3.85), (.06, 4.85), (.11, 5.05)], 7, STEIN, M(x, .06, 0)) for x in (-1.28, -.43, .43, 1.28)]; stoffbahn(-1.25, -.47, 4.72, 3.9, .06, 3, 'Goldtuch', n=12, m=3)
    # Dach: geschwungene Traufe, Schuppen aus Schiefer, First mit Drachenköpfen
    D = [(1.72, 5.62), (1.40, 5.86), (.95, 6.62), (.45, 7.75), (0, 8.72)]; y0, y1 = -.18, 2.72
    keile([[[(x, y, z) for x, z in D] + [(-x, y, z) for x, z in D[-2::-1]] for y in (.12, 2.55)]], STEIN)
    for s in (-1, 1):
        for (xa, za), (xb, zb) in zip(D, D[1:]): karten([((s * xa, y0, za + .05), (s * xa, y1, za + .05), (s * xb, y1, zb + .05), (s * xb, y0, zb + .05))], 'Dach', None, (s, 0, .6)); karten([((s * xa, y0, za - .06), (s * xb, y0, zb - .10), (s * xb, y0, zb + .05), (s * xa, y0, za + .05))], STEIN)
        rohr([(s * x, y0 - .02, z + .05) for x, z in D], .050, GOLD, 5); L = [0]; [L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1])) for a, b in zip(D, D[1:])]
        def dach(u, w, t, s=s): i = max(j for j in range(4) if L[j] <= w + 1e-6); q = (w - L[i]) / (L[i + 1] - L[i]); a, b = D[i], D[i + 1]; n = Vector((b[1] - a[1], 0, a[0] - b[0])).normalized(); return Vector((s * (lerp(a[0], b[0], q) + n.x * t), u, lerp(a[1], b[1], q) + .055 + n.z * t))
        schuppen(y0, y1, .02, L[-1] - .02, 0, .42, .40, 'Dach', (), 9, .055, dach, aussen=lambda c, s=s: Vector((s, 0, .6)))
    rohr([(0, y0 - .05, 8.80), (0, y1 + .05, 8.80)], .075, GOLD, 6); kopf_(M(0, y0 - .06, 8.86, 0, 0, 0, 1.5), 1.0); flammenzeichen(M(0, .10, 6.15), 1.5, GOLD, .05); quader(.52, .52, 2.6, STEIN, M(.78, 1.75, 6.6)); quader(.62, .62, .14, STEIN, M(.78, 1.75, 9.1)); quader(.36, .36, .03, 'Kohle', M(.78, 1.75, 9.24)); lanze(.9, .10, GOLD, M(0, y1 - .1, 8.8), .03, 0, 4)

# ---------------------------------------------------------------- Zusatzteile
def fahne2(b, L, mat, mx, n=8, m=6, saat=0): # heiles Festtuch, unten zwei Zipfel
    bm = bmesh.new(); V = [[bm.verts.new((s * b / 2, -.03 - .035 * t * sin(s * 6 + saat) - .02 * t, -t * L * (.80 + .20 * abs(s) ** 1.3))) for i in range(n + 1) for s in (i / n * 2 - 1,)] for j in range(m + 1) for t in (j / m,)]; [bm.faces.new((a[i], a[i + 1], c[i + 1], c[i])) for a, c in zip(V, V[1:]) for i in range(n)]; P = [mx @ v.co for v in V[-1]]; K = [[mx @ v[i].co for v in V] for i in (0, n)]; ab(bm, mat, mx, True); [rohr([p + Vector((0, -.004, 0)) for p in q], .013, GOLD, 4) for q in (P, *K)]
def G_Banner(): # Festbanner mit Flamme, steckt im Boden oder wird getragen
    rohr([(0, 0, 0), (0, .01, 1.3), (0, 0, 2.55)], .028, 'Eiche', 6); [ring(.034, z, .012, GOLD, 6, 4) for z in (.9, 1.0, 2.1)]; rohr([(-.42, -.02, 2.26), (0, -.05, 2.30), (.42, -.02, 2.26)], .022, GOLD, 5); flammenzeichen(M(0, -.012, 2.42), .50, GOLD, .03); flammenzeichen(M(0, .012, 2.42, 180), .50, GOLD, .03)
    fahne2(.74, 1.36, 'Fahne', M(0, -.02, 2.27)); flammenzeichen(M(0, -.105, 1.28), .82, GOLD, .015); [dreh([(0, -.04), (.034, 0), (0, .08)], 5, GOLD, M(s * .42, -.02, 2.26)) for s in (-1, 1)]
def G_Rinne(): # gerade Glutrinne zum Auflegen, genau 2.00 m in Unity-Z, 1.1 m breit, kalt
    for s in (-1, 1):
        P = ((.55, 0), (.55, .026), (.53, .040), (.415, .040)); Q = ((.415, .040), (.415, .048), (.370, .048), (.350, .012)); zug = lambda P: [[(s * a[0], -1, a[1]), (s * b[0], -1, b[1]), (s * b[0], 1, b[1]), (s * a[0], 1, a[1])] for a, b in zip(P, P[1:])]
        netzband(zug(P), STEIN, lambda c, s=s: Vector((s * (abs(c.x) > .54), 0, 1))); netzband(zug(Q), GOLD, lambda c, s=s: Vector((s, 0, 0)) if abs(c.x) > .414 else Vector((-s * .5, 0, 1))); karten([[(s * x, y + e, z) for x, e, z in ((.44, 0, .0412), (.482, -.10, .0412), (.525, 0, .0412), (.482, .10, .0412))] for y in (-.75, -.25, .25, .75)], GOLD, None, (0, 0, 1)); karten([((s * .425, y - .007, .0409), (s * .53, y - .007, .0409), (s * .53, y + .007, .0409), (s * .425, y + .007, .0409)) for y in (-.5, 0, .5)], 'Ruine', None, (0, 0, 1))
        [karten([[(s * x, y, z) for x, z in ((.55, 0), (.55, .026), (.53, .040), (.415, .048), (.370, .048), (.350, .0))]], STEIN, None, (0, y, 0)) for y in (-1, 1)]
    glutbahn(.355, .010, .012, 6, 14, 'Kohle', 7); r = random.Random(21)
    for k in range(30): g = r.uniform(.045, .095); splitter(g, 'Kohle', M(r.uniform(-.27, .27), -.94 + 1.88 * (k + .5) / 30, .020, k * 77, 0, 0, (1, 1, .022 / g)), k) # flache Brocken, die auch aus der Glut ragen
def G_Rinnenglut(): glutbahn(.355, .015, .012, 6, 14, 'Glutrinne', 7) # dieselbe Fläche, 5 mm höher; die Brocken der Rinne bleiben als dunkle Kruste stehen
LR, LO, LH = .80, .64, .050 # Luke: halbe Außenbreite, halbe Öffnung, Rahmenhöhe
def G_Luke(): # eiserner Rahmen, darin geht es hinab. Der Boden darunter bleibt zu: Tiefe und Leiter sind perspektivisch in die Fläche gelegt
    E_ = lambda q, z: [(-q, -q, z), (q, -q, z), (q, q, z), (-q, q, z)]; bahn = lambda a, b: [(a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]) for i in range(4)]
    netzband(bahn(E_(LR, 0), E_(LR - .015, LH)) + bahn(E_(LR - .015, LH), E_(LO + .005, LH)) + bahn(E_(LO + .005, LH), E_(LO, .012)), 'Eisen', lambda c: Vector((c.x, c.y, .5)) if max(abs(c.x), abs(c.y)) > LR - .01 else Vector((0, 0, 1)) if c.z > LH - .002 else Vector((-c.x, -c.y, .5)))
    auf = (0, 0, 1); karten(bahn(E_(LO, .013), E_(.44, .012)), 'Ruine', None, auf); karten(bahn(E_(.44, .012), E_(.30, .012)), 'Schlacke', None, auf); karten([E_(.30, .012)], 'Leere', None, auf)
    r = random.Random(4); karten([[(x * (1 if k else -1), y, .0125) for x, y in ((-.30, -.30), (.30, -.30), (.24, -.25), (-.24, -.25))] for k in (0,)], 'Glut', None, auf); karten([((-.64, y_, .0135), (-.44, y_ * .69, .0125), (-.44, y_ * .69 + .008, .0125), (-.64, y_ + .012, .0135)) for y_ in (-.4, -.1, .2, .45)] + [((.64, y_, .0135), (.44, y_ * .69, .0125), (.44, y_ * .69 + .008, .0125), (.64, y_ + .012, .0135)) for y_ in (-.45, -.2, .1, .4)], 'Leere', None, auf)
    # Leiter an der Scharnierseite gegenüber (Unity -Z), läuft in die Tiefe zusammen
    ho = lambda t: (lerp(.23, .125, t), lerp(-.625, .16, t), lerp(.030, .018, t)) ; [rohr([(s * ho(t)[0], ho(t)[1], ho(t)[2]) for t in (0, .12, 1)], lambda t: .016 * (1.05 - .5 * t), 'Eisen', 4) for s in (-1, 1)]; [rohr([(-ho(t)[0], ho(t)[1], ho(t)[2] + .002), (ho(t)[0], ho(t)[1], ho(t)[2] + .002)], .013 * (1.05 - .5 * t), 'Eisen', 4) for t in (.10, .29, .46, .61, .74, .86, .96)]
    [dreh([(.030, 0), (.022, .014), (0, .018)], 6, 'Eisen', M(x, y, LH)) for a in (-.6, -.2, .2, .6) for x, y in ((a, .72), (a, -.72), (.72, a), (-.72, a)) if not (y == -.72 and abs(a) < .3)]; [rohr([(x - .10, LO + .012, LH - .004), (x + .10, LO + .012, LH - .004)], .020, 'Eisen', 6) for x in (-.42, .42)]
def G_Lukendeckel(): # Nullpunkt = Scharnierkante an der Oberseite, der Deckel reicht nach Unity -Z; geschlossen bei (0, .050, .64) der Luke
    w = LO - .010; t = 2 * LO - .016; quader(w * 2, t, .034, 'Eisen', M(0, -t / 2 - .004, -.036)); [quader(.06, t - .02, .006, 'Eisen', M(x, -t / 2 - .004, -.003)) for x in (-w + .04, 0, w - .04)]; [quader(w * 2 - .02, .06, .006, 'Eisen', M(0, y, -.003)) for y in (-.05, -t + .05, -t / 2)]
    [dreh([(.020, 0), (.014, .010), (0, .013)], 6, 'Eisen', M(x, y, .002)) for x in (-w + .04, 0, w - .04) for y in (-.05, -.34, -.92, -t + .05)]; flamme2(lambda u, z, h: Vector((u, z - .98, h + .005)), .62, lambda c: Vector((0, 0, 1)), GOLD, .012); rohr([(-.10, -t + .16, .004), (-.08, -t + .10, .018), (.08, -t + .10, .018), (.10, -t + .16, .004)], .011, 'Eisen', 5)
    [quader(.10, t - .10, .030, 'Eiche', M(x, -t / 2, -.066)) for x in (-.35, .35)]; [quader(w * 1.7, .09, .024, 'Eiche', M(0, y, -.062)) for y in (-.25, -1.0)]; [rohr([(x - .08, 0, -.006), (x + .08, 0, -.006)], .018, 'Eisen', 6) for x in (-.21, .21)]
def G_Becken(): # Becken der Großen Flamme: 4.4 m weit, Rand 0.8 m, außen jagen sich fünf Drachen
    P = [(2.20, 0), (2.20, .10), (2.10, .16), (2.06, .20), (2.06, .60), (2.12, .66), (2.18, .70), (2.18, .80), (1.86, .80), (1.80, .74), (1.76, .44)]; dreh(P + [(0, .43)], 36, STEIN); [ring(q, z, .024, GOLD, 36, 3) for q, z in ((2.115, .165), (2.185, .75), (1.86, .795))]
    for k in range(5): m = k * 2 * pi / 5; drachlein(lambda u, z, t, m=m: Vector(((2.065 + t) * cos(m + u / 2.1), (2.065 + t) * sin(m + u / 2.1), .31 + z * .36)), 2.0, lambda c: Vector((c.x, c.y, 0)), GOLD, k, .075)
    karten([[(q * cos(k * pi / 12 + w), q * sin(k * pi / 12 + w), .803) for q, w in ((1.92, 0), (2.02, .045), (2.13, 0), (2.02, -.045))] for k in range(24)], GOLD, None, (0, 0, 1))
    dreh([(1.77, .52), (1.2, .60), (.5, .68), (0, .70)], 24, 'Kohle', None, .02, 7); r = random.Random(8)
    for k in range(64): a = k * 2.39996; q = 1.62 * math.sqrt((k + .5) / 64); splitter(r.uniform(.10, .20), 'Glut' if r.random() < .72 - .22 * (q > 1.2) else 'Kohle', M(q * cos(a), q * sin(a), .70 - .11 * q + r.uniform(-.02, .03), k * 50), k)
def G_Schaufel(): # Griff im Nullpunkt, Blatt nach Unity -Y
    rohr([(0, 0, .30), (0, .006, -.2), (0, 0, -.74)], lambda t: .021 + .004 * sin(t * 7), 'Eiche', 6); rohr([(-.075, 0, .315), (.075, 0, .315)], .020, 'Eiche', 6); rohr([(-.055, 0, .315), (0, 0, .24), (.055, 0, .315)], .012, 'Eisen', 4); dreh([(.034, -.80), (.030, -.62), (.024, -.58)], 6, 'Eisen')
    bm = bmesh.new(); V = [[bm.verts.new((x * w, -.050 * abs(x) ** 2 * q - .02 * e, z)) for x in (-1, -.55, 0, .55, 1)] for z, w, q, e in ((-.76, .055, .2, 0), (-.82, .135, 1, 0), (-1.02, .140, 1, 1), (-1.12, .110, .8, 2), (-1.17, .040, .3, 2.4))]; [bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for a, b in zip(V, V[1:]) for i in range(4)]; bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.y > 0]; W = [(v.co.x, v.co.y, v.co.z) for v in bm.verts]; Q = [[W[v.index] for v in f.verts] for f in (bm.verts.index_update(), bm.faces)[1]]; ab(bm, 'Eisen', None, True); karten([[(x, y + .010, z) for x, y, z in q] for q in Q], 'Eisen', None, (0, 1, 0))
def G_Kohlenkorb(): korb(M(), .29, .50, 1.05, 3, 12); kohlen(3, -.36, .36, -.34, -.28, 6, .03, .05)
def G_Glutstab(): # Stab des Ersten Glutwahrers: 2.1 m, Nullpunkt an der Griffstelle, läuft entlang Unity-Y
    rohr([(0, 0, -.90), (0, 0, -.2), (0, 0, .50), (0, 0, .70)], lambda t: .021 + .003 * sin(t * 9), 'Eiche', 7); dreh([(0, -.95), (.026, -.89), (.030, -.80), (.024, -.76)], 7, GOLD); [ring(.027, z, .009, GOLD, 7, 4) for z in (-.16, -.12, .12, .16)]; rohr([(.028 * cos(a), .028 * sin(a), -.11 + .22 * a / 25.2) for a in [i * .9 for i in range(29)]], .007, 'Leder', 3)
    dreh([(.024, .44), (.045, .50), (.028, .56), (.030, .64), (.06, .70)], 8, GOLD); dreh([(.045, .69), (.105, .735), (.135, .80), (.138, .835), (.118, .835), (.09, .785), (0, .765)], 12, GOLD, None, .03, 6); ring(.136, .832, .010, GOLD, 12, 4); glutbett(.082, .822, 7, 2, None, .85, (.030, .044))
    for s in (-1, 1): # zwei Blattklauen, die die Schale umgreifen und sich oben fast schließen
        P = weich([(s * .03, 0, .56), (s * .16, 0, .66), (s * .225, 0, .84), (s * .17, 0, 1.02), (s * .045, 0, 1.15)]); bm = bmesh.new(); n = len(P); V = []
        for i, p in enumerate(P): t = i / (n - 1); w = .062 * sin(pi * min(1, .10 + t * .9)) ** .8 + .002; q = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); a = Vector((q.z, 0, -q.x)) * s; V.append([bm.verts.new(p + e) for e in (Vector((0, -w, 0)), a * .022 * (1.1 - t), Vector((0, w, 0)), -a * .012 * (1.1 - t))])
        [bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k])) for a, b in zip(V, V[1:]) for k in range(4)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, GOLD, None, True); lanze(.20, .032, GOLD, M(s * .20, 0, .74, 0, 0, s * 52), .012, 0, 4)

# ---------------------------------------------------------------- Ansicht und Ausgabe
def stoffe_():
    T.stoffe()
    for m in bpy.data.materials: m.use_backface_culling = m.name not in ('Banner', 'Fahne', 'Goldtuch', 'Gruentuch', 'Asche', 'Leder', 'Dach') # wie in Unity: falsch gewendete Flächen fallen hier auf
    for n, r, m in ((STEIN, .72, 0), (GOLD, .42, .6), ('Tempelboden', .62, 0)): b = bpy.data.materials[n].node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m
    b = bpy.data.materials['Glutrinne'].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.5, .1, .01, 1); b.inputs['Emission Color'].default_value = (1, .16, .01, 1); b.inputs['Emission Strength'].default_value = 1.1; b = bpy.data.materials['Glut'].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.5, .12, .02, 1); b.inputs['Emission Color'].default_value = (1, .20, .02, 1); b.inputs['Emission Strength'].default_value = 1.4; b = bpy.data.materials['Schlacke'].node_tree.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value = 0; b.inputs['Base Color'].default_value = (.05, .035, .03, 1)
def setzer(L):
    for o in L.values(): o.location = (0, 0, -60)
    def S_(t, x, y, rz=0, g=1., z=0, rx=0):
        o = L[t].copy(); o.location = (x, y, z); o.rotation_euler = (radians(rx), 0, radians(rz)); o.scale = (g, g, g); bpy.context.scene.collection.objects.link(o)
    return S_
def flamme_(x, y, z, g): lanze(.62 * g, .15 * g, 'Glut', M(x, y, z - .08), .11 * g); H.teile.clear(); licht(x, y, z + .9, (1, .58, .28), 110 * g)
def himmel_(): bpy.context.scene.view_settings.view_transform = 'Standard'; bpy.context.scene.view_settings.exposure = -.25; licht(0, 0, 0, (.72, .78, 1), 1.5, 'SUN', (46, 0, 28)); licht(0, 0, 0, (1, .62, .36), .45, 'SUN', (62, 0, -25))
def szene_(L):
    """Ein Raum, wie Hallen.cs ihn stellt."""
    S_ = setzer(L); r = random.Random(5); n = 9; waende = ('WandA', 'WandB', 'WandA', 'WandNische', 'WandBruch', 'WandB', 'WandA', 'WandB', 'WandNische')
    for i in range(n):
        for j in range(n): S_('BodenD' if i == 7 and j < 7 else r.choice(('BodenA', 'BodenA', 'BodenB', 'BodenC')), i * 2 + 1, j * 2 + 1, 0 if i == 7 else r.randrange(4) * 90)
        S_(waende[i], i * 2 + 1, n * 2) if i not in (4, 5) else 0; S_(waende[(i * 2 + 1) % 9], n * 2, i * 2 + 1, -90)
        S_('WandNiedrig', i * 2 + 1, 0, 180)
    S_('Bogentor', 10, 18.1); S_('Siegeltuer', 10, 18.5); S_('Pfeiler', 17.2, 17.2, 72); S_('BodenSiegel', 9, 8, 0, 1, -.04); S_('Glutschrein', 9, 8); S_('Saeule', 1.4, 16.8); S_('Pfeiler', 4, 4, 200); S_('PfeilerBruch', 13.6, 4); S_('Saeule', 13.2, 13.4, 20); S_('Grab', 16.3, 8.4, -90); S_('Kokon', 16.9, 13.5, -90); S_('Schutt', 4.5, 9.5, 30); S_('Feuerbecken', 3, 14); S_('Feuerbecken', 13.2, 1.8); S_('Banner', 12.4, 15.4, -20); S_('Banner', 6.6, 15.4, -30); S_('Luke', 5.8, 12.6); S_('Lukendeckel', 5.8, 13.24, 0, 1, .05, -112); S_('Kohlenkorb', 7.1, 12.8, 20); S_('Schaufel', 7.5, 12.2, 40, 1, .06, 88)
    [S_('Gras', r.uniform(1, 17), r.uniform(1, 17), k * 60) for k in range(8)]; S_('Netz', 17.4, 5, -90, 1, 2.9); S_('Netz', 3, 17.4, 0, 1, 2.9); S_('Netz', 5, 17.4, 0, 1, 2.9)
    for t, x, y, w in (('Haus', 2.5, 19.5, 0), ('HausB', 15.5, 19.5, 0), ('Haus', 19.5, 4, -90), ('HausB', 19.5, 9.5, -90), ('Haus', 19.5, 15, -90)): S_(t, x, y, w)
    flamme_(3, 14, 1.12, .85); flamme_(13.2, 1.8, 1.12, .85); flamme_(9, 8, .52, .9); [licht(15, y, .5, (1, .36, .08), 60) for y in (2, 6, 10)]; licht(9, 14, 3.6, (1, .62, .34), 260); himmel_()
    kamera(Vector((10.5, 11.5, 1.2)), (-.55, -.78, .98), 27, 42, '/tmp/tempel_szene.png', (1500, 950), (.020, .026, .055))
def kampf_(L):
    """Der runde Hof: Becken, acht Rinnen (fünf glühen), drei Luken, das leere Halbrund."""
    S_ = setzer(L); r = random.Random(7); q = lambda i: i * 2 - 13
    [S_(r.choice(('BodenA', 'BodenA', 'BodenB', 'BodenC')), q(i), q(j), r.randrange(4) * 90) for i in range(14) for j in range(14)]; w = ('WandA', 'WandB', 'WandA', 'WandNische', 'WandA', 'WandB', 'WandBruch')
    [(S_(w[i % 7], q(i), 14), S_(w[(i + 3) % 7], 14, q(i), -90)) for i in range(14)]; S_('Siegelring', 0, 11.2); S_('Becken', 0, 0); S_('Pfeiler', 15, 15)
    for k in range(8):
        for e in range(4):
            a = radians(k * 45); d = 3.25 + e * 2; S_('Rinne', -d * sin(a), d * cos(a), k * 45); S_('Rinnenglut', -d * sin(a), d * cos(a), k * 45) if k not in (2, 5, 6) else 0
        if k not in (2, 5, 6): licht(-6 * sin(a), 6 * cos(a), .9, (1, .36, .08), 130)
    for k in range(4): a = radians(k * 90 + 22); S_('Pfeiler', 7 * cos(a), 7 * sin(a), k * 72)
    for x, y in ((11.6, 4), (-11, 6.8), (3.5, -11)): S_('Luke', x, y); S_('Lukendeckel', x, y + .64, 0, 1, .05, 0 if x > 5 else -112)
    S_('Glutstab', 1.6, -4.4, 30, 1, .95); S_('Kohlenkorb', 10.2, 4.4); [S_('Gras', r.uniform(-12, 12), r.uniform(-12, 9), k * 50) for k in range(14)]
    for x, y in ((-8, 12.6), (8, 12.6), (12.6, -6)): S_('Feuerbecken', x, y, 0, 1.2); flamme_(x, y, 1.34, 1)
    [lanze(2.8 - .5 * k, .55 - .1 * k, 'Glut', M(.35 * k * cos(k * 2), .35 * k * sin(k * 2), .6, k * 60), .35) for k in range(4)]; H.teile.clear(); licht(0, 0, 3.2, (1, .5, .18), 1500); licht(0, 8, 4.5, (1, .62, .34), 380); himmel_()
    kamera(Vector((.8, 2.5, 1.0)), (-.50, -.80, .98), 41, 42, '/tmp/tempel_kampf.png', (1600, 1000), (.020, .026, .055))

TEILE = [f for n, f in list(globals().items()) if n.startswith('G_') and callable(f)]
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; ziel = H.OUT
    if 'Ziel' in arg: i = arg.index('Ziel'); ziel = os.path.join(arg[i + 1], ''); del arg[i:i + 2]
    nur = [a for a in arg if a not in ('Bild', 'Szene', 'Kampf')]; H.neu(); stoffe_(); fertig = []
    for i, f in enumerate(TEILE):
        if nur and f.__name__ not in nur: continue
        rnd.seed(i); f(); o = H.fuege(f.__name__); fertig.append(o)
        for q in o.data.polygons: q.use_smooth = True
        o.data.set_sharp_from_angle(angle=radians(40))
    for o in fertig: print('##', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(x, 3) for x in o.dimensions], [m.name for m in o.data.materials])
    if 'Szene' in arg: szene_({o.name[2:]: o for o in fertig})
    elif 'Kampf' in arg: kampf_({o.name[2:]: o for o in fertig})
    elif 'Bild' in arg:
        fertig.sort(key=lambda o: -o.dimensions.z); x = y = 0; tiefe = 0; breit = 31 if len(fertig) > 8 else 99
        for o in fertig:
            b = o.dimensions.x + (.9 if len(fertig) > 8 else .25)
            if x + b > breit: x = 0; y -= tiefe + 1.6; tiefe = 0
            o.location = (x + b / 2, y, 0); x += b; tiefe = max(tiefe, o.dimensions.y, o.dimensions.z * .75)
        hoch = max(o.dimensions.z for o in fertig); lo = min(min(q[2] for q in o.bound_box) for o in fertig); alles = breit == 31
        ort = Vector((15.5, y / 2 + 1.5, 1.5)) if alles else Vector((x / 2, 0, lo + hoch / 2)); w = 47 if alles else max(x, hoch * 1.5, max(o.dimensions.y for o in fertig)) * (1.02 if len(fertig) > 1 else 1.2) + .3
        for e, r, c in ((3.0, (50, 0, 35), (1, .92, .82)), (1.2, (60, 0, -120), (.6, .75, 1)), (.8, (70, 0, -20), (1, 1, 1))): licht(0, 0, 0, c, e, 'SUN', r)
        kamera(ort, (.10 if alles else -.30, -1, .72 if alles else .60), w, 40, f"/tmp/tempel_{nur[0] if nur else 'alles'}.png", (1900, 1150) if alles else (1500, 1000), (.20, .22, .25))
    else:
        os.makedirs(ziel, exist_ok=True)
        for o in fertig:
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.transform(Matrix.Rotation(pi, 4, 'Z'))
            bpy.ops.export_scene.fbx(filepath=ziel + o.name + '.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
