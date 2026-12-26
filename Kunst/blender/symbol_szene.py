"""Szenensprache: ein Symbol ist ein kurzer Text aus Motiven, getrennt durch ';' oder Zeilen.

  speer von=.6,.6,1 bis=1.2,1.2,2 leucht=@glut:#ffc070:3 ; schweif pts=-.9,-.5|0,.7|.9,-.2 breite=.6 ; funken n=40 m=.5,.5

Jedes Motiv kennt: x y z rx ry rz gr (setzen) oder von=/bis= rolle= (ausrichten, Achse +Y).
Vielfach: n=5 mit faecher=80 (Grad), kranz=.7 (Halbmesser, innen=1 dreht nach innen) oder streu=dx,dy,dz (wirr=Grad, spiel=Größe).
@name:farbe:zahl ist ein Stoff; Farben: #rrggbb oder tief mittel hell rand (aus dem Element) .
"""
from symbol_teile import *
import symbol as S
MOTIVE = {}
def motiv(f): MOTIVE[f.__name__.strip('_')] = f; return f
for q in (speer, speerblatt, schwert, pfeil, bogen, stab, hammer, schere, nadel, spindel, schild, tuchbahn, laterne, feuer, fackel, zunge, hand, figur, kopf, feder, fluegel, falke, spinne, netz, mond, baum, boden, eisgruppe, kristall, fels, flocke, tropfen, auge, amboss, stern, kugel, reif, klinge, licht): MOTIVE[q.__name__] = q
STOFF = {q: getattr(S, q) for q in 'metall leder holz tuch stein haut eis edelstein glut dunst flammen schatten obsidian'.split()}
STOFF['garn'] = garn
FEST = {'silber': lambda: metall(SILBER, .2), 'gold': lambda: metall(GOLD, .24), 'eisen': lambda: metall(EISEN, .36), 'bronze': lambda: metall(BRONZE, .32), 'nachtglas': lambda: metall('#1c1430', .12, alt=.1), 'elfeuer': lambda: flammen(farbfeuer(Z.el)), 'knochen': lambda: stein('#d8c8a4')}
def farbwort(w): return dict(tief=Z.pal[0], mittel=Z.pal[1], hell=Z.pal[2], rand=Z.pal[3]).get(w, w)
def wert_(t):
    if t.startswith('@'):
        n, *a = t[1:].split(':')
        if n in FEST: return FEST[n]()
        return STOFF[n](*[float(x) if x.replace('.', '').replace('-', '').isdigit() else farbwort(x) for x in a])
    if '|' in t: return [tuple(float(x) for x in p.split(',')) for p in t.split('|')]
    try:
        if ',' in t: return tuple(float(x) for x in t.split(','))
        return float(t) if '.' in t else int(t)
    except ValueError: return farbwort(t)
SETZEN = ('x', 'y', 'z', 'rx', 'ry', 'rz', 'gr')
def szene(text):
    """Baut alle Motive eines Textes und gibt sie als Liste zurück."""
    aus = []
    for zeile in text.replace('\n', ';').split(';'):
        w = zeile.split()
        if not w: continue
        k = {}; name = w[0]
        for t in w[1:]: a, b = t.split('=', 1); k[a] = wert_(b)
        f = MOTIVE[name]
        if name in ('funken', 'schein', 'rauch', 'licht'): o = f(**k); aus.append(o) if o else 0; continue
        s = {a: k.pop(a) for a in SETZEN if a in k}; von, bis, rolle = k.pop('von', None), k.pop('bis', None), k.pop('rolle', 0)
        n, faecher, kranz, innen, streu, wirr, spiel = k.pop('n', 1) if any(q in k for q in ('faecher', 'kranz', 'streu')) else 1, k.pop('faecher', None), k.pop('kranz', None), k.pop('innen', 0), k.pop('streu', None), k.pop('wirr', 0), k.pop('spiel', 0); ab = k.pop('ab', 0) if kranz is not None else 0
        def eins():
            o = f(**k)
            if von is not None and bis is not None: return nach([o], von, bis, rolle, s.get('gr', 1))
            return o
        if n == 1 and faecher is None and kranz is None and streu is None: o = eins(); aus.append(lege([o], **s) if von is None else o); continue
        kinder = []
        for i in range(n):
            o = eins(); q = i / max(n - 1, 1) - .5; g = 1 + zufall(-spiel, spiel)
            if faecher is not None: kinder.append(lege([o], rz=-q * faecher, z=-abs(q) * .1, gr=g))
            elif kranz is not None: a = 360 * i / n + ab + (zufall(-wirr, wirr) if wirr else 0); c = math.radians(a + 90); kinder.append(lege([o], math.cos(c) * kranz, math.sin(c) * kranz, zufall(-.05, .05), rz=a + (180 if innen else 0), gr=g))
            else: kinder.append(lege([o], *(zufall(-d, d) for d in streu), rx=zufall(-wirr, wirr) * .5, ry=zufall(-wirr, wirr), rz=zufall(-wirr, wirr), gr=g))
        aus.append(lege(kinder, **({} if von is not None else s)))
    return aus
MOTIVE['funken'] = lambda n=40, m=(0, 0), weit=1., farbe=None, zug=0., gr=1., hinten=0, richtung=None, hell=1.: funken(n, m, weit, farbe, zug, gr, not hinten, richtung, hell)
MOTIVE['schein'] = lambda x=0, y=0, r=.2, farbe=None, kraft=1., hinten=0, kreuz=0.: schein(x, y, r, farbe, kraft, not hinten, kreuz)
MOTIVE['rauch'] = lambda m=(0, -.3), weit=.9, farbe=None, dicht=.6, vorn=0, keim=None: rauch(m, weit, farbe, dicht, bool(vorn), keim)
MOTIVE['blitz'] = lambda a=(0, 1), b=(0, -1), d=.035, farbe=None, kraft=7., aeste=3, zack=.16: blitz(a, b, d, farbe, kraft, aeste, zack)

# ------------------------------------------------------------------ Bewegung und Licht
@motiv
def schweif(pts=((-.9, -.5), (0, .7), (.9, -.2)), breite=.5, farbe=None, kraft=5., streif=8., keim=1., seite=1., mitte=0):
    """Hiebspur; mitte=1: Zugspur mit weichen Rändern."""
    return band(pts, breite, schliere(FEUER if farbe == 'feuer' else farbfeuer(farbe or Z.el), kraft, streif, keim, rand='mitte' if mitte else 'aussen'), fein=16, seite=0 if mitte else seite)
@motiv
def flammenzug(pts=((-.9, -.5), (0, .7), (.9, -.2)), breite=.5, farbe=None, kraft=5., gross=1., keim=1.):
    """Feuerschweif entlang einer Linie, vorn am dichtesten."""
    return band(pts, breite, flammen(FEUER if (farbe or Z.el) == 'feuer' else farbfeuer(farbe or Z.el), kraft, gross, keim, offen=True), fein=14)
@motiv
def strahl(a=(-.9, -.9), b=(.8, .8), breite=.3, farbe=None, kraft=5., kern=.035):
    e = farbe or Z.el; f = FEUER if e == 'feuer' else farbfeuer(e); return leer([band([a, tuple((p + q) / 2 for p, q in zip(v3(a), v3(b))), b], breite, schliere(f, kraft, 6, 3., kopf=.6, rand='mitte')), rohr([a, b], [kern * .4, kern], glut(PAL[e][2], kraft * 1.6), seg=8, fein=8)])
@motiv
def welle(r=.8, breite=.3, farbe=None, kraft=4., keim=1., kipp=62, streif=5.):
    """Druckwelle am Boden: liegender Ring."""
    e = farbe or Z.el; n = 72; p = [(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, 0) for i in range(n + 1)]; m = schliere(FEUER if e == 'feuer' else farbfeuer(e), kraft, streif, keim, kopf=0); ec, uvs, fl = [], [], []
    for i in range(n + 1):
        c = V(p[i % n]) / r
        for k in range(5): q = k / 4; ec.append(c * (r - breite * (1 - q))); uvs.append((i / n, q))
    for i in range(n): fl += [(i * 5 + k, i * 5 + k + 1, i * 5 + k + 6, i * 5 + k + 5) for k in range(4)]
    return lege([netz_('Welle', ec, fl, m, True, uvs)], rx=-kipp)
@motiv
def strudel(r=.95, arme=5, windung=.8, breite=.3, farbe=None, kraft=4., kipp=0, feuer=0, dreh=1):
    """Arme, die sich in die Mitte drehen."""
    t = []; e = farbe or Z.el; f = FEUER if e == 'feuer' else farbfeuer(e)
    for a in range(arme):
        p = [(math.cos(a * TAU / arme + dreh * q * windung * TAU) * r * (1 - q) ** .8, math.sin(a * TAU / arme + dreh * q * windung * TAU) * r * (1 - q) ** .8, q * .15) for q in (i / 22 for i in range(22))]
        t.append(band(p, lambda q: breite * (1 - q * .8), flammen(f, kraft, 1.2, a * 3., offen=True) if feuer else schliere(f, kraft, 5, a * 2.7, kopf=.5, rand='mitte'), fein=3))
    return lege([leer(t)], rx=-kipp)
@motiv
def windhose(h=1.7, r=.6, farbe=None, kraft=1.7, n=11):
    t = []; e = farbe or Z.el; w = 6; k = w * 26
    for a, kr in ((0, kraft), (math.pi, kraft * .6)):
        f = lambda q: V((math.cos(a + q * w * TAU) * r * (.1 + q ** 1.5 * .95) + math.sin(q * 5) * .12, -h / 2 + q * h + .05 * math.sin(a + q * w * TAU), math.sin(a + q * w * TAU) * r * (.1 + q ** 1.5 * .95)))
        t.append(band([f(i / k) for i in range(k + 1)], lambda q: .07 + .2 * q, schliere(farbfeuer(e), kr, 7, 2. + a, kopf=0, rand='mitte'), fein=1, richtung=(.12, 1, 0)))
    return leer(t)
@motiv
def huelle(r=.9, farbe=None, kraft=1.6, hart=2., hoch=1.): 
    """Schutzkuppel: nur der Rand leuchtet."""
    @S.stoff
    def saum(f, kr, h): q = rand_(.5); v = rausch(3., voronoi=True); return S._leucht(f, kr, ((q ** h) * 1.1 + (1. - v.glatt(0., .04)) * q * .5).sat() * .85)
    return kugel(r, saum(farbe or Z.pal[2], kraft, hart), 4, form=lambda c: V((c.x, c.y * hoch, c.z * .7)))
@motiv
def faden(pts=((-.9, 0), (.9, 0)), d=.02, farbe=None, kraft=2.6, zu=0): return rohr(pts, d, glut(farbe or Z.pal[2], kraft, misch(farbe or Z.pal[2], '#ffffff', .6)), seg=8, fein=12, zu=bool(zu))
@motiv
def seil(pts=((-.9, 0), (.9, 0)), d=.05, farbe=None, leucht=.5, zu=0, litzen=3):
    """Gedrehtes Garn."""
    p = weich(pts, 16, bool(zu)); n = len(p); t = []; m = garn(farbe or Z.pal[2], leucht); dr = max(1, round(n / 11))
    for l in range(litzen):
        q = []
        for i in range(n):
            ta = ((p[(i + 1) % n] if zu else p[min(i + 1, n - 1)]) - (p[i - 1] if zu or i else p[0])).normalized(); a = ta.cross(V((0, .02, 1))).normalized(); b = ta.cross(a); w = TAU * (l / litzen + dr * i / n * (2 if zu else 2)); q.append(p[i] + (a * math.cos(w) + b * math.sin(w)) * d * .55)
        t.append(rohr(q, d * .62, m, seg=8, roh=True, zu=bool(zu)))
    return leer(t)
@motiv
def knoten(r=.55, d=.09, farbe=None, leucht=.5, p=2, q=3, enden=0):
    """Verschlungener Knoten."""
    pts = [((1 + .42 * math.cos(q * w)) * math.cos(p * w) * r * .75, (1 + .42 * math.cos(q * w)) * math.sin(p * w) * r * .75, .34 * r * math.sin(q * w)) for w in (TAU * i / 40 for i in range(40))]; return seil(pts, d, farbe, leucht, 1)
@S.stoff
def sonnenhaut(a='#ff7a08', b='#ffe27a', kraft=2.4): n = rausch(3.4, 6, 1.6); f = rand_(.4); return S._leucht(mix((n.glatt(.35, .68) * .75 + f * .35).sat(), b, a), kraft)
STOFF['sonnenhaut'] = sonnenhaut
@motiv
def schleiertuch(farbe='#6a3aa8'):
    """Gesichtsschleier: Tuch über Nase und Mund, Goldsaum oben."""
    ec, fl = [], []; n = 40; f = lambda u, v: V((u * (.36 + .22 * v ** 1.4), -.27 - v * 1.0 + (1 - u * u) * .05, .5 * math.sqrt(max(0, 1 - u * u * .97)) + .05 * math.sin(u * 11 + v * 2) * v + .04 + .1 * v))
    for i in range(n + 1): ec += [f(k / n * 2 - 1, i / n) for k in range(n + 1)]
    fl = [(i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k) for i in range(n) for k in range(n)]; o = netz_('Schleier', ec, fl, S.tuch(farbe, glanz=.6)); o.modifiers.new('d', 'SOLIDIFY').thickness = .02
    return leer([o, rohr([f(k / 20 * 2 - 1, 0) + V((0, 0, .02)) for k in range(21)], .02, metall(GOLD), roh=True, seg=6)] + [lege(tropfen(.03, S.edelstein('#b070ff', '#ffffff', 1.)), *(f(u, 0) + V((0, -.06, .05)))) for u in (-.6, -.3, 0, .3, .6)])
@motiv
def sonne(r=.42, strahlen=12, mat=None, glueh=None):
    t = [kugel(r, sonnenhaut(), 4)] if not mat else [kugel(r, mat, 4)]
    for i in range(strahlen): t.append(lege([lege(klinge(r * (1.25 if i % 2 == 0 else .75), lambda q: r * .2 * (1 - q) ** .8, .04, metall(GOLD, .2), krumm=lambda q: math.sin(q * 5) * .035, n=18), 0, r * 1.08)], rz=360 * i / strahlen))
    return leer(t + [reif(r * 1.06, r * .07, metall(GOLD))])
@motiv
def schlund(r=.62, farbe=None):
    """Schwarzes Loch mit glühendem Rand."""
    @S.stoff
    def schwarz(): return S._leucht((0., 0., 0.), 1.)
    return leer([kugel(r * .62, schwarz(), 4), reif(r * .66, .035, S.glut(farbe or Z.pal[2], 5)), strudel(r * 1.75, 6, .55, .34, None, 3.)])
@motiv
def phiole(farbe='#7fe03c', gr_=1.):
    """Bauchige Flasche mit leuchtendem Inhalt."""
    @S.stoff
    def saft(f): q = rand_(.4); return S._bsdf(misch(f, '#000000', .4), 0, .08, .9, leucht=verlauf(q, (0., misch(f, '#ffffff', .12)), (.7, f), (1., misch(f, '#000000', .7))), leuchtkraft=.95, kante=0., dunkel=.2, lack=1.)
    g = metall(SILBER, .2); t = [drehen([(0, -.62), (.22, -.6), (.4, -.42), (.45, -.2), (.38, .02), (.2, .2), (.13, .3), (.12, .5), (.16, .54)], saft(farbe)), drehen([(.15, .24), (.19, .27), (.15, .32)], g), drehen([(.15, .5), (.2, .53), (.2, .57), (.13, .6)], g), drehen([(.0, .8), (.09, .78), (.12, .68), (.09, .58), (0, .58)], holz('#7a5030'))]
    t += [rohr([(.14 * s, .28, .06), (.42 * s, .02, .22), (.4 * s, -.38, .24), (0, -.62, .14)], [.024, .03, .026, .02], g, seg=8) for s in (-1, 1)]; return leer(t)
@motiv
def dornranke(pts=((-.9, -.6), (-.2, .1), (.3, -.2), (.9, .6)), d=.07, farbe='#3c5a34', dorn='#d8c89a', n=13, blatt=4):
    m = holz(farbe); k = S.metall(dorn, .4); p = weich(pts, 14); t = [rohr(pts, [d * .9, d, d * .8, d * .45], m, seg=10, fein=14)]
    for i in range(n): j = int((i + .5) / n * (len(p) - 1)); r = (p[min(j + 1, len(p) - 1)] - p[j]).normalized(); s = V((-r.y, r.x, 0)) * (1 if i % 2 else -1) + V((0, 0, zufall(0, .7))) + r * .35; t.append(rohr([p[j], p[j] + s.normalized() * d * 1.6, p[j] + s.normalized() * d * 3. + r * d * .9], [d * .62, d * .34, .001], k, seg=7))
    for i in range(blatt): j = int((i + 1) / (blatt + 1) * (len(p) - 1)); t.append(nach(klinge(.3, blattbreite(.085, .4), .02, S.tuch('#5f8f4a'), krumm=lambda q: .05 * math.sin(q * 3), n=14), p[j], p[j] + V((zufall(-1, 1), zufall(-.2, 1), .5))))
    return leer(t)
@motiv
def zweig(blaetter=9, farbe='#6fae54', l=1.6, blume=None):
    """Heilkraut: Stiel mit Blattpaaren, oben Knospe."""
    m = S.tuch(farbe, glanz=.5); st = S.holz('#5d7a3c'); k = lambda q: .1 * math.sin(q * 3); t = [rohr([(k(q), -l / 2 + q * l, 0) for q in (0, .25, .5, .75, 1)], [.035, .03, .022, .014], st)]
    for i in range(blaetter):
        q = .16 + .76 * i / (blaetter - 1); s = 1 if i % 2 else -1; g = .62 * (1.05 - q * .62); b = klinge(g, blattbreite(g * .27, .42), .025, m, krumm=lambda u, g=g, s=s: s * .12 * g * u * u, n=18); t.append(lege([leer([b, rohr([(s * .12 * g * (u / 6) ** 2, g * u / 6 * .92, .028) for u in range(7)], [.011, .003], S.tuch('#cfe8a8'), seg=5, roh=True)])], k(q), -l / 2 + q * l, .03 * s, rz=-s * (72 - q * 38), ry=s * 24, rx=12))
    if blume: t.append(lege([lege(klinge(.26, blattbreite(.07, .55), .03, S.glut(blume, 1.4), n=10), rz=72 * i, rx=0) for i in range(5)] + [kugel(.06, S.glut('#ffe08a', 4), 2)], k(1), l / 2, .06))
    return leer(t)
@motiv
def geist(farbe=None, l=1.6, b=.42, augen=1):
    """Seele: Lichtgestalt mit wehendem Schweif, Kopf oben."""
    e = farbe or Z.el; f = farbfeuer(e); c = PAL[e][2]
    @S.stoff
    def huelle_(cc): q = rand_(.5); return S._leucht(cc, 1.9, ((q ** 1.4) * .85 + .16).sat())
    t = [lege(kugel(.23, huelle_(c), 4, form=lambda v: V((v.x * .9, v.y * 1.2, v.z * .8))), 0, .45, .08), band([(0, .5, 0), (.02, .1, 0), (-.1, -.35, 0), (.12, -.75, 0), (-.08, -1.05, 0)], [b * 1.1, b * 1.7, b * 1.2, b * .7, .05], S.flammen(f, 3., .9, 3.3, .6), fein=14)]
    t += [band([(.08 * s, .22, .1), (.36 * s, .1, .14), (.52 * s, .3, .16), (.6 * s, .52, .1)], [.2, .16, .12, .03], S.flammen(f, 2.6, 1.2, 5. + s, .5), fein=12) for s in (-1, 1)]
    if augen: t += [lege(kugel(.035, S.glut('#ffffff', 7), 2, form=lambda v: V((v.x * .8, v.y * 1.5, v.z))), .08 * s, .46, .28) for s in (-1, 1)]
    return leer(t)
@motiv
def haube(farbe='#241536', augen=None, saum=None, gesicht=None):
    """Kapuze mit Dunkel darin; augen = Leuchtfarbe."""
    m = S.tuch(farbe); u = weich([(0, .92), (.42, .62), (.56, .12), (.5, -.35), (.84, -.95), (0, -1.1)], 8); u = [(p.x, p.y) for p in u]; r = u + [(-x, y) for x, y in u[1:-1][::-1]]; inn = weich([(0, .5), (.24, .34), (.31, .02), (.22, -.3), (0, -.52)], 8); inn = [(p.x, p.y) for p in inn]; inn = inn + [(-x, y) for x, y in inn[1:-1][::-1]]; n = 72
    def um(k, i): 
        l = [0]; 
        for a, b in zip(k, k[1:] + k[:1]): l.append(l[-1] + math.dist(a, b))
        z = i / n * l[-1]; j = next(j for j in range(len(k)) if l[j + 1] >= z - 1e-9); f = (z - l[j]) / max(l[j + 1] - l[j], 1e-9); a, b = k[j], k[(j + 1) % len(k)]; return V((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, 0))
    ec, fl = [], []; rn = 9
    for i in range(n):
        a, b = um(inn, i), um(r, i)
        for k in range(rn): q = k / (rn - 1); p = a.lerp(b, q); w = i / n * TAU; p.z = .42 * math.sin(math.pi * min(1, q * .8 + .28)) - q * .25 + .035 * math.sin(w * 9 + q * 4) * q + (.12 if k == 0 else 0) * 0; ec.append(p)
    for i in range(n):
        for k in range(rn - 1): a, b = i * rn + k, (i + 1) % n * rn + k; fl.append((a, a + 1, b + 1, b))
    t = [netz_('Haube', ec, fl, m)]; t[0].modifiers.new('d', 'SOLIDIFY').thickness = .05
    @S.stoff
    def dunkelheit(): return S._leucht(misch(Z.pal[0], '#000000', .7), .5)
    if not gesicht: t.append(lege(platte([(x * 1.15, y * 1.1) for x, y in inn], .02, dunkelheit(), 0), 0, 0, .02))
    t.append(rohr([tuple(ec[i * rn] + V((0, 0, .02))) for i in range(n)], .022, saum or metall(SILBER), roh=True, zu=True, seg=8))
    if augen: t += [lege(klinge(.17, blattbreite(.032, .5), .02, S.glut(augen, 8), n=10), .055 * s, .02, .2, rz=-s * 74) for s in (-1, 1)]
    return leer(t)
@motiv
def mauer(reihen=5, farbe='#8a7866', riss=None):
    t = []; m = S.stein(farbe, riss)
    for r in range(reihen):
        x = -1.35 + (.22 if r % 2 else 0)
        while x < 1.35: b = zufall(.34, .5); t.append(lege(platte([(0, 0), (b - .03, 0), (b - .03, .33), (0, .33)], .25 + zufall(-.05, .06), m, .035), x, -reihen * .18 + r * .36, zufall(-.03, .03))); x += b
    return leer(t)
@motiv
def banner(farbe='#8a3226', zeichen=None, h=2.3, b=.95, l=1.35, wind=.35, zeichenmat=None):
    """Banner an der Speerstange, Stangenspitze bei y = h/2."""
    g = metall(GOLD, .24); t = [lege(speer(h, .42, .1), 0, h / 2), rohr([(-b * .56, h / 2 - .52, .03), (b * .56, h / 2 - .52, .03)], .03, holz('#5b3620'), fein=2), lege(tuchbahn(b, l, S.tuch(farbe), 1.1, .07, .22, wind, saum=g), 0, h / 2 - .54, .08)] + [lege(kugel(.05, g, 2), s * b * .56, h / 2 - .52, .03) for s in (-1, 1)]
    z = zeichenmat or metall(GOLD, .25); t.append(lege([lege(klinge(.62, blattbreite(.13, .4), .035, z, n=16), 0, -.3), lege(klinge(.4, blattbreite(.08, .4), .03, z, n=12), .04, -.26, 0, rz=-44), lege(klinge(.4, blattbreite(.08, .4), .03, z, n=12), -.04, -.26, 0, rz=44)], wind * .16, h / 2 - .54 - l * .45, .24, rz=-6)); return leer(t)
@motiv
def flickenschild(stiche='#b2ffe4'):
    """Blattschild aus vernähten Tüchern."""
    u = schildumriss(); f = ['#c9a86a', '#4f8f86', '#8a4a3c', '#d8ccb0', '#5a6f9a', '#a87a3c']; t = []; h = lambda x, y: .26 * (1 - min(1, math.hypot(x / .72, y / (.68 if y > 0 else 1.05))) ** 2); naht = [((0, .72), (0, -1.02)), ((-.7, .2), (.7, .32)), ((-.6, -.38), (.62, -.26))]
    def teil(i, bed):
        o = schale(u, lambda r: .26 * (1 - r * r), S.tuch(f[i]), 26); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[q for q in bm.faces if not bed(q.calc_center_median())], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
    y1 = lambda x: .26 + .085 * x; y2 = lambda x: -.32 + .1 * x
    for i, (l, a, b) in enumerate(((1, 9, y1), (0, 9, y1), (1, y1, y2), (0, y1, y2), (1, y2, -9), (0, y2, -9))): t.append(teil(i, lambda c, l=l, a=a, b=b: (c.x < 0) == bool(l) and c.y <= (a(c.x) if callable(a) else a) and c.y > (b(c.x) if callable(b) else b)))
    g = S.glut(stiche, 3.)
    for a, b in naht:
        n = 9
        for i in range(n): q = (i + .5) / n; x, y = a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q; d = V((b[0] - a[0], b[1] - a[1], 0)).normalized(); s = V((-d.y, d.x, 0)) * .075 + d * .02; z = h(x, y); t.append(rohr([V((x, y, z)) - s, V((x, y, z + .035)), V((x, y, z)) + s], .016, g, seg=6))
    return leer(t + [rohr([(*p, 0) for p in u], .045, S.leder('#6b4528'), roh=True, zu=True)])
@motiv
def wunde(farbe='#c98f70', faden_=None, offen=1.):
    """Schräge Wunde, die zugenäht wird: Haut, glühender Spalt, Stiche."""
    m = S.haut(farbe); t = []; n = 34; w = lambda q: .115 * math.sin(math.pi * q) ** .8 * (.35 + .65 * q) * offen
    for s in (-1, 1):
        ec, fl = [], []
        for i in range(n + 1):
            q = i / n; x = -1.25 + 2.5 * q
            for k in range(10): r = k / 9; ec.append((x, s * (w(q) + r * 1.6), .13 * math.exp(-r * 7) * (w(q) * 7) - r * r * .5 + .02 * math.sin(x * 7 + r * 5)))
        fl = [(i * 10 + k, i * 10 + k + 1, i * 10 + k + 11, i * 10 + k + 10) for i in range(n) for k in range(9)]; o = netz_('Haut', ec, fl, m); t.append(o)
    t.append(lege(platte([(-1.25, -.2), (1.25, -.2), (1.25, .2), (-1.25, .2)], .01, S.glut('#c0101a', 1.4, '#ff5a3c'), 0), 0, 0, -.12)); g = faden_ or S.glut(Z.pal[2], 3.2)
    for i in range(7): q = .09 + .1 * i; x = -1.25 + 2.5 * q; b = w(q) + .13; t.append(rohr([(x - .05, -b, .02), (x - .02, -b * .5, .17), (x + .02, b * .5, .17), (x + .05, b, .02)], .024, g, seg=8))
    return leer(t)
@motiv
def schale_(r=.55, mat=None, flamme=1.2, farbe=None):
    """Feuerschale auf Blattfüßen."""
    g = mat or metall(BRONZE, .3); f = FEUER if (farbe or 'feuer') == 'feuer' else farbfeuer(farbe); t = [drehen([(0, -.32), (.2, -.3), (r * .8, -.12), (r, .1), (r * 1.06, .12), (r * .94, .1), (r * .7, -.06), (0, -.1)], g), lege(reif(r * 1.02, .03, metall(GOLD), n=48), 0, .11, rx=90), lege(kugel(r * .85, S.glut('#ff5a10', 2.5, '#ffd060'), 3, form=lambda c: V((c.x, c.y * .22, c.z))), 0, .02)]
    t += [rohr([(math.cos(w) * .2, -.28, math.sin(w) * .2), (math.cos(w) * .42, -.42, math.sin(w) * .42), (math.cos(w) * .36, -.66, math.sin(w) * .36), (math.cos(w) * .56, -.74, math.sin(w) * .56)], [.05, .045, .035, .005], g, seg=8) for w in (.3, 1.57, 2.84, 4.7)]
    t.append(lege(S_feuer(flamme, r * .62, f), 0, .02, .1)); return leer(t)
def S_feuer(l, b, f): return feuer(l, b, 7, f)
@motiv
def waage(neig=8):
    g = metall(GOLD, .22); t = [lege(schwert(1.25, .095, zier=g), 0, .62, 0, rz=180)]; a = [lege(rohr([(-.72, .06, 0), (-.35, .0, 0), (0, .06, 0), (.35, 0, 0), (.72, .06, 0)], [.02, .035, .05, .035, .02], g), rz=neig)]
    for s in (-1, 1):
        x = s * .72 * math.cos(math.radians(neig)); y = .04 + s * .72 * math.sin(math.radians(neig)); a += [rohr([(x, y, 0), (x + d, y - .5, e)], .015, g, seg=5, fein=2) for d, e in ((-.24, 0), (.24, 0), (0, .2))] + [lege(drehen([(0, -.17), (.18, -.13), (.32, 0), (.33, .015), (.17, -.09), (0, -.11)], g), x, y - .5)]
    return leer(t + [lege(leer(a), 0, .5)])
@motiv
def kokon(h=.75, farbe='#dff5ea', leucht=.25):
    t = [kugel(h, garn(farbe, leucht), 4, form=lambda c: V((c.x * .56, c.y, c.z * .5)))]; m = garn(farbe, leucht + .15)
    for i in range(20): a = zufall(-.95, .95); k = zufall(-28, 28); r = math.sqrt(max(.03, 1 - a * a)); t.append(lege(rohr([(math.cos(w) * h * .575 * r, math.sin(w) * h * .02, math.sin(w) * h * .52 * r) for w in (TAU * j / 30 for j in range(30))], zufall(.012, .026), m, roh=True, zu=True, seg=6), 0, a * h, rz=k * r))
    return leer(t)
