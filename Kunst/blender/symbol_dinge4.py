"""Gegenstände der zweiten Welle: Tür, Bett, Besteck (Türschatten), Axt, Tanne, Kerbholz (Winteraxt), Harfe, Schwan, Tanzschuh (Liedträger)."""
from symbol_dinge import *
from symbol_dinge import _rumpf
from symbol_mehr import *
from symbol_mehr import krone, horn, kerze, herz, dolch, spiegel
MESSING = '#d8a648'
def kasten(x0, y0, x1, y1, d, mat, z=0., fase=.02): return lege([platte([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], d, mat, fase)], 0, 0, z)
def messing(r=.24): return metall(MESSING, r)
# ------------------------------------------------------------------ Haus, Tür, Bett
def _bogen(b, h, n=14):
    """Spitzbogen, Fuß auf y=0."""
    r = [(b, 0), (b, h * .62)] + [(b * math.cos(q * math.pi / 2) ** .8, h * (.62 + .38 * math.sin(q * math.pi / 2) ** 1.0)) for q in (i / n for i in range(1, n))]; return r + [(0, h)] + [(-x, y) for x, y in r[::-1]]
@motiv
def tuer(b=.46, h=1.6, farbe='#34507e', auf=0, licht_='#ffc868', spalt=0, rahmen='#7c88a8', riegel=0, kraft=2.2):
    """Spitzbogentür, Schwelle auf y=0. auf = Öffnungswinkel, spalt=1 Lichtstreif unter der Tür."""
    u = _bogen(b, h); g = messing(); w = tuch(farbe, glanz=.25); st = S.stein(rahmen); bl = [platte(u, .07, w, .02)]
    bl += [rohr([(x, .05, .075), (x, h * (.9 if abs(x) < b * .3 else .74), .075)], .012, S.schatten('#050914', farbe, .3), fein=2, seg=6) for x in (-b * .5, 0, b * .5)]
    for y in (h * .2, h * .56): bl += [rohr([(-b, y, .09), (-b * .3, y, .1), (b * .35, y, .09)], [.045, .035, .006], g, seg=8), lege(kugel(.04, g, 2), -b * .8, y, .11)]
    bl += [lege(reif(.085, .022, g, n=28), b * .62, h * .36, .12), lege(kugel(.04, g, 2), b * .62, h * .36 + .09, .11)]
    t = [rohr([(x * 1.13, y * 1.05 if y else 0, .02) for x, y in u], .085, st, roh=True, seg=10)]
    if auf: t += [lege([platte(u, .02, S.glut(licht_, kraft), 0)], 0, 0, -.35), lege([lege(bl, b, 0, 0)], -b, 0, 0, ry=-auf)]
    else: t += [lege(bl)]
    if spalt: t.append(rohr([(-b * .95, .02, .1), (b * .95, .02, .1)], .035, S.glut(licht_, 5), fein=2))
    if riegel: t += [kasten(-b * 1.35, h * .4, b * 1.35, h * .4 + .16, .1, g, .13)]
    return leer(t)
@motiv
def haus(farbe='#2c3f6c', dach='#182444', b=.62, h=.62, giebel=.62, fenster=1, licht_='#ffc868', schnee=0, tuer_=0, kraft=3.4):
    """Haus von vorn, Boden auf y=0. fenster=1: ein großes helles Fenster."""
    m = holz(farbe); d = tuch(dach); t = [platte([(-b, 0), (b, 0), (b, h), (0, h + giebel), (-b, h)], .3, m, .02)]; q = giebel / b
    for s in (-1, 1):
        t.append(lege([platte([(0, h + giebel + .02), (s * (b + .2), h - .2 * q + .02), (s * (b + .2), h - .2 * q + .15), (0, h + giebel + .18)][::s], .5, d, .02)], 0, 0, -.06))
        if schnee: t.append(rohr([(0, h + giebel + .2, .22), (s * b * .55, h + giebel * .45 + .2, .24), (s * (b + .2), h - .2 * q + .17, .22)], [.1, .12, .085], S.tuch('#f0f6ff'), seg=12))
    if fenster: x = .24; y0 = h * .55; t += [lege([platte([(-x, 0), (x, 0), (x, .36), (0, .56), (-x, .36)], .03, S.glut(licht_, kraft), 0)], 0, y0 - .1, .3), kasten(-.02, y0 - .1, .02, y0 + .44, .05, m, .32), kasten(-x, y0 + .08, x, y0 + .12, .05, m, .32), rohr([(-x, y0 - .1, .33), (-x, y0 + .26, .33), (0, y0 + .47, .33), (x, y0 + .26, .33), (x, y0 - .1, .33), (-x, y0 - .1, .33)], .03, messing(), glatt=False, seg=8, fein=1, roh=True)]
    if tuer_: t.append(lege([tuer(.3, .85, '#4a6aa0', riegel=1)], 0, 0, .31))
    return leer(t)
@motiv
def bett(decke='#3a5c9c', holz_='#5a4030', wulst=1):
    """Bett von der Seite, Kopfende links, unter der Decke eine Wölbung."""
    h = holz(holz_); g = messing(); de = S.tuch(decke, glanz=.35); w = S.tuch('#f2ead8'); t = [kasten(-.95, -.4, -.82, .62, .62, h, -.3), kasten(.84, -.4, .96, .22, .62, h, -.3), kasten(-.85, -.28, .86, -.06, .56, h, -.28), lege(kugel(.09, g, 3), -.885, .68), lege(kugel(.08, g, 3), .9, .28)]
    t += [lege(kugel(.3, w, 4, form=lambda c: V((c.x * 1.0, c.y * .55, c.z))), -.55, .1, .02, rz=-8)]
    n, m = 40, 16; ec = []; f = lambda q: .02 + (.32 * math.sin(math.pi * min(1, q * 1.02)) ** .7 * (.7 + .3 * math.sin(q * 7 + .4)) if wulst else .06)
    for i in range(n + 1):
        q = i / n; x = -.36 + q * 1.2
        for j in range(m + 1): a = j / m * math.pi; ec.append((x, -.2 + (f(q) + .24) * max(0, math.sin(a)) ** .6 - (.05 if j in (0, m) else 0), math.cos(a) * .4))
    t.append(netz_('Decke', ec, [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)], de)); t.append(rohr([(-.36, ec[j][1] + .01, ec[j][2] * 1.02) for j in range(m + 1)], .045, w, roh=True, seg=8)); return lege([leer(t)], rx=16, ry=10)
@motiv
def kissen(farbe='#f2ead8', r=.62):
    """Kissen von vorn mit Messingquasten."""
    m = S.tuch(farbe); g = messing(); n = 26; t = []
    for s in (-1, 1):
        ec = []; 
        for i in range(n + 1):
            for j in range(n + 1): u, v = i / n * 2 - 1, j / n * 2 - 1; k = 1 - .13 * (1 - (u * v) ** 2) ; ec.append((u * r * (1 - .14 * (1 - v * v)), v * r * .8 * (1 - .14 * (1 - u * u)), s * .3 * ((1 - u ** 4) * (1 - v ** 4)) ** .6))
        t.append(netz_('Kissen', ec, [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1)[::s] for i in range(n) for j in range(n)], m))
    return leer(t + [lege(kugel(.075, g, 3), sx * r * .99, sy * r * .8, 0) for sx in (-1, 1) for sy in (-1, 1)])
@motiv
def treppe(n=4, hell=2, farbe='#3c5484'):
    """Stufen von links unten nach rechts oben; Stufe Nr. hell glüht."""
    h = holz(farbe); t = []
    for i in range(n): x = -1.05 + i * .52; y = -.95 + i * .36; t += [kasten(x, -1.3, 1.4, y + .24, .7, h, -.6 - i * .02), kasten(x - .05, y + .24, x + .56, y + .32, .85, S.glut('#ffb848', 2.6) if i == hell else messing(.35), -.62)]
    return leer(t)
@motiv
def diele(farbe='#5c6a94'):
    """Dielenboden von oben, eine Diele liegt schief, darunter Licht."""
    t = []
    for i, y in enumerate((.84, .42, -.42, -.84)): t += [kasten(-1.3, y - .195, 1.3, y + .195, .1, holz(farbe), 0)] + [lege(kugel(.04, messing(), 2), x, y, .11) for x in (-.85, .85)]
    return leer(t + [lege([platte([(-1.3, -.21), (1.3, -.21), (1.3, .21), (-1.3, .21)], .01, S.glut('#ffb040', 2.6), 0)], 0, 0, -.1), lege([kasten(-1.0, -.2, 1.0, .2, .12, holz('#b0885c'))] + [lege(kugel(.045, messing(), 2), x, 0, .13) for x in (-.85, .85)], .05, .1, .22, rz=24)])
@motiv
def eimer(farbe='#6a7ea8', kipp=0):
    """Holzeimer mit Messingreifen, Öffnung nach oben."""
    g = messing(); t = [drehen([(0, -.45), (.34, -.45), (.46, .42), (.41, .42), (.31, -.38), (0, -.38)], holz(farbe), 24)] + [lege(reif(r, .035, g), 0, y, 0, rx=90) for r, y in ((.37, -.28), (.445, .22))] + [rohr([(-.46, .36, 0), (-.38, .85, .1), (0, 1.0, .12), (.38, .85, .1), (.46, .36, 0)], .028, g, seg=8)]; return leer(t)
@motiv
def kipptrank():
    """Guss Wasser aus dem Eimer."""
    return leer([band([(.05, .3, .1), (-.3, .1, .2), (-.42, -.4, .25), (-.38, -1.0, .2)], [.3, .55, .6, .75], S.schliere(farbfeuer('eis'), 2.6, 5, 2., kopf=.4, rand='mitte'))] + [lege(tropfen(zufall(.06, .1), S.edelstein('#4aa8f0', '#ffffff', 1.)), x, y, .4) for x, y in ((-.75, -.35), (.0, -.5), (-.68, -.78), (.05, -.85))])
# ------------------------------------------------------------------ Tisch
@motiv
def tischmesser(l=1.6, mat=None):
    """Tafelmesser: runde Spitze oben, Heft unten, Mitte im Ursprung."""
    s = mat or metall('#e4e8f2', .14); g = messing(); u = [(-.02, 0), (.1, .02), (.15, .25), (.16, .55), (.13, .78), (.04, .88), (-.05, .86), (-.07, .5), (-.06, .1)]; return lege([leer([platte([(x, y * l / 1.6) for x, y in u], .035, s, .015), rohr([(0, .04, .02), (0, -.08, .02), (0, -.4, .02), (0, -.72, .02)], [.05, .06, .075, .095], g, seg=14, flach=.6), lege(kugel(.1, g, 3), 0, -.74, .02), lege(kugel(.075, metall(SILBER), 3), 0, .03, .02)])], 0, -.05)
@motiv
def gabel(mat=None):
    s = mat or metall('#e4e8f2', .14); g = messing(); return leer([rohr([(x * .5, .3, 0), (x, .42, .02), (x, .85, 0)], [.04, .034, .008], s, seg=8) for x in (-.135, -.045, .045, .135)] + [rohr([(0, .32, 0), (0, .15, 0), (0, -.05, 0)], [.1, .045, .04], s, seg=12, flach=.5), rohr([(0, .02, 0), (0, -.4, 0), (0, -.76, 0)], [.05, .07, .09], g, seg=14, flach=.6)])
@motiv
def becher(farbe='#8fe83c', mat=None, voll=1):
    """Messingkelch mit Trank."""
    g = mat or messing(.2); t = [drehen([(0, -.72), (.36, -.72), (.38, -.67), (.12, -.56), (.07, -.4), (.11, -.32), (.07, -.24), (.2, -.12), (.42, .1), (.5, .42), (.52, .62), (.47, .62), (.44, .4)], g, 44)] + [lege(reif(r, .025, g), 0, y, 0, rx=90) for r, y in ((.505, .55), (.475, .28))] + [lege(kugel(.07, S.edelstein('#2a5ad0', '#cfe0ff', .8), 3), math.sin(w) * .45, .16, math.cos(w) * .45) for w in (-.7, 0, .7)]
    if voll: t += [lege(kugel(.47, S.glut(farbe, 1.7), 3, form=lambda c: V((c.x, c.y * .06, c.z))), 0, .54)]
    return leer(t)
@motiv
def weinglas(farbe='#9a1e6a'):
    """Hohes Glas, dunkler Wein, am Rand ein Tropfen."""
    gl = S.eis('#4a7ab8', '#f0f8ff', .6, .3); w = S.edelstein(farbe, '#ff9ad8', .8); return leer([drehen([(0, -.85), (.36, -.85), (.34, -.8), (.05, -.72), (.035, -.4), (.05, -.12), (.0, -.12)], gl, 40), drehen([(0, -.12), (.2, -.06), (.36, .12), (.4, .32), (0, .32)], w, 40), drehen([(.36, .12), (.42, .32), (.4, .6), (.34, .85)], dunst('#d8ecff', .5, 1.2), 40), lege(reif(.34, .02, S.glut('#e8f4ff', 2)), 0, .85, 0, rx=90), lege(reif(.4, .016, S.glut('#ff9ad8', 2)), 0, .32, 0, rx=90)])
@motiv
def lache(farbe='#8fe83c', r=.7):
    q = random.Random(4); u = [(math.cos(a) * r * (1 + q.uniform(-.14, .14)), math.sin(a) * r * .36 * (1 + q.uniform(-.14, .14)), 0) for a in (TAU * i / 14 for i in range(14))]; u = [(p.x, p.y) for p in weich(u, 5, True)]; return leer([schale(u, lambda s: .1 * (1 - s * s), S.edelstein(farbe, '#ffffff', .8), 10)])
@motiv
def schublade():
    h = holz('#5a6a94'); g = messing(); t = [kasten(-.85, -.18, .85, .24, .1, h, .3), kasten(-.8, -.16, .8, -.08, .7, h, -.4), kasten(-.85, -.16, -.76, .2, .7, h, -.4), kasten(.76, -.16, .85, .2, .7, h, -.4), kasten(-.76, -.06, .76, .1, .02, S.schatten('#060a18', '#30508a', .5), -.4), lege(reif(.13, .032, g, zu=math.pi, ab=math.pi), 0, .06, .44), lege(kugel(.05, g, 2), -.13, .06, .43), lege(kugel(.05, g, 2), .13, .06, .43)]; return leer(t)
_scheibe = S.stoff(lambda: S._bsdf('#2a4c8c', 0, .1, .8, leucht='#5a8ae0', leuchtkraft=.5, kante=0.))
@motiv
def fensterbruch():
    """Bogenfenster mit Sprossen, in der Mitte zersprungen."""
    g = messing(); u = _bogen(.62, 1.6); gl = _scheibe(); t = [lege([platte(u, .02, gl, 0)], 0, -.8, -.05), rohr([(x, y - .8, 0) for x, y in u] + [(.62, -.8, 0)], .07, g, roh=True, seg=10), rohr([(0, -.8, 0), (0, -.35, 0)], .03, g, fein=2), rohr([(0, .3, 0), (0, .8, 0)], .03, g, fein=2), rohr([(-.62, -.02, 0), (-.34, -.02, 0)], .03, g, fein=2), rohr([(.34, -.02, 0), (.62, -.02, 0)], .03, g, fein=2)]
    z = [(math.cos(a) * r, math.sin(a) * r) for a, r in ((TAU * i / 16, .36 if i % 2 else .17) for i in range(16))]; t.append(lege([platte(z, .02, S._leucht_schwarz(), 0)], 0, -.02, 0)); t.append(rohr([(x, y - .02, .03) for x, y in z], .014, S.glut('#d8ecff', 4), roh=True, zu=True, seg=6)); return leer(t)
@motiv
def ohr(farbe='#e8b898'):
    """Elbenohr von der Seite."""
    m = haut(farbe); d = haut('#a8604a'); return leer([schale([(p.x, p.y) for p in weich([(-.3, -.05), (-.22, -.45), (.0, -.68), (.17, -.55), (.2, -.2), (.33, .2), (.42, .85), (.1, .62), (-.2, .35)], 8, True)], lambda s: .1 * (1 - s), d, 14), rohr([(-.12, -.02, .1), (-.26, .1, .08), (-.16, .38, .1), (.12, .62, .1), (.44, .9, .04), (.36, .25, .1), (.22, -.18, .1), (.17, -.5, .1), (.0, -.66, .1), (-.16, -.5, .1)], [.03, .075, .09, .09, .02, .09, .085, .1, .13, .06], m, seg=14), rohr([(-.05, .3, .1), (.12, .35, .12), (.17, .08, .12), (.02, -.2, .12), (-.1, -.3, .12)], [.03, .055, .06, .06, .03], m, seg=12), lege(kugel(.09, m, 3), -.17, -.17, .12)])
@motiv
def drahtrolle(farbe=MESSING):
    g = metall(farbe, .2); return leer([lege(reif(.5 + .035 * math.sin(i * 2.4), .032, g), .02 * math.cos(i * 3), .02 * math.sin(i * 2), .06 * (i - 3)) for i in range(7)] + [rohr([(.5, 0, .2), (.62, -.4, .25), (.35, -.72, .25), (.72, -.86, .2)], .028, g, seg=8)] + [lege(kasten(-.09, .4, .09, .6, .5, S.tuch('#c8322c'), -.22))])
@motiv
def schluesselloch():
    """Beschlag mit Schlüsselloch, dahinter ein wartendes Auge."""
    g = messing(); r = [(math.cos(a) * .27, .16 + math.sin(a) * .27) for a in (math.radians(-55 + 290 * i / 30) for i in range(31))]; r += [(-.27, -.55), (.27, -.55)]; return leer([lege([platte([(0, -.95), (.5, -.7), (.6, 0), (.46, .66), (0, .95), (-.46, .66), (-.6, 0), (-.5, -.7)], .1, g, .04)], 0, 0, -.1), lege([platte(r, .03, S._leucht_schwarz(), 0)], 0, 0, .01), rohr([(x, y, .05) for x, y in r], .03, metall('#fff0c0', .15), roh=True, zu=True, seg=8), lege([auge('#ffc850', 0., .5, S.tuch('#101a38'))], 0, .16, .06, gr=.42)] + [lege(kugel(.05, g, 2), x, y, .03) for x, y in ((0, .72), (0, -.76), (.42, .3), (-.42, .3))])
@motiv
def barfuss(farbe='#ffd890'):
    m = S.glut(farbe, 1.5); f = lambda a, b: (lambda c: V((c.x * a, c.y * b, c.z * .35))); return leer([lege(kugel(.2, m, 3, form=f(1., 1.05)), .02, -.52), lege(kugel(.17, m, 3, form=f(.62, 2.2)), .09, -.18), lege(kugel(.27, m, 3, form=f(1.08, .8)), 0, .18)] + [lege(kugel(r, m, 3, form=f(.9, 1.15)), x, y) for x, y, r in ((-.24, .54, .115), (-.05, .6, .08), (.1, .56, .07), (.22, .48, .062), (.31, .37, .055))])
@motiv
def garderobe():
    """Mantel am Messinghaken, leer."""
    g = messing(); return leer([kasten(-.6, .72, .6, .88, .08, holz('#5a4030'), -.2), rohr([(0, .8, -.1), (0, .78, .2), (0, .62, .28), (0, .6, .12)], .045, g, seg=9), lege([MOTIVE['mantel'](S.tuch('#3a5aa0'), g)], 0, -.1, 0, gr=.95)])
from symbol_ruest import mantel, gurt, stiefel
MOTIVE['mantel'] = mantel; MOTIVE['gurt'] = gurt
# ------------------------------------------------------------------ Wald und Winter
@motiv
def axt(l=1.55, mat=None, schneide=None, leucht=None, scharten=0, stiel='#7a5230'):
    """Große Axt: Kopf bei y=0, Schneide nach +X, Stiel nach unten."""
    e = mat or metall('#7c8894', .34); s = metall('#f0f6fc', .1) if not schneide else schneide; k = [(math.cos(a) * .62 - .02, .02 + math.sin(a) * .56) for a in (math.radians(-62 + 124 * i / 18) for i in range(19))]
    if scharten: k = [(x - (.11 if i in (5, 13) else .06 if i == 9 else 0), y) for i, (x, y) in enumerate(k)]
    u = [(-.2, -.13), (.02, -.13), (.14, -.2)] + k + [(.14, .24), (.02, .17), (-.2, .15)]; inn = [(x - .11, y * .93) for x, y in k]
    t = [lege([platte(u, .13, e, .03)], 0, 0, -.065), lege([platte(k + inn[::-1], .15, s, .02)], 0, 0, -.075), rohr([(0, .3, 0), (0, 0, 0), (.02, -l * .5, 0), (-.05, -l, 0)], [.05, .062, .05, .07], holz(stiel), seg=12), lege(reif(.075, .03, metall(SILBER), n=20), 0, .18, 0, rx=90), lege(reif(.075, .03, metall(SILBER), n=20), 0, -.17, 0, rx=90)] + [lege(reif(.062, .02, leder('#3a2a20'), n=18, seg=6), .0 - .03 * i / 6, -l * .72 - i * .06, 0, rx=84) for i in range(6)]
    t.append(lege([lege(klinge(.26, blattbreite(.05, .4), .03, metall(SILBER, .2), n=10), rz=r) for r in (-90, -58, -122)], .06, .02, .07))
    if leucht: t.append(rohr([(x, y, 0) for x, y in k], .024, leucht, roh=True, seg=8))
    return leer(t)
@motiv
def tanne(h=1.6, farbe='#2f6a4c', schnee=1, n=4):
    """Tanne mit Schnee, Fuß im Ursprung."""
    g = S.tuch(farbe); w = S.tuch('#f2f8ff'); t = [rohr([(0, 0, 0), (0, h * .3, 0)], h * .055, holz('#5a4030'), fein=2)]
    for i in range(n):
        q = i / n; r = h * (.34 - .23 * q); y = h * (.16 + .68 * q); hh = h * (.36 - .1 * q); k = 11
        def kegel(r, y, hh, m, dreh, z):
            ec = [(0, y + hh, 0)]; [ec.append((math.cos(TAU * j / (2 * k) + dreh) * r * (1 if j % 2 else z), y - (.05 * h if j % 2 else -.01 * h), math.sin(TAU * j / (2 * k) + dreh) * r * (1 if j % 2 else z))) for j in range(2 * k)]; ec.append((0, y + .06 * h, 0)); return netz_('Kegel', ec, [(0, 1 + (j + 1) % (2 * k), 1 + j) for j in range(2 * k)] + [(2 * k + 1, 1 + j, 1 + (j + 1) % (2 * k)) for j in range(2 * k)], m, False)
        t.append(kegel(r, y, hh, g, i * .7, .74))
        if schnee: t.append(kegel(r * .74, y + hh * .3, hh * .74, w, i * .7 + .1, .6))
    return leer(t)
@motiv
def stumpf(r=.3, h=.4, farbe='#8a5c38', schnee=0, ringe=3):
    """Baumstumpf mit Jahresringen, Fuß auf y=0."""
    t = [drehen([(0, 0), (r * 1.35, 0), (r * 1.08, h * .25), (r, h), (0, h)], holz(farbe), 26, True), lege(kugel(r * .96, S.tuch('#ecc890'), 3, form=lambda c: V((c.x, c.y * .05, c.z))), 0, h)] + [lege(reif(r * (i + 1) / (ringe + 1), r * .04, S.tuch('#9a6234'), n=36, seg=6), 0, h + .02, 0, rx=90) for i in range(ringe)]
    if schnee: t.append(lege(kugel(r * 1.5, S.tuch('#f0f6ff'), 3, form=lambda c: V((c.x, c.y * .22, c.z)))))
    return leer(t)
@motiv
def jahresringe(r=.72):
    t = [lege(drehen([(0, -.12), (r, -.12), (r * 1.03, 0), (r, .1), (0, .1)], holz('#6a4428'), 44), rx=90), lege(kugel(r * .93, S.tuch('#ecc890'), 4, form=lambda c: V((c.x, c.y, c.z * .04))), 0, 0, .1)]
    t += [rohr([(math.cos(a) * r * q * (1 + .05 * math.sin(3 * a + i)), math.sin(a) * r * q * (1 + .04 * math.sin(2 * a + i)), .135) for a in (TAU * j / 48 for j in range(48))], .024, S.tuch('#a0602c'), roh=True, zu=True, seg=7) for i, q in enumerate((.16, .36, .56, .76))]; return leer(t + [rohr([(0, 0, .14), (.3, .2, .15), (.62, .3, .14)], [.03, .024, .004], S.tuch('#5a3018'), seg=7)])
def _stamm(kerbe, h=2.4, r=.42, farbe='#7a5636', seite=1, fuss=0):
    """Stamm mit Keilkerbe: Halbmesser je Höhe; kerbe = Tiefe 0..1 bei y=0."""
    ec, fl = [], []; n, m = 44, 36; hell = S.tuch('#f0cc94')
    ys = [-h / 2 + h * i / n for i in range(n + 1)]; ys = sorted(ys + [-.33, -.001, .001, .33])
    for y in ys:
        q = max(0, 1 - abs(y) / .33) * kerbe
        for j in range(m): a = TAU * j / m; x, z = math.cos(a) * r * (1 + .03 * math.sin(a * 7)), math.sin(a) * r; x = min(x, r - q * 2 * r) if seite > 0 else max(x, -r + q * 2 * r); ec.append((x, y, z))
    N_ = len(ys); aus, inn = [], []
    for i in range(N_ - 1):
        for j in range(m):
            f = (i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j); y = (ys[i] + ys[i + 1]) / 2; g = max(0, 1 - abs(y) / .33) * kerbe; c = math.cos(TAU * (j + .5) / m) * r * seite; (inn if g > 0 and c > r - g * 2 * r else aus).append(f)
    t = [netz_('Rinde', ec, aus, holz(farbe), True)]
    if inn: t.append(netz_('Kern', ec, inn, hell, False))
    return leer(t)
MOTIVE['kerbstamm'] = lambda kerbe=.55, r=.42, h=2.4, seite=1, farbe='#7a5636': _stamm(kerbe, h, r, farbe, seite)
@motiv
def pfosten(striche=3, farbe='#7a5636', leucht='#d01018'):
    """Türpfosten mit roten Kerben."""
    t = [kasten(-.46, -1.2, .46, 1.2, .3, holz(farbe), -.2)]; y = lambda i: .52 - i * .52
    for i in range(striche): t += [lege([lege(klinge(.92, lambda q: .1 * math.sin(math.pi * q) ** .7 + .002, .05, S.glut(leucht, 1.7, '#ff5a48'), n=16), 0, -.46)], 0, y(i), .12, rz=-72)]
    return leer(t)
@motiv
def rotkerben(n=3, farbe='#d01018'):
    return leer([lege([lege(klinge(1.35, lambda q: .13 * math.sin(math.pi * q) ** .8 + .002, .08, S.glut(farbe, 1.7, '#ff5a48'), n=20), 0, -.67)], (i - (n - 1) / 2) * .4, 0, 0, rz=-18) for i in range(n)])
@motiv
def eisherz(gr_=1.): return leer([herz(S.eis('#1a7ac8', '#f0fcff', 1.1, .55), .62), lege(flocke(.34, S.glut('#ffffff', 2.6), .05), 0, .02, .52)])
@motiv
def zapfenbart():
    """Kopf mit Bart aus Eiszapfen."""
    e = lambda: S.eis('#3a98d8', '#ffffff', 1., .55); return leer([lege([kopf('Magier')], 0, .42, -.2, gr=1.75)] + [lege(kristall(l, .12, e(), 6, .75, .1, 9 + i), x, y, z, rz=180 + x * 24) for i, (x, y, z, l) in enumerate(((-.42, .1, .2, .5), (-.29, -.02, .4, .72), (-.11, -.08, .55, .95), (.1, -.08, .55, .84), (.28, -.02, .4, .7), (.42, .1, .2, .46), (0, .0, .6, .55)))])
@motiv
def schneegloeckchen():
    """Schneeglöckchen, Fuß im Ursprung."""
    g = S.tuch('#6ab04a'); w = S.tuch('#ffffff'); t = [rohr([(0, 0, 0), (-.06, .6, 0), (.04, 1.15, 0), (.3, 1.32, 0), (.46, 1.16, .04)], [.05, .045, .035, .028, .02], g, seg=9)]
    t += [lege(klinge(.95, blattbreite(.1, .4), .03, g, krumm=lambda q, s=s: s * .22 * q * q, n=18), s * .05, 0, .05, rz=-s * 16) for s in (-1, 1)]
    t += [lege([lege(kugel(.09, g, 3), 0, 0)] + [lege([lege(klinge(.52, blattbreite(.17, .6), .05, w, n=14), rx=14)], 0, 0, 0, ry=120 * i + 20) for i in range(3)] + [lege([lege(klinge(.52, blattbreite(.17, .6), .05, w, n=14), rx=-6)], z=.08)], .46, 1.12, .06, rz=174)]; return leer(t)
@motiv
def keilholz():
    """Holzklotz mit Eisenkeil im glühenden Riss."""
    t = [lege([jahresringe(.82)], 0, -.28, 0, rx=-6)]; k = metall('#8a94a0', .28); t += [lege([platte([(-.09, .5), (.09, .5), (.012, -.3), (-.012, -.3)], .34, k, .02), lege([platte([(-.2, .5), (.2, .5), (.2, .64), (-.2, .64)], .38, k, .03)], 0, 0, -.02)], 0, .32, .1), rohr([(0, .1, .2), (.05, -.3, .2), (-.05, -.6, .2), (.04, -1.05, .2)], [.075, .06, .045, .01], S.glut('#ffb050', 3), seg=8)]; return leer(t)
@motiv
def gipfel(schnee=1, farbe='#5a7080'):
    m = S.stein(farbe); w = S.tuch('#f4faff'); 
    def berg(x, h, b, z): 
        q = random.Random(int(h * 100)); u = [(-b, 0, .0), (-b * .3, 0, b * .5), (b * .35, 0, b * .5), (b, 0, 0)]; s = (x * 0, h, 0); k = [tuple(V(s).lerp(V(p), .42 + .1 * (i % 2)) + V((0, 0, .03))) for i, p in enumerate(u)]; ec = [s] + u; return lege([netz_('Berg', ec, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], m, False), netz_('Haube', [tuple(V(s) + V((0, .02, .03)))] + k, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], w, False)], x, 0, z)
    return leer([berg(-.05, 1.45, .95, 0), berg(-.72, .85, .6, .25), berg(.72, .95, .62, .25)])
@motiv
def schneeball(r=.5): return leer([kugel(r, S.tuch('#eef5ff'), 4, form=lambda c: c * (1 + .035 * math.sin(c.x * 17) * math.cos(c.y * 15 + c.z * 9)))])
@motiv
def schleifstein():
    """Schleifrad im Bock."""
    h = holz('#6a4a30'); return leer([lege(drehen([(0, -.13), (.6, -.13), (.62, 0), (.6, .13), (0, .13)], S.stein('#8a96a0'), 48), rx=90), lege(kugel(.1, metall('#a0a8b4', .25), 3), 0, 0, .16), rohr([(-.5, -1.1, .2), (0, .0, .2)], .06, h, fein=2), rohr([(.5, -1.1, .2), (0, .0, .2)], .06, h, fein=2)])
@motiv
def lunge(farbe='#9ad8f4'):
    m = S._bsdf_wachs(farbe); t = [rohr([(0, .85, 0), (0, .35, 0)], .085, m, fein=3, seg=14)] + [lege(reif(.09, .02, S.tuch('#e8f8ff'), n=20, seg=6), 0, .45 + i * .11, 0, rx=90) for i in range(4)]
    for s in (-1, 1): t += [rohr([(0, .4, 0), (s * .16, .22, .03), (s * .28, .05, .05)], [.08, .065, .05], m, seg=12), lege(kugel(.5, m, 4, form=lambda c, s=s: V(((c.x * (.62 - .3 * c.y) + s * .0), c.y * 1.25, c.z * .5))), s * .38, -.2, 0, rz=s * 8)] + [rohr([(s * .24, .1, .22), (s * .36, -.15, .27), (s * (.42 + d), -.5, .22)], [.03, .024, .005], S.glut('#ffffff', 1.4), seg=7) for d in (-.12, .1)]
    return leer(t)
# ------------------------------------------------------------------ Lied und Wasser
SILB = '#dfe8f4'
def silber_(r=.16): return metall(SILB, r)
@motiv
def harfe(saiten=9, mat=None, riss=-1, leucht='#e8f6ff', kraft=2.4):
    """Silberharfe von der Seite, Mitte im Ursprung."""
    m = mat or silber_(); hals = weich([(-.52, .82, 0), (-.3, .62, 0), (0, .5, 0), (.28, .62, 0), (.55, .52, 0)], 10); fuss = (-.38, -.84, 0); re = (.55, .52, 0); t = [rohr([(-.52, .82, 0), (-.68, .2, 0), (-.56, -.4, 0), fuss], [.06, .075, .07, .09], m, seg=14), rohr([tuple(p) for p in hals], [.05, .085, .07, .085, .06], m, seg=14, roh=True), rohr([fuss, (.1, -.18, 0), re], [.15, .125, .08], m, seg=16, flach=.8)]
    t += [lege(spirale(.17, 1.4, .036, m, -1, 1.2), -.6, .9), lege(kugel(.1, m, 3), .6, .56), lege([platte([(-.2, -.08), (.3, -.08), (.22, .06), (-.14, .06)], .3, m, .03)], -.42, -.92, -.15), lege(kugel(.07, S.edelstein('#4aa0e8', '#ffffff', 1.), 3), -.67, .1, .06)]
    for i in range(saiten):
        x = -.36 + .8 * i / (saiten - 1); yo = min(hals, key=lambda p: abs(p.x - x)).y; yu = -.84 + (x + .38) / .93 * 1.36; g = S.glut(leucht, kraft)
        if i == riss: t += [rohr([(x, yu, .02), (x + .03, yu + .3, .1), (x + .2, yu + .42, .3), (x + .12, yu + .22, .4), (x + .3, yu + .16, .5)], .016, S.glut('#ffffff', 5), seg=6), rohr([(x, yo, .02), (x - .04, yo - .18, .1), (x - .18, yo - .2, .3), (x - .1, yo - .04, .4)], .016, S.glut('#ffffff', 5), seg=6)]
        else: t.append(rohr([(x, yu, .02), (x, yo, .02)], .012, g, seg=6, fein=2))
    return leer(t)
@motiv
def schwan(mat=None, segel_=0):
    """Schwanenschiff nach rechts, Wasserlinie auf y=0."""
    m = mat or S._bsdf_wachs('#f0f6ff'); s = silber_(); t = [_rumpf(.78, .28, .34, m), rohr([(.62, .22, 0), (.86, .45, 0), (.72, .82, 0), (.62, 1.12, 0), (.78, 1.32, 0), (.96, 1.24, 0)], [.17, .125, .085, .075, .085, .09], m, seg=16), lege(kugel(.125, m, 4, form=lambda c: V((c.x * 1.25, c.y, c.z))), .93, 1.25), nach([klinge(.24, lambda q: .06 * (1 - q), .08, metall('#e8a040', .3), n=8)], (1.02, 1.23, 0), (1.3, 1.1, 0)), lege(kugel(.025, S._leucht_schwarz(), 2), .97, 1.29, .1)]
    for z in (.2, -.16): t += [lege(klinge(1.05 - i * .1, blattbreite(.13, .4), .04, m, krumm=lambda q: .16 * q * q, n=16), .36, .2 , z + i * .016, rz=74 - i * 13) for i in range(6)]
    return leer(t)
@motiv
def tanzschuh(farbe='#3f7cc4'):
    """Leichter Tanzschuh mit gebogener Spitze und Schleife, nach rechts."""
    m = S.tuch(farbe, glanz=.5); s = silber_(); n, k = 40, 20; h = fkt([.4, .42, .3, .2, .19, .3, .27, .2, .13, .09, .06]); ec = []; b = lambda q: .2 * math.sin(math.pi * min(1, .12 + q * .84)) ** .5; x = lambda q: -.62 + 1.2 * q; u = lambda q: .1 * max(0, .35 - q) + .2 * max(0, q - .72) ** 1.4 * 3
    for i in range(n + 1):
        q = i / n
        for j in range(k): a = TAU * j / k; ec.append((x(q), u(q) + (math.sin(a) + 1) / 2 * h(q), math.cos(a) * b(q)))
    t = [netz_('Schuh', ec, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n) for j in range(k)], m), rohr([(.44, .09, 0), (.58, .15, 0), (.74, .3, 0), (.78, .48, 0), (.66, .56, 0), (.59, .47, 0)], [.06, .075, .06, .045, .035, .025], m, seg=12), lege(kugel(.075, s, 3), .58, .44, .02)]
    t += [rohr([(x(q), u(q) + h(q) + .005, b(q) * f) for q, f in ((.0, .3), (.1, .55), (.22, .8), (.36, .85), (.46, .6), (.5, .1))], .034, s, seg=10), rohr([(x(q), u(q) - .01, .03) for q in (0, .2, .4, .6, .8, 1.)], [.05, .05, .045, .05, .045, .03], leder('#e8dcc8'), seg=10)]
    c = S.tuch('#f0f6ff', glanz=.5); t += [lege([lege(klinge(.27, blattbreite(.1, .65), .06, c, n=12), rz=r) for r in (74, -74)] + [lege(klinge(.24, blattbreite(.05, .7), .04, c, n=12), rz=r) for r in (150, 212)] + [kugel(.055, s, 3)], .02, .36, .2)]; return lege([leer(t)], 0, -.28)
@motiv
def signalglas(kloeppel=1):
    """Gläserne Handglocke mit Silbergriff."""
    gl = S.eis('#3a8ad0', '#f4fcff', .8, .4); s = silber_(); t = [drehen([(.0, .38), (.16, .36), (.28, .22), (.33, 0), (.38, -.25), (.52, -.45), (.48, -.46), (.33, -.24), (.26, 0)], gl, 44), lege(reif(.51, .03, s), 0, -.45, 0, rx=90), lege(reif(.34, .02, s), 0, .0, 0, rx=90), rohr([(0, .36, 0), (0, .5, 0), (0, .72, 0), (0, .9, 0)], [.06, .045, .07, .05], s, seg=14), lege(kugel(.085, s, 3), 0, .94)]
    if kloeppel: t += [lege(kugel(.1, S.glut('#ffffff', 2.4), 3), .02, -.52)]
    return leer(t)
@motiv
def saitenwelle(amp=.32, d=.05, y=0.):
    """Schwingende Saite mit Nachbildern."""
    f = lambda a: [(-1.25 + 2.5 * i / 60, y + a * math.sin(i / 60 * TAU * 1.5) * math.sin(math.pi * i / 60) ** .5, 0) for i in range(61)]; return leer([rohr(f(amp), d, silber_(.1), roh=True, seg=14), rohr(f(amp), d * 1.02, S.glut('#d8f0ff', 1.), roh=True, seg=14)] + [rohr(f(amp * a), d * .4, S.glut('#8ac0ec', 1.2), roh=True, seg=8) for a in (.45, -.15, -.65)])
@motiv
def lichtband(pts, breite=.16, farbe='#e8f4ff', kraft=1.2, keim=1.):
    """Melodie als silbernes Band."""
    return band(pts, breite, S.schliere((Z.pal[1], '#8ab8e0', farbe, '#ffffff'), kraft * 2, 3, keim, kopf=.3, rand='mitte'), fein=14)
@motiv
def ruderblatt(farbe='#b89468'):
    h = holz(farbe); return leer([rohr([(0, -.95, 0), (0, .35, 0)], .045, h, fein=3, seg=10), lege([platte([(-.05, 0), (.05, 0), (.17, .22), (.18, .6), (.1, .78), (-.1, .78), (-.18, .6), (-.17, .22)], .06, h, .02)], 0, .28, -.03), lege(reif(.055, .025, silber_(), n=20), 0, .26, 0, rx=90), lege(reif(.06, .03, silber_(), n=20), 0, -.92, 0, rx=90), kasten(-.182, .72, .182, .92, .066, silber_(), -.033)])
@motiv
def wasserringe(n=4, r=.95, kipp=70, farbe='#d8ecff', kraft=1.8): return lege([leer([reif(r * (i + 1) / n, .012 + .012 * (1 - i / n), S.glut(farbe, kraft * (1.2 - .7 * i / n))) for i in range(n)])], rx=-kipp)
@motiv
def liederrolle():
    """Pergament mit Wellenlinien, die letzte leuchtet. Keine Schrift."""
    p = S.tuch('#e4e8ec'); s = silber_(); t = [platte([(-.5, -.75), (.5, -.75), (.5, .7), (-.5, .7)], .03, p, .01)] + [lege([rohr([(-.56, 0, 0), (.56, 0, 0)], .1, S.tuch('#c8d0dc'), fein=2, seg=18), lege(kugel(.1, s, 3), -.6), lege(kugel(.1, s, 3), .6)], 0, y, .04) for y in (.72, -.76)]
    t += [rohr([(-.36 + .72 * i / 40, y + .055 * math.sin(i / 40 * TAU * 2.5 + y * 9), .06) for i in range(41)], .03 if y > -.4 else .05, S.tuch('#5a7494') if y > -.4 else S.glut('#58b8ff', 3), roh=True, seg=7) for y in (.42, .14, -.14, -.45)]; return leer(t)
@motiv
def trommel():
    s = silber_(); f = S.tuch('#f0ead8'); t = [drehen([(0, -.4), (.56, -.4), (.58, 0), (.56, .4), (0, .4)], S.tuch('#3a6a9c'), 40), lege(kugel(.56, f, 4, form=lambda c: V((c.x, c.y * .1, c.z))), 0, .4), lege(reif(.58, .05, s), 0, .4, 0, rx=90), lege(reif(.58, .05, s), 0, -.4, 0, rx=90)]
    t += [rohr([(math.sin(a) * .6, .36, math.cos(a) * .6), (math.sin(a + .22) * .62, -.36, math.cos(a + .22) * .62), (math.sin(a + .44) * .6, .36, math.cos(a + .44) * .6)], .018, S.tuch('#e8f0f8'), glatt=False, fein=2, seg=6) for a in (-1.5 + i * .44 for i in range(7))]; return leer(t)
@motiv
def kloeppel_(l=.95): return leer([rohr([(0, 0, 0), (0, -l, 0)], [.03, .045], holz('#a88460'), fein=2), lege(kugel(.11, S.tuch('#f4f0e4'), 3))])
@motiv
def saitenkranz():
    """Aufgewickelte Saiten, von einem blauen Band gehalten."""
    s = metall('#f4f8ff', .08); g = S.glut('#ffffff', 1.5); return leer([lege(reif(r, .05, m), x, y, z) for r, m, x, y, z in ((.62, s, 0, 0, 0), (.5, g, .02, -.02, .06), (.39, s, -.01, .02, .1))] + [lege([kasten(-.13, .28, .13, .74, .3, S.tuch('#1c5cb0'), -.12, .04)], rz=-40), rohr([(.6, -.1, .1), (.84, -.3, .15), (.62, -.58, .15), (.86, -.84, .1)], .045, g, seg=9)])
@motiv
def maske():
    """Zwei Fassungen eines Gesichts: links Silber, rechts Gold."""
    t = []
    for s, m in ((-1, silber_(.2)), (1, metall('#e8b850', .22))):
        n = 24; ec = []
        for i in range(n + 1):
            for j in range(n + 1): v = i / n * 2 - 1; q = j / n; w = .56 * (1 - abs(v * .98) ** 2.6) ** .6 * (1 if v > 0 else 1 - .28 * v * v); x = q * w; z = .34 * (1 - q ** 2) ** .5 * (1 - .4 * v * v) + .12 * math.exp(-(q * 6) ** 2 - ((v + .02) * 3.4) ** 2); ec.append((s * x, v * .85, z))
        t.append(netz_('Maske', ec, [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)], m))
        d = S._leucht_schwarz(); t += [lege(klinge(.3, blattbreite(.09, .5), .06, d, n=12), s * .11, .17, .32, rz=-s * 82, ry=s * 22), rohr([(0, -.36, .36), (s * .12, -.38 + (.0 if s < 0 else .02), .34), (s * .25, -.36 + (-.14 if s < 0 else .12), .27)], [.04, .035, .008], d, seg=8)]
    return leer(t + [rohr([(0, .84, .2), (0, .3, .38), (0, 0, .5), (0, -.4, .37), (0, -.84, .2)], .02, S.glut('#d8f0ff', 2.4), seg=7)])
@motiv
def halle():
    """Säulenbogen, der den Klang zurückwirft."""
    s = S.stein('#9ab0c8'); t = []
    for q, z in ((1., .3), (.74, -.1), (.5, -.5)): t.append(rohr([(x * q, y * q - .85 * q + (1 - q) * -.1, z) for x, y in _bogen(.82, 1.75)], .1 * q, s, roh=True, seg=12))
    return leer(t)
@motiv
def tasse():
    s = silber_(); p = S._bsdf_wachs('#dce8f4'); return leer([drehen([(0, -.42), (.24, -.42), (.28, -.36), (.42, -.12), (.48, .2), (.43, .2)], p, 40), lege(reif(.46, .025, s), 0, .2, 0, rx=90), lege(kugel(.43, S.edelstein('#c88838', '#fff0c0', .8), 3, form=lambda c: V((c.x, c.y * .06, c.z))), 0, .13), lege(reif(.2, .045, p, n=36), .52, -.06), lege(drehen([(0, 0), (.6, .04), (.66, .1), (.6, .08), (0, .05)], s, 44), 0, -.5)])
