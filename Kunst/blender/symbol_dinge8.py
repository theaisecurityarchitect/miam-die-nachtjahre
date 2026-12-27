"""Überliefertes aus Akt VI: Mornosto und die Stollen."""
from symbol_dinge7 import *
from symbol_stuecke import *
P = PAL['grau']
@S.stoff
def _farbe(r, g, b): return S._leucht((r, g, b), 1.)
@u('fackel_des_zweiundvierzigsten', 'feuer', pal=P)
def _(): kettchen(unten=.42); g = metall(EISEN, .3); lege([lege(kugel(.36, S.edelstein('#3a4250', '#c8d8ec', .25), 4, form=lambda c: V((c.x * .8, c.y * 1.25, c.z * .5))), 0, 0, -.12), lege(fels(.17, S.stein('#1a1412', '#ff6a18', 7.), 5, 16, (.8, 1.35, .8)), 0, .02, .16), rohr([(0, -.36, .16), (0, -.16, .16)], [.05, .07], leder('#2a1c14')), lege(reif(.16, .035, g, n=30), 0, .44, 0, rx=80), lege(reif(.13, .03, g, n=30), 0, -.44, 0, rx=80), lege(reif(.07, .02, g, n=24), 0, .56, .02, ry=50)] + [rohr([(s * .13, .43, .06), (s * .34, .05, .12), (s * .11, -.43, .06)], .02, g) for s in (-1, 1)], 0, -.26, .1, ry=-12, gr=1.08); schein(0, -.24, .2, '#ff8a30', .7); funken(10, (0, -.05), .35, '#ffb060')
@u('drei_namen', 'dunkel', pal=P)
def _():
    l = leder('#17151b'); s = metall(SILBER, .2); q = random.Random(4); papier = S.tuch('#e8dcc0', glanz=.2); tinte = _farbe(.03, .02, .03)
    def zettel():
        t = [platte([(-.2, -.3), (.2, -.3), (.21, .3), (.06, .32), (-.19, .29)], .02, papier, .004)]
        for i, y in enumerate((.17, .02, -.13)): t.append(rohr([(-.13 + .026 * k, y + q.uniform(-.018, .018), .025) for k in range(11 - i)], .009, tinte, seg=5))
        t.append(rohr([(-.16, .035, .034), (.15, .01, .034)], .013, _farbe(.25, .01, .015), seg=5)); return [lege(t, .06, -.36, .33, rz=-14, rx=-8)]
    panzerhand(l, s, None, zettel)
@u('sohlen_aus_dem_aschegrund', 'feuer', pal=P)
def _(): stiefel(leder('#5a5556'), S.stein('#2a2422', '#ff5a14', 7.), metall(EISEN, .35), extra=None); funken(14, (0, -.6), .7, '#ff9a40')
@u('zinne_von_mornosto', 'dunkel', pal=P)
def _():
    b = S.stein('#26242c', '#ff5a1c', 1.2); m = metall('#3a3a44', .35); schultern(m, S.stein('#5a4038', '#ff7a30', 2.), 3)
    for s in (-1, 1):
        for i in range(3): lege([platte([(-.075, -.12), (.075, -.12), (.07, .1 - .05 * (i == 1)), (.01, .13 - .06 * i), (-.07, .09)], .13, b, .02)], s * (.36 + .17 * i), .52 - .11 * i, .2, rz=-s * 24 * i)
@u('fetzen_vom_blutbanner', 'feuer', pal=P)
def _():
    q = random.Random(6); n = 22; o = [(-.62 + 1.24 * i / n, .66 + q.uniform(-.015, .015)) for i in range(n + 1)]
    r = [(.62 + q.uniform(-.05, .02), .5 - .16 * i) for i in range(6)]; unten = [(.60 - 1.2 * i / 16, -.5 - .16 * math.sin(i * .8) + (.2 if i % 2 else -.1) * q.uniform(.4, 1.1)) for i in range(17)]; l = [(-.62 - q.uniform(-.05, .03), -.34 + .16 * i) for i in range(6)]
    t = S.tuch('#7c0e16', glanz=.35); lege([platte(o + r + unten + l, .03, t, .01), rohr([(-.74, .7, .02), (0, .72, .05), (.74, .69, .02)], .045, leder('#2a1a12')), naht_([(-.54, .5, .05), (-.5, .1, .05), (-.55, -.3, .05)], S.tuch('#050304'), .017, .1, .09)] + [lege(reif(.075, .02, metall(EISEN, .35), n=20), -.5 + .25 * i, .69, .03, ry=80) for i in range(5)] + [rohr([(x, .6, .04), (x + .03, .1, .06), (x - .02, -.4, .035)], [.03, .045, .01], t, seg=8) for x in (-.3, -.05, .2, .42)] + [platte([(-.12, .3), (.05, .22), (.16, -.05), (.02, -.18), (.06, .02), (-.1, .1)], .09, S.tuch('#1a0406'), .01)], 0, -.02, 0, rz=-7, ry=-14, rx=6)
@u('grubenlampe_von_ondion', 'licht', pal=P)
def _():
    g = metall(GOLD, .28); t = [lege(kugel(.3, S.glut('#ffc060', 3.2), 4, form=lambda c: V((c.x * .55, c.y * .9, c.z * .55))), 0, -.02, 0)] + [lege(drehen([(.02, .34), (.36, .32), (.4, .24), (.3, .2)], g), 0, .22, 0), lege(drehen([(.3, .0), (.42, -.06), (.42, -.22), (.3, -.28), (.02, -.28)], g), 0, -.36, 0)]
    t += [rohr([(math.cos(w) * .33, .44, math.sin(w) * .33), (math.cos(w) * .36, 0, math.sin(w) * .36), (math.cos(w) * .34, -.4, math.sin(w) * .34)], .018, g, seg=6) for w in (TAU * i / 10 for i in range(10))] + [lege(reif(.355, .016, g, n=40), 0, y, 0, rx=90) for y in (.2, 0, -.2)] + [lege(reif(.2, .028, g, n=30), 0, .72, 0)]
    lege(t, 0, -.04, 0, rx=14, ry=10, gr=1.12); schein(0, -.02, .3, '#ffc870', .8)
@u('steinbrecherfaeuste', 'erde', pal=P)
def _():
    m = metall('#6a6c74', .4); st_ = S.stein('#8a8a8e'); q = random.Random(2)
    panzerhand(m, metall(EISEN, .4), None, lambda: [lege(fels(.13, st_, i + 3, 10, (1, .85, .8)), -.24 + .16 * i, .27 - .02 * abs(i - 1.5), .2) for i in range(4)]); funken(12, (0, .1), .7, '#d8d0c4')
@u('ring_ohne_haupt', 'dunkel', pal=P)
def _(): m = metall('#1e1c24', .22); lege([ringband(.56, .085, m), lege([krappen('rund', .19, m, 6, .035), reif(.2, .035, m), lege(kugel(.16, _farbe(0., 0., 0.), 3, form=lambda c: V((c.x, c.y, c.z * .3))), 0, 0, -.02)], 0, .63, .1), rohr([(math.cos(w) * .505, math.sin(w) * .505 - 0, .02 + .03 * math.sin(w * 23)) for w in (math.pi * 1.08 + math.pi * .84 * i / 60 for i in range(61))], .013, S.glut('#ff2a1a', 4.), roh=True, seg=5)], 0, -.16, 0, ry=24, rx=-20, rz=6, gr=1.16)
