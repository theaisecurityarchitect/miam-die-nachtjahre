"""Bausätze für Akt V „Die Jahre der Messer“: M_ die Elbenstadt in der Blutnacht (Jahr 1500), K_ der Hof der Vierzehn (Jahr 1598).
Gleiche Maße und Namen wie hallen.py: Hallen.cs tauscht die Teile nach Gebiet aus. Auf der Traufe der M_-Wände (Höhe 4.46) stehen Dachschützen.
blender -b --factory-startup -P messer.py [-- Bild [M_|K_|Teilname] | Szene M_|K_]   (Bild: Vorschau nach /tmp/messer_<Name>.png, Szene: nächtlicher Raum aus den Teilen)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hallen as H, ufer as U, feste as F
from hallen import *
from feste import platte, tuch, fass
H.MATS.update({'Parkett': (.42, .43, .46), 'Gruentuch': (.05, .17, .09), 'Goldtuch': (.52, .36, .09), 'Gold': (.85, .58, .16), 'Laub': (.07, .13, .05), 'Seil': (.45, .36, .22), 'Mondglas': (.30, .45, .72)})

# ---------------------------------------------------------------- Werkzeug: sparsame Blätter, Scheiben, Laternen
def lanze(L, b, mat, mx, dick=.018, biege=0., n=5):
    """Schmales Blatt aus wenigen Flächen: Mittelgrat vorn und hinten, Ränder scharf."""
    bm = bmesh.new(); V = []
    for i in range(n + 1): t = i / n; w = b * sin(pi * min(1, t * .94 + .06) ** .8) * (1 if i < n else 0) + .001; y = biege * L * t * t; V.append([bm.verts.new(p) for p in ((-w, y, t * L), (0, y - dick, t * L), (w, y, t * L), (0, y + dick, t * L))])
    for a, c in zip(V, V[1:]):
        for k in range(4): bm.faces.new((a[k], a[(k + 1) % 4], c[(k + 1) % 4], c[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return ab(bm, mat, mx, True)
def scheibe(w, h0, h1, mat, mx, n=6):
    """Flache Spitzbogenfläche, Schauseite nach -Y."""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, 0, z)) for x, z in spitzbogen(w, h0, h1, n)]); bm.normal_update()
    if f.normal.y > 0: f.normal_flip()
    return ab(bm, mat, mx)
def bogen(w, h0, h1, r, mat, mx=None, seg=6, n=7): return rohr([(x, 0, z) for x, z in spitzbogen(w, h0, h1, n)], r, mat, seg, mx)
def ring(r, z, d, mat, n=28, seg=5, mx=None): return rohr([(r * cos(a), r * sin(a), z) for a in [i / n * 2 * pi for i in range(n + 1)]], d, mat, seg, mx)
def quader(w, d, h, mat, mx=None):
    """Kasten ohne Fasen: für Flächen, die an den Nachbarn stoßen."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * w, v.co.y * d, (v.co.z + .5) * h))
    return ab(bm, mat, mx)
def leiste(d, h, y, z, mat='Marmor', w=2.0): # Gesimsleiste mit einer Kehle, läuft über die ganze Breite
    bm = bmesh.new(); P = [(d / 2, 0), (-d / 2 + h * .35, 0), (-d / 2, h * .45), (-d / 2, h), (d / 2, h)]; R = [[bm.verts.new((x, y + p, z + q)) for p, q in P] for x in (-w / 2, w / 2)]
    for i in range(5): bm.faces.new((R[0][i], R[0][(i + 1) % 5], R[1][(i + 1) % 5], R[1][i]))
    [bm.faces.new(r) for r in R]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return ab(bm, mat)
def laterne(m, blaetter=5):
    """Hängende Laterne: Glas als Knospe, von Silberblättern gehalten."""
    dreh([(0, 0), (.09, .05), (.11, .15), (.08, .28), (0, .36)], 6, 'Fenster', m); [lanze(.44, .05, 'Silber', m @ M(0, 0, -.05, k * 360 / blaetter) @ M(0, .115, 0, 0, 5), .008, -.14) for k in range(blaetter)]; dreh([(.09, .33), (.05, .40), (0, .52)], 6, 'Silber', m)
def kerze(x, y, z, h, r=.028): dreh([(r * 1.1, 0), (r, h * .3), (r * .92, h), (0, h - .004)], 6, 'Asche', M(x, y, z)); dreh([(.004, 0), (.017, .025), (.012, .06), (0, .11)], 5, 'Fenster', M(x, y, z + h))
def weich(P):
    """Catmull-Rom: ein Zwischenpunkt je Strecke, damit Hälse sich biegen statt zu knicken."""
    P = [Vector(p) for p in P]; Q = []
    for i in range(len(P) - 1): a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]; Q += [b, (b + c) * .5625 - (a + d) * .0625]
    return Q + [P[-1]]
def tuchfarbe(k): return ('Fahne', 'Banner', 'Gruentuch', 'Goldtuch', 'Asche')[k % 5]
def ranke(P, r, mat, zahl, seite=.2, L=.24):
    """Ranke entlang P mit wechselständigen Blättern."""
    rohr(P, lambda t: r * (1.1 - .6 * t), mat, 5); P = [Vector(p) for p in P]
    for k in range(zahl): t = (k + .7) / zahl * (len(P) - 1); i = min(int(t), len(P) - 2); p = P[i].lerp(P[i + 1], t - i); lanze(L, L * .24, mat, M(p.x, p.y - .01, p.z, 0, 0, 52 if k % 2 else -52), .012, -seite, 4)

# ---------------------------------------------------------------- M_: Fassaden, Balkone, Laternen, das Blutbanner
def fassade(saat, stock=2.12):
    """Zweistöckiges Haus: Sockel, zwei Lagen Putzstein, Gurtgesims, oben die begehbare Traufe mit Blattkamm."""
    rnd.seed(saat); leiste(.66, .34, .25, 0); quader(2.0, .40, stock - .34, 'Quader', M(0, .30, .34)); leiste(.52, .13, .26, stock); quader(2.0, .36, 4.10 - stock, 'Marmor', M(0, .32, stock + .13))
    leiste(.98, .20, .20, 4.26); quader(2.0, .30, .06, 'Dach', M(0, -.18, 4.42, 0, -14)); [lanze(.30 if k % 2 else .22, .085, 'Marmor', M(-.75 + k * .5, -.27, 4.40), .03, -.12, 4) for k in range(4)]
    for x in (-.96, .96): quader(.10, .10, 3.78, 'Marmor', M(x, .08, .34)) # Lisenen: dort stoßen die Häuser aneinander
    [lanze(.52, .09, 'Marmor', M(x, .05, 3.80), .03, -.42, 4) for x in (-.96, 0, .96)] # Blattkonsolen unter der Traufe
def fenster(x, z, w=.30, h=1.15, licht=True, mat='Marmor', tiefe=.11):
    scheibe(w, h * .55, h, 'Fenster' if licht else 'Leere', M(x, tiefe, z)); bogen(w + .035, h * .55, h + .06, .045, mat, M(x, tiefe, z)); rohr([(x, tiefe - .02, z), (x, tiefe - .02, z + h * .96)], .014, 'Silber', 4); [rohr([(x + s * w * .95, tiefe - .02, z + h * .30), (x, tiefe - .02, z + h * .52)], .010, 'Silber', 4) for s in (-1, 1)]; quader(w * 2 + .24, .16, .07, mat, M(x, tiefe - .06, z - .07))
def laden(x, z, h, gier): quader(.26, .035, h, 'Eiche', M(x, .04, z, gier)); lanze(h * .7, .05, 'Silber', M(x, .02, z + h * .15, gier), .010, 0, 4)
def M_WandA(): fassade(1); fenster(-.42, 2.62, .24, 1.05); fenster(.42, 2.62, .24, 1.05, False); fenster(0, .95, .26, .95, False, tiefe=.085); laden(-.44, .98, .85, -14); laden(.44, .98, .85, 12)
def gelaender(w, y, z, tief=.0, h=.62):
    """Blattgeländer: stehende Blätter zwischen zwei schwingenden Stäben."""
    n = max(3, int(w / .19)); rohr([(-w / 2 + w * i / 8, y - tief * sin(i / 8 * pi), z + h + .03 * cos(i * pi / 2)) for i in range(9)], .028, 'Silber', 5); rohr([(-w / 2 + w * i / 8, y - tief * sin(i / 8 * pi), z + .06) for i in range(9)], .018, 'Silber', 4)
    for k in range(n): t = (k + .5) / n; lanze(h - .05, .060, 'Silber', M(-w / 2 + w * t, y - tief * sin(t * pi), z + .05), .010, .0, 4)
def M_WandB(): # Balkon mit Blattgeländer, die Tür dahinter steht offen und leuchtet
    fassade(2); scheibe(.40, 1.05, 1.62, 'Fenster', M(0, .115, 2.36)); bogen(.44, 1.05, 1.70, .055, 'Marmor', M(0, .11, 2.36))
    bm = bmesh.new(); P = [(-.86, .12)] + [(-.86 + 1.72 * i / 8, -.40 - .24 * sin(i / 8 * pi)) for i in range(9)] + [(.86, .12)]; R = [[bm.verts.new((x, y, z)) for x, y in P] for z in (2.22, 2.34)]; [bm.faces.new((R[0][i], R[0][(i + 1) % 11], R[1][(i + 1) % 11], R[1][i])) for i in range(11)]; [bm.faces.new(r) for r in R]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, 'Marmor')
    gelaender(1.66, -.38, 2.34, .24); [rohr([(s * .83, -.38, 2.96), (s * .83, .10, 2.96)], .026, 'Silber', 5) for s in (-1, 1)]; [lanze(.95, .15, 'Marmor', M(s * .55, .06, 1.34), .05, -.52, 5) for s in (-1, 1)]
    ranke([(-.80, -.42, 2.38), (-.72, -.50, 2.0), (-.78, -.40, 1.6), (-.70, -.34, 1.25)], .016, 'Laub', 8, .2, .22); scheibe(.30, .9, 1.35, 'Leere', M(0, .095, .40)); bogen(.33, .9, 1.40, .04, 'Marmor', M(0, .09, .40))
def M_WandNische(): # Haustür unter einem Spitzbogen, daneben die Laterne
    fassade(3); scheibe(.46, 1.05, 1.62, 'Eiche', M(-.12, .07, .34)); [bogen(w, 1.05, h, r, 'Marmor', M(-.12, y, .34)) for w, h, r, y in ((.52, 1.72, .065, .07), (.63, 1.84, .035, .09))]; rohr([(-.12, .05, .36), (-.12, .05, 1.94)], .016, 'Silber', 4)
    [ranke([(-.12 + s * .10, .05, .55), (-.12 + s * .24, .05, .95), (-.12 + s * .14, .05, 1.4)], .012, 'Silber', 4, .0, .16) for s in (-1, 1)]; quader(1.15, .34, .12, 'Marmor', M(-.12, -.16, 0)); quader(1.0, .20, .12, 'Marmor', M(-.12, -.08, .12))
    rohr([(.70, .10, 1.92), (.70, -.18, 2.06), (.70, -.32, 1.98), (.70, -.32, 1.88)], .020, 'Silber', 5); lanze(.30, .05, 'Silber', M(.70, .06, 1.72, 0, 30), .010, 0, 4); laterne(M(.70, -.32, 1.40, 0, 0, 0, .95)); fenster(-.45, 2.62, .22, 1.0, False); fenster(.35, 2.62, .22, 1.0)
def M_WandBruch(): # das Blutbanner über einem eingeschlagenen Fenster
    fassade(4); fenster(0, 2.62, .30, 1.1, False); rohr([(-.55, -.08, 2.58), (0, -.12, 2.62), (.55, -.08, 2.58)], .026, 'Eisen', 5); tuch(.95, 1.75, 'Banner', M(0, -.05, 2.58), .30, 3, 2.7); [lanze(.40, .045, 'Asche', M(0, -.165, 1.72, 0, 0, k * 26 - 26), .006, 0, 4) for k in range(3)]
    laden(-.52, .9, .85, -40); laden(.60, .72, .85, 8)
def M_WandNiedrig(): # Brüstung zur Kamera hin
    leiste(.50, .22, .27, 0); leiste(.30, .10, .27, .70)
    for k in range(6): lanze(.52, .10, 'Marmor', M(-.83 + k * .333, .27, .20), .045, 0, 5)
    dreh([(.12, .2), (.09, .3), (.09, .72), (.13, .80), (.0, 1.02)], 6, 'Marmor', M(-.98, .27, 0))
def scherben(n): [quader(rnd.uniform(.08, .22), rnd.uniform(.06, .16), .025, rnd.choice(('Dach', 'Marmor')), M(rnd.uniform(-.8, .8), rnd.uniform(-.8, .8), .02, rnd.uniform(0, 360), rnd.uniform(-8, 8))) for _ in range(n)]
def M_BodenA(): platte(31, 'Pflaster', .035)
def M_BodenB(): platte(32, 'Pflaster', .045)
def M_BodenC(): platte(33, 'Pflaster', .035)
def M_BodenD(): platte(34, 'Pflaster', .04); rnd.seed(34); scherben(7)
def M_BodenSiegel(): # Platz der Laternen: sieben Lichtblätter im Pflaster
    for r, d, m in ((2.85, .10, 'Marmor'), (1.35, .08, 'Marmor'), (2.62, .025, 'Silber')): ring(r, -.02, d, m, 56, 5)
    for k in range(7): lanze(1.30, .30, 'Marmor', M(0, 0, .02, k * 360 / 7) @ M(0, 1.40, 0, 0, -90), .045, 0, 6); lanze(.80, .07, 'Silber', M(0, 0, .065, (k + .5) * 360 / 7) @ M(0, 1.65, 0, 0, -90), .014, 0, 4)
def M_Pfeiler(): # Bannermast auf einem Steinfuß, zwei lange Fahnen
    dreh([(.42, 0), (.42, .14), (.30, .22), (.24, .52), (.15, .60)], 12, 'Marmor'); rohr([(0, 0, .5), (0, 0, 2.6), (0, 0, 4.75)], lambda t: .075 * (1.1 - .4 * t), 'Schiffsholz', 8); lanze(.75, .12, 'Silber', M(0, 0, 4.70), .03, 0); [lanze(.42, .07, 'Silber', M(0, 0, 4.66, k * 180) @ M(0, 0, 0, 0, 0, 48), .02, 0, 4) for k in range(2)]
    rohr([(-.72, 0, 4.18), (0, -.04, 4.28), (.72, 0, 4.18)], .032, 'Silber', 5); tuch(1.10, 2.7, 'Fahne', M(0, -.06, 4.22), .12, 3, 6.1); [lanze(.55, .06, 'Asche', M(0, -.19, 2.95, 0, 0, k * 30), .006, 0, 4) for k in (-1, 0, 1)]
def M_PfeilerBruch(): # abgebrochener Mast, das Tuch liegt daneben
    dreh([(.42, 0), (.42, .14), (.30, .22), (.24, .52), (.15, .60)], 12, 'Marmor'); rohr([(0, 0, .5), (.03, 0, 1.0), (.05, .02, 1.42)], lambda t: .08 * (1 - .5 * max(0, t - .7)), 'Schiffsholz', 7); rohr([(.35, -.55, .06), (-.1, .1, .62), (-.45, .75, 1.15)], .062, 'Schiffsholz', 7); tuch(.8, 1.1, 'Banner', M(-.1, .28, .85, -30, -58), .4, 2, 4.4)
def M_Saeule(): # Laternenpfahl: ein Stängel, der sich neigt, an seiner Spitze die Laterne
    dreh([(.26, 0), (.26, .10), (.16, .18), (.10, .42), (.07, .50)], 10, 'Marmor'); P = [(0, 0, .45), (.0, 0, 1.5), (.02, 0, 2.5), (.10, -.10, 3.05), (.16, -.38, 3.30), (.17, -.62, 3.16), (.17, -.64, 2.98)]; rohr(P, lambda t: .058 * (1.1 - .7 * t), 'Silber', 7); [lanze(.62, .075, 'Silber', M(0, 0, .55 + k * .62, k * 137) @ M(0, .04, 0, 0, -9), .012, .16) for k in range(4)]; laterne(M(.17, -.64, 2.40, 0, 0, 0, 1.25), 6)
def schale(z, r, mat='Bronze', seg=16): dreh([(.03, z - .30), (r * .45, z - .27), (r * .85, z - .12), (r, z + .02), (r * .94, z + .02), (r * .7, z - .10), (0, z - .15)], seg, mat)
def M_Feuerbecken(): # Wachfeuer: Bronzeschale auf drei Blattfüßen
    schale(1.12, .40); [rohr([(.12 * cos(a), .12 * sin(a), .88), (.10 * cos(a + .5), .10 * sin(a + .5), .5), (.32 * cos(a + .9), .32 * sin(a + .9), .02)], lambda t: .036 * (1.1 - .4 * t), 'Bronze', 5) for a in (0, 2.09, 4.19)]; [lanze(.34, .09, 'Bronze', M(0, 0, .92, k * 51.4) @ M(0, .27, 0, 0, -26), .010, .3, 4) for k in range(7)]
    for k in range(7): fels(rnd.uniform(.07, .11), 'Glut', M(.17 * cos(k * 2.4) * (k > 0), .17 * sin(k * 2.4) * (k > 0), 1.04), 1, .4, k)
def M_Bogentor(): # Schwibbogen zwischen zwei Häusern, darüber ein Steg, darunter eine Laterne
    for s in (-1, 1): stein(.62, .74, .40, 'Marmor', M(s * 2.32, 0, 0), .04, .004); quader(.46, .56, 2.7, 'Quader', M(s * 2.36, 0, .38)); dreh([(.17, .38), (.12, .5), (.11, 2.2), (.19, 2.46)], 8, 'Marmor', M(s * 2.06, -.22, 0)); lanze(.8, .14, 'Marmor', M(s * 2.15, -.30, 2.45), .05, -.18)
    for r, y in ((.17, 0), (.07, -.24), (.07, .24)): rohr([(x, y, z + .3) for x, z in spitzbogen(2.06, 2.3, 4.25, 12)], r, 'Marmor', 7)
    rohr([(-2.45, 0, 4.42), (0, 0, 4.72), (2.45, 0, 4.42)], .10, 'Marmor', 6); [lanze(.50, .085, 'Silber', M(-2.1 + k * .42, 0, 4.50 + .24 * (1 - (abs(k - 5) / 5) ** 1.6)), .012, 0, 4) for k in range(11)]
    rohr([(0, 0, 4.5), (0, 0, 4.06)], .010, 'Silber', 4); laterne(M(0, 0, 3.44, 0, 0, 0, 1.2), 6)
def fluegeltuer(holz, metall, stern):
    """Zweiflüglige Tür in den Maßen des Siegels, sieben Glutpunkte auf dem Blattring."""
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, 0, z)) for x, z in spitzbogen(1.82, 2.5, 4.55, 14)]); g = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in g['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, .20, 0)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, holz); bogen(1.76, 2.46, 4.45, .055, metall, M(0, -.01, 0), 6, 12); rohr([(0, -.02, .03), (0, -.02, 4.4)], .035, metall, 5)
    for s in (-1, 1): [rohr([(s * 1.74, -.02, z), (s * 1.1, -.04, z + .10), (s * .42, -.03, z + .02)], lambda t: .045 * (1.1 - .6 * t), metall, 5) for z in (.55, 3.35)]; ranke([(s * .25, -.03, .30), (s * .55, -.03, .75), (s * .40, -.03, 1.15)], .02, metall, 5, 0, .28); lanze(.55, .06, metall, M(s * .10, -.05, 1.0), .02, 0)
    ring(.92, 0, .035, metall, 32, 5, M(0, -.03, 2.35, 0, 90))
    for k in range(7): a = pi / 2 + k * 2 * pi / 7; lanze(.66, .13, stern, M(.14 * cos(a), -.04, 2.35 + .14 * sin(a), 0, 0, 90 - math.degrees(a)), .025, 0); dreh([(0, 0), (.08, 0), (.05, .04), (0, .055)], 8, 'Glut', M(.92 * cos(a), -.04, 2.35 + .92 * sin(a), 0, 90))
def M_Siegeltuer(): fluegeltuer('Eiche', 'Eisen', 'Silber')
def turm(x, y, r, h, dach=1.7, mat='Quader'):
    m = M(x, y, 0); dreh([(r * 1.22, 0), (r * 1.22, .30), (r * 1.06, .44), (r, .6), (r * .94, h * .60), (r * .92, h - .5), (r * 1.18, h - .16), (r * 1.18, h)], 16, mat, m); ring(r * 1.0, h * .58, .06, 'Marmor', 16, 5, m); dreh([(r * .74, h), (r * .74, h + .75), (r * .80, h + .80)], 8, 'Fenster', m)
    [rohr([(x + r * .98 * cos(a), y + r * .98 * sin(a), h), (x + r * .98 * cos(a), y + r * .98 * sin(a), h + .85)], .05, 'Marmor', 5) for a in [k * pi / 4 for k in range(8)]]; dreh([(r * 1.32, h + .80), (r * 1.05, h + .98), (r * .62, h + .80 + dach * .42), (r * .24, h + .80 + dach * .78), (0, h + .80 + dach * 1.1)], 16, 'Dach', m); lanze(.75, .08, 'Silber', M(x, y, h + .7 + dach * 1.05), .02, 0)
def M_Siegelring(): # das Seetor: zwei Türme, dazwischen das Tor zum Hafen, das Ambarwen hält
    turm(-3.0, .3, .95, 4.6); turm(3.0, .3, .95, 4.6); quader(4.6, 1.0, 1.35, 'Quader', M(0, .5, 4.05)); [quader(.75, 1.0, 4.1, 'Quader', M(s * 1.85, .5, 0)) for s in (-1, 1)]; leiste(1.25, .20, .45, 5.35, 'Marmor', 4.7)
    [bogen(w, 2.5, h, r, 'Marmor', M(0, y, 0), 7, 12) for w, h, r, y in ((1.50, 4.35, .15, -.05), (1.72, 4.66, .07, -.10))]; [lanze(.62, .16, 'Marmor', M(-1.9 + k * .54, -.05, 5.5), .05, 0) for k in range(8)]
    quader(3.2, .15, 1.7, 'Quader', M(0, .40, 2.45)); scheibe(1.48, 2.5, 4.3, 'Eiche', M(0, .28, 0), 12); [rohr([(s * 1.46, .24, z), (s * .8, .22, z + .10), (s * .1, .24, z)], .045, 'Eisen', 5) for s in (-1, 1) for z in (.7, 1.9, 3.0)]; rohr([(0, .24, 0), (0, .24, 4.25)], .04, 'Silber', 5); [quader(5.0 - k * .5, .5, .16, 'Marmor', M(0, -.75 + k * .42, k * .16)) for k in range(3)]
    ring(.40, 0, .035, 'Silber', 20, 5, M(0, -.07, 4.86, 0, 90)); [lanze(.34, .06, 'Silber', M(0, -.08, 4.86, 0, 0, k * 360 / 7), .014, 0, 4) for k in range(7)]
    for s in (-1, 1): tuch(.80, 2.3, 'Fahne', M(s * 3.0, -.62, 3.95), .14, 3, s * 3.3); rohr([(s * 3.0 - .50, -.64, 3.96), (s * 3.0 + .50, -.64, 3.96)], .03, 'Silber', 5); rohr([(s * 1.95, .0, 3.0), (s * 1.95, -.40, 3.14), (s * 1.95, -.46, 2.98)], .024, 'Silber', 5); laterne(M(s * 1.95, -.46, 2.40, 0, 0, 0, 1.15), 6)
def M_Glutschrein(): # die große Laterne am Platz: brennt sie wieder, traut sich das Viertel ans Fenster
    for r, h, z in ((1.02, .14, 0), (.76, .14, .14)): dreh([(r, z), (r, z + h - .03), (r - .03, z + h)], 24, 'Marmor')
    dreh([(.40, .28), (.26, .40), (.15, .75), (.13, 1.15), (.20, 1.45), (.10, 1.50)], 12, 'Marmor', None, .06, 6, .8); dreh([(.10, 1.46), (.34, 1.52), (.48, 1.70), (.49, 1.76), (.44, 1.76), (.30, 1.62), (0, 1.58)], 20, 'Silber')
    for k in range(7): w = k * 360 / 7; lanze(1.55, .10, 'Silber', M(0, 0, 1.58, w) @ M(0, .44, 0, 0, -17), .016, -.42, 7); lanze(.60, .13, 'Marmor', M(0, 0, .30, w + 25) @ M(0, .26, 0, 0, -8), .03, -.22); dreh([(0, 0), (.05, .02), (.035, .09), (0, .14)], 5, 'Kristall', M(.60 * cos(radians(w)), .60 * sin(radians(w)), .28))
def M_Kokon(): # Marktkisten unter einem Tuch, Krüge
    stein(.62, .52, .46, 'Schiffsholz', M(-.25, .10, 0, 8), .02, .006); stein(.46, .44, .38, 'Eiche', M(-.20, .12, .47, -14), .02, .006); stein(.40, .36, .34, 'Schiffsholz', M(.34, -.12, 0, 32), .02, .006); [dreh([(.09, 0), (.16, .14), (.17, .28), (.08, .42), (.10, .48), (.06, .47)], 10, 'Bronze', M(x, y, 0, 0, 0, 0, g)) for x, y, g in ((.42, .32, 1.1), (.02, -.42, .85))]; [lanze(.40, .05, 'Laub', M(.42, .32, .48, k * 70) @ M(0, 0, 0, 0, -28), .006, .5, 4) for k in range(5)]
def M_Netz(): # Wimpelschnur von Haus zu Haus, 2 m breit
    f = lambda t: (-1 + 2 * t, -.06, .72 - .36 * sin(t * pi)); rohr([f(i / 8) for i in range(9)], .010, 'Seil', 4); [lanze(.42, .10, tuchfarbe(k), M(*f((k + .5) / 7), 0, 0, 180 + 5 * sin(k * 2.3)), .006, .05, 4) for k in range(7)]
def M_Gras(): # zerbrochener Blumentopf vom Balkon
    dreh([(.07, 0), (.12, .10), (.13, .16), (.10, .15)], 7, 'Bronze', M(0, 0, .06, 30, 74)); [lanze(rnd.uniform(.16, .26), .035, 'Laub', M(.10 * cos(k), -.14 + .10 * sin(k), .02, k * 57) @ M(0, 0, 0, 0, -58), .005, .3, 3) for k in range(6)]; [quader(.08, .05, .015, 'Bronze', M(rnd.uniform(-.25, .25), rnd.uniform(-.25, .25), .01, k * 77)) for k in range(3)]
def rad(m, r=.44):
    ring(r, 0, .042, 'Eiche', 18, 5, m); dreh([(.07, -.09), (.08, 0), (.07, .09)], 8, 'Eisen', m); [rohr([m @ Vector((.06 * cos(a), .06 * sin(a), 0)), m @ Vector((r * cos(a), r * sin(a), 0))], .024, 'Schiffsholz', 4) for a in [k * 2 * pi / 7 for k in range(7)]]
def M_Schutt(): # umgestürzter Marktkarren
    m = M(0, .05, .46, 12, 0, 62); [quader(1.20, .17, .05, 'Schiffsholz', m @ M(0, -.36 + k * .18, 0)) for k in range(5)]; [quader(1.24, .05, .26, 'Eiche', m @ M(0, s * .46, .02)) for s in (-1, 1)]; rad(m @ M(.1, -.60, -.10, 0, 90)); rad(M(-.75, -.45, .07, 20, 9)); [rohr([m @ Vector((-.6, s * .36, 0)), m @ Vector((-1.15, s * .30, .05))], .032, 'Eiche', 5) for s in (-1, 1)]
    [fels(rnd.uniform(.05, .08), 'Bronze', M(.5 + rnd.uniform(-.3, .35), -.45 + rnd.uniform(-.3, .3), .05), 1, .1, k) for k in range(8)]
def M_Grab(): # Brunnen: ein Kelch aus Blättern, in dem noch Wasser steht
    dreh([(.92, 0), (.92, .10), (.80, .16), (.80, .46), (.90, .54), (.90, .62), (.74, .62), (.72, .46), (0, .46)], 14, 'Marmor'); dreh([(0, 0), (.73, .001)], 14, 'Mondglas', M(0, 0, .50)); dreh([(.18, .40), (.09, .70), (.08, 1.10), (.15, 1.25), (.40, 1.40), (.42, 1.46), (.34, 1.44), (0, 1.36)], 12, 'Marmor', None, .05, 6, .7); [lanze(.46, .10, 'Marmor', M(0, 0, 1.30, k * 60) @ M(0, .32, 0, 0, -30), .02, .3, 4) for k in range(6)]; lanze(.72, .13, 'Silber', M(0, 0, 1.38), .05, 0)
def giebel(b, y0, y1, z0, h, mat='Dach'):
    """Geschwungenes Dach: unten flach auslaufend, oben steil."""
    for s in (-1, 1):
        bm = bmesh.new(); P = [(s * b * (1 - t), z0 + h * t ** 1.45) for t in [i / 6 for i in range(7)]]; R = [[bm.verts.new((x, y, z)) for x, z in P] for y in (y0, y1)]; Q = [bm.verts.new((x, y0, z - .16)) for x, z in P]
        for i in range(6): bm.faces.new((R[0][i], R[0][i + 1], R[1][i + 1], R[1][i])); bm.faces.new((Q[i], Q[i + 1], R[0][i + 1], R[0][i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, mat, None, True); rohr([(x, y0 - .03, z - .05) for x, z in P], .06, 'Marmor', 5)
def M_Haus(): # Obergeschoss und Giebel hinter der Traufe, zwei Fenster mit Licht
    quader(3.3, 2.6, 6.4, 'Marmor', M(0, 1.5, -1)); giebel(2.0, -.15, 2.9, 5.15, 2.9); bm = bmesh.new(); bm.faces.new([bm.verts.new((x, .19, z)) for x, z in [(-1.65, 5.3), (1.65, 5.3), (.95, 6.05), (0, 7.75), (-.95, 6.05)]]); bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.y > 0]; ab(bm, 'Marmor')
    for x, l in ((-.72, True), (.72, False)): fenster(x, 4.72, .24, .95, l, tiefe=.17)
    fenster(0, 5.95, .22, .95, tiefe=.16); lanze(1.05, .13, 'Silber', M(0, -.12, 7.85), .03, 0)
def M_HausB(): # Rundturm mit offener Leuchtstube
    turm(0, 1.2, 1.15, 6.2, 2.6, 'Marmor'); fenster(0, 4.85, .17, .75, tiefe=.09)
def M_Banner(): # das Blutbanner der Schwurbrecher, steckt im Boden oder wird getragen
    rohr([(0, 0, 0), (0, .01, 1.3), (0, 0, 2.55)], .028, 'Eiche', 6); lanze(.42, .07, 'Eisen', M(0, 0, 2.50), .018, 0); rohr([(-.42, -.02, 2.22), (0, -.05, 2.30), (.42, -.02, 2.22)], .020, 'Eisen', 5); tuch(.74, 1.35, 'Banner', M(0, -.02, 2.24), .34, 2, 5.2); [lanze(.36, .040, 'Asche', M(0, -.125, 1.55, 0, 0, k * 26 - 26), .006, 0, 4) for k in range(3)]

# ---------------------------------------------------------------- K_: Hof der Vierzehn, Marmor, Kerzen, Hausbanner
def saal(saat):
    """Saalwand: Sockel, glatte Marmorfläche zwischen zwei Halbsäulen, Fries aus stehenden Blättern."""
    leiste(.70, .40, .24, 0); quader(2.0, .34, 3.75, 'Marmor', M(0, .34, .38)); leiste(.56, .10, .24, 3.42); leiste(.78, .26, .18, 4.14)
    for x in (-1, 1): dreh([(.15, .38), (.11, .50), (.10, 3.0), (.16, 3.30), (.19, 3.44)], 8, 'Marmor', M(x * .995, .15, 0))
    [lanze(.56, .115, 'Marmor', M(-.80 + k * .32, .11, 3.54), .045, -.12, 4) for k in range(6)]
def K_WandA(): # Blendbogen mit Silberranke
    saal(1); bogen(.62, 1.6, 2.72, .055, 'Marmor', M(0, .14, .42), 6, 8); scheibe(.58, 1.58, 2.64, 'Quader', M(0, .155, .42), 8); [ranke([(s * .06, .12, .62), (s * .30, .12, 1.15), (s * .16, .12, 1.75), (s * .06, .12, 2.3)], .016, 'Silber', 6, .0, .22) for s in (-1, 1)]; lanze(.52, .07, 'Silber', M(0, .11, 2.30), .02, 0)
def leuchter(x, z, y=.12):
    rohr([(x, y, z), (x, y - .18, z - .10), (x, y - .30, z + .02)], .020, 'Silber', 5); [rohr([(x, y - .18, z - .09), (x + s * .16, y - .24, z - .12), (x + s * .24, y - .26, z + .02)], .014, 'Silber', 4) for s in (-1, 1)]; lanze(.42, .06, 'Silber', M(x, y - .02, z - .22), .012, 0, 4); [kerze(x + s * .24, y - .26 - .04 * (s == 0), z + .02, .17) for s in (-1, 0, 1)]
def K_WandB(): # Hausbanner zwischen den Halbsäulen
    saal(2); rohr([(-.58, -.02, 3.22), (0, -.05, 3.28), (.58, -.02, 3.22)], .028, 'Silber', 5); tuch(1.0, 2.35, 'Fahne', M(0, .0, 3.24), .08, 3, 1.4); ring(.21, 0, .014, 'Silber', 16, 4, M(0, -.14, 2.42, 0, 90)); [lanze(.30, .035, 'Silber', M(0, -.15, 2.42, 0, 0, k * 360 / 7), .008, 0, 4) for k in range(7)]; [dreh([(0, -.06), (.05, 0), (0, .10)], 6, 'Silber', M(s * .60, -.02, 3.22)) for s in (-1, 1)]
def K_WandNische(): # Nische mit Leuchter
    saal(3); bogen(.50, 1.4, 2.35, .06, 'Marmor', M(0, .13, .75), 6, 8); scheibe(.47, 1.38, 2.28, 'Quader', M(0, .15, .75), 8); leuchter(0, 1.72); quader(1.15, .30, .08, 'Marmor', M(0, .06, .67))
def K_WandBruch(): # hohes Fenster, hinter dem der Mond steht
    saal(4); scheibe(.58, 1.75, 2.75, 'Mondglas', M(0, .15, .48), 8); bogen(.62, 1.75, 2.85, .065, 'Marmor', M(0, .13, .48), 6, 8); [rohr([(x, .12, .5), (x * .9, .12, 2.1), (-x * .15, .12, 3.05)], .020, 'Silber', 4) for x in (-.30, .30)]; [rohr([(-.56, .12, z), (0, .12, z + .20), (.56, .12, z)], .014, 'Silber', 4) for z in (1.0, 1.7)]; [lanze(.50, .09, 'Silber', M(0, .11, 2.45, 0, 0, k * 34), .014, 0, 4) for k in (-1, 0, 1)]
def K_WandNiedrig(): # Bank mit Blattwangen
    leiste(.46, .16, .30, 0); quader(2.0, .40, .08, 'Marmor', M(0, .28, .44)); [lanze(.62, .17, 'Marmor', M(x, .28, .10, 90), .055, 0) for x in (-.96, -.32, .32, .96)]
def tafelboden(saat, felder, naht='Silber'):
    rnd.seed(saat); quader(2.02, 2.02, .06, 'Quader', M(0, 0, -.12)); [quader(w - .016, d - .016, .10, m, M(x, y, -.10 + rnd.uniform(-.002, .002))) for x, y, w, d, m in felder]
def K_BodenA(): tafelboden(1, [(-.5, -.5, 1, 1, 'Parkett'), (.5, .5, 1, 1, 'Parkett'), (.5, -.5, 1, 1, 'Parkett'), (-.5, .5, 1, 1, 'Parkett')])
def K_BodenB(): # Raute aus hellem Marmor
    tafelboden(2, [(x, y, 1, 1, 'Parkett') for x in (-.5, .5) for y in (-.5, .5)]); quader(.52, .52, .012, 'Marmor', M(0, 0, 0, 45)); quader(.20, .20, .016, 'Quader', M(0, 0, 0, 45))
def K_BodenC(): tafelboden(3, [(0, -.67, 2, .66, 'Parkett'), (-.5, .33, 1, 1.34, 'Parkett'), (.5, .33, 1, 1.34, 'Parkett')])
def K_BodenD(): tafelboden(4, [(x, y, 1, 1, 'Parkett') for x in (-.5, .5) for y in (-.5, .5)]); rnd.seed(34); [lanze(.13, .03, rnd.choice(('Asche', 'Laub')), M(rnd.uniform(-.8, .8), rnd.uniform(-.8, .8), .012, rnd.uniform(0, 360), -88), .004, .1, 3) for _ in range(9)]
def K_BodenSiegel(): # vierzehn Blätter für vierzehn Häuser
    for r, d, m in ((2.85, .07, 'Marmor'), (1.10, .05, 'Marmor'), (2.66, .022, 'Silber'), (1.24, .018, 'Silber')): ring(r, -.03, d, m, 56, 5)
    for k in range(14): lanze(1.32, .15, ('Marmor', 'Gold')[k % 2], M(0, 0, -.004, k * 360 / 14) @ M(0, 1.28, 0, 0, -90), .024, 0, 6)
def saeule(h, r=.27, mat='Marmor'):
    dreh([(r * 1.75, 0), (r * 1.75, .12), (r * 1.35, .20), (r * 1.30, .34), (r, .46), (r * .88, h * .55), (r * .92, h * .86)], 16, mat, None, .035, 8, .22)
def K_Pfeiler(): # Säule, die sich oben zu einem Blattkelch öffnet
    saeule(4.7); [lanze(1.0 if k % 2 else .78, .17, 'Marmor', M(0, 0, 3.86, k * 36) @ M(0, .22, 0, 0, -14), .035, .42) for k in range(10)]; dreh([(.24, 3.9), (.34, 4.42), (.56, 4.60), (.56, 4.74)], 14, 'Marmor'); ring(.30, 3.84, .035, 'Silber', 18, 5); ring(.33, .50, .028, 'Silber', 18, 5)
def schwan(m, g=1., mat='Marmor'):
    """Schwanenhals mit Kopf: das Zeichen der Kiele."""
    m = m @ M(s=g); P = [(0, .10, 0), (0, .02, .25), (0, .10, .52), (0, .06, .78), (0, -.10, .88), (0, -.24, .82)]; rohr([m @ p for p in weich(P)], lambda t: (.085 - .045 * min(1, t * 1.5) + .02 * max(0, t - .75) * 4 * (1 - t) * 4) * g, mat, 7); dreh([(.028, 0), (.020, .06), (0, .16)], 6, 'Gold', m @ M(0, -.23, .82, 0, 112))
def K_PfeilerBruch(): # Kandelaber: ein Baum aus Silber mit sieben Kerzen
    dreh([(.40, 0), (.40, .10), (.26, .18), (.12, .30), (.06, .42)], 12, 'Marmor'); rohr([(0, 0, .4), (.02, 0, 1.0), (0, 0, 1.72)], lambda t: .055 * (1.1 - .5 * t), 'Silber', 7)
    for k in range(6): a = k * pi / 3; z = 1.05 + .22 * (k % 2); R = .52 - .16 * (k % 2); rohr([(0, 0, z), (R * .6 * cos(a), R * .6 * sin(a), z - .06), (R * cos(a), R * sin(a), z + .26)], .020, 'Silber', 5); dreh([(.0, 0), (.06, .03), (.05, .04)], 7, 'Silber', M(R * cos(a), R * sin(a), z + .24)); kerze(R * cos(a), R * sin(a), z + .27, .20); lanze(.26, .05, 'Silber', M(R * .55 * cos(a), R * .55 * sin(a), z - .05, math.degrees(a) - 90) @ M(0, 0, 0, 0, -40), .008, .3, 4)
    kerze(0, 0, 1.72, .26, .034)
def K_Saeule(): # Bannersäule mit Schwan
    dreh([(.36, 0), (.36, .12), (.22, .22), (.13, .40), (.11, 2.55), (.20, 2.72), (.22, 2.80), (.0, 2.82)], 12, 'Marmor', None, .05, 6, .5); schwan(M(0, 0, 2.78), 1.05); [lanze(.62, .12, 'Silber', M(s * .07, .10, 2.86, 0, 24, s * 26), .016, .2) for s in (-1, 1)]; rohr([(-.40, -.14, 2.40), (.40, -.14, 2.40)], .020, 'Silber', 5); tuch(.62, 1.5, 'Goldtuch', M(0, -.11, 2.40), .14, 2, 2.2)
def K_Feuerbecken(): # Schale auf einem schlanken Kelch
    schale(1.12, .42, 'Silber', 18); dreh([(.32, 0), (.32, .06), (.12, .16), (.07, .45), (.10, .62), (.06, .74), (.12, .88)], 12, 'Marmor'); [lanze(.40, .10, 'Silber', M(0, 0, .82, k * 60) @ M(0, .20, 0, 0, -38), .010, .15, 4) for k in range(6)]
    for k in range(7): fels(rnd.uniform(.07, .11), 'Glut', M(.17 * cos(k * 2.4) * (k > 0), .17 * sin(k * 2.4) * (k > 0), 1.04), 1, .4, k)
def K_Bogentor(): # Marmorbogen mit zurückgerafften Vorhängen
    for s in (-1, 1): dreh([(.42, 0), (.42, .14), (.30, .26), (.22, .42), (.19, 2.3), (.30, 2.56)], 12, 'Marmor', M(s * 2.12, 0, 0)); rohr([(s * 1.98, -.05, 3.6), (s * 1.90, -.12, 2.7), (s * 2.02, -.16, 1.75), (s * 1.98, -.14, .9), (s * 1.92, -.12, .1)], lambda t: .15 - .11 * math.exp(-((t - .52) / .10) ** 2) + .05 * t, 'Fahne', 8); ring(.075, 0, .022, 'Silber', 10, 4, M(s * 2.02, -.16, 1.72))
    for r, y, m in ((.18, 0, 'Marmor'), (.06, -.20, 'Silber'), (.06, .20, 'Silber')): rohr([(x, y, z + .3) for x, z in spitzbogen(2.05, 2.3, 4.45, 12)], r, m, 7)
    [lanze(1.0 - abs(k) * .16, .15, 'Marmor', M(0, -.02, 4.62, 0, 0, k * 27), .035, 0) for k in (-2, -1, 0, 1, 2)]; lanze(.62, .09, 'Silber', M(0, -.10, 4.70), .02, 0)
def K_Siegeltuer(): fluegeltuer('Schiffsholz', 'Silber', 'Gold')
def K_Siegelring(): # Schwanenbug über dem leeren Thron, an den Seiten die Banner der vierzehn Häuser
    [dreh([(3.9 - k * .55, k * .18), (3.9 - k * .55, k * .18 + .15), (3.86 - k * .55, k * .18 + .18)], 28, 'Marmor', M(0, .55, 0, 0, 0, 0, (1, .52, 1))) for k in range(3)]
    # der leere Thron: drei Blätter als Lehne
    stein(1.05, .85, .46, 'Marmor', M(0, .62, .52), .04, .002); [lanze(L, b, 'Marmor', M(x, 1.05, .80, 0, -5, w), .07, .04, 8) for L, b, x, w in ((1.95, .30, 0, 0), (1.45, .22, -.30, -13), (1.45, .22, .30, 13))]; [rohr([(s * .50, 1.0, 1.22), (s * .54, .55, 1.26), (s * .50, .22, 1.16), (s * .52, .20, .55)], .055, 'Silber', 6) for s in (-1, 1)]; stein(.86, .70, .07, 'Fahne', M(0, .60, .98), .03, .002)
    # Rumpf: Planken von der Rückwand nach vorn, oben offen, vorn spitz
    n, q = 9, 6; bm = bmesh.new(); Pk = lambda s, t, u: Vector((s * 1.55 * cos(t * pi / 2) ** .72 * sin((.12 + .88 * u) * pi / 2) ** .8, 2.45 - 3.0 * t - .35 * u * t, 3.15 + .55 * t ** 2 + (1.25 + .75 * t ** 2) * u)); G = {}
    for s in (-1, 1):
        for i in range(n + 1):
            for j in range(q + 1): G[s, i, j] = bm.verts.new(Pk(s, i / n, j / q))
        for i in range(n):
            for j in range(q): bm.faces.new((G[s, i, j], G[s, i + 1, j], G[s, i + 1, j + 1], G[s, i, j + 1]))
    for i in range(n): bm.faces.new((G[-1, i, 0], G[1, i, 0], G[1, i + 1, 0], G[-1, i + 1, 0])); bm.faces.new((G[-1, i, 5], G[1, i, 5], G[1, i + 1, 5], G[-1, i + 1, 5]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ab(bm, 'Schiffsholz', None, True)
    for s in (-1, 1): [rohr([Pk(s, i / 12, u) + Vector((s * .02, 0, 0)) for i in range(13)], r, m, 5) for u, r, m in ((1, .065, 'Silber'), (.80, .025, 'Eiche'), (.55, .025, 'Eiche'), (.30, .025, 'Eiche'))]; [lanze(L, .20, 'Silber', M(s * (.30 + .13 * k), -.45 + .26 * k, 4.55 - .10 * k, 0, -44 - k * 5, s * (16 + 6 * k)), .035, -.22, 7) for k, L in enumerate((2.3, 2.15, 1.95, 1.7, 1.4))]
    rohr(weich([(0, 2.45, 3.12), (0, 1.0, 3.10), (0, 0, 3.32), (0, -.55, 3.75), (0, -.98, 4.35), (0, -1.02, 4.85), (0, -.72, 5.35), (0, -.42, 5.85), (0, -.40, 6.35), (0, -.66, 6.75), (0, -1.02, 6.78), (0, -1.30, 6.58)]), lambda t: .085 + .15 * math.exp(-((t - .40) / .16) ** 2) + .045 * math.exp(-((t - .92) / .05) ** 2), 'Marmor', 10); dreh([(.085, 0), (.062, .12), (.022, .30), (0, .34)], 7, 'Gold', M(0, -1.27, 6.60, 0, 128)); [lanze(.55, .07, 'Silber', M(0, -.80 + k * .12, 6.86 - k * .05, 0, -58 - k * 12), .012, -.15, 4) for k in range(3)]; [dreh([(0, -.03), (.03, 0), (0, .03)], 6, 'Kristall', M(s * .115, -1.06, 6.80)) for s in (-1, 1)]; ring(.24, 0, .03, 'Gold', 16, 5, M(0, -.72, 5.34, 0, -30))
    for s in (-1, 1): dreh([(.34, 0), (.34, .14), (.22, .28), (.17, .5), (.15, 2.9), (.34, 3.55)], 12, 'Marmor', M(s * 1.35, 1.75, .30)); [lanze(.8, .14, 'Marmor', M(s * 1.35, 1.75, 2.95, k * 72) @ M(0, .14, 0, 0, -18), .03, .35) for k in range(5)]
    # sieben Banner je Seite, im Bogen gestellt
    for s in (-1, 1):
        for k in range(7): x = s * (1.95 + .33 * k); y = 2.25 - .06 * k * k; h = 4.6 - .22 * k; rohr([(x, y, 0), (x, y, h)], .026, 'Silber', 5); lanze(.30, .05, 'Silber', M(x, y, h), .014, 0, 4); quader(.30, .012, h - 1.7, tuchfarbe(k + (s > 0) * 2), M(x, y - .05, 1.55, s * 12)); lanze(.34, .15, tuchfarbe(k + (s > 0) * 2), M(x, y - .05, 1.56, s * 12, 0, 180), .006, 0, 4); lanze(.34, .05, 'Silber', M(x, y - .068, h - 1.1, s * 12), .006, 0, 4)
def K_Glutschrein(): # drei Schwäne tragen die Schale
    for r, h, z in ((1.02, .14, 0), (.74, .14, .14)): dreh([(r, z), (r, z + h - .03), (r - .03, z + h)], 24, 'Marmor')
    dreh([(.34, .28), (.20, .42), (.13, .8), (.15, 1.2), (.10, 1.46)], 12, 'Marmor', None, .06, 6, .6); dreh([(.10, 1.44), (.34, 1.50), (.50, 1.68), (.52, 1.76), (.46, 1.76), (.30, 1.60), (0, 1.57)], 20, 'Silber')
    for k in range(3): w = k * 120; schwan(M(0, 0, .30, w) @ M(0, -.42, 0), 1.38); [lanze(.80, .15, 'Silber', M(0, 0, .42, w) @ M(s * .09, -.28, 0, 0, 10, s * 24), .02, .14) for s in (-1, 1)]; dreh([(0, 0), (.055, .02), (.04, .10), (0, .16)], 5, 'Kristall', M(.62 * cos(radians(w + 30)), .62 * sin(radians(w + 30)), .28))
    [lanze(.46, .12, 'Silber', M(0, 0, 1.52, k * 45 + 10) @ M(0, .40, 0, 0, -28), .012, .1, 4) for k in range(8)]
def K_Kokon(): # Prunkvase mit Zweigen
    dreh([(.20, 0), (.20, .06), (.12, .12), (.26, .42), (.30, .66), (.17, .90), (.13, 1.0), (.20, 1.10), (.15, 1.08)], 14, 'Quader', None, .03, 7, .5); ring(.29, .66, .018, 'Silber', 16, 4); [ranke([(0, 0, 1.0), (.10 * cos(a), .10 * sin(a), 1.35), (.34 * cos(a), .34 * sin(a), 1.72)], .012, 'Laub', 6, .3, .22) for a in (.3, 1.6, 2.8, 4.0, 5.2)]
def K_Netz(): # drei kleine Hausbanner an einer Stange, Wandhöhe
    rohr([(-.84, -.03, .74), (0, -.06, .78), (.84, -.03, .74)], .020, 'Silber', 5)
    for k, x in enumerate((-.55, 0, .55)): quader(.40, .014, .95, tuchfarbe((0, 3, 2)[k]), M(x, -.07, -.20)); lanze(.36, .20, tuchfarbe((0, 3, 2)[k]), M(x, -.07, -.18, 0, 0, 180), .007, 0, 4); lanze(.50, .055, 'Silber', M(x, -.085, .05), .006, 0, 4)
def K_Gras(): # Kerzen auf dem Boden, Wachs
    [kerze(x, y, 0, h, .034) for x, y, h in ((0, 0, .26), (.12, .07, .16), (-.10, .09, .20), (.05, -.13, .11))]; dreh([(.20, 0), (.17, .012), (0, .014)], 8, 'Asche')
def K_Schutt(): # umgestoßener Sessel, verschüttete Schale
    m = M(.0, .1, .32, 25, 96); quader(.58, .54, .09, 'Eiche', m); quader(.52, .48, .06, 'Banner', m @ M(0, 0, .09)); [lanze(.95, .17, 'Eiche', m @ M(x, .26, .02, 0, -6, w), .03, .05, 5) for x, w in ((0, 0), (-.18, -9), (.18, 9))]; [rohr([m @ Vector((x * .25, y * .22, 0)), m @ Vector((x * .30, y * .28, -.44))], .030, 'Eiche', 5) for x in (-1, 1) for y in (-1, 1)]
    dreh([(.05, 0), (.20, .06), (.26, .15), (.24, .15), (.0, .05)], 12, 'Silber', M(-.55, -.42, .10, 0, 118)); [fels(.055, 'Gold', M(-.45 + rnd.uniform(-.25, .25), -.65 + rnd.uniform(-.2, .2), .045), 1, .05, k) for k in range(5)]
def K_Grab(): # Ratstisch mit Karte, Leuchter und einem Messer darin
    stein(.95, 1.75, .09, 'Eiche', M(0, 0, .80), .03, .002); [lanze(.80, .26, 'Schiffsholz', M(0, y, .02), .06, 0, 6) for y in (-.58, .58)]; quader(.90, .12, .10, 'Eiche', M(0, 0, .30, 90)); quader(.62, .85, .006, 'Asche', M(.02, -.12, .892, 7)); [quader(.10, .10, .02, m, M(x, y, .90, 20)) for x, y, m in ((.1, -.3, 'Banner'), (-.15, .0, 'Fahne'), (.18, .12, 'Gruentuch'))]
    kerze(-.25, .62, .89, .24, .032); kerze(-.12, .70, .89, .15, .032); lanze(.26, .024, 'Silber', M(.16, -.02, 1.12, 20, 0, 172), .006, 0, 3); rohr([(.155, -.02, 1.12), (.14, -.02, 1.24)], .016, 'Leder', 5); dreh([(.05, 0), (.012, .02), (.012, .09), (.055, .16), (.05, .22), (.04, .2)], 8, 'Silber', M(.30, .55, .89))

def szene(v, T):
    """Stellt einen Raum wie Hallen.cs: ferne Wände im Norden und Osten, Siegelring, Licht der Halle. Nur zur Ansicht."""
    s = bpy.context.scene; r = random.Random(5); stadt = v == 'M_'
    for o in T.values(): o.location = (0, 0, -60)
    def S(n, x, y, rz=0, g=1., z=0):
        if n not in T: return
        o = T[n].copy(); o.location = (x, y, z); o.rotation_euler = (0, 0, radians(rz)); o.scale = (g, g, g); s.collection.objects.link(o)
    def L(x, y, z, c, e, art='POINT', dreh=None, gross=.25):
        l = bpy.data.objects.new('L', bpy.data.lights.new('L', art)); l.data.energy = e; l.data.color = c; l.location = (x, y, z); s.collection.objects.link(l)
        if art == 'SUN': l.rotation_euler = [radians(w) for w in dreh]
        else: l.data.shadow_soft_size = gross
    n = 9; waende = ('WandA', 'WandA', 'WandB', 'WandNische', 'WandBruch')
    for i in range(n):
        for j in range(n): S(r.choice(('BodenA', 'BodenA', 'BodenB', 'BodenC', 'BodenD')), i * 2 + 1, j * 2 + 1)
        S(waende[(i * 3 + 1) % 5], i * 2 + 1, n * 2 + (0 if not 2 < i < 6 else 60)); S(waende[(i * 2) % 5], n * 2, i * 2 + 1, -90)
    S('Siegelring', 9, 18.3 if stadt else 17.0); S('Pfeiler', 17.2, 17.2); S('BodenSiegel', 9, 8); S('Glutschrein', 9, 8); S('Saeule', 1.4, 16.8); S('Pfeiler', 4, 4); S('PfeilerBruch', 14, 4); S('Saeule', 14, 12, 40); S('Grab', 15.6, 8, 0 if stadt else 20); S('Kokon', 16.6, 13.5); S('Schutt', 4.5, 9.5, 30); S('Feuerbecken', 3, 14); S('Feuerbecken', 15.5, 2.5); S('Banner', 12, 13)
    for k in range(5): S('Gras', r.uniform(1, 17), r.uniform(1, 17), k * 60)
    S('Netz', 17.4, 5, -90, 1, 2.9)
    if stadt: S('Haus', 2.5, 19.5); S('HausB', 15, 19.5); S('Haus', 19.5, 4, -90); S('HausB', 19.5, 10, -90); S('Haus', 19.5, 15, -90)
    for x, y in ((3, 14), (15.5, 2.5), (9, 8)): L(x, y, 2.2, (1, .62, .32), 420)
    L(9, 14, 3.6, (1, .6, .34) if stadt else (1, .72, .45), 500); L(16, 13, 3, (1, .6, .3), 200); L(0, 0, 0, (.5, .65, 1) if stadt else (.6, .72, 1), 1.1, 'SUN', (48, 0, 30))
    for m in bpy.data.materials:
        if m.name in ('Fenster', 'Glut', 'Kristall', 'Mondglas'): b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = b.inputs['Base Color'].default_value; b.inputs['Emission Strength'].default_value = 2.2 if m.name in ('Fenster', 'Glut') else .5
    cam = bpy.data.objects.new('K', bpy.data.cameras.new('K')); s.collection.objects.link(cam); cam.data.lens = 42; s.camera = cam; z = Vector((10.5, 11.5, 1.2)); cam.location = z + Vector((-.55, -.78, .98)).normalized() * 27; cam.rotation_euler = (z - cam.location).to_track_quat('-Z', 'Y').to_euler()
    s.world = bpy.data.worlds.new('W'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.010, .014, .028, 1) if stadt else (.02, .02, .03, 1); s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = 1500, 950; s.render.filepath = f'/tmp/messer_szene_{v}.png'; bpy.ops.render.render(write_still=True)

TEILE = [f for n, f in list(globals().items()) if n.startswith(('M_', 'K_')) and callable(f)]
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; nur = [a for a in arg if a not in ('Bild', 'Szene')]; H.neu(); fertig = []
    for i, f in enumerate(TEILE):
        if nur and not any(f.__name__.startswith(a) for a in nur): continue
        rnd.seed(i); f(); o = H.fuege(f.__name__); fertig.append(o)
        for q in o.data.polygons: q.use_smooth = True
        o.data.set_sharp_from_angle(angle=radians(44))
    for o in fertig: print('##', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(x, 2) for x in o.dimensions], [m.name for m in o.data.materials])
    if 'Szene' in arg: szene(nur[0], {o.name[2:]: o for o in fertig})
    elif 'Bild' in arg:
        s = bpy.context.scene; n = 7
        for i, o in enumerate(fertig): o.location = ((i % n) * 4.6 if 'ring' not in o.name else 32.5, -(i // n) * 5.6 if 'ring' not in o.name else -5.6, 0)
        if len(fertig) == 1: fertig[0].location = (16, -5, 0)
        cam = bpy.data.objects.new('K', bpy.data.cameras.new('K')); s.collection.objects.link(cam); cam.data.lens = 40; s.camera = cam
        ziel = Vector((16.2, -6.5, 1.6)) if len(fertig) > 1 else Vector((16, -5, fertig[0].dimensions.z * .48)); weit = 41 if len(fertig) > 1 else max(fertig[0].dimensions) * 1.75 + .8; cam.location = ziel + Vector((.12 if len(fertig) > 1 else .45, -1, .62 if len(fertig) > 1 else .42)).normalized() * weit; cam.rotation_euler = (ziel - cam.location).to_track_quat('-Z', 'Y').to_euler()
        for e, r, c in ((3.4, (50, 0, 35), (1, .88, .70)), (1.4, (60, 0, -120), (.6, .75, 1))): l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'SUN')); l.data.energy = e; l.data.color = c; l.rotation_euler = [radians(x) for x in r]; s.collection.objects.link(l)
        s.world = bpy.data.worlds.new('W'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.16, .18, .21, 1); s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = (1900, 1000) if len(fertig) > 1 else (1000, 800); s.render.filepath = f"/tmp/messer_{nur[0] if nur else 'alles'}.png"; bpy.ops.render.render(write_still=True)
    else:
        for o in fertig:
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.transform(Matrix.Rotation(pi, 4, 'Z'))
            bpy.ops.export_scene.fbx(filepath=H.OUT + o.name + '.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
