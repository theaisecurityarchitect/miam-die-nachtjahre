"""Sterne, Steine, Amulette, Ringe, Zeichen und überlieferte Stücke (durchsichtiger Rand)."""
from symbol_ruest import *
ELE = {'erde': '#96581c', 'feuer': '#ff4a10', 'eis': '#38a8ff', 'sturm': '#7a5cff', 'licht': '#ffd83a', 'dunkel': '#8a28e0', 'gewebe': '#1fd0a0'}
FORM = {'erde': 'eck', 'feuer': 'tropfen', 'eis': 'sechs', 'sturm': 'raute', 'licht': 'rund', 'dunkel': 'blatt', 'gewebe': 'kissen'}
def st(pfad, el='grau', **o):
    def d(f): bild(pfad, el, form='frei', **{**dict(schein=.8, hof=0), **o})(lambda: f()); return f
    return d
def steinstoff(el, kraft=.7): return S.edelstein(ELE[el], misch(ELE[el], '#ffffff', .75), kraft)
# ------------------------------------------------------------------ Steine: Splitter, Stein, Stern
for _e in ELE:
    @st('Steine/stein_%s_1' % _e, _e)
    def _(e=_e): lege([lege(kristall(1.3, .3, steinstoff(e, .55), 5, .42, .25, 7), -.1, -.72), lege(kristall(.7, .19, steinstoff(e, .55), 5, .45, .25, 9), .26, -.62, .15, rz=-26), lege(kristall(.5, .15, steinstoff(e, .55), 5, .45, .25, 4), -.38, -.6, .1, rz=30)], rz=-14, ry=15)
    @st('Steine/stein_%s_2' % _e, _e)
    def _(e=_e): lege([geschliffen(FORM[e], .72, steinstoff(e, .4)), reif(.01, .005, metall(GOLD))], rx=-16, ry=18, rz=-8)
    @st('Steine/stein_%s_3' % _e, _e)
    def _(e=_e):
        g = metall(GOLD, .2); t = [reif(.67, .035, g), geschliffen(FORM[e], .52, steinstoff(e, .8)), krappen(FORM[e], .52, g, 6)] + [lege([lege(klinge(.38 if i % 2 else .52, lambda q: .13 * (1 - q) ** .9, .09, g, n=8), 0, .5)], z=-.12, rz=45 * i) for i in range(8)] + [lege([geschliffen('blatt', .075, steinstoff(e, 1.))], math.sin(TAU * i / 8 + .39) * .67, math.cos(TAU * i / 8 + .39) * .67, -.02) for i in range(8)]
        lege(t, rx=-10, ry=10); schein(0, 0, .16, misch(ELE[e], '#ffffff', .6), .9, kreuz=.8)
# ------------------------------------------------------------------ Sterne der Karte
def sternkern(e, gross):
    c = S.glut(ELE[e], 2.2, misch(ELE[e], '#ffffff', .8)); m = steinstoff(e, 1.2)
    if e == 'erde': return [fels(.42, S.stein('#8a5a30', '#ffb040', 6.), 5, 22), lege(kristall(.5, .13, S.edelstein('#ffb040', '#ffffff', 1.), 5), 0, .2, .1)]
    if e == 'feuer': return [lege(zunge(.95, .3, S.flammen(FEUER, 5.)), 0, -.45, .1), lege(zunge(.65, .22, S.flammen(FEUER, 5., 1., 4.), .2), -.14, -.44, .15, rz=10), lege(zunge(.6, .22, S.flammen(FEUER, 5., 1., 9.), -.2), .16, -.44, .15, rz=-10)]
    if e == 'eis': return [flocke(.52, S.eis('#2a90e8', '#ffffff', 1.3, .7), .042)]
    if e == 'sturm': return [lege(MOTIVE['blitzkeil'](), gr=.58)]
    if e == 'licht': return [stern(.56, c, 8, .32, .16)]
    if e == 'dunkel': return [lege(mond(.46, S.glut('#a050f0', 1.8, '#f0d8ff'), .42), .08, 0, rz=-28)]
    return [knoten(.36, .08, '#5fd8b4', .7)]
for _e in ELE:
    @st('Sterne/' + _e, _e)
    def _(e=_e): lege(sternkern(e, 0), gr=1.02); reif(.72, .05, metall(SILBER, .2)); reif(.72, .018, S.glut(ELE[e], 2.)).location.z = .05; lege(kugel(.66, dunst(ELE[e], .35, 1.4), 3), 0, 0, -.7)
    @st('Sterne/%s_gross' % _e, _e)
    def _(e=_e):
        g = metall(GOLD, .22); lege(sternkern(e, 1), gr=.98, z=.05); reif(.6, .05, g); reif(.6, .02, S.glut(ELE[e], 3.)).location.z = .05
        for i in range(8): lege([lege(klinge(.34 if i % 2 else .22, blattbreite(.1 if i % 2 else .07, .4), .06, g, n=12), 0, .58), lege([geschliffen('blatt', .055, steinstoff(e, 1.))], 0, .71, .06)] if i % 2 else [lege(klinge(.3, blattbreite(.08, .4), .06, metall(SILBER, .2), n=12), 0, .58)], rz=45 * i)
        lege(kugel(.55, dunst(ELE[e], .5, 1.4), 3), 0, 0, -.7); schein(0, 0, .5, ELE[e], .25)
@st('Sterne/mitte', 'licht')
def _():
    g = metall(GOLD, .2); s = metall(SILBER, .18); stern(.9, g, 8, .3, .16, .6); lege(stern(.5, S.glut('#ffe8a0', 3.), 8, .42, .2, 1.), 0, 0, .06, rz=22.5); reif(.52, .04, s); lege([rohr([(-.42, .06, 0), (-.3, -.14, .06), (0, -.24, .1), (.3, -.14, .06), (.46, .14, 0)], [.02, .06, .075, .06, .01], s), lege(klinge(.55, blattbreite(.16, .3), .03, s, krumm=lambda q: .1 * math.sin(q * 3), n=14), -.02, -.18, .1)], 0, 0, .24, gr=.8); schein(0, 0, .3, '#ffe0a0', .7, kreuz=1)
@st('Sterne/ende', 'dunkel')
def _():
    g = metall('#c0b0d8', .2); kugel(.4, S.schatten('#05020a', '#ffb060', 3., .5), 4); reif(.46, .035, S.glut('#ffb050', 3.5))
    for i in range(12): lege([lege(klinge(.42 if i % 3 == 0 else .26, lambda q: .085 * (1 - q) ** .8, .07, g, krumm=lambda q: .07 * q * q, n=12), 0, .5)], rz=30 * i)
    reif(.53, .045, g)
# ------------------------------------------------------------------ Amulette
def anhaenger(form, p):
    g = metall([EISEN, '#aeb4c0', GOLD, GOLD][p - 1] if p > 1 else '#8a7a68', .3 - .03 * p); s = metall(SILBER, .18); t = []; z = metall(GOLD if p > 2 else SILBER, .22)
    if form == 'glut':
        t = [kugel(.3, S.stein('#4a2a1e', '#ff6a10', 5. + p), 4, form=lambda c: V((c.x, c.y * 1.15, c.z * .8))) if p < 3 else geschliffen('tropfen', .36, S.edelstein('#ff4a10', '#ffd890', .7 + .3 * p))]; t += [rohr([(0, -.42, .02), (.3 * a, -.2, .22 * b), (.32 * a, .12, .2 * b), (0, .42, 0)], .022 + .004 * p, g, seg=8) for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1))]
    if form == 'stern':
        t = [stern(.42 + .03 * p, S.eis('#8aa8e8', '#ffffff', .8) if p < 4 else S.glut('#e8f0ff', 2.6), [4, 8, 8, 8][p - 1], .34, .16, .62)]; t += [reif(.36, .02 + .004 * p, g)] if p > 1 else []
    if form == 'feder':
        t = [lege(feder(.95, .15, tuch('#f0ede4', glanz=.4), .1), -.02, -.62, 0, rz=0)]; t += [lege(feder(.72, .11, tuch('#dfe6ee', glanz=.4), .1), 0, -.44, -.03, rz=s * 20) for s in ((-1, 1) if p > 1 else ())]; t += [drehen([(.0, .24), (.07, .26), (.08, .36), (.05, .44), (0, .46)], g)] 
        if p == 4: t.append(rohr([(0, -.6, .03), (0, -.1, .03), (.0, .3, .03)], .014, S.glut('#d8ecff', 5), seg=6))
    if form == 'phiole':
        f = ['#8a3ad0', '#a02ac8', '#c82a6a', '#ff3a5a'][p - 1]; t = [lege([MOTIVE['phiole'](f)] , 0, -.12, 0, gr=.72)]
    if p > 2:
        t += [ranke([(.06 * s, .4, .02), (.34 * s, .36, .04), (.52 * s, .1, .04), (.46 * s, -.16, .02), (.3 * s, -.1, .04)], .035, z, 2, .16) for s in (-1, 1)] + [lege([geschliffen('rund', .055, S.edelstein(*(('#ff5a10', '#ffe0a0') if form in ('glut', 'phiole') else ('#5aa8ff', '#ffffff')), 1.))], .52 * s, .1, .08) for s in (-1, 1)]
    if p == 4: t += [lege(klinge(.34, blattbreite(.07, .4), .04, z, n=12), 0, -.52, -.03, rz=180)] + [lege(klinge(.28, blattbreite(.06, .4), .04, z, n=12), .1 * s, -.48, -.03, rz=180 + s * 34) for s in (-1, 1)]
    t += [lege(reif(.075, .02, g, n=24, seg=8), 0, .52, 0, ry=50)]; return leer(t)
SCH = {'glut': '#ff7a20', 'stern': '#c8dcff', 'feder': '#d8ecff', 'phiole': '#ff5a90'}
for _f in SCH:
    for _p in (1, 2, 3, 4):
        @st('Stuecke/amulett_%s_%d' % (_f, _p), {'glut': 'feuer', 'stern': 'eis', 'feder': 'eis', 'phiole': 'dunkel'}[_f])
        def _(f=_f, p=_p):
            lege([halskette(p, unten=.36)], z=-.05); lege(anhaenger(f, p), 0, -.24 + (.1 if p == 4 else 0), .1, gr=.98 if p == 4 else 1.12)
            if p == 4: schein(0, -.3, .42, SCH[f], .5); funken(16, (0, -.3), .6, SCH[f], gr=.8)
# ------------------------------------------------------------------ Ringe
def ring(form, p):
    m = metall(['#a0a4ac', SILBER, SILBER, GOLD][p - 1], .24 - .02 * p); g = metall(GOLD, .2); s = metall(SILBER, .18); stz = {'silber': ('#4aa8ff', '#ffffff'), 'kiel': ('#1fc0c8', '#e8ffff'), 'faden': ('#1fd0a0', '#e0fff4'), 'stein': ('#d02040', '#ffc0b0')}[form]; e = S.edelstein(*stz, .5 + .25 * p); t = []; r = .6
    if form == 'silber':
        t = [ringband(r, .085 + .008 * p, m)]
        if p > 1: t += [rohr([(math.sin(w) * r, math.cos(w) * r, .09 + .01 * p) for w in (TAU * i / 60 for i in range(60))], .016, g if p < 4 else S.glut('#8fd0ff', 3), roh=True, zu=True, seg=6)]
        if p > 2: t += [lege([geschliffen('raute', .15, e)], 0, r + .12, .06, rx=-30)] + [lege(klinge(.34, blattbreite(.07, .4), .05, m, n=12), .06 * s_, r + .04, .04, rz=-s_ * 76) for s_ in (-1, 1)]
        if p < 3: t += [lege(klinge(.3, blattbreite(.06 + .02 * p, .5), .05, m if p == 1 else g, n=12), -.15, r + .06, .04, rz=-90)]
    if form == 'kiel':
        t = [ringband(r, .075 + .006 * p, m, spitz=.26)]; t += [rohr([(math.sin(w) * (r - .1), math.cos(w) * (r - .1) + .26 * max(0, math.cos(w)) ** 10, .02) for w in (TAU * i / 60 for i in range(60))], .035, metall('#6a5038', .4) if p < 3 else g, roh=True, zu=True, seg=8)]
        t += [rohr([(0, r + .22, 0), (.1, r + .42, 0), (0, r + .5, 0), (-.09, r + .42, 0)], [.06, .045, .03, .005], m if p < 4 else g)] if p > 1 else []
        if p > 2: t += [lege([geschliffen('blatt', .11, e)], 0, r + .12, .12)] + [lege(klinge(.4, blattbreite(.075, .4), .04, g, n=12), .1 * s_, r + .08, .02, rz=-s_ * 100) for s_ in (-1, 1)]
    if form == 'faden':
        c = ['#9ab8a8', '#7fe0c0', '#7fe0c0', '#a0ffe0'][p - 1]; t = [seil([(math.sin(TAU * i / 40) * r, math.cos(TAU * i / 40) * r, 0) for i in range(40)], .105, c, .1 + .1 * p, 1)]
        t += [lege(knoten(.22, .05, c, .3 + .15 * p), 0, r + .06, .05)] if p > 1 else []; t += [lege(reif(.13, .025, g, n=28, seg=8), math.sin(w) * r, math.cos(w) * r, 0, ry=90, rx=0, rz=-math.degrees(w)) for w in ((.9, -.9, 2.4, -2.4) if p > 2 else ())]
        if p > 2: t += [lege([geschliffen('rund', .1, e)], 0, r + .08, .16)]
    if form == 'stein':
        t = [ringband(r, .08 + .008 * p, m if p < 4 else g)]; gr = .17 + .035 * p; t += [lege([S.fels(gr * .95, S.stein('#8a8078'), 3) if p == 1 else geschliffen(['', 'kissen', 'eck', 'rund'][p - 1], gr, e)] + ([krappen(['', 'kissen', 'eck', 'rund'][p - 1], gr, g if p > 2 else s, 5, .022)] if p > 1 else []), 0, r + gr * .62, .06, rx=-24)]
        if p > 2: t += [lege([geschliffen('rund', .07, S.edelstein('#ffffff', '#ffffff', .8))], .3 * s_, r - .02, .1) for s_ in (-1, 1)] + [ranke([(.36 * s_, r - .12, .06), (.52 * s_, r - .3, .08), (.46 * s_, r - .48, .1)], .03, g, 2, .12) for s_ in (-1, 1)]
    return leer(t)
RSCH = {'silber': '#8fd0ff', 'kiel': '#7ff0f0', 'faden': '#8fffd8', 'stein': '#ff6070'}
for _f in RSCH:
    for _p in (1, 2, 3, 4):
        @st('Stuecke/ring_%s_%d' % (_f, _p), {'silber': 'eis', 'kiel': 'gewebe', 'faden': 'gewebe', 'stein': 'feuer'}[_f])
        def _(f=_f, p=_p):
            lege([ring(f, p)], .02, -.12 - (.07 * p if f == 'stein' else 0), 0, ry=34, rx=16, rz=-10, gr=1.12 - (.05 * p if f == 'stein' else 0))
            if p == 4: schein(.0, .52, .2, RSCH[f], 1., kreuz=.8); schein(0, 0, .6, RSCH[f], .14); funken(12, (0, .2), .7, RSCH[f], gr=.8)
# ------------------------------------------------------------------ Zeichen
def z(name, el='grau', **o): return st('Zeichen/' + name, el, **o)
@z('glut', 'feuer')
def _(): lege([kugel(.44, S.stein('#3a1c12', '#ff6a08', 9.), 4, form=lambda c: V((c.x * 1.05, c.y * .85, c.z)))], 0, -.32, .1); lege(feuer(1.25, .36, 6), 0, -.42, -.05); funken(26, (0, .3), .6, '#ffb040', richtung=90, zug=.03); schein(0, -.2, .5, '#ff7a20', .35)
L = lambda: metall('#8a8478', .45)
def leerbild(platz, f): bild('Zeichen/leer_' + platz, 'grau', form='frei', blass=True, schein=0., saum=.4)(f)
leerbild('waffe', lambda: lege([schwert(1.5, .12, L(), leder('#6a645c'), zier=L())], -.42, -.5, 0, rz=-40, gr=.95))
leerbild('ruestung', lambda: lege([brustharnisch(L(), L(), L())], 0, 0, 0, gr=1.15))
leerbild('helm', lambda: lege([helm(L(), L())], 0, -.15, 0, ry=-24, gr=1.05))
leerbild('handschuhe', lambda: panzerhand(L(), L()))
leerbild('amulett', lambda: (lege([rohr([(-.62, 1.0, -.2), (-.4, .6, 0), (0, .2, .1), (.4, .6, 0), (.62, 1.0, -.2)], .035, L())]), lege([geschliffen('tropfen', .36, L()), krappen('tropfen', .36, L(), 6, .04)], 0, -.32, .1)))
leerbild('ring', lambda: lege([ringband(.58, .1, L()), lege([geschliffen('kissen', .26, L())], 0, .76, .05, rx=-24)], 0, -.12, 0, ry=34, rx=16, rz=-10, gr=1.1))
leerbild('schultern', lambda: lege([schultern(L(), L())], 0, .1, 0))
leerbild('guertel', lambda: lege([gurt(L(), zier=L(), naehte=0)], 0, 0, 0, gr=.95))
leerbild('stiefel', lambda: lege([stiefel(L(), L(), L())], .0, .05, 0, gr=.95))
leerbild('umhang', lambda: lege([umhang(L(), L())], 0, .1, 0, gr=.98))
def panzerhand(mat, zier, stulpe=None, extra=None, name='Magier', y=-.42, finger=1):
    """Paar Panzerhandschuhe mit Stulpe."""
    def eine(l):
        h = hand('schale', mat, links=l); s = -1 if l else 1; t = [h, loft([(.12, .235, .2), (-.1, .25, .21), (-.45, .36, .28), (-.62, .42, .32)], stulpe or mat), loft([(-.58, .42, .325), (-.68, .435, .34)], zier), loft([(.06, .25, .215), (.0, .255, .22)], zier), lege(klinge(.42, blattbreite(.1, .45), .05, zier, n=14), 0, -.5, .3, rx=-8)]
        if finger: t += [lege(schale([(math.cos(w) * .2, math.sin(w) * .24) for w in (TAU * i / 30 for i in range(30))], lambda r: .09 * (1 - r * r), mat), .0, .36, .16)]
        return leer(t + ([lege(extra(), ry=180)] if extra else []))
    lege([eine(False)], .32, y + .05, .2, rz=-14, ry=170, gr=1.02); lege([eine(True)], -.34, y + .2, -.2, rz=14, ry=-170, gr=1.02)
@z('schmiede', 'feuer')
def _(): lege([amboss(metall('#7a7e8a', .34))], 0, -.32, 0, ry=-18, gr=1.0); lege([hammer(1.35, metall('#a8acb8', .3), S.glut('#ff7a20', 4))], -.12, .42, .35, rz=-48, gr=.78); schein(-.3, .02, .1, '#ffb050', 1.2); funken(30, (-.3, .02), .5, '#ffb050', .05)
@z('rucksack', 'erde')
def _():
    l = leder('#7a4a2a'); g = metall(GOLD, .24); t = [kugel(.6, l, 4, form=lambda c: V((math.copysign(abs(c.x / .6) ** .7, c.x) * .62, math.copysign(abs(c.y / .6) ** .75, c.y) * .62, c.z * .6))), lege(schale([(math.copysign(abs(math.cos(w)) ** .7, math.cos(w)) * .62, math.sin(w) * (.36 if math.sin(w) < 0 else .3)) for w in (TAU * i / 40 for i in range(40))], lambda r: .26 * (1 - r ** 3), leder('#5a3420')), 0, .34, .24, rx=-14), lege(rohr([(-.52, -.3, 0), (-.5, -.55, .1), (0, -.62, .3), (.5, -.55, .1), (.52, -.3, 0)], .05, leder('#4a2c1a')), 0, .2)]
    t += [lege([rohr([(0, .3, .1), (0, -.05, .22), (0, -.3, .2)], .05, leder('#4a2c1a'), flach=.4), lege(reif(.075, .02, g, n=20, seg=8), 0, -.12, .26)], x, .12, .28) for x in (0,)]; t += [lege([rohr([(-.62, 0, 0), (.62, 0, 0)], .17, tuch('#8a7f5a'), seg=20, fein=2)] + [lege(reif(.18, .025, leder('#4a2c1a'), n=28, seg=8), x, 0, 0, ry=90) for x in (-.35, .35)], 0, .82, .05), lege(klinge(.26, blattbreite(.07), .04, g, n=12), 0, -.46, .5)]; lege(t, 0, -.12, 0, ry=-22, rx=8, gr=.95)
@z('koennen', 'sturm')
def _(): schw = lege([schwert(1.35, .1, zier=metall(GOLD, .22))], -.42, -.52, .1, rz=-38); lege([stab(1.9, 'kristall')], -.46, .5, -.05, rz=38, gr=.95); lege([stern(.3, S.glut('#cfc2ff', 3.5), 8, .32, .12)], 0, .0, .4); schein(0, 0, .2, '#cfc2ff', .7, kreuz=.8)
@z('sterne', 'licht')
def _():
    p = [(-.62, -.5), (-.3, .1), (-.55, .62), (.15, .3), (.62, .62), (.42, -.2), (.08, -.68)]; k = metall(SILBER, .2)
    for a, b in ((0, 1), (1, 2), (1, 3), (3, 4), (3, 5), (5, 6)): rohr([(*p[a], 0), (*p[b], 0)], .018, S.glut('#a8c8ff', 2.), seg=6, fein=2)
    for i, q in enumerate(p): lege([stern(.3 if i == 3 else .19, S.glut('#ffcf50' if i == 3 else '#e8f0ff', 2.6), 8, .34, .1)], *q, .08)
    schein(.15, .3, .16, '#ffe0a0', .8, kreuz=.8)
@z('schloss', 'grau')
def _():
    g = metall('#8a8e9a', .3); go = metall(GOLD, .24); u = weich([(0, .3), (.45, .26), (.56, -.1), (.4, -.52), (0, -.82), (-.4, -.52), (-.56, -.1), (-.45, .26)], 6, True)
    lege([platte([(q.x, q.y) for q in u], .3, g, .04), rohr([(-.33, .2, .15), (-.35, .6, .15), (0, .9, .15), (.35, .6, .15), (.33, .2, .15)], .075, g), lege(drehen([(0, -.02), (.15, -.01), (.16, .02), (0, .03)], go), 0, -.12, .3, rx=90), rohr([(q.x * .84, q.y * .84 - .03, .3) for q in u], .02, go, roh=True, zu=True), lege(kugel(.075, S._leucht_schwarz(), 2), 0, -.08, .33), lege(klinge(.22, .035, .03, S._leucht_schwarz(), n=4), 0, -.3, .31)], 0, 0, 0, ry=-20, rx=6)
@S.stoff
def _leucht_schwarz(): return S._leucht((.004, .003, .006), 1.)
S._leucht_schwarz = _leucht_schwarz
@z('flasche', 'feuer')
def _(): lege([MOTIVE['phiole']('#c81408')], 0, -.08, 0, rz=-12, gr=1.15); schein(0, -.3, .4, '#ff7a30', .25); funken(14, (0, -.2), .4, '#ffc070')
@z('rolle', 'sturm')
def _():
    lege([stiefel(leder('#6b4a2e'), hoch=.55, paar=0)], .2, .1, .2, rz=-22, gr=.78)
    for i, (a, b) in enumerate((((-.95, .35), (-.1, .2)), ((-1.0, -.05), (-.15, -.1)), ((-.85, -.45), (.1, -.45)))): band([(*a, 0), ((a[0] + b[0]) / 2, a[1] + .06, 0), (*b, 0)], .2, S.schliere(farbfeuer('sturm'), 4., 6, i * 3., rand='mitte'))
    band([(-.6, -.75, 0), (.1, -.9, .1), (.75, -.65, .1), (.92, -.1, 0), (.7, .3, -.1)], .16, S.schliere(farbfeuer('sturm'), 5., 5, 8., kopf=.8, rand='mitte'))
# ------------------------------------------------------------------ Überlieferte Stücke
def u(name, el, **o): return st('Stuecke/u_' + name, el, **o)
@S.stoff
def _perlmutt(): f = rand_(.5); n = rausch(3, 4, 1.); return S._bsdf(verlauf((f * .8 + (n - .5) * .7 + .1).sat(), (0., '#3a5668'), (.4, '#7f9aa8'), (.7, '#d8b8d0'), (1., '#d8fff0')), .3, .2, .7, bump=n, bumpkraft=.4, kante=.5, lack=1.)
@S.stoff
def _schuppenhaut(): n = rausch(3, 7, .5); v = rausch(2.6, voronoi=True); r = (1. - v.glatt(0., .035)) * n.glatt(.42, .6); return S._bsdf(mix(n.glatt(.3, .7), '#8a5230', '#2c160c'), .1, .4, .6, bump=rausch(9, 6), bumpkraft=.5, leucht='#ffa020', leuchtkraft=r * 9., kante=.4, kantfarbe='#ffcf90')
@S.stoff
def _rost(): n = rausch(4, 7, .3); return S._bsdf(mix(n.glatt(.42, .6), '#5a5d66', '#8a3f1c'), .7, .5, bump=rausch(12, 6), bumpkraft=.5, kante=.4)
@S.stoff
def _seide(): f = rand_(.5); v = rausch(11, voronoi=True); return S._bsdf('#120e1c', 0, .4, .7, leucht='#7a68b8', leuchtkraft=(1. - v.glatt(0., .06)) * .35 + (f ** 3.) * .9, kante=0., dunkel=.3)
def kettchen(m=None, unten=.36): return lege([kette([(-.62, 1.25, -.35), (-.42, .85, -.1), (-.12, unten + .1, 0), (0, unten, .02), (.12, unten + .1, 0), (.42, .85, -.1), (.62, 1.25, -.35)], m or metall(SILBER, .24), .06, .016)], z=-.05)
@u('erste_lampe', 'licht')
def _():
    s = metall(SILBER, .18); kettchen(); lege([drehen([(0, -.52), (.16, -.5), (.2, -.44), (.1, -.38), (.12, -.34)], s), drehen([(.12, .3), (.22, .34), (.2, .4), (.07, .5), (.05, .6), (0, .62)], s), lege(kugel(.36, S.edelstein('#fff0d0', '#ffffff', .5), 3, form=lambda c: V((c.x, c.y * .95, c.z)))), lege(zunge(.45, .15, S.flammen(FEUER, 6.)), 0, -.24, .1), kugel(.2, dunst('#ffe0a0', 2., 1.5), 3)] + [rohr([(math.sin(w) * .12, -.36, math.cos(w) * .12), (math.sin(w) * .4, -.12, math.cos(w) * .4), (math.sin(w) * .4, .12, math.cos(w) * .4), (math.sin(w) * .14, .34, math.cos(w) * .14)], .022, s, seg=8) for w in (.6, 1.65, 2.7, 3.7, 4.8, 5.8)], 0, -.24, .1, gr=1.1); schein(0, -.24, .4, '#ffe0a0', .6)
@u('das_tau_der_nenis', 'gewebe')
def _():
    def eine(l): 
        t = [lege([hand('schale', haut('#d8a888'))], 0, .02, 0, ry=180)]
        for i in range(14): q = i / 13; r = .25 + .04 * math.sin(q * 5) + .06 * max(0, .3 - q); t.append(lege(seil([(math.sin(w) * r, .03 * math.sin(w), math.cos(w) * r * .72) for w in (TAU * j / 20 for j in range(20))], .042, '#d8c49a' if i % 4 else '#7fe0c0', .05 if i % 4 else .5, 1), 0, -.6 + i * .072, 0, rz=5 * (-1) ** i))
        t += [lege(seil([(math.sin(w) * .068, 0, math.cos(w) * .068) for w in (TAU * j / 12 for j in range(12))], .03, '#d8c49a', .05, 1), x, .44 + h, 0) for x in (-.21, -.07, .07, .21) for h in (0, .055, .11)]; t += [lege(seil([(math.sin(w) * .075, 0, math.cos(w) * .075) for w in (TAU * j / 12 for j in range(12))], .03, '#d8c49a', .05, 1), .33 + k * .04, .1 + k * .06, .02, rz=-46) for k in range(3)]
        return leer(t + [seil([(-.2, -.5, .1), (-.3, -.75, .12), (-.12, -.92, .1)], .04, '#d8c49a', .05), lege(kugel(.045, S.tuch('#fff4dc'), 2), -.12, -.93, .1)])
    lege([eine(0)], .36, .0, .15, rz=-12); lege([lege([eine(1)], gr=(-1, 1, 1))], -.36, .12, -.15, rz=12)
@u('splitter_der_alten', 'eis')
def _():
    m = _perlmutt(); z_ = lambda q: .2 * (1 - q) ** .7 * (1 + .28 * abs(math.sin(q * 15))) ; t = [klinge(1.35, z_, .09, m, krumm=lambda q: .2 * q * q, n=46)] + [rohr([(.12, .15 + i * .22, 0), (.26 - i * .02, .24 + i * .22, 0)], [.05, .003], m, seg=8) for i in range(4)] + [rohr([(0, .05, 0), (0, -.5, 0)], .05, holz('#5a4030'), fein=3)] + [lege(seil([(math.sin(w) * .075, 0, math.cos(w) * .075) for w in (TAU * j / 12 for j in range(12))], .035, '#c8ac7a', 0., 1), 0, .08 - i * .062, 0, rz=6) for i in range(9)] + [seil([(.05, -.44, .05), (.2, -.55, .1), (.16, -.75, .05)], .032, '#c8ac7a', 0.)]; lege(t, -.4, -.5, 0, rz=-38, gr=1.04)
@u('mantel_der_ninquemaiwe', 'licht', pal=PAL['grau'])
def _():
    w = tuch('#f2ede0'); t = [mantel(w, S.leder('#b8a888')), lege(fluegel(.62, 8, tuch('#b8cbd8'), tuch('#dfe8ee'), 1, 95, 0), -.28, .34, .33, rz=-6, gr=.85), naht_([(-.33, .1, .33), (-.35, -.4, .34), (-.42, -.8, .4)], S.leder('#8a7450'), .012), naht_([(.3, .05, .33), (.33, -.4, .36), (.4, -.8, .42)], S.leder('#8a7450'), .012)]; lege(t, 0, .04, 0, ry=-14, gr=.95)
@u('planke_der_eaermire', 'eis')
def _():
    h = holz('#b8ae9c'); s = metall(SILBER, .18); t = []
    for d in (-1, 1):
        k = [lege([S.platte([(-.42 + .03 * i, -.1), (.42 - .05 * i, -.1), (.46 - .05 * i, .0), (.42 - .05 * i, .11), (-.42 + .03 * i, .11), (-.45 + .03 * i, 0)], .07, h, .02)] + [lege(kugel(.03, s, 2), x, 0, .08) for x in (-.34 + .03 * i, .32 - .05 * i)], 0, .2 - i * .2, .16 - .09 * i * i * .5, rx=-24 + 20 * i, rz=(-1) ** i * 2) for i in range(4)]; t.append(lege(k, .48 * d, .0, 0, ry=d * 26, rz=-d * 20))
    t += [rohr([(-.3, .12, .1), (0, .02, .16), (.3, .12, .1)], .045, leder('#5a4030'), flach=.4)]; lege(t, 0, .05, 0, gr=1.06)
@u('stiefel_ohne_rueckweg', 'eis')
def _(): lege([stiefel(leder('#7a8088'), leder('#2a2c32'), metall(SILBER), .95, extra=lambda: [loft([(-.6, .37, .2, .1), (-.7, .445, .212, .16)], S.tuch('#f0f4f4'), 7, .02, dick=.01)])], 0, 0, 0, gr=.9); band([(-.95, -.75, .5), (-.3, -.6, .7), (.3, -.85, .7), (.95, -.55, .5)], .36, S.schliere(farbfeuer('eis'), 4., 5, 2., rand='mitte')); funken(50, (0, -.6), .8, '#a8e4ff', gr=1.2); [lege(tropfen(.045, S.edelstein('#3a9ae8', '#ffffff', 1.)), zufall(-.7, .7), zufall(-.7, -.2), .6) for _ in range(8)]
@u('sornions_adlerfeder', 'sturm')
def _(): lege([rohr([(math.sin(w) * .7, 0, math.cos(w) * .55) for w in (TAU * i / 60 for i in range(60))], .07, leder('#6b4426'), roh=True, zu=True, flach=.4), naht_([(-.5, 0, .45), (0, 0, .62), (.5, 0, .45)], S.tuch('#e0c890'), .01, .05, .03)], 0, -.45, 0, rx=20); lege([feder(1.45, .17, tuch('#a8702c', glanz=.4), .1), lege(klinge(.42, blattbreite(.1, .4), .03, tuch('#5a3616'), n=12), .1, .98, .02, rz=-8)], .42, -.5, .45, rz=24); lege([kugel(.09, metall(SILBER), 3), lege(klinge(.26, blattbreite(.06), .04, metall(SILBER), n=10), 0, -.02, .05, rz=150)], .42, -.44, .55); funken(14, (.1, .3), .6, '#cfc2ff', .05)
@u('mantel_aus_reisserfell', 'erde')
def _():
    r = []; t = [mantel(tuch('#5a2c16'), leder('#3a2012'), wo=r)]; b = besatz(r, S.tuch('#a0522a'), fellvorlage(.24, .035), 19, 44, .04, 1., .02, .25, .4); ka = [lege(klinge(.17, lambda q: .035 * (1 - q), .035, S.stein('#efe2c0'), n=6), math.sin(w) * .27, .74 - .06 * math.cos(w), math.cos(w) * .27, rz=180 + math.degrees(w) * .5) for w in (-1.2, -.9, -.6, -.3, .3, .6, .9, 1.2)]
    s = [rohr([(-.12, y, .36), (.12, y - .12, .36)], .02, leder('#2a160c')) for y in (.45, .28, .11, -.06)] + [rohr([(.12, y, .37), (-.12, y - .12, .37)], .02, leder('#2a160c')) for y in (.45, .28, .11, -.06)]; lege(t + [b] + ka + s, 0, .04, 0, ry=-12, gr=.95)
@u('die_gesprungene_trommel', 'feuer')
def _():
    kettchen(leder('#5a3a24')); fell = S._bsdf_fell(); t = [lege(drehen([(.5, -.13), (.54, -.1), (.54, .1), (.5, .13), (.46, .1)], holz('#6b3a20'), 48), rx=90), lege(kugel(.49, fell, 4, form=lambda c: V((c.x, c.y, c.z * .08))), 0, 0, .1), rohr([(-.3, .36, .15), (-.17, .2, .17), (-.13, .06, .17), (.06, .02, .17), (.1, -.14, .17), (.32, -.3, .15)], [.004, .03, .05, .05, .035, .004], S._leucht_schwarz(), flach=.5), rohr([(-.17, .2, .19), (-.13, .06, .2), (.06, .02, .2), (.1, -.14, .19)], .008, S.glut('#c83010', 1.5), seg=6)]
    t += [lege(klinge(.13, blattbreite(.035), .012, S.tuch('#b83018'), n=8), math.cos(w) * .4, math.sin(w) * .4, .13, rz=math.degrees(w) - 90) for w in (TAU * i / 5 + k * .2 for i in range(5) for k in range(3))] + [lege(kugel(.025, metall(BRONZE), 2), math.cos(w) * .54, math.sin(w) * .54, .0) for w in (TAU * i / 14 for i in range(14))]; lege(t, 0, -.26, .1, ry=-20, rx=-8, gr=1.08)
@S.stoff
def _bsdf_fell(): n = rausch(3, 6); return S._bsdf(mix(n.glatt(.35, .7) * .6, '#d8bc8a', '#7a4a28'), 0, .6, .3, bump=n, bumpkraft=.2, kante=.1)
S._bsdf_fell = _bsdf_fell
@u('steinring_der_furt', 'eis')
def _(): m = S.stein('#7f868c'); m2 = _nass(); ec = []; lege([rohr([(math.sin(w) * .5 * (1 + .1 * math.sin(w * 2 + 1)), math.cos(w) * .48 * (1 + .08 * math.cos(w * 3)), .04 * math.sin(w * 2)) for w in (TAU * i / 60 for i in range(60))], lambda q: .2 + .05 * math.sin(q * TAU * 2 + 1), m2, roh=True, zu=True, seg=20)], 0, 0, 0, ry=30, rx=14, gr=1.12); [lege(tropfen(.04, S.edelstein('#8ad0ff', '#ffffff', .8)), *p) for p in ((.45, -.7, .3), (-.3, -.82, .3), (.1, -.62, .5))]
@S.stoff
def _nass(): n = rausch(3, 7, .4); return S._bsdf(mix(n.glatt(.3, .7), '#9aa2a6', '#4a5258'), 0, .18, .8, bump=n, bumpkraft=.15, kante=.15, lack=1.)
@u('gurt_des_faehrmanns', 'erde')
def _():
    b = metall(BRONZE, .28); boot = [rohr([(-.34, .1, .02), (-.22, -.08, .06), (0, -.14, .08), (.22, -.08, .06), (.34, .12, .02)], [.02, .055, .07, .055, .015], b), rohr([(0, -.12, .05), (0, .3, .05)], .018, b), lege(klinge(.34, blattbreite(.13, .3), .02, b, krumm=lambda q: .06 * math.sin(q * 3), n=12), .02, -.05, .06), reif(.3, .035, b, n=40)]
    lege([gurt(leder('#3a2416'), lege(boot, 0, .02, .68), .2, b), lege([kugel(.2, leder('#7a5230'), 4, form=lambda c: V((c.x * .9, c.y * .8 - .1, c.z * .5))), drehen([(.07, .02), (.05, .1), (.1, .2)], leder('#7a5230')), lege(reif(.06, .018, S.tuch('#d8c49a'), n=20), 0, .09, 0, rx=90)], .55, -.32, .62)], 0, .06, 0, gr=.98)
@u('reihermantel', 'eis')
def _():
    r = []; t = [umhang(tuch('#3a4c5e'), None, 5, .05, 30, wo=r)]; t.append(besatz(r, S.tuch('#7f9cb4', glanz=.4), [feder(.36, .05, STOFFLOS(), 0.).children[0] for _ in range(3)], 9, 28, .12, .97, .03, .05, .12)); t.append(besatz(r, S.tuch('#f4f4f0', glanz=.3), [feder(.24, .05, STOFFLOS(), 0.).children[0] for _ in range(3)], 3, 24, .0, .1, .05, .06, .35)); lege(t, 0, .08, 0, ry=-10, gr=.98)
@u('tinwens_bresche', 'licht')
def _():
    m = metall('#eceff4', .2); l = 1.45; bruch = lambda q: .17 * (1 if q < .8 else max(0, 1 - ((q - .8) / .2) ** 1.5)); o = klinge(l, bruch, .045, m, hohl=.2)
    for v in o.data.vertices:
        q = v.co.y / l
        if v.co.x > .02 and .42 < q < .64: v.co.x *= max(.12, abs(q - .53) / .11) ** 1.2 * (.85 + .25 * abs(math.sin(q * 70)))
    t = [o, rohr([(.17, .60, 0), (.06, .69, 0), (.02, .77, 0), (.08, .86, 0), (.17, .94, 0)], .022, S.glut('#fff2c8', 8), seg=6), schwert(.1, .05, m, zier=metall(GOLD, .22))]; lege(t, -.44, -.5, 0, rz=-40, gr=1.02); schein(.12, .0, .22, '#fff0c0', 1.2, kreuz=.7); funken(20, (.15, 0), .5, '#fff0c0', .04)
@u('glied_der_trollkette', 'erde')
def _(): m = _rost(); lege([rohr([(math.sin(w) * .5, math.cos(w) * .6, .1 * math.sin(w * .5)) for w in (.35 + (TAU - .62) * i / 40 for i in range(41))], .145, m, roh=True, seg=12, glatt=True), rohr([(.42, -.38, .12), (.5, -.3, .13), (.52, -.18, .12), (.6, -.1, .08)], [.004, .02, .018, .004], S.glut('#ff8a30', 2.5), seg=6)], 0, 0, 0, ry=28, rx=12, gr=1.1)
@u('neunfarbiger_mantel', 'feuer', pal=PAL['grau'])
def _():
    f = ['#a83224', '#3a5a9c', '#d8a030', '#3f7a3c', '#6a3a8c', '#d8d0bc', '#2a7a80', '#b86a28', '#4a3a34']; r = []; t = [mantel(tuch('#6a5a48'), leder('#3a2416'), wo=r)]; o = t[0].children[0]; o.data.materials.clear(); [o.data.materials.append(tuch(c)) for c in f]; n = 96; m = len(r) - 1
    for p in o.data.polygons: i, k = divmod(p.index, n); p.material_index = (k * 9 // n + (i * 3 // m) * 4) % 9
    hol = [rohr([V(r[i][k]) * 1.008 for i in range(0, m + 1)], .012, S.tuch('#e8d8b0'), roh=True, seg=5) for k in range(0, n, 11)]
    zeichen = [lege([rohr([(math.cos(a) * r, math.sin(a) * r, 0) for a in (TAU * i / k for i in range(k))], .014, S.tuch('#f4e8c8'), roh=True, zu=True, seg=5, glatt=False), lege(kugel(.025, S.tuch('#f4e8c8'), 2))], x, y, zz) for x, y, zz, k, r in ((-.2, .3, .34, 4, .09), (.2, .28, .34, 20, .08), (.27, -.4, .4, 6, .09), (-.27, -.45, .4, 4, .1))]; lege(t + hol + zeichen, 0, .04, 0, ry=-10, gr=.95)
@u('schurz_der_vierzehn_schmiede', 'feuer')
def _():
    l = leder('#4a2a18'); e = metall('#6a6e78', .36); ri = lambda: [rohr([(-.15, -.05 - i * .075, .31 + .012 * i), (.0, -.05 - i * .075, .325 + .012 * i), (.15 - .04 * (i % 3), -.05 - i * .075, .31 + .012 * i)], .008, S.glut('#ff8a30', 2.), seg=5) for i in range(7)] + [lege(schale([(x, y) for x, y in ((-.2, .03), (.2, .03), (.27, -.6), (-.27, -.6))], lambda r: .02, e, 3), 0, .0, .275, rx=-7)]
    panzerhand(l, e, leder('#5a3420'), ri, y=-.3, finger=0); funken(20, (0, -.3), .7, '#ff9a40', richtung=90, zug=.02)
@u('angeln_des_flusstors', 'erde')
def _():
    m = metall('#2c2c34', .4); t = []
    for d in (-1, 1): t.append(lege([rohr([(0, .28, 0), (0, -.28, 0)], .1, m), lege(kugel(.11, m, 3), 0, .3), lege(kugel(.11, m, 3), 0, -.3), rohr([(.05, 0, .04), (.3, .05, .16), (.55, -.08, .12), (.72, -.34, .0)], [.1, .095, .075, .03], m, flach=.45), rohr([(.3, .05, .14), (.45, .26, .12), (.62, .3, .06), (.6, .18, .06)], [.06, .05, .035, .005], m), rohr([(.3, .02, .14), (.36, -.22, .14), (.52, -.36, .08), (.42, -.42, .06)], [.06, .05, .035, .005], m)] + [lege(klinge(.42, blattbreite(.12, .45), .04, m, n=12), .56, -.1, .13, rz=-130), lege(klinge(.3, blattbreite(.09, .45), .04, m, n=12), .3, .1, .2, rz=-20)] + [lege(kugel(.03, metall('#9a9080', .3), 2), x, y, .24) for x, y in ((.14, .02), (.3, .03), (.44, -.02))], 0, 0, 0, rz=0))
    lege([t[0]], .16, .1, .1, rz=-12, ry=12, gr=1.02); lege([lege([t[1]], gr=(-1, 1, 1))], -.16, .16, -.05, rz=20, ry=-12, gr=1.02)
@u('sohlen_der_mauerlaeuferin', 'feuer')
def _(): lege([stiefel(leder('#a8784a'), S.stein('#5a2a18', '#ff6a10', 8.), metall(SILBER), .5, ranken=0, extra=lambda: [rohr([(-.26 + i * .05, .08 + .02 * (i % 2), .175), (-.25 + i * .05, .3, .195)], .01, leder('#2a160c'), seg=5) for i in range(6)] + [rohr([(-.28, .1, .18), (.0, .28, .2)], .01, leder('#2a160c'), seg=5)])], 0, .06, 0, gr=1.0); schein(.1, -.78, .3, '#ff7a20', .5); funken(22, (0, -.75), .7, '#ff9a40', zug=.03)
@u('lampe_aus_dem_lornoron', 'feuer')
def _():
    g = metall('#8a5c28', .4); d = metall('#3a2a1e', .5); kettchen(metall('#6a5236', .4)); lege([drehen([(0, -.42), (.3, -.4), (.34, -.3), (.32, .0), (.22, .1), (.12, .13), (0, .14)], g, 32), lege(drehen([(.17, -.05), (.24, .06), (.25, .12), (.16, .14), (.14, .02)], d, 32), 0, -.12, .3, rx=90), lege(kugel(.17, S.glut('#ff8a20', 5), 3), 0, -.12, .32), rohr([(-.32, -.1, 0), (-.4, .3, 0), (0, .62, 0), (.4, .3, 0), (.32, -.1, 0)], .035, g), drehen([(0, .12), (.07, .13), (.06, .24), (.1, .3), (0, .31)], d)] + [lege(rohr([(-.05, 0, 0), (.05, 0, 0)], .012, d, seg=5, fein=2), math.cos(w) * .4, .22 + math.sin(w) * .38, .03, rz=math.degrees(w)) for w in (.35 + 2.45 * i / 18 for i in range(19))], 0, -.26, .1, ry=-16, gr=1.12); schein(0, -.38, .3, '#ff8a30', .8); funken(14, (0, -.3), .6, '#ff9a40')
@u('schuppe_des_hueters', 'erde')
def _(): w = [(0, .72), (.36, .6), (.56, .2), (.5, -.25), (.26, -.62), (0, -.86)]; r = weich(w, 9); o = [(p.x, p.y) for p in r]; o += [(-x, y) for x, y in o[1:-1][::-1]]; m = _schuppenhaut(); t = [schale(o, lambda q: .36 * (1 - q ** 1.8) + .035 * math.sin(q * 26) * (1 - q), m, 40, .08), rohr([(*p, 0) for p in o], .045, m, roh=True, zu=True)] + [rohr([(.42 * s, .5, .05), (.62 * s, .74, -.1), (.5 * s, .95, -.35)], .06, leder('#4a2c1a'), flach=.4) for s in (-1, 1)] + [rohr([(.52 * s, -.15, .02), (.76 * s, -.2, -.15), (.8 * s, -.2, -.4)], .055, leder('#4a2c1a'), flach=.4) for s in (-1, 1)] + [lege(kugel(.05, metall(GOLD), 2), .44 * s, .5, .1) for s in (-1, 1)]; lege(t, 0, .04, 0, ry=-20, rx=4, gr=1.05); schein(0, 0, .5, '#ffa040', .2)
@u('erste_muenze_des_horts', 'licht')
def _(): g = metall('#f0b030', .22); lege([ringband(.56, .07, metall('#a88a58', .3)), lege([kugel(.42, S._rohgold(), 4, form=lambda c: V((c.x * (1 + .03 * math.sin(math.atan2(c.y, c.x) * 3 + 1)), c.y * (1 + .02 * math.cos(math.atan2(c.y, c.x) * 5)), max(-.05, min(.05, c.z * .25)))))], 0, .56, .1, rx=-12)], 0, -.26, 0, ry=26, rx=10, rz=-8, gr=1.1); schein(.12, .5, .1, '#ffe8a0', 1.1, kreuz=1.)
@S.stoff
def _rohgold(): n = rausch(4, 5, .6); return S._bsdf(mix(n.glatt(.3, .7) * .5, '#ffc040', '#9a5a10'), 1., .26, bump=n, bumpkraft=.35, kante=.4)
S._rohgold = _rohgold
@u('hacke_des_zwanzigsten', 'erde')
def _(): e = metall('#7a7e88', .38); b = metall('#f0f2f6', .12); t = [rohr([(-.78, -.22, 0), (-.45, .06, 0), (0, .16, 0), (.4, .08, 0), (.72, -.16, 0)], [.03, .075, .1, .08, .06], e, seg=8, glatt=False), rohr([(-.95, -.42, 0), (-.86, -.3, 0), (-.76, -.2, 0)], [.002, .02, .036], b, seg=8, glatt=False), lege(platte([(-.1, -.16), (.1, -.16), (.12, .16), (-.12, .16)], .24, e, .03), 0, .12, -.12), rohr([(0, .3, 0), (.02, -.6, 0), (0, -1.4, 0)], [.055, .045, .055], holz('#7a5636'))] + [lege(reif(.062, .024, S.tuch('#b8a080' if i % 3 else '#8a3a2c'), n=18, seg=6), 0, -.95 - i * .042, 0, rx=90 + 12 * (-1) ** i) for i in range(10)]; lege(t, .28, .42, 0, rz=-34, gr=.95); schein(-.36, .54, .08, '#ffffff', .8, kreuz=.6)
@u('decke_aus_stollen_neun', 'grau')
def _():
    r = []; t = [umhang(tuch('#7a7a7c'), None, 7, .08, 32, wo=r)]; n = metall('#5a5048', .4); t += [lege([platte([(-.13, -.12), (.14, -.13), (.12, .13), (-.12, .11)], .02, leder('#6a4428'), 0), naht_([(-.13, -.12, .02), (.14, -.13, .02), (.12, .13, .02), (-.12, .11, .02), (-.13, -.12, .02)], S.tuch('#d8c8a0'), .01, .035, .03)] + [lege(klinge(.09, lambda q: .012 * (1 - q), .012, S.tuch('#9a6a40'), n=3), zufall(-.1, .1), zufall(-.04, .1), .03, rz=180 + zufall(-20, 20)) for _ in range(26)], x, y, zz, rz=w, ry=a, gr=1.15) for x, y, zz, w, a in ((-.47, -.2, .28, 10, -40), (.5, -.55, .3, -12, 38), (.36, .2, .27, 24, 36))]
    t += [lege([rohr([(-.2, .03, 0), (.2, -.03, 0)], [.018, .004], n, fein=2), lege(kugel(.045, n, 2, form=lambda c: V((c.x * .4, c.y, c.z))), -.2, .03)], 0, .58, .3), rohr(r[-1][::2], .02, S.tuch('#9a9a98'), roh=True, seg=5)]; lege(t, 0, .1, 0, ry=-10)
@u('erzgurt_der_verschuetteten', 'erde')
def _():
    e = metall('#4a4c56', .42); t = [loft([(.15, .84, .6), (-.15, .84, .6)], leder('#2a1c14'), dick=.05)]
    for i in range(16): w = TAU * i / 16; t.append(lege([fels(.19, S.stein('#6a5e58', '#ffb820' if i % 2 == 0 else None, 6.), i + 3, 16, (1, 1, .6)), reif(.19, .03, e, n=24, seg=8)], math.sin(w) * .86, 0, math.cos(w) * .62, ry=math.degrees(w)))
    t.append(rohr([(math.sin(w) * .97, .035 * math.sin(w * 9), math.cos(w) * .74) for w in (-1.5 + 3 * i / 50 for i in range(51))], .018, S.glut('#ffb820', 2.6), roh=True, seg=6)); lege(t, 0, 0, 0, rx=24, gr=.92)
@u('tinwen_glied', 'sturm')
def _():
    b = metall('#7f94b8', .22); panzerhand(b, metall(SILBER, .2), None, lambda: [lege(kette([(-.42, 0, 0), (.42, 0, 0)], metall('#4a5264', .3), .15, .045), 0, .46, .2), blitz((-.25, .5, .3), (.25, .42, .3), .012, '#cfc2ff', 6, 2)]); funken(26, (0, .1), .7, '#cfc2ff', .05)
@u('faden_vom_blutbanner', 'feuer')
def _():
    r = _blutstoff(); t = [lege([stirnreif(metall(SILBER, .16), None, 0, .03)])]; q = [(math.sin(w) * .72 + math.sin(w) * .05 * math.cos(w * 9), .055 * math.sin(w * 9), math.cos(w) * (.6 + .05 * math.cos(w * 9))) for w in (TAU * i / 200 for i in range(200))]; t.append(lege([rohr(q, .055, r, roh=True, zu=True, flach=.4, seg=10)], rx=20)); t.append(lege([tuchbahn(.16, .85, r, 1.4, .05, .4, .18)], .36, -.2, .55, rz=6)); t.append(lege([tuchbahn(.14, .6, r, 1.2, .05, .4, -.12)], .3, -.2, .6, rz=-10)); lege(t, 0, .2, 0, gr=1.12); [lege(tropfen(.045, FEST['blut']()), x, y, .6) for x, y in ((.2, -.62), (.45, -.85), (.02, -.4))]
@S.stoff
def _blutstoff(): n = rausch(5, 5); return S._bsdf(mix(n.glatt(.3, .7), '#a00c14', '#2a0206'), 0, .22, .7, bump=n, bumpkraft=.25, kante=.1, lack=.8, leucht='#a00810', leuchtkraft=.25)
@u('dorn_von_taurosto', 'dunkel')
def _(): m = holz('#1c1418'); t = [rohr([(0, 0, 0), (.02, .5, 0), (-.03, 1., 0), (.05, 1.5, 0)], [.11, .1, .065, .002], m, seg=9), rohr([(.045, 1.42, 0), (.02, 1.2, 0), (-.03, 1.0, 0)], [.012, .046, .068], S.stein('#0a0606', '#ff5a10', 6.), seg=9)] + [rohr([(0, y, 0), (.12 * s, y + .1, .02), (.2 * s, y + .24, 0)], [.05, .03, .002], m, seg=8) for y, s in ((.2, 1), (.42, -1), (.68, 1), (.9, -1))] + [rohr([(0, .02, 0), (0, -.5, 0)], [.085, .07], S.stein('#5a3c26'), seg=9, glatt=False)] + [lege(reif(.09, .02, leder('#7a2a24'), n=18, seg=6), 0, -.08 - i * .1, 0, rx=80) for i in range(4)]; lege(t, -.42, -.5, 0, rz=-38, gr=1.06); schein(.5, .62, .14, '#ff6a20', .5); funken(14, (.5, .6), .4, '#ff8a30')
@u('milchzahn', 'licht', pal=PAL['grau'])
def _(): lege([rohr([(-.7, 1.2, -.3), (-.4, .75, 0), (-.05, .5, .05), (.3, .75, 0), (.6, 1.2, -.3)], .03, leder('#5a3a24'))]); s = metall(SILBER, .18); lege([rohr([(0, .4, 0), (.02, .1, 0), (-.02, -.3, 0), (-.22, -.82, 0)], [.18, .2, .13, .003], S._elfenbein(), seg=26, fein=14), drehen([(0, .5), (.12, .48), (.2, .4), (.22, .24), (.19, .2)], s, 32), lege(reif(.07, .022, s, n=24), 0, .55, 0, ry=60)] + [rohr([(math.sin(w) * .2, .24, math.cos(w) * .2), (math.sin(w + .3) * .22, .08, math.cos(w + .3) * .22), (math.sin(w) * .19, -.06, math.cos(w) * .19)], [.024, .018, .003], s, seg=7) for w in (-1.2, -.4, .4, 1.2)], .04, -.08, .1, rz=-8, gr=1.08)
@S.stoff
def _elfenbein(): n = rausch(3, 5, .4); return S._bsdf(mix(n.glatt(.4, .8) * .6, '#f4ead0', '#a88850'), 0, .25, .6, kante=.1, lack=.6)
S._elfenbein = _elfenbein
@u('schuhe_der_gesandten', 'licht', pal=PAL['grau'])
def _(): lege([stiefel(leder('#d8c4a0'), leder('#6b4a30'), metall(SILBER, .16), .3, ranken=0, extra=lambda: [loft([(-.62, .39, .2, .12), (-.69, .44, .212, .16), (-.76, .465, .216, .17)], S.stein('#4a3826'), 6, .03, dick=.01)] + [lege(kugel(zufall(.012, .035), S.stein('#4a3826'), 1), zufall(-.2, .5), zufall(-.66, -.3) , .2) for _ in range(16)])], 0, .2, 0, gr=1.08)
@u('schultern_der_drei_schatten', 'dunkel')
def _():
    l = leder('#1e1a26'); s = metall('#8a84a0', .24); mo = S.glut('#cfd4ff', 1.1, '#ffffff'); t = [schultern(l, s, 4)]
    lege([mond(.5)], 0, .3, -.6)
    for d in (-1, 1): t.append(lege([lege([rohr([(0, 0, 0), (.12, .3, 0), (.42, .42, 0)], [.03, .024, .003], s, seg=7), platte([(0, 0), (.12, .29), (.42, .42), (.33, .26), (.36, .12), (.24, .1), (.22, -.03), (.12, .0)], .02, S.leder('#4a3070'), 0)], .1 * i, .1 - .15 * i, .1 - .08 * i, rz=14 - 22 * i, gr=1 - .1 * i) for i in range(3)], .5 * d, .2, .1, gr=(d, 1, 1)))
    lege(t, 0, -.08, 0, gr=.92)
@u('die_dritte_kette', 'eis', pal=PAL['grau'])
def _():
    m = metall('#4a4e5a', .32); t = [brustharnisch(metall('#33353e', .42), metall('#6a6e7a', .3), None, 0)]
    for a, b, zz in (((-.5, .5), (.42, -.4), .36), ((.5, .5), (-.42, -.4), .4), ((-.46, .1), (.46, .1), .42)): t.append(kette([(a[0], a[1], .16), ((a[0] + b[0]) / 2 - .02, (a[1] + b[1]) / 2, zz), (b[0], b[1], .2)], m, .115, .034))
    t += [kette([(.42, -.4, .22), (.5, -.65, .3), (.46, -.9, .3)], m, .1, .03), rohr([(.46, -.86, .3), (.5, -1.0, .3), (.38, -1.06, .3), (.32, -.94, .3)], [.035, .035, .028, .003], m)]; lege(t, 0, .12, 0, ry=-12, gr=1.0)
@u('reif_der_tinweril', 'licht', pal=('#0a1020', '#5a78b0', '#f4f8ff', '#ffd98a'))
def _(): s = metall('#e4e8f0', .13); lege([stirnreif(s, None, 1, .032), lege([lege([stern(.24, S.glut('#eaf4ff', 3.), 8, .34, .1)], 0, .2, .72)], rx=20)], 0, -.05, 0, gr=1.18); schein(0, .24, .22, '#eaf4ff', 1., kreuz=1.2); band([(-.85, -.1, -.3), (-.4, .6, -.4), (.4, .6, -.4), (.85, -.1, -.3)], .3, S.schliere(farbfeuer('eis'), 1.2, 5, 3., rand='mitte')); funken(16, (0, .2), .8, '#eaf4ff')
@u('faeuste_der_ondotarna', 'erde')
def _(): m = S.stein('#5c6068', '#ff7a18', 7.); panzerhand(m, metall(SILBER, .2), S.stein('#50545c'), lambda: [lege(fels(.15, S.stein('#94949a'), 4 + i, 14, (1, .9, .8)), (i - 1.5) * .15, .5, .14) for i in range(4)] + [lege(fels(.26, S.stein('#8a8a8c', '#ff7a18', 5.), 11, 20, (1.1, 1, .6)), 0, .22, .14)]); schein(0, 0, .6, '#ff8a30', .14)
@u('ambarwens_phiole', 'dunkel')
def _(): kettchen(unten=.42); lege([MOTIVE['phiole']('#6a28b0')], 0, -.24, .1, gr=.98, rz=6); lege([kugel(.13, S._leucht_schwarz(), 3, form=lambda c: V((c.x * (1 + .2 * math.sin(math.atan2(c.y, c.x) * 5)), c.y * 1.2, c.z * .3))), rohr([(math.cos(w) * .14 * (1 + .2 * math.sin(w * 5)), math.sin(w) * .165, .01) for w in (TAU * i / 40 for i in range(40))], .022, S.glut('#c880ff', 2.), roh=True, zu=True, seg=7), rohr([(.0, -.15, .02), (.02, -.3, .0), (.0, -.4, -.04)], [.035, .025, .03], S.eis('#5a1a9a', '#d8a0ff', .7))], .13, -.36, .56); band([(.12, -.3, .7), (.3, .05, .7), (.18, .4, .6), (.42, .75, .5)], [.12, .3, .42, .5], S.flammen(('#0a0414', '#2a1248', '#5a2a90', '#9a5ad8'), 1.6, 1., 4., .8), fein=14)
@u('ring_der_waage', 'licht', pal=PAL['grau'])
def _():
    g, s = metall('#ffc850', .16), metall('#2c2a36', .16); h = lambda m, a, r, z_: rohr([(math.sin(w) * r, math.cos(w) * r, z_) for w in (a + math.pi * i / 40 for i in range(41))], .075, m, roh=True, seg=14); t = [h(g, 0, .6, .1), h(s, math.pi, .6, .1), h(s, 0, .6, -.1), h(g, math.pi, .6, -.1)] + [lege(kugel(.1, metall(SILBER), 3), 0, .6), lege(kugel(.085, metall(SILBER), 3), 0, -.6), lege(klinge(.62, blattbreite(.075, .4), .04, S.glut('#fff0c0', 1.6), n=16), 0, .55, .06, rz=168), lege(klinge(.3, blattbreite(.09, .4), .05, metall(GOLD), n=12), 0, .6, .05)]; lege(t, 0, -.06, 0, ry=30, rx=12, gr=1.1); schein(.05, .1, .1, '#fff0c0', .6)
@u('nachtgewebe', 'dunkel')
def _():
    r = []; t = [umhang(_seide(), S.glut('#8a70d8', .8), 7, .08, 34, wo=r)]; m = len(r) - 1; q = random.Random(4); w = S.edelstein('#c8d8ff', '#ffffff', 1.2)
    for _ in range(46): i, k = q.randrange(3, m), q.randrange(0, 96); p = V(r[i][k]); t.append(lege(kugel(q.uniform(.014, .03), w, 2), p.x * 1.02, p.y, p.z * 1.02 + (.02 if p.z > 0 else -.02)))
    for i in (m - 3, m - 1): t.append(rohr([V(p) * 1.01 for p in r[i][::2]], .014, S.glut('#d8f0ff', 2.4), roh=True, seg=5))
    t += [rohr([V(r[m - 3][k]) * 1.01, V(r[m - 1][k + 2]) * 1.01], .009, S.glut('#d8f0ff', 2.), seg=5, fein=2) for k in range(0, 94, 4)]; t.append(lege([spinne(.2, zeichen=S.glut('#dba6ff', 4))], 0, .6, .3)); lege(t, 0, .1, 0, ry=-10)
@u('achtfacher_knoten', 'gewebe')
def _():
    c = '#7fe0c0'; g = garn(c, .2); t = [lege([loft([(.17, .84, .58), (.09, .87, .61), (0, .85, .6), (-.09, .87, .61), (-.17, .84, .58)], g, dick=.05)] , rx=20), lege([knoten(.42, .062, '#a8f4dc', .45, 3, 8)], 0, -.17, .72, gr=1.0), lege([tuchbahn(.2, .75, g, 1.2, .05, .3, .12)], .1, -.4, .62, rz=8), lege([tuchbahn(.18, .62, g, 1.2, .05, .3, -.1)], -.12, -.4, .64, rz=-10)]; lege(t, 0, .22, 0, gr=.98); schein(0, .05, .3, '#a8ffe4', .3)
@u('sohlen_des_fackellaeufers', 'feuer')
def _(): lege([stiefel(S.stein('#2c2220', '#ff5a10', 3.), S.stein('#2a1008', '#ff7a10', 10.), metall('#5a4a40', .4), .7)], 0, .14, 0, gr=.92); [lege(feuer(zufall(.3, .5), .12, 3), -.62 + i * .19, -.72 + (.1 if i < 2 else 0), .45 - .1 * (i % 2)) for i in range(8)]; schein(0, -.65, .4, '#ff7a20', .3); funken(30, (0, -.4), .8, '#ffa040', richtung=90, zug=.03)
@u('reif_der_leeren_hand', 'dunkel')
def _(): lege([ringband(.66, .055, S._mattschwarz(), .7)], 0, 0, 0, ry=28, rx=12, gr=1.12); schein(0, 0, .42, '#9a50f0', .45); funken(14, (0, 0), .4, '#c890ff', gr=.8)
@S.stoff
def _mattschwarz(): f = rand_(.4); return S._bsdf('#0c0a10', .4, .5, .5, kante=.3, kantfarbe='#8a7aa8', leucht='#6a30b0', leuchtkraft=(f ** 3.) * .8)
S._mattschwarz = _mattschwarz
@u('der_letzte_name', 'dunkel', pal=PAL['grau'])
def _():
    l = 1.5; b = lambda q: .105 * (1 if q < .78 else max(0, 1 - ((q - .78) / .22) ** 1.6)); s = S.glut('#c8d4ec', 1.3); t = [klinge(l, b, .03, metall('#23222c', .26), hohl=.0)]; q = random.Random(9)
    for i in range(44):
        y = .06 + i * .031; w = b(y / l) * .8; x = -w
        while x < w - .01: d = q.uniform(.012, .045); t.append(rohr([(x, y + q.uniform(-.006, .006), .031), (min(x + d, w), y + q.uniform(-.008, .008), .031)], .0038, s, seg=4, fein=1)); x += d + q.uniform(.008, .02)
    t.append(schwert(.05, .04, metall('#23222c', .26), leder('#1a1418'), zier=metall('#9aa0b0', .22))); lege(t, -.42, -.52, 0, rz=-40, gr=1.04, ry=8)
# ------------------------------------------------------------------ Reiter „Weg“ und die Arbeiten der Schmiede
@z('weg', 'licht')
def _():
    band([(-.45, -.9, .3), (.35, -.62, .2), (.3, -.3, .1), (-.3, -.12, 0), (-.25, .1, -.1), (.12, .2, -.2)], [.44, .36, .28, .2, .14, .08], S.stein('#c8a878')); lege([MOTIVE['banner']()], .2, .2, 0, gr=.62); schein(.2, .5, .3, '#ffd890', .25); funken(14, (0, .1), .7, '#ffd890')
@z('haerten', 'feuer')
def _(): lege([klinge(1.5, blattbreite(.2, .35), .07, metall('#c8ccd8', .24), hohl=.2), rohr([(0, .1, .05), (0, 1.25, .04)], .022, S.glut('#ff7a20', 5))], -.5, -.62, 0, rz=-40); lege([hammer(1.2, metall('#a8acb8', .3))], .5, -.62, .3, rz=38, gr=.85); schein(-.05, .0, .12, '#ffb050', 1.2, kreuz=.7); funken(26, (0, 0), .6, '#ffb050', .05)
@z('zusaetze', 'gewebe')
def _():
    g = metall(GOLD, .22)
    for s, c in ((1, '#7fe0c0'), (-1, '#ffb050')): lege([rohr([(math.cos(w) * .66, math.sin(w) * .66, .1 * math.sin(w)) for w in (.25 + 2.35 * i / 24 for i in range(25))], lambda q: .03 + .05 * math.sin(min(1, q * 1.05) * math.pi), S.glut(c, 1.8), roh=True, seg=10), lege(klinge(.4, blattbreite(.17, .35), .06, g, n=14), math.cos(2.6) * .66, math.sin(2.6) * .66, .05, rz=168)], rz=0 if s > 0 else 180)
    lege([geschliffen('raute', .26, steinstoff('gewebe', .9)), krappen('raute', .26, g, 4, .025)]); schein(0, 0, .1, '#c8ffe8', .8, kreuz=.8)
@z('fassungen', 'eis')
def _(): g = metall(GOLD, .2); lege([reif(.62, .08, g), reif(.44, .045, metall(SILBER, .2)), krappen('rund', .5, g, 6, .06), geschliffen('rund', .36, steinstoff('eis', .7))] + [lege([lege(klinge(.3, blattbreite(.1, .4), .06, g, n=12), 0, .64)], rz=60 * i) for i in range(6)], rx=-14, ry=16); schein(-.08, .12, .08, '#ffffff', .8, kreuz=.7)
@z('maechte', 'dunkel')
def _(): lege([stern(.62, S.glut('#c89aff', 2.4), 8, .3, .14, .6)], z=.1); reif(.74, .035, metall(GOLD, .2)); lege(strudel(.8, 4, .5, .2, 'dunkel', 1.8), z=-.3); [lege([geschliffen('blatt', .1, steinstoff('dunkel', 1.))], math.cos(w) * .74, math.sin(w) * .74, .05, rz=math.degrees(w) - 90) for w in (TAU * i / 4 + TAU / 8 for i in range(4))]; schein(0, 0, .2, '#e0c8ff', .9, kreuz=1.)
# ------------------------------------------------------------------ Überliefertes aus Akt V
@u('scherbe_der_letzten_laterne', 'eis')
def _(): kettchen(unten=.42); g = metall(SILBER, .2); lege([platte([(-.12, .5), (.16, .46), (.3, .12), (.2, -.1), (.32, -.34), (.02, -.72), (-.12, -.4), (-.3, -.24), (-.2, .1)], .12, S.edelstein('#0a48c0', '#7ac8ff', .45), .05), lege(kugel(.13, S.glut('#ffb040', 2.5), 3, form=lambda c: V((c.x * .7, c.y * 1.3, c.z * .3))), .02, -.05, .0), rohr([(-.14, .44, .08), (.0, .56, .1), (.18, .42, .08)], .05, g), lege(reif(.07, .02, g, n=24), .02, .62, .06, ry=50)], 0, -.26, .1, ry=-14, gr=1.08); schein(.02, -.32, .14, '#ffc060', .6); funken(12, (0, -.3), .5, '#a8d8ff')
@u('traufengriff', 'dunkel', pal=PAL['grau'])
def _(): l = leder('#1c1a20'); s = metall('#b8bcc8', .22); panzerhand(l, leder('#3a3038'), l, lambda: [lege([rohr([(0, 0, 0), (0, .07, .03), (0, .1, .1), (0, .05, .14)], [.018, .016, .011, .002], s, seg=7)], x, y, .04) for x, y in ((-.22, .7), (-.08, .78), (.07, .78), (.21, .68))] + [lege(fels(.06, S.stein('#4a4650'), i, 8, (1.2, .8, .3)), -.15 + .1 * (i % 4), .28 + .1 * (i // 4), .13) for i in range(8)])
@u('zweites_messer', 'dunkel', pal=PAL['grau'])
def _(): m = metall('#26242c', .38); k = lambda q: .38 * q * q; lege([klinge(1.15, lambda q: .11 * (1 - q ** 2.2) + .004, .035, m, krumm=k, n=40), rohr([(-.09, .02, .02), (-.05, .5, .02), (.12, .85, .02), (.36, 1.13, 0)], .012, metall('#e8ecf4', .12), seg=6), lege(platte([(-.16, -.03), (.16, -.03), (.13, .04), (-.13, .04)], .1, metall('#8a8c98', .25), .02), 0, -.02, -.05), rohr([(0, -.02, 0), (.02, -.25, 0), (-.03, -.52, 0)], [.05, .055, .06], leder('#1a1216'))] + [lege(reif(.062, .017, S.tuch('#a01824'), n=18, seg=6), .015 - .002 * i, -.08 - i * .038, 0, rx=84, ry=8 * (-1) ** i) for i in range(11)] + [lege(kugel(.075, metall('#8a8c98', .25), 3), -.03, -.56), rohr([(.03, -.46, .05), (.16, -.6, .06), (.12, -.78, .04)], .014, S.tuch('#a01824'))], -.36, -.3, 0, rz=-30, gr=1.12)
@u('mantel_der_seetorwache', 'eis', pal=PAL['grau'])
def _():
    m = metall('#d4dae4', .24); b = tuch('#2a5a9c'); k = _schnitt(); t = [lege([mantel(b, metall(SILBER, .2))], gr=1.), lege([brustharnisch(m, metall(SILBER, .2), None, 0)], 0, .06, .05, gr=1.02)]
    t += [rohr([(math.sin(w) * .27, .75 + .03 * math.sin(w * 7), math.cos(w) * .24 + .06) for w in (-1.4 + 2.8 * i / 50 for i in range(51))], .024, S.glut('#5aa8ff', 1.2), roh=True, seg=7)]
    q = random.Random(3)
    for i in range(11): x = -.27 + .18 * (i % 4) + q.uniform(-.03, .03); y = .4 - .25 * (i // 4) + q.uniform(-.04, .04); d = q.uniform(.06, .1); a = q.uniform(-.5, .9); t.append(rohr([(x - d, y - d * a, .39 - abs(x) * .22), (x, y, .43 - abs(x) * .22), (x + d, y + d * a, .39 - abs(x) * .22)], [.003, .02, .003], k, seg=6))
    lege(t, 0, .0, 0, ry=-8, gr=.93)
@S.stoff
def _schnitt(): return S._leucht((.05, .004, .006), 1.)
@u('lissewens_splitter', 'licht', pal=PAL['grau'])
def _():
    m = metall(SILBER, .16); e = S.edelstein('#6ac8f0', '#ffffff', .6); q = [lege(klinge(.62, lambda q: .13 * (1 - .75 * q) * (1 + .25 * math.sin(q * 19)), .05, e, krumm=lambda q: .28 * q * q, n=18), -.2, .02, 0, rz=-52)]
    lege([ringband(.56, .05, m), lege(q + [krappen('rund', .13, m, 4, .022), reif(.15, .025, m)], 0, .64, .08)], 0, -.2, 0, ry=26, rx=14, rz=-8, gr=1.14); schein(.12, .72, .08, '#d8f4ff', .9, kreuz=.8)
@u('stimme_des_vierzehnten_hauses', 'licht', pal=PAL['grau'])
def _(): lege([stirnreif(metall('#e0e4ec', .15), None, 1, .032), lege([lege(kugel(.17, _halbstein(), 4, form=lambda c: V((c.x, c.y * 1.15, c.z * .55))), 0, .16, .72), lege([reif(.18, .022, metall(GOLD, .2))], 0, .16, .7, gr=(1, 1.15, 1))], rx=20)], 0, -.05, 0, gr=1.18); funken(12, (0, .2), .7, '#eaf4ff')
@S.stoff
def _halbstein(): return S._bsdf(_seite(), 0, .08, .9, kante=.1, lack=1.)
def _seite():
    n = K.n('ShaderNodeSeparateXYZ'); g = K.n('ShaderNodeTexCoord'); K.t.links.new(g.outputs['Object'], n.inputs[0]); return mix(K(n.outputs[0]).glatt(-.004, .004), '#f4f2ea', '#0c0b10')
@u('daemmerscheide', 'dunkel')
def _():
    l = leder('#3a4478'); s = metall(SILBER, .18); n = [0]
    def scheide():
        n[0] += 1
        if n[0] < 2: return []
        return [lege([platte([(-.07, .3), (.07, .3), (.075, .1), (.05, -.25), (0, -.42), (-.05, -.25), (-.075, .1)], .07, s, .02), lege(platte([(-.05, -.02), (.05, -.02), (.05, .02), (-.05, .02)], .03, S._leucht_schwarz(), 0), 0, .305, .035, rx=90), rohr([(-.04, -.2, .08), (.04, 0, .085), (-.03, .18, .085)], [.012, .012, .003], metall(GOLD), seg=6)], 0, -.24, .3, rx=-8)] + [rohr([(math.sin(w) * .33, y, math.cos(w) * .32) for w in (-1.4 + 2.8 * i / 20 for i in range(21))], .022, leder('#1e2240'), roh=True) for y in (-.12, -.4)]
    panzerhand(l, s, None, scheide)
@u('kissen_mit_einem_schnitt', 'licht', pal=PAL['grau'])
def _():
    l = leder('#7a4e30'); w = S.tuch('#fbf8f0', glanz=.4); q = random.Random(7); t = [brustharnisch(l, leder('#4a2c1a'), None, 0), rohr([(-.33, .32, .32), (-.1, .2, .37), (.12, .09, .37), (.34, -.04, .3)], [.004, .06, .06, .004], w, seg=12), rohr([(-.33, .34, .33), (-.1, .26, .4), (.12, .155, .4), (.34, -.03, .31)], .012, leder('#4a2c1a')), rohr([(-.33, .3, .33), (-.1, .14, .4), (.12, .025, .4), (.34, -.06, .31)], .012, leder('#4a2c1a'))]
    for i in range(30): f = q.random(); x = -.26 + .52 * f; t.append(lege([feder(q.uniform(.14, .26), .05, w, .1)], x, .29 - .32 * f, .4 + q.uniform(0, .08), rz=q.uniform(-100, 100), ry=q.uniform(-30, 30)))
    t += [lege([feder(.2, .045, w, .15)], x, y, .5, rz=r) for x, y, r in ((-.5, -.5, 40), (.62, -.42, -60), (.2, -.72, 100), (-.72, .1, 10), (.74, .62, -30))]; lege(t, 0, .1, 0, ry=-10, gr=1.05)
