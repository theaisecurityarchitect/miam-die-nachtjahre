"""Weitere Motive für neue Fähigkeiten und Gaben."""
from symbol_szene import *
@motiv
def horn(mat=None):
    """Rufhorn, Schalltrichter rechts oben."""
    g = metall(GOLD, .24); m = mat or S._hornhaut(); p = [(-.75, .1, 0), (-.6, -.25, .05), (-.2, -.45, .1), (.25, -.25, .15), (.5, .2, .25)]; t = [rohr(p, [.035, .07, .12, .18, .3], m, seg=24, fein=14), rohr([p[0], (-.79, .2, 0)], [.05, .06], g, seg=12), rohr([(.47, .15, .24), (.52, .23, .26)], [.3, .33], g, seg=28, fein=2), rohr([(-.28, -.43, .09), (-.12, -.44, .11)], [.125, .14], g, seg=20, fein=3), rohr([(.2, -.29, .14), (.28, -.22, .16)], [.18, .2], g, seg=20, fein=3)]
    t.append(rohr([(-.2, -.38, .16), (-.1, .1, .1), (.12, .1, .12), (.25, -.1, .2)], .018, leder('#6b3a24'), seg=6)); return leer(t)
@S.stoff
def _hornhaut(): n = rausch(3, 5, .5); return S._bsdf(mix(n.glatt(.3, .7), '#e6d3a8', '#6b4a28'), 0, .3, .6, kante=.3, lack=.4)
S._hornhaut = _hornhaut
@motiv
def herz(mat=None, r=.55):
    m = mat or FEST['blut'](); bm = lambda c: c
    def f(c):
        x, y, z = c / r; y2 = y * 1.05 + .62 * abs(x) ** .9 * (1 - abs(x) * .42) - .22; return V((x * 1.08 * (1 if y > 0 else 1 - .12 * abs(y)), y2, z * (.62 + .1 * y))) * r
    t = [kugel(r, m, 5, form=f)]; t += [rohr([(-.1 * r, .55 * r, -.05), (-.14 * r, .9 * r, 0), (.1 * r, 1.12 * r, 0), (.42 * r, 1.0 * r, 0)], [.17 * r, .16 * r, .14 * r, .13 * r], m, seg=14), rohr([(.25 * r, .6 * r, -.05), (.35 * r, .85 * r, -.1), (.7 * r, .9 * r, -.1)], [.12 * r, .1 * r, .09 * r], m, seg=12)]; return leer(t)
@motiv
def dolch(mat=None, leucht=None, griff=None, l=.95):
    """Schmaler Dolch mit Blattparier, Klinge nach +Y."""
    g = metall('#8a7a9c', .28); t = [klinge(l, lambda q: .095 * (min(1, .55 + q * 2.2)) * (1 - q ** 2.4), .035, mat or metall('#3c3548', .2), hohl=.3), rohr([(0, 0, 0), (0, -.36, 0)], [.036, .046], griff or leder('#231820'), fein=3), lege(kugel(.055, g, 2), 0, -.4)] + [rohr([(0, 0, 0), (.13 * s, -.01, 0), (.22 * s, .08, 0)], [.045, .035, .004], g, seg=8) for s in (-1, 1)]
    if leucht: t.append(lege(klinge(l * .8, lambda q: .014, .038, leucht), 0, .04))
    return leer(t)
@motiv
def kerze(h=1.0, r=.13, flamme=.5, farben=None):
    @S.stoff
    def wachs(): 
        tc = K.n('ShaderNodeTexCoord'); sp = K.n('ShaderNodeSeparateXYZ'); K.t.links.new(tc.outputs['Object'], sp.inputs[0]); y = K(sp.outputs[1]); return S._bsdf('#f2e4c4', 0, .4, .5, kante=.1, leucht='#ff9a30', leuchtkraft=y.glatt(-.45, .02) * .9, dunkel=.4)
    t = [drehen([(r * 1.02, -h), (r, -h * .5), (r, -.04), (r * .92, 0), (r * .6, -.03), (0, -.05)], wachs(), 28)]
    for i in range(6): w = zufall(0, TAU); l = zufall(.12, .5) * h; t.append(rohr([(math.cos(w) * r * .95, 0, math.sin(w) * r * .95), (math.cos(w) * r * 1.03, -l * .6, math.sin(w) * r * 1.03), (math.cos(w) * r * 1.03, -l, math.sin(w) * r * 1.03)], [.02, .022, .032], wachs(), seg=8))
    t += [rohr([(0, -.05, 0), (.01, .06, 0)], .012, tuch('#1a1010'), seg=6), lege(zunge(flamme, flamme * .3, S.flammen(farben or FEUER, 5., .6, 2., .5)), 0, .0, .03)]; return leer(t)
@motiv
def pilz(h=.8, farbe='#5a2f8c', leucht=None):
    g = leucht or S.glut(Z.pal[2], 3.); m = S._bsdf_pilz(farbe); t = [rohr([(0, -h, 0), (.03, -h * .5, 0), (0, 0, 0)], [.12 * h, .085 * h, .1 * h], S.haut('#cbb8d8'), seg=14), drehen([(.0, .42 * h), (.2 * h, .38 * h), (.38 * h, .22 * h), (.48 * h, .0), (.45 * h, -.05 * h)], m, 36), drehen([(.45 * h, -.05 * h), (.2 * h, .02 * h), (0, .03 * h)], g, 36)]
    for i in range(9): w = TAU * i / 9 + zufall(0, .4); q = zufall(.15, .8); rr = .48 * h * math.sin(q * 1.4); t.append(lege(kugel(.045 * h * zufall(.7, 1.3), g, 2, form=lambda c: V((c.x, c.y * .5, c.z))), math.cos(w) * rr, .42 * h * math.cos(q * 1.45), math.sin(w) * rr))
    return leer(t)
@S.stoff
def _bsdf_pilz(f): n = rausch(5, 4); return S._bsdf(mix(n.glatt(.3, .7) * .6, f, misch(f, '#08040c', .6)), 0, .75, .2, kante=.2, leucht=f, leuchtkraft=.35)
S._bsdf_pilz = _bsdf_pilz
@motiv
def fangfalle():
    """Dornenkranz als Schlinge, flach liegend gedacht."""
    p = [(math.cos(w) * .62, math.sin(w) * .62, .05 * math.sin(w * 3)) for w in (TAU * i / 13 for i in range(13))]; return leer([dornranke(p + [p[0]], .06, '#5a4a2c', '#e0cfa0', 26, 6), seil([(math.cos(w) * .5, math.sin(w) * .5, .03) for w in (TAU * i / 16 for i in range(16))], .035, '#c9a86a', 0, 1)])
@motiv
def koecher():
    """Köcher voller Pfeile, Öffnung oben."""
    l = leder('#6b4026'); g = metall(SILBER, .22); t = [drehen([(.16, -.85), (.2, -.8), (.24, -.2), (.29, .3), (.27, .3), (.22, .0)], l, 30), drehen([(.17, -.9), (.21, -.86), (.215, -.74), (.17, -.72)], g, 30), drehen([(.285, .2), (.315, .24), (.32, .32), (.27, .35)], g, 30)] + [lege(klinge(.6, blattbreite(.09, .4), .04, g, n=14), .0, -.62, .22, rx=4)]
    for i in range(7): x, z = zufall(-.17, .17), zufall(-.15, .12); t.append(lege(pfeil(1.2, None, ('#d8d2e8', '#a99ae0', '#e8e4f4')[i % 3]), x, -.42 + zufall(-.1, .12), z, rz=180 + x * 60))
    return leer(t)
@motiv
def spinnrad():
    h = holz('#8a5a34'); g = metall(GOLD); t = [lege(reif(.52, .05, h, n=56), .1, .1), lege(reif(.44, .014, g, n=48, seg=8), .1, .1, .04), lege(kugel(.085, g, 3), .1, .1)] + [lege([rohr([(0, .06, 0), (0, .3, 0), (0, .5, 0)], [.02, .034, .018], h, fein=3)], .1, .1, rz=45 * i) for i in range(8)]
    t += [rohr([(.1, .1, .1), (.28, -.4, .12), (.42, -.86, .15)], .04, h), rohr([(.1, .1, -.1), (-.02, -.4, -.12), (-.12, -.86, -.15)], .04, h), rohr([(-.75, -.5, 0), (0, -.44, 0), (.6, -.42, 0)], .05, h), rohr([(-.68, -.5, 0), (-.68, .1, 0)], .035, h), rohr([(-.68, -.5, .1), (-.76, -.88, .12)], .035, h), lege(spindel('#7fe0c0', .8), -.68, .3, .02, gr=.42)]
    t += [rohr([(-.68, .32, .06), (-.3, .5, .06), (.02, .61, .03)], .014, S.glut(Z.pal[2], 3), seg=6)]; return leer(t)
@motiv
def prisma(r=.5):
    m = S.edelstein('#dfe8ff', '#ffffff', .5); u = [(math.cos(w) * r, math.sin(w) * r) for w in (math.pi / 2, math.pi / 2 + TAU / 3, math.pi / 2 + 2 * TAU / 3)]; return lege([lege(platte(u, .5, m, .03), 0, 0, -.25)], ry=24, rx=10)
@motiv
def krone(zacken=7, mat=None, gebrochen=0):
    m = mat or metall('#6a5a80', .22); t = [lege(reif(.5, .045, m, n=56), 0, -.2, rx=90), lege(reif(.5, .03, m, n=56), 0, -.08, rx=90)]
    for i in range(zacken):
        w = TAU * (i + .25) / zacken; c, s = math.cos(w), math.sin(w)
        if gebrochen and i in (1,): continue
        t += [rohr([(c * .5, -.2, s * .5), (c * .58, .15, s * .58), (c * .5, .42, s * .5), (c * .4, .58, s * .4)], [.045, .04, .025, .003], m, seg=8), lege(kugel(.05, S.edelstein('#8a30e0', '#f0c8ff', 1.4), 2), c * .53, -.13, s * .53)]
    return lege([leer(t)], rx=18)
@motiv
def fussspur(mat=None):
    """Leichter Tritt: spitzes Blatt und Ferse."""
    m = mat or S.glut(Z.pal[2], 2.4); a = weich([(0, .8), (.03, .74), (.19, .38), (.2, .14), (.08, -.14), (0, -.2), (-.08, -.14), (-.17, .14), (-.14, .4)], 6, True); b = weich([(0, -.3), (.11, -.42), (.1, -.58), (0, -.7), (-.1, -.58), (-.11, -.42)], 6, True); return leer([platte([(p.x, p.y) for p in a], .05, m, .015), platte([(p.x, p.y) for p in b], .05, m, .015)])
@motiv
def gelege(n=11):
    @S.stoff
    def ei(): f = rand_(.45); k = rausch(4, 4, .6); return S._bsdf('#3a2a48', 0, .25, .6, leucht=verlauf(f, (0., misch(Z.pal[3], '#000000', .25)), (.4, misch(Z.pal[3], '#000000', .75)), (1., '#1a0a28')), leuchtkraft=k.glatt(.42, .66) * 1.3, kante=.1, lack=.6)
    q = random.Random(4); t = [lege(kugel(.24, ei(), 4, form=lambda c: V((c.x, c.y * 1.25, c.z))), *((0, 0, .15) if i == 0 else (math.cos(i * 2.4) * .16 * math.sqrt(i) * 1.15, math.sin(i * 2.4) * .16 * math.sqrt(i) * 1.05, .1 - .035 * i)), rz=q.uniform(-40, 40), gr=q.uniform(.75, 1.1)) for i in range(n)]
    return leer(t + [lege(netz(.95, 9, 4, .012, S.glut('#d8c8f0', .9)), 0, 0, .1 - .35)])
@motiv
def wurzel(n=7, mat=None, l=.95, keim=2, leucht=None):
    """Wurzelwerk, das von oben in die Tiefe greift."""
    q = random.Random(keim); m = mat or holz('#7a5636'); t = [rohr([(0, .95, 0), (.03, .5, 0), (0, .15, 0)], [.17, .15, .2], m, seg=14)]
    for i in range(n):
        x = (i / (n - 1) - .5) * 2; e = (x * .85, -.75 + abs(x) * .5 + q.uniform(-.1, .1), q.uniform(-.2, .3)); mi = (x * .42 + q.uniform(-.1, .1), -.12 + q.uniform(-.1, .08), q.uniform(0, .25)); t.append(rohr([(x * .08, .25, .02), mi, (e[0] * .8 + q.uniform(-.1, .1), (mi[1] + e[1]) / 2, e[2]), e], [.09, .065, .035, .004], m, seg=9))
        for s in (-1, 1): t.append(rohr([mi, (mi[0] + s * .14, mi[1] - .16, mi[2] + .05), (mi[0] + s * .2, mi[1] - .36, mi[2])], [.035, .022, .002], m, seg=7))
    if leucht: t.append(lege(kugel(.1, leucht, 3), 0, .12, .25))
    return leer(t)
@motiv
def spiegel(r=.55):
    g = metall(SILBER, .2); u = [(math.cos(w) * r * .82, math.sin(w) * r * 1.1) for w in (TAU * i / 48 for i in range(48))]; return leer([platte(u, .04, S.eis('#2a7fc0', '#e8fbff', .8), .01), rohr([(*p, .03) for p in u], .055, g, roh=True, zu=True)] + [lege(klinge(.32, blattbreite(.07), .04, g, n=12), 0, r * 1.08, .03), rohr([(0, -r * 1.1, .02), (0, -r * 1.75, .02)], [.05, .06], g)] + [rohr([(.08, .1, .07), (.08 + math.cos(w) * .16, .1 + math.sin(w) * .2 + .03 * (i % 2), .07), (.08 + math.cos(w + .25) * .3, .1 + math.sin(w + .25) * .4, .07)], [.012, .008, .001], S.glut('#ffffff', 2.), seg=5, fein=1, glatt=False) for i, w in enumerate((.3, 1.2, 2.2, 3., 3.9, 4.6, 5.6))])
@motiv
def ohrhand(): return hand('segen')
@motiv
def stimmgabel(): return None
@motiv
def rad(r=.6, speichen=8):
    """Sonnenrad mit Klingenkranz."""
    g = metall(GOLD, .2); t = [reif(r, .06, g, n=64), reif(r * .62, .03, S.glut('#ffd060', 4), n=48), stern(r * .55, g, 8, .35, .14)] + [lege([lege(klinge(r * .5, lambda q: r * .15 * (1 - q) ** .8, .04, g, krumm=lambda q: .12 * q * q, n=14), 0, r)], rz=360 * i / speichen) for i in range(speichen)] + [lege([rohr([(0, 0, 0), (0, r, 0)], .025, g, fein=2)], rz=360 * i / speichen) for i in range(speichen)]; return leer(t)
@motiv
def patrone(): return None
@motiv
def ahnin(farbe='gewebe'): return geist(farbe)
@motiv
def gluthammer(l=1.3): return hammer(l, metall('#8a8e9a', .32), S.glut('#ff6a10', 5))
@motiv
def ruhestein(n=4):
    """Stapel glatter Steine."""
    t = []; y = -.7
    for i in range(n): r = .46 - i * .09; h = r * .42; t.append(lege(kugel(r, S.stein(('#8a7a68', '#6d6660', '#9a8a70', '#74706c')[i % 4]), 4, form=lambda c, h=h, r=r: V((c.x, c.y * .46, c.z * .8))), zufall(-.05, .05), y + h, 0, rz=zufall(-5, 5))); y += h * 2.05
    return leer(t)
@motiv
def risslinie(farbe='#ff6a10', breite=.17):
    """Erdspalt, der auf den Betrachter zuläuft."""
    n = 26; l, r = [], []; p = []
    for i in range(n + 1): q = i / n; z = -3 + q * 5; x = .32 * math.sin(q * 9) * (1 - q * .3) + zufall(-.05, .05); w = breite * (.35 + q * 1.1) * zufall(.7, 1.25); p.append((x, z, w))
    y = -.52; ec = []; fl = []
    for x, z, w in p: ec += [(x - w, y, z), (x + w, y, z)]
    fl = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; t = [netz_('Riss', ec, fl, S.glut(farbe, 4.))]
    for x, z, w in p[3:]:
        for s in (-1, 1): t.append(lege(fels(w * zufall(.7, 1.2) + .05, S.stein('#7a6450'), None, 14, (1, 1.2, .9)), x + s * w * 1.25, y + .03, z, rz=-s * 25))
    return leer(t)
