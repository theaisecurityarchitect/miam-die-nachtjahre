"""Gegenstände der vier späteren Klassen: Buch, Sanduhr, Kerzen, Boote, Spanten, Glocke, Streitkolben, Lager."""
from symbol_ruest import *
from symbol_tiere import *
MOTIVE['glieder'] = lambda p, weit=.2, d=.05, m=None: kette(p, m or metall(SILBER, .24), weit, d)
SCHW = ('#060308', '#1c0b2e', '#7a3ad0', '#d8a8ff')
@S.stoff
def _schwarzflamme(keim=0., saum='#b070ff', kraft=3.):
    """Flamme, die Licht frisst: schwarzer Kern, schmaler heller Saum."""
    f = rand_(.5); n = rausch(3, 5, 1.); return S._bsdf('#030206', 0, .9, .0, leucht=mix(f, (.004, .002, .008), saum), leuchtkraft=(f ** 3.) * kraft * (n * .8 + .5), kante=0., dunkel=0.)
S.schwarzflamme = _schwarzflamme; STOFF['schwarzflamme'] = _schwarzflamme
@motiv
def nachtflamme(l=1.2, b=.34, saum='#b070ff', kraft=3.4, n=3):
    """Schwarzes Feuer als Körper, Fuß im Ursprung."""
    m = lambda i: _schwarzflamme(float(i), saum, kraft); pr = lambda h, r: [(0, 0, 0), (-.02 * h, h * .1, 0), (-.07 * h, h * .28, 0), (.0, h * .55, 0), (.09 * h, h * .8, 0), (.03 * h, h, 0)]
    t = [rohr(pr(l, b), [b * .3, b * .72, b * .92, b * .6, b * .24, .001], m(0), seg=20, fein=14)]
    for i in range(n): s = (-1) ** i; h = l * (.62 - .1 * i); t.append(lege(rohr(pr(h, b), [b * .15, b * .36, b * .42, b * .28, b * .11, .001], m(i + 1), seg=16, fein=12), s * b * .5, .05, .1, rz=-s * (20 + 7 * i), gr=(s, 1, 1)))
    return leer(t)
@motiv
def buch(ein='#2c1a44', seite='#e8dcc0', offen=1, striche=1, tinte='#2a1430', leucht=None):
    """Aufgeschlagenes Schuldbuch mit Strichlisten (keine Schrift)."""
    d = leder(ein); p = S.tuch(seite, glanz=.05); g = metall(SILBER, .22); ti = leucht or S.tuch(tinte); t = []
    for s in (-1, 1):
        u = [(0, -.62), (.8, -.56), (.8, .6), (0, .66)]; t.append(lege([platte(u, .05, d, .02)], 0, 0, -.12, ry=-s * 14 if s > 0 else 0, gr=(s, 1, 1)) if s > 0 else lege([lege([platte(u, .05, d, .02)], 0, 0, -.12, ry=-14)], gr=(-1, 1, 1)))
        bl = lambda q, v: V((q * .76, -.55 + v * 1.13 - .02 * q, .13 * math.sin(min(1, q * 1.6) * math.pi * .55) * (1 - q * .4) + .04 + q * .08)); n = 16; ec = [bl(i / n, j / 4) for i in range(n + 1) for j in range(5)]; o = netz_('Blatt', [(s * e.x, e.y, e.z) for e in ec], [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for i in range(n) for j in range(4)], p); t.append(o)
        if striche:
            for r in range(3):
                for k in range(5):
                    a, b = (bl(.2 + k * .14, .72 - r * .26), bl(.22 + k * .14, .88 - r * .26)) if k < 4 else (bl(.14, .74 - r * .26), bl(.72, .87 - r * .26)); t.append(rohr([(s * v.x, v.y, v.z + .02) for v in (a, (a + b) / 2, b)], .014, ti, roh=True, seg=6))
        t += [lege(kugel(.045, g, 2), s * .78, y, -.0) for y in (-.54, .57)]
    t.append(rohr([(0, .66, .02), (0, 0, .03), (0, -.62, .02)], .05, d, seg=10)); return leer(t)
@motiv
def buchzu(ein='#2c1a44', zier=None, zeichen=1):
    """Geschlossenes Buch mit Schließe und Mond."""
    d = leder(ein); g = zier or metall(SILBER, .2); t = [platte([(-.48, -.66), (.48, -.66), (.48, .66), (-.48, .66)], .06, d, .02), lege(platte([(-.45, -.62), (.46, -.62), (.46, .62), (-.45, .62)], .22, S.tuch('#d8ccb0'), .01), 0, 0, -.24), lege(platte([(-.48, -.66), (.48, -.66), (.48, .66), (-.48, .66)], .06, d, .02), 0, 0, -.32), rohr([(-.48, -.66, -.13), (-.48, .66, -.13)], .17, d, fein=2, seg=16)]
    t += [lege(platte([(0, 0), (.22, 0), (0, .22)], .05, g, .015), sx * .5, sy * .68, .04, gr=(-sx, -sy, 1)) for sx in (-1, 1) for sy in (-1, 1)]
    if zeichen: t += [lege(mond(.26, g, .45), .04, 0, .1, rz=-25), lege(stern(.1, g, 8, .35, .05), .1, .02, .1)]
    t.append(rohr([(.3, 0, .1), (.5, 0, .06), (.56, 0, -.15)], .06, g, flach=.4)); return leer(t)
@motiv
def sanduhr(sand='#d8a8ff', stand=.4, rahmen=None):
    g = rahmen or metall('#8a7aa8', .24); t = [lege(drehen([(0, -.05), (.42, -.05), (.46, 0), (.42, .05), (0, .05)], g, 40), 0, y) for y in (-.8, .8)] + [rohr([(math.cos(w) * .38, -.78, math.sin(w) * .38), (math.cos(w) * .34, 0, math.sin(w) * .34), (math.cos(w) * .38, .78, math.sin(w) * .38)], [.035, .024, .035], g, seg=8) for w in (.35, 2.79, 4.71)]
    s = S.glut(sand, 2.2, sand); t += [drehen([(.3, -.74), (.33, -.5), (.24, -.22), (.035, 0), (.24, .22), (.33, .5), (.3, .74)], dunst('#ffffff', .1, 2.), 36), drehen([(0, -.72), (.28, -.72), (.24, -.55), (0, -.55 + stand * .7)], s, 28), drehen([(0, .02), (.03, .03), (.2, .24), (.24, .24 + stand * .4), (0, .2 + stand * .4)], s, 28), rohr([(0, .04, 0), (0, -.55, 0)], .012, s, seg=6)]; return leer(t)
@motiv
def dunkelkerze(h=.8, r=.15, flamme=.6, wachs='#1c1626', saum='#b070ff'):
    m = S._bsdf_wachs(wachs); return leer([drehen([(0, 0), (r * 1.15, 0), (r, .06), (r, h * .9), (r * .85, h), (0, h - .04)], m, 28)] + [rohr([(math.cos(w) * r, h * .96, math.sin(w) * r), (math.cos(w) * r * 1.1, h * (.9 - l), math.sin(w) * r * 1.1)], [.03, .042], m, seg=8) for w, l in ((.4, .3), (1.3, .16), (2.4, .42), (4, .2))] + [rohr([(0, h - .04, 0), (.01, h + .1, 0)], .012, S._leucht_schwarz(), seg=6), lege(nachtflamme(flamme, flamme * .24, saum, 3.6, 1), 0, h + .03)])
@S.stoff
def _bsdf_wachs(f='#1c1626'): return S._bsdf(f, 0, .28, .7, kante=.35, kantfarbe='#b8a0d8', lack=.6, sss=.05)
S._bsdf_wachs = _bsdf_wachs
S._leucht_schwarz = S.stoff(lambda: S._leucht((.004, .003, .006), 1.))
@motiv
def gast(name='Magier', aktion='Idle_Torch_Loop', t=.5, saum='#9a5bf0', kraft=2.6): return figur(name, aktion, t, S.schatten('#05030c', saum, kraft, .5))
@motiv
def sternhimmel(r=1., n=40, farbe='#e8e0ff', keim=3):
    q = random.Random(keim); return leer([lege(stern(q.uniform(.025, .075), S.glut(farbe, 4), 4, .3, .02), (w := q.uniform(0, TAU)) and math.cos(w) * (d := r * q.random() ** .5), math.sin(w) * d, 0, rz=q.uniform(-10, 10)) for _ in range(n)])
@motiv
def muenze(r=.4, mat=None, loch=0):
    m = mat or metall(GOLD, .22); t = [lege(drehen([(0, -.03), (r * .8, -.03), (r * .86, -.05), (r, -.05), (r, .05), (r * .86, .05), (r * .8, .03), (0, .03)], m, 44), rx=90)]; t.append(lege(mond(r * .5, m, .4), .03 * r, 0, .06, rz=-25)); return leer(t)
@motiv
def salz(r=.2, mat=None): m = mat or S.eis('#8a8478', '#ffffff', .7, .7); return leer([platte([(-r, -r), (r, -r), (r, r), (-r, r)], r * 1.8, m, r * .12)])
@motiv
def wurm(pts=((-.8, -.3), (-.3, .3), (.2, -.2), (.7, .3)), d=.14, farbe='#c8a888'):
    p = weich(pts, 14); n = len(p); m = S.haut(farbe); return leer([rohr(p, lambda q: d * (min(1, q * 9) ** .5 * .9 + .1) * (1 - .35 * (1 - q)) * (1 + .13 * math.sin(q * 70)) * (1 if q < .93 else max(.35, 1 - (q - .93) * 9)), m, roh=True, seg=16)] + [lege(kugel(d * .62, metall('#4a2c1c', .3), 3), *p[-1])] + [nach([klinge(d * 1.0, lambda q: d * .3 * (1 - q), d * .3, metall('#2a1810', .3), n=6)], p[-1] + V((0, 0, d * .3)), p[-1] + (p[-1] - p[-4]).normalized() * d * 2 + V((s * d * .7, -s * d * .7, d * .3))) for s in (-1, 1)])
# ------------------------------------------------------------------ Schiff und Wasser
def _rumpf(l, b, h, mat, spitz=1.3):
    """Offener Bootskörper, Kiel auf y=0, Bug nach +X."""
    ec, fl = [], []; n, m = 28, 12
    for i in range(n + 1):
        u = i / n * 2 - 1; w = b * (1 - abs(u) ** 2.2) ** .75; o = h * (1 + .75 * abs(u) ** 3); k = h * .55 * abs(u) ** 3.5
        for j in range(m + 1): a = (j / m - .5) * 2; ec.append((u * l * (1 + .06 * abs(a)), k + (o - k) * abs(a) ** 1.7, math.copysign(abs(a) ** .62, a) * w))
    fl = [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]; o = netz_('Rumpf', ec, fl, mat); mo = o.modifiers.new('d', 'SOLIDIFY'); mo.thickness = .035; return leer([o] + [rohr([ec[i * (m + 1) + j] for i in range(n + 1)], .022, metall(SILBER, .24), roh=True, seg=7) for j in (0, m)])
@motiv
def boot(l=.8, b=.26, h=.24, farbe='#8a6238', kerze_=1, saum='#ffc860', kraft=5.):
    """Rindenboot mit Kerze."""
    t = [_rumpf(l, b, h, holz(farbe))]
    if kerze_: t += [lege(drehen([(0, 0), (.075, 0), (.07, .34), (0, .33)], S.tuch('#f4e6c8'), 20), 0, .06), lege(zunge(.42, .13, S.flammen(FEUER if saum == '#ffc860' else farbfeuer('eis'), kraft)), 0, .38, .02), lege(kugel(.17, dunst(saum, .5, 2.4), 3), 0, .54, -.05)]
    return leer(t)
@motiv
def gerippe(l=.95, n=7, h=.85, farbe='#8a7a68', leucht=None):
    """Schiffsgerippe: Kiel mit Steven und Spanten, Bug nach +X."""
    m = holz(farbe); t = [rohr([(-l * 1.02, h * .95, 0), (-l * .98, h * .3, 0), (-l * .7, .02, 0), (0, -.05, 0), (l * .7, .02, 0), (l * 1.0, h * .4, 0), (l * 1.12, h * 1.25, 0)], [.035, .06, .075, .08, .075, .06, .03], m, seg=9)]
    for i in range(n):
        u = -.76 + 1.52 * i / (n - 1); w = .52 * (1 - abs(u) ** 2.2) ** .6; k = h * (.82 + .3 * abs(u))
        for s in (-1, 1): q = .72 if (i + (s > 0)) % 4 == 3 else 1.; t.append(rohr([(u * l, 0, 0), (u * l, .08, s * w * .6), (u * l, k * .45 * q, s * w), (u * l, k * q, s * w * .78)], [.05, .048, .04, .024], m, seg=8))
    return leer(t)
@motiv
def spant(h=1., w=.55, farbe='#8a7a68', n=1):
    """Ein Spantenpaar von vorn: Rippenbogen."""
    m = holz(farbe); return leer([rohr([(0, -h * .75, 0), (s * w * .7, -h * .62, 0), (s * w * 1.05, -h * .1, 0), (s * w * .95, h * .45, 0), (s * w * .55, h * .78, 0)], [.085, .08, .07, .058, .03], m, seg=10) for s in (-1, 1)] + [lege(kugel(.03, metall(SILBER), 2), s * w * .93, y, .06) for s in (-1, 1) for y in (-.32, .1)])
@motiv
def planke(l=1.3, b=.17, farbe='#9a7a52', d=.09):
    q = random.Random(5); o = [(-b, -l / 2), (b, -l / 2 + .05), (b * .95, l * .2), (b * .5, l * .27), (b * .55, l * .4), (0, l / 2), (-b * .3, l * .33), (-b * .8, l * .38), (-b, l * .15)]; return leer([lege(platte(o, d, holz(farbe), .015), 0, 0, -d / 2)] + [lege(kugel(.03, metall(SILBER), 2), x, -l * .4, d / 2 + .01) for x in (-b * .5, b * .5)])
@motiv
def flaschenpost(farbe='#2a9a80', licht_=1):
    gl = S.eis(farbe, '#d8fff4', .55, .3); t = [drehen([(0, -.7), (.24, -.7), (.29, -.62), (.29, .1), (.2, .32), (.1, .44), (.1, .7), (.13, .72), (.13, .78), (.09, .78)], gl, 36), lege(drehen([(0, .74), (.085, .74), (.1, .92), (0, .92)], holz('#a87a4a'), 20))]
    t += [rohr([(-.05, -.52, .1), (-.03, .18, .1)], .125, S.tuch('#fff0cc', glanz=.1), seg=20, fein=2), lege(reif(.135, .018, S.tuch('#c83a30'), n=24, seg=6), -.04, -.18, .1, rx=90)]; return leer(t)
@motiv
def schildchen(farbe='#a87c4c', zeichen=1, leucht='#b2ffe4'):
    """Namenstafel aus Holz an einer Schnur, statt Schrift eine Welle."""
    h = holz(farbe); t = [platte([(-.62, -.3), (.56, -.34), (.66, 0), (.6, .3), (-.58, .34), (-.68, .02)], .12, h, .03), rohr([(-.5, .26, .06), (-.3, .8, 0), (0, .98, 0), (.3, .8, 0), (.5, .24, .06)], .028, S.tuch('#d8c49a'), seg=8)] + [lege(reif(.05, .018, metall(SILBER), n=20, seg=6), x, .24, .13) for x in (-.5, .5)]
    if zeichen: t += [rohr([(-.42 + .84 * i / 40, y + .07 * math.sin(i / 40 * TAU * 2 + p), .15) for i in range(41)], .022, S.glut(leucht, 3), roh=True, seg=7) for y, p in ((.05, 0), (-.13, .8))]
    return leer(t)
@motiv
def bootshaken(l=2.2, lampe=0, farbe='#7a5c3c'):
    g = metall(SILBER, .2); t = [rohr([(0, 0, 0), (0, -l, 0)], [.045, .05], holz(farbe), fein=3), rohr([(0, -.12, 0), (0, .2, 0), (0, .42, 0)], [.06, .05, .004], g, seg=9), rohr([(0, .02, 0), (.18, .1, 0), (.28, -.02, 0), (.2, -.16, 0)], [.045, .042, .03, .004], g, seg=9)]
    if lampe: t.append(lege([laterne('#c4f0ff', metall(SILBER, .2), 6.)], .27, -.6, .08, gr=.42))
    return leer(t)
@motiv
def segel(b=.9, h=1.1, farbe='#d8dce4'): return leer([rohr([(0, -.5, 0), (0, 1., 0)], [.045, .03], holz('#7a5c3c'), fein=2), lege(rohr([(-b / 2, 0, 0), (b / 2, 0, 0)], .028, holz('#7a5c3c'), fein=2), 0, .88), lege(tuchbahn(b, h, S.tuch(farbe), .3, .1), 0, .87, .16)])
@motiv
def nebelgesicht(farbe='#8ab8d8', hell='#f0fbff', kraft=1.2, name='Seefrau'):
    """Gesicht aus Nebel: ruhig, Augen als helle Punkte."""
    return kopf(name, S.schatten(misch_hex('#0c141c', farbe, .35), hell, kraft * 1.8, .6))
@motiv
def dunstfigur(name='Seemann', aktion='Idle_Shield_Loop', t=.5, farbe='#2a4a68', saum='#bfe8ff', kraft=2.2): return figur(name, aktion, t, S.schatten(farbe, saum, kraft, .55))
# ------------------------------------------------------------------ Schwur und Lager
@motiv
def streitkolben(l=1.5, mat=None, leucht=None, zier=None):
    """Stumpfer Kolben: runder Kopf mit sechs breiten Blättern, Kopfmitte im Ursprung."""
    m = mat or metall('#7e8596', .4, .9); g = zier or metall(GOLD, .22); t = [rohr([(0, .1, 0), (0, -l, 0)], [.055, .05], holz('#5a3a24'), fein=3), kugel(.2, m, 3), drehen([(.06, -.42), (.1, -.38), (.075, -.3), (.12, -.24), (.06, -.2)], g), drehen([(0, .4), (.05, .36), (.09, .27), (.12, .2), (.06, .16)], g), lege(kugel(.075, g, 3), 0, -l)]
    for i in range(6): t.append(lege([lege(platte([(.12, -.27), (.3, -.2), (.37, 0), (.3, .2), (.12, .27)], .085, m, .025), 0, 0, -.042)], ry=60 * i + 12))
    if leucht: t += [reif(.215, .022, leucht)] and [lege(reif(.215, .024, leucht), rx=90), lege(reif(.1, .02, leucht), 0, .24, 0, rx=90)]
    t += [lege(reif(.058, .02, leder('#2a1a10'), n=18, seg=6), 0, -l + .12 + i * .07, 0, rx=84) for i in range(6)]; return leer(t)
@motiv
def glocke(mat=None, joch=1):
    m = mat or metall('#e0a848', .24); t = [drehen([(.0, .55), (.12, .54), (.24, .46), (.3, .3), (.34, 0), (.42, -.25), (.56, -.42), (.58, -.48), (.52, -.5), (.4, -.36), (.3, -.1)], m, 48), lege(reif(.35, .022, m), 0, .02, 0, rx=90), lege(reif(.48, .025, m), 0, -.32, 0, rx=90), lege(reif(.1, .035, m, n=28), 0, .62), lege(kugel(.13, metall('#8a5a28', .3), 3), .05, -.56), rohr([(0, .2, 0), (.05, -.5, 0)], .03, metall('#8a5a28', .3), fein=2)]
    if joch: t += [rohr([(-.62, .78, 0), (0, .84, 0), (.62, .78, 0)], .075, holz('#6a4428'), seg=10)]
    return leer(t)
@motiv
def lagerfeuer(l=1.1, steine=9, b=.32, n=7, farben=None):
    """Feuer aus Treibholz im Steinkreis, Boden auf y=0."""
    h = holz('#8a6a4a'); t = [rohr([(-.42, .02, .1), (.36, .2, -.1)], [.075, .055], h, fein=3, seg=8), rohr([(.42, .02, .1), (-.36, .2, -.1)], [.075, .055], h, fein=3, seg=8), rohr([(0, .0, .42), (0, .22, -.15)], [.075, .05], h, fein=3, seg=8), lege(feuer(l, b, n), 0, .08, .05), lege(kugel(.2, S.glut('#ff7a10', 4), 3, form=lambda c: V((c.x, c.y * .4, c.z))), 0, .08)]
    return leer(t + [lege(fels(.12, S.stein('#8a7a6c'), i + 2, 14, (1.1, .8, 1)), math.cos(TAU * i / steine) * .6, 0, math.sin(TAU * i / steine) * .42) for i in range(steine)])
@motiv
def verband(farbe='#f0e8d8', leucht='#b2ffe4'):
    """Unterarm mit frischem Verband."""
    b = S.tuch(farbe); t = [hand('schale', haut())]; t += [lege(reif(.262 + .008 * math.sin(i * 2), .05, b, n=36, seg=8, flach=1.), 0, -.06 - i * .085, 0, rx=90 + 9 * (-1) ** i) for i in range(10)]; t.append(lege(tuchbahn(.13, .5, b, .8, .04, .3), .2, -.5, .3, rz=24)); t.append(rohr([(-.14, -.3, .29), (0, -.2, .31), (.14, -.33, .29)], .018, S.glut(leucht, 3), seg=6)); return leer(t)
@motiv
def zelt(farbe='#d8c8a4', b=.8, h=1.15, licht_='#ffc860'):
    m = S.tuch(farbe); s = holz('#6a4a2c'); r = metall(GOLD, .24); t = [netz_('Zelt', [(-b, 0, .4), (0, h, .3), (-.26, 0, .55), (b, 0, .4), (.26, 0, .55), (-b, 0, -.8), (0, h, -.8), (b, 0, -.8)], [(0, 2, 1), (4, 3, 1), (0, 1, 6, 5), (3, 7, 6, 1)], m, False), rohr([(-.1, h - .14, .3), (.12, h + .22, .3)], .03, s, fein=2), rohr([(.1, h - .14, .3), (-.12, h + .22, .3)], .03, s, fein=2)]
    t += [lege(kugel(.42, dunst(licht_, 2.2, 1.2), 3, form=lambda c: V((c.x * .7, c.y, c.z * .4))), 0, .32, .1), rohr([(-b, .02, .42), (0, h, .33), (b, .02, .42)], .02, r, seg=6, glatt=False)]; return leer(t)
@motiv
def ringbruch(r=.6, d=.09, mat=None, glueh='#dba6ff'):
    """Gesprungener Schwurring."""
    m = mat or metall(GOLD, .2); t = [lege(reif(r, d, m, zu=math.radians(150), ab=math.radians(20)), -.02, .06, 0, rz=4), lege(reif(r, d, m, zu=math.radians(158), ab=math.radians(194)), .05, -.07, 0, rz=-7)]; t += [lege(kugel(d * .8, S.glut(glueh, 4), 2), math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r) for a in (24, 172, 188, 346)]; return leer(t)
@motiv
def haende(mat=None, aermel_a=None, aermel_b=None):
    """Handschlag: zwei Hände greifen ineinander."""
    a = lege([hand('greif', mat or haut(), aermel_a or S.tuch('#d8d0bc'))], -.46, -.12, .14, rz=-70, ry=24, gr=1.05); b = lege([hand('greif', mat or haut('#c98f70'), aermel_b or S.tuch('#2a5a7a'), links=True)], .46, -.06, -.14, rz=70, ry=-24, gr=1.05); return leer([a, b])
@motiv
def standstein(h=1.3, b=.32, moos=0, rinne='#ffce8c', kraft=2.):
    """Gesetzter Grenzstein mit Spirale (Zeichen, keine Schrift)."""
    m = S.stein('#8d8a80'); t = [platte([(-b, 0), (b * .95, 0), (b * .85, h * .6), (b * .5, h * .95), (-b * .2, h), (-b * .78, h * .82)], .28, m, .06), lege(spirale(b * .55, 2.2, .018, S.glut(rinne, kraft)), 0, h * .55, .32)]
    if moos: t += [lege(kugel(zufall(.05, .12), S.tuch('#6f9a3c'), 2, form=lambda c: V((c.x * 1.4, c.y * .5, c.z))), zufall(-b, b) * .8, zufall(.75, .95) * h, zufall(.1, .3)) for _ in range(16)]
    return leer(t)
@motiv
def wolkenbank(farbe='#8a94a8', b=.8): 
    m = S.tuch(farbe, glanz=.05); return leer([lege(kugel(r, m, 4), x, y, z) for x, y, r, z in ((-.5, 0, .26, 0), (-.22, .16, .34, 0), (.16, .2, .38, -.05), (.5, .04, .27, 0), (.0, -.04, .3, .12), (.3, -.05, .24, .1), (-.3, -.06, .24, .1))])
@motiv
def eichenblatt(l=1.3, farbe='#7fb04a', ader='#e8ffb0'):
    p = [(0, 0)] ; r = []
    for i in range(41): q = i / 40; b = (.36 * math.sin(math.pi * min(1, q * .92 + .06)) ** .8) * (.72 + .28 * math.cos(q * TAU * 4 + math.pi)); r.append((b, q * l))
    u = r + [(-x, y) for x, y in r[::-1]]; m = S.tuch(farbe, glanz=.3); t = [platte(u, .05, m, .02), rohr([(0, -.28, .03), (0, 0, .06), (0, l * .95, .06)], [.03, .024, .006], S.tuch(ader), seg=7)]; t += [rohr([(0, y * l, .06), (s * .24, y * l + .16, .06)], [.014, .004], S.tuch(ader), seg=6, fein=2) for y in (.14, .36, .58) for s in (-1, 1)]; return lege([leer(t)], 0, -l / 2)
