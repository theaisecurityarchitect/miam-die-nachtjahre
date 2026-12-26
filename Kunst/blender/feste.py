"""Bausätze der Belagerung (Jahr 72): H_ das brennende Torviertel von Hísilondë, L_ das Lager der neun Stämme.
Gleiche Maße und Namen wie hallen.py: Hallen.cs tauscht die Teile nach Gebiet aus.
blender -b --factory-startup -P feste.py [-- Bild]   (Bild: Vorschau nach /tmp/feste.png)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hallen as H, ufer as U
from hallen import *
from ufer import brocken, halme
H.MATS.update({'Marmor': (.62, .61, .58), 'Quader': (.46, .46, .46), 'Ruine': (.20, .19, .19), 'Pflaster': (.22, .22, .23), 'Lagerboden': (.16, .12, .09), 'Kohle': (.02, .018, .016), 'Eisen': (.16, .13, .12), 'Fahne': (.05, .09, .28), 'Banner': (.46, .05, .03), 'Asche': (.40, .39, .37), 'Leder': (.24, .16, .10), 'Fenster': (1, .55, .2), 'Kristall': (.3, .6, 1), 'Schiffsholz': (.5, .45, .36), 'Eiche': (.2, .14, .09), 'Dach': (.10, .14, .20)})
TAUSCH = {'Mauer': 'Quader', 'Werkstein': 'Marmor', 'Fels': 'Ruine', 'Bronze': 'Silber', 'Holz': 'Eiche'}

# ---------------------------------------------------------------- H_: heller Elbenstein, Ruß, Feuer
def zinnen(z, weg=()):
    """Zinnen als Blattspitzen, leicht nach außen geneigt."""
    for i, x in enumerate((-.75, -.25, .25, .75)):
        if i in weg: continue
        blatt(.62 + .10 * (i % 2), .20, 'Marmor', M(x, .30, z), .10, .10)
def wehrmauer(saat, kaputt=0., weg=()): sockel(); mauer(3.5, saat, kaputt); gesims(3.5); zinnen(3.86, weg)
def balken(P, r=.09, glut=0.):
    rohr(P, lambda t: r * (1 + .12 * sin(t * 19)), 'Kohle', 6)
    if glut: a, b = Vector(P[0]), Vector(P[-1]); [fels(r * rnd.uniform(.30, .62), 'Glut', M(*(a.lerp(b, rnd.uniform(.05, .95)) + Vector((rnd.uniform(-.7, .7) * r, -r * .72, rnd.uniform(-.3, .6) * r))), rnd.uniform(0, 360), 0, 0, (1, .5, rnd.uniform(1.2, 2.6))), 2, .5, k) for k in range(int(glut * 2))]
def H_WandA(): wehrmauer(31)
def H_WandB(): # Strebepfeiler, der nach oben in einem Blatt ausläuft
    wehrmauer(32); stein(.46, .40, 1.5, 'Marmor', M(0, -.05, .28), .05, .004, .86); stein(.38, .32, 1.4, 'Marmor', M(0, .02, 1.78), .05, .004, .74); blatt(.95, .20, 'Marmor', M(0, .0, 2.9), .09, .10)
def H_WandNische(): # Fenster einer Schmiede: Spitzbogen, dahinter Licht
    rnd.seed(33); sockel(); mauer(3.5, 33, tief=.32); gesims(3.5); zinnen(3.86)
    rohr([(x, -.01, z + 1.05) for x, z in spitzbogen(.46, .75, 1.75)], .07, 'Marmor', 8); rohr([(x, -.05, z + 1.05) for x, z in spitzbogen(.36, .72, 1.55)], .028, 'Silber', 6)
    bm = bmesh.new(); V = [bm.verts.new((x, .105, z + 1.05)) for x, z in spitzbogen(.38, .74, 1.6)]; bm.faces.new(V); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, 'Fenster')
    rohr([(0, .07, 1.05), (0, .07, 2.55)], .022, 'Silber', 6); [rohr([(-.36, .07, z), (0, .07, z + .16), (.36, .07, z)], .016, 'Silber', 6) for z in (1.45, 1.9)]; stein(1.05, .34, .10, 'Marmor', M(0, .0, .97), .03, 0)
def H_WandBruch(): # Einschlag: Loch in der Mauer, verkohlte Balken
    sockel(); mauer(3.5, 34, 1.05); rnd.seed(34); zinnen(3.6, (1, 2, 3))
    balken([(-.9, .1, .3), (.0, -.05, 1.5), (.75, .25, 2.7)], .10, 7); balken([(.8, -.15, .2), (.3, .1, 1.5), (-.25, .35, 2.5)], .085, 5); balken([(-.7, .3, 2.2), (.9, .25, 2.55)], .08)
    for k in range(10): fels(rnd.uniform(.10, .30), 'Quader' if k % 3 else 'Ruine', M(rnd.uniform(-.9, .9), rnd.uniform(-.55, -.05), rnd.uniform(.05, .28), rnd.uniform(0, 360)), 2, .4, k)
    for k in range(3): fels(rnd.uniform(.5, .75), 'Ruine', M(-.5 + k * .5, 1.25, 1.6 + k % 2 * .7), 3, .4, k + 40)
def H_WandNiedrig(): # Brüstung zur Kamera hin
    sockel(); rnd.seed(35); x = -1
    for b in (.7, .75, .55): stein(b - .012, .44, rnd.uniform(.20, .32), 'Quader', M(x + b / 2, .27, .45), .03, .01); x += b
def platte(saat, mat, hub=.05):
    rnd.seed(saat); bm = bmesh.new(); n = 10; V = []
    for j in range(n + 1):
        for i in range(n + 1): x, y = -1.01 + 2.02 * i / n, -1.01 + 2.02 * j / n; rand_ = max(0, 1 - max(abs(x), abs(y)) ** 6); q = Vector((x + saat * 4.7, y, saat)); V.append(bm.verts.new((x, y, hub * noise.noise(q * 1.5) * rand_)))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; bm.faces.new((V[a], V[a + 1], V[a + n + 2], V[a + n + 1]))
    ab(bm, mat, None, True)
def brocke(n, a=.03, b=.10, m=('Quader', 'Ruine')): [fels(rnd.uniform(a, b), m[k % len(m)], M(rnd.uniform(-.9, .9), rnd.uniform(-.9, .9), .01, rnd.uniform(0, 360)), 2, .4, k) for k in range(n)]
def H_BodenA(): platte(1, 'Pflaster')
def H_BodenB(): platte(2, 'Pflaster'); brocke(5)
def H_BodenC(): platte(3, 'Pflaster')
def H_BodenD(): platte(4, 'Pflaster'); brocke(12, .05, .16); balken([(-.7, -.4, .07), (.6, .3, .09)], .07, 4)
def H_Pfeiler(): Pfeiler()
def H_PfeilerBruch(): # halber Pfeiler, daneben ein verkohlter Ständer
    PfeilerBruch(); balken([(.55, -.35, 0), (.5, -.3, 1.1), (.62, -.2, 1.9)], .11, 6); balken([(-.6, .5, .05), (.1, .2, .55), (.75, -.1, .95)], .08, 3)
def H_Saeule(): # Lampenpfahl der Lampenschmiede, blauer Kristall in Silberblättern
    dreh([(.30, 0), (.30, .10), (.22, .18), (.13, .30), (.085, .9), (.075, 2.1), (.12, 2.32), (.05, 2.45)], 18, 'Marmor', None, .05, 7, .8)
    for k in range(5): blatt(.55, .10, 'Silber', M(0, 0, 2.36, k * 72) @ M(0, .07, 0, 0, -14), .010, .22)
    dreh([(.0, 2.42), (.09, 2.55), (.105, 2.68), (.05, 2.90), (0, 2.98)], 7, 'Kristall')
def H_Feuerbecken(): # brennender Trümmerhaufen
    rnd.seed(36)
    for k in range(8): a = k * .785 + rnd.uniform(-.2, .2); balken([(.58 * cos(a), .58 * sin(a), .04), (.20 * cos(a + .2), .20 * sin(a + .2), .32), (-.12 * cos(a), -.12 * sin(a), .62 + .10 * (k % 3))], rnd.uniform(.05, .08), 2)
    for k in range(11): fels(rnd.uniform(.06, .12), 'Glut', M(rnd.uniform(-.26, .26), rnd.uniform(-.26, .26), .08), 2, .4, k)
    for k in range(9): a = k * .7; fels(rnd.uniform(.09, .16), 'Ruine', M(.60 * cos(a), .60 * sin(a), .03, k * 40), 2, .4, k + 9)
def H_Bogentor(): Bogentor()
def fass(x, y, z=0, rz=0, rx=0, g=1.): 
    m = M(x, y, z, rz, rx, 0, g); dreh([(.24, 0), (.29, .18), (.31, .40), (.29, .62), (.24, .80), (.22, .80), (.22, .76), (0, .76)], 16, 'Eiche', m)
    for h, r in ((.10, .275), (.30, .312), (.52, .312), (.70, .275)): rohr([m @ Vector((r * cos(a), r * sin(a), h)) for a in [i / 18 * 2 * pi for i in range(19)]], .016, 'Eisen', 5)
def H_Kokon(): # Fässer und Kisten der Verteidiger
    fass(-.22, .05); fass(.36, .16, 0, 40, 0, .9); stein(.52, .46, .42, 'Schiffsholz', M(.10, -.38, 0, 18), .02, .006); fass(.0, .1, .80, 0, 0, .72)
def pfeil(x, y, w, n): 
    a = radians(w); d = Vector((sin(a) * .35, cos(a) * .35, 1)).normalized(); p = Vector((x, y, -.03)); q = p + d * .62; rohr([p, q], .010, 'Schiffsholz', 4)
    for k in range(3): blatt(.15, .030, 'Asche' if n else 'Banner', M(*(q - d * .16), k * 120 + w), .003, 0)
def H_Gras(): # Trümmer, Pfeile, Scherben
    rnd.seed(37); brocke(6, .03, .09); [pfeil(rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(0, 360), k % 2) for k in range(3)]
def tuch(b, L, mat, mx, riss=.25, falten=3, saat=0):
    """Hängendes Tuch mit Falten und gerissenem Saum, doppelseitig dünn."""
    bm = bmesh.new(); n, m = 12, 10; V = []
    for j in range(m + 1):
        t = j / m; R = []
        for i in range(n + 1): s = i / n * 2 - 1; lang = L * (1 - riss * abs(noise.noise(Vector((s * 2.4 + saat, saat, 0)))) * 2.2 - riss * .4 * (i % 3 == 1)); R.append(bm.verts.new((s * b / 2 * (1 - .10 * t), -.05 - .07 * t * sin(s * falten * 3.1 + saat) - .05 * t, -t * lang)))
        V.append(R)
    for a, c in zip(V, V[1:]):
        for i in range(n): bm.faces.new((a[i], a[i + 1], c[i + 1], c[i]))
    return ab(bm, mat, mx, True)
def H_Netz(): rohr([(-.62, -.03, .95), (0, -.06, .99), (.62, -.03, .95)], .028, 'Silber', 6); tuch(1.05, 2.0, 'Fahne', M(0, 0, .95), .28, 3, 2.3); [dreh([(0, -.05), (.05, 0), (0, .09)], 8, 'Silber', M(s * .64, -.03, .95)) for s in (-1, 1)]
def H_Schutt():
    rnd.seed(38)
    for k in range(16): a, r = rnd.uniform(0, 6.28), rnd.uniform(0, .95); fels(rnd.uniform(.08, .30) * (1.2 - r), 'Quader' if k % 3 else 'Ruine', M(r * cos(a), r * sin(a), .05, rnd.uniform(0, 360)), 2, .4, k)
    for k in range(5): stein(.5, .3, .28, 'Marmor', M(rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), .05, rnd.uniform(0, 360), rnd.uniform(-30, 30), rnd.uniform(-20, 20)), .04, .03, kaputt=.3)
    balken([(-.8, .2, .08), (.1, -.1, .45), (.8, -.3, .62)], .08, 5)
def H_BodenSiegel(): BodenSiegel()
def H_Haus(): # Haus hinter der Mauer: hoher Giebel, geschwungene Traufe, ein Fenster mit Licht
    rnd.seed(39); stein(3.4, 2.6, 4.4, 'Marmor', M(0, 1.3, -1), .06, .01)
    for s in (-1, 1): bm = bmesh.new(); P = [(s * (2.05 - 2.05 * t), 3.25 + 2.7 * t ** 1.35) for t in [i / 8 for i in range(9)]]; R = [[bm.verts.new((x, y, z)) for x, z in P] for y in (-.35, 2.8)]; Q = [[bm.verts.new((x, y, z - .14)) for x, z in P] for y in (-.35, 2.8)]; [bm.faces.new(f) for i in range(8) for f in ((R[0][i], R[0][i + 1], R[1][i + 1], R[1][i]), (Q[0][i], Q[0][i + 1], R[0][i + 1], R[0][i]))]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, 'Dach', None, True)
    bm = bmesh.new(); V = [bm.verts.new((x, -.01, z)) for x, z in [(-1.7, 3.3), (1.7, 3.3)] + [(1.7 - 1.7 * t, 3.3 + 2.45 * t ** 1.35) for t in (.3, .6, 1)] + [(-1.7 + 1.7 * t, 3.3 + 2.45 * t ** 1.35) for t in (.6, .3)]]; bm.faces.new(V); ab(bm, 'Marmor')
    rohr([(x, -.05, z + 3.35) for x, z in spitzbogen(.34, .5, 1.15)], .05, 'Marmor', 8); bm = bmesh.new(); bm.faces.new([bm.verts.new((x, -.03, z + 3.35)) for x, z in spitzbogen(.30, .5, 1.08)]); ab(bm, 'Fenster'); blatt(1.0, .13, 'Silber', M(0, -.3, 5.85), .02, 0)
def H_HausBrand(): # dasselbe Haus nach drei Jahren: Sparren und Glut
    rnd.seed(40); stein(3.4, 2.6, 3.4, 'Marmor', M(0, 1.3, -1), .06, .02, 1, .35)
    for k in range(5):
        y = .1 + k * .6
        for s in (-1, 1): L = rnd.uniform(.55, 1); balken([(s * 1.75, y, 2.4), (s * (1.75 - 1.75 * L), y + rnd.uniform(-.1, .1), 2.4 + 2.5 * L)], .08, 3)
    balken([(0, -.1, 4.8), (.1, 1.4, 4.6)], .09, 4); [fels(rnd.uniform(.12, .3), 'Glut', M(rnd.uniform(-1.3, 1.3), rnd.uniform(.3, 2), 2.45), 2, .4, k) for k in range(9)]; [fels(rnd.uniform(.3, .55), 'Kohle', M(rnd.uniform(-1.3, 1.3), rnd.uniform(.3, 2.2), 2.35), 2, .4, k) for k in range(8)]

# ---------------------------------------------------------------- L_: Erdwall, Pfähle, Häute, Knochen
def pfahl(x, y, h, r, neig=0., seit=0.): rohr([(x, y, -.2), (x + seit * .5, y + neig * .5, h * .55), (x + seit, y + neig, h * .90), (x + seit * 1.08, y + neig * 1.08, h)], lambda t: r * (1.0 if t < .7 else 1.0 - (t - .7) / .3 * .96) * (1 + .06 * sin(t * 21)), 'Eiche', 8)
def wall(saat, h=1.):
    rnd.seed(saat)
    for x, z, r, t in ((-.7, .35, .85, .62), (.6, .38, .92, .66), (-.1, .95, .92, .95)): brocken(r * rnd.uniform(.94, 1.08), M(x, t, z * h, rnd.uniform(0, 360)), 'Lagerboden', saat * 10 + int(z * 7 + x * 3), .95, 3, .2)
    for k in range(4): brocken(rnd.uniform(.08, .2), M(rnd.uniform(-.95, .95), rnd.uniform(-.2, .05), .03, rnd.uniform(0, 360)), 'Ruine', saat + k, .8, 2)
def reihe(saat, n=7, h=2.7):
    rnd.seed(saat + 50); hs = []
    for k in range(n): x = -.86 + k * 1.72 / (n - 1); q = h * rnd.uniform(.80, 1.12); hs.append(q); pfahl(x, .45 + rnd.uniform(-.05, .05), q, rnd.uniform(.115, .150), rnd.uniform(-.16, .02), rnd.uniform(-.06, .06))
    for z in (1.25, 1.95): rohr([(-1.02, .28, z + rnd.uniform(-.05, .05)), (0, .24, z), (1.02, .28, z + rnd.uniform(-.05, .05))], .055, 'Eiche', 6); [rohr([(x + .13 * cos(a), .30 + .15 * sin(a), z + .05 * sin(a * 2)) for a in [i / 8 * 2 * pi for i in range(9)]], .016, 'Seil', 4) for x in (-.6, 0, .6)]
def schaedel(x, y, z, g=.16, rz=0):
    m = M(x, y, z, rz, 0, 0, g); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=1)
    for v in bm.verts: v.co = Vector((v.co.x * .82, v.co.y * 1.05, v.co.z * .9)); v.co.z -= .25 * max(0, -v.co.y) ** 2
    ab(bm, 'Knochen', m, True); [ab(b, 'Kohle', m @ M(s * .36, -.86, -.05, 0, 0, 0, .23)) for s in (-1, 1) for b in [kugel()]]; stein(.9, .7, .45, 'Knochen', m @ M(0, -.42, -1.05), .15, .03)
    for s in (-1, 1): rohr([m @ Vector(p) for p in ((s * .5, -.7, -.9), (s * .75, -1.1, -.8), (s * .7, -1.3, -.2))], lambda t: .10 * g * (1.2 - t), 'Knochen', 5)
def kugel(): bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=1); return bm
def L_WandA(): wall(1); reihe(1)
def L_WandB(): wall(2); reihe(2, 7, 2.95); schaedel(-.52, .18, 2.55, .17, 8); schaedel(.5, .2, 2.2, .15, -14)
def L_WandNische(): # Häute zum Trocknen
    wall(3); reihe(3); rohr([(-.85, .12, 2.35), (0, .08, 2.28), (.85, .12, 2.35)], .03, 'Eiche', 6); tuch(.85, 1.35, 'Leder', M(-.42, .12, 2.3), .35, 2, 1.1); tuch(.6, 1.1, 'Leder', M(.48, .12, 2.3), .35, 2, 4.2)
def L_WandBruch(): wall(4); rnd.seed(54); [pfahl(-.8 + k * .5, .5, rnd.uniform(1.1, 1.9), .14, rnd.uniform(-.7, -.2), rnd.uniform(-.4, .4)) for k in range(4)]; brocken(.42, M(.55, .1, .2, 40), 'Ruine', 9, .9, 3)
def L_WandNiedrig():
    rnd.seed(55)
    for x, r in ((-.70, .44), (.05, .50), (.76, .42)): brocken(r, M(x, .42, .04, rnd.uniform(0, 360)), 'Lagerboden', 20 + int(x * 9), .7, 3, .2)
    for x in (-.5, .15, .7): pfahl(x, .55, rnd.uniform(.55, .8), .085, .35, rnd.uniform(-.1, .1))
def L_BodenA(): platte(5, 'Lagerboden', .07)
def L_BodenB(): platte(6, 'Lagerboden', .07); brocke(5, .03, .09, ('Ruine',))
def L_BodenC(): platte(7, 'Lagerboden', .07)
def L_BodenD(): platte(8, 'Lagerboden', .07); brocke(7, .04, .12, ('Ruine',)); [rohr([(x, y, .03), (x + .16, y + .10, .06), (x + .34, y + .12, .03)], lambda t: .022 + .012 * abs(t - .5) * 2, 'Knochen', 6) for x, y in ((-.6, .3), (.2, -.5), (-.1, .1))]
def L_BodenSiegel(): # Kreis aus Asche und Steinen um die Wurfmaschine
    rnd.seed(56); [brocken(rnd.uniform(.09, .17), M(2.4 * cos(a), 2.4 * sin(a), .02, rnd.uniform(0, 360)), 'Ruine', k, .6, 2, 0) for k in range(24) for a in [k * 2 * pi / 24 + rnd.uniform(-.06, .06)]]
def L_Pfeiler(): # Stammespfahl
    rnd.seed(57); pfahl(0, 0, 4.2, .20); schaedel(0, -.22, 3.35, .24); schaedel(0, -.2, 2.55, .19, 12); rohr([(-.95, 0, 3.75), (0, -.08, 3.62), (.95, 0, 3.75)], .055, 'Eiche', 6); tuch(.7, 1.5, 'Asche', M(-.55, 0, 3.7), .4, 2, 1); tuch(.55, 1.2, 'Banner', M(.6, 0, 3.7), .4, 2, 5)
    for s in (-1, 1): rohr([(s * .1, 0, 3.9), (s * .55, 0, 4.15), (s * .7, -.05, 4.7)], lambda t: .07 * (1.1 - t), 'Knochen', 7)
    [brocken(.28, M(.35 * cos(a), .35 * sin(a), .05), 'Ruine', int(a * 9), .8, 2) for a in (0, 2.1, 4.2)]
def L_PfeilerBruch(): # Spanischer Reiter
    rnd.seed(58); rohr([(-1.0, 0, .55), (1.0, 0, .55)], .085, 'Eiche', 8)
    for k in range(6): x = -.85 + k * .34; s = 1 if k % 2 else -1; rohr([(x, s * -.62, -.05), (x, s * .1, .62), (x, s * .62, 1.12), (x, s * .72, 1.24)], lambda t: .055 * (1 if t < .7 else 1 - (t - .7) / .3 * .95), 'Eiche', 6)
def L_Saeule(): # Pechfackel auf einem Knochenständer
    rnd.seed(59); pfahl(0, 0, 2.2, .085); [rohr([(.0, 0, 1.75), (.24 * cos(a), .24 * sin(a), 1.95), (.20 * cos(a), .20 * sin(a), 2.35)], lambda t: .035 * (1.1 - .6 * t), 'Knochen', 6) for a in (0, 1.57, 3.14, 4.71)]; dreh([(.02, 1.92), (.17, 2.0), (.20, 2.14), (0, 2.12)], 10, 'Eisen'); [fels(.07, 'Glut', M(rnd.uniform(-.09, .09), rnd.uniform(-.09, .09), 2.14), 2, .4, k) for k in range(5)]
def L_Bogentor(): # zwei Stoßzähne über dem Weg
    rnd.seed(60)
    for s in (-1, 1): rohr([(s * (2.2 + .25 * sin(t * 3.1) - 1.95 * t ** 2.2), .04 * sin(t * 5), -.2 + 4.6 * t ** .82) for t in [i / 18 for i in range(19)]], lambda t: .24 * (1 - .82 * t) + .01, 'Knochen', 10); [rohr([(s * 2.32 + .27 * cos(a), .27 * sin(a), z) for a in [i / 12 * 2 * pi for i in range(13)]], .03, 'Seil', 5) for z in (.5, .6, .7, 1.5, 1.6)]; brocken(.42, M(s * 2.4, .1, .05), 'Ruine', 100 + s, .8, 3)
    schaedel(0, -.12, 4.28, .26); tuch(.7, .9, 'Banner', M(0, 0, 4.1), .45, 2, 3)
def L_Kokon(): rnd.seed(61); [brocken(r, M(x, y, r * .7, k * 70), 'Leder', k, .85, 3, 0) for k, (x, y, r) in enumerate(((-.3, 0, .36), (.32, .12, .32), (.02, -.36, .27)))]; fass(.12, .32, 0, 0, 0, .9)
def L_Netz(): rohr([(-.95, .0, .7), (0, -.05, .5), (.95, .0, .7)], .02, 'Seil', 5); [rohr([(x, -.05, .55), (x, -.05, .55 - L)], .010, 'Seil', 4) for x, L in ((-.5, .4), (.05, .7), (.55, .35))]; schaedel(-.5, -.05, 0, .13); schaedel(.05, -.05, -.32, .15, 10); schaedel(.55, -.05, .06, .12, -9)

def L_Standarte(): # Stammeszeichen, wird auf dem Rücken getragen
    rohr([(0, 0, 0), (0, .02, 1.0), (0, .0, 1.72)], .020, 'Eiche', 6); rohr([(-.30, 0, 1.50), (0, -.02, 1.54), (.30, 0, 1.50)], .016, 'Eiche', 5); tuch(.52, .72, 'Banner', M(0, 0, 1.50), .4, 2, 7); schaedel(0, -.03, 1.78, .085)

TEILE = [H_WandA, H_WandB, H_WandNische, H_WandBruch, H_WandNiedrig, H_BodenA, H_BodenB, H_BodenC, H_BodenD, H_BodenSiegel, H_Pfeiler, H_PfeilerBruch, H_Saeule, H_Feuerbecken, H_Bogentor, H_Kokon, H_Gras, H_Netz, H_Schutt, H_Haus, H_HausBrand,
         L_WandA, L_WandB, L_WandNische, L_WandBruch, L_WandNiedrig, L_BodenA, L_BodenB, L_BodenC, L_BodenD, L_BodenSiegel, L_Pfeiler, L_PfeilerBruch, L_Saeule, L_Bogentor, L_Kokon, L_Netz, L_Standarte]
if __name__ == '__main__':
    H.neu(); fertig = []
    for i, f in enumerate(TEILE):
        rnd.seed(i); f()
        for o in H.teile: me = o.data; n = me.materials[0].name; me.materials[0] = bpy.data.materials[TAUSCH.get(n, n)]
        o = H.fuege(f.__name__); fertig.append(o)
        for q in o.data.polygons: q.use_smooth = True
        o.data.set_sharp_from_angle(angle=radians(48))
    for o in fertig: print('##', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(x, 2) for x in o.dimensions], [m.name for m in o.data.materials])
    if 'Bild' in sys.argv:
        s = bpy.context.scene
        for i, o in enumerate(fertig): o.location = ((i % 10) * 5.2, -(i // 10) * 7.5, 0)
        cam = bpy.data.objects.new('K', bpy.data.cameras.new('K')); s.collection.objects.link(cam); cam.location = (23.4, -46, 27); cam.rotation_euler = (radians(56), 0, 0); cam.data.lens = 32; s.camera = cam
        for e, r, c in ((4, (50, 0, 35), (1, .88, .70)), (1.4, (60, 0, -120), (.6, .75, 1))): l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'SUN')); l.data.energy = e; l.data.color = c; l.rotation_euler = [radians(x) for x in r]; s.collection.objects.link(l)
        s.world = bpy.data.worlds.new('W'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.20, .22, .24, 1); s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = 1900, 1050; s.render.filepath = '/tmp/feste.png'; bpy.ops.render.render(write_still=True)
    else:
        for o in fertig:
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.transform(Matrix.Rotation(pi, 4, 'Z'))
            bpy.ops.export_scene.fbx(filepath=H.OUT + o.name + '.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
