"""Breschenschmied und Drachenwacht: 40 Fähigkeiten. Je Bild ein großes Motiv, je Klasse eine Farbwelt."""
from symbol_dinge5 import *
from symbol_koennen2 import k
# Kohlengrau und weißglühendes Eisen / Weinrote Dämmerung, Basalt und Glut
RS = ('#100f10', '#6a625e', '#ffe0b8', '#ff8a3c'); RE = ('#0c1216', '#56707e', '#e8f6ff', '#ff9a50')
DS = ('#1c0612', '#8c2c4c', '#ffd0a8', '#ff9a50'); DA = ('#1e0a20', '#94487c', '#ffdcc8', '#ffa060')
R, D = 'runenschmied_', 'drachenwacht_'
# ================================================================== Breschenschmied
k(R + 'amboss', 'erde', 'strahlen', (0, .2), '''
 ambossblock gluehend=1 x=.05 y=.12 z=0 gr=1.02 ry=-8 rx=8 ; schein x=.2 y=.6 r=.3 kraft=.6 farbe=#ffb060 ; funken n=26 m=.2,.6 weit=.7 richtung=90 zug=.05 farbe=#ffc070''', pal=RS)
k(R + 'naegel', 'erde', 'zug:-90', (0, 0), '''
 nagel l=1.6 x=-.52 y=.56 z=0 rz=14 gr=1.02 ; nagel l=1.6 x=.52 y=.62 z=0 rz=-14 gr=1.02 ; nagel l=1.6 y=.7 z=.3 gr=1.1 ; schein x=0 y=.1 r=.8 kraft=.45 hinten=1 farbe=#ffa050 ; funken n=10 weit=1 farbe=#ffc070''', pal=RS)
k(R + 'keil', 'erde', 'tief', (0, .1), '''
 tor gr=1.0 y=.02 ; funken n=8 weit=1''', pal=RS)
k(R + 'vierzehn', 'erde', 'boden', (0, .3), '''
 ambossblock klotz=0 x=-.56 y=.34 z=-.6 gr=.72 ; ambossblock klotz=0 x=.62 y=.34 z=-.6 gr=.72 ; ambossblock klotz=0 gluehend=1 x=.06 y=-.38 z=.4 gr=1.0 ; schweif pts=.1,1.2,.3|.12,.5,.35|.14,.1,.4 breite=.34 mitte=1 farbe=feuer kraft=4 ; schein x=.14 y=.06 r=.26 kraft=1.1 kreuz=1 farbe=#ffc070 ; boden mat=@stein:#3c3634 y=-.8 ; funken n=26 m=.14,.1 weit=.8 zug=.06 farbe=#ffc070''', pal=RS)
k(R + 'punze', 'licht', 'boden', (0, -.4), '''
 boden mat=@stein:#5a5250 y=-.5 gr=1.2 ; markenboden ; punzeisen l=1.25 y=-.42 z=.3 rz=-8 gr=1.05 ; schein x=0 y=-.42 r=.3 kraft=.9 farbe=#ffc060 ; funken n=14 m=0,-.4 weit=.7 zug=.05 farbe=#ffc070''', pal=RS)
MOTIVE['markenboden'] = lambda: lege([marke(.8, d=.06)], 0, -.5, .1, rx=-64)
k(R + 'meister', 'licht', 'strahlen', (0, 0), '''
 markenschild gr=1.02 y=.08 z=.1 ; schein x=0 y=.08 r=.4 kraft=.4 farbe=#ffc060 ; funken n=8 weit=1''', pal=RS)
k(R + 'reihe', 'licht', 'tief', (0, 0), '''
 marke r=.34 x=-.62 y=-.52 z=.1 ; marke r=.4 x=0 y=.02 z=.2 ; marke r=.34 x=.62 y=.56 z=.1 ; blitz a=-.42,-.34,.1 b=-.24,-.2,.1 d=.03 aeste=0 farbe=#ffd890 ; blitz a=.24,.24,.1 b=.42,.38,.1 d=.03 aeste=0 farbe=#ffd890 ; schein r=.6 kraft=.3 farbe=#ffb050 ; funken n=8 weit=1''', pal=RS)
k(R + 'probe', 'licht', 'strahlen', (0, 0), '''
 probekreis ; schein r=.34 kraft=.7 farbe=#ffb050 ; funken n=20 weit=.8 zug=.06 farbe=#ffc070''', pal=RS)
MOTIVE['probekreis'] = lambda: leer([lege([lege([schmiedehammer(.8)], 0, .6, 0, rz=180, gr=.5)], rz=60 * i) for i in range(6)] + [lege(kugel(.3, heiss(2.2), 4, form=lambda c: V((c.x, c.y, c.z * .4))), z=.1), lege([marke(.24, roh(), d=.03)], z=.26)])
k(R + 'kelle', 'feuer', 'tief', (.1, 0), '''
 kelle x=-.1 y=.24 z=.1 rz=-10 gr=1.12 ; schein x=.55 y=-.4 r=.4 kraft=.5 farbe=#ff9040 ; funken n=16 m=.5,-.5 weit=.7 farbe=#ffb060''', pal=RS)
k(R + 'rinne', 'feuer', 'tief', (0, 0), '''
 gussrinne gr=1.0 ; schein x=0 y=-.4 r=.4 kraft=.12 farbe=#ff8030 ; funken n=16 m=0,-.2 weit=.8 richtung=90 zug=.03 farbe=#ffb060''', pal=RS)
k(R + 'blasebalg', 'feuer', 'zug:0', (.4, 0), '''
 blasebalg x=-.4 y=-.16 z=.1 rz=16 gr=.78 ; flammenzug pts=.2,.02,.2|.55,.16,.2|1.05,.4,.2 breite=.95 farbe=feuer kraft=5 ; schein x=.5 y=.14 r=.22 kraft=.7 farbe=#ff9040 ; funken n=20 m=.8,.3 weit=.7 zug=.05 richtung=20 farbe=#ffc070''', pal=RS)
k(R + 'abstich', 'feuer', 'nacht', (0, .1), '''
 ofen y=.0 z=0 gr=.95 rx=8 ; schein x=0 y=-.35 r=.5 kraft=.6 farbe=#ff8a30 ; funken n=22 m=0,-.4 weit=.9 zug=.04 farbe=#ffb060''', pal=RS)
k(R + 'geselle', 'gewebe', 'tief', (0, .2), '''
 geselle y=.02 z=.1 gr=1.02 ; funken n=8 weit=1''', pal=RS)
k(R + 'halt', 'gewebe', 'wirbel', (0, 0), '''
 greifer gr=1.06 z=.2 ; schein r=.3 kraft=.8 kreuz=1 farbe=#ffc070 ; funken n=24 weit=.8 zug=.06 farbe=#ffc070''', pal=RS)
k(R + 'feierabend', 'feuer', 'strahlen', (0, .1), '''
 kesselbruch y=-.12 z=.1 ; schein x=0 y=.2 r=.5 kraft=.6 farbe=#ff9040 ; funken n=40 m=0,.2 weit=1 zug=.07 farbe=#ffc070''', pal=RS)
MOTIVE['kesselbruch'] = lambda: leer([geselle(0, 0, '#5a2a10', 0), lege(feuer(1.15, .4, 7), 0, .28, -.2), lege([zahnrad(.22)], -.74, .44, .3, rz=20, ry=24), lege([zahnrad(.17)], .78, .28, .3, ry=-30), lege([schmiedehammer(.7)], .62, -.42, .4, rz=-130, gr=.6), lege([nagel(.7)], -.7, -.3, .3, rz=70)] + [rohr([(-.06, .1, .5), (.08, -.05, .53), (-.05, -.18, .52), (.06, -.38, .42)], [.01, .035, .03, .005], heiss(4), seg=8, glatt=False)])
k(R + 'nachtschicht', 'gewebe', 'nacht', (0, .2), '''
 geselle x=-.58 y=-.3 z=0 gr=.62 hammer_=0 ; geselle x=.58 y=-.3 z=0 gr=.62 hammer_=0 ; geselle x=0 y=-.12 z=.4 gr=.74 ; mond r=.2 sichel=.42 x=-.55 y=.66 z=-.4 rz=-25 mat=@glut:#ffe8c0:2 ; funken n=6 weit=1''', pal=RS)
k(R + 'hieb', 'erde', 'zug:-50', (0, .1), '''
 schweif pts=-.95,-.3,-.2|-.75,.75,-.2|.25,.98,-.1|.98,.3,0 breite=.44 farbe=feuer kraft=3 ; schmiedehammer x=.12 y=.32 z=.3 rz=-38 gr=1.2 ; funken n=14 weit=1 farbe=#ffc070''', pal=RS)
k(R + 'abschrecken', 'eis', 'tief', (0, .1), '''
 loeschbecken y=.08 z=.1 gr=.98 ; rauch m=-.5,.35 weit=.5 dicht=.8 vorn=1 farbe=#d8e8f0 ; rauch m=.52,.35 weit=.5 dicht=.8 vorn=1 farbe=#d8e8f0 ; schein x=0 y=-.1 r=.3 kraft=.7 farbe=#ffa050 ; funken n=8 weit=1''', pal=RE)
k(R + 'schneide', 'eis', 'strahlen', (.2, .2), '''
 schwert l=1.75 breit=.13 mat=@metall:#dfe8f2:.1 zier=@metall:#d07a48:.24 leucht=@glut:#a8e4ff:3 x=-.46 y=-.52 z=.2 rz=-42 gr=.92 ; schein x=.42 y=.46 r=.14 kraft=1.3 kreuz=1.8 farbe=#e8f8ff ; funken n=10 weit=1''', pal=RE)
k(R + 'meisterstueck', 'eis', 'strahlen', (0, .3), '''
 prachthammer y=.36 z=.2 gr=1.2 ; schein x=0 y=.36 r=.8 kraft=.5 hinten=1 farbe=#ffd090 ; funken n=12 weit=1 farbe=#ffe0a0''', pal=RE)
MOTIVE['prachthammer'] = lambda: leer([schmiedehammer(1.25, metall('#e4e8f0', .14), 0, metall('#f0b050', .18)), lege([marke(.13, heiss(3), d=.02)], .12, 0, .24)] + [lege([lege(klinge(.42, blattbreite(.08, .4), .05, metall('#f0b050', .18), n=12), 0, .2)], .05, 0, -.05, rz=r) for r in (-34, 0, 34)])
# ================================================================== Drachenwacht
k(D + 'stich', 'feuer', 'zug:45', (.3, .3), '''
 schweif pts=-1.1,-1.0,-.3|-.4,-.35,-.2|.5,.52,-.1 breite=.5 mitte=1 farbe=feuer kraft=2 ; glattlanze l=2.6 x=.84 y=.84 z=.3 rz=-45 gr=1.35 ; schein x=.72 y=.72 r=.12 kraft=1. kreuz=1.4 ; funken n=10 weit=1''', pal=DS)
k(D + 'lanze', 'feuer', 'zug:-20', (.3, 0), '''
 flammenzug pts=.5,-.12,-.1|-.2,.16,-.1|-1.2,.55,-.1 breite=.95 farbe=feuer kraft=4 ; glattlanze l=1.9 x=.84 y=-.27 z=.3 rz=-111 gr=1.1 ; funken n=20 m=-.3,.2 weit=.9 zug=.06 richtung=160 farbe=#ffc070''', pal=DS)
k(D + 'stoss', 'feuer', 'zug:0', (-.3, 0), '''
 feuerstoss ; glattlanze l=1.2 x=-.12 y=-.02 z=.3 rz=-90 gr=1.05 ; schein x=-.05 y=0 r=.2 kraft=1.2 ; funken n=30 m=.4,0 weit=.9 zug=.07 richtung=0 farbe=#ffc070''', pal=DS)
MOTIVE['feuerstoss'] = lambda: leer([band([(-1.1, 0, 0), (-.3, d * .04, .05), (.35, d * .26, .05), (1.2, d * .8, .1)], [.3, .5, .7, .95], S.flammen(FEUER, 5., 1.1, 3 + d * 7, .8, True), fein=14) for d in (-1, 0, 1)])
k(D + 'dreimal', 'feuer', 'nacht', (0, .2), '''
 flammenzug pts=.9,.78,-.2|.1,.52,-.1|-1.1,.72,-.1 breite=.5 farbe=feuer kraft=4 ; flammenzug pts=.95,.14,0|.1,-.1,0|-1.1,.12,0 breite=.56 farbe=feuer kraft=4 keim=3 ; flammenzug pts=1.0,-.52,.2|.1,-.78,.2|-1.1,-.52,.2 breite=.62 farbe=feuer kraft=4 keim=6 ; funken n=16 weit=1 farbe=#ffc070''', pal=DS)
k(D + 'haut', 'erde', 'tief', (0, 0), '''
 schuppen r=.46 y=-.1 gr=1.02 ; funken n=10 weit=1 farbe=#ffb060''', pal=DS)
k(D + 'ruecken', 'erde', 'strahlen', (0, .2), '''
 gast name=Krieger aktion=Idle_Shield_Loop ry=180 y=-1.1 z=.1 gr=1.18 saum=#ff9a50 kraft=3 ; schein x=0 y=.2 r=.9 kraft=.8 hinten=1 farbe=#ff8a40 ; funken n=10 weit=1 farbe=#ffb060''', pal=DS)
k(D + 'gesetz', 'licht', 'strahlen', (0, .1), '''
 stele gr=1.05 y=.0 z=.1 ; boden mat=@stein:#4a3a42 y=-.86 ; schein x=0 y=0 r=.5 kraft=.3 farbe=#ff9a50 ; funken n=8 weit=1''', pal=DS)
k(D + 'hoehle', 'erde', 'nacht', (0, 0), '''
 hoehle y=0 z=0 ; boden mat=@stein:#4a3a42 y=-.78 ; schein x=0 y=-.25 r=.4 kraft=.35 farbe=#ff7a30 ; funken n=10 m=0,-.3 weit=.6 richtung=90 farbe=#ffb060''', pal=DS)
k(D + 'satz', 'sturm', 'zug:90', (0, .4), '''
 aufwind ; stiefel mat=@leder:#b8684a sohle=@leder:#3a2028 zier=@metall:#d07a48:.24 paar=0 hoch=.62 ranken=0 x=0 y=.36 z=.3 rz=-14 gr=.8 ; schein x=0 y=-.6 r=.4 kraft=.5 farbe=#ffb080 ; funken n=16 m=0,-.3 weit=.9 richtung=90 zug=.06''', pal=DA)
MOTIVE['aufwind'] = lambda: leer([band([(x, -1.15, .0), (x + b, -.7, .1), (x - b, -.25, .1), (x + b * .6, .25 + h, .0), (x, .7 + h, -.1)], [.1, .3, .34, .24, .04], S.schliere(('#5a2a5a', '#c0688c', '#f0a890', '#ffd8c0'), 1.0, 4, x + 2, kopf=.4, rand='mitte'), fein=14) for x, b, h in ((-.62, .16, .1), (0, -.2, -.45), (.62, .16, .2))])
k(D + 'sturz', 'feuer', 'zug:-70', (0, -.2), '''
 flammenzug pts=.16,-.5,-.1|-.02,.2,-.1|-.34,1.3,-.1 breite=1.15 farbe=feuer kraft=4 ; glattlanze l=1.7 x=.2 y=-.82 z=.3 rz=194 gr=1.15 ; boden mat=@stein:#4a3a42 y=-.84 riss=#ff8a30 ; schein x=.2 y=-.78 r=.3 kraft=1. farbe=#ffb060 ; funken n=26 m=.2,-.7 weit=.8 zug=.06 farbe=#ffc070''', pal=DS)
k(D + 'schlag', 'sturm', 'zug:-20', (0, 0), '''
 schwinge x=-.82 y=-.18 z=.1 gr=1.18 ; schweif pts=-.9,-.95,.2|.0,-.8,.2|.95,-.35,.2 breite=.3 mitte=1 kraft=2 farbe=licht ; funken n=14 weit=1 farbe=#ffb080''', pal=DA)
k(D + 'kreis', 'sturm', 'nacht', (0, 0), '''
 abendscheibe ; schattenkreis ; funken n=8 weit=1''', pal=DA)
MOTIVE['schattenkreis'] = lambda: leer([lege([lege([flugschatten()], 0, .5, .2, rz=70, gr=.27)], rz=120 * i) for i in range(3)])
MOTIVE['abendscheibe'] = lambda: lege(kugel(.8, S.glut('#ff9a48', 1.3, '#ffe0a0'), 4, form=lambda c: V((c.x, c.y, c.z * .1))), z=-.4)
k(D + 'bitte', 'feuer', 'nacht', (0, .1), '''
 glutgestaltbild gr=.62 y=.1 z=.1 k=1.5 ; schein x=0 y=.1 r=.6 kraft=.3 farbe=#ff7a30 hinten=1 ; funken n=22 weit=1 farbe=#ffb060''', pal=DS)
k(D + 'deckung', 'gewebe', 'tief', (0, .2), '''
 schwinge x=-1.0 y=-.12 z=.2 gr=1.35 rz=-14 ; figur name=Heilerin aktion=Crouch_Idle_Loop x=.16 y=-.92 z=.5 gr=.78 ; boden mat=@stein:#4a3a42 y=-.86 ; schein x=.15 y=-.4 r=.4 kraft=.3 farbe=#ff9a50 ; funken n=8 weit=1 farbe=#ffb060''', pal=DS)
k(D + 'schrei', 'sturm', 'strahlen', (.4, .2), '''
 glutkopf x=-.32 y=-.04 z=.1 maul=34 gr=.8 rz=10 ; schreibogen ; funken n=10 weit=1 farbe=#ffb080''', pal=DA)
MOTIVE['schreibogen'] = lambda: leer([lege(reif(r, .034, S.glut('#ffe0d0', 2.2), zu=math.radians(62), ab=math.radians(-28)), .1, .08, .2) for r in (.38, .56, .74)])
k(D + 'alt', 'feuer', 'tief', (0, 0), '''
 altauge ; schein r=.5 kraft=.3 farbe=#ff9a30 ; funken n=8 weit=1 farbe=#ffb060''', pal=DS)
MOTIVE['altauge'] = lambda: leer([lege([auge('#ffa020', 1., .5, basalt(3.), .66)], 0, 0, .3, gr=1.55, rz=-8)] + [lege([schuppe(.3)], x, y, 0, rz=r) for x, y, r in ((-.75, .78, 20), (-.25, .92, 6), (.25, .92, -6), (.75, .78, -20), (-.75, -.72, 160), (-.25, -.88, 174), (.25, -.88, 186), (.75, -.72, 200), (-1.02, .3, 60), (1.02, .3, -60), (-1.02, -.3, 110), (1.02, -.3, 250))])
k(D + 'winde', 'licht', 'strahlen', (0, .1), '''
 winde y=-.04 gr=1.02 z=0 rx=8 ; schein x=.08 y=-.5 r=.2 kraft=1.3 kreuz=1.4 farbe=#ffd090 ; funken n=18 m=.1,-.5 weit=.7 zug=.06 farbe=#ffc070''', pal=DS)
k(D + 'glied', 'licht', 'zug:35', (.2, .1), '''
 schweif pts=-1.15,-.8,-.2|-.5,-.36,-.1|.1,.05,0 breite=.6 mitte=1 farbe=feuer kraft=2.4 ; kettenglied x=.14 y=.1 z=.2 rz=-52 gr=1.05 ; funken n=14 m=-.3,-.2 weit=.9 zug=.05 richtung=215 farbe=#ffc070''', pal=DS)
k(D + 'gestalt', 'feuer', 'strahlen', (0, .2), '''
 schwingenglut y=.1 z=-.2 gr=.74 ; gast name=Krieger aktion=Idle_Torch_Loop y=-.96 z=.2 gr=.94 saum=#ffb060 kraft=3.4 ; schein x=0 y=.2 r=.5 kraft=.4 hinten=1 farbe=#ff8a40 ; funken n=20 weit=1 farbe=#ffc070''', pal=DS)
MOTIVE['schwingenglut'] = lambda: MOTIVE['schwingenpaar'](glutstoff(2.2), S.glut('#ff4a10', 1.1, '#ffa040'))
k(D + 'schwur', 'dunkel', 'strahlen', (0, .2), '''
 hand pose=offen aermel=@metall:#5c4a54:.3 x=-.02 y=-.98 z=.2 gr=1.2 ; seilenden ; schein x=0 y=.5 r=.26 kraft=.9 farbe=#ffd0a0 ; funken n=12 m=0,.4 weit=.8 farbe=#ffc090''', pal=DA)
MOTIVE['seilenden'] = lambda: leer([seil([(s * 1.15, .5, .1), (s * .7, .72, .15), (s * .34, .52, .2), (s * .22, .66, .25)], .075, '#d8b088', .15) for s in (-1, 1)] + [rohr([(s * .22, .66, .25), (s * (.08 + .05 * i), .74 + .05 * i, .28)], [.03, .004], S.tuch('#e8c8a0'), fein=2, seg=6) for s in (-1, 1) for i in (0, 1, 2)])
