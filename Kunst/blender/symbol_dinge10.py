"""Überliefertes aus Akt IX: Nandemar, die Spiegelhalle und Ungwemar."""
from symbol_dinge8 import *
from symbol_dinge8 import _farbe
P = PAL['grau']
def hoehe(): s = K.n('ShaderNodeSeparateXYZ'); tc = K.n('ShaderNodeTexCoord'); K.t.links.new(tc.outputs['Object'], s.inputs[0]); return K(s.outputs[1])
@S.stoff
def _schleier():
    """Dünnes graues Tuch, am Saum verrußt: in der Aufsicht durchsichtig, an den Falten dicht."""
    n = rausch(4, 6, .6); y = hoehe(); f = rand_(.5); russ = 1. - (y + (n - .5) * .55).glatt(-.86, -.38); c = mix(russ, '#b4b6c2', '#09080a')
    aus = S._bsdf(c, 0, .7, .3, bump=rausch(70, 2), bumpkraft=.12, kante=0., dunkel=.45, leucht='#8890a8', leuchtkraft=(1. - russ) * f * .35); an(aus.node.inputs['Alpha'], (f.glatt(.1, .85) * .5 + .2 + russ * .5).sat()); return aus
@S.stoff
def _nassleder(farbe='#3c3e4c'):
    """Leder, unten nass: dunkel und blank, mit welliger Wasserlinie."""
    n = rausch(9, 6); nass = 1. - (hoehe() + (rausch(3, 2) - .5) * .16).glatt(-.36, -.31)
    aus = S._bsdf(mix(nass, mix(n.glatt(.3, .7), farbe, misch(farbe, '#0a0605', .45)), '#10192c'), 0, .55 - nass * .37, .5, bump=rausch(38, 3), bumpkraft=.25, kante=.3, kantfarbe='#a8b4cc'); an(aus.node.inputs['Coat Weight'], nass); return aus
@S.stoff
def _wasser(): return S._bsdf('#0a3458', 0, .06, .8, kante=0., dunkel=.3, lack=1., leucht='#1c78b8', leuchtkraft=.35)
@S.stoff
def _blindglas():
    """Altes Spiegelglas: milchig, vom Rand her schwarz angelaufen. Matt, damit sich nichts darin spiegelt."""
    n = rausch(3.4, 7, .8); s = K.n('ShaderNodeSeparateXYZ'); tc = K.n('ShaderNodeTexCoord'); K.t.links.new(tc.outputs['Object'], s.inputs[0]); x, y = K(s.outputs[0]), K(s.outputs[1]); r = ((x / .40) ** 2. + ((y - .02) / .40) ** 2.) ** .5
    al = (r + (n - .5) * 1.5).glatt(.62, 1.12); c = mix(al, mix(n.glatt(.35, .7), '#c4d0d4', '#8a9a9c'), '#17130f'); return S._bsdf(c, .15, .62, .3, bump=n, bumpkraft=.12, kante=.1, dunkel=.3, leucht='#9ab4bc', leuchtkraft=(1. - al) * .22)
@u('tausendundeins', 'feuer', pal=P)
def _():
    e = metall('#34323a', .42); d = S.stein('#1c1819'); kettchen(metall('#6a6468', .35), unten=.5)
    t = [drehen([(0, -.74), (.05, -.72), (.075, -.66), (.05, -.6), (.05, -.2), (.08, -.1), (.17, .02), (.2, .12), (.15, .13), (.0, .09)], e, 28), rohr([(-.15, .02, 0), (-.36, .16, 0), (-.34, .48, 0), (0, .68, 0), (.34, .48, 0), (.36, .16, 0), (.15, .02, 0)], .032, e), lege(reif(.07, .024, e, n=24), 0, .74, 0, ry=50), lege(kugel(.12, d, 3, form=lambda c: V((c.x, c.y * .7, c.z))), 0, .1, 0)]
    t += [lege(reif(.062, .02, e, n=20), 0, -.5 + .09 * i, 0, rx=90) for i in range(4)] + [lege(klinge(.2, lambda q: .035 * (1 - q) + .004, .02, e, n=8), .17 * math.sin(w), .08, .17 * math.cos(w), rz=-22 * math.sin(w)) for w in (TAU * i / 6 + .5 for i in range(6))]
    lege(t, 0, -.19, .1, gr=.98); lege(stern(.13, S.glut('#ffb040', 7.), 4, .3, .06, 1.), .0, .10, .3); schein(0, .10, .10, '#ffa040', 1.5, kreuz=.8); schein(0, .10, .2, '#ff6a18', .25)
@u('nagel_aus_der_letzten_tuer', 'erde', pal=P)
def _():
    m = S._rost_(); n = 70; r = lambda q: .56 + .05 * q
    p = [(math.sin(w) * (.57 + .20 * (max(0, i / n - .8) / .2) ** 1.5), math.cos(w) * (.57 + .20 * (max(0, i / n - .8) / .2) ** 1.5), .12 - .1 * i / n) for i, w in ((i, .22 + (TAU - .60) * i / n) for i in range(n + 1))]
    t = [rohr([(-.02, .76, .14), (.03, .65, .13)] + p, lambda q: .105 - .02 * q if q < .72 else .0906 * (1 - ((q - .72) / .28) ** 2.) + .003, m, seg=4, roh=True, glatt=False)]
    t.append(nach([drehen([(0, -.035), (.23, -.035), (.255, 0), (.235, .035), (0, .05)], m, 9, kant=True)], (-.02, .74, .14), (-.08, .96, .25)))
    lege(t, .03, -.16, 0, ry=20, rx=14, rz=-4, gr=1.12)
@S.stoff
def _rostnagel(): n = rausch(5, 7, .3); return S._bsdf(mix(n.glatt(.5, .64), '#6c6e78', '#7a3c1e'), .8, .42, bump=rausch(10, 5), bumpkraft=.45, kante=.7)
S._rost_ = _rostnagel
@S.stoff
def _qualm(keim=0.):
    """Für band(): dünner Rauchfaden, weich nach allen Seiten."""
    u, v = S.uv(); n = rausch(1., 4, .8, vek=S.vek(v * 1.6, u * 3.2, keim)); q = (v * 2. - 1. + (n - .5) * 1.1).abs(); a = (1. - q.glatt(.0, .62)) * u.glatt(0., .15) * (1. - u.glatt(.45, 1.)); return S._leucht('#a4a4b0', .8, a * .95)
@u('schleier_der_loescherin', 'dunkel', pal=P)
def _():
    r = []; m = _schleier(); s = metall(SILBER, .2); t = [loft([(.74, .17, .14), (.62, .33, .21), (.35, .42, .27), (0, .5, .31), (-.5, .64, .37), (-.92, .82, .44)], m, 11, lambda q: .13 * max(0, q - .1), lambda q: 2 + 20 * max(0, q - .2), dick=0, wo=r)]
    t += [rohr([q for q in r[0]], .022, s, roh=True, seg=7), lege(reif(.075, .02, s, n=24), 0, .7, .19), lege(kugel(.045, S.stein('#141012'), 2), 0, .7, .19)]
    lege(t, 0, .06, 0, ry=-12, gr=.95)
    for x, h, k, b in ((-.52, 1.0, 1., .30), (.60, 1.35, 5., .34), (.12, .8, 9., .26)): band([(x, -.86, .5), (x + .09, -.86 + h * .3, .5), (x - .08, -.86 + h * .65, .5), (x + .05, -.86 + h, .4)], [b * .5, b * .8, b * 1.1, b * 1.3], _qualm(k), fein=16)
@u('lichtklinge_aus_haus_tinwen', 'licht', pal=P)
def _():
    l = 1.62; b = lambda q: (.054 + .026 * math.sin(math.pi * min(1, q * 1.15)) ** 2) * (1 if q < .72 else max(0, 1 - ((q - .72) / .28) ** 1.7)); k = lambda q: .10 * q * q; g = metall(GOLD, .22); s = metall('#c4ccd8', .2)
    t = [klinge(l, lambda q: b(q) + .020 * (1 if q < .96 else .4), .012, S.glut('#ffb040', 3.2, '#ffd890'), krumm=k), klinge(l * .975, lambda q: b(q) * .9, .05, s, krumm=k, hohl=.35), rohr([(k(q) , l * q, .05) for q in (.05, .2, .4, .6, .74)], [.012, .012, .010, .008, .002], S.glut('#ffc868', 3.), seg=6)]
    for d in (-1, 1): t += [rohr([(0, -.02, .02), (.13 * d, .0, .03), (.23 * d, .09, .02), (.2 * d, .2, 0)], [.045, .04, .028, .004], s, seg=10), rohr([(.05 * d, -.03, .03), (.14 * d, -.1, .03), (.2 * d, -.07, .02)], [.026, .022, .004], g, seg=8)]
    t += [lege([geschliffen('blatt', .075, S.edelstein('#ffb030', '#fff4d0', 1.2))], 0, .0, .06), rohr([(0, -.04, 0), (.0, -.28, 0), (-.03, -.5, 0)], [.045, .052, .04], leder('#e4dcc8')), lege(klinge(.2, blattbreite(.055, .4), .04, g, n=12), -.03, -.48, 0, rz=176)] + [lege(reif(.052, .011, g, n=18, seg=6), -.004 * i, -.1 - i * .085, 0, rx=80) for i in range(5)]
    lege(t, -.50, -.48, 0, rz=-42, gr=.96); schein(.15, .22, .5, '#ffb850', .10)
@u('blindes_glas', 'grau')
def _():
    l = leder('#4a3a34'); s = metall('#8a8c94', .34); t = [loft([(.84, .01, .01), (.78, .16, .17), (.62, .32, .34), (.36, .42, .45), (.05, .44, .47), (-.25, .43, .45), (-.55, .47, .47)], l, offen=lambda q: 0 if q < .55 else 20, dick=.04)]
    # Visier: gewölbte Scheibe im Rahmen, zum Kinn hin spitz
    u_ = weich([(0, .36), (.26, .33), (.39, .14), (.34, -.16), (.16, -.42), (0, -.52), (-.16, -.42), (-.34, -.16), (-.39, .14), (-.26, .33)], 6, True); z_ = lambda x: -.32 * x * x * 2.2
    o = schale([(p.x, p.y) for p in u_], lambda r: 0, _blindglas(), 16)
    for v in o.data.vertices: v.co.z += z_(v.co.x)
    t += [lege([o, rohr([(p.x, p.y, z_(p.x) + .01) for p in u_], .04, s, roh=True, zu=True, seg=10)], 0, -.06, .56)]
    t += [rohr([(0, .32, .53), (0, .6, .42), (0, .84, .08), (0, .8, -.2)], [.035, .055, .05, .03], s), rohr([(math.sin(w) * .46, .34, math.cos(w) * .48) for w in (TAU * i / 50 for i in range(50))], .03, s, roh=True, zu=True)] + [lege(kugel(.075, s, 3, form=lambda c: V((c.x * .6, c.y, c.z))), .44 * d, .02, .28) for d in (-1, 1)]
    lege(t, 0, -.14, 0, ry=-24, rx=6, gr=1.14)
@u('wasserstiefel', 'eis', pal=P)
def _():
    m = _nassleder(); lege([stiefel(m, leder('#0c0d14'), metall('#7a8498', .25), .95, ranken=0, extra=lambda: [rohr([(-.12 + math.sin(w) * .2, .12, math.cos(w) * .185) for w in (TAU * i / 30 for i in range(30))], .022, leder('#1c1c26'), roh=True, zu=True, seg=8), lege(reif(.045, .014, metall(SILBER, .2), n=20), -.08, .12, .2)])], -.02, .06, 0, gr=.79)
    w = [lege(kugel(.98, _wasser(), 5, form=lambda c: V((c.x, c.y * .02, c.z * .62))), 0, 0, 0)] + [lege([reif(r, d, S.glut('#a8e4ff', k), n=80)], rx=90, gr=(1, .62, 1)) for r, d, k in ((.96, .020, 2.2), (.72, .013, 1.1))]
    lege(w, 0, -.66, 0, rx=20, gr=.94)
@u('pilzlaterne', 'gewebe', pal=P)
def _():
    k = S._elfenbein(); se = S.tuch('#8f9c88', glanz=.5); gr = S.glut('#4cf06a', 2.4, '#d8ffd0'); eis_ = metall('#8a8478', .3)
    lege([gurt(leder('#3a2820'), lege([reif(.13, .035, k, n=30)], 0, 0, .68), .15, eis_)], 0, .42, 0, gr=.95)
    t = [rohr([(math.sin(w) * a, y, math.cos(w) * a) for a, y in ((.1, .47), (.3, .3), (.36, .0), (.33, -.34))], [.022, .036, .03, .042], k, seg=8) for w in (TAU * i / 6 + .52 for i in range(6))]
    t += [drehen([(0, .52), (.12, .5), (.25, .4), (.36, .27), (.33, .27), (.0, .42)], se, 6, kant=True), drehen([(0, -.44), (.3, -.44), (.38, -.38), (.36, -.31), (0, -.31)], k, 32), lege(reif(.09, .024, k, n=24), 0, .58, 0, ry=30)]
    t += [drehen([(.11, -.32), (.075, -.2), (.06, .0)], S.glut('#c8ffb8', 1.3), 20), drehen([(.0, .2), (.12, .17), (.21, .07), (.25, -.05), (.2, -.07), (.0, -.03)], gr, 32)] + [lege(kugel(d, S.glut('#f4ffe8', 3.), 2), x, y, z_) for x, y, z_, d in ((-.08, .09, .19, .035), (.07, .02, .23, .03), (.02, .15, .12, .025), (-.15, -.01, .18, .02))]
    t += [drehen([(.035, -.32), (.03, -.2)], S.glut('#c8ffb8', 1.3), 12)]
    lege(t, 0, -.33, .62, rx=10, ry=8, gr=.98); schein(0, -.3, .3, '#50f070', .5); funken(8, (0, -.25), .45, '#a0ffa8', gr=.8)
@u('faden__den_sie_behielt', 'gewebe', pal=P)
def _():
    l = leder('#88868f'); s = leder('#6c6a74'); f = S.glut('#d8fff0', 1.7); X_ = (-.25, -.085, .075, .235)
    def eine(links):
        t = [hand('schale', l, links=links), loft([(.12, .235, .2), (-.1, .25, .21), (-.45, .31, .25), (-.60, .34, .27)], l), loft([(-.56, .35, .275), (-.64, .352, .28)], s)] + [rohr([(x, .3, -.13), (x * .8, .1, -.215), (x * .6, -.06, -.23)], [.004, .012, .004], s, seg=6) for x in X_]
        w = [] # der Faden: um jeden Finger zwei Schläge, dazwischen von Finger zu Finger
        for i, x in enumerate(X_):
            w += [(x + math.sin(a) * .07, (.55, .65, .66, .56)[i] + .055 * a / TAU, -math.cos(a) * .085) for a in (-math.pi + 2 * TAU * j / 28 for j in range(29))]
        t.append(rohr(w, .0165, f, seg=7, fein=3)); return leer(t)
    lege([eine(False)], .34, -.36, .2, rz=-14, ry=172, gr=1.02); lege([eine(True)], -.34, -.22, -.2, rz=14, ry=-172, gr=1.02)
    rohr([(-.24, .42, .06), (-.10, .14, .34), (.08, .06, .42), (.22, .28, .36)], .017, f, seg=7, fein=12)
    rohr([(.70, .14, .30), (.82, -.06, .45), (.74, -.36, .5), (.84, -.55, .5), (.76, -.72, .5)], .018, f, seg=7, fein=12)
    [rohr([(.765, -.70, .5), (.75 + a, -.80, .5), (.75 + 1.9 * a, -.88 + abs(a) * .4, .5)], [.011, .008, .002], f, seg=5) for a in (-.05, -.015, .02, .055)]
@u('die_achte', 'gewebe', pal=P)
def _():
    c = '#f2eee4'; r = .6; offen = math.radians(38); g = S.tuch(c, glanz=.3); W = [offen + TAU * i / 8 for i in range(8)]; a0, a1 = offen + .17, offen + TAU - .17
    t = [seil([(math.sin(a0 + (a1 - a0) * i / 60) * r, math.cos(a0 + (a1 - a0) * i / 60) * r, 0) for i in range(61)], .058, c, .06, 0)]
    for w in W[1:]: t.append(lege([knoten(.075, .042, c, .06, 2, 3), lege(kugel(.09, S.tuch('#d8d2c4'), 3), 0, 0, -.02)], math.sin(w) * r, math.cos(w) * r, .04, rz=-math.degrees(w), gr=1.15))
    p = lambda w, q=r: V((math.sin(w) * q, math.cos(w) * q, .02)) # der achte: aufgegangen, zwei gewellte Enden
    A, B = p(a0), p(a1)
    for S_, pts in ((A, [(.08, .10, .06), (.24, .06, .1), (.2, -.09, .12), (.36, -.12, .1)]), (B, [(.08, .13, .08), (.2, .2, .1), (.12, .33, .1), (.26, .40, .08)])):
        t.append(seil([tuple(S_)] + [tuple(S_ + V(q)) for q in pts], .046, c, .06, 0)); e = S_ + V(pts[-1]); d = (V(pts[-1]) - V(pts[-2])).normalized(); n_ = V((-d.y, d.x, 0)); t += [rohr([tuple(e), tuple(e + d * .07 + n_ * k), tuple(e + d * .14 + n_ * k * 2.2)], [.02, .014, .003], g, seg=6) for k in (-.035, 0, .035)]
    lege(t, -.09, -.13, 0, ry=14, rx=-10, gr=1.04)
