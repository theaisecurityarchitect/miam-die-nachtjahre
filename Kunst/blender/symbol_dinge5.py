"""Gegenstände der dritten Welle: Schmiede (Breschenschmied) und Glut, Fels, Schwingen (Drachenwacht)."""
from symbol_dinge4 import *
from symbol_dinge4 import _bogen
EIS_ = '#6c7078'
def roh(r=.36): return metall(EIS_, r)
def heiss(k=2.2): return S.glut('#ff7a18', k, '#ffe2a0')
def kupfer(r=.26): return metall('#d07a48', r)
# ------------------------------------------------------------------ Schmiede
@motiv
def ambossblock(klotz=1, gluehend=0):
    """Amboss mit Horn nach links auf einem Klotz, Bahn bei y=.3."""
    m = roh(); t = [kasten(-.42, .06, .72, .34, .46, m, -.23, .04), rohr([(-.4, .2, 0), (-.72, .23, 0), (-1.02, .3, 0)], [.15, .11, .01], m, seg=18), kasten(-.22, -.2, .42, .1, .34, m, -.17, .04), kasten(-.42, -.42, .62, -.18, .46, m, -.23, .04), kasten(-.42, .325, .72, .365, .48, metall('#e8ecf2', .14), -.24, .01)]
    if klotz: t += [lege(drehen([(0, 0), (.52, 0), (.5, .5), (0, .5)], holz('#6a4630'), 30), .1, -.92), lege(reif(.52, .035, kupfer()), .1, -.6, 0, rx=90)]
    if gluehend: t.append(kasten(-.2, .36, .5, .46, .16, heiss(2.6), -.08, .02))
    return leer(t)
@motiv
def schmiedehammer(l=1.5, mat=None, glut_=0, zier=None):
    """Schwerer Hammer: Kopf quer bei y=0, Bahn rechts, Finne links."""
    m = mat or roh(); g = zier or kupfer(); t = [kasten(-.2, -.2, .46, .2, .4, m, -.2, .05), lege([platte([(0, -.2), (0, .2), (-.32, .06), (-.32, -.06)], .36, m, .03)], -.18, 0, -.18), kasten(.44, -.24, .56, .24, .48, heiss(2.4) if glut_ else metall('#e8ecf2', .14), -.24, .03), rohr([(0, .28, 0), (0, 0, 0), (.02, -l * .5, 0), (0, -l, 0)], [.06, .07, .055, .075], holz('#7a4e30'), seg=14)]
    t += [kasten(-.1, -.23, .1, .23, .44, g, -.22, .02), lege(kugel(.09, g, 3), 0, -l), lege(reif(.075, .025, g, n=20), 0, -.3, 0, rx=90)] + [lege(reif(.062, .02, leder('#33211a'), n=18, seg=6), .01, -l * .74 - i * .06, 0, rx=84) for i in range(5)]; return leer(t)
@motiv
def nagel(l=1.5, krumm=0.):
    """Geschmiedeter Vierkantnagel, Kopf oben."""
    m = metall('#8a8e96', .32); return leer([rohr([(0, 0, 0), (krumm * .1, -l * .4, 0), (krumm * .5, -l * .75, 0), (krumm, -l, 0)], [.095, .085, .06, .004], m, seg=4, fein=8, glatt=False), lege(fels(.2, m, 7, 20, (1.15, .5, 1.15)), 0, .03)])
@motiv
def marke(r=.6, mat=None, kraft=2.4, d=.05):
    """Eigenes Schlagzeichen: Ring, Raute, vier Keile. Kein Buchstabe."""
    g = mat or S.glut('#ffb040', kraft, '#fff0c0'); return leer([reif(r, d, g), rohr([(0, r * .42, 0), (r * .42, 0, 0), (0, -r * .42, 0), (-r * .42, 0, 0)], d, g, zu=True, fein=1, glatt=False), kugel(r * .12, g, 3)] + [lege([lege(klinge(r * .34, lambda q: r * .13 * (1 - q), d * 1.6, g, n=8), 0, r * .94, 0, rz=180)], rz=45 + 90 * i) for i in range(4)])
@motiv
def punzeisen(l=1.2):
    """Schlagstempel, Spitze unten im Ursprung."""
    m = roh(.3); return leer([rohr([(0, 0, 0), (0, .16, 0), (0, .3, 0), (0, l, 0)], [.13, .16, .2, .2], m, seg=8, fein=2, glatt=False), lege(reif(.21, .035, kupfer(), n=30), 0, l * .55, 0, rx=90), lege(reif(.21, .035, kupfer(), n=30), 0, l * .66, 0, rx=90), lege(drehen([(0, 0), (.24, 0), (.27, .1), (.2, .16), (0, .17)], metall('#d8dce4', .2), 20), 0, l - .02), kasten(-.1, -.03, .1, .06, .2, heiss(3), -.1)])
@motiv
def markenschild(farbe='#5c6068'):
    u = schildumriss(); m = metall(farbe, .34); return leer([schale(u, lambda r: .24 * (1 - r * r), m, 26), rohr([(*p, 0) for p in u], .06, kupfer(), roh=True, zu=True), lege([marke(.4)], 0, .0, .27)])
@motiv
def kelle(voll=1):
    """Gießkelle, Stiel nach links oben, flüssiges Eisen läuft über den Rand."""
    m = roh(.4); t = [drehen([(0, -.42), (.24, -.38), (.42, -.18), (.48, .12), (.42, .12), (.36, -.12), (0, -.3)], m, 40), lege(reif(.46, .04, m), 0, .12, 0, rx=90), rohr([(-.4, .08, 0), (-.7, .26, 0), (-1.5, .72, 0)], [.06, .05, .06], m, seg=10), lege(kugel(.43, heiss(2.2), 3, form=lambda c: V((c.x, c.y * .12, c.z))), 0, .1)]
    if voll: t += [rohr([(.36, .12, .14), (.56, .1, .16), (.62, -.2, .16), (.6, -.6, .16), (.62, -1.1, .16)], [.09, .11, .09, .075, .1], heiss(2.4), seg=14)]
    return leer(t)
@motiv
def gussrinne():
    """Flüssiges Eisen in einer Rinne auf den Betrachter zu."""
    p = [(.45, .95, -.5), (-.1, .62, -.3), (.32, .25, 0), (-.3, -.15, .2), (.1, -.6, .4), (-.05, -1.25, .6)]; b = [.1, .13, .18, .24, .32, .42]; return leer([rohr([(x, y - .05, z - .16) for x, y, z in p], [q * 1.65 for q in b], S.stein('#4a4240'), seg=14, fein=14), rohr([(x, y, z + .12) for x, y, z in p], b, heiss(2.), seg=14, fein=14)])
@motiv
def blasebalg():
    """Blasebalg, Düse nach rechts."""
    h = holz('#8a5a38'); l = leder('#8c4a2c'); g = kupfer(); u = [(-.8, 0), (-.72, .34), (-.4, .5), (0, .42), (.38, .12), (.38, -.12), (0, -.42), (-.4, -.5), (-.72, -.34)]; t = []
    t += [lege([platte([(x * (1 - .04 * (i % 2)), y * (1 - .1 * (i % 2))) for x, y in u], .1, l, .03)], 0, 0, -.3 + i * .09) for i in range(6)] + [lege([platte(u, .08, h, .03)], 0, 0, .24), rohr([(-.75, 0, .28), (-1.25, .0, .28)], .06, h, fein=2, seg=12), lege(kugel(.09, g, 3), -1.25, 0, .28), rohr([(.32, 0, 0), (.6, 0, 0), (.95, 0, 0)], [.15, .1, .07], g, seg=18), lege([marke(.24, g)], -.32, 0, .33)] + [lege(kugel(.035, g, 2), x * .9, y * .88, .33) for x, y in u]; return leer(t)
@motiv
def ofen():
    """Schachtofen mit offenem Stichloch, Eisen läuft heraus."""
    s = S.stein('#5a504c'); t = [drehen([(.72, -.5), (.66, .1), (.5, .7), (.42, 1.1), (.36, 1.1), (0, .9)], s, 30, True)] + [lege(reif(r, .05, roh()), 0, y, 0, rx=90) for r, y in ((.71, -.2), (.56, .52))]
    t += [lege([platte([(x * .32, y * .36) for x, y in _bogen(1, 1.6)], .06, S.glut('#ff7a18', 3, '#fff0b0'), 0)], 0, -.5, .66), rohr([(x * .36, y * .4 - .5, .7) for x, y in _bogen(1, 1.6)], .07, roh(), roh=True, seg=8), rohr([(0, -.4, .74), (.02, -.55, .86), (-.1, -.8, .95), (-.02, -1.3, 1.)], [.2, .24, .3, .55], heiss(2.2), seg=16, flach=.5), lege(feuer(.5, .22, 4), 0, 1.0)]; return leer(t)
@motiv
def geselle(arme=1, hammer_=1, augen='#ffb040', beine=1):
    """Gehilfe aus Schrott: Kessel, Deckel, zwei Torangeln als Arme."""
    m = roh(.42); k = kupfer(.32); t = [drehen([(0, -.42), (.3, -.38), (.48, -.12), (.5, .18), (.42, .4), (.46, .46), (0, .46)], m, 32), lege(reif(.5, .035, k), 0, .1, 0, rx=90), lege(reif(.45, .045, k), 0, .44, 0, rx=90), drehen([(.42, .46), (.34, .6), (.12, .68), (0, .68)], k, 30), lege(kugel(.075, m, 3), 0, .74), kasten(-.28, .16, .28, .32, .02, S._leucht_schwarz(), .47)] + [lege(kugel(.072, S.glut(augen, 5), 3), s * .14, .24, .5) for s in (-1, 1)] + [lege(kugel(.035, k, 2), math.sin(w) * .5, -.06, math.cos(w) * .48) for w in (-1.1, -.55, 0, .55, 1.1)]
    if beine: t += [rohr([(s * .2, -.36, 0), (s * .26, -.62, .05), (s * .24, -.84, .05)], [.08, .07, .08], m, seg=10) for s in (-1, 1)] + [kasten(s * .24 - .14, -.94, s * .24 + .14, -.82, .36, k, -.1) for s in (-1, 1)]
    if arme:
        for s in (-1, 1): t += [lege(kugel(.13, k, 3), s * .52, .22), rohr([(s * .52, .22, 0), (s * .8, .0, .1), (s * .78, .3 if s > 0 else -.32, .25)], [.065, .06, .065], m, seg=10), lege(kugel(.11, k, 3), s * .78, .3 if s > 0 else -.32, .25)]
        if hammer_: t.append(lege([schmiedehammer(.7)], .78, .72, .25, rz=-8, gr=.62))
    return leer(t)
@motiv
def greifer():
    """Zwei Eisenklauen greifen von den Seiten zur Mitte."""
    m = roh(.36); k = kupfer(); t = []
    for s in (-1, 1):
        t += [rohr([(s * 1.4, -.02, 0), (s * .78, .0, 0)], [.17, .14], m, fein=2, seg=14), lege(reif(.17, .045, k, n=30), s * 1.0, 0, 0, ry=90), lege(kugel(.24, m, 3), s * .7, 0), lege(kugel(.1, k, 3), s * .7, 0, .2)]
        t += [rohr([(s * .66, y0, z), (s * .48, y1, z + .05), (s * .2, y2, z + .05), (s * .13, y3, z)], [.1, .09, .07, .012], m, seg=10) for y0, y1, y2, y3, z in ((.12, .5, .52, .3, 0), (-.12, -.5, -.52, -.3, 0), (0, .04, .06, .0, .3))]
    return leer(t)
@motiv
def schuerze():
    l = leder('#9a5a34'); d = leder('#5a3020'); g = kupfer(); u = weich([(-.3, .62), (.3, .62), (.34, .2), (.62, .02), (.6, -.78), (0, -.88), (-.6, -.78), (-.62, .02), (-.34, .2)], 4, True); u = [(p.x, p.y) for p in u]; return leer([schale(u, lambda r: .14 * (1 - r * r), l, 14), rohr([(*p, 0) for p in u], .035, d, roh=True, zu=True), rohr([(-.28, .6, 0), (-.24, .92, -.1), (0, 1.02, -.15), (.24, .92, -.1), (.28, .6, 0)], .04, d, seg=8), kasten(-.32, -.5, .32, -.14, .04, d, .12), lege([marke(.17, g, d=.02)], 0, .32, .15)] + [lege(kugel(.045, g, 2), x, y, .1) for x, y in ((-.28, .56), (.28, .56), (-.3, -.16), (.3, -.16))])
@motiv
def zahnrad(r=.5, z=10, mat=None):
    m = mat or roh(.32); u = []
    for i in range(z):
        for d, q in ((-.3, .8), (-.18, 1.), (.18, 1.), (.3, .8)): a = TAU * (i + d) / z; u.append((math.cos(a) * r * q, math.sin(a) * r * q))
    return leer([platte(u, .18, m, .02), lege(reif(r * .5, .04, kupfer()), 0, 0, .18), lege(kugel(r * .26, S._leucht_schwarz(), 3, form=lambda c: V((c.x, c.y, c.z * .1))), 0, 0, .19)])
@motiv
def oelkanne():
    k = kupfer(.22); return leer([drehen([(0, -.55), (.46, -.55), (.48, -.48), (.32, -.05), (.12, .22), (.1, .34), (0, .36)], k, 40), rohr([(.06, .26, 0), (.3, .55, 0), (.74, .66, 0)], [.075, .045, .025], k, seg=12), rohr([(-.3, -.1, 0), (-.72, .0, 0), (-.7, -.4, 0), (-.44, -.42, 0)], .045, k, seg=10), lege(reif(.44, .03, roh()), 0, -.4, 0, rx=90), lege(tropfen(.13, S.edelstein('#f0a020', '#fff4c0', 1.2)), .78, .32, .1)])
@motiv
def tor(balken=1):
    """Zweiflügeliges Tor, mit Balken verkeilt."""
    h = holz('#7a5238'); m = roh(); t = [kasten(s * .43 - .4, -1., s * .43 + .4, .95, .14, h, -.1) for s in (-1, 1)] + [rohr([(s * .43 + d, -.98, .06), (s * .43 + d, .93, .06)], .014, S._leucht_schwarz(), fein=2, seg=6) for s in (-1, 1) for d in (-.13, .13)] + [kasten(-.84, y, .84, y + .13, .05, m, .05) for y in (-.72, .55)] + [lege(kugel(.045, kupfer(), 2), x, y + .065, .11) for y in (-.72, .55) for x in (-.7, -.35, .35, .7)]
    if balken: t += [lege([kasten(-1.1, -.14, 1.1, .14, .22, holz('#b08050'), .16)], 0, .0), lege([platte([(-.26, .34), (.26, .34), (.07, -.5), (-.07, -.5)], .26, m, .03)], .0, -.0, .34), kasten(-.32, .32, .32, .46, .34, metall('#e0e4ea', .16), .3)]
    return leer(t)
@motiv
def loeschbecken():
    """Glühende Klinge im Wassertrog."""
    h = holz('#6a4a38'); k = lambda q: .17 * (1 if q < .75 else 1 - (q - .75) * 3.2); return leer([lege(klinge(1.55, k, .07, heiss(2.4), n=20), 0, 1.0, -.05, rz=180), kasten(-.09, .98, .09, 1.4, .1, roh(), -.1), platte([(-.86, -.28), (.86, -.28), (.72, -.98), (-.72, -.98)], .5, h, .03), kasten(-.92, -.34, .92, -.2, .56, roh(), -.02), lege(kugel(.84, S.edelstein('#3a90d8', '#e8faff', .9), 4, form=lambda c: V((c.x, c.y * .12, c.z * .4))), 0, -.2, .1)] + [rohr([(-.7 + 1.4 * i / 30, -.2 + .03 * math.sin(i * 1.3), .46) for i in range(31)], .03, S.glut('#c8f0ff', 1.6), roh=True, seg=8)])
# ------------------------------------------------------------------ Glut, Fels, Schwingen
def basalt(riss=4.): return S.stein('#3c3238', '#ff6a18', riss)
def glutstoff(k=1.6): return S.glut('#ff5a18', k, '#ffd070')
@motiv
def glattlanze(l=2.4, leucht=1, mat=None):
    """Glatte Lanze ohne Widerhaken: Spitze bei y=0, Schaft nach unten."""
    m = mat or metall('#50464e', .22); g = kupfer(); t = [lege(klinge(.95, lambda q: .16 * math.sin(math.pi * min(1, .12 + q * .88)) ** .8 * (1 if q < .3 else 1), .1, m, n=30), 0, -.95), rohr([(0, -.9, 0), (0, -l, 0)], [.055, .06], holz('#3c2830'), fein=3, seg=12), drehen([(.05, -1.12), (.1, -1.06), (.075, -.98), (.11, -.92), (.06, -.84)], g, 24)]
    if leucht: t.append(rohr([(0, -.84, .06), (0, -.45, .075), (0, -.08, .03)], [.026, .034, .004], glutstoff(4), seg=8))
    return leer(t + [lege(reif(.066, .022, g, n=20), 0, -1.2 - .1 * i, 0, rx=90) for i in range(3)])
@motiv
def schuppe(r=.5, mat=None):
    """Eine Basaltschuppe mit Glut am Rand."""
    u = [(p.x * r, p.y * r) for p in weich([(0, .95), (.72, .6), (.8, -.1), (0, -1.05), (-.8, -.1), (-.72, .6)], 5, True)]; return leer([schale(u, lambda s: r * .42 * (1 - s * s), mat or basalt(3.), 14), rohr([(x, y, -.02) for x, y in u], r * .055, glutstoff(2.6), roh=True, zu=True, seg=8)])
MOTIVE['schuppen'] = lambda r=.42: leer([lege([schuppe(r)], (i - (n - 1) / 2) * r * 1.55, .72 - j * r * 1.05, -.1 * j if 0 else .1 * (3 - j), rx=-8) for j, n in enumerate((2, 3, 2, 1)) for i in range(n)])
@motiv
def schwinge(mat=None, haut_=None, faecher=1.):
    """Schwinge aus Glut: Schulter im Ursprung, spannt nach +X oben."""
    k = mat or basalt(3.); h = haut_ or glutstoff(1.1); sch, hand_ = V((0, 0, 0)), V((.52, .72, .06)); sp = [V((1.42, .78, 0)), V((1.36, .22, .02)), V((1.06, -.26, .04)), V((.62, -.56, .06)), V((.12, -.62, .04))]; ec, fl = [], []; t = []
    for a, b in zip(sp, sp[1:]):
        n = 12; o = len(ec); ec.append(tuple(hand_)); m = (a + b) / 2; m = m + (hand_ - m) * .24
        for i in range(n + 1): q = i / n; ec.append(tuple(a * (1 - q) ** 2 + m * 2 * q * (1 - q) + b * q * q))
        fl += [(o, o + 1 + i, o + 2 + i) for i in range(n)]
    o = len(ec); ec += [tuple(sch), tuple(hand_), tuple(sp[-1])]; fl.append((o, o + 1, o + 2)); f = netz_('Haut', ec, fl, h, False); f.modifiers.new('d', 'SOLIDIFY').thickness = .02; t.append(f)
    t += [rohr([tuple(sch), (.18, .42, .05), tuple(hand_)], [.1, .075, .075], k, seg=12)] + [rohr([tuple(hand_), tuple((hand_ + p) / 2 + V((0, .05, .05))), tuple(p)], [.055, .036, .004], k, seg=9) for p in sp] + [nach([klinge(.24, lambda q: .05 * (1 - q), .05, metall('#f0d8b0', .3), n=8)], tuple(hand_), tuple(hand_ + V((-.1, .5, 0))))]; return leer(t)
MOTIVE['schwingenpaar'] = lambda mat=None, haut_=None: leer([lege([schwinge(mat, haut_)], s * .06, 0, 0, gr=(s, 1, 1)) for s in (1, -1)])
@motiv
def glutkopf(mat=None, maul=22, auge_='#ffe890'):
    """Drachenkopf im Profil nach rechts, eigener Bau: schmaler Schädel, Kranz aus drei Hörnern, Bartzacken."""
    m = mat or basalt(4.); h = metall('#e8c8a0', .35); g = S.glut(auge_, 5); a = math.radians(maul); d = lambda x, y: (x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a))
    ok = [(-.3, .26, 0), (.0, .34, 0), (.3, .24, 0), (.6, .15, 0), (.84, .12, 0)]; uk = [(-.22, .06, 0)] + [(*d(x, y), 0) for x, y in ((.1, .0), (.45, -.02), (.74, .02))]
    t = [rohr([(-.95, -1.25, -.1), (-.88, -.6, -.05), (-.66, -.08, 0), (-.28, .2, 0)], [.42, .36, .3, .27], m, seg=20, fein=12), rohr(ok, [.27, .26, .18, .14, .07], m, seg=18), rohr(uk, [.16, .13, .1, .03], m, seg=14), rohr([(.06, .42, .17), (.24, .44, .18), (.42, .32, .15)], [.03, .055, .012], m, seg=8), lege(klinge(.2, blattbreite(.055, .5), .05, g, n=10), .1, .33, .235, rz=-104), lege(kugel(.03, S._leucht_schwarz(), 2), .78, .19, .07)]
    t += [rohr([(-.18, .42, z), (-.5, .72, z * 1.4), (-.95, .82 + dy, z * 1.6)], [.085, .06, .004], h, seg=10) for z, dy in ((.12, .1), (-.12, .22))] + [rohr([(-.32, .22, .22), (-.6, .36, .3), (-.86, .34, .3)], [.06, .04, .003], h, seg=9)]
    t += [lege(klinge(.13, lambda q: .032 * (1 - q), .03, h, n=6), x, y, .06, rz=180) for x, y in ((.8, .08), (.64, .04), (.48, .07))] + [lege(klinge(.1, lambda q: .028 * (1 - q), .03, h, n=6), *d(x, .07), .05, rz=-maul) for x in (.7, .55, .4)]
    t += [lege(klinge(.28, lambda q: .1 * (1 - q) ** .8, .05, m, n=8), x, y, 0, rz=r) for x, y, r in ((-.62, .12, 40), (-.86, -.16, 56), (-1.1, -.55, 74))]; return leer(t)
@motiv
def glutgestaltbild(k=1.5, saum=0):
    """Glutbild im Flug von vorn oben: Leib, zwei Schwingen, langer Schweif."""
    m = glutstoff(k); h = S.glut('#ff3a10', k * .7, '#ff9a40'); return leer([MOTIVE['schwingenpaar'](m, h), rohr([(.0, .52, .2), (.03, .3, .16), (0, 0, .1), (-.05, -.4, .05), (.12, -.8, 0), (-.08, -1.15, 0)], [.07, .1, .17, .11, .06, .004], m, seg=14, fein=12), lege(kugel(.13, m, 3, form=lambda c: V((c.x * .85, c.y * 1.4, c.z))), 0, .62, .24)] + [rohr([(s * .06, .66, .2), (s * .16, .84, .14), (s * .13, .98, .1)], [.045, .03, .003], m, seg=8) for s in (-1, 1)] + [lege(kugel(.028, S.glut('#ffffff', 5), 2), s * .06, .64, .36) for s in (-1, 1)])
@motiv
def flugschatten(): 
    """Schatten einer Schwinge am Himmel, von unten gesehen."""
    d = S.schatten('#12060c', '#ff9a60', 1.6, .5); return leer([MOTIVE['schwingenpaar'](d, d), rohr([(0, .55, 0), (0, .2, 0), (0, -.3, 0), (.08, -.95, 0)], [.05, .13, .1, .004], d, seg=12), lege(kugel(.1, d, 3), 0, .58)])
@motiv
def hoehle():
    """Höhlenmund im Fels, tief darin Glut und zwei ruhige Augen."""
    f = S.stein('#54464c'); t = [lege([platte([(-.62, 0), (.62, 0), (.62, .6), (.36, 1.04), (0, 1.2), (-.4, 1.0), (-.62, .55)], .02, S.glut('#7a1c08', 1.1, '#ff7a28'), 0)], 0, -.82, -.35)]
    t += [lege(fels(r, f, i + 3, 24, (1, 1.15, .9)), x, y, z) for i, (x, y, z, r) in enumerate(((-.92, -.55, 0, .46), (-.88, .05, -.05, .44), (-.62, .56, 0, .42), (-.06, .78, .0, .44), (.52, .62, 0, .42), (.9, .12, -.05, .44), (.92, -.5, 0, .46), (-.98, .8, -.3, .5), (.98, .8, -.3, .5), (.2, 1.05, -.3, .5)))]
    return leer(t + [lege(klinge(.24, blattbreite(.06, .5), .03, S.glut('#fff0a0', 5), n=10), s * .1, -.2, -.1, rz=-s * 76) for s in (-1, 1)])
@motiv
def winde(gerissen=1):
    """Winde mit Trommel zwischen zwei Böcken, Kette gesprungen."""
    h = holz('#6a4638'); m = roh(); t = [lege(drehen([(0, -.62), (.3, -.62), (.3, .62), (0, .62)], holz('#8a5e40'), 28), 0, .3, 0, rz=90)] + [lege(reif(.34, .06, m), -.42 + i * .17, .3, 0, ry=90) for i in range(6)] + [kasten(s * .8 - .12, -.55, s * .8 + .12, .85, .34, h, -.17, .03) for s in (-1, 1)] + [lege(kugel(.13, kupfer(), 3), s * .8, .3, .18) for s in (-1, 1)]
    t += [kette([(.05, .02, .3), (.02, -.2, .32), (-.12, -.42, .3)], m, .26, .07), kette([(.32, -.62, .3), (.55, -.82, .3), (.8, -.88, .3)], m, .26, .07)]; return leer(t)
@motiv
def kettenglied(offen=1, mat=None):
    """Ein einzelnes schweres Kettenglied, aufgebogen."""
    m = mat or metall('#b0a8ac', .2); p = [(math.cos(a) * .36 + 0, math.sin(a) * .36 + (.32 if math.sin(a) > 0 else -.32), 0) for a in (math.radians(-30 + (300 if offen else 345) * i / 40) for i in range(41))]; e = [lege(kugel(.125, glutstoff(3), 3), *p[i]) for i in (0, -1)] if offen else []; return leer([rohr(p, .125, m, roh=True, seg=16)] + e)
@motiv
def schelle():
    """Offene Handschelle, das Schloss aufgesprungen."""
    m = metall('#a8a0a6', .22); return leer([rohr([(math.cos(a) * .5, math.sin(a) * .5, 0) for a in (math.radians(100 + 160 * i / 24) for i in range(25))], .11, m, roh=True, seg=14), lege([rohr([(math.cos(a) * .5 + .0, math.sin(a) * .5, 0) for a in (math.radians(-90 + 160 * i / 24) for i in range(25))], .11, m, roh=True, seg=14)], .3, -.1, 0, rz=-26), lege(kugel(.15, kupfer(), 3), -.02, -.55), lege(kugel(.09, glutstoff(3), 3), -.09, .5), kette([(-.52, -.05, 0), (-.8, -.3, 0), (-.9, -.7, 0)], m, .22, .05)])
@motiv
def stele():
    """Gesetzstein: drei glühende Rillen unter einem Bogen. Keine Schrift."""
    u = _bogen(.52, 1.75); return leer([lege([platte(u, .3, S.stein('#5a4c52'), .05)], 0, -.9, -.2), rohr([(x * .8, y * .86 - .82, .13) for x, y in u], .028, glutstoff(3), roh=True, seg=8)] + [rohr([(-.27, y, .13), (.27, y, .13)], .05, glutstoff(3), fein=2, seg=10) for y in (-.5, -.22, .06)] + [lege(stern(.17, glutstoff(3), 4, .42, .06), 0, .4, .13)])
