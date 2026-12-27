"""Überliefertes aus Akt VII, erstes Gebiet: der Tempel der Ersten Flamme."""
from symbol_dinge8 import *
TON = '#a8623c'
@u('glut_vom_kleinen_herd', 'feuer', pal=P)
def _():
    ton = S.stein(TON); dunkel = S.stein('#4a2416'); rille = S.stein('#d08a5c'); schnur = leder('#6a4a30'); q = random.Random(9)
    schale = [drehen([(.0, -.40), (.22, -.40), (.42, -.30), (.55, -.10), (.60, .12), (.575, .20), (.50, .21), (.46, .12), (.40, -.02), (.0, -.10)], ton, 48), lege(kugel(.40, S.stein('#241008', '#ff7a20', 6.), 4, form=lambda c: V((c.x, c.y * .18, c.z))), 0, .02, 0)]
    schale += [lege(fels(.15 + .03 * (i % 2), S.stein('#2a1008', '#ff8420', 8.), i + 3, 14, (1, .75, 1)), .20 * math.cos(i * 2.2) * (i > 0), .09 + .03 * (i == 0), .20 * math.sin(i * 2.2) * (i > 0)) for i in range(5)] + [lege(kugel(.17, S.glut('#ffb048', 3.4), 4, form=lambda c: V((c.x * 1.1, c.y * .7, c.z))), .02, .15, .04)]
    for s, w, y in ((-1, -17, -.04), (1, 13, -.07)): # zwei Fingerabdrücke, beim Formen in den weichen Ton gedrückt
        a = math.radians(w); d = [lege(kugel(.115, dunkel, 4, form=lambda c: V((c.x * .92, c.y * 1.36, c.z * .10))), 0, 0, .004)] + [lege(reif(k, .0075, rille, n=30, seg=6), 0, .02 - k * .2, .014 - k * .03, gr=(.86, 1.3, .6)) for k in (.024, .050, .076, .100)]
        schale.append(lege(d, math.sin(a) * .572, y, math.cos(a) * .572, rx=12, ry=w, rz=-s * 9))
    lege(schale, 0, -.16, .1, rx=27, gr=1.14)
    [lege(rohr([(s * .62, 1.25, -.4), (s * .60, .75, -.15), (s * .65, .36, .02), (s * .635, .08, .12)], .034, schnur, seg=9)) for s in (-1, 1)]; [lege(seil([(math.sin(w) * .07, 0, math.cos(w) * .07) for w in (TAU * j / 12 for j in range(12))], .034, '#8a6440', .05, 1), s * .635, .13 + h, .11) for s in (-1, 1) for h in (0, .06, .12)]
    schein(0, .08, .30, '#ff9a40', .85); funken(9, (0, .25), .32, '#ffc070')
@u('mantel_ohne_schuppen', 'grau', pal=PAL['grau'])
def _():
    r = []; grau = tuch('#77757a'); g = metall(GOLD, .24); faden = S.tuch('#c8a050', glanz=.4); q = random.Random(12); t = [mantel(grau, leder('#3a3436'), wo=r)]
    # versengter Saum: verkohlter Rand mit Glutfäden, darüber leckt der Ruß hoch
    rand = [V(p) for p in r[-1]]; vor = [V(p) for p in r[-3]] if len(r) > 3 else rand; n = len(rand); kohle = S.stein('#0e0a0a', '#ff5a14', 6.); t.append(rohr([tuple(p + V((0, .01, 0))) for p in rand[::3]], .034, kohle, roh=True, seg=8))
    for i in range(1, n - 2, 3):
        p = rand[i]
        if p.z < -.05: continue
        h = q.uniform(.10, .30); t.append(lege(klinge(h, lambda f: .060 * (1 - f) ** .8, .012, S.tuch('#151012'), n=8), p.x, p.y - .02, p.z + .022, rz=q.uniform(-14, 14)))
        if i % 2: t.append(lege(kugel(.013, S.glut('#ff7a20', 5.), 2), p.x + .02, p.y + h * .35, p.z + .04))
    # Schultern: leere Nähte, wo die Schuppen saßen, Fadenreste, dunklere Flecken
    for s in (-1, 1):
        for j, (x0, y0, x1, y1) in enumerate(((.20, .60, .50, .43), (.22, .48, .55, .28), (.24, .35, .58, .12))):
            zf = .235 + .012 * j; t.append(naht_([(s * x0, y0, zf), (s * (x0 + x1) / 2, (y0 + y1) / 2 + .035, zf + .03), (s * x1, y1, zf - .06)], faden, .0105, .042, .030))
            for k in range(3): f = (k + .5) / 3; x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f; t.append(rohr([(s * x, y, zf + .03), (s * (x + q.uniform(-.02, .03)), y - .05, zf + .07), (s * (x + q.uniform(-.04, .05)), y - q.uniform(.09, .14), zf + .05)], .008, faden, seg=5))
    def schuppe_(m, b=.135): return [platte([(-b, .15), (0, .19), (b, .15), (b, -.02), (b * .62, -.14), (0, -.22), (-b * .62, -.14), (-b, -.02)], .035, m, .016), rohr([(0, .16, .03), (0, 0, .042), (0, -.19, .03)], .013, m, seg=7), lege(kugel(.018, metall(EISEN, .4), 2), -.05, .13, .03), lege(kugel(.018, metall(EISEN, .4), 2), .05, .13, .03)]
    t.append(lege(schuppe_(g), .47, .10, .30, rz=20, ry=26, rx=-8, gr=.86)) # die letzte, sie hängt an einer Naht
    t.append(lege([rohr([(-.30, .02, .33), (0, -.03, .37), (.31, .03, .33)], .030, leder('#4a3a30'), seg=8), rohr([(.03, -.03, .38), (.06, -.22, .40), (.03, -.42, .42)], .020, leder('#4a3a30'), seg=7), rohr([(-.01, -.03, .38), (-.05, -.18, .40), (-.03, -.33, .42)], .020, leder('#4a3a30'), seg=7)]))
    lege(t, 0, .04, 0, ry=-12, gr=.95); schein(.45, .16, .08, '#ffd890', .4)
