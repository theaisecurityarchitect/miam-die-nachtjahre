"""Gaben, Pfade und Mischzeichen der zweiten Welle: Türschatten, Winteraxt, Liedträger."""
from symbol_koennen4 import *
from symbol_gaben import g
from symbol_pfade import blattrand, teil, eigen, zeichenpaare
# ================================================================== Türschatten
g(T + 'g_barfuss', 'dunkel', 'barfuss x=-.3 y=-.22 gr=.78 rz=12 ; barfuss x=.3 y=.24 gr=.78 rz=-10', TS)
g(T + 'g_geduld', 'dunkel', 'schluesselloch gr=.92', TS)
g(T + 'g_zunge', 'erde', 'zungenmund gr=1.15 y=.1 ; tropfen r=.12 mat=@edelstein:#6ad020:#f0ffc0:1.2 x=0 y=-.28 z=.75', TG)
MOTIVE['zungenmund'] = lambda: leer([lege(kugel(.3, S.haut('#e0706a'), 4, form=lambda c: V((c.x * .8, c.y * 1.25, c.z * .5))), 0, -.28, .16), rohr([(0, -.05, .3), (0, -.45, .33)], .012, S.haut('#8a3038'), seg=6), lege(kugel(.4, S._leucht_schwarz(), 3, form=lambda c: V((c.x, c.y * .36, c.z * .2))), 0, .02, 0), rohr([(-.52, .02, 0), (-.24, .2, .1), (0, .17, .13), (.24, .2, .1), (.52, .02, 0)], [.01, .09, .08, .09, .01], S.haut('#c0605c'), seg=14), rohr([(-.52, .02, 0), (-.28, -.14, .08), (0, -.2, .08), (.28, -.14, .08), (.52, .02, 0)], [.01, .08, .09, .08, .01], S.haut('#c0605c'), seg=14)])
g(T + 'g_dosis', 'erde', 'phiole farbe=#8fe83c gr=.95 y=.06 rz=-14 ; tropfen r=.1 n=3 streu=.0,.0,.0 gr=.01 ; kugel r=.07 x=.52 y=.5 z=.2 mat=@glut:#a8f040:1.6 ; kugel r=.055 x=.62 y=.24 z=.2 mat=@glut:#a8f040:1.6', TG)
g(T + 'g_werkzeug', 'gewebe', 'drahtrolle x=-.1 y=.12 gr=1.15', TS)
g(T + 'g_gehoer', 'gewebe', 'ohr y=-.05 x=-.12 gr=1.02 ; schallrufe x=-.42 y=-.05 rz=180 gr=1.3', TS)
g(T + 'g_hand', 'sturm', 'hand pose=zupf aermel=@tuch:#2a3c70 x=-.2 y=-.66 z=.1 gr=1.02 rz=-6 ; tischmesser x=.26 y=.34 z=.55 rz=-58 gr=.72', TS)
g(T + 'g_aufheben', 'sturm', 'planke l=1.7 b=.26 rz=90 y=-.52 z=0 farbe=#8a6248 ; tischmesser y=.16 z=.2 rz=172 gr=.92 ; schein x=0 y=-.42 r=.12 kraft=.7', TS)
g(T + 'g_atem', 'licht', 'kissen gr=.92 y=-.3 rz=-6 z=0 ; feder l=.95 b=.16 mat=@tuch:#ffffff x=-.1 y=.12 z=.5 rz=-34', TS)
g(T + 'g_spiegel', 'licht', 'spiegel r=.58 x=.12 y=.08 z=-.1 ; kerze h=.62 r=.13 flamme=.46 x=-.3 y=-.6 z=.4 ; schein x=-.3 y=.2 r=.25 kraft=.5 farbe=#ffc868', TS)
# ================================================================== Winteraxt
g(G + 'g_frost', 'eis', 'hand pose=kralle mat=@schatten:#5a98c0:#ffffff:1.6 aermel=@leder:#6a4a30 y=-.62 z=.1 gr=1.15 ; flocke r=.2 d=.03 x=.0 y=-.2 z=.7 mat=@glut:#ffffff:2', WS)
g(G + 'g_still', 'eis', 'huegel mat=@tuch:#f0f6ff y=-1.12 z=-.1 gr=.95 ; tanne h=1.45 y=-.72 z=.3 ; funken n=26 weit=.8 farbe=#ffffff', WS)
g(G + 'g_stiel', 'erde', 'axt l=2.0 x=.32 y=.5 z=.1 rz=-36 gr=.84', WB)
g(G + 'g_jahresring', 'erde', 'jahresringe r=.72 rz=-20', WB)
g(G + 'g_lunge', 'sturm', 'lunge gr=.92 y=-.02', WS)
g(G + 'g_antwort', 'sturm', 'haus b=.5 h=.5 giebel=.5 schnee=1 farbe=#7a563a dach=#4a3424 x=0 y=-.62 gr=1.05 ; schein x=0 y=-.18 r=.3 kraft=.5 farbe=#ffc868', WS)
g(G + 'g_schartig', 'dunkel', 'axt l=.9 scharten=1 x=-.16 y=.06 z=.1 rz=-12 gr=1.25', WR)
g(G + 'g_zaeh', 'dunkel', 'lederstueck', WB)
MOTIVE['lederstueck'] = lambda: leer([platte([(p.x, p.y) for p in weich([(-.62, -.5), (0, -.62), (.6, -.52), (.66, .1), (.55, .6), (0, .52), (-.58, .62), (-.66, 0)], 6, True)], .12, leder('#9a6238'), .04), lege([rohr([(-.42, -.34, .14), (-.1, .02, .15), (.4, .36, .14)], .03, S.leder('#3a1e10'), seg=8)] + [lege([rohr([(-.13, 0, 0), (0, 0, .05), (.13, 0, 0)], .032, S.tuch('#f0e4cc'), seg=8)], x, y, .15, rz=-52) for x, y in ((-.34, -.25), (-.16, -.05), (.03, .1), (.22, .24))])])
g(G + 'g_anlauf', 'feuer', 'stiefelspur', WF)
MOTIVE['stiefelspur'] = lambda: leer([lege([lege(kugel(.24, S.tuch('#fff4e4'), 3, form=lambda c: V((c.x * .95, c.y * 1.5, c.z * .3))), 0, .2), lege(kugel(.2, S.tuch('#fff4e4'), 3, form=lambda c: V((c.x * .95, c.y * .95, c.z * .3))), 0, -.42)] + [rohr([(-.17, y, .07), (.17, y, .07)], .028, leder('#8a5a38'), fein=2, seg=8) for y in (.4, .22, .04, -.42)], x, y, .1, rz=-20, gr=g_) for x, y, g_ in ((-.3, -.24, .9), (.32, .22, .9))])
g(G + 'g_ohnehalt', 'feuer', 'glieder p=-.95,-.5,.1|-.55,-.26,.1|-.2,-.1,.1 weit=.34 d=.1 m=@metall:#a0acb8:.26 ; glieder p=.95,.5,.1|.55,.26,.1|.2,.1,.1 weit=.34 d=.1 m=@metall:#a0acb8:.26 ; schein r=.22 kraft=1.4 kreuz=1.4 farbe=#ffc070', WF)
# ================================================================== Liedträger
g(H + 'g_kehrreim', 'licht', 'ringe3', LN)
MOTIVE['ringe3'] = lambda: leer([lege(reif(.36, .075, silber_() if i else S.glut('#d8f0ff', 1.5)), math.cos(a) * .3, math.sin(a) * .3, .06 * i, rx=14 * math.sin(a), ry=14 * math.cos(a)) for i, a in enumerate((math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6))])
g(H + 'g_mitsingen', 'licht', 'signalglas kloeppel=1 x=-.32 y=-.06 z=.1 rz=16 gr=.78 ; signalglas kloeppel=1 x=.32 y=-.06 z=.2 rz=-16 gr=.78', LS)
g(H + 'g_pause', 'dunkel', 'saitenfeld gr=.72 ; hand pose=offen aermel=@tuch:#6a8cb4 x=.62 y=-.42 z=.4 rz=62 gr=1.05', LS)
g(H + 'g_heiser', 'dunkel', 'tasse y=-.16 rx=20 gr=1.12 ; dampf', LN)
MOTIVE['dampf'] = lambda: leer([lichtband([(x, .15, .2), (x + .1, .35, .2), (x - .08, .58, .2), (x + .06, .85, .2)], .16, keim=x) for x in (-.2, .12)])
g(H + 'g_takt', 'sturm', 'trommel y=-.2 rx=26 gr=.92 ; kloeppel x=-.1 y=.3 z=.75 rz=-52 rx=0 gr=.9 ; kloeppel x=.14 y=.3 z=.75 rz=52 gr=.9', LS)
g(H + 'g_sohle', 'sturm', 'tanzschuh gr=1.05 y=-.02 rz=6', LS)
g(H + 'g_darm', 'sturm', 'saitenkranz gr=1.12 x=-.08', LN)
g(H + 'g_echo', 'sturm', 'halle gr=.86 y=.02 ; schein x=0 y=-.1 r=.3 kraft=.6', LN)
g(H + 'g_falsch', 'gewebe', 'maske gr=.95', LN)
g(H + 'g_strophe', 'gewebe', 'schreibfeder', LS)
MOTIVE['schreibfeder'] = lambda: leer([lege([feder(1.5, .26, S.tuch('#f4f8ff'))], -.36, -.42, .2, rz=-34), rohr([(-.36, -.42, .22), (-.56, -.7, .22)], [.03, .004], silber_(), fein=2, seg=8), lichtband([(-.56, -.7, .1), (-.2, -.6, .1), (.1, -.76, .1), (.4, -.62, .1), (.72, -.72, .1)], .14)])
# ================================================================== Pfade
PFADE4 = {
 'nachtklinge': {
  'schatten': ('dunkel', 'nacht', 'tuer b=.36 h=1.25 y=-.62 auf=62 kraft=2.6 ; schein x=0 y=0 r=.4 kraft=.4 farbe=#ffc868', TS),
  'gift': ('erde', 'tief', 'becher farbe=#a8f040 rx=20 y=-.02 gr=.82 ; schein x=0 y=.38 r=.3 kraft=.5 farbe=#a8f040', TG),
  'fallen': ('gewebe', 'tief', 'seil pts=-.85,.42,0|0,.24,.05|.85,.42,0 d=.03 farbe=#f0d8a0 ; glocke joch=0 mat=@metall:#e0ac48:.2 y=-.24 z=.1 gr=.74', TS),
  'wurf': ('sturm', 'strahlen', 'tischmesser rz=-38 gr=.86 z=.1 ; gabel rz=38 gr=.86 z=-.05', TS),
  'doppel': ('licht', 'nacht', 'bett gr=.72 y=-.14 ; mond r=.17 sichel=.42 x=.2 y=.5 rz=-25 mat=@glut:#ffe4a0:2', TS)},
 'grimmhaut': {
  'zorn': ('eis', 'strahlen', 'eisherz gr=.88', WS),
  'beben': ('erde', 'tief', 'huegel mat=@tuch:#f0f6ff y=-1.05 z=-.3 gr=.8 ; tanne h=1.4 y=-.66 z=.2', WB),
  'schrei': ('sturm', 'strahlen', 'horn x=-.02 y=.06 gr=.88', WS),
  'wunde': ('dunkel', 'tief', 'rotkerben n=3 gr=.82', WR),
  'sturm': ('feuer', 'zug:45', 'axt l=1.25 x=.0 y=.28 rz=-30 gr=.92 z=.1 leucht=@glut:#ff9a40:4 ; schein x=.3 y=.2 r=.4 kraft=.4 farbe=#ff9a40 hinten=1', WF)},
 'harfner': {
  'lied': ('licht', 'nacht', 'harfe gr=.72 saiten=7', LN),
  'klage': ('dunkel', 'tief', 'wasserringe n=3 r=.62 y=-.36 kipp=64 kraft=1.3 ; tropfen r=.24 y=.14 mat=@edelstein:#5aa8e8:#ffffff:1.1', LS),
  'tanz': ('sturm', 'tief', 'tanzschuh gr=.84 y=.0', LS),
  'klang': ('sturm', 'strahlen', 'signalglas y=-.1 gr=.84 rz=-12', LN),
  'sage': ('gewebe', 'nacht', 'schwan x=-.08 y=-.42 gr=.7 ry=10', LN)}}
KNAPP4 = {
 'nachtklinge': {'schatten': 'tuer b=.44 h=1.5 y=-.75 auf=62 kraft=2.4', 'gift': 'becher farbe=#b8ff50 rx=22 gr=.98', 'fallen': 'glocke joch=0 mat=@metall:#e8b850:.2 gr=1.12', 'wurf': 'tischmesser rz=-38 gr=1.05 z=.1 ; gabel rz=38 gr=1.05 z=-.05', 'doppel': 'kissen gr=1.08 rz=-8'},
 'grimmhaut': {'zorn': 'eisherz gr=1.08', 'beben': 'tanne h=1.7 y=-.86', 'schrei': 'horn gr=1.12 y=.08', 'wunde': 'rotkerben n=3 gr=1.05', 'sturm': 'axt l=1.25 x=-.02 y=.34 rz=-30 gr=1.12 leucht=@glut:#ff9a40:4'},
 'harfner': {'lied': 'harfe saiten=5 gr=.94', 'klage': 'tropfen r=.44 y=-.1 mat=@edelstein:#5ab0f0:#ffffff:1.2', 'tanz': 'tanzschuh gr=1.05', 'klang': 'signalglas gr=1.02 y=-.12', 'sage': 'schwan x=-.12 y=-.55 gr=.92'}}
for _k, _p in PFADE4.items():
    for _n, _d in _p.items():
        def _f(d=_d): blattrand(d[0]); teil(d, (0, 0, 1))
        bild('Koennen/%s_p_%s' % (_k, _n), _d[0], _d[1], (0, .05), form='blatt', pal=eigen(_d), hell=1.1)(_f)
zeichenpaare(PFADE4, KNAPP4)
