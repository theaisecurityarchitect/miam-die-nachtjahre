"""Nachtschuldner, Waldrufer, Nebelrufer, Schwurhüter: 80 Fähigkeiten."""
from symbol_dinge import *
from symbol_dinge import _rumpf
from symbol_koennen2 import k, GIFT, BLUT, ROT, SAAT
SCHULD = ('#06050f', '#33307a', '#d6d0ff', '#e0b060'); PAPIER = ('#0e0a16', '#5a4a6e', '#f0e4c8', '#a080ff'); SCHWARZ = ('#0a0418', '#5a1f8c', '#d8a8ff', '#ff9a50'); ROSTIG = ('#120a08', '#7a4a2a', '#ffc89a', '#9ad0c0'); HELL = ('#1a1428', '#a88848', '#fff4d0', '#9a8aff')
WALD = ('#081006', '#4a6a24', '#e4f0a0', '#ffb860'); MOOR = ('#0c0f08', '#6a5a2c', '#ffe0a0', '#a0d870'); LUFT = ('#081218', '#3a6a7c', '#d8f4ff', '#ffc070'); WINTER = ('#0a1626', '#4a86b4', '#eef8ff', '#c8a070'); MONDL = ('#060a1c', '#3a4a90', '#f0ecd8', '#9ac0ff')
NEBEL = ('#07121a', '#386a7c', '#d4f0f4', '#ffc070'); HOLZ = ('#0e0f12', '#5a6460', '#ecdcb8', '#7ad0d8'); NAMEN = ('#06161a', '#2a7a78', '#c8fff0', '#ffd090'); RUHE = ('#0a1424', '#4a7494', '#fff0c8', '#8ad8ff')
EID = ('#100f22', '#8a7040', '#fff2c8', '#7aa8ff'); LAGER = ('#140a10', '#a04a1c', '#ffd890', '#7a9aff'); GNADE = ('#08161a', '#3a8a7a', '#f4ffe8', '#ffc880'); BANN = ('#0c0818', '#4c3a86', '#e8d8ff', '#ffcf70')
N, W, B, L = 'nachtbund_', 'waldrufer_', 'nebelrufer_', 'lichtschwur_'
# ================================================================== Nachtschuldner
k(N + 'gast', 'dunkel', 'nacht', (0, .1), '''
 gast y=-.98 z=.1 gr=1.08 saum=#a080ff kraft=3.4 ; welle r=.75 breite=.3 y=-.9 kipp=76 kraft=3 ; schein x=0 y=.1 r=.65 kraft=.5 hinten=1 ; stern r=.06 n=6 streu=.28,.5,.05 z=.55 y=-.1 mat=@glut:#f0ecff:4 zacken=4 innen=.3 dicke=.02 ; funken n=40 weit=1. richtung=90 zug=.03''', pal=SCHULD)
k(N + 'tausch', 'dunkel', 'tief', (0, 0), '''
 figur name=Magier aktion=Sword_Dash x=-.42 y=-.92 z=.3 gr=1.04 ry=60 ; gast aktion=Sword_Dash x=.42 y=-.92 z=.1 gr=1.04 saum=#a080ff kraft=4 ; schweif pts=-.7,.35,.5|-.2,.95,.2|.35,.8,.0|.72,.35,0 breite=.24 farbe=dunkel kraft=4 mitte=1 ; schweif pts=.7,-.7,.5|.2,-1.0,.7|-.35,-.92,.6|-.72,-.55,.4 breite=.24 farbe=dunkel kraft=4 mitte=1 keim=4 ; funken n=40 weit=1''', pal=SCHULD)
k(N + 'spaet', 'dunkel', 'zug:0', (.3, 0), '''
 gast name=Magier aktion=Sprint_Loop x=-.4 y=-.9 z=-.1 ry=80 gr=1. saum=#a080ff kraft=5 ; figur name=Magier aktion=Sprint_Loop x=.42 y=-.9 z=.3 ry=80 gr=1. ; schweif pts=-1.1,.2,-.2|-.4,.25,-.1|.3,.2,0 breite=.16 kraft=3 mitte=1 ; schweif pts=-1.1,-.3,-.2|-.4,-.25,-.1|.3,-.3,0 breite=.16 kraft=3 mitte=1 keim=3 ; funken n=40 weit=1 zug=.08 richtung=0''', pal=SCHULD)
k(N + 'langenacht', 'dunkel', 'nacht', (0, .5), '''
 nachtkuppel y=-.5 ; huegel mat=@stein:#2c2a48 y=-1.2 z=1. ; sternhimmel r=.66 n=30 y=.0 z=1.1 ; baum h=.5 x=-.3 y=-.62 z=1.2 krone=@schatten:#05040c:#6a60c0:1. mat=@schatten:#05040c:#6a60c0:1. keim=3 blatt=.05 ; baum h=.42 x=.32 y=-.62 z=1.2 krone=@schatten:#05040c:#6a60c0:1. mat=@schatten:#05040c:#6a60c0:1. keim=6 blatt=.05 ; schweif pts=-.6,-.2,1.05|-.1,.1,1.1|.5,.42,1.05 breite=.24 mitte=1 kraft=.9 ; schein x=0 y=-.6 r=.7 kraft=.6 hinten=1 ; schein x=.2 y=.4 r=.05 kraft=1.4 kreuz=1.6 ; schein x=-.35 y=.1 r=.04 kraft=1.2 kreuz=1.2 ; funken n=30 m=0,.3 weit=.9''', pal=SCHULD)
MOTIVE['nachtkuppel'] = lambda r=1.: leer([kugel(r, S.schatten('#04030e', '#8a80ff', 3.4, .35), 4)])
k(N + 'mahnung', 'dunkel', 'tief', (0, .1), '''
 buch rx=-34 ry=0 y=-.12 z=.1 gr=1.12 leucht=@glut:#6a30d8:2.4:#a070ff ; schein x=0 y=.05 r=.5 kraft=.5 ; rauch m=0,.6 weit=.5 dicht=.5 ; funken n=60 m=0,.2 weit=.8 richtung=90 zug=.05''', pal=PAPIER)
k(N + 'strich', 'dunkel', 'zug:28', (.1, 0), '''
 kreidestrich ; stueck_kreide x=.74 y=.52 z=.4 rz=-50 ; funken n=70 m=.6,.38 weit=.8 zug=.03 farbe=#fff8e8 ; schein x=.6 y=.36 r=.2 kraft=.7''', pal=SCHULD)
MOTIVE['kreidestrich'] = lambda: leer([rohr([(x, -.62, .0), (x + .03, .0, .03), (x - .02, .58, 0)], [.05, .065, .045], S._kreide(), seg=8) for x in (-.62, -.3, .02, .34)] + [rohr([(-.92, -.52, .1), (-.1, -.05, .14), (.66, .42, .1)], [.03, .085, .06], S.glut('#c8b8ff', 3), seg=8)])
MOTIVE['stueck_kreide'] = lambda: leer([rohr([(0, -.1, 0), (0, .42, 0)], [.085, .1], S._kreide(), seg=9, fein=2, glatt=False)])
S._kreide = S.stoff(lambda: S._bsdf(mix(rausch(16, 4).glatt(.35, .6) * .5, '#f4f0e4', '#9a90a8'), 0, .95, .1, bump=rausch(20, 4), bumpkraft=.6, kante=.2, leucht='#d8d0f0', leuchtkraft=.25))
k(N + 'erbe', 'dunkel', 'tief', (0, 0), '''
 glieder p=-.72,.52,.1|-.2,.28,.3|.62,.3,.1 weit=.2 d=.05 m=@metall:#9a90c8:.24 ; glieder p=.62,.3,.1|.35,-.2,.3|-.2,-.62,.1 weit=.2 d=.05 m=@metall:#9a90c8:.24 ; muenze r=.32 x=-.66 y=.56 z=.25 ry=18 ; muenze r=.32 x=.66 y=.3 z=.25 ry=-18 ; muenze r=.32 x=-.24 y=-.62 z=.25 ry=10 ; schein x=-.66 y=.56 r=.3 kraft=.4 farbe=#ffc860 ; schein x=.66 y=.3 r=.3 kraft=.5 farbe=#b090ff ; schein x=-.24 y=-.62 r=.3 kraft=.5 farbe=#b090ff ; funken n=40 weit=1''', pal=SCHULD)
k(N + 'faellig', 'dunkel', 'strahlen', (0, .1), '''
 hand pose=offen aermel=@tuch:#1a1430 y=-1.0 z=.2 gr=1.12 ; muenze r=.15 n=9 kranz=.78 y=.12 z=.3 spiel=.2 ; schweif pts=-.8,.9,0|-.4,.6,.2|0,.1,.5 breite=.16 mitte=1 kraft=3 ; schweif pts=.8,.9,0|.4,.6,.2|0,.1,.5 breite=.16 mitte=1 kraft=3 ; schein x=0 y=-.22 r=.24 kraft=1.6 kreuz=1 ; funken n=80 m=0,.1 weit=1 zug=.07''', pal=SCHULD)
k(N + 'salz', 'erde', 'zug:35', (.3, .2), '''
 salz r=.3 x=.2 y=.2 z=.4 rx=30 ry=36 rz=12 ; salz r=.16 x=-.12 y=.12 z=.2 rx=20 ry=60 rz=40 ; salz r=.12 x=.08 y=-.26 z=.2 rx=50 ry=20 rz=10 ; salz r=.09 x=-.45 y=-.16 z=.1 rx=20 ry=30 rz=60 ; salz r=.07 x=-.3 y=-.52 z=.1 rx=60 ry=30 rz=20 ; schweif pts=-1.1,-.9,-.3|-.4,-.35,-.1|.3,.26,0 breite=.5 mitte=1 farbe=erde kraft=2.4 ; schein x=.34 y=.3 r=.3 kraft=.5 ; funken n=120 m=0,0 weit=1.1 farbe=#fff8ec zug=.0''', pal=ROSTIG)
k(N + 'wurm', 'erde', 'boden', (0, .2), '''
 boden mat=@stein:#5a4030 y=-.62 ; planke l=2.2 b=.3 rz=90 rx=0 y=-.38 z=.1 farbe=#7a5a3c ; wurm pts=-.6,-.55,.1|-.62,.3,.4|-.1,.62,.5|.2,.1,.6|.62,.2,.7 d=.17 farbe=#d8a888 ; wurm pts=.55,-.7,.2|.62,-.2,.3|.86,.02,.4 d=.1 farbe=#c89878 ; funken n=40 m=0,-.4 weit=.9 zug=.03''', pal=ROSTIG)
k(N + 'frist', 'dunkel', 'strahlen', (0, 0), '''
 sanduhr gr=1.05 rz=12 sand=#c8a0ff stand=.3 rahmen=@metall:#d8b060:.24 z=.2 ; reif r=.95 d=.014 mat=@glut:#b090ff:3 ; stern r=.09 n=7 kranz=.95 mat=@glut:#e8dcff:4 zacken=4 innen=.35 dicke=.04 ; schein x=0 y=0 r=.3 kraft=.5 ; funken n=40 weit=1''', pal=SCHULD)
k(N + 'hafen', 'erde', 'wirbel', (0, -.05), '''
 strudel r=1.15 arme=5 windung=.75 breite=.4 farbe=erde kraft=1. z=-.3 ; ankerrost gr=.95 rz=22 z=.35 ; salz r=.09 n=7 kranz=.85 wirr=20 spiel=.4 z=.3 ; funken n=80 weit=1.1 zug=.05 farbe=#ffd8b0''', pal=ROSTIG)
MOTIVE['ankerrost'] = lambda: leer([rohr([(0, .62, 0), (0, -.62, 0)], [.06, .085], S._rost2(), fein=3), rohr([(-.62, -.2, 0), (-.45, -.55, 0), (0, -.72, 0), (.45, -.55, 0), (.62, -.2, 0)], [.03, .085, .1, .085, .03], S._rost2()), lege(reif(.15, .045, S._rost2()), 0, .78), rohr([(-.32, .45, 0), (.32, .45, 0)], .05, S._rost2(), fein=2)] + [lege(klinge(.3, lambda q: .15 * (1 - q), .06, S._rost2(), n=6), s * .57, -.3, 0, rz=-s * 14) for s in (-1, 1)])
S._rost2 = S.stoff(lambda: S._bsdf(mix(rausch(4, 7, .3).glatt(.4, .6), '#6a5a50', '#9a3a10'), .5, .55, bump=rausch(12, 6), bumpkraft=.6, kante=.5))
k(N + 'docht', 'feuer', 'strahlen', (0, .1), '''
 nachtflamme l=1.7 b=.5 y=-.82 z=.1 kraft=5 saum=#c078ff ; schein x=0 y=-.1 r=.85 kraft=.8 farbe=#8a40d8 hinten=1 ; funken n=60 m=0,.2 weit=.95 richtung=90 zug=.05''', pal=SCHWARZ)
k(N + 'kerzen', 'feuer', 'boden', (0, .1), '''
 boden mat=@stein:#2a2038 y=-.82 ; dunkelkerze h=.85 r=.16 flamme=.72 y=-.8 z=.3 ; dunkelkerze h=.5 r=.15 flamme=.62 x=-.58 y=-.8 z=.4 ; dunkelkerze h=.6 r=.15 flamme=.62 x=.58 y=-.8 z=.4 ; schein x=0 y=.4 r=.4 kraft=.5 farbe=#8a40d8 hinten=1 ; schein x=-.58 y=.05 r=.3 kraft=.5 farbe=#8a40d8 hinten=1 ; schein x=.58 y=.15 r=.3 kraft=.5 farbe=#8a40d8 hinten=1 ; funken n=40 m=0,.3 weit=.9 richtung=90 zug=.03''', pal=SCHWARZ)
k(N + 'lampe', 'dunkel', 'strahlen', (0, .0), '''
 gegenlampe gr=1.06 y=-.08 z=.2 ; strudel r=1.2 arme=6 windung=.35 breite=.26 kraft=3 z=-.3 ; schein x=0 y=-.08 r=.5 kraft=.6 hinten=1 ; funken n=70 weit=1.1 zug=.09''', pal=SCHULD)
MOTIVE['gegenlampe'] = lambda: leer([lege(drehen([(0, 0), (.38, 0), (.42, .06), (.3, .14), (0, .14)], metall(SILBER, .2)), 0, -.72), lege(drehen([(.3, 0), (.42, .06), (.34, .14), (.14, .3), (.04, .4), (0, .42)], metall(SILBER, .2)), 0, .44), lege(reif(.11, .025, metall(SILBER, .2), n=28), 0, .96), kugel(.36, S.schatten('#010103', '#c0a0ff', 6, .4), 4)] + [rohr([(math.sin(w) * .32, -.58, math.cos(w) * .32), (math.sin(w) * .48, -.05, math.cos(w) * .48), (math.sin(w) * .33, .48, math.cos(w) * .33)], .026, metall(SILBER, .2), seg=8) for w in (TAU * i / 6 + .5 for i in range(6))])
k(N + 'asche', 'feuer', 'nacht', (0, .1), '''
 boden mat=@stein:#2a2230 y=-.8 ; nachtflamme l=.8 b=.26 x=-.55 y=-.86 z=.4 ; nachtflamme l=1.0 b=.3 x=.08 y=-.9 z=.5 ; nachtflamme l=.7 b=.24 x=.64 y=-.86 z=.4 ; flocke r=.2 d=.022 n=5 streu=.75,.28,.1 y=.52 z=.2 mat=@metall:#b8a8c8:.4 wirr=30 spiel=.4 ; funken n=110 m=0,.3 weit=1.1 farbe=#d8c8e0 gr=1.5 ; schein x=0 y=-.5 r=.7 kraft=.5 farbe=#8a40d8 hinten=1''', pal=SCHWARZ)
k(N + 'stunde', 'licht', 'strahlen', (0, 0), '''
 stundenrad gr=1.05 z=.1 ; schein x=0 y=0 r=.35 kraft=1.2 kreuz=1.4 ; funken n=70 weit=1.1 zug=.05''', pal=HELL)
MOTIVE['stundenrad'] = lambda: leer([reif(.72, .06, metall(GOLD, .2)), reif(.6, .02, S.glut('#fff0c0', 3))] + [lege([lege(klinge(.2 if i % 3 else .32, blattbreite(.05 if i % 3 else .08, .4), .05, metall(GOLD, .2), n=10), 0, .74)], rz=30 * i) for i in range(12)] + [nach([klinge(.52, blattbreite(.07, .3), .05, S.glut('#fff6d8', 3), n=12)], (0, 0, .1), (0, 1, .1)), nach([klinge(.38, blattbreite(.08, .3), .05, S.glut('#fff6d8', 3), n=12)], (0, 0, .14), (1, -.45, .14)), kugel(.09, metall(GOLD), 3)])
k(N + 'hand', 'dunkel', 'strahlen', (0, .2), '''
 hand pose=offen mat=@schatten:#07040f:#a080ff:4 y=-.95 z=.3 gr=1.5 rz=-6 ; tropfen r=.1 mat=@blut x=.12 y=-.32 z=.75 ; schein x=.05 y=-.25 r=.24 kraft=.8 farbe=#ff4050 ; funken n=70 m=0,0 weit=1 zug=.06''', pal=SCHULD)
k(N + 'zins', 'dunkel', 'tief', (0, .1), '''
 stapel x=-.52 y=-.8 z=.2 h=3 ; stapel x=.0 y=-.8 z=.3 h=6 ; stapel x=.52 y=-.8 z=.2 h=10 ; schweif pts=-.85,-.05,.3|-.2,.2,.4|.35,.75,.3|.8,1.0,.2 breite=.18 mitte=1 kraft=4 ; schein x=.52 y=.45 r=.26 kraft=.9 kreuz=.8 ; funken n=50 m=0,.1 weit=1 richtung=60 zug=.04''', pal=SCHULD)
MOTIVE['stapel'] = lambda h=5: leer([lege([muenze(.25, metall(GOLD if i % 2 else SILBER, .22))], .02 * (-1) ** i, .06 + i * .115, 0, rx=-76, ry=0) for i in range(h)])
k(N + 'quitt', 'licht', 'strahlen', (0, .1), '''
 glieder p=-1.1,-.1,.1|-.6,-.05,.2|-.22,.05,.2 weit=.26 d=.07 m=@metall:#a8a0c0:.24 ; glieder p=1.1,-.1,.1|.6,-.05,.2|.22,.05,.2 weit=.26 d=.07 m=@metall:#a8a0c0:.24 ; welle r=.72 breite=.3 kipp=0 kraft=4 farbe=licht ; schein x=0 y=.02 r=.3 kraft=2.2 kreuz=2 ; funken n=120 m=0,0 weit=1.1 zug=.09''', pal=HELL)
# ================================================================== Waldrufer
k(W + 'pranke', 'erde', 'zug:-50', (0, 0), '''
 prankenhieb ; funken n=80 m=-.1,-.1 weit=1 zug=.07 richtung=-125 ; schein x=0 y=0 r=.5 kraft=.4''', pal=MOOR)
def _hiebe():
    t = []
    for i in range(4): x = -.5 + i * .34; t.append(band([(x + .42, .82 - .06 * i, .2), (x + .12, .1, .5), (x - .28, -.86 + .08 * i, .2)], .2, S.schliere(FEUER, 5., 5, i * 2., rand='mitte'))); t.append(rohr([(x + .4, .8 - .06 * i, .25), (x + .12, .1, .55), (x - .26, -.82 + .08 * i, .25)], [.004, .042, .004], S.glut('#ffd890', 5)))
    return leer(t)
MOTIVE['prankenhieb'] = lambda: leer([_hiebe(), lege([pranke()], .3, .34, -.1, rz=-24, gr=1.0)])
@motiv
def pranke(fell='#6a4a2e', kralle='#f0e0c0'):
    """Bärentatze von vorn, Krallen nach unten."""
    m = S.tuch(fell); b = S.leder('#2a1c14'); t = [kugel(.46, m, 4, form=lambda c: V((c.x * 1.1, c.y * .9, c.z * .5))), rohr([(0, .2, -.1), (.06, 1.1, -.3)], [.36, .42], m, seg=20, fein=4), lege(kugel(.24, b, 3, form=lambda c: V((c.x * 1.25, c.y * .8, c.z * .4))), 0, .02, .2)]
    for i, x in enumerate((-.36, -.13, .13, .36)): y = -.32 + .1 * abs(i - 1.5) ** 1.5; t += [lege(kugel(.15, m, 3), x, y, .08), lege(kugel(.085, b, 3, form=lambda c: V((c.x, c.y, c.z * .5))), x, y - .02, .2), rohr([(x, y - .08, .1), (x * 1.08, y - .26, .2), (x * 1.05, y - .42, .12)], [.055, .042, .002], S.stein(kralle), seg=9)]
    return leer(t)
k(W + 'ranke', 'gewebe', 'zug:20', (.3, .1), '''
 boden mat=@tuch:#4a5a28 y=-.86 ; gefesselt x=.0 y=.06 z=.2 gr=1.0 ; schein x=0 y=.1 r=.8 kraft=.4 hinten=1 ; funken n=14 weit=1''', pal=WALD)
def _gefesselt():
    w = holz('#6a4424'); t = [stiefel(leder('#d0a878'), hoch=.8, paar=0, ranken=0)]
    for i, (y, r) in enumerate(((-.42, .36), (.02, .33), (.44, .35))): t.append(rohr([(-.12 + math.sin(a) * r, y + .11 * a / math.pi, math.cos(a) * r * .95 + .03) for a in (-2. + 4. * j / 24 for j in range(25))], lambda q: .115 * (1 - .35 * q), w, roh=True, seg=9))
    t += [rohr([(-1., -.95, .3), (-.75, -.6, .4), (-.45, -.55, .35), (-.4, -.3, .1)], [.11, .09, .08, .06], w, seg=9), rohr([(.95, -.95, .3), (.6, -.55, .4), (.25, -.62, .4), (.15, -.4, .2)], [.1, .085, .07, .05], w, seg=9), rohr([(.18, .2, .2), (.3, .55, .3), (.12, .85, .3), (.25, 1.0, .25)], [.06, .05, .03, .004], w, seg=8)]
    b = S.tuch('#8fc050'); t += [lege(klinge(.26, blattbreite(.075, .4), .02, b, n=8), x, y, .42, rz=r) for x, y, r in ((.24, .5, -60), (.16, .8, 50), (-.44, -.5, 70), (.5, -.55, -50), (-.42, .15, 60), (.22, -.1, -70))]; return leer(t)
MOTIVE['gefesselt'] = _gefesselt
k(W + 'eule', 'licht', 'nacht', (.1, .2), '''
 mond r=.42 x=.48 y=.5 z=-.6 ; tier art=Eule haltung=flug neig=42 kipp=-10 gr=1.28 x=-.05 y=-.1 z=.3 hell=1.1 saumkraft=.8 ; schweif pts=-1.0,-.75,0|-.4,-.85,.1|.4,-.6,.1|.9,-.1,0 breite=.16 mitte=1 kraft=3 farbe=licht ; funken n=40 weit=1''', pal=MONDL)
k(W + 'baer', 'erde', 'strahlen', (0, .1), '''
 tier art=Baer kopf=1 haltung=knurr dreh=58 gr=1.05 x=.0 y=-.02 z=.1 hell=.95 licht=1.2 farbton=#d8a070 ; schein x=0 y=0 r=.8 kraft=.35 hinten=1 ; funken n=40 weit=1.05''', pal=MOOR)
k(W + 'hirsch', 'sturm', 'strahlen', (0, .4), '''
 tier art=Hirsch kopf=1 dreh=24 gr=1.22 y=.02 z=.1 hell=.9 farbton=#e8b080 saumkraft=.7 ; schein x=0 y=.45 r=.6 kraft=.6 hinten=1 ; funken n=60 m=0,.3 weit=1 farbe=#ffe8a0''', pal=LUFT)
k(W + 'keiler', 'erde', 'zug:0', (.4, 0), '''
 tier art=Keiler haltung=lauf dreh=62 gr=1.08 y=.04 z=.3 hell=1.15 licht=2.5 farbton=#d8a888 saumkraft=.8 ; boden mat=@stein:#5a4028 y=-.8 ; schweif pts=-1.1,-.55,.2|-.5,-.5,.4|.2,-.62,.5 breite=.4 farbe=erde kraft=2.6 mitte=1 ; fels r=.1 n=9 streu=.7,.14,.2 y=-.66 z=.5 mat=@stein:#7a5a3c spiel=.5 wirr=90 ; funken n=60 m=-.5,-.55 weit=.6 zug=.05 richtung=160''', pal=MOOR)
k(W + 'altbaer', 'erde', 'nacht', (0, .2), '''
 tier art=Baer haltung=auf dreh=8 gr=1.12 y=-.02 z=.1 hell=.8 farbton=#c8a080 saumkraft=.9 ; boden mat=@stein:#4a4030 y=-.86 riss=#ffb040 ; welle r=.9 breite=.4 y=-.78 kipp=76 farbe=erde kraft=3 ; fels r=.11 n=8 streu=.85,.18,.2 y=-.55 z=.6 mat=@stein:#7a6a50 spiel=.5 wirr=90 ; schein x=0 y=.1 r=.9 kraft=.5 hinten=1 ; funken n=60 m=0,-.4 weit=1 richtung=90 zug=.05''', pal=MOOR)
k(W + 'faehrte', 'sturm', 'zug:20', (.2, .1), '''
 tier art=Wolf haltung=sprung dreh=78 kipp=14 gr=1.0 x=.04 y=.22 z=.3 hell=.7 mat=@schatten:#0a1a24:#a8f0ff:4 ; schweif pts=-1.1,-.75,-.1|-.6,.1,0|.2,.45,.1 breite=.4 kraft=3 farbe=eis mitte=1 ; pfotenspur ; funken n=60 weit=1 zug=.07 richtung=20''', pal=LUFT)
MOTIVE['pfotenspur'] = lambda: leer([lege([kugel(.085, S.glut('#c8f4ff', 2.4), 2, form=lambda c: V((c.x * 1.2, c.y, c.z * .3)))] + [lege(kugel(.036, S.glut('#c8f4ff', 2.4), 2), dx, dy) for dx, dy in ((-.1, .08), (-.035, .13), (.035, .13), (.1, .08))], x, y, .6, rz=-60, gr=1.15) for x, y in ((-.75, -.72), (-.3, -.52), (.2, -.72), (.66, -.5))])
k(W + 'wolf', 'sturm', 'strahlen', (0, .1), '''
 tier art=Wolf kopf=1 haltung=knurr dreh=56 gr=1.06 y=-.02 z=.2 licht=2. hell=.95 farbton=#b0c4d8 saumkraft=.6 ; schein x=0 y=0 r=.8 kraft=.4 hinten=1 ; funken n=50 weit=1.05''', pal=LUFT)
k(W + 'abendruf', 'sturm', 'nacht', (.1, .4), '''
 mond r=.62 x=.2 y=.3 z=-1.2 mat=@glut:#ffcf90:1.1:#fff0d0 ; huegel mat=@stein:#141c2c y=-1.15 ; tier art=Wolf haltung=heul dreh=80 gr=1.0 x=-.02 y=-.02 z=.2 mat=@schatten:#0a1018:#ffd8a0:2.4 ; tier art=Wolf haltung=heul dreh=80 gr=.55 x=-.72 y=-.4 z=.3 mat=@schatten:#0a1018:#a8d8ff:2.4 ; tier art=Wolf haltung=heul dreh=-80 gr=.5 x=.78 y=-.42 z=.3 mat=@schatten:#0a1018:#a8d8ff:2.4 ; funken n=30 weit=1''', pal=('#0a1024', '#3a5a8c', '#ffe0b0', '#8ad0ff'))
MOTIVE['huegel'] = lambda mat=None: kugel(1., mat, 4, form=lambda c: V((c.x * 1.6, c.y * .72, c.z * .8)))
k(W + 'dachs', 'licht', 'boden', (0, .2), '''
 huegel mat=@tuch:#5a7a30 y=-1.05 z=-.2 ; bau y=-.06 z=.3 gr=1.35 ; dachskopf y=-.12 z=.6 gr=1.12 ; schein x=0 y=.7 r=.5 kraft=.3 hinten=1 ; funken n=16 m=0,.5 weit=.8''', pal=WALD)
MOTIVE['bau'] = lambda: leer([kugel(.5, S._leucht_schwarz(), 3, form=lambda c: V((c.x * 1.05, c.y, c.z * .3))), reif(.54, .1, S.tuch('#6a4a2a'), flach=1.), reif(.62, .05, holz('#7a5a34'))])
k(W + 'grenze', 'erde', 'boden', (0, .1), '''
 boden mat=@tuch:#4a5a28 y=-.78 ; standstein h=1.35 b=.28 x=-.66 y=-.86 z=.1 rz=5 moos=1 ; standstein h=1.6 b=.3 x=-.02 y=-.8 z=-.2 moos=1 ; standstein h=1.3 b=.28 x=.64 y=-.86 z=.1 rz=-6 moos=1 ; natter pts=-.85,-.78,.7|-.45,-.6,.8|-.1,-.84,.9|.3,-.62,.8|.62,-.76,.8|.8,-.45,.8 d=.07 ; schein x=0 y=.05 r=.7 kraft=.3 ; funken n=30 weit=1''', pal=MOOR)
@motiv
def dachskopf():
    """Dachskopf von vorn: weiß mit zwei schwarzen Streifen über den Augen."""
    w = S.tuch('#f4efe4'); d = S.tuch('#16141a'); g = S.tuch('#8a8680'); f = lambda c: V((c.x * (1.0 + .18 * c.y), c.y * 1.12, c.z * .8)); t = [lege(kugel(.52, g, 4, form=lambda c: V((c.x * 1.2, c.y, c.z * .6))), 0, .08, -.25), kugel(.44, w, 4, form=f), lege(kugel(.21, w, 4, form=lambda c: V((c.x * .95, c.y * .95, c.z * 1.2))), 0, -.3, .26), lege(kugel(.095, d, 3, form=lambda c: V((c.x * 1.25, c.y * .85, c.z))), 0, -.27, .5)]
    def auf(x, y): c = V((x / (1 + .18 * y), y / 1.12, 0)); return V((x, y, max(.02, math.sqrt(max(0, .1936 - c.x ** 2 - c.y ** 2)) * .8) + .005))
    for s in (-1, 1): t += [rohr([auf(s * x, y) for x, y in ((.24, .4), (.22, .26), (.19, .1), (.16, -.06), (.13, -.18))] + [V((s * .1, -.3, .46))], [.05, .1, .105, .09, .06, .015], d, seg=14), lege(kugel(.05, S.glut('#ffd070', 3), 3), *(auf(s * .19, .07) + V((0, 0, .09)))), lege(kugel(.13, d, 3, form=lambda c: V((c.x, c.y, c.z * .5))), s * .42, .4, -.05), lege(kugel(.09, w, 3, form=lambda c: V((c.x, c.y * .7, c.z * .5))), s * .44, .46, .0)]
    return leer(t)
@motiv
def natter(pts, d=.07, farbe='#7a9a4a'):
    p = weich(pts, 16); n = len(p); m = S.leder(farbe); r = (p[-1] - p[-5]).normalized(); return leer([rohr(p, lambda q: d * (min(1, q * 5) ** .7) * (1 if q < .9 else .8), m, roh=True, seg=14), lege(kugel(d * 1.35, m, 3), *p[-1], gr=(.85, 1.3, .7)), nach([rohr([(0, 0, 0), (0, d * 2.6, 0)], .008, S.glut('#ff5a40', 2), seg=5, fein=2)], p[-1] + r * d, p[-1] + r)] + [lege(kugel(d * .24, S.glut('#ffd040', 4), 2), p[-1].x + s * d * .7, p[-1].y + d * .5, p[-1].z + d * .75) for s in (-1, 1)] + [lege(kugel(d * .5, S.glut('#ffd060', .9), 2), p[-6].x + s * d * .7, p[-6].y, p[-6].z + d * .6) for s in (-1, 1)])
k(W + 'wald', 'gewebe', 'strahlen', (0, .2), '''
 boden mat=@tuch:#3a4a22 y=-.82 ; baum h=1.05 x=-.62 y=-.88 z=.1 krone=@tuch:#8fd050 keim=3 blatt=.075 ; baum h=1.55 x=.0 y=-.9 z=-.1 krone=@tuch:#b8e868 keim=5 blatt=.085 ; baum h=1.0 x=.64 y=-.88 z=.1 krone=@tuch:#8fd050 keim=8 blatt=.075 ; schein x=0 y=-.7 r=.5 kraft=.6 ; funken n=80 m=0,-.1 weit=1 richtung=90 zug=.05''', pal=WALD)
k(W + 'kraehen', 'eis', 'wolken', (0, .3), '''
 schein x=0 y=.1 r=.95 kraft=.75 hinten=1 farbe=#b8dcf0 ; tier art=Kraehe haltung=schlag dreh=50 gr=1.18 x=.0 y=.2 z=.3 hell=.7 licht=8. saumkraft=.25 saum=#a8d8ff ; fels r=.15 x=-.55 y=-.55 z=.4 mat=@eis:#4aa0e0:#ffffff ; fels r=.12 x=.02 y=-.72 z=.4 mat=@eis:#4aa0e0:#ffffff ; fels r=.14 x=.58 y=-.5 z=.4 mat=@eis:#4aa0e0:#ffffff ; schweif pts=-.35,.1,.1|-.45,-.2,.2|-.55,-.5,.3 breite=.1 kraft=2.4 mitte=1 ; schweif pts=.22,-.1,.1|.12,-.4,.2|.02,-.68,.3 breite=.1 kraft=2.4 mitte=1 ; schweif pts=.78,.1,.1|.68,-.2,.2|.58,-.46,.3 breite=.1 kraft=2.4 mitte=1''', pal=WINTER)
k(W + 'otter', 'eis', 'boden', (0, .3), '''
 schweif pts=-1.2,.75,-.6|-.4,.25,-.2|.3,-.15,.1|1.2,-.85,.5 breite=1.25 kraft=2.2 mitte=1 farbe=eis ; tier art=Otter haltung=lauf dreh=66 kipp=-22 gr=.66 x=-.58 y=.66 z=.3 hell=1.1 licht=.6 farbton=#d89a68 saumkraft=.5 ; tier art=Otter haltung=lauf dreh=66 kipp=-22 gr=.68 x=-.2 y=.14 z=.5 hell=1.1 licht=.6 farbton=#d89a68 saumkraft=.5 ; tier art=Otter haltung=lauf dreh=66 kipp=-22 gr=.7 x=.14 y=-.38 z=.6 hell=1.1 licht=.6 farbton=#d89a68 saumkraft=.5 ; funken n=20 weit=1''', pal=LUFT)
k(W + 'november', 'eis', 'wirbel', (0, 0), '''
 strudel r=1.1 arme=4 windung=.9 breite=.3 kraft=2.4 z=-.1 ; eichenblatt l=.62 n=6 kranz=.68 farbe=#c8702a ader=#ffd890 spiel=.25 wirr=25 z=.3 ; eichenblatt l=.8 farbe=#e0982c ader=#fff0b0 rz=-32 ry=20 z=.5 ; funken n=60 weit=1.1 zug=.07 farbe=#ffc880''', pal=('#0c1218', '#4a6a74', '#e8f0e8', '#ffb060'))
k(W + 'winter', 'eis', 'nacht', (0, .2), '''
 boden mat=@tuch:#dfeaf4 y=-.76 ; kahlbaum x=.0 y=-.85 z=.0 ; flocke r=.34 d=.03 x=-.6 y=.5 z=.3 mat=@eis:#3a90d8:#ffffff:1:.6 ; flocke r=.25 d=.026 x=.68 y=.62 z=.3 mat=@eis:#3a90d8:#ffffff:1:.6 ; flocke r=.2 d=.022 x=.7 y=-.1 z=.4 mat=@eis:#3a90d8:#ffffff:1:.6 ; schein x=0 y=-.6 r=.7 kraft=.3 ; funken n=140 weit=1.2 farbe=#ffffff gr=1.6''', pal=WINTER)
MOTIVE['kahlbaum'] = lambda: baum(1.6, S._bsdf_wachs('#4a5668'), S.tuch('#f4faff'), 4, 1.1, 5, .055)
k(W + 'springflut', 'dunkel', 'nacht', (0, .5), '''
 mond r=.5 x=0 y=.48 z=-.5 ; flutberg ; schein x=0 y=.45 r=.6 kraft=.5 hinten=1 ; tropfen r=.05 n=9 streu=.7,.25,.1 y=.1 z=.7 mat=@edelstein:#6a8ae8:#ffffff:.7 ; funken n=70 m=0,.1 weit=1 richtung=90 zug=.06''', pal=MONDL)
MOTIVE['flutberg'] = lambda: leer([band([(-1.2, -.75 - .2 * i, .1 * i), (-.55, -.42 - .2 * i, .15 * i), (0, .06 - .22 * i, .2 * i), (.55, -.42 - .2 * i, .15 * i), (1.2, -.75 - .2 * i, .1 * i)], .34, S.schliere(farbfeuer('eis'), 2.4, 5, i * 3., kopf=.4, rand='mitte'), fein=14) for i in range(4)])
k(W + 'mondwechsel', 'dunkel', 'nacht', (0, 0), '''
 mondhaelften gr=1.0 ; schweif pts=-.9,-.2,.2|-.5,-.9,.3|.3,-1.0,.3|.9,-.4,.2 breite=.18 mitte=1 farbe=licht kraft=3 ; schweif pts=.9,.2,.2|.5,.9,.3|-.3,1.0,.3|-.9,.4,.2 breite=.18 mitte=1 farbe=dunkel kraft=4 ; schein x=.3 y=0 r=.4 kraft=.4 ; funken n=40 weit=1.1''', pal=MONDL)
def _mondhaelften(r=.66):
    a = lege(mond(r, None), .06, 0); b = lege(kugel(r * 1.0, S.schatten('#0a0820', '#8a7aff', 3, .4), 4), -.42, 0, .32); return leer([a, b])
MOTIVE['mondhaelften'] = _mondhaelften
k(W + 'aufgang', 'licht', 'nacht', (0, .1), '''
 mond r=.68 y=.12 z=-.6 mat=@glut:#fff0c8:1.3:#ffffff ; huegel mat=@stein:#141a30 y=-1.2 z=.2 ; baum h=.75 x=-.72 y=-.72 z=.5 krone=@tuch:#0c1424 mat=@holz:#101424 keim=3 blatt=.06 ; baum h=.6 x=.74 y=-.72 z=.5 krone=@tuch:#0c1424 mat=@holz:#101424 keim=6 blatt=.06 ; reif r=.9 d=.012 y=.12 z=-.6 mat=@glut:#dfe8ff:2.4 ; schein x=0 y=.12 r=.7 kraft=.6 ; schein x=0 y=-.42 r=.2 kraft=.7 kreuz=1.6 ; funken n=50 weit=1.1''', pal=MONDL)
# ================================================================== Nebelrufer
k(B + 'splitter', 'erde', 'zug:38', (.3, .2), '''
 planke l=1.7 b=.24 x=.1 y=.06 z=.4 rz=-46 ry=14 farbe=#b89464 ; planke l=.8 b=.12 x=-.42 y=.42 z=.1 rz=-38 farbe=#a07e54 ; planke l=.7 b=.11 x=.36 y=-.5 z=.1 rz=-56 farbe=#a07e54 ; schweif pts=-1.1,-1.0,-.3|-.4,-.4,-.1|.3,.2,0 breite=.44 mitte=1 farbe=eis kraft=2 ; funken n=70 m=.2,.1 weit=1 zug=.04 richtung=40''', pal=HOLZ)
k(B + 'bitte', 'dunkel', 'nacht', (0, .2), '''
 dunstfigur name=Seemann aktion=Idle_Torch_Loop y=-1.0 z=-.1 gr=1.1 ; hand pose=schale aermel=@tuch:#2a4454 x=.72 y=-.98 z=.7 rz=26 gr=.72 ry=180 ; rauch m=0,-.75 weit=1. dicht=.8 vorn=1 farbe=#a8c8d4 ; schein x=0 y=.2 r=.6 kraft=.4 hinten=1 ; funken n=30 weit=1''', pal=NEBEL)
k(B + 'atem', 'eis', 'zug:0', (-.3, .1), '''
 atemkopf ; flammenzug pts=-.22,-.02,.5|.35,.02,.5|1.2,.1,.4 breite=1.0 farbe=eis kraft=2.6 ; rauch m=.6,.05 weit=.75 dicht=.8 vorn=1 farbe=#d8f0f8 ; funken n=80 m=.4,0 weit=.9 zug=.07 richtung=5 farbe=#ffffff''', pal=NEBEL)
MOTIVE['atemkopf'] = lambda: lege([kopf('Seemann')], -.62, .3, .1, ry=84, gr=1.15)
k(B + 'lampe', 'licht', 'nacht', (0, .1), '''
 laterne farbe=#c4f0ff el_metall=@metall:#cfd4de:.2 gr=1.08 y=-.16 z=.2 ; schein x=0 y=-.16 r=.55 kraft=.7 farbe=#6ac8ff ; schein x=0 y=-.2 r=.12 kraft=1.4 kreuz=1.4 farbe=#d8f4ff ; rauch m=0,-.8 weit=.9 dicht=.6 vorn=1 farbe=#8ab0c4 ; funken n=40 weit=1''', pal=('#051424', '#2a6aa4', '#d0f0ff', '#ffc070'))
k(B + 'mannschaft', 'dunkel', 'nacht', (0, .2), '''
 dunstfigur name=Seemann aktion=Idle_Shield_Loop x=0 y=-.98 z=.3 gr=1.08 kraft=3 ; dunstfigur name=Seefrau aktion=Idle_Torch_Loop x=-.55 y=-.9 z=-.1 gr=.95 ; dunstfigur name=Seemann aktion=Sword_Idle x=.55 y=-.9 z=-.1 gr=.95 ; rauch m=0,-.85 weit=1.2 dicht=.9 vorn=1 farbe=#a8c8d4 ; schein x=0 y=.4 r=.8 kraft=.4 hinten=1 ; funken n=30 weit=1''', pal=NEBEL)
k(B + 'geleit', 'dunkel', 'wirbel', (0, 0), '''
 figur name=Seefrau aktion=Walk_Loop y=-.72 z=.1 gr=.82 ; dunstfigur aktion=Walk_Loop n=5 kranz=.0 gr=.01 ; geistkranz ; welle r=.95 breite=.35 y=-.6 kipp=74 kraft=3 farbe=eis ; schein x=0 y=0 r=.5 kraft=.4 ; funken n=40 weit=1''', pal=NEBEL)
MOTIVE['geistkranz'] = lambda: leer([lege([geist('eis', 1.15, .36)], math.cos(w) * .74, .12 + math.sin(w) * .3, math.sin(w) * -.6 + .1, rz=0, gr=.72) for w in (.2, math.pi - .2, 4.0, 5.42)])
k(B + 'tau', 'dunkel', 'zug:0', (.5, 0), '''
 seil pts=-1.1,-.12,.3|-.3,-.02,.4|.4,.0,.4|1.2,.1,.2 d=.11 farbe=#d8bc84 leucht=.12 ; hand pose=faust mat=@schatten:#1c3a50:#c8f0ff:3.4 aermel=@schatten:#1c3a50:#c8f0ff:3 x=-.45 y=-.4 z=.5 rz=-6 ry=180 gr=.92 ; hand pose=faust mat=@schatten:#1c3a50:#c8f0ff:3.4 aermel=@schatten:#1c3a50:#c8f0ff:3 x=.25 y=-.38 z=.5 rz=6 ry=180 gr=.92 ; schweif pts=1.1,.5,0|.3,.55,.1|-.7,.4,.1 breite=.18 mitte=1 kraft=3 farbe=eis ; schweif pts=1.1,.8,0|.3,.8,.1|-.4,.68,.1 breite=.12 mitte=1 kraft=3 farbe=eis ; funken n=50 weit=1 zug=.08 richtung=180''', pal=NEBEL)
k(B + 'rippen', 'erde', 'strahlen', (0, 0), '''
 rippenbrust gr=1.08 z=.1 ; huelle r=1.0 farbe=#a8e0e8 kraft=.9 hart=3 z=-.3 ; funken n=40 weit=1''', pal=HOLZ)
MOTIVE['rippenbrust'] = lambda: leer([rohr([(0, .82, .34), (0, 0, .42), (0, -.82, .3)], [.07, .1, .06], holz('#a88a60'), seg=10)] + [rohr([(0, y, .42), (s * w * .7, y + .1, .34), (s * w, y + .02, .0), (s * w * .8, y - .12, -.3)], [.07, .065, .055, .04], holz('#b8986a'), seg=9) for s in (-1, 1) for y, w in ((.62, .52), (.32, .66), (.0, .72), (-.32, .64), (-.6, .48))] + [lege(kugel(.036, metall(SILBER), 2), s * .1, y, .5) for s in (-1, 1) for y in (.62, .32, 0, -.32, -.6)] + [lege(kugel(.2, S.glut('#9ae8f0', 2.4), 3), 0, .12, .05)])
k(B + 'kiel', 'erde', 'boden', (.1, .1), '''
 boden mat=@stein:#5a5650 y=-.7 riss=#8ae0e8 ; kielbug x=.2 y=-.62 z=.3 ry=-34 gr=.88 ; fels r=.14 n=10 streu=.85,.2,.3 y=-.6 z=.7 mat=@stein:#7a7468 spiel=.5 wirr=90 ; schweif pts=-1.1,-.3,.2|-.5,-.45,.6|0,-.75,.9 breite=.3 mitte=1 farbe=eis kraft=2.6 ; schweif pts=1.1,-.3,.2|.7,-.5,.6|.3,-.78,.9 breite=.3 mitte=1 farbe=eis kraft=2.6 ; funken n=70 m=.1,-.5 weit=1 zug=.07''', pal=HOLZ)
def _wrackmast():
    h = holz('#a08a68'); q = random.Random(4); ec = []; n, m = 18, 14
    for j in range(m + 1):
        for i in range(n + 1): u, v = i / n, j / m; ec.append((-.02 + u * .78 * (1 - .15 * v), 1.42 - v * (.95 - .28 * abs(math.sin(u * 9))), .12 * math.sin(u * 3 + v * 2)))
    o = netz_('Fetzen', ec, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n) if not (3 < i < 7 and 5 < j < 9) and not (i in (12, 13) and j > 8)], S.tuch('#b8d4dc')); o.modifiers.new('d', 'SOLIDIFY').thickness = .02
    return leer([rohr([(0, 0, 0), (0, 1.5, 0), (.05, 1.62, 0)], [.06, .045, .01], h, fein=3), rohr([(-.3, 1.36, .02), (.8, 1.48, .02)], .032, h, fein=2), o])
MOTIVE['wrackmast'] = _wrackmast
MOTIVE['wrack'] = lambda: leer([lege([_rumpf(.82, .3, .42, holz('#b08a58'))], ry=16, rx=6), lege([_wrackmast()], -.12, .12, 0, gr=1.02)])
MOTIVE['kielbug'] = lambda: leer([_rumpf_bug()])
def _rumpf_bug():
    h = holz('#a07c50'); n, m = 16, 7; t = []
    for s in (-1, 1):
        for j in range(m):
            a, b = j / m, (j + .88) / m; q = lambda u, v: V((.1 + .28 * v - u * 1.5, v * 1.25 + .1 * (1 - u) * v, s * (.02 + .52 * u ** .6 * (.25 + .75 * v)))); ec = []; [ec.extend((q(i / n, a), q(i / n, b))) for i in range(n + 1)]; o = netz_('Gang', ec, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], h); o.modifiers.new('d', 'SOLIDIFY').thickness = .05; t.append(o)
    return leer(t + [rohr([(-1.4, -.04, 0), (0, -.04, 0), (.18, .3, 0), (.42, 1.3, 0), (.6, 1.62, 0), (.48, 1.78, 0)], [.06, .085, .085, .075, .06, .03], holz('#6a4c30'), seg=10)])
k(B + 'schiff', 'erde', 'nacht', (0, .3), '''
 boden mat=@tuch:#7a7458 y=-.78 ; schein x=0 y=.2 r=.8 kraft=.6 hinten=1 ; wrack x=.0 y=-.72 z=.2 rz=14 gr=1.05 ; rauch m=0,-.8 weit=.8 dicht=.5 vorn=1 farbe=#a8c4cc ; funken n=14 weit=1''', pal=HOLZ)
k(B + 'frage', 'gewebe', 'tief', (0, .1), '''
 schildchen zeichen=0 gr=1.12 y=-.22 z=.3 rz=-5 ; schein x=0 y=-.22 r=.4 kraft=.8 ; schein x=0 y=-.22 r=.08 kraft=1.2 kreuz=1.2 ; reif r=.24 d=.02 y=-.2 z=.5 mat=@glut:#c8fff0:3 ; schweif pts=-.95,-.75,.6|-.3,-.95,.7|.4,-.8,.7|.95,-.9,.6 breite=.2 mitte=1 farbe=gewebe kraft=2 ; funken n=60 weit=1''', pal=NAMEN)
k(B + 'flasche', 'gewebe', 'boden', (0, .2), '''
 flaschenpost rz=-52 gr=1.12 x=.02 y=.06 z=.4 ; schweif pts=-1.1,-.45,.3|-.4,-.3,.5|.3,-.5,.6|1.1,-.35,.4 breite=.4 mitte=1 farbe=eis kraft=2.6 ; schweif pts=-1.1,-.8,.5|-.4,-.65,.7|.3,-.86,.8|1.1,-.7,.6 breite=.4 mitte=1 farbe=eis kraft=2.6 keim=5 ; schein x=0 y=.05 r=.3 kraft=.5 ; funken n=50 weit=1''', pal=NAMEN)
k(B + 'gesicht', 'dunkel', 'wirbel', (0, .1), '''
 nebelgesicht name=Seefrau gr=1.42 y=.36 z=.1 kraft=1.5 ; schein x=-.17 y=.02 r=.08 kraft=1.6 ; schein x=.17 y=.02 r=.08 kraft=1.6 ; rauch m=0,-.7 weit=.9 dicht=.9 vorn=1 farbe=#a8c8d4 ; rauch m=.7,.6 weit=.5 dicht=.7 vorn=1 farbe=#a8c8d4 ; rauch m=-.7,.6 weit=.5 dicht=.7 vorn=1 farbe=#a8c8d4 ; funken n=40 weit=1''', pal=NEBEL)
k(B + 'verlesung', 'gewebe', 'tief', (0, 0), '''
 tafelkette ; schein x=-.55 y=.42 r=.3 kraft=.4 ; schein x=.05 y=.0 r=.3 kraft=.5 ; schein x=.62 y=-.5 r=.3 kraft=.7 ; funken n=60 weit=1 zug=.05 richtung=-40''', pal=NAMEN)
MOTIVE['tafelkette'] = lambda: leer([seil([(-1.0, .95, -.1), (-.55, .66, 0), (.05, .3, .1), (.62, -.18, .1), (1.1, -.5, 0)], .035, '#d8c49a', .1)] + [lege([platte([(-.3, -.16), (.28, -.18), (.32, .15), (-.32, .17)], .08, holz('#b88a56'), .02), lege(reif(.08, .02, metall(SILBER), n=20, seg=6), 0, .19, .04), rohr([(-.2 + .4 * i / 20, .05 * math.sin(i / 20 * TAU * 1.5), .1) for i in range(21)], .024, S.glut('#c8fff0', 3), roh=True, seg=6)], x, y, .15 + .15 * i, rz=-8 + 6 * i, gr=.95 + .22 * i) for i, (x, y) in enumerate(((-.55, .44), (-.02, .04), (.42, -.46)))])
k(B + 'bank', 'eis', 'boden', (0, .3), '''
 laterne farbe=#ffc860 gr=.85 x=.0 y=.2 z=-.2 ; schein x=0 y=.12 r=.5 kraft=.8 farbe=#ffc070 ; schwaden ; rauch m=-.4,-.2 weit=.8 dicht=.7 vorn=1 farbe=#c8dce4 ; rauch m=.5,-.4 weit=.8 dicht=.8 vorn=1 farbe=#c8dce4 ; funken n=30 weit=1''', pal=NEBEL)
MOTIVE['schwaden'] = lambda: leer([band([(-1.2, y, z), (-.4, y + .13, z + .1), (.35, y - .1, z + .1), (1.2, y + .08, z)], .42, S.schliere(farbfeuer('eis'), 1.8, 4, i * 3., kopf=.4, rand='mitte')) for i, (y, z) in enumerate(((-.28, .4), (-.72, .6)))])
k(B + 'verschluckt', 'eis', 'nacht', (0, .1), '''
 dunstfigur name=Seefrau aktion=Walk_Loop y=-.95 z=-.1 gr=1.05 farbe=#0c2230 saum=#e8fbff kraft=2.6 ; strudel r=1.05 arme=4 windung=.8 breite=.42 kraft=1.6 z=.4 ; rauch m=-.35,-.5 weit=.7 dicht=1 vorn=1 farbe=#d0e4ec ; rauch m=.5,.2 weit=.6 dicht=.9 vorn=1 farbe=#d0e4ec ; funken n=30 weit=1''', pal=NEBEL)
k(B + 'windstille', 'eis', 'tief', (0, .2), '''
 kahn_segel y=-.35 z=.1 ; spiegelsee ; reif r=.92 d=.02 mat=@glut:#ffffff:2 ; schein x=0 y=.1 r=.8 kraft=.8 hinten=1 ; rauch m=0,-.3 weit=1 dicht=.4 vorn=1 farbe=#ffffff ; funken n=20 weit=1''', pal=('#1c2c38', '#7a9eb0', '#ffffff', '#ffd8a0'))
MOTIVE['kahn_segel'] = lambda: lege([_rumpf(.62, .2, .22, holz('#8a6238')), lege([segel(.75, .82, '#ffffff')], 0, .42, 0, gr=.85)], ry=18, rx=8)
MOTIVE['spiegelsee'] = lambda: leer([lege(reif(r, .012, S.glut('#e8f8ff', 1.6)), 0, -.42, .1, rx=78) for r in (.72, .9, 1.1)])
k(B + 'boote', 'licht', 'nacht', (0, .1), '''
 boot x=-.42 y=.22 z=-.2 gr=.6 ry=24 rx=16 ; boot x=.5 y=.08 z=.1 gr=.72 ry=-20 rx=16 ; boot x=-.12 y=-.62 z=.6 gr=1.0 ry=16 rx=18 ; seewellen ; schein x=-.42 y=.6 r=.2 kraft=.7 farbe=#ffc060 ; schein x=.5 y=.5 r=.22 kraft=.7 farbe=#ffc060 ; schein x=-.12 y=-.02 r=.28 kraft=.8 farbe=#ffc060 ; funken n=40 m=0,.2 weit=.9 farbe=#ffd890 richtung=90 zug=.02''', pal=RUHE)
MOTIVE['seewellen'] = lambda: leer([band([(-1.2, y, z), (-.5, y + .07, z), (.1, y - .05, z), (.7, y + .06, z), (1.2, y, z)], .2, S.schliere(farbfeuer('eis'), 1.6, 5, i * 2., kopf=.4, rand='mitte')) for i, (y, z) in enumerate(((.12, -.3), (-.08, .0), (-.35, .3), (-.68, .7), (-.92, .9)))])
k(B + 'loslassen', 'licht', 'strahlen', (0, .3), '''
 hand pose=offen aermel=@tuch:#2a4a5c x=-.34 y=-1.0 z=.3 rz=14 gr=.86 ; hand pose=offen links=1 aermel=@tuch:#2a4a5c x=.34 y=-1.0 z=.3 rz=-14 gr=.86 ; geist farbe=licht l=1.0 b=.3 x=0 y=.5 z=.1 gr=.72 ; geist farbe=licht l=1.0 b=.3 x=-.6 y=.42 z=0 gr=.5 rz=14 ; geist farbe=licht l=1.0 b=.3 x=.6 y=.42 z=0 gr=.5 rz=-14 ; schein x=0 y=.2 r=.55 kraft=.7 ; funken n=80 m=0,.2 weit=1 richtung=90 zug=.05''', pal=RUHE)
MOTIVE['lichtstrasse'] = lambda: leer([band([(.1, -1.2, .9), (-.35, -.7, .7), (.3, -.3, .3), (-.08, .05, 0), (0, .36, -.1)], [.95, .62, .34, .16, .03], S.schliere(farbfeuer('licht'), 3.4, 4, 2., kopf=.3, rand='mitte'), fein=16)])
k(B + 'heimweg', 'licht', 'nacht', (0, .35), '''
 lichtstrasse ; seewellen ; boot x=.06 y=-.56 z=1. gr=.9 ry=32 rx=16 ; schein x=0 y=.42 r=.3 kraft=1.5 kreuz=1.6 ; stern r=.2 x=0 y=.42 mat=@glut:#fff4d8:6 zacken=8 innen=.3 dicke=.05 ; funken n=70 m=0,-.2 weit=1 richtung=90 zug=.03''', pal=RUHE)
# ================================================================== Schwurhüter
k(L + 'schlag', 'licht', 'zug:-50', (-.2, -.3), '''
 streitkolben l=1.6 x=-.18 y=-.12 z=.4 rz=128 gr=1.15 leucht=@glut:#ffe8a0:5 ; schweif pts=-1.0,.55,-.1|-.6,.85,0|.1,.75,0|.5,.3,-.1 breite=.01 farbe=licht kraft=1 ; schweif pts=.95,-.2,-.2|.75,.8,-.1|-.05,.85,0|-.5,.25,.2 breite=.5 farbe=licht kraft=3.4 ; schein x=-.42 y=-.5 r=.2 kraft=1. kreuz=1 ; funken n=60 m=-.4,-.45 weit=.9 zug=.07''', pal=EID)
k(L + 'dazwischen', 'licht', 'zug:0', (.3, .1), '''
 figur name=Krieger aktion=Idle_Shield_Loop x=.16 y=-.98 z=.3 gr=1.08 ry=-46 ; gast name=Heilerin aktion=Crouch_Idle_Loop x=.68 y=-.98 z=-.2 gr=.85 saum=#8ab0ff kraft=2 ; schweif pts=-1.1,.1,.0|-.5,.05,.4|-.12,.0,.6 breite=.2 mitte=1 farbe=feuer kraft=5 ; schein x=-.28 y=.0 r=.26 kraft=1.5 kreuz=1.2 ; funken n=80 m=-.3,0 weit=.8 zug=.07''', pal=EID)
k(L + 'feuer', 'feuer', 'nacht', (0, .1), '''
 boden mat=@tuch:#8a7450 y=-.78 ; lagerfeuer l=1.35 b=.36 y=-.62 z=.2 rx=16 gr=1.05 ; welle r=.95 breite=.24 y=-.62 kipp=74 kraft=2.6 farbe=licht ; schein x=0 y=0 r=.6 kraft=.4 farbe=#ffa040 ; funken n=60 m=0,.4 weit=.8 richtung=90 zug=.04''', pal=LAGER)
k(L + 'verband', 'gewebe', 'tief', (0, .1), '''
 verband x=-.05 y=-.12 z=.3 gr=1.08 rz=-16 ; schein x=0 y=-.2 r=.5 kraft=.4 ; funken n=60 weit=1 richtung=90 zug=.03''', pal=GNADE)
k(L + 'tagwerk', 'licht', 'nacht', (0, .3), '''
 streitkolben l=.8 n=7 faecher=150 y=0 gr=.01 ; sieben_schlaege ; boden mat=@stein:#5a5468 y=-.82 riss=#ffe090 ; welle r=.8 breite=.3 y=-.78 kipp=76 farbe=licht kraft=3 ; funken n=80 m=0,-.5 weit=1 zug=.07''', pal=EID)
MOTIVE['sieben_schlaege'] = lambda: leer([lege([streitkolben(1.5, None, S.glut('#ffe8a0', 4))], 0, -.3, .5, rz=180, gr=1.3)] + [band([(x * 1.1, 1.2, -.2), (x, .3 + abs(x) * .4, -.1), (x * .92, -.55 + abs(x) * .3, 0)], .2, S.schliere(farbfeuer('licht'), 3.4, 4, x + 2, rand='mitte')) for x in (-.9, -.62, -.36, .36, .62, .9)])
k(L + 'stein', 'erde', 'strahlen', (0, -.1), '''
 fels r=.78 y=-.62 z=-.1 mat=@stein:#8a7c74:#ffb050:4 form=1.25,.72,.8 ; hand pose=offen aermel=@tuch:#d8ccb0 x=.42 y=.66 z=.6 rz=142 ry=180 gr=1.05 ; schein x=0 y=-.1 r=.5 kraft=.8 farbe=#ffc060 ; funken n=50 m=0,-.1 weit=.9''', pal=LAGER)
k(L + 'reihe', 'licht', 'nacht', (0, .2), '''
 figur name=Krieger aktion=Idle_Shield_Loop x=0 y=-1.0 z=.3 gr=1.06 ; schwurgeist x=-.56 y=-.95 z=.0 ; schwurgeist x=.56 y=-.95 z=.0 ; lichtwand ; schein x=0 y=.2 r=.8 kraft=.5 hinten=1 ; funken n=50 m=0,-.6 weit=1 richtung=90 zug=.05''', pal=EID)
MOTIVE['schwurgeist'] = lambda: figur('Krieger', 'Idle_Shield_Loop', .3, S.schatten('#7a6030', '#fff0b8', 3., .6))
MOTIVE['lichtwand'] = lambda: leer([band([(-1.1, -.86, .6), (0, -.95, .9), (1.1, -.86, .6)], .22, S.schliere(farbfeuer('licht'), 4, 5, 1., kopf=.3, rand='mitte'))])
k(L + 'wort', 'licht', 'strahlen', (0, 0), '''
 schwurring gr=1.0 ; haende gr=.92 y=-.02 z=.3 ; schein x=0 y=0 r=.4 kraft=.5 ; funken n=60 weit=1.05''', pal=EID)
MOTIVE['schwurring'] = lambda: leer([reif(.86, .055, metall(GOLD, .2)), reif(.86, .018, S.glut('#fff0b8', 4)).children and reif(.76, .016, S.glut('#fff0b8', 4)) or reif(.76, .016, S.glut('#fff0b8', 4))])
k(L + 'glocke', 'licht', 'strahlen', (0, -.1), '''
 glocke gr=1.0 y=-.08 z=.3 rz=14 ; schallbogen ; schein x=.1 y=-.7 r=.24 kraft=1.1 kreuz=.8 ; funken n=60 m=0,-.4 weit=1 zug=.05''', pal=EID)
MOTIVE['schallbogen'] = lambda: leer([reif(r, .02, S.glut('#fff0b8', 3.4), zu=math.radians(56), ab=math.radians(a - 28)) for r in (.82, .98, 1.14) for a in (0, 180)])
k(L + 'schwung', 'licht', 'wirbel', (0, 0), '''
 streitkolben l=1.7 x=.42 y=.38 z=.4 rz=-46 gr=1.1 ; hand pose=faust x=-.42 y=-.66 z=.6 rz=-46 gr=.5 ry=180 ; hand pose=faust x=-.14 y=-.38 z=.6 rz=-46 gr=.5 ry=180 ; schweif pts=-.9,-.1,-.1|-.75,.75,-.1|.1,.98,0|.62,.62,.2 breite=.44 farbe=licht kraft=4 ; schweif pts=.75,.1,.1|.85,-.6,0|.2,-.98,0|-.4,-.85,0 breite=.34 farbe=licht kraft=3 ; funken n=60 m=.3,.3 weit=1 zug=.06''', pal=EID)
k(L + 'kreis', 'erde', 'boden', (0, 0), '''
 boden mat=@tuch:#5a4a34 y=-.8 ; offener_kreis ; schein x=0 y=-.15 r=.6 kraft=.6 farbe=#ffc070 ; funken n=50 m=0,-.1 weit=.9 richtung=90 zug=.04''', pal=LAGER)
MOTIVE['offener_kreis'] = lambda: lege([lege(fels(.17, S.stein('#9a8c7c', '#ffb050', 3.), i + 3, 18, (.95, .8, 1.25)), math.sin(w) * .84, math.cos(w) * .84, 0, rz=-math.degrees(w)) for i, w in enumerate(math.radians(212 + i * 296 / 10) for i in range(11))] + [reif(.62, .03, S.glut('#ffd080', 3.4), zu=math.radians(300), ab=math.radians(-60)), reif(.5, .014, S.glut('#ffd080', 3), zu=math.radians(300), ab=math.radians(-60))], 0, -.05, 0, rx=-42, gr=1.08)
k(L + 'morgen', 'licht', 'nacht', (0, .1), '''
 boden mat=@tuch:#5a5240 y=-.78 ; zelt x=.18 y=-.76 z=-.2 gr=1.15 ; figur name=Krieger aktion=Idle_Torch_Loop x=-.62 y=-.96 z=.5 gr=.78 ry=20 ; schein x=.18 y=-.35 r=.4 kraft=.6 farbe=#ffc060 ; schein x=.7 y=.7 r=.06 kraft=1.4 kreuz=1.4 ; funken n=40 weit=1''', pal=LAGER)
k(L + 'sieben', 'feuer', 'nacht', (0, 0), '''
 boden mat=@tuch:#6a5a44 y=-.86 ; sieben_feuer ; schein x=0 y=-.1 r=.8 kraft=.35 farbe=#ff9a40 ; funken n=70 m=0,.1 weit=1 richtung=90 zug=.04''', pal=LAGER)
MOTIVE['sieben_feuer'] = lambda: leer([lege([lagerfeuer(1.0, 6, .3, 4)], math.sin(w) * .72, -.32 + math.cos(w) * .42, -math.cos(w) * .5 + .2, rx=14, gr=.42 - .1 * math.cos(w)) for w in (math.pi + TAU * i / 7 for i in range(7))])
k(L + 'aufheben', 'gewebe', 'strahlen', (0, .1), '''
 hand pose=schale aermel=@metall:#c8ccd8:.24 x=.62 y=.72 z=.4 rz=136 gr=1.1 ; hand pose=schale links=1 aermel=@tuch:#7a5a40 mat=@haut:#c98f70 x=-.62 y=-.78 z=.2 rz=-42 gr=1.1 ; schein x=0 y=0 r=.32 kraft=1.1 kreuz=.8 ; funken n=60 weit=1 richtung=90 zug=.04''', pal=GNADE)
k(L + 'zaehlung', 'licht', 'nacht', (0, .1), '''
 lichterreihe ; hand pose=zeig aermel=@tuch:#d8ccb0 x=.1 y=-1.08 z=.7 gr=.95 rz=-8 ry=180 ; schein x=-.02 y=.12 r=.2 kraft=.9 kreuz=.8 ; funken n=40 weit=1 richtung=90 zug=.03''', pal=EID)
MOTIVE['lichterreihe'] = lambda: leer([lege([kerze(.42, .085, .36)], x, y, z, gr=1.) for x, y, z in ((-.82, -.1, 0), (-.5, .12, -.1), (-.17, .24, -.2), (.17, .24, -.2), (.5, .12, -.1), (.82, -.1, 0))])
from symbol_mehr import kerze
k(L + 'tragen', 'gewebe', 'nacht', (0, .1), '''
 schein x=0 y=.1 r=.9 kraft=.4 hinten=1 ; trage gr=.98 y=-.02 z=.2 ; stern r=.36 y=.52 z=.3 mat=@glut:#fff0b4:2.6 zacken=8 innen=.42 dicke=.16 ; schein x=0 y=.52 r=.3 kraft=.6 farbe=#ffe0a0 ; funken n=14 weit=1''', pal=GNADE)
def _trage():
    h = holz('#9a7244'); t = [rohr([(-1.0, .0, z), (1.0, .0, z)], .055, h, fein=2) for z in (-.4, .4)]; n = 20; ec = [(-.72 + 1.44 * i / n, -.12 * math.sin(math.pi * j / 6) + .02, -.4 + .8 * j / 6) for i in range(n + 1) for j in range(7)]; o = netz_('Tuch', ec, [(i * 7 + j, (i + 1) * 7 + j, (i + 1) * 7 + j + 1, i * 7 + j + 1) for i in range(n) for j in range(6)], S.tuch('#e8dcc0')); o.modifiers.new('d', 'SOLIDIFY').thickness = .03; t.append(o)
    kopfteil = figur('Heilerin', nur=lambda n: n in ('Head', 'neck_01')); d = S.tuch('#3f7fa8'); gold = metall(GOLD)
    decke = [drehen([(.0, -.84), (.13, -.83), (.21, -.74), (.17, -.55), (.21, -.3), (.27, -.05), (.33, .22), (.31, .4), (.2, .46)], d, 40)] + [drehen([(r + .012, y - b_), (r + .03, y), (r + .012, y + b_)], gold, 40) for r, y, b_ in ((.322, .3, .05),)]
    t += [lege([kopfteil], 2.55, .1, .08, ry=40, rz=90, gr=1.95), lege(decke, .16, .12, .04, rz=90, gr=(.62, 1, 1.1))]; return lege(t, 0, -.32, 0, rx=26, ry=12)
MOTIVE['trage'] = _trage
k(L + 'kiesel', 'dunkel', 'zug:25', (.3, .1), '''
 kiesel x=.28 y=.14 z=.4 ; schweif pts=-1.1,-.6,-.2|-.4,-.2,0|.25,.12,.1 breite=.6 mitte=1 farbe=dunkel kraft=3.4 ; schweif pts=-1.1,-.25,-.2|-.4,.05,0|.2,.24,.1 breite=.2 mitte=1 farbe=licht kraft=2.4 ; schein x=.3 y=.16 r=.6 kraft=.5 hinten=1 ; funken n=40 m=-.4,-.2 weit=.7 zug=.07 richtung=25''', pal=BANN)
MOTIVE['kiesel'] = lambda: leer([kugel(.42, S.stein('#6a6680'), 4, form=lambda c: V((c.x * 1.2, c.y * .85, c.z * .7))), rohr([(-.46, -.12, .16), (-.2, .05, .29), (.12, .02, .3), (.42, .16, .18)], [.004, .03, .035, .004], S.glut('#fff0d0', 2.4), seg=8), rohr([(-.3, -.24, .2), (-.02, -.14, .29), (.3, -.1, .24)], [.003, .02, .003], S.glut('#fff0d0', 2.4), seg=8)])
k(L + 'frage', 'dunkel', 'tief', (0, .1), '''
 klinge_gesenkt ; hand pose=offen aermel=@metall:#c8ccd8:.24 x=-.34 y=-1.0 z=.6 gr=1.12 rz=8 ; reif r=.3 d=.02 x=-.3 y=-.1 z=.7 mat=@glut:#e8d8ff:3 ; schein x=-.3 y=-.1 r=.3 kraft=.8 ; funken n=60 weit=1''', pal=BANN)
MOTIVE['klinge_gesenkt'] = lambda: lege([schwert(1.35, .11, zier=metall('#8a80a8', .24))], .52, .78, 0, rz=168)
k(L + 'bruch', 'dunkel', 'strahlen', (0, 0), '''
 ringbruch r=.7 d=.11 gr=1.0 rz=20 z=.2 ; blitz a=-.95,.5,.3 b=.95,-.45,.3 d=.03 aeste=3 farbe=#d8b8ff ; schein x=0 y=0 r=.3 kraft=1. kreuz=1.4 ; funken n=90 weit=1.05 zug=.07''', pal=BANN)
k(L + 'urteil', 'dunkel', 'nacht', (0, .2), '''
 streitkolben l=1.75 y=.42 z=.4 gr=1.12 leucht=@glut:#ffe8a0:5 ; strudel r=1.05 arme=5 windung=.5 breite=.3 farbe=dunkel kraft=3 y=-.05 z=-.2 ; welle r=.85 breite=.3 y=-.86 kipp=76 farbe=dunkel kraft=3.4 ; schein x=0 y=.42 r=.4 kraft=.9 farbe=#ffe0a0 kreuz=1 ; funken n=70 weit=1.1 zug=.07''', pal=BANN)
