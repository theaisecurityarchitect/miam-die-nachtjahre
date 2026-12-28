"""Bausatz für Akt IX, Halle 18: W_ Ungwemar (Jahr 3055), die Stadt im Netz. Brücken aus versteinerter Seide, unten nichts. Schön, nicht nur schrecklich:
Laternen aus Pilzlicht, Wäsche auf Fäden, an den Türen Wappen, die man von oben kennt, mit einer Spinne darübergestickt. Gleiche Maße und Namen wie G_ und D_.
blender -b --factory-startup -P nachtjahre_ungwemar.py [-- [Ziel ORDNER] [Teilnamen] [Bild | Szene ungwemar | Szene ungwemar_kampf]]   Ablauf und Stoffe: nachtjahre_werk.py
Lichtpunkte (Höhe über dem Ursprung): Glutschrein 1.62, Laterne 2.20 (vor der Säule, y = -.46), Saeule 2.30 (y = -.46), Feuerbecken 1.12."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from math import atan2
from nachtjahre_werk import *
ST, BEIN, FAD, TUCH, PILZ, NACHT = 'Steinseide', 'Knochen', 'Kokon', 'Nachtseide', 'Pilzlicht', 'Nachtlicht'

# ---------------------------------------------------------------- Werkzeug: gezogene Seide
def strang(P, r0, r1, mat=ST, seg=7, glatt=True):
    """Seidenstrang, an den Enden dick, in der Mitte dünn gezogen."""
    P = weich(P) if glatt else P; return rohr(P, lambda t: lerp(r1, r0, abs(2 * t - 1) ** 2.2), mat, seg)
def pilz(m, g=1., licht_=PILZ, stiel=BEIN, neig=.0):
    """Leuchtpilz: Stiel und Hut, der Hut leuchtet von unten und oben."""
    rohr([m @ Vector(p) for p in ((0, 0, 0), (neig * .4 * g, 0, .5 * g), (neig * g, 0, .85 * g))], lambda t: .085 * g * (1.15 - .4 * t), stiel, 5); dreh([(.06 * g, -.10 * g), (.34 * g, -.06 * g), (.30 * g, .10 * g), (.15 * g, .22 * g), (0, .26 * g)], 8, licht_, m @ M(neig * g, 0, .85 * g))
def glas(m, g=1., an=True):
    """Laternenkörper: Tropfen aus dünner Seide in vier Knochenrippen, darin drei Pilze. Ursprung Mitte, .62 g hoch."""
    m = m @ M(s=g)
    dreh([(0, -.24), (.13, -.17), (.19, -.02), (.16, .12), (.07, .23), (0, .27)], 8, PILZ if an else ST, m)
    for k in range(4): a = k * pi / 2 + pi / 4; rohr([m @ Vector((q * cos(a), q * sin(a), z)) for q, z in ((.02, -.30), (.14, -.19), (.205, -.02), (.175, .13), (.08, .25), (.01, .33))], .014 * g, BEIN, 4)
    dreh([(.10, .20), (.075, .27), (.02, .34), (0, .36)], 7, 'Silber', m); dreh([(.075, -.20), (.045, -.27), (0, -.34)], 7, 'Silber', m); lanze(.16, .025, TUCH, m @ M(0, 0, -.30, 30, 180), .006, 0, 3)
def vorhang(xa, xb, zo, zu, y, falten, mat, tiefe=.05, n=16, m=4, saum=None, mx=None): return stoffbahn(xa, xb, zo, zu, y, falten, mat, mx, tiefe, n, m, None, saum)
def waesche(x0, x1, z, y, L, saat=0, mx=None):
    """Leine zwischen zwei Punkten, daran kleine und große Hemden."""
    mx = mx or Matrix(); r = random.Random(saat); h = lambda t: z - .16 * 4 * t * (1 - t); rohr([mx @ Vector((lerp(x0, x1, i / 8), y, h(i / 8))) for i in range(9)], .009, FAD, 3)
    for k, (t, g, stoff) in enumerate(L):
        x = lerp(x0, x1, t); q = h(t) + .01; w = r.uniform(-4, 4); m = mx @ M(x, y - .008, q, r.uniform(-14, 14), r.uniform(-3, 8), w); s = g; F_ = [(-.20, 0), (.20, 0), (.34, -.16), (.27, -.24), (.17, -.15), (.19, -.62), (.06, -.60), (-.05, -.64), (-.19, -.61), (-.17, -.15), (-.27, -.24), (-.34, -.16)]
        bm = bmesh.new(); V = [bm.verts.new((a * s, .03 * sin(a * 9 + k) * (b < -.3), b * s)) for a, b in F_]; [bm.faces.new([V[i] for i in f]) for f in ((0, 9, 4, 1), (1, 4, 3, 2), (0, 11, 10, 9), (9, 8, 7, 4), (4, 7, 6, 5))]; bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.y > 0]; ab(bm, stoff, m, False)
def dorn(P, r, mat=BEIN, seg=5): return rohr(weich(P), lambda t: r * (1.1 - 1.02 * t) + .002, mat, seg)
def spitzband(w, h0, h1, z, y, r, mat, n=7, seg=5, mx=None): return rohr([(x, y, q + z) for x, q in spitzbogen(w, h0, h1, n)], r, mat, seg, mx)

# ---------------------------------------------------------------- Wände: Seidenbahnen, zwischen Rippen gezogen und versteinert; am Stoß x = ±1 immer dieselbe Rippe
def bahn(saat, loch=None, falten=5, tief=.045, z0=.34, zo=4.20, hinten='Leere', nx=20, nz=9):
    r = random.Random(saat); ph = r.uniform(0, 6); X = [-1 + 2 * i / nx for i in range(nx + 1)]; Z = [lerp(z0, zo, j / nz) for j in range(nz + 1)]
    def y(x, z): t = (z - z0) / (zo - z0); rand = max(0, 1 - x ** 6); return .12 + .10 * sin(pi * t) ** .8 - rand * tief * (1 + .5 * sin(z * 1.3 + ph)) * (cos(x * falten * pi + .5 * sin(z * .8 + ph)) + .3 * cos(x * falten * 2.3 * pi))
    bm = bmesh.new(); V = [[bm.verts.new((x, y(x, z), z)) for x in X] for z in Z]
    for a, b in zip(V, V[1:]):
        for i in range(nx):
            c = (a[i].co + b[i + 1].co) / 2
            if not (loch and loch(c.x, c.z)): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    [bm.verts.remove(v) for v in list(bm.verts) if not v.link_faces]; ab(bm, ST, None, True)
    if loch: karten([((-.98, .52, .30), (.98, .52, .30), (.98, .52, 4.2), (-.98, .52, 4.2))], hinten)
def seidenwand(saat, loch=None, spitzen=True, **k):
    """Sockel, Bahn, Krone. Traufe zum Stehen auf 4.46 wie bei G_."""
    leiste(.70, .22, .25, 0, 'Basalt'); leiste(.56, .13, .27, .22, ST); bahn(saat, loch, **k); leiste(.52, .10, .30, 4.16, ST); leiste(.80, .20, .24, 4.26, ST)
    karten([((-1, .62, 0), (1, .62, 0), (1, .62, 4.3), (-1, .62, 4.3))], ST, None, (0, 1, 0)); [karten([((s, .12, .1), (s, .62, .1), (s, .62, 4.3), (s, .12, 4.3))], ST, None, (s, 0, 0)) for s in (-1, 1)]
    for s in (-1, 1): rohr([(s, .10, .30), (s, .02, .9), (s, .05, 2.2), (s, .0, 3.5), (s, -.10, 4.28)], lambda t: lerp(.055, .115, abs(2 * t - 1) ** 2.4), ST, 6); dorn([(s, -.10, 4.30), (s, -.16, 4.48), (s, -.12, 4.64), (s, .02, 4.76)], .062)
    rohr([(-1, -.13, 4.36), (1, -.13, 4.36)], .030, ST, 4)
    if spitzen: # Klöppelkante unter der Traufe
        for k in range(4): x = -.75 + k * .5; faden([(x - .25, -.14, 4.30), (x + .25, -.14, 4.30)], .013, FAD, 3, .17, 6); faden([(x - .25, -.145, 4.30), (x + .25, -.145, 4.30)], .009, FAD, 3, .08, 4); dreh([(0, -.055), (.022, -.02), (0, .02)], 5, 'Silber', M(x, -.14, 4.11))
def leuchtrose(x, z, r, y, saat, mat=NACHT, sp=10, ringe=4): # rundes Fenster mit Radnetz
    dreh([(r, 0), (0, .001)], 20, mat, M(x, y + .05, z, 0, 90)); rad(M(x, y, z), r * 1.02, sp, ringe, .012, ST, saat); ring(r, 0, .050, ST, 20, 5, M(x, y, z, 0, 90)); ring(r + .07, 0, .018, 'Silber', 20, 3, M(x, y - .03, z, 0, 90))
def W_WandA(): # Bahn mit einem Radfenster
    seidenwand(1); leuchtrose(0, 2.78, .50, -.02, 3); [strang([(s * .98, .02, 4.0), (s * .62, -.02, 3.42), (s * .40, -.01, 3.14)], .045, .022, seg=5) for s in (-1, 1)]; [strang([(s * .96, .04, 1.2), (s * .66, -.01, 1.9), (s * .40, -.01, 2.42)], .045, .022, seg=5) for s in (-1, 1)]
def lanzettfenster(x, z, w, h, licht_, y=.0): scheibe(w, h * .55, h, licht_, M(x, y + .03, z), 5); spitzband(w + .02, h * .55, h + .03, z, y, .036, ST, 5, 5, M(x)); rohr([(x, y - .01, z), (x, y - .01, z + h * .96)], .012, ST, 4); [rohr([(x - w, y - .01, z + h * q), (x, y - .01, z + h * (q - .10)), (x + w, y - .01, z + h * q)], .008, ST, 3) for q in (.28, .56)]
def W_WandB(): # Hauswand mit zwei Fenstern, davor trocknet Wäsche
    seidenwand(2, falten=3); [lanzettfenster(x, 2.42, .19, 1.15, l) for x, l in ((-.46, NACHT), (.46, 'Leere'))]; quader(1.7, .20, .06, ST, M(0, -.03, 2.32)); [dorn([(s * .80, .06, 1.98), (s * .82, -.16, 2.02), (s * .80, -.30, 2.14)], .034) for s in (-1, 1)]; waesche(-.80, .80, 2.12, -.30, ((.17, .80, 'Asche'), (.42, .55, TUCH), (.60, .45, 'Asche'), (.83, .78, TUCH)), 3)
    lanzettfenster(0, .62, .22, 1.0, 'Leere', -.01)
def tuerwappen(m, haus=None):
    """Schild aus Bein, darüber sitzt die Spinne und greift mit den Beinen auf das Feld. Freies Feld für das Hauswappen: Mitte im Ursprung, .30 x .30, Ebene y = -.050."""
    H_ = [(0, -.42), (.13, -.31), (.235, -.13), (.255, .04), (.225, .17), (.27, .25), (.16, .235), (.07, .27), (0, .33)]; P = H_ + [(-x, z) for x, z in H_[-2:0:-1]]
    keile([[[(x, y, z) for x, z in P] for y in (0, -.030)] + [[(x * .88, -.046, z * .88) for x, z in P]]], ST, m); rohr([m @ Vector((x, -.028, z)) for x, z in P + P[:1]], .017, BEIN, 4)
    if haus: wappen(haus, lambda u, z, v: m @ Vector((u, -.046 - v, z - .02)), .34, 'Silber', .075, (1,))
    spinne(m @ M(0, -.036, .36), .52, 'Basalt', BEIN, 'Silber', 1.0)

def W_WandNische(): # Haustür mit Seidenvorhang, darüber das Wappen, daneben brennt ein Pilz
    seidenwand(3, lambda x, z: abs(x) < .50 and z < 2.35, falten=4); w = .54; [spitzband(w + q, 1.45, 2.32 + q, .30, y, r, m, 7, 5) for q, y, r, m in ((0, -.02, .085, ST), (.12, .0, .040, ST), (.05, -.10, .016, 'Silber'))]; vorhang(-.50, .50, 2.45, .33, .20, 4, TUCH, .05, 16, 4, 'Silber'); scheibe(.46, 1.4, 2.1, NACHT, M(0, .40, .32), 5)
    quader(1.34, .40, .13, ST, M(0, -.08, .18)); quader(1.5, .52, .18, ST, M(0, -.06, 0)); tuerwappen(M(0, -.12, 3.08, 0, 0, 0, 1.35), 'tarion'); [pilz(M(x, y, z, k * 50), g) for k, (x, y, z, g) in enumerate(((.78, -.20, .10, .30), (.88, -.14, .10, .20), (.70, -.26, .05, .15), (-.80, -.18, .10, .22)))]
def W_WandBruch(): # die Bahn ist gerissen, frische Fäden halten sie zusammen; dahinter ist nichts
    seidenwand(4, lambda x, z: abs(x - .10 * sin(z * 2)) < .46 * sin(pi * clamp((z - .55) / 3.1)) ** .7 if .6 < z < 3.6 else False, falten=4); r = random.Random(4)
    for k in range(8): z = .95 + k * .33 + r.uniform(-.1, .1); e = .50 * sin(pi * (z - .55) / 3.1) ** .7 + .10; c = .10 * sin(z * 2); faden([(c - e, .06, z + r.uniform(-.28, .28)), (c + e, .06, z + r.uniform(-.28, .28))], r.uniform(.010, .020), FAD, 3, r.uniform(.02, .10), 5)
    for s in (-1, 1):
        for k in range(5): z = 1.0 + k * .55; e = .46 * sin(pi * (z - .55) / 3.1) ** .7; c = .10 * sin(z * 2); lanze(r.uniform(.30, .5), .09, ST, M(c + s * e, .08, z, 0, r.uniform(6, 20), 180 + s * r.uniform(-34, -8)), .02, .1, 3)
    [faden([(x, .10, 3.4), (x + .02, .02, l)], .010, FAD, 3) for x, l in ((-.15, 2.2), (.12, 1.7), (.26, 2.6))]; dreh([(0, -.10), (.05, -.05), (.055, .04), (0, .10)], 7, FAD, M(.14, .02, 1.64)); [pilz(M(x, -.22, .02, k * 70), g) for k, (x, g) in enumerate(((-.55, .20), (-.42, .13)))]
def W_WandNiedrig(): # Geländer zur Kamera hin: Beindornen und drei Seile, dazwischen sieht man ins Leere
    leiste(.46, .20, .27, 0, ST); [dorn([(x, .28, .16), (x, .22, .46), (x, .26, .74), (x, .36, .94)], .052) for x in (-.66, 0, .66)]
    for z, h, d in ((.80, .10, .020), (.58, .08, .016), (.38, .05, .013)):
        for a, b in ((-1, -.66), (-.66, 0), (0, .66), (.66, 1)): za, zb = [z - (.05 if abs(q) == 1 else 0) for q in (a, b)]; y = .235 if z < .7 else .27; faden([(a, y, za), (b, y, zb)], d, FAD, 4, h * (.0 if abs(a) == 1 or abs(b) == 1 else 1), 5)

# ---------------------------------------------------------------- Boden: glatte Bahnen, die Nähte sind Teil eines großen Netzes
def seidenboden(P, saat): boden_(P, saat, 'Leere', .010); um({'Tempelboden': ST})
def bogen_(cx, cy, r, a0, a1, n=5): return [(cx + r * cos(radians(a0 + (a1 - a0) * i / n)), cy + r * sin(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def W_BodenA(): seidenboden([[(-1, -1), (1, -1), (1, -.02), (0, .10), (-1, -.02)], [(-1, -.02), (0, .10), (1, -.02), (1, 1), (-1, 1)]], 1)
def W_BodenB(): a = bogen_(-1, -1, 1.55, 90, 0, 6); a = [(-1, .55)] + a[1:-1] + [(.55, -1)]; seidenboden([[(-1, -1)] + a, a[::-1] + [(-1, 1), (1, 1), (1, -1)]], 2)
def W_BodenC(): seidenboden([[(-1, -1), (.10, -1), (0, 0), (-1, .10)], [(.10, -1), (1, -1), (1, -.10), (0, 0)], [(1, -.10), (1, 1), (-.10, 1), (0, 0)], [(-.10, 1), (-1, 1), (-1, .10), (0, 0)]], 3)
def W_BodenD(): # Loch im Boden, mit dicken Fäden zugewoben: Man geht darüber, darunter ist nichts
    n = 12; L = [(.62 * cos(i / n * 2 * pi) * (1 + .06 * sin(i * 2.3)), .62 * sin(i / n * 2 * pi) * (1 + .06 * sin(i * 2.3))) for i in range(n)]; A = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]; Q = []
    aussen = lambda i: ((q := (cos(i / n * 2 * pi), sin(i / n * 2 * pi))), (m := max(abs(q[0]), abs(q[1]))), (q[0] / m, q[1] / m))[2]
    quader(2.02, 2.02, .05, 'Leere', M(0, 0, -.085)); T_ = []
    for i in range(n):
        a, b = aussen(i), aussen(i + 1); e = [(sx, sy) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)) if abs(a[0] - b[0]) > .01 and abs(a[1] - b[1]) > .01 and (abs(a[0] - sx) < .01 or abs(a[1] - sy) < .01) and (abs(b[0] - sx) < .01 or abs(b[1] - sy) < .01)]; p, q = L[i], L[(i + 1) % n]; T_.append([(*p, -.004), (*a, 0)] + [(*k, 0) for k in e] + [(*b, 0), (*q, -.004)])
    karten(T_, ST, None, (0, 0, 1)); rohr([(x, y, -.012) for x, y in L + L[:1]], .034, ST, 5); [rohr([(.64 * cos(a), .64 * sin(a), -.010), (-.64 * cos(a), -.64 * sin(a), -.014)], .017, FAD, 4) for a in [k * pi / 5 + .1 for k in range(5)]]; [rohr([(q * cos(k * pi / 5 + .1), q * sin(k * pi / 5 + .1), -.006) for k in range(11)], .013, FAD, 3) for q in (.20, .38, .54)]
def W_BodenSiegel(): # das Netz, in dessen Mitte die Laterne steht; außen ein Kranz aus Blättern
    keile([[[(r * cos(a), r * sin(a), z) for r, z in ((2.94, -.10), (2.94, .040), (2.90, .060), (2.62, .060), (2.58, .040), (2.58, -.10))] for a in (w, w + pi / 24)] for w in [k * pi / 24 for k in range(48)]], ST); ring(2.76, .058, .016, 'Silber', 48, 4); W = [k * pi / 6 for k in range(12)]
    [rohr([(1.10 * cos(a), 1.10 * sin(a), .012), (2.60 * cos(a), 2.60 * sin(a), .022)], lambda t: .020 + .014 * t, 'Silber', 4) for a in W]
    for q in (1.34, 1.74, 2.18): rohr([(e * cos(a), e * sin(a), .014) for k in range(12) for a, e in ((k * pi / 6, q), (k * pi / 6 + pi / 12, q * .91))] + [(q, 0, .014)], .016, 'Silber', 4)
    [lanze(.34, .055, TUCH, M(2.76 * cos(a + pi / 12), 2.76 * sin(a + pi / 12), .060, grad(a) + 15) @ M(0, .17, 0, 0, 90), .008, 0, 3) for a in W]

# ---------------------------------------------------------------- Säulen und Laternen
def W_Pfeiler(): # gezogener Strang vom Boden bis zur Decke, drumherum gewickelte Seile
    dreh([(.56, 0), (.52, .10), (.36, .34), (.22, .90), (.165, 1.9), (.16, 2.6), (.20, 3.5), (.32, 4.2), (.50, 4.62), (.52, 4.78)], 12, ST, None, .07, 6, .28)
    for k in range(5): a = k * 2 * pi / 5; strang([(.56 * cos(a), .56 * sin(a), .02), (.30 * cos(a + .5), .30 * sin(a + .5), .8), (.20 * cos(a + 1.3), .20 * sin(a + 1.3), 2.3), (.30 * cos(a + 2.1), .30 * sin(a + 2.1), 3.8), (.54 * cos(a + 2.5), .54 * sin(a + 2.5), 4.70)], .050, .022, FAD if k % 2 else ST, 5)
    [ring(.185, 0, .022, 'Silber', 10, 4, M(0, 0, z, 0, 5)) for z in (2.10, 2.18)]; [dorn([(.40 * cos(a), .40 * sin(a), 4.40), (.60 * cos(a), .60 * sin(a), 4.36), (.70 * cos(a), .70 * sin(a), 4.62)], .036) for a in (.6, 2.7, 4.8)]
def W_PfeilerBruch(): # der Strang ist gerissen, die Enden hängen
    dreh([(.56, 0), (.52, .10), (.36, .34), (.24, .84), (.19, 1.22), (.10, 1.36)], 12, ST, None, .07, 6, .28); r = random.Random(3)
    for k in range(9): a = k * 2.4; h = r.uniform(1.2, 1.5); e = r.uniform(.35, .75); rohr(weich([(.15 * cos(a), .15 * sin(a), 1.10), (.20 * cos(a), .20 * sin(a), h), (e * cos(a), e * sin(a), h - .35), (e * 1.15 * cos(a + .2), e * 1.15 * sin(a + .2), r.uniform(.02, .5))]), lambda t: .040 * (1.1 - .9 * t), ST if k % 3 else FAD, 5)
    strang([(-.75, .55, .10), (-.30, .72, .16), (.35, .62, .10), (.80, .30, .06)], .15, .09, ST, 8); [pilz(M(x, y, 0, k * 60), g) for k, (x, y, g) in enumerate(((.58, -.30, .26), (.70, -.18, .17), (.50, -.44, .13)))]
def farnstab(an=True, hoch=2.75):
    """Beinerner Stab, oben eingerollt wie junger Farn, daran die Laterne."""
    dreh([(.27, 0), (.25, .07), (.13, .13), (.075, .30)], 9, ST); P = [(0, 0, .1), (.02, .06, .9), (-.01, .09, 1.7), (0, .03, hoch - .35), (0, -.16, hoch - .02), (0, -.38, hoch), (0, -.52, hoch - .16), (0, -.46, hoch - .28), (0, -.38, hoch - .22)]; rohr(weich(P), lambda t: .050 * (1.2 - .85 * t), BEIN, 6); [dorn([(0, .08 - .02 * k, 1.2 + k * .42), (s * .10, .14, 1.32 + k * .42), (s * .15, .10, 1.50 + k * .42)], .020, BEIN, 4) for k in range(3) for s in (-1, 1)]; [ring(.062, z, .014, 'Silber', 8, 3) for z in (.46, .52)]
    faden([(0, -.46, hoch - .28), (0, -.46, hoch - .36)], .012, 'Silber', 3); glas(M(0, -.46, hoch - .62), .86, an)
def W_Laterne(): farnstab(True)
def W_LaterneAus(): farnstab(False)
def W_Saeule(): farnstab(True, 2.92); [pilz(M(.20 * cos(a), .20 * sin(a), .04, k * 50), g) for k, (a, g) in enumerate(((.4, .22), (1.2, .15), (2.6, .18)))]
def W_Feuerbecken(): # Schale aus Bein, darin leuchten Pilze, Rand 1.12 m
    for k in range(3): m = M(0, 0, 0, k * 120); rohr([m @ Vector(p) for p in weich([(0, -.42, .02), (0, -.24, .30), (0, -.09, .60), (0, -.22, .88), (0, -.43, 1.10), (0, -.46, 1.26)])], lambda t: .042 * (1.2 - .75 * t), BEIN, 5)
    dreh([(.04, .66), (.18, .74), (.33, .92), (.41, 1.10), (.38, 1.12), (.28, .98), (0, .92)], 14, ST, None, .03, 7); ring(.405, 1.105, .016, 'Silber', 14, 4); [pilz(M(.21 * cos(k * 2.4) * (k > 0), .21 * sin(k * 2.4) * (k > 0), .94, k * 70), (.34, .24, .20, .27, .18, .22)[k]) for k in range(6)]; ring(.12, .60, .018, FAD, 8, 4)
def W_Glutschrein(): # die große Laterne eines Stadtteils: vier Dornen halten sie über einem kleinen Brunnen; drei davon löscht man
    dreh([(1.04, 0), (1.04, .10), (.98, .14), (.80, .14), (.80, .24), (.74, .28), (.52, .28), (.48, .20), (0, .20)], 16, ST); dreh([(.49, .22), (0, .221)], 14, 'Leere'); ring(.77, .265, .016, 'Silber', 16, 4)
    for k in range(4): m = M(0, 0, 0, k * 90 + 45); rohr([m @ Vector(p) for p in weich([(0, -.66, .24), (0, -.74, .80), (0, -.56, 1.45), (0, -.50, 1.95), (0, -.30, 2.38), (0, -.04, 2.52)])], lambda t: .062 * (1.2 - .85 * t), BEIN, 6); dorn([m @ Vector(p) for p in ((0, -.52, 1.95), (0, -.74, 2.12), (0, -.76, 2.42))], .034); faden([m @ Vector((0, -.60, 1.30)), m @ Vector((0, -.22, 1.52))], .010, FAD, 3, .05, 4)
    faden([(0, 0, 2.52), (0, 0, 2.10)], .014, 'Silber', 4); glas(M(0, 0, 1.62), 1.55); [pilz(M(.88 * cos(a), .88 * sin(a), .12, k * 40), g) for k, (a, g) in enumerate(((.3, .20), (.55, .13), (3.4, .22), (3.7, .14), (5.0, .16)))]; [rad(m @ M(0, 0, 0), .55, 5, 3, .007, FAD, 4 + i, .2, 1.4) for i, m in enumerate((M(-.42, -.50, .55, 0), M(.46, .42, .5, 90)))]

# ---------------------------------------------------------------- Tore
def W_Bogentor(): # zwei Stränge, oben zusammengewachsen, der Vorhang ist zur Seite gebunden
    for s in (-1, 1):
        dreh([(.52, 0), (.48, .12), (.30, .40), (.22, .9)], 9, ST, M(s * 2.36, 0, 0), .06, 6)
        for k, (x, y, d) in enumerate(((0, 0, .16), (.12, .20, .09), (.14, -.20, .09), (-.10, -.16, .06))): strang([(s * (2.36 + x), y, .3), (s * (2.30 + x), y, 1.5), (s * (2.28 + x), y, 2.8), (s * (1.80 + x), y * .9, 3.95), (s * (.95 + x * .6), y * .7, 4.72), (s * .0, y * .5, 5.12)], d, d * .72, FAD if k == 3 else ST, 6)
        vorhang(1.72, 2.24, 3.75, .95, -.30, 2.5, TUCH, .05, 9, 4, 'Silber', M() if s > 0 else M() @ M(-3.96, 0, 0))
        dorn([(s * 1.86, 0, 3.92), (s * 2.36, -.04, 4.16), (s * 2.42, -.02, 4.85)], .085); faden([(s * 2.2, -.24, 3.2), (s * .9, -.2, 4.55)], .012, FAD, 3, .25, 6)
    rad(M(0, -.10, 5.06), .92, 9, 4, .011, FAD, 3, pi * 1.10, pi * 1.90); spinne(M(0, -.16, 5.10), .95, 'Basalt', 'Basalt', 'Silber'); [dorn([(x, 0, 5.0), (x * 1.5, 0, 5.3), (x * 1.3, 0, 5.62)], .055) for x in (-.30, .30)]; glas(M(-1.18, -.14, 3.52), .62); faden([(-1.18, -.14, 4.45), (-1.18, -.14, 3.73)], .010, FAD, 3)
def W_Siegeltuer(): # schwerer Vorhang aus Seide, auf der Naht eine gestickte Wiege unter einem Bogen
    for s in (-1, 1): # zwei Bahnen im Spitzbogen
        P = umriss(0, 0, 1.80, 2.5, 4.53, 8); bm = bmesh.new(); Z = [0, .5, 1.0, 1.6, 2.1] + [2.5 + 2.0 * i / 7 for i in range(8)]; n = 12; V = [[bm.verts.new((s * lerp(.015, max(.03, weite(P, min(z, 4.52))[1]), i / n), .02 - .055 * cos(lerp(.015, 1.8, i / n) * 11) * (1 - .4 * z / 4.5), z)) for i in range(n + 1)] for z in Z]; [bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for a, b in zip(V, V[1:]) for i in range(n)]; bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.y > 0]; ab(bm, TUCH, None, True)
    keile([[[(x, y, z) for x, z in spitzbogen(1.82, 2.5, 4.55, 8)] for y in (.10, .20)]], ST); spitzband(1.78, 2.46, 4.48, 0, -.02, .060, ST, 10, 5); spitzband(1.66, 2.40, 4.30, 0, -.075, .016, 'Silber', 10, 3); faden([(0, -.05, .05), (0, -.05, 4.4)], .020, 'Silber', 4)
    [faden([(-.16, -.055, z), (.16, -.055, z + .10)], .010, 'Silber', 3) for z in [.3 + .24 * k for k in range(5)] + [3.3 + .2 * k for k in range(4)]]; dreh([(.78, 0), (.74, .03), (0, .03)], 24, ST, M(0, -.04, 2.30, 0, 90)); ring(.74, 0, .026, 'Silber', 24, 4, M(0, -.075, 2.30, 0, 90)); wiegenzeichen(M(0, -.082, 2.16), .95); spinne(M(0, -.07, 3.22), .62, 'Basalt', 'Basalt', 'Silber')
def wiegenzeichen(m, g):
    """Zeichen des Schlafsaals: Wiege an drei Fäden."""
    f = lambda P, r=.018: rohr([m @ Vector((x * g, 0, z * g)) for x, z in P], r * g, 'Silber', 4); f([(-.34, .02), (-.28, -.16), (-.12, -.27), (.12, -.27), (.28, -.16), (.34, .02), (-.34, .02)], .022); [f([(x, .02), (0, .52)], .010) for x in (-.34, 0, .34)]; f([(-.22, -.08), (0, -.14), (.22, -.08)], .012)
def wiege(m, g=1., tuch_=TUCH, saat=0, faden_=1.6, einfach=False):
    """Hängende Wiege, leer: Schale aus Seide in einem Beinrahmen, 1.05 g lang (x), Mitte im Ursprung, Fäden bis faden_ g darüber."""
    m = m @ M(s=g); n = 8 if einfach else 10; bm = bmesh.new(); R = [[bm.verts.new((a * cos(w) * (1.0 + (.10 if a > .5 and cos(w) > .5 else 0)), b * sin(w), z + (.10 * max(0, cos(w)) ** 2 if k == 0 else 0))) for w in [i / n * 2 * pi for i in range(n)]] for k, (a, b, z) in enumerate(((.52, .27, .12), (.50, .26, -.02), (.38, .19, -.16), (.16, .08, -.22)))]; I = [[bm.verts.new(v.co * q + Vector((0, 0, h))) for v in R[k]] for k, q, h in ((0, .92, .01), (2, .92, .06))]
    [bm.faces.new((b[i], b[(i + 1) % n], a[(i + 1) % n], a[i])) for a, b in zip(R, R[1:]) for i in range(n)]; bm.faces.new(R[-1][::-1]); [bm.faces.new((R[0][i], R[0][(i + 1) % n], I[0][(i + 1) % n], I[0][i])) for i in range(n)]; [bm.faces.new((I[0][i], I[0][(i + 1) % n], I[1][(i + 1) % n], I[1][i])) for i in range(n)]; bm.faces.new(I[1]); ab(bm, FAD, m, True)
    rohr([m @ Vector((.53 * cos(w) * (1.0 + (.10 if cos(w) > .5 else 0)), .275 * sin(w), .125 + .10 * max(0, cos(w)) ** 2)) for w in [i / n * 2 * pi for i in range(n + 1)]], .020, BEIN, 3 if einfach else 5); [rohr([m @ Vector(p) for p in ((x, s * .20, .13 + .04 * (x > 0)), (0, 0, .95))], .008, FAD, 3) for x in (-.40, .44) for s in (-1, 1)]; rohr([m @ Vector((0, 0, .95)), m @ Vector((0, 0, faden_ if faden_ > .96 else .97))], .012, FAD, 3)
    if not einfach:
        rohr([m @ Vector((.42 + .10 * sin(w), .24 * cos(w), .20 + .30 * sin(w))) for w in [i / 6 * pi for i in range(7)]], .016, BEIN, 4)
    if tuch_: bm = bmesh.new(); V = [[bm.verts.new((x, y, z + .02 * sin(x * 20 + saat))) for x in (-.44, -.26, -.08)] for y, z in ((-.29, -.14), (-.275, .125), (-.16, .02), (.12, -.01), (.25, .11))]; [bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for a, b in zip(V, V[1:]) for i in range(2)]; ab(bm, tuch_, m, True)
def W_Siegelring(): # Stirnwand des Schlafsaals: hoher Bogen, darin der leere Stuhl der Amme, zu beiden Seiten Reihen leerer Wiegen
    quader(8.3, .9, 6.2, ST, M(0, 1.90, 0)); bm = bmesh.new(); nx, nz = 44, 8; y = lambda x, z: 1.40 - .07 * cos(x * 7.7) * (1 - .4 * sin(z * .5)) - .16 * (z / 6.2) ** 3 - .20 * (1 - z / 6.2) ** 4; V = [[bm.verts.new((x, y(x, z), z)) for x in [-4.15 + 8.3 * i / nx for i in range(nx + 1)]] for z in [6.2 * j / nz for j in range(nz + 1)]]; [bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])) for a, b in zip(V, V[1:]) for i in range(nx)]; ab(bm, ST, None, True)
    leiste(1.5, .24, 1.55, 6.15, ST, 8.5); leiste(1.7, .20, 1.45, 6.38, ST, 8.6); rohr([(-4.25, .62, 6.48), (4.25, .62, 6.48)], .045, 'Silber', 4); [dorn([(x, .8, 6.5), (x * 1.02, .52, 6.85), (x * 1.03, .60, 7.2 + .55 * (1 - abs(x) / 4.2)), (x * 1.02, .9, 7.5 + .7 * (1 - abs(x) / 4.2))], .10) for x in (-4.1, -3.1, -2.1, 2.1, 3.1, 4.1)]
    for i in range(8): x = -4 + i; faden([(x - .0, .60, 6.38), (x + 1.0, .60, 6.38)], .018, FAD, 3, .34, 7); faden([(x, .59, 6.38), (x + 1.0, .59, 6.38)], .012, FAD, 3, .16, 5)
    # mittlerer Bogen mit Radfenster
    scheibe(1.30, 2.6, 4.3, 'Leere', M(0, 1.16, .60), 8); [spitzband(w, 2.6, h, .60, yy, r, m, 9, 6) for w, h, yy, r, m in ((1.36, 4.40, 1.08, .16, ST), (1.60, 4.72, 1.14, .09, ST), (1.22, 4.22, .94, .030, 'Silber'))]; dreh([(.98, 0), (0, .001)], 28, NACHT, M(0, 1.13, 3.55, 0, 90)); rad(M(0, 1.05, 3.55), 1.06, 14, 6, .016, FAD, 5); spinne(M(0, .84, 5.62), 1.25, 'Basalt', 'Basalt', 'Silber'); [strang([(s * 1.45, 1.05, .7), (s * 1.72, .85, 2.4), (s * 1.60, .80, 4.2), (s * .62, .84, 5.5), (0, .86, 6.05)], .13, .07, ST, 6) for s in (-1, 1)]
    [vorhang(a, b, 3.1, .62, 1.0, 2.5, TUCH, .06, 9, 4, 'Silber') for a, b in ((-1.22, -.62), (.62, 1.22))]
    # Stufen und Stuhl
    for k, (w, d) in enumerate(((3.6, 2.5), (2.9, 1.9), (2.2, 1.35))): keile([[[(x, yy, z) for x, yy in ((-w / 2, 1.3), (-w / 2, 1.3 - d * .75), (-w / 2 + .35, 1.3 - d), (w / 2 - .35, 1.3 - d), (w / 2, 1.3 - d * .75), (w / 2, 1.3))] for z in (k * .20, (k + 1) * .20)]], ST)
    m = M(0, .55, .60); keile([[[(x, yy, z) for x, yy in ((-.36, -.30), (.36, -.30), (.40, .30), (-.40, .30))] for z in (.42, .52)]], BEIN, m); [dorn([m @ Vector(p) for p in ((s * .30, yy, .45), (s * .42, yy * 1.1, .20), (s * .36, yy * 1.3, 0))][::-1], .04) for s in (-1, 1) for yy in (-.26, .26)]; [rohr([m @ Vector(p) for p in weich([(x, .28, .45), (x * 1.25, .36, 1.1), (x * 1.0, .32, 1.7), (x * .35, .22, 2.05)])], .030, BEIN, 5) for x in (-.36, -.18, 0, .18, .36)]; kissen(m @ M(0, -.02, .57), .58, .48, .14, TUCH)
    wiege(M(1.15, .10, .98, 28), 1.0, 'Asche', 2, 5.3) # die eine, an der sie zuletzt saß
    r = random.Random(8)
    for s in (-1, 1): # die Reihen
        for j, z in enumerate((1.35, 2.75, 4.15)):
            for i in range(2): wiege(M(s * (2.35 + i * 1.22), .62 + .10 * (j % 2) - .1 * i, z + r.uniform(-.12, .12), r.uniform(-16, 16)), .92, (TUCH, 'Asche', None)[(i + j + (s > 0)) % 3], i + j, (6.3 - z) / .92, True)
    [glas(M(s * 2.95, .10, 5.35), .85) for s in (-1, 1)]; [faden([(s * 2.95, .10, 6.4), (s * 2.95, .10, 5.6)], .012, FAD, 3) for s in (-1, 1)]; [rohr([(s * 2.95, .10, 6.4), (s * 2.95, .8, 6.52)], .03, BEIN, 4) for s in (-1, 1)]

# ---------------------------------------------------------------- Beiwerk
def W_Kokon(): # Vorräte: drei Bündel an die Wand gehängt und gelehnt
    for k, (x, y, g, neig, mt) in enumerate(((-.34, .16, 1.0, -7, FAD), (.10, .24, 1.25, 3, ST), (.48, .10, .72, 14, FAD))):
        n = 10; m = M(x, y, 0, k * 40, -5, neig, g); bm = bmesh.new(); V = [[bm.verts.new((r * cos(a) * (1 + .08 * sin(z * 26 + 2 * a)), r * .9 * sin(a) * (1 + .08 * sin(z * 26 + 2 * a)), z)) for a in [i / n * 2 * pi for i in range(n)]] for r, z in ((.04, 0), (.17, .10), (.24, .36), (.24, .68), (.16, .98), (.06, 1.18), (.025, 1.32))]; [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for a, b in zip(V, V[1:]) for i in range(n)]; [bm.faces.new(v) for v in (V[0], V[-1])]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, mt, m, True); ring(.235, .52, .012, TUCH, 10, 3, m)
        faden([m @ Vector((0, 0, 1.30)), (x * 1.1, .34, 2.1)], .010, FAD, 3)
    pilz(M(-.72, -.06, 0), .22); pilz(M(-.62, -.16, 0, 60), .14)
def W_Netz(): # Netz, daran eine Leine mit Kinderwäsche; 2 m breit, hängt in 2.9 m Höhe
    netztuch(lambda u, v: Vector((-1 + 2 * u, .02 - .16 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2), lerp(-.55, 1.10, v))), 6, 5); [faden([(0, -.08, .3), p], .007, FAD, 3, .04, 4) for p in ((-1, 0, 1.05), (1, 0, 1.1), (-.98, 0, -.35), (.96, 0, -.40))]; waesche(-.98, .98, .10, -.14, ((.20, .42, TUCH), (.38, .36, 'Asche'), (.62, .50, 'Asche'), (.82, .38, TUCH)), 5)
def W_Gras(): # kleine Pilze und ein Wollfaden
    [pilz(M(x, y, 0, k * 70, 0, neig), g) for k, (x, y, g, neig) in enumerate(((.05, .06, .17, 6), (-.08, .12, .12, -10), (.14, -.04, .09, 12), (-.02, -.05, .07, 0)))]; rohr([(-.26 + .05 * i, -.14 + .05 * sin(i * 1.3), .006) for i in range(9)], .006, FAD, 3)
def W_Schutt(): # umgeworfener Spinnrocken, Garnrollen, ein Korb
    m = M(-.15, .20, .34, 24, 0, 78); rohr([m @ Vector((0, 0, z)) for z in (-.30, .4, 1.0)], .028, BEIN, 5); dreh([(.02, .42), (.15, .50), (.17, .66), (.10, .84), (.02, .92)], 9, FAD, m); ring(.36, 0, .026, BEIN, 14, 4, M(.40, .30, .36, 20, 78)); [rohr([M(.40, .30, .36, 20, 78) @ Vector((.36 * cos(a), .36 * sin(a), 0)), M(.40, .30, .36, 20, 78) @ Vector((-.36 * cos(a), -.36 * sin(a), 0))], .013, BEIN, 3) for a in (.2, 1.25, 2.3)]
    for k, (x, y, g, mt) in enumerate(((-.62, -.30, .15, TUCH), (-.34, -.44, .12, FAD), (.10, -.36, .16, FAD), (.60, -.22, .13, TUCH), (.38, -.50, .10, 'Asche'))): dreh([(0, -.95), (.62, -.70), (1, -.10), (.86, .52), (.40, .90), (0, .98)], 8, mt, M(x, y, g * .93, k * 40, 20 * k, 0, g)); ring(1.0, 0, .05, mt, 8, 3, M(x, y, g * .93, k * 40, 50, 0, g))
    dreh([(.16, 0), (.24, .20), (.27, .34), (.25, .34), (.21, .18), (0, .05)], 10, 'Seil', M(-.70, .30, .22, 0, 64)); rohr([(-.34, -.44, .02), (-.1, -.6, .012), (.2, -.62, .012), (.38, -.5, .02)], .008, FAD, 3)
def W_Grab(): # Ruhestätte: glatter Seidensarg auf Bein, darauf gefaltet ein Hemd, am Kopf das Wappenbrett
    [dorn([(s * .30, y, .34), (s * .46, y, .22), (s * .42, y, 0)][::-1], .06) for s in (-1, 1) for y in (-.62, .52)]; bm = bmesh.new(); n = 14; V = [[bm.verts.new((q * .44 * cos(a) * (1 - .10 * sin(a)), -.06 + q * .86 * sin(a), z)) for a in [i / n * 2 * pi for i in range(n)]] for q, z in ((.55, .24), (.92, .34), (1.0, .50), (.94, .66), (.62, .76), (.2, .80))]; [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for a, b in zip(V, V[1:]) for i in range(n)]; [bm.faces.new(v) for v in (V[0], V[-1])]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, FAD, None, True)
    rohr([(.45 * cos(a) * (1 - .10 * sin(a)), -.06 + .87 * sin(a), .52) for a in [i / 14 * 2 * pi for i in range(15)]], .016, 'Silber', 4); [rohr([(x * .44 * cos(a), -.06 + .86 * sin(a), z) for x, z in ((-.96, .62), (-.6, .77), (0, .815), (.6, .77), (.96, .62))], .010, TUCH, 3) for a in (-.7, -.2, .3)]
    kissen(M(0, -.30, .83, 8), .34, .26, .07, TUCH); rohr(weich([(0, .74, 0), (0, .80, .8), (0, .76, 1.25)]), .045, BEIN, 5); tuerwappen(M(0, .72, 1.45, 0, 0, 0, 1.15), 'ondion'); [pilz(M(x, y, 0, k * 50), g) for k, (x, y, g) in enumerate(((-.50, .62, .24), (-.40, .74, .16), (.52, .58, .18), (.40, -.92, .13)))]
def W_Banner(): # schmale Fahne der Stadt an gebogenem Bein
    dreh([(.20, 0), (.17, .08), (.05, .16)], 8, ST); rohr(weich([(0, .02, .05), (0, .08, 1.2), (0, .06, 2.3), (0, -.10, 2.78), (0, -.34, 2.84), (0, -.44, 2.70)]), lambda t: .042 * (1.15 - .75 * t), BEIN, 5); rohr([(-.36, -.10, 2.50), (0, -.13, 2.54), (.36, -.10, 2.50)], .018, 'Silber', 5); faden([(-.34, -.10, 2.50), (0, -.22, 2.82)], .007, FAD, 3); faden([(.34, -.10, 2.50), (0, -.22, 2.82)], .007, FAD, 3)
    fahnentuch(.66, 1.62, TUCH, M(0, -.10, 2.50), None, 'Silber', 3, .34, .035); rad(M(0, -.205, 1.86), .26, 8, 3, .008, 'Silber', 2); spinne(M(0, -.19, 1.86), .36, 'Silber', 'Silber')
def seidenhaus(g=1., tuer=True, wappen_=True):
    """Hängendes Haus: Tropfen aus versteinerter Seide, Tür zur Schauseite, Fenster, oben läuft es in Stränge aus. Fuß bei z = 0, 2.9 m breit."""
    n = 16; prof = ((.70, 0), (1.12, .18), (1.36, .80), (1.45, 1.55), (1.34, 2.35), (1.02, 3.10), (.62, 3.75), (.32, 4.35), (.17, 5.0), (.12, 5.8)); bm = bmesh.new(); y0 = 1.45; f = lambda r, a, z: (r * cos(a) * (1 + .035 * cos(8 * a + z)), y0 + r * sin(a) * (1 + .035 * cos(8 * a + z)), z); V = [[bm.verts.new(f(r, i / n * 2 * pi, z)) for i in range(n)] for r, z in prof]; [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for a, b in zip(V, V[1:]) for i in range(n)]; bm.faces.new(V[0]); bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, ST, None, True)
    for k in range(8): a = k * pi / 4 + pi / 8; strang([Vector(f(r * 1.015, a + .05 * z, z)) for r, z in prof[::2]] + [Vector(f(.14, a + .3, 5.8))], .055, .040, FAD if k % 2 else ST, 5)
    if tuer: spitzband(.42, 1.15, 1.80, .16, -.02, .075, ST, 6, 5); spitzband(.36, 1.10, 1.70, .16, -.075, .016, 'Silber', 6, 3); scheibe(.40, 1.15, 1.76, 'Leere', M(0, .00, .16), 5); vorhang(-.38, .12, 1.72, .20, -.02, 2.5, TUCH, .04, 9, 4); quader(1.1, .60, .14, ST, M(0, -.02, 0)); quader(.10, .02, 1.2, NACHT, M(.22, -.01, .30))
    for a, z, l in ((-2.35, 1.75, NACHT), (-.80, 1.75, NACHT), (-1.95, 2.72, PILZ), (-1.12, 2.72, 'Leere'), (-.05, 1.6, NACHT), (3.25, 1.6, 'Leere')):
        R_ = [next(lerp(r0, r1, (h - z0) / (z1 - z0)) for (r0, z0), (r1, z1) in zip(prof, prof[1:]) if z0 <= h <= z1) for h in (z, z + .74)]; r = R_[0] + .06; m = M(r * cos(a), y0 + r * sin(a), z, grad(a) + 90, -grad(atan2(R_[0] - R_[1], .74))); scheibe(.17, .42, .74, l, m @ M(0, -.045, 0), 4); rohr([m @ Vector((x, -.05, q)) for x, q in spitzbogen(.19, .42, .78, 4)], .030, ST, 4)
    if wappen_: tuerwappen(M(0, -.10, 2.34, 0, -6, 0, .95), 'tarion')
def W_Seidenhaus(): # wie W_Haus, aber zum Danebenstehen: mit Wappenbrett, Laterne und Leine
    seidenhaus(); glas(M(.86, -.12, 1.85), .60); rohr(weich([(1.02, .30, 2.2), (.96, .0, 2.42), (.86, -.12, 2.34), (.86, -.12, 2.05)]), .018, BEIN, 4); waesche(-1.75, -.55, 1.95, .02, ((.30, .6, 'Asche'), (.65, .5, TUCH)), 2); [pilz(M(x, y, .13, k * 60), g) for k, (x, y, g) in enumerate(((-.46, -.16, .24), (-.40, -.24, .15), (.46, -.18, .18)))]
def W_Haus(): # Haus der Stadt, hinter der Wand: es hängt höher, darunter baumeln die Fäden
    seidenhaus(tuer=False, wappen_=False)
    for o in H.teile: o.data.transform(M(0, 0, 3.9))
    r = random.Random(3); [faden([(.6 * cos(k * 1.3), 1.45 + .6 * sin(k * 1.3), 3.95), (.75 * cos(k * 1.3), 1.45 + .75 * sin(k * 1.3), 3.95 - r.uniform(.6, 1.8))], .020, FAD, 3) for k in range(5)]; strang([(0, 1.45, -1), (.1, 1.5, 1.6), (0, 1.45, 4.0)], .45, .18, ST, 8); [faden([(s * .3, 1.45, 8.4), (s * 1.9, 1.3 + .6 * s, 7.2)], .030, FAD, 4, .25, 6) for s in (-1, 1)]
def W_HausB(): # drei kleine Häuser übereinander wie Knospen an einem Strang
    strang([(0, 1.5, -1), (.15, 1.5, 3), (-.10, 1.5, 6), (0, 1.5, 9.4)], .42, .20, ST, 9)
    for k, (x, y, z, g) in enumerate(((-.62, 1.0, 3.5, 1.0), (.70, 1.15, 5.0, .85), (-.45, 1.2, 6.7, .72))):
        m = M(x, y, z, 0, 0, 0, g); dreh([(.10, -.55), (.45, -.40), (.86, .15), (.92, .70), (.70, 1.25), (.34, 1.62), (.10, 2.0), (.04, 2.3)], 12, ST, m, .04, 6); [rohr([m @ Vector((q * 1.02 * cos(a), q * 1.02 * sin(a), h)) for q, h in ((.45, -.40), (.86, .15), (.92, .70), (.70, 1.25), (.34, 1.62), (.08, 2.1))], .030, FAD, 4) for a in [i * pi / 3 + .3 for i in range(6)]]
        for a, l in ((-1.95, NACHT if k != 1 else PILZ), (-1.15, 'Leere' if k == 2 else NACHT)): q = m @ M(.92 * cos(a), .92 * sin(a), .30, grad(a) + 90) @ M(0, -.05, 0); scheibe(.16, .42, .72, l, q, 4); rohr([q @ Vector((u, -.01, h)) for u, h in spitzbogen(.18, .42, .76, 4)], .028, ST, 4)
        faden([m @ Vector((0, 0, -.5)), m @ Vector((.05, 0, -1.3))], .016, FAD, 3)
    waesche(-1.5, 1.5, 5.0, .30, ((.25, .8, 'Asche'), (.5, .7, TUCH), (.75, .75, 'Asche')), 7)

# ---------------------------------------------------------------- Zusatzteile
def W_Bruecke(): # Brückenstück 4 m breit, 2 m lang (Unity-Z), Oberkante 0, reiht sich nahtlos; Geländer .95 m
    Y = [-1, -.5, 0, .5, 1]; X = [-2, -1.6, -.8, 0, .8, 1.6, 2]; oben = lambda x: .012 * (1 - (x / 2) ** 2) - .012; Q = [((a, y0, oben(a)), (b, y0, oben(b)), (b, y1, oben(b)), (a, y1, oben(a))) for a, b in zip(X, X[1:]) for y0, y1 in ((-.99, -.01), (.01, .99))]; karten(Q, ST, None, (0, 0, 1)); karten([((-2, y - .011, -.014), (2, y - .011, -.014), (2, y + .011, -.014), (-2, y + .011, -.014)) for y in (-.989, 0, .989)], 'Leere', None, (0, 0, 1))
    U = [(-2.02, .02), (-2.08, -.10), (-1.8, -.34), (-1.0, -.52), (0, -.58), (1.0, -.52), (1.8, -.34), (2.08, -.10), (2.02, .02)]; bm = bmesh.new(); V = [[bm.verts.new((x, y, z)) for x, z in U] for y in (-1, 1)]; [bm.faces.new((V[0][i], V[0][i + 1], V[1][i + 1], V[1][i])) for i in range(8)]; bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.dot(f.calc_center_median() - Vector((0, 0, -.1))) < 0]; ab(bm, ST, None, True); [karten([[(x, y, z - .02) for x, z in U]], ST, None, (0, y, 0)) for y in (-1, 1)]
    for s in (-1, 1):
        rohr([(s * 2.02, -1, .03), (s * 2.02, 1, .03)], .055, ST, 6); dorn([(s * 2.02, 0, 0), (s * 2.12, 0, .40), (s * 2.10, 0, .72), (s * 1.98, 0, .98)], .060); [(faden([(s * x, -1, z), (s * x, 0, z)], d, FAD, 4, .07, 5), faden([(s * x, 0, z), (s * x, 1, z)], d, FAD, 4, .07, 5)) for x, z, d in ((2.09, .86, .022), (2.12, .58, .017), (2.10, .32, .013))]; r = random.Random(int(5 + s)); [faden([(s * x, y, -.3), (s * x, y, -.3 - r.uniform(.5, 1.6))], .013, FAD, 3) for x, y in ((1.9, -.6), (1.3, .3), (1.8, .7), (.6, -.2))]
        [rad(M(s * 2.10, y, .60, 90), .42, 7, 3, .007, FAD, int(3 + y * 2)) for y in (.5,)]
def W_Glocke(): # Galgen aus Bein, Glocke aus Rippen und Seide, Klöppel ein Wirbel; Glockenmund 1.15 m, 2.6 m hoch
    for s in (-1, 1): dreh([(.24, 0), (.20, .08), (.08, .18)], 8, ST, M(s * .78, 0, 0)); rohr(weich([(s * .78, 0, .05), (s * .90, .02, .9), (s * .82, 0, 1.7), (s * .48, 0, 2.35), (0, 0, 2.55)]), lambda t: .070 * (1.1 - .35 * t), BEIN, 6); dorn([(s * .84, 0, 1.6), (s * 1.08, 0, 1.85), (s * 1.04, 0, 2.25)], .040); [dorn([(s * .78, 0, .5), (s * .80, y, .3), (s * .82, y * 1.7, 0)], .035) for y in (-.25, .25)]
    dreh([(.42, 1.12), (.39, 1.24), (.33, 1.50), (.29, 1.80), (.20, 2.02), (.06, 2.12), (0, 2.13)], 14, FAD, None, .045, 7); dreh([(.41, 1.125), (.37, 1.26), (.30, 1.52), (.24, 1.80), (0, 2.0)][::-1], 14, 'Leere'); [rohr([(q * cos(a), q * sin(a), z) for q, z in ((.45, 1.10), (.405, 1.26), (.345, 1.52), (.30, 1.80), (.21, 2.03), (.05, 2.15))], .024, BEIN, 5) for a in [k * 2 * pi / 7 for k in range(7)]]; [ring(q, z, .018, 'Silber', 14, 4) for q, z in ((.435, 1.13), (.31, 1.80))]
    rohr([(0, 0, 2.0), (.02, 0, 1.15)], .014, FAD, 4); dreh([(0, -.12), (.07, -.05), (.06, .04), (.025, .10)], 7, BEIN, M(.02, 0, 1.05)); [faden([(0, 0, 2.15), (0, 0, 2.5)], .030, FAD, 5), faden([(.02, 0, .95), (.05, -.04, .35)], .012, TUCH, 4)]; dreh([(0, -.10), (.030, -.04), (0, .04)], 5, TUCH, M(.05, -.04, .32)); [faden([(s * .30, 0, 1.85), (s * .72, 0, 2.05)], .010, FAD, 3, .05, 4) for s in (-1, 1)]
def W_Wiege(): wiege(M(0, 0, .72), 1.0, TUCH, 1, 3.6); lanze(.10, .02, 'Silber', M(.38, 0, 1.18, 0, 180), .004, 0, 3); faden([(.46, 0, 1.22), (.38, 0, 1.18)], .005, FAD, 3) # hängt an einem Faden bis 4.3 m, Boden der Schale bei .50; Ursprung am Boden darunter
def W_Spieluhr(): # handhoch vergrößert, damit man sie sieht: Dose aus Bein, darauf tanzt eine kleine Gestalt unter einem Netz; .34 breit, .46 hoch
    dreh([(.150, 0), (.170, .015), (.160, .040), (.150, .13), (.168, .155), (.160, .175), (0, .176)], 14, BEIN); [ring(q, z, .006, 'Silber', 14, 3) for q, z in ((.163, .028), (.166, .160))]; [lanze(.085, .018, TUCH, M(0, 0, .045, k * 45) @ M(0, -.156, 0), .004, 0, 3) for k in range(8)]; dreh([(.115, .176), (.110, .186), (0, .187)], 12, 'Silber')
    dreh([(.050, .187), (.034, .225), (.013, .262), (.020, .290), (.007, .305), (.014, .318), (.012, .336), (0, .345)], 8, FAD); [rohr([(0, 0, .288), (s * .030, -.01, .310), (s * .018, -.006, .352)], .0045, FAD, 3) for s in (-1, 1)]; [rohr([(.105 * cos(a), .105 * sin(a), .185), (.118 * cos(a), .118 * sin(a), .30), (.075 * cos(a), .075 * sin(a), .40), (0, 0, .445)], .005, 'Silber', 3) for a in [k * pi / 3 for k in range(6)]]; [ring(q, z, .003, FAD, 12, 3) for q, z in ((.117, .30), (.078, .395))]; dreh([(0, .435), (.014, .450), (0, .468)], 6, TUCH)
    rohr([(.155, 0, .09), (.215, 0, .09), (.215, 0, .13)], .007, 'Silber', 4); dreh([(0, -.014), (.014, 0), (0, .014)], 6, BEIN, M(.215, 0, .14))
def W_Tuerwappen(): tuerwappen(M()) # Rückseite an der Wand bei y = 0, Mitte der Wappenfläche im Ursprung

# ---------------------------------------------------------------- Musterräume
WAENDE = ('WandA', 'WandB', 'WandA', 'WandNische', 'WandBruch', 'WandB', 'WandA', 'WandNische', 'WandB')
def himmel(): licht(0, 0, 0, (.62, .50, 1), 1.5, 'SUN', (42, 0, 30)); licht(0, 0, 0, (.45, .40, .85), .7, 'SUN', (60, 0, -45)); licht(0, 0, 0, (.5, .4, .8), .3, 'SUN', (55, 0, 200))
def pl(x, y, z, stark=700): licht(x, y, z, (.56, 1, .50), stark)
def nl(x, y, z, stark=600): licht(x, y, z, (.62, .34, 1), stark)
def szene(L, pfad):
    S_ = raum(L, WAENDE, saat=4); r = random.Random(3); S_('BodenSiegel', 9, 8, 0, 1, -.04); S_('Glutschrein', 9, 8); S_('Pfeiler', 4, 14, 100); S_('PfeilerBruch', 14.2, 4); S_('Saeule', 4, 4, 20); S_('Laterne', 14, 14, -30); S_('LaterneAus', 6.4, 12.6, -30); S_('Grab', 16.4, 8.4, -90); S_('Kokon', 16.9, 11.8, -90); S_('Schutt', 5.0, 16.3, 20); S_('Feuerbecken', 1.4, 15.0); S_('Banner', 7.3, 16.6, -20); S_('Banner', 12.7, 16.6, -30)
    S_('Glocke', 13.6, 10.6, -50); S_('Wiege', 3.0, 10.0, 20); S_('Spieluhr', 4.3, 9.2, 0, 1.4); S_('Netz', 17.4, 5, -90, 1, 2.9); S_('Netz', 3, 17.4, 0, 1, 2.9); [S_('Gras', r.uniform(1, 17), r.uniform(1, 17), k * 60) for k in range(9)]
    pl(9, 6.9, 1.7, 900); pl(4.2, 3.4, 2.2); pl(13.6, 13.4, 2.0, 900); pl(1.4, 14.6, 1.8); nl(9, 20, 3, 700); nl(16, 6, 3, 500); nl(3, 16.6, 3, 500); warnkreis(9.4, 12.7, 1.7); figur(8.2, 4.6); figur(10.6, 12.9, 0, 'Basalt'); himmel(); spielkamera((9.6, 10.6, 0), 21, pfad, himmel=(.030, .020, .052))
def szene_kampf(L, pfad):
    S_ = G.setzer(L); r = random.Random(7); q = lambda i: i * 2 - 13; [S_(r.choice(('BodenA', 'BodenA', 'BodenB', 'BodenC')), q(i), q(j), r.randrange(4) * 90) for i in range(14) for j in range(14)]; [(S_(WAENDE[i % 9], q(i), 14), S_(WAENDE[(i * 2 + 3) % 9], 14, q(i), -90)) for i in range(14)]; S_('Siegelring', 0, 11.2); S_('Pfeiler', 14, 14)
    for k in range(10): a = k * 36 + 10; d = 8.6 if k % 2 else 10.8; x, y = d * cos(radians(a)), d * sin(radians(a)); S_('Wiege', x, y, a + 60, 1, .3 * (k % 3)) if y < 7 or abs(x) > 6 else 0
    S_('Seidenhaus', 11.2, 4.5, -90); S_('Spieluhr', 1.4, 5.2, 20, 1.5); S_('Laterne', -9, 6, 20); S_('Laterne', 9.5, -5, -40); [S_('Bruecke', 0, -15 - 2 * k) for k in range(3)]; pl(-9, 5.6, 2, 1800); pl(9.2, -5.4, 2, 1800); nl(0, 7.5, 5, 3200); nl(0, -3, 7, 3000); pl(-3, 10, 4.5, 700); pl(3, 10, 4.5, 700); warnkreis(-1.6, -3.6, 2.4); figur(1.6, 1.0); himmel(); spielkamera((1.2, 3.4, 0), 30, pfad, himmel=(.030, .020, .052))
def szene_bruecke(L, pfad):
    S_ = G.setzer(L); [S_('Bruecke', 0, 2 * k - 4) for k in range(9)]; S_('Bogentor', 0, 13); S_('Seidenhaus', -5.2, 9, 0); S_('Seidenhaus', 5.4, 10, 0); S_('Haus', 9, 6, -90); S_('HausB', -8.5, 4, 0); S_('Laterne', -1.6, 4, 90); S_('LaterneAus', 1.6, 0, -90); S_('Glocke', .9, 7.4, 0); S_('Pfeiler', -4.4, 1, 0, 1, -2.4); pl(-1.0, 4, 2.2, 1500); nl(1, -1, 4, 900); nl(0, 9.5, 4, 1300); pl(-2.4, 7, 2.2, 700); nl(-5, 7.5, 2, 700); nl(5.4, 8, 2, 700); nl(0, 13, 6, 900); figur(.3, 2.4); himmel(); spielkamera((.6, 5.0, 0), 17, pfad, himmel=(.030, .020, .052))
if __name__ == '__main__': lauf('W_', globals(), {'ungwemar': szene, 'ungwemar_kampf': szene_kampf, 'ungwemar_bruecke': szene_bruecke})
