"""Bausatz für Akt VII, zweiter Teil: D_ der untere Grund unter Hísilondë (Jahr 2850), die Tiefen Hallen im Rohbau.
Gleiche Maße und Namen wie die N_-Teile in stille.py, dazu Ketten, Kran, Pult und Stempel. Umrisse (Sockel, Gesims, Pfeilerfuß, Bogen, Bodenkreis, Türkreis) stammen aus hallen.py:
Wer in Akt VIII ankommt, soll die Räume wiedererkennen. Wo dort Silber liegt, ist hier erst der Rötelstrich.
blender -b --factory-startup -P glutzeit_fron.py [-- [Ziel ORDNER] [Bild [Teilname] | Nah Teilname | Szene]]
(Ziel: Ausgabeordner statt des Bausatzes, Bild: Vorschau nach /tmp/fron_<Name>.png, Szene: Raum aus den Teilen nach /tmp/fron_szene.png)
Achsen: x bleibt in Unity x, y wird Unity z, z wird Unity y. Schauseite nach -y."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hallen as H, stille as T
from stille import *
H.MATS.update({'Grundstein': (.34, .36, .39), 'Grundboden': (.23, .245, .27), 'Roetel': (.47, .12, .07), 'Russhand': (.012, .012, .014), 'Bleich': (.80, .77, .70)})
WY = .08 # Vorderkante der Mauer, wie in hallen.py
IY = WY - .008 # Ebene der Rötelstriche

# ---------------------------------------------------------------- Werkzeug
def bossen(L, y, mat='Grundstein', f=.020, tief=.030, mx=None):
    """Quader einer Mauer als flache Kissen mit Fase, je zehn Dreiecke. L: (x0, x1, z0, z1[, vor])."""
    Q = []
    for a, b, c, d, *v in L:
        v = v[0] if v else 0; g = .004; A = [(a + g, c + g), (b - g, c + g), (b - g, d - g), (a + g, d - g)]; I = [(a + f, c + f), (b - f, c + f), (b - f, d - f), (a + f, d - f)]; Q.append([(x, y - v, z) for x, z in I])
        Q += [[(A[i][0], y + tief, A[i][1]), (A[(i + 1) % 4][0], y + tief, A[(i + 1) % 4][1]), (I[(i + 1) % 4][0], y - v, I[(i + 1) % 4][1]), (I[i][0], y - v, I[i][1])] for i in range(4)]
    return karten(Q, mat, mx)
def lagen(saat, xa, xb, za, zo, weg=None, hoch=.494, lang=(.62, .78, .95)):
    """Regelmäßige Lagen mit versetzten Stoßfugen. weg(z) -> (links, rechts) lässt eine verzahnte Lücke."""
    r = random.Random(saat); n = max(1, round((zo - za) / hoch)); h = (zo - za) / n; L = []
    for k in range(n):
        z0 = za + k * h; w = weg(z0 + h / 2) if weg else None
        for a, b in ([(xa, w[0]), (w[1], xb)] if w else [(xa, xb)]):
            x = a; erst = k % 2
            while b - x > .02:
                d = r.choice(lang) * (.55 if erst else 1); erst = 0; d = b - x if x + d > b - .30 else d; L.append((x, x + d, z0, z0 + h)); x += d
    return L, h
def strich(P, y=IY, b=.011, mat='Roetel', mx=None):
    """Rötelstriche: P ist eine Liste von Strecken (x0, z0, x1, z1)."""
    Q = []
    for x0, z0, x1, z1 in P: q = Vector((-(z1 - z0), x1 - x0)).normalized() * b; Q.append([(x0 - q.x, y, z0 - q.y), (x1 - q.x, y, z1 - q.y), (x1 + q.x, y, z1 + q.y), (x0 + q.x, y, z0 + q.y)])
    return karten(Q, mat, mx)
def zahl(n, x, z, h=.13):
    """Zählzeichen der Steinmetze: ein Winkel für fünf, ein Strich für eins, darunter ein Querstrich."""
    P = []; a = x
    for _ in range(n // 5): P += [(a, z + h, a + h * .30, z), (a + h * .30, z, a + h * .60, z + h)]; a += h * .85
    for _ in range(n % 5): P.append((a + h * .1, z, a + h * .1, z + h)); a += h * .34
    return P + [(x - h * .25, z - h * .30, a + h * .15, z - h * .30)]
def massband(x0, x1, z, n, h=.05): return [(x0, z, x1, z)] + [(x0 + (x1 - x0) * i / n, z, x0 + (x1 - x0) * i / n, z + h * (1.7 if i % 5 == 0 else 1)) for i in range(n + 1)]
def flachstrich(P, z=.006, b=.014, mat='Roetel'): return strich(P, 0, b, mat, Matrix.Translation((0, 0, z)) @ Matrix.Rotation(-pi / 2, 4, 'X'))
def kreis(r, n=40, a0=0., a1=2 * pi): return [(r * cos(a0 + (a1 - a0) * i / n), r * sin(a0 + (a1 - a0) * i / n), r * cos(a0 + (a1 - a0) * (i + 1) / n), r * sin(a0 + (a1 - a0) * (i + 1) / n)) for i in range(n)]
FINGER = ((.17, .44, 13, .37, .058), (.055, .47, 3, .43, .061), (-.070, .46, -6, .39, .058), (-.185, .41, -17, .29, .050), (.19, .12, 54, .36, .064)) # Ansatz x, z, Neigung, Länge, halbe Breite; zuletzt der Daumen
def handform(x, z, g, w=0., links=False):
    """Abdruck einer Hand mit fünf Fingern: Vielecke in (x, z), g = Höhe der ganzen Hand."""
    P = [[(-.17, 0), (.13, -.02), (.23, .10), (.235, .34), (.20, .47), (.02, .51), (-.15, .49), (-.235, .42), (-.235, .14)]]
    for fx, fz, n, l, b in FINGER: c, s = cos(radians(n)), sin(radians(n)); P.append([(fx + u * c + v * s, fz - u * s + v * c) for u, v in ((-b * .85, 0), (b * .85, 0), (b, l * .55), (b * .92, l * .86), (b * .45, l), (-b * .45, l), (-b * .92, l * .86), (-b, l * .55))])
    c, s = cos(radians(w)), sin(radians(w)); k = g / .92 * (-1 if links else 1); return [[(x + (u * k) * c + v * abs(k) * s, z - (u * k) * s + v * abs(k) * c) for u, v in p] for p in P]
def haende(L, mat='Russhand', mx=None): return karten([[(x, y, z) for x, z in p] for h, y in L for p in handform(*h)], mat, mx)
def handreihe(saat, xa, xb, za, zo, y, zahl_, g=(.17, .33), mat='Russhand', mx=None):
    """Viele Hände, große und kleine, dicht, aber lesbar nebeneinander."""
    r = random.Random(saat); L = []; versuche = 0
    while len(L) < zahl_ and versuche < 900:
        versuche += 1; s = r.uniform(*g) if r.random() < .7 else g[0]; x, z = r.uniform(xa + s * .45, xb - s * .45), r.uniform(za, max(za + .01, zo - s))
        if any(abs(x - q[0]) < (s + q[2]) * .40 and abs(z + s / 2 - q[1] - q[2] / 2) < (s + q[2]) * .48 for q, _ in L): continue
        L.append(((x, z, s, r.uniform(-24, 24), r.random() < .5), y - .0007 * len(L)))
    return haende(L, mat, mx)
def russ(xa, xb, zu, zo, y, saat, mat='Russhand', n=11, mx=None):
    """Rußfahne: unten ungerader Rand, nach oben in Zungen auslaufend."""
    r = random.Random(saat); X = [xa + (xb - xa) * i / n for i in range(n + 1)]; U = [zu + r.uniform(-.05, .09) for _ in X]; O = [zo - (zo - zu) * r.uniform(0, .42) * (1 if i % 2 else .45) for i in range(n + 1)]
    return karten([[(X[i], y, U[i]), (X[i + 1], y, U[i + 1]), (X[i + 1], y, O[i + 1]), (X[i], y, O[i])] for i in range(n)], mat, mx)
def sockelgesims(voll=(-1, 1)):
    leiste(.75, .28, .245, 0, 'Grundstein'); leiste(.66, .19, .29, .27, 'Grundstein'); a, b = voll
    if b > a:
        for d, h, y, z in ((.72, .17, .26, 4.33), (.86, .20, .19, 4.48)): leiste(d, h, y, z, 'Grundstein', b - a).data.transform(M((a + b) / 2, 0, 0))
def rohbau(saat, weg=None, tief=.20, gesims=(-1, 1), roh=0, zo=4.33):
    """Wand der Tiefen Hallen, frisch versetzt: Sockel und Gesims wie dort, glatte Lagen, einzelne Quader noch mit Bosse."""
    sockelgesims(gesims); L, h = lagen(saat, -1, 1, .45, zo, weg); r = random.Random(saat + 100); bossen(L, WY); n = round((zo - .45) / h)
    for k in range(n): # dunkler Grund in den Fugen, an der Lücke die Leibung
        z0 = .45 + k * h; w = weg(z0 + h / 2) if weg else None
        for a, b in ([(-1, w[0]), (w[1], 1)] if w else []): karten([((a, WY + .028, z0), (b, WY + .028, z0), (b, WY + .028, z0 + h), (a, WY + .028, z0 + h))], 'Mauer') if b > a else 0
        if w:
            for x, s in ((w[0], 1), (w[1], -1)): karten([((x, WY + .02, z0), (x, WY + tief, z0), (x, WY + tief, z0 + h), (x, WY + .02, z0 + h))], 'Grundstein', None, (s, 0, 0))
            for zz, s, o in ((z0, 1, weg(z0 - h / 2) if k else None), (z0 + h, -1, weg(z0 + h * 1.5) if k < n - 1 else None)): # wo die Nachbarlage weiter vorsteht, sieht man ihr Lager
                for a, b in ([(w[0], o[0]), (o[1], w[1])] if o else [w]): karten([((a, WY + .02, zz), (b, WY + .02, zz), (b, WY + tief, zz), (a, WY + tief, zz))], 'Grundstein', None, (0, 0, s)) if b - a > .01 else 0
    if not weg: karten([((-1, WY + .028, .45), (1, WY + .028, .45), (1, WY + .028, zo), (-1, WY + .028, zo))], 'Mauer')
    [karten([((s, WY + .02, .1), (s, .62, .1), (s, .62, zo), (s, WY + .02, zo))], 'Grundstein', None, (s, 0, 0)) for s in (-1, 1)]; karten([((-1, .62, 0), (1, .62, 0), (1, .62, zo), (-1, .62, zo))], 'Grundstein', None, (0, 1, 0)); karten([((-1, WY, zo), (1, WY, zo), (1, .62, zo), (-1, .62, zo))], 'Grundstein', None, (0, 0, 1))
    for a, b, c, d in r.sample([q for q in L if q[1] - q[0] > .5], roh): bosse(a, b, c, d, r)
    return L
def bosse(a, b, c, d, r, y=WY, tiefe=.075):
    """Rohe Bosse: der Randschlag ist gemacht, die Mitte steht noch vor."""
    e = .055; m = 3; X = [a + e + (b - a - 2 * e) * i / m for i in range(m + 1)]; Z = [c + e + (d - c - 2 * e) * i / 2 for i in range(3)]; P = {(i, j): (X[i] + r.uniform(-.02, .02), y - (tiefe * r.uniform(.7, 1.3) if 0 < i < m else tiefe * .55 * (j == 1)) * (.62 if j != 1 else 1), Z[j] + r.uniform(-.012, .012)) for i in range(m + 1) for j in range(3)}
    Q = [[P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]] for i in range(m) for j in range(2)]; R = [(i, 0) for i in range(m)] + [(m, 0), (m, 1)] + [(i, 2) for i in range(m, 0, -1)] + [(0, 2), (0, 1)]; Q += [[P[p], P[q], (P[q][0], y + .004, P[q][2]), (P[p][0], y + .004, P[p][2])] for p, q in zip(R, R[1:] + R[:1])]
    bm = bmesh.new(); [bm.faces.new([bm.verts.new(p) for p in q]) for q in Q]; bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bm.normal_update(); mitte = Vector(((a + b) / 2, y + .05, (c + d) / 2)); [f.normal_flip() for f in bm.faces if f.normal.dot(f.calc_center_median() - mitte) < 0]; ab(bm, 'Grundstein')
def altwand(saat, xa, xb, za, zo, y, band=1.22, lang=(.5, .66, .8)):
    """Stück der alten Halle: unten blank geriebener Putz in Kniehöhe, darüber Quader, schwarz vom Ruß der Feuerjahre."""
    r = random.Random(saat); L, h = lagen(saat, xa, xb, band, zo, None, .47, lang); d = {}
    [d.setdefault('Basalt' if q[2] > band + .1 and r.random() < .74 else 'Ruine', []).append((*q, r.uniform(0, .022))) for q in L]; [bossen(q, y, m, .024) for m, q in d.items()]; karten([((xa, y + .028, za), (xb, y + .028, za), (xb, y + .028, zo), (xa, y + .028, zo))], 'Basalt'); n = 8; X = [xa + (xb - xa) * i / n for i in range(n + 1)]; Z = [band + r.uniform(-.09, .05) for _ in X]
    karten([[(X[i], y - .012, za), (X[i + 1], y - .012, za), (X[i + 1], y - .012, Z[i + 1]), (X[i], y - .012, Z[i])] for i in range(n)], 'Werkstein')
def faden(P, r=.010): return rohr(weich(P), r, 'Bleich', 3)
def lot(x, y, zo, zu, g=1.): rohr([(x, y, zo), (x, y, zu)], .008 * g, 'Seil', 3); dreh([(0, -.17), (.045, -.05), (.05, 0), (.02, .035), (0, .05)], 7, 'Bronze', M(x, y, zu, s=g))
def tonlampe(mx, brennt=True, stoff='Fenster'):
    """Kleine Öllampe aus Ton: flacher Bauch, Schnauze mit Docht, Henkel. Fuß im Ursprung, Schnauze nach -y."""
    dreh([(.055, 0), (.095, .030), (.100, .055), (.070, .080), (.032, .084), (.028, .070)], 9, 'Roetel', mx); rohr([(0, -.06, .045), (0, -.125, .058), (0, -.165, .072)], lambda t: .042 * (1.1 - .45 * t), 'Roetel', 6, mx); rohr([(0, .085, .066), (0, .145, .085), (0, .150, .040), (0, .088, .030)], .013, 'Roetel', 4, mx)
    if brennt: dreh([(.006, 0), (.024, .030), (.017, .075), (0, .135)], 5, stoff, mx @ M(0, -.160, .078))
def halsring(mx, r=.17, offen=0., d=.026): # Eisenreif aus zwei Bügeln, das Scharnier bei +y, der Verschluss bei -y
    for s in (-1, 1): m = mx @ M(0, r, 0, s * offen); rohr([m @ Vector((s * r * sin(a), r * cos(a) - r, 0)) for a in [.10 + (pi - .20) * i / 7 for i in range(8)]], d, 'Eisen', 5); m2 = m @ M(s * r * sin(pi - .14), r * cos(pi - .14) - r, 0); quader(.040, .075, .085, 'Eisen', m2 @ M(0, -.03, -.042))
    dreh([(.032, -.055), (.032, .055)], 6, 'Eisen', mx @ M(0, r + .01, 0))
def kettenlauf(P, g=.34, b=.075, d=.021):
    """Schwere Kette für lange Strecken: Glieder abwechselnd von vorn und von der Kante, die Kantenglieder nur als Stab."""
    P = [Vector(p) for p in P]; L = [0]; [L.append(L[-1] + (q - p).length) for p, q in zip(P, P[1:])]; n = max(1, round(L[-1] / g)); l = L[-1] / n
    for k in range(n):
        s = (k + .5) * l; i = max(j for j in range(len(P) - 1) if L[j] <= s); a = (P[i + 1] - P[i]).normalized(); m = Matrix.Translation(P[i] + a * (s - L[i])); quer = a.cross(Vector((0, 1, 0))).normalized(); tiefe = quer.cross(a); h = l * .60
        if k % 2: keile([[[m @ (a * z + quer * x * d + tiefe * y * b) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (-h, h)]], 'Eisen')
        else: rohr([m @ (quer * x * b + a * z * h) for x, z in ((-1, -.55), (0, -1), (1, -.55), (1, .55), (0, 1), (-1, .55), (-1, -.55))], d, 'Eisen', 3)
def holzkeil(m, l=.24, b=.10, h=.07): keile([[[m @ Vector(p) for p in ((-b / 2, 0, 0), (b / 2, 0, 0), (b / 2, 0, h), (-b / 2, 0, h))], [m @ Vector(p) for p in ((-b / 2, l, 0), (b / 2, l, 0), (b / 2, l, .008), (-b / 2, l, .008))]]], 'Stollenholz')
def brot(m): dreh([(0, -.17), (.055, -.14), (.080, -.05), (.082, .05), (.055, .14), (0, .17)], 8, 'Eiche', m @ M(0, 0, .055, 0, 90, 0, (1, .72, 1))); [rohr([m @ Vector(p) for p in ((-.05, y - .02, .100), (0, y, .117), (.05, y + .02, .100))], .010, 'Seil', 3) for y in (-.07, 0, .07)]
def buch(m, b=.24, l=.32, h=.06, mat='Leder'): quader(b, l, h, mat, m); quader(b * .95, l * .94, h * .62, 'Asche', m @ M(b * .045, 0, h * .19))
def feder(m, L=.30): lanze(L, L * .12, 'Asche', m, .006, .18, 5)
def tinte(m): dreh([(.050, 0), (.056, .02), (.052, .065), (.026, .080), (.032, .100)], 8, 'Eisen', m); dreh([(0, .101), (.026, .101)], 8, 'Leere', m); feder(m @ M(0, 0, .06, 25, -14, 16), .32)

# ---------------------------------------------------------------- Wände
def D_WandA(): # glatter Werkstein mit Rötellinien und Zählzeichen, ein Lot hängt noch
    rohbau(1, roh=1); strich([(-1, 1.44, 1, 1.44), (-1, 3.42, 1, 3.42), (.30, .50, .30, 4.30), (-.62, 1.44, .30, 2.36), (.30, 2.36, 1, 1.66)] + zahl(7, -.86, 1.62) + zahl(14, .44, 3.56) + zahl(3, .42, .98)); strich(massband(-1, 1, 2.43, 20)); strich([(.30 + .11 * a, 1.44 + .11 * b, .30 + .11 * c, 1.44 + .11 * d) for a, b, c, d in ((-1, -1, 1, 1), (-1, 1, 1, -1))], b=.013); rohr([(.62, .05, 4.18), (.62, -.10, 4.20)], .020, 'Eisen', 4); lot(.62, -.085, 4.20, 1.30)
def D_WandB(): # Gerüst vor der Wand, ein Eimer hängt am Seil
    rohbau(22, gesims=(-1, .10), roh=1); bossen([(.12, .55, 4.35, 4.62)], .02, f=.03, tief=.55); karten([((.12, .05, 4.62), (.55, .05, 4.62), (.55, .57, 4.62), (.12, .57, 4.62))], 'Grundstein', None, (0, 0, 1)); strich(zahl(9, -.30, 2.0) + [(-1, 1.93, 1, 1.93)] + zahl(2, .45, 3.55))
    for x in (-.80, .80): bohle((x, -.27, 0), (x + .01, -.27, 4.62), .10, .10, saat=int(x * 9) + 9); [bohle((x, -.33, z), (x, .10, z), .08, .08, saat=k + 3) for k, z in enumerate((1.50, 3.02))]
    for k, z in enumerate((1.57, 3.09)): [bohle((-1.0, y, z), (1.0, y + .01, z), .035, .165, saat=k * 3 + j, rau=.006) for j, y in enumerate((-.255, -.07))]
    bohle((-.80, -.335, .35), (.80, -.335, 1.42), .07, .035, saat=17); bohle((.80, -.335, 1.75), (-.80, -.335, 2.92), .07, .035, saat=18); [ring(.085, 0, .017, 'Seil', 6, 3, M(x, -.27, z, 0, 8)) for x in (-.80, .80) for z in (1.44, 2.96)]
    bohle((.30, .10, 4.42), (.30, -.44, 4.42), .09, .09, saat=20); ring(.075, 0, .020, 'Eisen', 8, 4, M(.30, -.40, 4.30, 0, 0, 90)); rohr([(.30, -.40, 4.24), (.30, -.40, 2.52)], .013, 'Seil', 4); rohr([(.18, -.40, 2.29), (.21, -.40, 2.45), (.30, -.40, 2.53), (.39, -.40, 2.45), (.42, -.40, 2.29)], .010, 'Eisen', 4); dreh([(.095, 2.02), (.130, 2.30), (.112, 2.30), (.10, 2.22), (0, 2.22)], 9, 'Eiche', M(.30, -.40, 0)); [ring(r, z, .010, 'Eisen', 9, 3, M(.30, -.40, 0)) for r, z in ((.105, 2.08), (.125, 2.24))]; tonlampe(M(-.45, -.20, 1.60, 20)); bossen([(-.10, .28, 3.11, 3.33)], -.22, f=.02, tief=.20); karten([((-.10, -.21, 3.33), (.28, -.21, 3.33), (.28, -.02, 3.33), (-.10, -.02, 3.33))], 'Grundstein', None, (0, 0, 1))
def D_WandNische(): # die neue Mauer ist hier noch offen: dahinter die alte Wand mit den Händen
    def weg(z): return (-.80, .80) if z < 2.45 else (-.66, .66) if z < 2.95 else (-.42, .42) if z < 3.42 else None
    rohbau(5, weg, .24); y = WY + .235; altwand(8, -.82, .82, .42, 3.44, y); russ(-.80, .80, 1.06, 1.95, y - .034, 5); handreihe(12, -.76, .76, .49, 1.13, y - .018, 19); handreihe(4, -.70, .70, 1.32, 1.92, y - .040, 5, (.15, .24), 'Asche')
    rohr([(x, y - .02, z + .47) for x, z in spitzbogen(.70, 1.75, 2.78, 7)[1:-1]], .050, 'Ruine', 5); strich([(-1, 2.92, -.68, 2.92), (.68, 2.92, 1, 2.92)] + zahl(1, -.94, 3.06)); [quader(.10, .16, .05, 'Stollenholz', M(x, .16, .46, 10)) for x in (-.70,)]
    tonlampe(M(.16, .00, .46, -12)); tonlampe(M(.42, .03, .46, 16), False)
def D_WandBruch(): # Durchbruch zur alten Halle, ein einzelner Faden hängt quer
    W = [(-.30, .42), (-.44, .52), (-.62, .46), (-.52, .66), (-.66, .58), (-.46, .50), (-.28, .22)]
    def weg(z): k = int((z - .45) / .485); return W[k] if k < len(W) else None
    rohbau(9, weg, .24); karten([((-.95, .60, .3), (.95, .60, .3), (.95, .60, 4), (-.95, .60, 4))], 'Leere'); y = .50; altwand(31, -.74, -.18, .42, 3.2, y, 1.1); [quader(w, .12, h, 'Basalt', M(x, .55, z)) for x, z, w, h in ((.08, .42, .55, .52), (.0, .94, .38, .40), (.48, .42, .36, .30))]; handreihe(3, -.66, -.20, .55, 1.02, y - .018, 4, (.17, .27)); rohr([(.62, .52, .42), (.60, .50, 2.2), (.40, .48, 2.95), (.02, .47, 3.52)], .075, 'Basalt', 6)
    faden([(-.70, .02, 2.98), (-.30, -.03, 2.62), (.18, -.05, 2.40), (.66, .01, 2.36)], .011); faden([(-.02, -.045, 2.47), (.01, -.05, 2.05), (-.01, -.05, 1.72)], .008); dreh([(0, -.03), (.018, 0), (0, .03)], 4, 'Bleich', M(-.01, -.05, 1.70))
    strich([(-.98, 2.63, -.74, 2.63), (.72, 2.63, .98, 2.63)] + zahl(4, .76, 1.60)); r = random.Random(9); [splitter(r.uniform(.07, .16), 'Grundstein' if k % 3 else 'Basalt', M(r.uniform(-.55, .6), r.uniform(-.34, -.12), .06, k * 50), k + 3) for k in range(7)]; [quader(.36, .24, .22, 'Grundstein', M(-.62, -.24, 0, 14)), quader(.30, .22, .20, 'Grundstein', M(-.60, -.24, .22, -9))]
def kasten(x0, x1, y0, y1, z0, z1, mat='Grundstein', f=.022, mx=None):
    """Sauber behauener Quader, ringsum gefast."""
    m = (mx or Matrix()) @ M((x0 + x1) / 2, (y0 + y1) / 2, z0); w, d, h = x1 - x0, y1 - y0, z1 - z0; k = lambda e, i: [(-w / 2 + e, -d / 2 + i), (w / 2 - e, -d / 2 + i), (w / 2 - i, -d / 2 + e), (w / 2 - i, d / 2 - e), (w / 2 - e, d / 2 - i), (-w / 2 + e, d / 2 - i), (-w / 2 + i, d / 2 - e), (-w / 2 + i, -d / 2 + e)]; s = [(w / 2 * a - f * a, d / 2 * b - f * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return keile([[[(x, y, 0) for x, y in k(f, 0)], [(x, y, h - f) for x, y in k(f, 0)], [(x, y, h) for x, y in k(f * 1.9, f)]]], mat, m)
def D_WandNiedrig(): # Stapel behauener Quader, Sockel wie in den Hallen
    leiste(.50, .28, .27, 0, 'Grundstein'); leiste(.42, .17, .27, .27, 'Grundstein'); [kasten(a, b, .08, .48, .44, o, f=.018) for a, b, o in ((-1, -.34, .72), (-.33, .30, .72), (.31, 1, .72))]; kasten(-.62, .02, .10, .46, .755, .98); [bohle((x, .08, .738), (x, .48, .738), .06, .035, saat=int(x * 9) + 9, rau=.004) for x in (-.5, -.1)]
    strich([(-.98, .60, .98, .60)], .072); strich(zahl(6, -.20, .82, .10), .092); kasten(.48, .92, .14, .44, .72, .90, mx=M(0, 0, 0, 0)); tonlampe(M(.30, .26, .72, 40), False)

# ---------------------------------------------------------------- Böden: Platten wie in den Hallen, dazwischen steht noch der Fels
def platten(saat, felder, felsig=()):
    q = random.Random(saat); quader(2.02, 2.02, .03, 'Mauer', M(0, 0, -.095)); [quader(w - .020, d - .020, .08, 'Grundboden', M(x, y, -.08 + q.uniform(-.005, .004), 0, q.uniform(-.25, .25), q.uniform(-.25, .25))) for x, y, w, d in felder]
    for x, y, w, d in felsig: # stehengelassener Fels, abgearbeitet bis knapp unter Plattenhöhe
        nx, ny = max(2, round(w * 3)), max(2, round(d * 3)); bm = bmesh.new(); V = [[bm.verts.new((x - w / 2 + w * i / nx + (q.uniform(-.09, .09) if 0 < i < nx else 0), y - d / 2 + d * j / ny + (q.uniform(-.09, .09) if 0 < j < ny else 0), -.020 + q.uniform(-.034, .036) - .010 * (i in (0, nx) or j in (0, ny)))) for i in range(nx + 1)] for j in range(ny + 1)]
        for j in range(ny):
            for i in range(nx): a, b, c, e = V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]; [bm.faces.new(t) for t in (((a, b, c), (a, c, e)) if (i + j) % 2 else ((a, b, e), (b, c, e)))]
        ab(bm, 'Fels')
def D_BodenA(): platten(1, [(-.5, -.5, 1, 1), (.5, -.5, 1, 1), (-.5, .5, 1, 1), (.5, .5, 1, 1)]); flachstrich([(-1, 0.02, 1, .02)] + [(-.8 + .2 * i, .02, -.8 + .2 * i, .02 + (.09 if i % 4 == 0 else .05)) for i in range(9)], b=.008)
def D_BodenB(): platten(2, [(-.34, -.5, 1.32, 1), (.66, -.5, .68, 1)], [(0, .5, 2, 1)]); r = random.Random(2); [splitter(r.uniform(.03, .06), 'Fels', M(r.uniform(-.8, .8), r.uniform(.05, .85), .0, k * 70), k) for k in range(3)]
def D_BodenC(): platten(3, [(0, -.62, 2, .76), (-.5, .38, 1, 1.24)], [(.5, .38, 1, 1.24)]); flachstrich([(-.02, -.24, -.02, 1)], b=.009)
def D_BodenD(): # Bohlen über einem Schacht
    quader(2.02, 2.02, .03, 'Leere', M(0, 0, -.115)); [quader(w, d, .09, 'Grundboden', M(x, y, -.09)) for x, y, w, d in ((-.90, 0, .20, 2.0), (.90, 0, .20, 2.0), (0, -.93, 1.6, .14), (0, .93, 1.6, .14))]; [bohle((-.62 + k * .31, -.95, .022), (-.62 + k * .31 + e, .95, .022), .27, .045, saat=k + 3, rau=.007) for k, e in enumerate((.01, -.02, .02, .0, -.01))]
    [bohle((-.80, y, .054), (.80, y + .02, .054), .025, .10, saat=k + 9, rau=.004) for k, y in enumerate((-.62, .60))]; [dreh([(.022, 0), (.012, .012)], 5, 'Eisen', M(-.62 + k * .31, y, .066)) for k in range(5) for y in (-.62, .60)]
def D_BodenSiegel(): # Richtkreuz mit Loten; der Kreis der Hallen ist erst zu einem Viertel gelegt, der Rest ist Strich
    keile([[[(r * cos(a), r * sin(a), z) for r, z in ((2.94, -.10), (2.94, .055), (2.90, .080), (2.76, .080), (2.72, .055), (2.72, -.10))] for a in (w, w + pi / 22)] for w in [pi * .56 + k * pi / 21 for k in range(15)]], 'Grundstein'); keile([[[(r * cos(a), r * sin(a), z) for r, z in ((1.80, -.10), (1.80, .055), (1.77, .075), (1.63, .075), (1.60, .055), (1.60, -.10))] for a in (w, w + pi / 15)] for w in [pi * .56 + k * pi / 14 for k in range(10)]], 'Grundstein')
    a0, a1 = pi * 1.30, pi * 2.54; flachstrich(kreis(2.90, 34, a0, a1) + kreis(2.72, 34, a0, a1) + kreis(1.78, 24, a0, a1) + kreis(1.62, 24, a0, a1), .052, .016); flachstrich([(2.62 * cos(a), 2.62 * sin(a), (2.40 if k % 4 else 2.24) * cos(a), (2.40 if k % 4 else 2.24) * sin(a)) for k, a in enumerate([i / 56 * 2 * pi for i in range(56)])], .052, .012)
    for k in range(4): # Richtkreuz: vier Blätter aus Eisen, an den Enden liegen die Lote
        m = M(0, 0, .055, k * 90); lanze(1.62, .115, 'Eisen', m @ M(0, 1.08, 0, 0, -90), .024, 0, 6); rohr([m @ Vector((0, y, .004)) for y in (1.0, 2.70)], .008, 'Seil', 3); dreh([(0, -.24), (.075, -.08), (.085, 0), (.035, .05), (0, .07)], 8, 'Bronze', m @ M(0, 2.42, .010, 0, 90, 0, (1, 1, 1)))
    for k in range(4): m = M(0, 0, .050, 45 + k * 90); strich([(0, 1.10, 0, 2.62)], 0, .012, 'Roetel', m @ Matrix.Rotation(-pi / 2, 4, 'X')); quader(.13, .13, .055, 'Grundstein', m @ M(0, 2.24, -.02, 45))

# ---------------------------------------------------------------- Pfeiler, Licht und Einrichtung
FUSS = [(.62, 0), (.62, .16), (.55, .24), (.50, .30), (.50, .42), (.43, .50)]
def trommel(r, z0, z1, w, x=0, y=0, mx=None): return dreh([(r - .025, z0), (r, z0 + .025), (r, z1 - .025), (r - .025, z1)], 10, 'Grundstein', (mx or Matrix()) @ M(x, y, 0, w))
def windung(r, z0, z1, a0, n=14): # Rötelstrich, wo sich später die Stämme winden
    P = [(a0 + 2.3 * i / n, z0 + (z1 - z0) * i / n) for i in range(n + 1)]; karten_ = [[((r) * cos(a + d), (r) * sin(a + d), z) for a, z, d in ((p[0], p[1], -.03), (p[0], p[1], .03), (q[0], q[1], .03), (q[0], q[1], -.03))] for p, q in zip(P, P[1:])]
    bm = bmesh.new()
    for q in karten_:
        f = bm.faces.new([bm.verts.new(p) for p in q]); f.normal_update(); c = f.calc_center_median()
        if f.normal.x * c.x + f.normal.y * c.y < 0: f.normal_flip()
    ab(bm, 'Roetel')
def D_Pfeiler(): # Fuß und Deckplatte wie in den Hallen, der Schaft noch rohe Trommeln, mit Keilen gesetzt und abgestützt
    dreh(FUSS, 16, 'Grundstein'); z = .50; r = random.Random(3)
    for k, h in enumerate((.86, .80, .84, .78, .74)): trommel(.385, z, z + h - .012, k * 14, r.uniform(-.012, .012), r.uniform(-.012, .012)); z += h
    [windung(.398, .56, 4.46, k * 2 * pi / 5) for k in range(5)]; [holzkeil(M(0, 0, 4.505, w) @ M(0, -.60, 0), .30, .12, .075) for w in (20, 110, 200, 290)]; kasten(-.65, .65, -.65, .65, 4.58, 4.78, f=.03)
    for w in (-35, 145): m = M(0, 0, 0, w); bohle(m @ Vector((0, -.74, .03)), m @ Vector((0, -.41, 2.62)), .13, .12, saat=w + 200); holzkeil(m @ M(0, -.72, 0, 180), .16, .16, .09)
    [ring(.47, 0, .024, 'Seil', 12, 4, M(.0, 0, z, z * 20 - 35, 4)) for z in (2.36, 2.42)]
def D_PfeilerBruch(): # Pfeiler im Bau: zwei Trommeln stehen, die dritte liegt daneben
    dreh(FUSS, 16, 'Grundstein'); trommel(.385, .50, 1.02, 0); trommel(.385, 1.035, 1.40, 14, .01, -.01); flachstrich(kreis(.25, 14) + [(-.33, 0, .33, 0), (0, -.33, 0, .33)], 1.406, .011); dreh([(.045, 1.40), (.040, 1.46)], 6, 'Eisen')
    trommel(.36, 0, .60, 10, mx=M(-.62, .62, .36, 40, 90)); [holzkeil(M(-.62, .62, 0, 40) @ M(x, -.30, 0, w), .20, .12, .10) for x, w in ((-.40, -90), (.40, 90))]; flachstrich(kreis(.22, 12), 0, .011).data.transform(M(-.62, .62, .36, 40, 90) @ M(0, 0, .606)); bohle((.52, -.50, .03), (.74, .52, .03), .12, .06, saat=4); r = random.Random(6); [splitter(r.uniform(.05, .10), 'Grundstein', M(r.uniform(.3, .75), r.uniform(-.6, .4), .05, k * 50), k) for k in range(5)]
def D_Saeule(): # Eisenstange mit Haken, daran eine Öllampe
    kasten(-.24, .24, -.24, .24, 0, .16, f=.025); dreh([(.13, .15), (.075, .24), (.050, .34)], 8, 'Eisen'); rohr([(0, 0, .3), (0, 0, 2.9)], .036, 'Eisen', 6); [ring(.046, z, .016, 'Eisen', 8, 4) for z in (.95, 1.9, 2.72)]; lanze(.46, .055, 'Eisen', M(0, 0, 2.88), .018, 0, 4)
    rohr(weich([(0, 0, 2.55), (.03, -.18, 2.92), (.09, -.42, 3.04), (.15, -.62, 2.92), (.155, -.66, 2.78), (.13, -.60, 2.72)]), lambda t: .026 * (1.15 - .4 * t), 'Eisen', 5); [rohr([(.15 + s * .010, -.64, 2.76), (.15 + .115 * c, -.64 + .115 * d, 2.45)], .007, 'Eisen', 3) for s, c, d in ((0, .87, .5), (0, -.87, .5), (0, 0, -1))]; ring(.030, 2.76, .009, 'Eisen', 6, 3, M(.15, -.64, 0)); ring(.120, 2.45, .012, 'Eisen', 10, 3, M(.15, -.64, 0)); tonlampe(M(.15, -.64, 2.40, 14, s=1.35))
    strich([(-.17, .08, .17, .08)], -.246, .009); lot(.0, -.075, 2.0, 1.05, .8)
def D_Feuerbecken(): # Kohlenpfanne der Schreiber, daran wärmen sie sich die Finger
    dreh([(.05, .93), (.26, .95), (.38, 1.02), (.40, 1.12), (.37, 1.12), (.34, 1.04), (0, 1.02)], 14, 'Eisen'); ring(.395, 1.12, .016, 'Eisen', 14, 4)
    for k in range(3): m = M(0, 0, 0, k * 120 + 20); bohle_ = rohr([m @ Vector(p) for p in ((0, .30, 1.0), (0, .22, .55), (0, .42, .02))], .026, 'Eisen', 5); dreh([(.05, 0), (.03, .04)], 6, 'Eisen', m @ M(0, .42, 0))
    ring(.235, .55, .016, 'Eisen', 12, 4); [rohr([(s * .40, -.06, 1.06), (s * .50, 0, 1.10), (s * .40, .06, 1.06)], .014, 'Eisen', 4) for s in (-1, 1)]; [fels(.070 + .012 * (k % 3), 'Glut' if k % 3 else 'Kohle', M(.20 * cos(k * 2.4) * (k > 0), .20 * sin(k * 2.4) * (k > 0), 1.05), 1, .4, k) for k in range(8)]; rohr([(.34, .02, 1.14), (.10, -.36, 1.17), (-.04, -.54, 1.20)], .012, 'Eisen', 4); kasten(-.16, .16, -.13, .15, 0, .12, 'Grundstein'); buch(M(0, .01, .12, 24), .20, .26, .05)
def D_Glutschrein(): # sieben kleine Tonlampen auf einem Stein, dahinter die rußige Platte mit den Händen
    for q, z in ((1.02, 0), (.92, .10)): dreh([(q, z), (q, z + .075), (q - .025, z + .10)], 24, 'Grundstein')
    kasten(-.74, .74, -.52, -.04, .20, .56, f=.030); strich(zahl(14, -.62, .32, .12), -.528, .011); m = M(0, .50, .18, 0, -14); u = [(x, z) for x, z in ((-.76, 0), (.76, 0), (.80, .62), (.70, 1.12), (.38, 1.34), (.05, 1.26), (-.30, 1.42), (-.66, 1.20), (-.82, .70))]
    keile([[[(x, y, z) for x, z in u] for y in (0, .20)]], 'Basalt', m); karten([[(x, -.008, z) for x, z in ((-.70, .16), (.70, .14), (.72, .58), (.58, .92), (.26, .98), (-.04, .90), (-.36, 1.02), (-.62, .86), (-.73, .54))]], 'Werkstein', m); handreihe(21, -.70, .70, .17, .97, -.014, 17, (.20, .34), mx=m); haende([((-.40, 1.06, .22, -10, True), -.010), ((.34, 1.02, .20, 12, False), -.010)], 'Asche', m)
    for k in range(7): x = (k - 3) * .200; tonlampe(M(x, -.27 + .025 * abs(k - 3), .56, (k - 3) * -6, s=.96), True, 'Glut')
    tonlampe(M(-.62, -.72, .20, -24), True, 'Glut'); tonlampe(M(.66, -.66, .20, 30), True, 'Glut'); brot(M(.10, -.76, .20, 70, s=.8))
def bogensteine(w, h0, h1, z, y0, y1, r0, r1, n, mat='Grundstein', luecke=.012):
    """Keilsteine entlang des Spitzbogens der Hallen, von beiden Kämpfern bis zum Schluss."""
    P = [Vector((x, 0, q + z)) for x, q in spitzbogen(w, h0, h1, n)[1:-1]]; V = []; m = len(P)
    for i, p in enumerate(P): t = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); q = Vector((-t.z, 0, t.x)); q = -q if q.z < 0 and i not in (0, m - 1) else q; V.append((p, q if abs(p.x) < .01 or q.x * p.x > 0 else -q))
    for (p, a), (q, b) in zip(V, V[1:]): d = (q - p).normalized() * luecke; keile([[[(k.x, y, k.z) for k in (p + a * r0 + d, q + b * r0 - d, q + b * r1 - d, p + a * r1 + d)] for y in (y0, y1)]], mat)
def D_Bogentor(): # Bogen der Hallen auf der Holzlehre, noch nicht ausgeschalt
    for s in (-1, 1): dreh([(.44, 0), (.44, .3), (.34, .42), (.30, .6)], 14, 'Grundstein', M(s * 2.14, 0, 0)); [kasten(s * 2.20 - .22, s * 2.20 + .22, -.24, .24, .58 + k * .505, .58 + (k + 1) * .505 - .010, f=.025) for k in range(4)]; strich(zahl(1 + (s > 0), s * 2.20 - .06, 1.30, .15) + [(s * 2.20 - .2, 2.35, s * 2.20 + .2, 2.35)], -.248)
    bogensteine(2.0, 2.3, 4.6, .3, -.24, .24, .02, .44, 7); kasten(-.17, .17, -.29, .29, 4.86, 5.30, f=.03)
    for y in (-.17, .17): # Lehre: zwei Rippen, dazwischen Schalbretter; unter dem Balken bleiben drei Meter frei
        P = [(x * .985, z + .24) for x, z in spitzbogen(1.95, 2.3, 4.52, 7)[1:-1] if z + .24 > 3.0]; [bohle((a[0], y, a[1]), (b[0], y, b[1]), .13, .06, saat=k + 40) for k, (a, b) in enumerate(zip(P, P[1:]))]; bohle((-1.93, y, 3.10), (1.93, y, 3.10), .16, .07, saat=61); bohle((0, y, 3.1), (0, y, 4.60), .12, .06, saat=62); [bohle((s * .06, y, 3.2), (s * 1.12, y, 4.02), .10, .05, saat=64 + s) for s in (-1, 1)]
    P = [(x * .985, z + .29) for x, z in spitzbogen(1.95, 2.3, 4.52, 14)[1:-1] if z + .28 > 3.1]; [bohle((x, -.31, z), (x, .31, z), .05, .11, saat=k, rau=.006) for k, (x, z) in enumerate(P)]
    for s in (-1, 1): bohle((s * 1.90, -.17, 0), (s * 1.90, -.17, 3.02), .11, .11, saat=70 + s); bohle((s * 1.90, .17, 0), (s * 1.90, .17, 3.02), .11, .11, saat=73 + s); [holzkeil(M(s * 1.90, y - .1, 0), .20, .15, .09) for y in (-.17, .17)]
    lot(0, -.22, 3.02, 2.62, 1.2); lanze(.66, .115, 'Grundstein', M(0, -.27, 4.70), .07, 0, 5); [strich([(s * .12, 4.92, s * .02, 5.26)], -.298, .011) for s in (-1, 1)]
def D_Siegeltuer(): # schwere Steintür, an der Stelle des Silberkreises erst der Strich; vierzehn Schlösser und eine Sprechklappe
    for s in (-1, 1):
        halbtuer(1.82, 2.5, 4.55, .20, 'Grundstein', M(s * 1.82, 0, 0), -s, 12); [(quader(1.62, .05, .15, 'Eisen', M(s * .97, -.025, z)), [dreh([(.040, 0), (.026, .028), (0, .036)], 5, 'Eisen', M(s * (.30 + i * .32), -.05, z + .075, 0, 90)) for i in range(5)]) for z in (.34, 1.30, 2.86)]
        for k in range(7): z = .52 + k * .475 + (.07 if k > 4 else 0); quader(.24, .09, .23, 'Bronze', M(s * .165, -.055, z)); dreh([(0, 0), (.032, 0)], 6, 'Leere', M(s * .165, -.102, z + .135, 0, 90)); karten([((s * .165 - .013, -.102, z + .05), (s * .165 + .013, -.102, z + .05), (s * .165 + .013, -.102, z + .125), (s * .165 - .013, -.102, z + .125))], 'Leere'); rohr([(s * .30, -.03, z + .115), (s * .46, -.03, z + .115)], .024, 'Eisen', 4)
    strich([(a, b + 2.1, c, d + 2.1) for q in (.95, .80) for a, b, c, d in kreis(q, 36)], -.010, .014); strich([(.875 * cos(a) + u, 2.1 + .875 * sin(a) + v, .875 * cos(a) - u, 2.1 + .875 * sin(a) - v) for a in [pi / 2 + k * 2 * pi / 7 for k in range(7)] for u, v in ((.05, .05), (.05, -.05))], -.012, .012)
    quader(.56, .06, .34, 'Eisen', M(1.02, -.045, 1.68)); karten([((.80, -.077, 1.74), (1.24, -.077, 1.74), (1.24, -.077, 1.96), (.80, -.077, 1.96))], 'Leere'); [rohr([(.80 + .073 * i, -.085, 1.73), (.80 + .073 * i, -.085, 1.97)], .011, 'Eisen', 4) for i in range(1, 6)]; quader(.56, .035, .05, 'Eisen', M(1.02, -.095, 1.64))
    rohr([(0, -.012, .02), (0, -.012, 4.5)], .022, 'Leere', 4); strich(massband(-1.6, -.62, 3.40, 10, .06) + zahl(14, .62, 3.36, .16), -.010)

# ---------------------------------------------------------------- Rückwand des Kampfplatzes
def zeichen_(k, m):
    """Vierzehn schlichte Formen für vierzehn Siegel. Erfunden, keine Wappen: Wer ein Haus sucht, soll keines finden."""
    s = 'Silber'; bl = lambda w, r0, L, b, x=0, z=0: lanze(L, b, s, m @ M(x, 0, z, 0, 0, w) @ M(0, 0, r0), .022, 0, 3); st = lambda P, d=.022: rohr([m @ Vector((x, 0, z)) for x, z in P], d, s, 3); o = lambda x, z, r=.05: dreh([(r, 0), (r * .7, .03), (0, .04)], 6, s, m @ M(x, 0, z, 0, 90))
    kr = lambda r, a=0, b=2 * pi, n=11, x=0, z=0: st([(x + r * cos(a + (b - a) * i / n), z + r * sin(a + (b - a) * i / n)) for i in range(n + 1)])
    [lambda: bl(0, -.27, .54, .12), lambda: [bl(w, -.27, .54, .075) for w in (38, -38)], lambda: (kr(.21), o(0, 0, .08)), lambda: [st([(-w, z), (w, z)], .026) for w, z in ((.24, 0), (.18, .13), (.18, -.13))], lambda: [bl(w, .03, .25, .075) for w in (0, 120, 240)], lambda: (st([(0, .27), (.19, 0), (0, -.27), (-.19, 0), (0, .27)]), o(0, 0)), lambda: [st([(-.20, z - .10), (0, z + .08), (.20, z - .10)], .025) for z in (.12, -.08)],
     lambda: [bl(w, .04, .24, .085) for w in (45, 135, 225, 315)], lambda: [st([(-.25 + .05 * i, z + .055 * sin(i * 1.26)) for i in range(11)]) for z in (.09, -.09)], lambda: [o(.19 * cos(a), .19 * sin(a), .055) for a in [pi / 2 + i * 2 * pi / 5 for i in range(5)]], lambda: (kr(.20, pi * .62, pi * 1.38, 7, .20), kr(.20, -pi * .38, pi * .38, 7, -.20)), lambda: (st([(-.23, -.15), (.23, -.15), (0, .24), (-.23, -.15)]), o(0, -.03)), lambda: [st(p) for p in (((-.09, -.23), (-.09, .23)), ((.09, -.23), (.09, .23)), ((-.23, .09), (.23, .09)), ((-.23, -.09), (.23, -.09)))], lambda: (kr(.21, pi, 2 * pi, 8), bl(0, -.19, .45, .07))][k]()
def D_Siegelring(): # Rückwand der Zählhalle: vierzehn Haussiegel, von jedem läuft eine Kette über ihre Rolle hinauf zum Kran
    L, h = lagen(2850, -4.0, 4.0, .72, 5.60, None, .542, (.95, 1.2, 1.45)); bossen(L, .10, f=.024); karten([((-4, .13, .7), (4, .13, .7), (4, .13, 5.6), (-4, .13, 5.6))], 'Mauer'); [karten([((s * 4, .12, 0), (s * 4, 1.5, 0), (s * 4, 1.5, 5.6), (s * 4, .12, 5.6))], 'Grundstein', None, (s, 0, 0)) for s in (-1, 1)]; karten([((-4, .1, 5.6), (4, .1, 5.6), (4, 1.5, 5.6), (-4, 1.5, 5.6))], 'Grundstein', None, (0, 0, 1)); karten([((-4, 1.5, 0), (4, 1.5, 0), (4, 1.5, 5.6), (-4, 1.5, 5.6))], 'Grundstein', None, (0, 1, 0))
    leiste(1.75, .40, .625, 0, 'Grundstein', 8.4); leiste(1.62, .33, .69, .40, 'Grundstein', 8.2); leiste(1.60, .20, .72, 5.60, 'Grundstein', 8.3); leiste(1.72, .22, .66, 5.78, 'Grundstein', 8.5)
    r = random.Random(7); X = []
    for k in range(14): reihe = k % 2; X.append(((k - 6.5) * .575, 2.02 if reihe else 3.80))
    strich([(-4, 2.02, 4, 2.02), (-4, 3.80, 4, 3.80)] + massband(-4, 4, 1.10, 40, .07), .090, .012); strich([(x, 1.10, x, z - .5) for x, z in X if z > 3], .090, .008)
    for k, (x, z) in enumerate(X):
        dreh([(.50, .0), (.47, .125), (.405, .125), (.38, .070), (0, .070)], 16, 'Grundstein', M(x, .10, z, 0, 90)); karten([[(x + q * cos(w), .10 - .128, z + q * sin(w)) for q, w in ((.422, v), (.422, v + pi / 8), (.455, v + pi / 8), (.455, v))] for v in [i * pi / 8 for i in range(16)]], 'Silber'); zeichen_(k, M(x, .005, z)); karten([((x - .20, .088, z - .80), (x + .20, .088, z - .80), (x + .20, .088, z - .56), (x - .20, .088, z - .56))], 'Leere'); kerben(x - .165, .082, z - .745, (3, 5, 8, 4, 10, 6, 9, 5, 7, 10, 4, 8, 6, 9)[k], k, .13)
        quader(.16, .16, .14, 'Eisen', M(x, .02, z + .46)); kettenlauf([(x, -.12, z + .54), (x, -.21, 5.0), (x, -.23, 6.22), (x * .985, -.34, 6.44), (x * .92, -.92, 7.80)], .49, .088, .026)
        dreh([(.15, -.070), (.095, -.030), (.095, .030), (.15, .070)], 8, 'Eisen', M(x, -.44, 6.28, 0, 0, 90))
    rohr([(-4.18, -.44, 6.28), (4.18, -.44, 6.28)], .045, 'Eisen', 6); [(kasten(x - .11, x + .11, -.60, 1.0, 5.99, 6.42, f=.03), lanze(.56, .10, 'Grundstein', M(x, -.30, 6.40), .06, 0, 4)) for x in (-4.12, -1.4375 * 1.0, 1.4375, 4.12)]
    # oben fehlt noch das Mauerwerk: angefangene Lage, ein Bock mit Flaschenzug
    [kasten(a, b, .35, 1.3, 6.0, o) for a, b, o in ((-3.9, -2.9, 6.55), (-2.86, -1.9, 6.55), (1.9, 2.8, 6.55), (2.84, 3.9, 6.55), (-3.9, -3.2, 7.10), (3.1, 3.9, 7.10))]; bohle((-.70, .8, 5.95), (0, .8, 7.75), .15, .15, saat=3); bohle((.70, .8, 5.95), (0, .8, 7.75), .15, .15, saat=4); bohle((-.42, .74, 6.7), (.42, .74, 6.7), .12, .10, saat=5); rohr([(0, .7, 7.6), (0, .66, 6.62)], .020, 'Seil', 4); kasten(-.30, .30, .40, .92, 6.12, 6.52)
    [quader(8.2, .42, .20, 'Grundstein', M(0, -.62 + .34 * i, .0 + .19 * i)) for i in range(2)]; tonlampe(M(-3.7, -.28, .39, 10, s=1.5)); tonlampe(M(3.75, -.28, .39, -10, s=1.5)); tonlampe(M(.05, -.28, .39, 5, s=1.5))

# ---------------------------------------------------------------- Kleines
def strohsack(m, L=1.05, b=.36, h=.20, saat=0, mat='Seil'):
    r = random.Random(saat); bm = bmesh.new(); nx, ny = 6, 4; V = [[bm.verts.new((b * (i / ny - .5) * (1 + .05 * sin(j * 2 + saat)), L * (j / nx - .5), .02 + h * max(0, sin(pi * i / ny)) ** .5 * (max(0, sin(pi * (j + .25) / (nx + .5))) ** .35) * r.uniform(.78, 1.08))) for i in range(ny + 1)] for j in range(nx + 1)]
    [bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i])) for j in range(nx) for i in range(ny)]; ab(bm, mat, m, True)
def D_Kokon(): # Lager der Diener: Strohsäcke in einer Reihe, am Fußende je ein Napf
    for k, x in enumerate((-.52, 0, .52)): strohsack(M(x, .06, 0, (2, -3, 1)[k]), 1.10, .44, .20, k); decke(.46, .62, .23, ('Asche', 'Fahne', 'Asche')[k], M(x + .01, -.14 + .04 * k, .02, (4, -5, 2)[k]), k + 3, 4, 4) if k != 1 else decke(.34, .24, .16, 'Asche', M(x, .42, .14, 8), 9, 4, 3); napf(x + .04, -.62, 0, g=.75)
    r = random.Random(3); [rohr([(x, y, .012), (x + r.uniform(-.09, .09), y + r.uniform(-.09, .09), .016)], .007, 'Seil', 3) for x, y in [(r.uniform(-.7, .7), r.uniform(-.6, .55)) for _ in range(12)]]; tonlampe(M(.26, .56, 0, 30), False); kasten(-.72, .72, .60, .66, 0, .30); kerben(-.60, .592, .10, 25, 5, .13)
def D_Netz(): # Kette mit leeren Halsringen, 2 m breit
    kette([(-1, -.05, .70), (-.45, -.05, .60), (.45, -.05, .60), (1, -.05, .70)], .23, .017)
    for x, w in ((-.62, 8), (0, -5), (.62, 14)): kette([(x, -.055, .58), (x, -.055, .40)], .15, .015); halsring(M(x, -.055, .20, w, 90, 0, .92), .165, 14, .022)
def D_Gras(): # Steinsplitter, Brotrinde
    r = random.Random(9); [splitter(r.uniform(.025, .060), 'Grundstein', M(r.uniform(-.24, .24), r.uniform(-.27, .3), .012, k * 70), k) for k in range(8)]; rohr([(.02, -.10, .016), (.09, -.04, .034), (.17, -.05, .034), (.22, -.12, .016)], lambda t: .034 * (.5 + sin(pi * t) * .6), 'Eiche', 5); [fels(.014, 'Seil', M(.08 + .05 * k, -.14 - .02 * k, .010), 1, .4, k) for k in range(3)]; dreh([(.035, 0), (.028, .012)], 6, 'Roetel', M(-.16, .16, .004)); dreh([(.045, 0), (.030, .02), (0, .024)], 5, 'Grundstein', M(-.05, .22, 0))
def D_Schutt(): # gestürztes Gerüst
    for k, (a, b) in enumerate((((-.75, -.40, .06), (.60, .42, 1.40)), ((-.45, -.62, .06), (.86, .16, 1.10)), ((-.70, .55, .07), (.92, -.30, .10)), ((-.20, .75, .06), (.42, -.55, .55)))): bohle(a, b, .10, .10, saat=k + 5)
    for k, (x, y, z, w, n) in enumerate(((.10, .10, .52, 32, -34), (-.20, .38, .05, -12, 3), (.45, -.38, .12, 58, 10), (-.34, -.18, .24, 28, -22))): quader(.20, 1.30, .035, 'Stollenholz', M(x, y, z, w, n))
    bohle((-.02, -.40, .52), (.55, -.06, .70), .06, .05, saat=9); [kasten(-.22, .22, -.15, .15, 0, .26, mx=M(x, y, z, w, n)) for x, y, z, w, n in ((-.42, .02, 0, 20, 0), (.62, .52, 0, -28, 0), (.12, -.48, .02, 50, 12))]; r = random.Random(4); [splitter(r.uniform(.05, .11), 'Grundstein', M(r.uniform(-.75, .85), r.uniform(-.65, .8), .04, k * 47), k) for k in range(7)]
    dreh([(.095, 0), (.130, .28), (.112, .28), (.10, .20), (0, .20)], 9, 'Eiche', M(-.60, -.45, .12, 60, 84)); rohr(weich([(.55, .36, 1.30), (.70, .10, .60), (.62, -.12, .05), (.80, -.38, .02), (.60, -.55, .02)]), .014, 'Seil', 4)
def D_Grab(): # Schreibtisch mit Büchern, Strichlisten und frischem Brot, daneben ein Hocker; lange Seite in y
    [bohle((x, y, 0), (x * .96, y * .98, .80), .09, .09, saat=int(x * 9 + y * 7) + 20, rau=.005) for x in (-.40, .30) for y in (-.76, .70)]; [quader(.172, 1.74, .05, 'Eiche', M(-.41 + .18 * k, -.03, .80)) for k in range(5)]; bohle((-.40, -.76, .35), (-.40, .70, .35), .07, .05, saat=9); bohle((.30, -.76, .62), (.30, .70, .62), .10, .04, saat=10)
    buch(M(-.22, -.58, .85, 8), .28, .38, .08); buch(M(-.20, -.60, .93, -6), .26, .35, .07, 'Fahne'); buch(M(-.23, -.57, 1.00, 18), .24, .32, .06); [buch(M(-.36 + .02 * k, .40 + .085 * k, .85, 90, 0, 0) @ M(0, 0, 0, 0, 0, 0), .07, .22, .30, ('Leder', 'Fahne', 'Leder', 'Banner')[k]) for k in range(4)]; quader(.36, .28, .010, 'Asche', M(.10, -.02, .852, 6)); [kerben(-.30, 0, z, n, k + 3, .11, 'Leere', M(.10, -.02, .866, 6) @ Matrix.Rotation(-pi / 2, 4, 'X') @ M(s=.50)) for k, (z, n) in enumerate(((.10, 15), (-.07, 13), (-.24, 9)))]
    quader(.26, .40, .022, 'Stollenholz', M(.16, .52, .85, 12)); brot(M(.17, .56, .872, 20)); dreh([(0, -.02), (.062, -.012), (.064, .015), (0, .022)], 7, 'Eiche', M(.14, .36, .92, 10, 78)); tinte(M(.26, -.30, .85)); tonlampe(M(-.12, .16, .85, -40, s=1.1)); [bohle((.68 + .10 * a, -.05 + .10 * b, 0), (.68 + .07 * a, -.05 + .07 * b, .44), .045, .045, saat=a + 2 * b + 30, rau=.003) for a in (-1, 1) for b in (-1, 1)]; dreh([(.17, .43), (.175, .48), (.16, .49)], 9, 'Eiche', M(.68, -.05, 0))
def tafelbrett(m, w, h, zeilen, saat):
    """Dunkle Tafel im Holzrahmen, darauf Strichlisten in Kreide."""
    quader(w, .035, h, 'Mauer', m); r = random.Random(saat); [quader(b, .055, t, 'Stollenholz', m @ M(x, 0, z)) for x, z, b, t in ((0, -.045, w + .10, .05), (0, h, w + .10, .05), (-w / 2 - .025, 0, .05, h), (w / 2 + .025, 0, .05, h))]; a = h / (zeilen + .3)
    for k in range(zeilen): z = h - (k + 1) * a; strich([(-w / 2 + .05, z + a * .35, -w / 2 + .13, z + a * .35)] + ([(-w / 2 + .09, z + a * .12, -w / 2 + .09, z + a * .62)] if k % 2 else []), -.024, .009, 'Asche', m); kerben(-w / 2 + .20, -.024, z + a * .08, r.randrange(6, int((w - .32) / .20) * 5 + 4), saat + k, a * .62, 'Bleich', m)
def D_Banner(): # Tafel mit Strichliste auf einer Stange
    rohr([(0, .03, 0), (0, .03, 1.3), (0, .03, 2.62)], .030, 'Eiche', 6); lanze(.30, .055, 'Eisen', M(0, .03, 2.60), .016, 0, 4); tafelbrett(M(0, -.03, 1.42, 0, 0), .84, .96, 6, 5); [ring(.040, z, .012, 'Seil', 6, 3, M(0, .02, 0)) for z in (1.50, 2.30)]; karten([((-.34, -.050, 1.432), (.34, -.050, 1.432), (.34, -.050, 1.448), (-.34, -.050, 1.448))], 'Roetel'); [bohle((x, y, .02), (0, .03, .34), .05, .05, saat=k, rau=.003) for k, (x, y) in enumerate(((-.22, -.12), (.22, -.12), (0, .20)))]

# ---------------------------------------------------------------- Türme hinter den Mauern
def D_Haus(): # Kranturm mit Tretrad
    quader(3.3, 2.5, 6.0, 'Mauer', M(0, 1.5, -1)); L, h = lagen(81, -1.7, 1.7, 0, 5.0, None, .5, (.8, 1.0, 1.25)); bossen(L, .20, f=.024); L2, h = lagen(82, -1.3, 1.3, 0, 5.0, None, .5, (.8, 1.0, 1.25)); [bossen(L2, -1.70, f=.024, tief=.06, mx=M(0, 1.5, 0, w)) for w in (-90, 90)]; [quader(3.8 - .14 * k, 2.9 - .1 * k, .17, 'Grundstein', M(0, 1.46, 5.13 - .15 * k)) for k in range(2)]
    bogen(.42, 1.0, 1.55, .07, 'Grundstein', M(0, .17, 2.9), 5, 6); scheibe(.42, 1.0, 1.55, 'Leere', M(0, .18, 2.9), 6); strich([(-1.7, 2.75, 1.7, 2.75)] + zahl(8, -1.4, 3.1, .3), .190, .016)
    c = Vector((.45, 1.75, 6.62)); R = 1.10 # das Rad: Achse in x, innen Trittbretter
    for x in (-.36, .36): ring(R, 0, .055, 'Stollenholz', 16, 4, M(c.x + x, c.y, c.z, 0, 0, 90)); [bohle((c.x + x, c.y + R * cos(a), c.z + R * sin(a)), (c.x + x, c.y - R * cos(a), c.z - R * sin(a)), .08, .05, saat=int(a * 9), rau=.004) for a in (.3, .3 + pi / 3, .3 + 2 * pi / 3)]
    [quader(.74, .20, .03, 'Eiche', M(c.x, c.y, c.z) @ Matrix.Rotation(k * pi / 8, 4, 'X') @ M(0, 0, -R + .03)) for k in range(16)]; rohr([(-1.0, c.y, c.z), (1.25, c.y, c.z)], .085, 'Eiche', 7); [bohle((x, c.y + s * .72, 5.25), (x, c.y, c.z + .1), .15, .13, saat=int(x * 5 + s) + 30) for x in (-.80, 1.05) for s in (-1, 1)]
    [bohle((-1.10, y, 5.25), (-1.10, y, 7.55), .16, .16, saat=k + 40) for k, y in enumerate((.45, 2.4))]; bohle((-1.10, 2.6, 7.35), (-1.10, -.12, 8.55), .19, .17, saat=44); bohle((-1.10, .45, 6.9), (-1.10, -.02, 8.35), .12, .11, saat=45); [ring(.13, 0, .035, 'Eisen', 8, 4, M(-1.10, y, z, 0, 0, 90)) for y, z in ((-.05, 8.36),)]; rohr([(-1.10, -.13, 8.30), (-1.10, -.10, 6.42)], .022, 'Seil', 4); rohr([(-1.10, .10, 8.42), (-.92, 1.70, 6.74)], .020, 'Seil', 4); kasten(-1.38, -.82, -.13, .30, 5.72, 6.15); [rohr([(-1.10, -.10, 6.42), (-1.10 + s * .28, .08, 6.14)], .016, 'Seil', 3) for s in (-1, 1)]; rohr([(-1.0, c.y - .02, c.z), (-.80, c.y, c.z)], .14, 'Seil', 7)
    lanze(.36, .06, 'Eisen', M(-1.10, -.02, 8.55), .02, 0, 4)
def D_HausB(): # Rand der alten Halle: rußschwarz, Bogen und gewundener Pfeiler stehen noch
    r = random.Random(5)
    quader(2.7, 2.0, 5.6, 'Basalt', M(0, 1.5, 0)); u = lambda z: (-.62, .62) if z < 4.4 else (-.34, .34) if z < 4.9 else None; L, h = lagen(5, -1.45, 1.45, 0, 5.6, u, .56, (.6, .8, 1.0)); d = {}; [d.setdefault(r.choice(('Basalt', 'Basalt', 'Ruine')), []).append((*q, r.uniform(0, .05))) for q in L]; [bossen(q, .35, m, .03, .12) for m, q in d.items()]; karten([((-.7, .42, 0), (.7, .42, 0), (.7, .42, 5.0), (-.7, .42, 5.0))], 'Leere'); L, h = lagen(6, -1.0, 1.0, 0, 5.6, None, .56, (.6, .8, 1.0)); L = [(*q, r.uniform(0, .04)) for q in L]; [bossen(L, -1.40, 'Basalt', .03, .06, M(0, 1.5, 0, w)) for w in (-90, 90)]
    for k, (a, b) in enumerate(((-1.45, 1.45), (-1.45, 1.05), (-1.20, .95), (-1.10, .40), (-.75, .15), (-.60, -.10))): # die Lagen treten nach oben zurück, wo die Wand abgebrochen ist
        for x0, x1, *_ in lagen(k + 60, a, b, 0, .56, None, .56, (.55, .7, .85))[0]: v = r.uniform(0, .06); stein(x1 - x0 - .01, 1.14 - v, .55, r.choice(('Basalt', 'Basalt', 'Ruine')), M((x0 + x1) / 2, .93 + v / 2, 5.6 + k * .56), 0, .02)
    bogen(.66, 3.0, 4.75, .10, 'Ruine', M(0, .22, 0), 6, 9); bogen(.80, 3.0, 4.95, .06, 'Ruine', M(0, .16, 0), 5, 9); [rohr([(1.02 * s + .14 * cos(a0 + t * 5), .12 + .14 * sin(a0 + t * 5), .3 + t * 5.2) for t in [i / 9 for i in range(10)]], .095, 'Ruine', 5) for s in (-1, 1) for a0 in (0, 2.09, 4.19)]; [dreh([(.40, 0), (.40, .2), (.28, .4)], 9, 'Ruine', M(s * 1.02, .12, 0)) for s in (-1, 1)]
    [rohr([(-.35 + .20 * cos(a0 + t * 3), 1.9 + .20 * sin(a0 + t * 3), 5.5 + t * h_) for t in [i / 9 for i in range(10)]], .13, 'Basalt', 6) for a0, h_ in ((0, 4.6), (2.09, 3.9), (4.19, 4.3))]; dreh([(.42, 5.55), (.42, 5.75), (.30, 5.95)], 9, 'Basalt', M(-.35, 1.9, 0)); [splitter(r.uniform(.14, .26), 'Basalt', M(r.uniform(-1.2, 1.2), r.uniform(1.8, 2.4), 5.7, k * 50), k) for k in range(5)]
    faden([(-1.25, .16, 6.9), (-.3, .10, 6.2), (.6, .10, 6.0), (1.35, .20, 6.5)], .014); faden([(-.45, .02, 4.6), (0, -.02, 4.1), (.5, .02, 3.9)], .013)

# ---------------------------------------------------------------- Zusatzteile
def pflock(offen):
    kasten(-.36, .36, -.36, .36, 0, .10, f=.035); strich([(a, b, c, d) for a, b, c, d in kreis(.315, 20)], 0, .020, 'Roetel', M(0, 0, .104, 0, -90)); dreh([(.22, .10), (.22, .15), (.15, .19), (.13, .22)], 8, 'Eisen', M(rz=22.5)); [quader(.075, .17, .50, 'Eisen', M(s * .085, 0, .20)) for s in (-1, 1)]; quader(.10, .16, .22, 'Eisen', M(0, 0, .20)); [dreh([(.030, 0), (.018, .022)], 5, 'Silber', M(.24 * cos(a), .24 * sin(a), .10)) for a in (.785, 2.356, 3.927, 5.498)]
    P = [(.165 * cos(a), .165 * sin(a)) for a in [i / 10 * 2 * pi for i in range(11)]]
    if offen: rohr([M(-.12, -.20, .24, 0, 38) @ Vector((x, y, 0)) for x, y in P], .030, 'Eisen', 5); dreh([(.052, -.17), (.052, -.13), (.032, -.125), (.032, .15), (.015, .17)], 7, 'Silber', M(.235, -.16, .135, 24, 90)); [splitter(.022, 'Grundstein', M(x, y, .115), k) for k, (x, y) in enumerate(((.10, -.30), (.30, .08), (-.28, .10)))]
    else: rohr([(-.17, 0, .60), (.17, 0, .60)], .034, 'Silber', 6); [dreh([(.055, 0), (.055, .025), (.03, .045)], 7, 'Silber', M(s * .125, 0, .60, 0, 0, s * 90)) for s in (-1, 1)]; rohr([(0, -.150 + x * 1.15, .475 + y * 1.10) for x, y in P], .034, 'Eisen', 5)
def D_Pflock(): pflock(False)
def D_PflockOffen(): pflock(True)
def grobglied(m, b=.075, l=.124, d=.026): rohr([m @ Vector(p) for p in ((-b, -l * .5, 0), (0, -l, 0), (b, -l * .5, 0), (b, l * .5, 0), (0, l, 0), (-b, l * .5, 0), (-b, -l * .5, 0))], d, 'Eisen', 4)
def D_Kettenglied(): grobglied(M()); o = teile[-1]; y = [v.co.y for v in o.data.vertices]; o.data.transform(Matrix.Diagonal((1, .30 / (max(y) - min(y)), 1, 1)))
def D_Halsring(): halsring(M(-.02, .04, .032, 14), .175, 34, .028); grobglied(M(.02, .52, .030, 12), .062, .105, .023); grobglied(M(.07, .68, .060, 28, 0, 64), .062, .105, .023); rohr([(-.055, .245, .034), (-.045, .36, .036), (.02, .40, .036), (.03, .30, .034)], .018, 'Eisen', 4)
def D_Quader(): # hängt am Haken, der Haken ist der Ursprung
    z0 = -2.90; kasten(-1.2, 1.2, -1.2, 1.2, z0, z0 + 1.6, f=.055); rohr([(0, 0, .02), (0, 0, -.10), (.075, 0, -.17), (.055, 0, -.27), (-.04, 0, -.29), (-.09, 0, -.22)], .034, 'Eisen', 6); ring(.055, 0, .022, 'Eisen', 8, 4, M(0, 0, .0, 0, 90))
    for s in (-1, 1): # zwei Seile unter dem Stein durch, oben am Haken zusammen
        x = s * .72; rohr([(0, 0, -.25), (x * .80, -.95, z0 + 1.68), (x, -1.22, z0 + 1.58), (x, -1.235, z0 + .02), (x, -1.18, z0 - .03), (x, 1.18, z0 - .03), (x, 1.235, z0 + .02), (x, 1.22, z0 + 1.58), (x * .80, .95, z0 + 1.68), (0, 0, -.25)], .036, 'Seil', 5); [quader(.20, .10, .10, 'Stollenholz', M(x, y * 1.19, z0 + 1.54)) for y in (-1, 1)]
    seil = [ring(.075, z, .026, 'Seil', 8, 4) for z in (-.36, -.42)]; m = [strich(zahl(14, -.34, z0 + .55, .46) + [(-1.12, z0 + 1.30, 1.12, z0 + 1.30)], -1.208, .024), strich(zahl(14, -.34, z0 + .55, .46), -1.208, .024, 'Roetel', M(0, 0, 0, -90))]; flachstrich([(-1.1, -1.1, 1.1, 1.1), (-1.1, 1.1, 1.1, -1.1)], z0 + 1.606, .020)
def D_Kran(): # Mast am Rand, der Ausleger reicht nach -y über den Kampfplatz
    kasten(-.62, .62, -.62, .62, 0, .30, f=.05); bohle((0, 0, .28), (0, 0, 5.80), .36, .36, saat=3); [bohle((.95 * cos(a), .95 * sin(a), .06), (.12 * cos(a), .12 * sin(a), 1.75), .16, .15, saat=int(a * 7)) for a in (.785, 2.356, 3.927, 5.498)]; [bohle(p, q, .15, .14, saat=k + 8) for k, (p, q) in enumerate((((-1.0, 0, .08), (1.0, 0, .08)), ((0, -1.0, .08), (0, 1.0, .08))))]
    bohle((0, 1.35, 5.62), (0, -4.30, 5.62), .28, .24, saat=11); bohle((0, -.16, 3.75), (0, -2.35, 5.50), .20, .18, saat=12); bohle((0, .16, 4.45), (0, 1.10, 5.50), .16, .15, saat=13); [quader(.41, .41, .08, 'Eisen', M(0, 0, z)) for z in (5.28, 3.62, 1.80)]; rohr([(0, 0, 5.75), (0, 0, 6.0)], .06, 'Eisen', 6)
    [dreh([(.20, -.06), (.20, -.04), (.13, -.02), (.13, .02), (.20, .04), (.20, .06)], 10, 'Eisen', M(x, y, z, 0, 0, 90)) for x, y, z in ((0, -4.10, 5.30), (0, 0.62, 5.88))]; [quader(.03, .22, .50, 'Eisen', M(s * .10, -4.10, 5.20)) for s in (-1, 1)]; rohr([(-.14, -4.10, 5.30), (.14, -4.10, 5.30)], .03, 'Eisen', 5)
    rohr([(0, -4.10 + .02, 5.47), (0, .62, 6.0 - .02), (0, .80, 5.86), (0, .62, 1.22)], .026, 'Seil', 4); rohr([(-.46, .62, 1.10), (.46, .62, 1.10)], .15, 'Seil', 8); [(ring(.30, 0, .030, 'Stollenholz', 10, 4, M(s * .52, .62, 1.10, 0, 0, 90)), [bohle((s * .52, .62 - .42 * cos(a), 1.10 - .42 * sin(a)), (s * .52, .62 + .42 * cos(a), 1.10 + .42 * sin(a)), .05, .04, saat=int(a * 5) + 3, rau=.003) for a in (.4, 1.45, 2.5)]) for s in (-1, 1)]; [bohle((s * .40, .62, .12), (s * .40, .62, 1.18), .12, .12, saat=50 + s) for s in (-1, 1)]
    rohr([(0, -4.295, 5.30), (0, -4.295, 5.02)], .026, 'Seil', 4); strich(massband(-3.9, -.5, 5.58, 17, .07), -.128, .012, 'Roetel', M(0, 0, 0, 90))
PN = 10. # Neigung der Pultplatte in Grad, das untere Ende liegt beim Schreiber (+y)
def D_Pult(): # Schreibpult: Eichenkorpus mit Spitzbogenfeldern, vorn ein Steg für Tinte und Feder; der Schreiber steht bei +y
    leiste_ = [quader(1.10, .74, .09, 'Grundstein', M(0, 0, 0)), quader(.92, .56, .93, 'Eiche', M(0, 0, .09)), quader(1.02, .66, .06, 'Eiche', M(0, 0, .09)), quader(1.02, .66, .05, 'Eiche', M(0, 0, .96))]; [(bogen(.17, .36, .64, .018, 'Bronze', M(x, -.285, .24), 4, 6), scheibe(.15, .35, .61, 'Stollenholz', M(x, -.283, .24), 5)) for x in (-.23, .23)]; [(bogen(.15, .36, .64, .018, 'Bronze', M(s * .465, 0, .24, s * 90), 4, 6), scheibe(.13, .35, .61, 'Stollenholz', M(s * .463, 0, .24, s * 90), 5)) for s in (-1, 1)]
    m = M(0, .04, 1.095, 0, -PN); quader(1.16, .74, .045, 'Eiche', m @ M(0, 0, -.045)); quader(1.16, .035, .05, 'Eiche', m @ M(0, .355, 0)); keile([[[(x, y, z) for y, z in ((-.30, 1.0), (.30, 1.0), (.36, 1.01), (-.30, 1.11))] for x in (-.46, .46)]], 'Eiche'); quader(1.16, .16, .045, 'Eiche', M(0, -.40, 1.115)); tinte(M(.42, -.40, 1.16)); feder(M(-.20, -.40, 1.168, 80, 90), .26); tonlampe(M(-.44, -.41, 1.16, -40, s=.9))
    [quader(.012, .34, .004, 'Bronze', m @ M(s * .55, 0, 0)) for s in (-1, 1)]
def seiten(b, l, h, saat):
    """Aufgeschlagene Seiten: zwei gewölbte Blöcke, Zeilen als Strichliste, unter jeder Seite ein sauberer Strich. Lesbar von -y her."""
    prof = [(0, .55), (.06, .92), (.20, 1.0), (.55, .86), (1, .62)]
    for s in (-1, 1):
        P = [(s * b * t, h * z) for t, z in prof]; keile([[[(x, y, z) for x, z in P + [(s * b, .018), (0, .018)]] for y in (-l / 2, l / 2)]], 'Asche'); z_ = lambda t: h * next(a[1] + (c[1] - a[1]) * (t - a[0]) / (c[0] - a[0]) for a, c in zip(prof, prof[1:]) if a[0] <= t <= c[0]) + .003; r = random.Random(saat + s); Q = []
        def f(u0, v0, u1, v1, d=.0035): q = Vector((-(v1 - v0), u1 - u0)).normalized() * d; Q.append([(s * b * (u + w * q.x / b) if s > 0 else -b * (1 - (u + w * q.x / b)), v + w * q.y, z_(u if s > 0 else 1 - u)) for u, v, w in ((u0, v0, -1), (u1, v1, -1), (u1, v1, 1), (u0, v0, 1))])
        for k in range(7):
            v = l * (.36 - .105 * k); f(.12, v + .008, .22, v + .008); u = .30
            for j in range(r.randrange(8, 16)): f(u, v - .008, u, v + .022) if j % 5 < 4 else f(u - .16, v - .002, u - .01, v + .016); u += .040 if j % 5 < 4 else .024
        karten(Q, 'Leere', None, (0, 0, 1)); Q = []; f(.10, -l * .40, .90, -l * .40, .005); karten(Q, 'Roetel', None, (0, 0, 1))
def D_Buch(): quader(.70, .50, .018, 'Leder'); seiten(.325, .46, .085, 3); rohr([(0, -.25, .012), (0, .25, .012)], .020, 'Leder', 5); [quader(.05, .05, .024, 'Bronze', M(x * .325, y * .225, 0)) for x in (-1, 1) for y in (-1, 1)]; quader(.022, .22, .004, 'Banner', M(.02, -.17, .062, 4, 10))
def D_BuchZu(): quader(.36, .50, .020, 'Leder'); quader(.335, .47, .100, 'Asche', M(.004, 0, .018)); quader(.36, .50, .020, 'Leder', M(0, 0, .116)); rohr([(-.178, -.25, .068), (-.178, .25, .068)], .060, 'Leder', 7, None, .45); [quader(.055, .055, .026, 'Bronze', M(.155, y * .222, .113)) for y in (-1, 1)]; [quader(.075, .045, .146, 'Bronze', M(.150, y, -.003)) for y in (-.11, .11)]; lanze(.26, .045, 'Bronze', M(-.01, -.13, .137, 0, -90), .008, 0, 4); quader(.022, .10, .006, 'Banner', M(.03, -.28, .060, 0, 24))
def D_Durchstieg(): # aufgebrochene Wand mit Leiter, freistehend; Rückseite bei y=0, alles steht nach -y vor
    karten([((-.62, -.02, 0), (.62, -.02, 0), (.62, -.02, 2.0), (-.62, -.02, 2.0))], 'Leere'); W = [(-.46, .52), (-.54, .44), (-.42, .54), (-.52, .46), (-.44, .36)]; h = 1.92 / 5
    for k, (a, b) in enumerate(W): v = .02 * (k % 2); kasten(-.80, a, -.20 - v, 0, k * h, (k + 1) * h - .008, f=.022); kasten(b, .80, -.21 + v, 0, k * h, (k + 1) * h - .008, f=.022)
    kasten(-.80, .10, -.22, 0, 1.92, 2.20, f=.025); kasten(.11, .80, -.20, 0, 1.92, 2.17, f=.025); [splitter(q, 'Grundstein', M(x, y, z, k * 50), k + 5) for k, (x, y, z, q) in enumerate(((-.58, -.34, .07, .14), (.62, -.32, .06, .13), (.42, -.42, .04, .08), (-.36, -.44, .04, .07), (-.40, -.09, 1.86, .10), (.38, -.10, 1.84, .09)))]
    f = lambda x, z: (x * (1 - .05 * z), -.40 + .155 * z, z); [bohle(f(s * .24, .0), f(s * .24, 2.12), .065, .06, saat=5 + s, rau=.004) for s in (-1, 1)]; [rohr([f(-.27, z), f(.27, z)], .022, 'Eiche', 5) for z in [.24 + .30 * k for k in range(6)]]; strich([(-.74, 2.05, -.12, 2.05)], -.226, .010); haende([((-.66, 1.02, .20, -12, True), -.232), ((.66, 1.24, .23, 9, False), -.236), ((.62, .62, .16, -6, False), -.236), ((-.68, .54, .15, 14, True), -.232)])
def D_Lampe(): # Ton, an drei Drähten an einem Ring: der Ring ist der Griff
    z = -.33; ring(.030, 0, .008, 'Eisen', 8, 4, M(0, 0, -.02, 0, 90)); [rohr([(0, 0, -.045), (.088 * cos(a), .088 * sin(a), z + .075)], .0045, 'Eisen', 3) for a in (pi / 2, pi / 2 + 2.09, pi / 2 + 4.19)]; tonlampe(M(0, 0, z))
def D_Stempelstab(): # Griff im Ursprung, Stiel entlang z, die Stempelfläche schaut nach +y, gegenüber ein Dorn
    rohr([(0, 0, -.45), (0, 0, .4), (0, 0, 1.18)], .021, 'Eisen', 8); dreh([(0, -.50), (.030, -.46), (.034, -.43), (.022, -.40)], 8, 'Bronze'); rohr([(.027 * cos(a * 1.9), .027 * sin(a * 1.9), -.16 + .028 * a) for a in [i * .55 for i in range(22)]], .010, 'Leder', 3); [ring(.025, z, .010, 'Bronze', 8, 4) for z in (-.18, .19, .86)]
    [lanze(.26, .040, 'Eisen', M(0, 0, .84, k * 90 + 45) @ M(0, .020, 0, 0, -5), .012, .05, 4) for k in range(4)]; m = M(0, 0, 1.085); kasten(-.085, .085, -.13, .10, -.085, .085, 'Eisen', .020, m); keile([[[(s * a, y, t * a) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, y in ((.085, .09), (.125, .13), (.125, .19), (.110, .205))]], 'Eisen', m); [rohr([m @ Vector((s * .128, y, t * .128)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .010, 'Bronze', 4) for y in (.14,)]
    f = m @ M(0, .207, 0, 180); strich([(-.085, -.085, .085, -.085), (.085, -.085, .085, .085), (.085, .085, -.085, .085), (-.085, .085, -.085, -.085)] + [(-.050 + .025 * k, -.050, -.050 + .025 * k, .050) for k in range(4)] + [(-.070, -.035, .050, .040)], 0, .006, 'Glut', f); keile([[[m @ Vector((s * a, y, t * a)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, y in ((.055, -.12), (.050, -.17), (.004, -.27))]], 'Eisen'); lanze(.12, .035, 'Eisen', M(0, 0, 1.165), .016, 0, 4)

# ---------------------------------------------------------------- Ansicht und Ausgabe
def szene(v):
    """Kampfplatz und Gang zugleich, Aufstellung wie in Hallen.cs, kühles Schachtlicht und wenige Lampen."""
    s = bpy.context.scene; r = random.Random(5); n = 9
    for o in v.values(): o.location = (0, 0, -60)
    def S_(t, x, y, rz=0, g=1., z=0, rx=0): o = v[t].copy(); o.location = (x, y, z); o.rotation_euler = (radians(rx), 0, radians(rz)); o.scale = (g, g, g); s.collection.objects.link(o)
    waende = ('WandA', 'WandB', 'WandNische', 'WandNische', 'WandBruch', 'WandB', 'WandNische', 'WandA', 'WandB')
    for i in range(n):
        for j in range(n): S_(r.choice('AAAAABBBCCC').join(('Boden', '')) if (i, j) not in ((1, 2), (6, 2)) else 'BodenD', i * 2 + 1, j * 2 + 1, r.randrange(4) * 90)
        S_(waende[i], i * 2 + 1, n * 2) if not 1 < i < 7 else 0; S_(waende[(i * 2 + 1) % 9], n * 2, i * 2 + 1, -90)
    S_('Siegelring', 9, 18.2); S_('Pfeiler', 17.2, 17.2); S_('BodenSiegel', 9, 8, 0, 1, -.04); S_('Glutschrein', 9, 8); S_('Saeule', 1.4, 16.8); S_('Pfeiler', 3.6, 4); S_('PfeilerBruch', 14, 4); S_('Saeule', 14.6, 12.6, 20); S_('Grab', 16.3, 8.4, -90); S_('Kokon', 16.7, 14.4, -90); S_('Schutt', 4.6, 7.6, 30); S_('Feuerbecken', 3, 14); S_('Feuerbecken', 15.5, 2.5); S_('Banner', 12.9, 14.2, -20); S_('Netz', 17.4, 5, -90, 1, 2.9); S_('Netz', 3, 17.4, 0, 1, 2.9)
    for k in range(6): S_('Gras', r.uniform(1, 17), r.uniform(1, 17), k * 60)
    S_('Pult', 8.2, 13.4); S_('Buch', 8.2, 13.44, 0, 1, 1.10, -PN); S_('Kran', 5.6, 15.2, 20, .95); S_('Quader', 4.0, 11.2, 12, .55, 3.0); S_('Durchstieg', 17.86, 11.1, -90); S_('Pflock', 11.6, 11.6); S_('PflockOffen', 14.9, 9.2); S_('Halsring', 12.6, 9.6, 40); S_('BuchZu', 10.1, 5.2, 30, 1.0); S_('Lampe', 11.6, 5.2, 0, 1.0, .4); S_('Stempelstab', 7.1, 13.1, 200, 1, .5)
    a, b = Vector((11.9, 11.4)), Vector((14.6, 9.4)); m = int((b - a).length / .235); [S_('Kettenglied', *a.lerp(b, (k + .5) / m), grad(atan2_(b - a)) - 90, 1, .05) for k in range(m)]
    for t, x, y, w in (('Haus', 2.5, 19.5, 0), ('HausB', 15, 19.5, 0), ('HausB', 19.5, 4, -90), ('Haus', 19.5, 10, -90)): S_(t, x, y, w)
    def flamme(x, y, z, g, e=380): lanze(.62 * g, .15 * g, 'Glut', M(x, y, z - .08), .11 * g); teile.clear(); licht(x, y, z + .9, (1, .62, .32), e * g)
    flamme(3, 14, 1.12, .8); flamme(15.5, 2.5, 1.12, .8); licht(9, 7.1, 1.7, (1, .60, .28), 260); licht(5, 17.0, 1.6, (1, .62, .32), 60); licht(9, 13, 5.2, (.70, .82, 1), 420); licht(16.4, 11, 3, (1, .66, .38), 160); licht(16.6, 5, 2, (1, .62, .32), 70); licht(0, 0, 0, (.62, .74, .95), 1.5, 'SUN', (38, 0, 30)); licht(0, 0, 0, (.45, .55, .75), .45, 'SUN', (62, 0, -25)); kamera(Vector((10.5, 11.5, 1.2)), (-.55, -.78, .98), 27, 42, '/tmp/fron_szene.png', (1500, 950), (.018, .022, .030))
def atan2_(v): return math.atan2(v.y, v.x)

TEILE = [f for n, f in list(globals().items()) if n.startswith('D_') and callable(f)]
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; ziel = H.OUT
    if 'Ziel' in arg: i = arg.index('Ziel'); ziel = os.path.join(arg[i + 1], ''); del arg[i:i + 2]
    nur = [a for a in arg if a not in ('Bild', 'Szene', 'Nah')]; H.neu(); stoffe(); fertig = []; [setattr(m, 'use_backface_culling', m.name not in ('Banner', 'Leder', 'Fahne', 'Asche')) for m in bpy.data.materials] # wie im Spiel: Rückseiten fehlen
    for i, f in enumerate(TEILE):
        if nur and not any(f.__name__.startswith(a) for a in nur): continue
        rnd.seed(i); f(); o = H.fuege(f.__name__); o.data.validate(); fertig.append(o)
        for q in o.data.polygons: q.use_smooth = True
        o.data.set_sharp_from_angle(angle=radians(40))
    for o in fertig: print('##', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(x, 2) for x in o.dimensions], [m.name for m in o.data.materials])
    if 'Szene' in arg: szene({o.name[2:]: o for o in fertig})
    elif 'Bild' in arg:
        fertig.sort(key=lambda o: -o.dimensions.z); x = y = 0; tiefe = 0; breit = max(8 if len(fertig) < 7 else 31, max(o.dimensions.x for o in fertig) + 1)
        for o in fertig: # Kontaktbogen: nach Größe geordnet, die hohen hinten
            b = o.dimensions.x + .5
            if x + b > breit: x = 0; y -= tiefe + 1.0; tiefe = 0
            o.location = (x + b / 2 - sum(q[0] for q in o.bound_box) / 8, y, -min(q[2] for q in o.bound_box)); x += b; tiefe = max(tiefe, o.dimensions.y, o.dimensions.z * .75)
        bpy.context.view_layer.update(); P = [o.matrix_world @ Vector(q) for o in fertig for q in o.bound_box]; a, b = [Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max)]; ort = (a + b) / 2; w = max((b - a).x * 1.25, ((b - a).z + (b - a).y * .7) * 1.95) + .5
        for e, r, c in ((3.0, (50, 0, 35), (1, .92, .82)), (1.4, (60, 0, -120), (.6, .75, 1)), (1.0, (70, 0, -20), (1, 1, 1))): licht(0, 0, 0, c, e, 'SUN', r)
        kamera(ort, (-.30, -1, .62), w, 40, f"/tmp/fron_{nur[0] if nur else 'alles'}.png", (1700, 1050), (.20, .22, .25))
    else:
        os.makedirs(ziel, exist_ok=True)
        for o in fertig:
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.transform(Matrix.Rotation(pi, 4, 'Z'))
            bpy.ops.export_scene.fbx(filepath=ziel + o.name + '.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
