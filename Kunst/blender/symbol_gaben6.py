"""Gaben, Pfade und Mischzeichen der Segelhand."""
from symbol_koennen6 import *
from symbol_gaben import g
from symbol_pfade import blattrand, teil, eigen, zeichenpaare
g(W + 'g_schwiele', 'erde', 'hand pose=offen y=-.42 gr=1.06 ; schwielen', WS)
MOTIVE['schwielen'] = lambda: leer([lege(kugel(.075, S.tuch('#f0b070'), 3, form=lambda c: V((c.x, c.y * .8, c.z * .4))), x, y, .3) for x, y in ((-.2, .02), (-.07, .08), (.07, .09), (.2, .05))])
g(W + 'g_knoten', 'erde', 'knoten r=.6 d=.13 farbe=#f0d8a0 leucht=.12 rz=30', WS)
g(W + 'g_lunge', 'sturm', 'lunge farbe=#58d8d0 gr=.78 y=-.04', WS)
g(W + 'g_wind', 'sturm', 'rahsegel schlaff=0 y=.04 gr=.72 ry=-24', WS)
g(W + 'g_leicht', 'dunkel', 'seesack y=.06 gr=1.02 rz=-8', WT)
g(W + 'g_warten', 'dunkel', 'wimpelmast', WT)
MOTIVE['wimpelmast'] = lambda: leer([rohr([(-.42, -.8, 0), (-.42, .74, 0)], [.05, .035], holz('#9a6a42'), fein=2), lege(kugel(.075, metall('#f0b860', .2), 3), -.42, .76), platte([(-.38, .62), (.1, .54), (.72, .22), (.12, .12), (-.38, .1)], .05, S.tuch('#fff2d0'), .02), lege(platte([(-.38, .44), (.0, .4), (.3, .3), (.0, .28), (-.38, .28)], .06, S.tuch('#f08850'), .01), z=.02)])
g(W + 'g_teilen', 'licht', 'holzbecher tropfen_=0 x=-.38 y=-.2 gr=.5 rx=20 ; holzbecher tropfen_=0 x=.38 y=-.2 gr=.5 rx=20 ; holzbecher tropfen_=0 x=0 y=.2 z=-.4 gr=.5 rx=20', WS)
g(W + 'g_salz', 'licht', 'salzhaufen', WS)
MOTIVE['salzhaufen'] = lambda: leer([drehen([(0, .3), (.12, .24), (.34, -.08), (.56, -.36), (.62, -.46), (0, -.46)], S.tuch('#ffffff'), 32)] + [lege([kasten(-s, -s, s, s, s * 2, S.edelstein('#e8f0f0', '#ffffff', .6), -s, .006)], math.sin(a) * r, .26 - r * 1.15, math.cos(a) * r + .02, rx=a * 50, ry=a * 80) for i in range(34) for a, r, s in (((i * 2.4) % 3.1 - 1.55, .1 + .48 * (i / 34), .035 + .02 * (i % 3)),)] + [lege([drehen([(0, -.1), (.16, -.06), (.24, .08), (.2, .08), (.13, -.01), (0, -.04)], holz('#b07a4a'), 28), rohr([(.2, .04, 0), (.75, .26, 0)], [.045, .055], holz('#b07a4a'), fein=2)], .12, .3, .3, rz=14, rx=20)])
g(W + 'g_siebte', 'eis', 'wellenlocke gr=.74 x=.16 y=-.02 z=.3 ; wellenlocke gr=.46 x=-.42 y=-.2 z=-.1', WS)
g(W + 'g_nass', 'eis', 'planke l=1.5 b=.22 rz=90 y=.3 farbe=#b07a4a ; planke l=1.6 b=.22 rz=90 y=-.0 farbe=#a06c40 ; planke l=1.5 b=.22 rz=90 y=-.3 farbe=#b07a4a ; pfuetze', WS)
MOTIVE['pfuetze'] = lambda: leer([lege(kugel(r, wasser('#f0ffff', .9), 4, form=lambda c: V((c.x * 1.3, c.y, c.z * .25))), x, y, .14) for x, y, r in ((-.06, .06, .3), (.26, -.1, .2), (-.36, -.32, .09))])
PFADE6 = {'windfaust': {
  'faust': ('erde', 'strahlen', 'tauhand y=-.2 x=.02 rz=-14 gr=1.12', WS),
  'atem': ('sturm', 'wolken', 'windlocken gr=.62 y=-.04', WS),
  'leere': ('dunkel', 'glatt', 'rahsegel b=1.1 y=.08 gr=.74', WT),
  'quelle': ('licht', 'strahlen', 'holzbecher y=-.1 rx=16 gr=.78', WS),
  'welle': ('eis', 'wolken', 'brecherwelle gr=.7 x=-.02 y=.1', WS)}}
KNAPP6 = {'windfaust': {'faust': 'tauhand y=-.24 gr=1.6 wicklung=4', 'atem': 'windlocken gr=.86 n=2 y=-.1', 'leere': 'rahsegel b=1.2 y=.1 gr=.9', 'quelle': 'holzbecher tropfen_=0 y=.1 rx=16 gr=1.2', 'welle': 'wellenlocke gr=1.0'}}
MOTIVE['wellenlocke'] = lambda: leer([rohr([(-.78, -.62, 0), (-.5, -.34, 0), (-.22, .08, 0), (.12, .34, 0), (.46, .26, 0), (.6, .0, 0), (.44, -.16, 0), (.3, -.06, 0)], [.05, .27, .27, .22, .15, .1, .06, .01], S.glut('#28c4c8', .9, '#a8fff0'), seg=20, flach=.6), rohr([(-.62, .02, .1), (-.36, .4, .12), (.08, .64, .12), (.54, .52, .12), (.78, .16, .12), (.7, -.12, .12)], [.03, .08, .1, .1, .08, .03], schaum(), seg=12), rohr([(-.95, -.68, .1), (-.3, -.6, .1), (.2, -.68, .1), (.8, -.6, .1)], [.02, .07, .07, .02], schaum(), seg=10)])
for _k, _p in PFADE6.items():
    for _n, _d in _p.items():
        def _f(d=_d): blattrand(d[0]); teil(d, (0, 0, 1))
        bild('Koennen/%s_p_%s' % (_k, _n), _d[0], _d[1], (0, .05), form='blatt', pal=eigen(_d), hell=1.15)(_f)
zeichenpaare(PFADE6, KNAPP6)
