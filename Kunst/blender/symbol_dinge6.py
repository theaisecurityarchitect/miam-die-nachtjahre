"""Dinge der Segelhand: Tau, Segeltuch, Süßwasser, Wellen."""
from symbol_dinge5 import *
TAU_F = '#f0d8a0'
def wasser(hell='#d8fff8', k=.75): return S.edelstein('#0c9aa4', hell, k)
def schaum(): return S.tuch('#fbfff8')
def segeltuch(): return S.tuch('#fff2d0')
@motiv
def tauhand(pose='faust', links=0, wicklung=5, tau=TAU_F):
    """Hand mit Tau um Knöchel und Handgelenk, kein Handschuh."""
    t = [hand(pose, haut('#d89a70'), links=bool(links))]; oben = .36 if pose == 'faust' else .3
    for i in range(int(wicklung)):
        y = oben - i * .115; b, d = (.27 + .02 * (i < 3), .25 if pose == 'faust' and i < 3 else .2) if i < 4 else (.23, .2)
        t.append(seil([(math.cos(a) * b, y + .035 * math.cos(a + i), math.sin(a) * d + .02) for a in (TAU * j / 14 for j in range(14))], .062, tau, .12, 1))
    t.append(seil([(-.2, oben - .46, .2), (-.36, oben - .62, .22), (-.32, oben - .86, .2), (-.46, oben - 1.02, .18)], .05, tau, .12)); return leer(t)
@motiv
def enterhaken():
    """Dreizinkiger Haken, Spitzen oben, Tau nach unten."""
    e = metall('#c8d8dc', .24); t = [rohr([(0, -.5, 0), (0, .3, 0)], [.07, .09], e, seg=12), lege(reif(.13, .04, e), 0, -.62)]
    for r in (0, 120, 240): t.append(lege([rohr([(0, .2, 0), (.1, .52, 0), (.42, .62, 0), (.66, .36, 0), (.66, .1, 0)], [.08, .085, .08, .06, .006], e, seg=12)], ry=r + 14))
    t.append(seil([(0, -.7, .05), (.12, -1., .05), (-.14, -1.35, .05), (.1, -1.8, .05)], .075, TAU_F, .12)); return leer(t)
@motiv
def brecherwelle(kamm=1):
    """Überschlagende Welle nach rechts, Schaum auf dem Kamm."""
    u = [(-1.5, -1.3), (-1.4, -.62), (-.95, -.3), (-.55, .22), (-.05, .66), (.45, .68), (.8, .42), (.86, .04), (.66, .22), (.4, .26), (.16, .06), (.1, -.24), (.28, -.52), (.75, -.66), (1.5, -.66), (1.5, -1.3)]
    p = [(v.x, v.y) for v in weich([(x, y, 0) for x, y in u[1:15]], 6)]; t = [platte([u[0]] + p + [u[-1]], .3, wasser(), .05)]
    for i, w in enumerate((.0, .16, .32)): t.append(rohr([(-1.2 + w * 1.6, -.72 - w * .5, .19), (-.62 + w * 1.1, -.2 - w * .5, .2), (-.14 + w * .75, .34 - w * .55, .2), (.3 + w * .3, .5 - w * .5, .19)], [.006, .034, .034, .006], S.glut('#c8fff4', 1.3), seg=8, flach=.6))
    if kamm:
        for i, (x, y, r) in enumerate(((-.6, .24, .08), (-.38, .46, .11), (-.12, .66, .13), (.14, .76, .15), (.42, .75, .15), (.67, .6, .14), (.84, .38, .13), (.9, .12, .11), (.8, -.08, .08), (.97, -.16, .05), (.72, -.24, .045))): t.append(lege(kugel(r, schaum(), 3), x, y, .1))
        for x, r in ((.3, .1), (.52, .13), (.8, .11), (1.05, .12), (1.3, .1)): t.append(lege(kugel(r, schaum(), 3, form=lambda c: V((c.x, c.y * .55, c.z))), x, -.64, .16))
    return leer(t)
@motiv
def windlocken(farbe='#f4fffa', kraft=1.5, n=3):
    """Drei Luftzüge nach rechts, am Ende eingerollt."""
    t = []; m = S.glut(farbe, kraft)
    for x, y, r, s in ((.3, .3, .3, 1), (.5, -.02, .24, 1), (.12, -.34, .27, -1))[:int(n)]:
        t.append(rohr([(-1.05, y, 0), (-.4, y + .03 * s, 0), (x - .1, y, 0)] + [(x + math.sin(a) * r * (1 - a / 9), y + s * (r - math.cos(a) * r * (1 - a / 9)), .03) for a in (i * .6 for i in range(1, 9))], [.006, .05] + [.075] * 6 + [.06, .05, .02], m, seg=12))
    return leer(t)
@motiv
def rahsegel(schlaff=1, b=1.25, h=1.2):
    """Segel an der Rah. schlaff: hängt in Falten, sonst steht es voll im Wind."""
    ho = holz('#9a6a42'); t = [rohr([(0, -1.3, -.1), (0, 1.05, -.1)], [.07, .05], ho, fein=2), lege(rohr([(-b * .62, 0, 0), (b * .62, 0, 0)], .05, ho, fein=2), 0, .66)]
    if schlaff: t += [lege(tuchbahn(b, h, segeltuch(), 3.4, .13), 0, .64, .12)]
    else:
        n = 28; f = lambda u, v: V(((u - .5) * b * (1 - .16 * math.sin(math.pi * v)), .64 - h * v + .16 * math.sin(math.pi * u) * v, .12 + .5 * math.sin(math.pi * u) * math.sin(math.pi * (.12 + .8 * v)))); ec = [f(k / n, i / n) for i in range(n + 1) for k in range(n + 1)]; m = n + 1
        t += [netz_('Segel', ec, [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(n) for k in range(n)], segeltuch())] + [rohr([f(q, j / 8) + V((0, 0, .012)) for j in range(9)], .012, S.tuch('#c8a878'), seg=6) for q in (.33, .67)]
    t += [lege(reif(.06, .025, S.tuch(TAU_F)), x, .66, 0, ry=90) for x in (-b * .4, -b * .14, b * .14, b * .4)]; return leer(t)
@motiv
def vollschiff():
    """Elbenschiff von schräg vorn, alle Segel voll."""
    ho = holz('#a8744a'); g = metall('#e0a860', .22); t = [platte([(v.x, v.y) for v in weich([(-1., -.36, 0), (-.7, -.52, 0), (0, -.56, 0), (.62, -.46, 0), (1.02, -.04, 0), (.86, -.42, 0), (.6, -.78, 0), (0, -.88, 0), (-.62, -.82, 0)], 5, True)], .3, ho, .06), rohr([(-1., -.36, .16), (-.7, -.52, .17), (0, -.56, .17), (.62, -.46, .17), (1.02, -.04, .1), (.98, .1, .1), (.88, .08, .1)], [.03, .035, .035, .035, .035, .025, .006], g, seg=9)]
    for x, h, s in ((-.52, .62, .52), (.1, .8, .68)): t.append(lege([MOTIVE['rahsegel'](0, 1.05, 1.15)], x, .1, .05, ry=26, gr=s))
    t.append(platte([(.5, .52), (.92, -.02), (.42, -.3)], .03, segeltuch(), .01)); return leer(t)
@motiv
def holzbecher(tropfen_=1):
    ho = holz('#b07a4a'); t = [drehen([(0, -.62), (.36, -.62), (.4, -.56), (.5, .3), (.52, .36), (.46, .36), (.42, .26)], ho, 40)] + [lege(reif(r, .035, metall('#e0b070', .24), n=40), 0, y, 0, rx=90) for r, y in ((.42, -.42), (.49, .14))]
    t += [lege(kugel(.46, S.glut('#50e0dc', 1.1, '#e8fffa'), 4, form=lambda c: V((c.x, c.y * .05, c.z))), 0, .33)]
    if tropfen_: t.append(lege(tropfen(.17, wasser('#f0ffff', .9)), 0, .74, .1))
    return leer(t)
@motiv
def regenfass():
    ho = holz('#a8744a'); e = metall('#c0a078', .3); t = [drehen([(0, -.8), (.46, -.8), (.6, -.36), (.62, -.1), (.56, .3), (.5, .3), (.5, .2)], ho, 44)] + [lege(reif(r, .04, e, n=44, flach=1), 0, y, 0, rx=90) for r, y in ((.535, -.6), (.625, -.2), (.585, .16))]
    return leer(t + [lege(kugel(.52, S.glut('#50e0dc', 1.1, '#e8fffa'), 4, form=lambda c: V((c.x, c.y * .05, c.z))), 0, .27)])
@motiv
def springquell():
    """Wasser bricht aus dem Boden und fällt nach beiden Seiten."""
    m = wasser('#f0fffc', .9); t = [rohr([(0, -1., 0), (.02, -.3, 0), (0, .5, 0)], [.24, .16, .14], m, seg=16), lege(kugel(.2, schaum(), 3), 0, .6, .05)]
    for s in (-1, 1):
        for w, h, d in ((.42, .72, .1), (.74, .5, .085)): t += [rohr([(s * .05, .1, .1), (s * w * .4, h, .12), (s * w * .85, h * .72, .14), (s * w, -.1, .16), (s * w * 1.04, -.62, .18)], [d, d, d, d * .7, .01], m, seg=12), lege(kugel(d * 1.2, schaum(), 3), s * w * .55, h * 1.02, .14)]
        t += [lege(kugel(.13, schaum(), 3), s * x, -.72, .25) for x in (.24, .5, .76)]
    return leer(t)
@motiv
def spritzer(n=9, keim=2):
    """Tropfen, die nach allen Seiten springen."""
    t = [lege(kugel(r, schaum(), 3), x, y, z) for x, y, z, r in ((0, -.03, 0, .2), (.17, .06, .02, .13), (-.16, .05, .03, .14), (.08, -.2, .04, .13), (-.12, -.18, .02, .12), (.02, .16, 0, .12))]
    for i in range(int(n)):
        a = TAU * i / n + .3; l = .62 if i % 2 else .42; t.append(lege([tropfen(.15 if i % 2 else .11, wasser('#f0ffff', .9))], math.cos(a) * l, math.sin(a) * l - .03, .1, rz=math.degrees(a) + 90))
    return leer(t)
@motiv
def insel_klein():
    """Kleiner Felsen mit Baum, am Tau gezogen."""
    t = [lege(fels(.62, S.stein('#a89878'), 7, 40, (1.35, .62, .8)), 0, -.18), lege(kugel(.6, S.tuch('#5aa858'), 4, form=lambda c: V((c.x * 1.15, c.y * .3, c.z * .8))), 0, .08), rohr([(.0, .1, .1), (.06, .4, .1), (-.02, .66, .1)], [.07, .05, .03], holz('#8a6240'), seg=9)]
    return leer(t + [lege(kugel(r, S.tuch('#4a9c58'), 3), x, y, .1) for x, y, r in ((-.22, .68, .2), (.02, .84, .23), (.24, .68, .2))] + [seil([(.5, -.1, .4), (.85, -.02, .45), (1.15, .2, .5), (1.5, .55, .5)], .06, TAU_F, .12)])
@motiv
def seesack():
    s = S.tuch('#e8d0a0'); return leer([loft([(.42, .12, .1, 0), (.34, .1, .09, 0), (.2, .32, .26, 0), (-.1, .43, .34, 0), (-.5, .42, .32, 0), (-.66, .28, .22, 0)], s, 7, .04), lege(kugel(.17, s, 3, form=lambda c: V((c.x, c.y * .6, c.z))), 0, .46), seil([(math.cos(a) * .15, .33, math.sin(a) * .14) for a in (TAU * i / 12 for i in range(12))], .045, '#b07840', .1, 1), seil([(.12, .33, .1), (.42, .2, .3), (.5, -.2, .3), (.3, -.52, .3)], .05, '#b07840', .1)])
