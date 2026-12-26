"""Bausätze für Akt IV: B_ die Stollen im Lornoron (Jahr 98), T_ die Waldfeste Taurosto (Jahr 100).
Gleiche Maße und Namen wie hallen.py: Hallen.cs tauscht die Teile nach Gebiet aus.
blender -b --factory-startup -P frevel.py [-- Bild]   (Bild: Vorschau nach /tmp/frevel.png)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hallen as H, ufer as U, feste as F
from hallen import *
from ufer import brocken, halme, farn, blattwolke
from feste import platte, brocke, tuch, fass, pfahl
H.MATS.update({'Bergfels': (.16, .13, .11), 'Stollenboden': (.15, .12, .09), 'Waldboden': (.11, .11, .06), 'Gold': (.85, .58, .16)})
TAUSCH = {}

# ---------------------------------------------------------------- B_: Fels, Stempel, Erz, Lampen
def berg(saat, hoch=1., offen=False):
    """Stollenwand: große kantige Brocken, nach oben überhängend."""
    rnd.seed(saat)
    for x, z, r, t in ((-.72, .45, .92, .60), (.58, .50, 1.0, .66), (-.12, 1.75, 1.08, .78), (.86, 2.05, .92, .82), (-.95, 2.35, .90, .86), (.12, 3.25, 1.0, .80)):
        if offen and z > 1.9 and x > -.5: continue
        brocken(r * rnd.uniform(.94, 1.08), M(x + rnd.uniform(-.1, .1), t + rnd.uniform(-.06, .08), z * hoch, rnd.uniform(0, 360)), 'Bergfels', saat * 10 + int(z * 7 + x * 3), 1.15, 3, .35)
    for k in range(5): brocken(rnd.uniform(.08, .24), M(rnd.uniform(-.95, .95), rnd.uniform(-.25, .05), .03, rnd.uniform(0, 360)), 'Bergfels', saat + k, .8, 2)
def stempel(x, y, h, r=.13, neig=0.):
    """Grubenstempel: grob behauener Stamm mit Keil und Eisenband."""
    rohr([(x, y, -.1), (x + neig * .5, y, h * .5), (x + neig, y, h)], lambda t: r * (1.12 - .16 * t + .04 * sin(t * 17 + x)), 'Eiche', 8); stein(r * 3.2, r * 2.8, .10, 'Eiche', M(x + neig, y, h - .02, rnd.uniform(-8, 8)), .015, .006)
    for z in (.35, h - .28): dreh([(r * 1.16, 0), (r * 1.16, .07)], 10, 'Eisen', M(x + neig * z / h, y, z))
def kappe(x0, x1, y, z, r=.14): rohr([(x0, y, z), ((x0 + x1) / 2, y, z - .05), (x1, y, z + .02)], lambda t: r * (1 + .05 * sin(t * 23)), 'Eiche', 8)
def lampe(x, y, z, g=1.):
    """Grubenlampe: Eisenkorb mit Glut."""
    m = M(x, y, z, 0, 0, 0, g); dreh([(.0, -.02), (.09, 0), (.11, .03), (.09, .05)], 10, 'Eisen', m); dreh([(.055, .05), (.075, .12), (.05, .22), (0, .26)], 8, 'Glut', m); dreh([(.11, .28), (.08, .33), (.02, .38), (0, .40)], 10, 'Eisen', m)
    for k in range(4): a = k * pi / 2 + .4; rohr([m @ Vector((.10 * cos(a), .10 * sin(a), .03)), m @ Vector((.12 * cos(a), .12 * sin(a), .16)), m @ Vector((.10 * cos(a), .10 * sin(a), .29))], .010 * g, 'Eisen', 4)
    rohr([m @ Vector((0, 0, .38)), m @ Vector((.03, 0, .46)), m @ Vector((0, 0, .52))], .010 * g, 'Eisen', 4)
def ader(saat, n, mat='Gold'):
    rnd.seed(saat + 500); a = Vector((-.8, -.18, .5)); b = Vector((.7, -.12, 2.7))
    for k in range(n): t = k / n; p = a.lerp(b, t) + Vector((.22 * sin(t * 11), rnd.uniform(-.08, .06), .10 * sin(t * 17))); fels(rnd.uniform(.05, .13), mat, M(*p, rnd.uniform(0, 360), rnd.uniform(-40, 40), 0, (1, .6, 1.5)), 1, .6, k)
def B_WandA(): berg(1); stempel(-.78, -.20, 3.25, .14, .05); stempel(.80, -.18, 3.25, .13, -.04); kappe(-1.05, 1.05, -.19, 3.36, .15); [rohr([(x, -.05, 3.52), (x + .02, .9, 3.6)], .06, 'Eiche', 6) for x in (-.6, -.2, .25, .65)]
def B_WandB(): berg(2, 1.04); ader(2, 34)
def B_WandNische(): # ausgehauene Nische mit Grubenlampe, Kreidestriche für die Tage
    berg(3); stein(.9, .34, .12, 'Eiche', M(0, -.16, 1.28), .02, .008); [rohr([(s * .34, -.05, .85), (s * .34, -.28, 1.26)], .035, 'Eiche', 5) for s in (-1, 1)]; lampe(-.12, -.22, 1.40, 1.35); rohr([(.18, -.24, 1.40), (.20, -.22, 1.62)], .035, 'Leder', 7)
    for k in range(9): rohr([(-.42 + k * .085, -.46, .42), (-.40 + k * .085, -.46, .62)], .008, 'Kokon', 4)
def B_WandBruch(): # eingebrochener Querschlag: gesplittertes Holz, Geröll
    berg(4, 1, True); rnd.seed(404); rohr([(-.6, -.15, .1), (-.1, .0, 1.3), (.35, .25, 2.2)], lambda t: .14 - .03 * t, 'Eiche', 8); rohr([(.75, -.1, .1), (.3, .1, 1.2), (.05, .1, 1.75)], lambda t: .13 * (1 - .75 * max(0, t - .7) / .3), 'Eiche', 8)
    for k in range(9): brocken(rnd.uniform(.14, .36), M(rnd.uniform(-.85, .85), rnd.uniform(-.55, .1), rnd.uniform(.05, .45), rnd.uniform(0, 360)), 'Bergfels', 60 + k, .85, 2)
    for k in range(2): brocken(.75, M(.2 + k * .5, 1.2, 1.5 + k * .9), 'Bergfels', 80 + k, 1, 3)
def B_WandNiedrig():
    rnd.seed(5)
    for x, r in ((-.70, .42), (.05, .48), (.76, .40)): brocken(r, M(x, .42, .04, rnd.uniform(0, 360)), 'Bergfels', 120 + int(x * 9), .72, 3)
    rohr([(-.95, .18, .30), (.0, .16, .34), (.95, .2, .30)], .05, 'Eiche', 6)
def B_BodenA(): platte(11, 'Stollenboden', .08)
def B_BodenB(): platte(12, 'Stollenboden', .08); brocke(5, .03, .09, ('Bergfels',))
def B_BodenC(): platte(13, 'Stollenboden', .08)
def B_BodenD(): # Gleis mit Schwellen
    platte(14, 'Stollenboden', .05); rnd.seed(14)
    for y in (-.8, -.3, .2, .7): stein(1.35, .17, .09, 'Eiche', M(rnd.uniform(-.03, .03), y, .0, rnd.uniform(-4, 4)), .015, .008)
    for s in (-1, 1): stein(.055, 2.0, .10, 'Eisen', M(s * .42, 0, .085), .008, 0)
def B_BodenSiegel(): # Steinkreis der Goblins, mit Goldstaub nachgezogen
    rnd.seed(15); [brocken(rnd.uniform(.10, .19), M(2.4 * cos(a), 2.4 * sin(a), .02, rnd.uniform(0, 360)), 'Bergfels', k, .7, 2, 0) for k in range(22) for a in [k * 2 * pi / 22 + rnd.uniform(-.05, .05)]]
    for k in range(5): a = k * 2 * pi / 5; rohr([(r * cos(a + .5 * sin(r * 1.7)), r * sin(a + .5 * sin(r * 1.7)), .035) for r in [1.35 + i * .12 for i in range(8)]], .022, 'Gold', 5)
def basalt(h, saat, n=7):
    rnd.seed(saat)
    for k in range(n):
        a = k * 2.4; r = .30 * (k / n) ** .5 * 1.5; hh = h * rnd.uniform(.72, 1.0) if k else h; R = rnd.uniform(.17, .23)
        dreh([(R * 1.08, 0), (R, .4), (R * .98, hh * .5), (R * 1.02, hh - .04), (R * .8, hh)], 6, 'Bergfels', M(r * cos(a), r * sin(a), 0, rnd.uniform(0, 60), rnd.uniform(-2, 2), rnd.uniform(-2, 2)))
def B_Pfeiler(): basalt(4.3, 16); [brocken(rnd.uniform(.16, .3), M(.62 * cos(a), .62 * sin(a), .04, 0), 'Bergfels', int(a * 9), .7, 2) for a in (.3, 1.9, 3.3, 4.9)]
def B_PfeilerBruch(): basalt(1.5, 17); rnd.seed(171); [dreh([(.19, 0), (.18, .5), (.19, 1.0)], 6, 'Bergfels', M(x, y, .16, w, 88, 0)) for x, y, w in ((.75, -.2, 20), (-.5, -.75, 100))]; brocke(6, .06, .16, ('Bergfels',))
def B_Saeule(): # Stempel mit Kopfholz und Lampe
    rnd.seed(18); stempel(0, 0, 3.0, .17); kappe(-.75, .75, 0, 3.12, .13); [rohr([(s * .12, 0, 2.35), (s * .6, 0, 2.98)], .055, 'Eiche', 6) for s in (-1, 1)]; rohr([(.0, -.12, 2.1), (.02, -.36, 2.16), (.02, -.42, 2.08)], .02, 'Eisen', 5); lampe(.02, -.42, 1.55, 1.2)
def B_Feuerbecken(): # Glutkorb aus Bandeisen
    rnd.seed(19)
    for k in range(7): a = k * 2 * pi / 7; rohr([(.18 * cos(a), .18 * sin(a), .04), (.36 * cos(a), .36 * sin(a), .16), (.42 * cos(a), .42 * sin(a), .42), (.40 * cos(a), .40 * sin(a), .52)], .020, 'Eisen', 5)
    for r, z in ((.37, .18), (.43, .40)): rohr([(r * cos(a), r * sin(a), z) for a in [i / 24 * 2 * pi for i in range(25)]], .020, 'Eisen', 5)
    for k in range(14): fels(rnd.uniform(.07, .13), 'Glut' if k % 3 else 'Kohle', M(rnd.uniform(-.22, .22), rnd.uniform(-.22, .22), rnd.uniform(.12, .30)), 2, .4, k)
def B_Bogentor(): # Türstock: zwei schwere Stempel, Kappe, Streben
    rnd.seed(20)
    for s in (-1, 1): stempel(s * 2.15, 0, 3.5, .21, -s * .10); rohr([(s * 2.0, 0, 2.45), (s * 1.25, 0, 3.52)], .10, 'Eiche', 7); brocken(.42, M(s * 2.45, .1, .05), 'Bergfels', 200 + s, .9, 3)
    kappe(-2.55, 2.55, 0, 3.68, .23); [stein(.26, 1.5, .10, 'Eiche', M(x, 0, 3.88, rnd.uniform(-5, 5)), .02, .01) for x in (-1.9, -1.4, -.9, -.4, .15, .65, 1.15, 1.65)]; lampe(-1.1, -.30, 2.95, 1.2); lampe(1.1, -.30, 2.95, 1.2)
def B_Kokon(): # Erzsäcke und ein Korb
    rnd.seed(21); [brocken(r, M(x, y, r * .62, k * 70), 'Leder', k + 30, .85, 3, 0) for k, (x, y, r) in enumerate(((-.3, .05, .33), (.30, .14, .30), (.02, -.34, .25)))]; dreh([(.17, 0), (.26, .30), (.28, .34), (.24, .34), (.2, .28), (0, .26)], 14, 'Seil', M(.05, .12, .40))
    for k in range(9): fels(rnd.uniform(.05, .10), 'Gold' if k % 3 == 0 else 'Bergfels', M(.05 + rnd.uniform(-.14, .14), .12 + rnd.uniform(-.14, .14), .72), 1, .5, k)
def B_Netz(): rohr([(-.95, .0, .7), (-.3, -.05, .42), (.3, -.05, .42), (.95, .0, .7)], .024, 'Seil', 6); lampe(-.32, -.06, -.12, 1.15); [rohr([(x, -.05, .45), (x + .02, -.05, .45 - L)], .014, 'Seil', 5) for x, L in ((.35, .6), (.42, .35))]; rohr([(.35, -.05, -.15), (.24, -.05, -.28), (.42, -.05, -.34)], .022, 'Eisen', 6)
def B_Gras(): brocke(7, .03, .11, ('Bergfels', 'Bergfels', 'Gold'))
def B_Haken(): # Spitzhacke, lehnt an Wänden
    rohr([(0, 0, 0), (.02, .02, .95)], .022, 'Eiche', 6); rohr([(-.34, .02, .82), (0, .02, .97), (.34, .02, .84)], lambda t: .030 * (.25 + sin(t * pi)), 'Eisen', 6)

# ---------------------------------------------------------------- T_: Waldfeste Taurosto, dunkles Holz, Eisendorn, rote Tücher
def dorn(L, r, mx): dreh([(r * 1.25, 0), (r * 1.3, .03), (r, .05), (r * .72, L * .5), (.004, L)], 6, 'Eisen', mx)
def palisade(saat, h=3.3, dichte=8):
    """Behauene Stämme in einer Reihe, jeder mit einer Blattspitze aus Eisen, Sockel aus Moosfels."""
    rnd.seed(saat)
    for k in range(dichte):
        x = -1 + (k + .5) * 2 / dichte; q = h * (1 + .05 * sin(k * 2.1 + saat)) + (.22 if k % 4 == 1 else 0); rohr([(x, .34, -.1), (x + rnd.uniform(-.02, .02), .33, q * .5), (x, .34, q)], lambda t: .142 * (1.05 - .1 * t + .03 * sin(t * 19 + k)), 'Eiche', 8); blatt(.42, .085, 'Eisen', M(x, .34, q - .05), .022, .0)
    for z in (.95, 2.35): stein(2.02, .10, .20, 'Schiffsholz', M(0, .15, z), .02, .006); [dreh([(.05, 0), (.05, .02), (.02, .05)], 8, 'Eisen', M(x, .10, z + .10, 0, 90)) for x in (-.75, -.25, .25, .75)]
    for x, r in ((-.75, .30), (.0, .34), (.72, .30)): brocken(r, M(x, .20, .02, rnd.uniform(0, 360)), 'Moosfels', saat * 7 + int(x * 9), .7, 3)
def T_WandA(): palisade(1); farn(-.4, -.10, .05, .5, 6)
def T_WandB(): # Dornen nach außen und innen: Haus Morcáno traut niemandem
    palisade(2); [dorn(.62, .040, M(x, .20, z, 0, 62 + rnd.uniform(-8, 8))) for z, xs in ((1.55, (-.8, -.4, 0, .4, .8)), (2.75, (-.6, -.2, .2, .6))) for x in xs]
def laterne(m):
    """Elbische Laterne: Blätter aus Eisen um warmes Glas."""
    dreh([(.0, 0), (.09, .04), (.115, .14), (.10, .27), (.04, .36), (0, .38)], 7, 'Fenster', m); [blatt(.46, .055, 'Eisen', m @ M(0, 0, -.04, k * 360 / 7) @ M(0, .10, 0, 0, 4), .008, -.12) for k in range(7)]; dreh([(.10, -.05), (.12, -.02), (.05, .0)], 10, 'Eisen', m); dreh([(.10, .36), (.06, .42), (.0, .52)], 7, 'Eisen', m)
def T_WandNische():
    palisade(3); rohr([(0, .12, 2.5), (0, -.22, 2.62), (0, -.36, 2.50)], .028, 'Eisen', 6); rohr([(0, .12, 2.05), (0, -.10, 2.35), (0, -.24, 2.60)], .018, 'Eisen', 5); rohr([(0, -.36, 2.50), (0, -.36, 2.36)], .010, 'Eisen', 4); laterne(M(0, -.36, 1.84, 0, 0, 0, 1.05))
def T_WandBruch(): # Tuch in Hausfarben über der Palisade
    palisade(4, 3.1); rohr([(-.62, .08, 2.95), (0, .06, 3.0), (.62, .08, 2.95)], .030, 'Eisen', 6); tuch(1.0, 2.1, 'Banner', M(0, .06, 2.95), .16, 3, 3.1); dreh([(.0, -.012), (.17, -.012), (.17, .012), (0, .012)], 5, 'Eisen', M(0, -.10, 2.15, 0, 90)); [blatt(.28, .035, 'Silber', M(0, -.12, 2.15) @ M(0, 0, 0, 0, 0, k * 72), .010, 0) for k in range(5)]
def T_WandNiedrig():
    rnd.seed(45); stein(2.0, .16, .16, 'Schiffsholz', M(0, .30, .42), .02, .008); [stein(.18, .18, .72, 'Eiche', M(x, .32, 0), .02, .008) for x in (-.8, 0, .8)]; [blatt(.24, .06, 'Eisen', M(x, .32, .70), .016, 0) for x in (-.8, 0, .8)]
    for x in (-.45, .4): brocken(.30, M(x, .46, .02, rnd.uniform(0, 360)), 'Moosfels', 70 + int(x * 9), .7, 3)
    halme(18, .5, .25, .5, .014, 'Farn', M(.0, .5, 0), .35)
def T_BodenA(): platte(21, 'Waldboden', .08)
def T_BodenB(): platte(22, 'Waldboden', .08); halme(26, .8, .10, .28, .010, 'Farn', None, .5)
def T_BodenC(): platte(23, 'Waldboden', .08)
def T_BodenD(): # Bohlen über dem Schlamm
    platte(24, 'Waldboden', .05); rnd.seed(24); [stein(.30, 1.9 * rnd.uniform(.85, 1), .07, 'Schiffsholz', M(-.80 + k * .325, rnd.uniform(-.05, .05), .015, rnd.uniform(-3, 3)), .015, .008) for k in range(6)]
def T_BodenSiegel(): # Bohlenrund mit eingelegtem Eisenstern
    rnd.seed(25)
    for k in range(20): a = k * pi / 10; stein(.66, 1.05, .08, 'Schiffsholz', M(2.05 * cos(a), 2.05 * sin(a), -.02, math.degrees(a) - 90), .02, .008)
    for r in (1.5, 2.6): rohr([(r * cos(a), r * sin(a), .06) for a in [i / 64 * 2 * pi for i in range(65)]], .030, 'Eisen', 6)
    for k in range(10): a = k * 36; blatt(1.0, .10, 'Eisen', M(0, 0, .07, a) @ M(0, 1.52, 0, 0, -90), .010, 0)
def T_Pfeiler(): # Bannermast
    rnd.seed(26); rohr([(0, 0, -.1), (.02, 0, 2.4), (0, 0, 4.7)], lambda t: .17 * (1.1 - .35 * t), 'Eiche', 9); [dreh([(.19, 0), (.20, .05), (.19, .10)], 12, 'Eisen', M(0, 0, z)) for z in (.5, 1.6, 3.2)]; blatt(.75, .13, 'Eisen', M(0, 0, 4.6), .03, 0); rohr([(-.75, 0, 4.15), (0, -.05, 4.22), (.75, 0, 4.15)], .04, 'Eisen', 6); tuch(1.2, 2.3, 'Banner', M(0, -.08, 4.12), .14, 3, 6.3)
    for a in (.4, 2.5, 4.6): brocken(.30, M(.36 * cos(a), .36 * sin(a), .05), 'Moosfels', int(a * 11), .8, 3)
def T_PfeilerBruch(): # Dornverhau
    rnd.seed(27); rohr([(-1.0, 0, .5), (1.0, 0, .5)], .10, 'Eiche', 8)
    for k in range(7): x = -.84 + k * .28; w = k * 74; rohr([(x, -.6 * cos(radians(w)), .5 - .6 * sin(radians(w))), (x, .6 * cos(radians(w)), .5 + .6 * sin(radians(w)))], .045, 'Eiche', 6); [dorn(.34, .05, M(x, s * .56 * cos(radians(w)), .5 + s * .56 * sin(radians(w)), 0, s * -90 + (w if s > 0 else w))) for s in (1, -1)]
def T_Saeule(): # Laternenpfahl mit gebogenem Arm
    rnd.seed(28); rohr([(0, 0, -.1), (.02, 0, 1.6), (.0, 0, 2.7), (.10, -.12, 3.15), (.16, -.42, 3.30), (.16, -.62, 3.18)], lambda t: .105 * (1.1 - .62 * t), 'Eiche', 8); dreh([(.14, 0), (.15, .06), (.13, .14)], 12, 'Eisen', M(0, 0, .55)); rohr([(.16, -.62, 3.18), (.16, -.62, 2.98)], .010, 'Eisen', 4); laterne(M(.16, -.62, 2.38, 0, 0, 0, 1.15))
    for a in (.4, 2.5, 4.6): brocken(.22, M(.26 * cos(a), .26 * sin(a), .03), 'Moosfels', int(a * 13), .8, 2)
def T_Feuerbecken(): # Eisenschale auf drei Dornfüßen
    rnd.seed(29); dreh([(.10, .14), (.30, .16), (.44, .26), (.47, .36), (.44, .36), (.30, .24), (0, .22)], 18, 'Eisen'); [rohr([(.24 * cos(a), .24 * sin(a), .22), (.50 * cos(a), .50 * sin(a), .16), (.52 * cos(a), .52 * sin(a), 0)], lambda t: .036 * (1.1 - .6 * t), 'Eisen', 6) for a in (.5, 2.6, 4.7)]
    for k in range(12): fels(rnd.uniform(.07, .12), 'Glut' if k % 3 else 'Kohle', M(rnd.uniform(-.24, .24), rnd.uniform(-.24, .24), .28), 2, .4, k)
def T_Bogentor(): # Spitzbogen aus gebogenem Holz, Eisenblätter an der Spitze
    for s in (-1, 1): stein(.55, .55, .5, 'Moosfels', M(s * 2.1, 0, -.05), .08, .03); dreh([(.24, 0), (.24, .08)], 12, 'Eisen', M(s * 2.05, 0, .8))
    for r, y, m in ((.19, 0, 'Eiche'), (.05, -.20, 'Eisen'), (.05, .20, 'Eisen')): rohr([(x, y, z + .2) for x, z in spitzbogen(2.05, 2.2, 4.4, 16)], r, m, 9)
    [blatt(.8 - abs(k) * .12, .12, 'Eisen', M(0, 0, 4.45) @ M(0, 0, 0, 0, 0, k * 30), .025, 0) for k in (-2, -1, 0, 1, 2)]; laterne(M(0, 0, 3.55)); rohr([(0, 0, 4.4), (0, 0, 4.06)], .012, 'Eisen', 4)
def T_Kokon(): fass(-.24, .05); fass(.36, .10, 0, 40, 0, .92); fass(.05, -.42, 0, 10, 0, .8); fass(.04, .06, .80, 0, 0, .74)
def T_Netz(): rohr([(-.52, -.03, .95), (0, -.06, .98), (.52, -.03, .95)], .024, 'Eisen', 6); tuch(.88, 1.7, 'Banner', M(0, 0, .95), .22, 3, 8.3); [blatt(.20, .028, 'Silber', M(0, -.13, .28) @ M(0, 0, 0, 0, 0, k * 72), .008, 0) for k in range(5)]

TEILE = [f for n, f in list(globals().items()) if n.startswith(('B_', 'T_')) and callable(f)]
if __name__ == '__main__':
    H.neu(); fertig = []
    for i, f in enumerate(TEILE):
        rnd.seed(i); f(); o = H.fuege(f.__name__); fertig.append(o)
        for q in o.data.polygons: q.use_smooth = True
        o.data.set_sharp_from_angle(angle=radians(44))
    for o in fertig: print('##', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(x, 2) for x in o.dimensions], [m.name for m in o.data.materials])
    if 'Bild' in sys.argv:
        s = bpy.context.scene
        for i, o in enumerate(fertig): o.location = ((i % 10) * 5.4, -(i // 10) * 7.5, 0)
        cam = bpy.data.objects.new('K', bpy.data.cameras.new('K')); s.collection.objects.link(cam); cam.location = (24.3, -44, 26); cam.rotation_euler = (radians(56), 0, 0); cam.data.lens = 32; s.camera = cam
        for e, r, c in ((4, (50, 0, 35), (1, .88, .70)), (1.4, (60, 0, -120), (.6, .75, 1))): l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'SUN')); l.data.energy = e; l.data.color = c; l.rotation_euler = [radians(x) for x in r]; s.collection.objects.link(l)
        s.world = bpy.data.worlds.new('W'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.20, .22, .24, 1); s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = 1900, 1050; s.render.filepath = '/tmp/frevel.png'; bpy.ops.render.render(write_still=True)
    else:
        for o in fertig:
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.transform(Matrix.Rotation(pi, 4, 'Z'))
            bpy.ops.export_scene.fbx(filepath=H.OUT + o.name + '.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
