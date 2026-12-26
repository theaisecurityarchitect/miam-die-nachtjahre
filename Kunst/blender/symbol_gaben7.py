"""Gaben, Pfade und Mischzeichen des Grundhorchers."""
from symbol_koennen7 import *
from symbol_gaben import g
from symbol_pfade import blattrand, teil, eigen, zeichenpaare
g(A + 'g_sohle', 'feuer', 'glutsohle rz=-12', GO)
MOTIVE['glutsohle'] = lambda: leer([platte([(v.x, v.y) for v in weich([(x, y, 0) for x, y in p], 8, True)], .12, lava(2.2), .04) for p in ([(-.2, .0), (-.3, .3), (-.2, .62), (.06, .72), (.28, .5), (.27, .2), (.14, -.02)], [(-.17, -.2), (.13, -.2), (.17, -.45), (.0, -.66), (-.18, -.48)])])
g(A + 'g_ader', 'feuer', 'dreiadern', GO)
MOTIVE['dreiadern'] = lambda: leer([rohr([(x, -.66, 0), (x + .1, -.3, 0), (x - .08, .05, 0), (x + .08, .36, 0), (x, .3 + h, 0)], [.03, .09, .1, .08, .01], lava(2.6), seg=10) for x, h in ((-.44, .2), (0, .42), (.44, .2))])
g(A + 'g_tief', 'eis', 'brunnen y=.0 rx=30 gr=.82', GW)
g(A + 'g_moor', 'eis', 'stiefel mat=@leder:#a86a3a sohle=@leder:#3a2010 zier=@metall:#58b89c:.4 paar=0 hoch=.75 ranken=0 x=-.02 y=.12 z=-.1 gr=.72 ; moorloch', GW)
MOTIVE['moorloch'] = lambda: leer([lege(kugel(.66, S.edelstein('#2c8468', '#d8fff0', .5), 4, form=lambda c: V((c.x, c.y * .28, c.z))), 0, -.5, .1), lege([reif(.5, .03, S.tuch('#e8f8d8'), n=48)], .0, -.36, .3, rx=-72)])
g(A + 'g_takt', 'sturm', 'schlegel l=1.35 x=-.42 y=.46 z=0 rz=42 gr=1.0 ; schlegel l=1.35 x=.42 y=.46 z=.2 rz=-42 gr=1.0', GO)
g(A + 'g_fell', 'sturm', 'fellscheibe r=.6 rx=-14', GO)
g(A + 'g_vier', 'erde', 'vierpfaehle', GO)
MOTIVE['vierpfaehle'] = lambda: leer([lege([MOTIVE['grundpfahl'](h, .13, f, kr)], x, -.56, z) for x, h, f, kr, z in ((-.51, .8, '#6a3a1c', .3, 0), (-.17, .92, '#6a3a1c', .3, .05), (.17, .86, '#6a3a1c', .3, 0), (.51, 1.15, '#a8ffe0', 3., .1))])
g(A + 'g_schnitz', 'erde', 'planke l=1.4 b=.52 farbe=#b87848 rz=0 ; schnitzspirale ; dolch l=.95 x=.12 y=.0 z=.5 rz=-215 gr=.8', GO)
MOTIVE['schnitzspirale'] = lambda: lege(spirale(.3, 2.0, .035, S.glut('#a8ffe0', 1.8)), 0, -.05, .12)
g(A + 'g_leicht', 'gewebe', 'auge farbe=#e8a040 r=.5 offen=.3 gr=1.3 lid=@haut:#c08a5c', GN)
g(A + 'g_fern', 'gewebe', 'hand pose=faust aermel=@leder:#8a5230 x=0 y=.3 z=.2 gr=1.0 rz=180 ; klopfbogen', GN)
MOTIVE['klopfbogen'] = lambda: leer([lege(reif(r, .03, S.glut('#ffd890', 2.2), zu=math.radians(110), ab=math.radians(-145)), 0, -.1, 0) for r in (.42, .56)])
PFADE7 = {'ahnenrufer': {
  'glutmal': ('feuer', 'tief', 'dreiadern_eins gr=.95', GO),
  'flut': ('eis', 'tief', 'brunnen y=.0 rx=30 gr=.74', GW),
  'donner': ('sturm', 'strahlen', 'grundtrommel y=-.04 rx=22 gr=.86', GO),
  'pfahl': ('erde', 'strahlen', 'grundpfahl h=1.5 b=.25 y=-.78', GO),
  'traum': ('gewebe', 'nacht', 'schlafberg y=.0 gr=.62', GN)}}
MOTIVE['dreiadern_eins'] = lambda: leer([lege(fels(.62, S.stein('#80522a'), 9, 34, (1, 1.1, .4)))] + [rohr(p, r, lava(2.6), seg=9) for p, r in (([(.04, -.56, .3), (-.1, -.2, .32), (.1, .12, .32), (-.02, .56, .28)], [.08, .1, .09, .02]), ([(.08, .08, .32), (.3, .24, .3), (.46, .2, .24)], [.07, .05, .01]), ([(-.08, -.2, .32), (-.32, -.06, .3), (-.46, .12, .24)], [.07, .05, .01]))])
KNAPP7 = {'ahnenrufer': {'glutmal': 'dreiadern_eins gr=1.2', 'flut': 'brunnen rx=30 gr=.98', 'donner': 'grundtrommel rx=22 gr=1.1 y=0', 'pfahl': 'grundpfahl h=1.75 b=.32 y=-.88', 'traum': 'schlafberg gr=.8 y=.05'}}
for _k, _p in PFADE7.items():
    for _n, _d in _p.items():
        def _f(d=_d): blattrand(d[0]); teil(d, (0, 0, 1))
        bild('Koennen/%s_p_%s' % (_k, _n), _d[0], _d[1], (0, .05), form='blatt', pal=eigen(_d), hell=1.2)(_f)
zeichenpaare(PFADE7, KNAPP7)
