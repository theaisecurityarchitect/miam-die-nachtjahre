"""Gaben, Pfade und Mischzeichen von Breschenschmied und Drachenwacht."""
from symbol_koennen5 import *
from symbol_gaben import g
from symbol_pfade import blattrand, teil, eigen, zeichenpaare
# ================================================================== Breschenschmied
g(R + 'g_zweit', 'erde', 'ambossblock klotz=0 x=-.16 y=.34 z=-.4 gr=.74 ; ambossblock klotz=0 x=.14 y=-.36 z=.3 gr=.84', RS)
g(R + 'g_nagel', 'erde', 'planke l=1.7 b=.26 rz=90 y=-.5 z=0 farbe=#8a6248 ; nagel l=1.35 x=.05 y=.72 z=.2 rz=8 gr=1.05', RS)
g(R + 'g_tief', 'licht', 'tiefmarke', RS)
MOTIVE['tiefmarke'] = lambda: leer([fels(.74, S.stein('#6a625e'), 5, 34, (1, 1, .4)), lege([marke(.42, d=.06)], z=.3)])
g(R + 'g_lesbar', 'licht', 'auge farbe=#ffb040 r=.5 gr=1.35 lid=@haut:#b88a68 ; marke r=.13 d=.016 z=.78', RS)
g(R + 'g_schlacke', 'feuer', 'schlacke', RS)
MOTIVE['schlacke'] = lambda: leer([lege(fels(r, S.stein('#3c3434', '#ff7a18', 8.), i + 11, 20, (1.15, .85, 1)), x, y, z) for i, (x, y, z, r) in enumerate(((-.38, -.28, 0, .32), (.34, -.3, .1, .36), (-.02, .16, 0, .34)))])
g(R + 'g_schuerze', 'feuer', 'schuerze gr=.92 y=-.02', RS)
g(R + 'g_oel', 'gewebe', 'oelkanne x=-.06 y=.02 gr=1.05', RS)
g(R + 'g_teile', 'gewebe', 'zahnrad r=.52 x=-.18 y=.16 z=0 ; zahnrad r=.32 z=.1 x=.42 y=-.4', RS)
g(R + 'g_waage', 'eis', 'wippe', RE)
MOTIVE['wippe'] = lambda: leer([lege([schmiedehammer(1.35)], -.42, .14, .1, rz=78, gr=.92), platte([(-.3, -.72), (.3, -.72), (0, .02)], .3, kupfer(), .04)])
g(R + 'g_funken', 'eis', 'funkenstern ; funken n=30 weit=.7 zug=.07 farbe=#ffd080', RE)
MOTIVE['funkenstern'] = lambda: leer([rohr([(math.cos(a) * .12, math.sin(a) * .12, .1), (math.cos(a) * l * .6, math.sin(a) * l * .6, .15), (math.cos(a) * l, math.sin(a) * l, .1)], [.02, .055, .004], heiss(3), seg=8) for a, l in ((TAU * i / 11 + .2, .82 if i % 2 else .56) for i in range(11))] + [kugel(.17, heiss(3), 3)])
# ================================================================== Drachenwacht
g(D + 'g_glut', 'feuer', 'glutbrocken', DS)
MOTIVE['glutbrocken'] = lambda: leer([fels(.62, S.stein('#3a2c32', '#ff6a18', 9.), 21, 30, (1.1, .85, .9)), lege(feuer(.42, .14, 3), .02, .42, .1)])
g(D + 'g_weite', 'feuer', 'glattlanze l=2.3 x=.62 y=.62 z=.1 rz=-45 gr=.92', DS)
g(D + 'g_riss', 'erde', 'schuppe r=.72 mat=@stein:#3c3238:#ff6a18:10', DS)
g(D + 'g_narbe', 'erde', 'schuppe r=.72 mat=@stein:#5a4a52 ; narbenstrich', DS)
MOTIVE['narbenstrich'] = lambda: leer([rohr([(-.36, .42, .24), (-.08, .1, .36), (.1, -.08, .36), (.32, -.44, .22)], [.004, .06, .05, .004], S.tuch('#f0c8b0'), seg=10)] + [rohr([(x - .12, y - .08, .33), (x + .12, y + .08, .33)], .026, S.tuch('#f0c8b0'), fein=2, seg=8) for x, y in ((-.2, .24), (0, .02), (.19, -.2))])
g(D + 'g_grat', 'sturm', 'gipfel farbe=#6a4452 schnee=1 y=-.66 gr=.72 ; glattlanze l=1.0 x=-.02 y=.96 z=.3 gr=.52', DA)
g(D + 'g_thermik', 'sturm', 'aufwind gr=.72 y=.18 ; glutboden', DA)
MOTIVE['glutboden'] = lambda: leer([lege(fels(.24, S.stein('#3a2c32', '#ff6a18', 9.), i + 31, 16, (1.3, .7, 1)), x, -.66, .2) for i, x in enumerate((-.44, 0, .44))])
g(D + 'g_zutrauen', 'gewebe', 'hand pose=schale aermel=@metall:#5c4a54:.3 x=-.05 y=-.86 z=0 gr=1.05 ; glutgestaltbild gr=.4 x=.02 y=.42 z=.6 k=1.6', DS)
g(D + 'g_muenze', 'gewebe', 'muenze r=.58 ry=14 y=-.06 mat=@metall:#e8a860:.2 ; feuer l=.62 b=.18 n=3 y=.34 z=-.1', DS)
g(D + 'g_frei', 'licht', 'schelle gr=1.05 x=.06 y=.06', DS)
g(D + 'g_atem', 'licht', 'glutherz', DS)
MOTIVE['glutherz'] = lambda: leer([lege([herz(S.stein('#4a343c', '#ff7a20', 7.), .54)], 0, -.12), lege(feuer(.6, .16, 3), .0, .34, -.1)])
# ================================================================== Pfade
PFADE5 = {
 'runenschmied': {
  'amboss': ('erde', 'strahlen', 'ambossblock x=.06 y=.12 gr=.74 ry=-8 rx=8', RS),
  'zeichen': ('licht', 'tief', 'marke r=.52 d=.06 ; schein r=.5 kraft=.3 farbe=#ffb050', RS),
  'schmelze': ('feuer', 'tief', 'kelle x=-.06 y=.2 rz=-10 gr=.76 ; schein x=.36 y=-.3 r=.3 kraft=.4 farbe=#ff9040', RS),
  'geselle': ('gewebe', 'tief', 'geselle gr=.74 y=.0', RS),
  'waffe': ('eis', 'strahlen', 'schwert l=1.3 breit=.11 mat=@metall:#dfe8f2:.1 zier=@metall:#d07a48:.24 leucht=@glut:#a8e4ff:3 x=-.32 y=-.4 z=.1 rz=-36', RE)},
 'drachenwacht': {
  'flamme': ('feuer', 'zug:45', 'flammenzug pts=.36,.42,-.1|-.1,-.05,-.1|-.6,-.6,-.1 breite=.5 farbe=feuer kraft=4 ; glattlanze l=1.75 x=.44 y=.56 z=.2 rz=-38 gr=.95', DS),
  'schuppe': ('erde', 'tief', 'schuppen r=.32 y=-.06 gr=.92', DS),
  'sprung': ('sturm', 'strahlen', 'schwinge x=-.55 y=-.08 z=.1 gr=.8', DA),
  'ruf': ('gewebe', 'nacht', 'glutgestaltbild gr=.5 y=.1 k=1.5', DS),
  'bund': ('licht', 'strahlen', 'kettenglied rz=-40 gr=.74 z=.1 ; schein r=.4 kraft=.3 farbe=#ffb060', DS)}}
KNAPP5 = {
 'runenschmied': {'amboss': 'ambossblock klotz=0 gluehend=1 x=.1 y=.0 gr=1.12', 'zeichen': 'marke r=.66 d=.09', 'schmelze': 'kelle x=-.1 y=.24 rz=-10 gr=1.02', 'geselle': 'geselle arme=0 beine=0 gr=1.35 y=-.1', 'waffe': 'schwert l=1.5 breit=.15 mat=@metall:#dfe8f2:.1 zier=@metall:#d07a48:.24 x=-.36 y=-.5 rz=-36'},
 'drachenwacht': {'flamme': 'glattlanze l=1.9 x=.5 y=.72 rz=-36 gr=1.25', 'schuppe': 'schuppe r=.78 mat=@stein:#4a3c44:#ff6a18:7', 'sprung': 'schwinge x=-.72 y=-.1 gr=1.02', 'ruf': 'glutgestaltbild gr=.62 y=.1 k=1.7', 'bund': 'kettenglied rz=-40 gr=1.0'}}
for _k, _p in PFADE5.items():
    for _n, _d in _p.items():
        def _f(d=_d): blattrand(d[0]); teil(d, (0, 0, 1))
        bild('Koennen/%s_p_%s' % (_k, _n), _d[0], _d[1], (0, .05), form='blatt', pal=eigen(_d), hell=1.1)(_f)
zeichenpaare(PFADE5, KNAPP5)
