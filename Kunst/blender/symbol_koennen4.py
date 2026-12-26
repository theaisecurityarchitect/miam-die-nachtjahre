"""Türschatten, Winteraxt, Liedträger: 60 Fähigkeiten. Je Bild ein großes Motiv, je Klasse eine Farbwelt."""
from symbol_dinge4 import *
from symbol_koennen2 import k
# Nachtblau und Messing / Schnee, Eisen, Tannengrün / Silber, Mondlicht, Wasser
TS = ('#040a1c', '#26448c', '#f6dca0', '#e0a850'); TG = ('#040c18', '#24506c', '#d8f0a0', '#e0a850')
WS = ('#0a1c18', '#3c7460', '#f2faff', '#c8e8f8'); WB = ('#10181a', '#4a6a58', '#f4f4ec', '#d8e8f0'); WR = ('#0c1a18', '#3a5e54', '#fff0ec', '#ff8a78'); WF = ('#101a16', '#46664a', '#fff0d0', '#ffb060')
LS = ('#3a5a74', '#a8c8dc', '#ffffff', '#d0e4ff'); LN = ('#24425e', '#84a8c8', '#f4faff', '#c8dcff'); LW = ('#3c5c70', '#a8c8d4', '#ffffff', '#ffe0b0')
T, G, H = 'nachtklinge_', 'grimmhaut_', 'harfner_'
SCHNEE = ' ; boden mat=@tuch:#e8f0fa y=-.8'
# ================================================================== Türschatten
k(T + 'stich', 'dunkel', 'zug:45', (.3, .3), '''
 schweif pts=-1.1,-1.0,-.3|-.4,-.35,-.2|.6,.62,-.1 breite=.5 mitte=1 farbe=sturm kraft=2 ; dolch mat=@metall:#b8c8ec:.14 x=-.28 y=-.28 z=.3 rz=-45 gr=1.5 ; schein x=.72 y=.72 r=.12 kraft=1.2 kreuz=1.4 ; funken n=12 weit=1''', pal=TS)
k(T + 'tritt', 'dunkel', 'tief', (.2, .3), '''
 treppe n=4 hell=2 ; stiefel mat=@leder:#6a7cae sohle=@leder:#141a30 zier=@metall:#d8a648:.24 paar=0 hoch=.55 ranken=0 x=.72 y=.66 z=.3 rz=-6 gr=.62 ; schein x=.2 y=.05 r=.3 kraft=.5 ; funken n=10 weit=1''', pal=TS)
k(T + 'schwelle', 'dunkel', 'nacht', (0, .1), '''
 tuer b=.5 h=1.75 y=-.86 z=-.1 spalt=1 ; boden mat=@stein:#38466c y=-.86 ; schlafsack x=.02 y=-.62 z=.6 gr=1.15 ; schein x=0 y=-.5 r=.5 kraft=.4 farbe=#ffc060 hinten=1 ; funken n=8 weit=1''', pal=TS)
MOTIVE['schlafsack'] = lambda: leer([lege(drehen([(0, -.78), (.14, -.76), (.2, -.62), (.2, -.2), (.27, .2), (.25, .5), (.1, .6), (0, .6)], S.tuch('#5878c0'), 30), rz=90, gr=(.85, 1, 1)), lege(kugel(.2, S.tuch('#1c2850'), 3), -.66, .02, .02)] + [lege(kugel(.028, S.glut('#ffd070', 5), 2), x, .03, .2) for x in (-.72, -.61)])
k(T + 'zwoelf', 'dunkel', 'strahlen', (0, 0), '''
 klingenkranz ; krone mat=@metall:#e8b850:.18 gr=.8 y=-.08 z=.3 ; funken n=10 weit=1''', pal=TS)
MOTIVE['klingenkranz'] = lambda: leer([lege([lege(klinge(.5, lambda q: .085 * (1 - q ** 2.2) + .002, .04, metall('#c8d6f4', .12), hohl=.3), 0, 1.0, 0, rz=180), lege(rohr([(-.1, 1.0, 0), (.1, 1.0, 0)], .03, messing(), fein=2))], rz=30 * i) for i in range(12)])
k(T + 'klinge', 'erde', 'tief', (0, .1), '''
 dolch mat=@metall:#b8c8ec:.14 l=1.0 x=.02 y=.42 z=.2 rz=180 gr=1.35 ; nassrand ; tropfen r=.13 mat=@edelstein:#6ad020:#f0ffc0:1.2 x=.02 y=-.78 z=.3 ; schein x=.0 y=-.5 r=.3 kraft=.4 farbe=#a0f040 ; funken n=8 weit=1''', pal=TG)
MOTIVE['nassrand'] = lambda: leer([rohr([(.13, .25, .28), (.15, -.1, .3), (.12, -.45, .3), (.03, -.86, .28)], [.03, .06, .07, .03], S.edelstein('#6ad020', '#f0ffc0', 1.2), seg=12), lege(tropfen(.08, S.edelstein('#6ad020', '#f0ffc0', 1.2)), .3, -.35, .3), lege(tropfen(.06, S.edelstein('#6ad020', '#f0ffc0', 1.2)), .36, -.66, .3)])
k(T + 'vorkosten', 'erde', 'strahlen', (0, .2), '''
 becher farbe=#a8f040 rx=20 y=-.02 z=.1 gr=1.18 ; schein x=0 y=.55 r=.4 kraft=.6 farbe=#a8f040 ; rauch m=0,.85 weit=.4 dicht=.5 farbe=#a8d860 ; funken n=10 m=0,.6 weit=.6''', pal=TG)
k(T + 'rest', 'erde', 'boden', (0, 0), '''
 becher farbe=#a8f040 voll=0 x=.26 y=.32 z=.1 rz=112 gr=.84 ; guss ; lache r=.85 x=-.2 y=-.72 z=.3 rx=0 gr=1.05 farbe=#5ab818 ; schein x=-.2 y=-.6 r=.4 kraft=.5 farbe=#a8f040 ; funken n=8 weit=1''', pal=TG)
MOTIVE['guss'] = lambda: leer([rohr([(-.1, .3, .2), (-.3, .2, .25), (-.38, -.1, .28), (-.36, -.7, .3)], [.16, .13, .1, .14], S.glut('#9ae038', 1.5), seg=16)])
k(T + 'glas', 'erde', 'nacht', (0, .1), '''
 weinglas y=.02 z=.1 gr=1.05 ; schein x=0 y=.1 r=.5 kraft=.4 farbe=#e060b0 hinten=1 ; reif r=.95 d=.02 mat=@metall:#d8a648:.2 z=-.3 ; stern r=.08 n=12 kranz=.95 z=-.25 mat=@glut:#ffd070:2 zacken=4 innen=.4 dicke=.04 ; funken n=8 weit=1''', pal=TS)
k(T + 'draht', 'gewebe', 'tief', (0, 0), '''
 rahmenpaar ; haarfaden ; schein x=0 y=-.12 r=.16 kraft=1.2 kreuz=1.6 farbe=#fff0c0 ; funken n=8 weit=1''', pal=TS)
MOTIVE['rahmenpaar'] = lambda: leer([kasten(s * .72 - .2, -1.3, s * .72 + .2, 1.3, .4, holz('#4a6098'), -.3) for s in (-1, 1)] + [lege([platte([(-.12, -.16), (.12, -.16), (.12, .16), (-.12, .16)], .05, messing(), .02)], s * .66, -.08, .12) for s in (-1, 1)])
MOTIVE['haarfaden'] = lambda: rohr([(-.62, -.05, .2), (-.2, -.12, .22), (.2, -.12, .22), (.62, -.05, .2)], .022, S.glut('#fff0c0', 5), seg=8)
k(T + 'diele', 'erde', 'tief', (0, 0), '''
 diele y=-.12 gr=.98 ; schein x=0 y=-.35 r=.4 kraft=.6 farbe=#ffb040 ; funken n=14 m=0,-.1 weit=.7 richtung=90 zug=.02''', pal=TS)
k(T + 'eimer', 'eis', 'tief', (0, .2), '''
 eimer x=.32 y=.34 z=0 rz=118 gr=1.0 ; kipptrank ; funken n=8 weit=1''', pal=TS)
k(T + 'haus', 'gewebe', 'nacht', (0, .1), '''
 haus fenster=0 tuer_=1 b=.72 h=.7 giebel=.62 y=-.76 gr=1.12 ; schein x=0 y=.55 r=.12 kraft=.6 ; funken n=8 weit=1''', pal=TS)
k(T + 'messer', 'sturm', 'zug:40', (.3, .3), '''
 schweif pts=-1.1,-1.0,-.2|-.5,-.45,-.1|.2,.25,0 breite=.4 mitte=1 kraft=1.6 farbe=sturm ; tischmesser l=1.7 x=.05 y=.08 z=.3 rz=-46 gr=1.25 ; funken n=10 weit=1''', pal=TS)
k(T + 'besteck', 'sturm', 'strahlen', (0, -.5), '''
 gedeck y=-.78 z=.2 ; funken n=8 weit=1''', pal=TS)
MOTIVE['gedeck'] = lambda: leer([lege([lege([tischmesser() if i % 2 else gabel()], 0, 1.0, 0, gr=.74)], z=.04 * i, rz=42 - i * 21) for i in range(5)])
k(T + 'fenster', 'sturm', 'nacht', (0, 0), '''
 fensterbruch gr=1.12 y=.02 ; tischmesser x=.02 y=-.04 z=.5 rz=-52 gr=.98 ; schein x=.0 y=0 r=.2 kraft=.6 kreuz=1 farbe=#d8ecff ; funken n=16 weit=.8 farbe=#d8ecff''', pal=TS)
k(T + 'schublade', 'sturm', 'tief', (0, .4), '''
 schublade y=.55 z=0 rx=-18 rz=-7 gr=1.08 ; tischmesser x=-.5 y=-.35 z=.2 rz=194 gr=.66 ; gabel x=-.05 y=-.48 z=.3 rz=174 gr=.7 ; tischmesser x=.42 y=-.32 z=.2 rz=160 gr=.66 ; funken n=8 weit=1''', pal=TS)
k(T + 'kissen', 'licht', 'nacht', (0, .1), '''
 bett y=-.18 z=0 gr=1.02 ; mond r=.22 sichel=.42 x=.45 y=.66 z=-.3 rz=-25 mat=@glut:#ffe4a0:2 ; funken n=8 weit=1''', pal=TS)
k(T + 'mantel', 'licht', 'tief', (0, .2), '''
 garderobe y=.12 gr=1.05 ; schein x=0 y=.0 r=.7 kraft=.35 hinten=1 farbe=#ffc868 ; funken n=8 weit=1''', pal=TS)
k(T + 'licht', 'licht', 'nacht', (0, -.1), '''
 haus fenster=1 b=.72 h=.72 giebel=.66 y=-.8 gr=1.12 farbe=#22325c dach=#121a34 kraft=4 ; schein x=0 y=-.18 r=.5 kraft=.7 farbe=#ffc060 ; funken n=8 weit=1''', pal=TS)
k(T + 'drei', 'licht', 'tief', (0, .1), '''
 tuer b=.26 h=1.2 x=-.66 y=-.68 z=0 ; tuer b=.26 h=1.2 x=.66 y=-.68 z=0 ; tuer b=.3 h=1.45 y=-.76 z=.2 auf=68 kraft=3 ; gast name=Klinge aktion=Idle_Torch_Loop y=-.74 z=.15 gr=.62 saum=#ffd070 kraft=1 ; boden mat=@stein:#38466c y=-.78 ; schein x=0 y=0 r=.4 kraft=.4 farbe=#ffc060''', pal=TS)
# ================================================================== Winteraxt
k(G + 'hieb', 'eis', 'zug:-50', (0, .1), '''
 schweif pts=-.95,-.35,-.2|-.75,.75,-.2|.25,.98,-.1|.95,.25,0 breite=.5 farbe=eis kraft=2.6 ; axt x=.08 y=.24 z=.3 rz=-38 gr=1.15 ; funken n=14 weit=1 farbe=#ffffff''', pal=WS)
k(G + 'wut', 'eis', 'strahlen', (0, 0), '''
 eisherz gr=1.22 y=-.02 z=.1 ; schein r=.7 kraft=.4 hinten=1 farbe=#a8e0ff ; funken n=14 weit=1 farbe=#ffffff''', pal=WS)
k(G + 'bart', 'eis', 'tief', (0, .2), '''
 zapfenbart y=.05 gr=1.0 ; schein x=0 y=-.4 r=.4 kraft=.3 farbe=#a8e0ff ; funken n=14 weit=1 farbe=#ffffff''', pal=WS)
k(G + 'frueh', 'eis', 'strahlen', (0, .3), '''
 huegel mat=@tuch:#eef5ff y=-1.3 z=0 ; schneegloeckchen x=-.2 y=-.72 z=.4 gr=1.18 ; schein x=.2 y=.5 r=.7 kraft=.4 hinten=1 farbe=#fff0b0 ; funken n=10 weit=1''', pal=('#14281c', '#6a9a5c', '#fffbe0', '#c8e8f8'))
k(G + 'kerb', 'erde', 'tief', (0, 0), '''
 kerbstamm kerbe=.6 r=.46 x=-.42 y=-.1 z=0 ; axt x=.5 y=.1 z=.35 rz=34 gr=1.0 ry=180 ; funken n=10 weit=1''', pal=WB)
k(G + 'stamm', 'erde', 'zug:-30', (.2, .1), '''
 boden mat=@tuch:#e8f0fa y=-.78 ; stumpf r=.2 h=.3 x=-.74 y=-.78 z=.3 ; tanne h=1.95 x=-.62 y=-.42 z=.2 rz=-62 ; funken n=20 m=.4,-.4 weit=.8 farbe=#ffffff''', pal=WS)
k(G + 'keil', 'erde', 'strahlen', (0, .1), '''
 keilholz y=-.14 z=.1 gr=.96 ; schein x=0 y=0 r=.3 kraft=.5 farbe=#ffc070 ; funken n=10 weit=1''', pal=WB)
k(G + 'kahl', 'erde', 'boden', (0, .1), '''
 boden mat=@tuch:#e8f0fa y=-.8 ; stumpfkreis ; welle r=.95 breite=.3 y=-.32 kipp=62 farbe=eis kraft=1.6 ; axt x=.05 y=.42 z=.4 rz=162 gr=.8 ; funken n=10 weit=1''', pal=WS)
MOTIVE['stumpfkreis'] = lambda: leer([lege([stumpf(.24, .3)], x, y, z, rx=34, gr=g) for x, y, z, g in ((-.72, -.1, -.2, .85), (.72, -.1, -.2, .85), (-.5, -.72, .4, 1.1), (.52, -.72, .4, 1.1))] + [lege([stumpf(.32, .34)], 0, -.42, 0, rx=34)])
k(G + 'ruf', 'sturm', 'strahlen', (.4, .4), '''
 horn x=-.14 y=-.1 z=.2 gr=1.22 ; hornschall ; funken n=10 weit=1''', pal=WS)
MOTIVE['hornschall'] = lambda: leer([reif(r, .035, S.glut('#f0f8ff', 2.4), zu=math.radians(66), ab=math.radians(20)) for r in (.72, .94, 1.16)])
k(G + 'wecken', 'sturm', 'nacht', (0, .3), '''
 boden mat=@tuch:#e8f0fa y=-.78 ; haus b=.4 h=.42 giebel=.4 schnee=1 farbe=#6a4a34 dach=#4a3424 x=-.6 y=-.62 z=-.2 gr=.82 ; haus b=.4 h=.42 giebel=.4 schnee=1 farbe=#6a4a34 dach=#4a3424 x=.6 y=-.62 z=-.2 gr=.82 ; haus b=.46 h=.5 giebel=.46 schnee=1 farbe=#7a563a dach=#4a3424 x=0 y=-.84 z=.4 gr=1.0 ; rufbogen ; funken n=8 weit=1''', pal=WS)
MOTIVE['rufbogen'] = lambda: leer([lege(reif(r, .028, S.glut('#fff0c0', 2.4), zu=math.radians(70), ab=math.radians(55)), 0, .15) for r in (.42, .6, .78)])
k(G + 'lawine', 'eis', 'zug:-40', (-.2, .2), '''
 hang ; schneeball r=.46 x=.2 y=.06 z=.4 ; schneeball r=.28 x=-.5 y=.55 z=.2 ; schneeball r=.2 x=.74 y=-.5 z=.5 ; schweif pts=-1.1,1.0,-.1|-.4,.5,0|.1,.15,.1 breite=.6 mitte=1 kraft=1.6 farbe=eis ; funken n=24 weit=1 farbe=#ffffff''', pal=WS)
MOTIVE['hang'] = lambda: leer([platte([(-1.4, .55), (1.4, -1.0), (1.4, -1.5), (-1.4, -1.5)], .4, S.tuch('#dce8f4'), .04)])
k(G + 'echo', 'sturm', 'strahlen', (0, .4), '''
 gipfel y=-.92 z=0 gr=1.05 ; bergruf ; funken n=8 weit=1''', pal=WS)
MOTIVE['bergruf'] = lambda: leer([lege(reif(r, .03, S.glut('#f4f8ff', 2.), zu=math.radians(100), ab=math.radians(40)), 0, .18, -.2) for r in (.46, .64, .82)])
k(G + 'kerbe', 'dunkel', 'tief', (0, 0), '''
 pfosten striche=3 gr=1.05 ; schein r=.5 kraft=.25 farbe=#ff4a40 ; funken n=8 weit=1''', pal=WR)
k(G + 'harz', 'dunkel', 'boden', (0, 0), '''
 boden mat=@tuch:#eef4fc y=-.6 gr=1.2 ; kerbstamm kerbe=.42 r=.42 x=-.28 y=.34 z=0 h=2.6 ; rotfluss ; lache r=.62 x=.12 y=-.78 z=.5 farbe=#a00814 ; funken n=8 weit=1''', pal=WR)
MOTIVE['rotfluss'] = lambda: leer([rohr([(-.06, .3, .4), (-.02, .05, .45), (.02, -.3, .46), (.06, -.76, .5)], [.05, .1, .08, .12], S.edelstein('#d01020', '#ffa0a0', .8), seg=14), rohr([(-.3, .24, .43), (-.32, -.1, .46), (-.3, -.35, .46)], [.04, .07, .06], S.edelstein('#d01020', '#ffa0a0', .8), seg=12)])
k(G + 'zaehlen', 'dunkel', 'wirbel', (0, 0), '''
 kerbkranz ; axt x=.0 y=.18 z=.4 rz=-30 gr=.92 ; schein r=.8 kraft=.25 farbe=#ff4a40 hinten=1 ; funken n=8 weit=1''', pal=WR)
MOTIVE['kerbkranz'] = lambda: leer([lege([lege(klinge(.62, lambda q: .085 * math.sin(math.pi * q) ** .8 + .002, .06, S.glut('#d01018', 1.7, '#ff5a48'), n=16), .22, .62, 0, rz=-38)], rz=-45 * i) for i in range(8)])
k(G + 'letzter', 'dunkel', 'strahlen', (0, 0), '''
 kerbstamm kerbe=.86 r=.5 x=0 y=0 z=0 rz=-9 ; schein x=-.42 y=.02 r=.22 kraft=1.1 farbe=#ff5a48 kreuz=1.4 ; boden mat=@tuch:#e8f0fa y=-.9 ; funken n=16 m=-.3,0 weit=.6 farbe=#ffc0a0''', pal=WR)
k(G + 'schneise', 'feuer', 'zug:0', (.3, 0), '''
 schneegasse ; stiefel mat=@leder:#8a6040 sohle=@leder:#2a2018 zier=@metall:#c0ccd8:.24 paar=0 hoch=.7 ranken=0 x=-.04 y=-.36 z=.5 rz=-16 gr=.5 ; schneewurf ; funken n=40 m=.4,-.2 weit=.9 farbe=#ffffff''', pal=WF)
MOTIVE['schneegasse'] = lambda: leer([lege(kugel(r * 1.15, S.tuch('#eef5ff'), 5, form=lambda c, q=x * 9 + s: V((c.x * (1 + .12 * math.sin(c.y * 9 + q)), c.y * (1.1 + .1 * math.sin(c.x * 11 + q)), c.z))), s * x, y, z) for s in (-1, 1) for x, y, z, r in ((1.02, -.75, .3, .52), (.98, -.12, 0, .44), (.8, .34, -.3, .34), (.58, .6, -.6, .24), (.4, .72, -.8, .16))] + [lege([platte([(-.75, -1.2), (.75, -1.2), (.16, .72), (-.16, .72)], .02, S.tuch('#b8cce0'), 0)], z=-.5), lege(kugel(.3, S.glut('#ffc060', 1.6), 3, form=lambda c: V((c.x * .6, c.y, c.z * .2))), 0, .72, -.9)])
MOTIVE['schneewurf'] = lambda: leer([lege(kugel(r, S.tuch('#f8fbff'), 3), x, y, z) for x, y, z, r in ((.3, -.72, .6, .24), (.56, -.56, .6, .2), (-.1, -.86, .7, .22), (-.42, -.84, .6, .2), (.62, -.2, .6, .1), (.44, -.08, .6, .075), (.74, .08, .5, .06), (.3, .12, .6, .05))])
k(G + 'zweite', 'feuer', 'wirbel', (0, 0), '''
 axt l=.95 x=.14 y=.14 z=.3 rz=-48 gr=1.12 ; wurfkreis ; funken n=12 weit=1''', pal=WF)
MOTIVE['wurfkreis'] = lambda: leer([schweif([(math.cos(math.radians(a + o)) * .9, math.sin(math.radians(a + o)) * .9, -.1) for a in (0, 35, 70, 105, 140)], .3, 'feuer', 3.4) for o in (20, 200)])
k(G + 'spaene', 'feuer', 'tief', (.2, .1), '''
 schleifstein x=-.2 y=-.12 z=0 gr=1.1 ; axt x=.36 y=.52 z=.35 rz=36 ry=180 gr=.98 ; schein x=.16 y=.22 r=.2 kraft=1.2 farbe=#ffb050 ; funken n=60 m=-.2,.5 weit=.9 zug=.07 richtung=150 farbe=#ffc060''', pal=WF)
k(G + 'haus', 'feuer', 'strahlen', (0, 0), '''
 tuer b=.5 h=1.7 farbe=#8a5a38 rahmen=#8a5a38 x=.12 y=-.82 z=.2 rz=-16 ; feuerrand ; schein r=.8 kraft=.8 farbe=#ff9040 hinten=1 ; planke l=.6 b=.09 x=-.78 y=.5 z=.4 rz=50 ; planke l=.55 b=.09 x=.85 y=-.55 z=.4 rz=-40 ; funken n=40 weit=1.1 zug=.07 farbe=#ffc060''', pal=WF)
MOTIVE['feuerrand'] = lambda: leer([lege(feuer(.95, .3, 5), x, y, -.3, rz=r) for x, y, r in ((-.4, -.2, 50), (.45, .1, -50), (-.3, .4, 25), (.35, .55, -20), (.5, -.5, -80), (-.4, -.6, 90))])
# ================================================================== Liedträger
k(H + 'schlaf', 'licht', 'nacht', (0, .2), '''
 mond r=.62 sichel=.42 x=.02 y=.18 z=0 rz=62 mat=@glut:#f4f8ff:1.5 ; stern r=.16 x=.02 y=.5 z=.1 mat=@glut:#ffffff:2.4 zacken=8 innen=.4 dicke=.06 ; mondsee ; funken n=10 weit=1''', pal=LN, hell=1.25)
MOTIVE['mondsee'] = lambda: leer([band([(-1.2, y, z), (-.5, y + .1, z), (.1, y - .06, z), (.7, y + .09, z), (1.2, y, z)], .3, S.schliere(('#12304e', '#3a78b0', '#c8e4f8', '#ffffff'), 1.2, 4, i * 2., kopf=.4, rand='mitte')) for i, (y, z) in enumerate(((-.5, .3), (-.78, .5)))])
k(H + 'summen', 'licht', 'tief', (.3, .2), '''
 lichtband pts=-1.15,-.55,0|-.75,-.1,.1|-.4,-.55,.1|-.02,.0,.1|.36,.24,.2 breite=.26 ; lichtband pts=-1.1,-.95,.1|-.65,-.5,.2|-.25,-.8,.2|.1,-.25,.2|.4,.2,.2 breite=.14 keim=4 ; kugel r=.36 x=.42 y=.32 z=.2 mat=@edelstein:#4a98e0:#ffffff:1.1 ; kugel r=.13 x=-.1 y=.68 z=.2 mat=@edelstein:#4a98e0:#ffffff:1.1 ; kugel r=.09 x=-.5 y=.42 z=.2 mat=@edelstein:#4a98e0:#ffffff:1.1 ; schein x=.42 y=.3 r=.35 kraft=.6 ; funken n=10 weit=1''', pal=LN, hell=1.25)
k(H + 'ruder', 'licht', 'boden', (0, .2), '''
 ruderblatt x=.12 y=.1 z=.1 rz=-34 gr=1.02 ; ruderblatt x=-.12 y=.1 z=.3 rz=34 gr=1.02 ; mondsee ; funken n=8 weit=1''', pal=LS, hell=1.25)
k(H + 'morgen', 'licht', 'nacht', (0, .3), '''
 mond r=.66 y=.26 z=-.6 mat=@glut:#fffaf0:1.2:#ffffff ; schein x=0 y=.26 r=.8 kraft=.5 ; mondpfad ; funken n=8 weit=1''', pal=LN, hell=1.25)
MOTIVE['mondpfad'] = lambda: leer([rohr([(-w, y, 0), (0, y + .015, .02), (w, y, 0)], [.005, .034, .005], S.glut('#f0f8ff', 2.), seg=8) for y, w in ((-.4, .95), (-.52, .5), (-.64, .38), (-.76, .56), (-.88, .44))])
k(H + 'leise', 'dunkel', 'tief', (-.4, 0), '''
 leiserstab ; schein x=-.8 y=0 r=.4 kraft=.4 ; funken n=6 weit=1''', pal=LN, hell=1.25)
MOTIVE['leiserstab'] = lambda: leer([rohr([(-.8 + i * .27, -h, 0), (-.8 + i * .27, 0, .03), (-.8 + i * .27, h, 0)], [.045, .085 - i * .006, .045], silber_() if i == 9 else S.glut(misch_hex('#f4faff', '#4a78ac', i / 6), 1.5 - i * .16), seg=14) for i, h in enumerate((.82, .62, .46, .33, .22, .13, .05))])
k(H + 'schnee', 'eis', 'nacht', (0, .1), '''
 huegel mat=@tuch:#f0f6ff y=-1.35 z=.2 ; harfe x=.04 y=-.02 z=.1 rz=-5 gr=.86 ; flocke r=.2 d=.028 x=.74 y=.6 z=.3 mat=@glut:#ffffff:1.8 ; flocke r=.15 d=.024 x=-.86 y=.3 z=.3 mat=@glut:#ffffff:1.8 ; flocke r=.13 d=.022 x=.82 y=.0 z=.3 mat=@glut:#ffffff:1.8 ; funken n=30 weit=1.1 farbe=#ffffff''', pal=LS, hell=1.25)
k(H + 'letzte', 'dunkel', 'strahlen', (0, 0), '''
 liederrolle gr=1.08 rz=-7 z=.1 ; schein x=0 y=-.5 r=.35 kraft=.5 farbe=#8ad0ff ; funken n=8 weit=1''', pal=LN, hell=1.25)
k(H + 'stille', 'dunkel', 'tief', (0, .1), '''
 wasserringe n=4 r=1.05 y=-.32 kipp=66 kraft=1.4 ; tropfen r=.26 y=.26 z=.1 mat=@edelstein:#5aa8e8:#ffffff:1.1 ; schein x=0 y=.2 r=.4 kraft=.3 ; funken n=4 weit=1''', pal=LS, hell=1.25)
k(H + 'schritt', 'sturm', 'tief', (0, .1), '''
 tanzschuh x=-.36 y=-.42 z=.3 gr=.86 rz=4 ; tanzschuh x=.36 y=.3 z=0 gr=.86 rz=14 ; schweif pts=-.95,.0,-.2|-.75,.7,-.2|-.1,.92,-.2|.35,.75,-.2 breite=.3 farbe=eis kraft=2 ; funken n=8 weit=1''', pal=LS, hell=1.25)
k(H + 'drehung', 'sturm', 'wirbel', (0, 0), '''
 figur name=Seefrau aktion=Spell_Simple_Idle_Loop y=-.98 z=0 gr=1.12 ; drehband ; funken n=10 weit=1''', pal=LS, hell=1.25)
MOTIVE['drehband'] = lambda: leer([band([(math.cos(a) * r, y + .16 * a / math.pi, math.sin(a) * r) for a in (-.6 + i * .28 for i in range(24))], .24, S.schliere(('#3a6a9c', '#a8d0f0', '#f4faff', '#ffffff'), 2., 3, y, kopf=.4, rand='mitte'), richtung=(0, 1, 0)) for r, y in ((.72, -.62), (.86, -.15))])
k(H + 'reihe', 'sturm', 'nacht', (0, .2), '''
 reigenreihe ; mondsee ; funken n=8 weit=1''', pal=LN, hell=1.25)
MOTIVE['reigenreihe'] = lambda: leer([lege([figur(n, 'Walk_Loop', .25 * i, S.schatten('#8ab0d4', '#ffffff', 1.6, .6))], -.66 + i * .66, -.72 + .1 * (i % 2), .0, ry=20, gr=.86) for i, n in enumerate(('Seefrau', 'Seemann', 'Seefrau'))] + [rohr([(-1.2, .05, .3), (-.66, .16, .35), (-.33, -.02, .4), (0, .24, .35), (.33, -.02, .4), (.66, .16, .35), (1.2, .05, .3)], .045, S.glut('#eaf6ff', 2.), seg=10)])
k(H + 'fest', 'feuer', 'nacht', (0, 0), '''
 lagerfeuer l=1.15 b=.34 y=-.42 z=0 rx=16 gr=.9 ; tanzkreis ; schein x=0 y=0 r=.5 kraft=.4 farbe=#ffb060 ; funken n=14 m=0,.3 weit=.7 richtung=90 farbe=#ffd090''', pal=LN, hell=1.25)
MOTIVE['tanzkreis'] = lambda: leer([lege([figur(n, 'Walk_Loop', .2 * i, S.schatten('#8ab0d4', '#ffffff', 1.8, .6))], x, y, z, ry=r, gr=g) for i, (n, x, y, z, r, g) in enumerate((('Seefrau', -.72, -.6, .2, 70, .7), ('Seemann', .72, -.6, .2, -70, .7)))] + [reif(.92, .03, S.glut('#eaf6ff', 2.), zu=math.radians(116), ab=math.radians(32))])
k(H + 'ton', 'sturm', 'strahlen', (0, -.1), '''
 signalglas y=-.16 z=.2 rz=-14 gr=1.12 ; tonbogen ; funken n=8 weit=1''', pal=LS, hell=1.25)
MOTIVE['tonbogen'] = lambda: leer([lege(reif(r, .03, S.glut('#f4faff', 2.), zu=math.radians(54), ab=math.radians(a - 27)), 0, -.3) for r in (.82, 1.02) for a in (-6, 186)])
k(H + 'welle', 'sturm', 'tief', (0, 0), '''
 saitenwelle amp=.42 d=.07 ; schein r=.7 kraft=.3 hinten=1 ; funken n=6 weit=1''', pal=LN, hell=1.25)
k(H + 'riss', 'sturm', 'strahlen', (.1, 0), '''
 harfe riss=4 x=.04 gr=.92 z=0 ; schein x=.05 y=.0 r=.14 kraft=.8 kreuz=1.2 ; funken n=20 m=.1,0 weit=.7 zug=.05''', pal=LN, hell=1.25)
k(H + 'saiten', 'sturm', 'strahlen', (0, 0), '''
 saitenfeld ; schweif pts=-1.15,-.55,.3|-.3,-.1,.4|1.1,.62,.3 breite=.7 mitte=1 kraft=2.6 farbe=eis ; schein x=.1 y=.1 r=.3 kraft=.7 ; funken n=14 weit=1''', pal=LS, hell=1.25)
MOTIVE['saitenfeld'] = lambda: leer([rohr([(x, -1.2, 0), (x + .05 * math.sin(i * 1.7), 0, .05), (x, 1.2, 0)], .034, silber_(.1), seg=10) for i, x in enumerate(-.9 + .3 * i for i in range(7))])
k(H + 'stein', 'erde', 'nacht', (.2, .3), '''
 steinmauer ; schein x=.25 y=.4 r=.4 kraft=.4 ; funken n=8 weit=1''', pal=LS, hell=1.25)
MOTIVE['steinmauer'] = lambda: leer([kasten(x, y, x + .6, y + .36, .5, S.stein('#a8b8cc'), -.2, .05) for x, y in ((-1.05, -1.0), (-.42, -1.0), (.21, -1.0), (.84, -1.0), (-.74, -.61), (-.11, -.61), (-1.05, -.22))] + [lege([kasten(-.3, -.18, .3, .18, .45, S.stein('#c0d0e4'), -.22, .05)], x, y, .2, rz=r, ry=18) for x, y, r in ((.5, .02, -14), (-.1, .42, 12), (.6, .72, -24))] + [lichtband([(1.1, -.5, .1), (.95, .1, .0), (.4, .4, 0), (-.5, .75, 0), (-1.1, .7, 0)], .2)])
k(H + 'gross', 'gewebe', 'strahlen', (0, .2), '''
 figur name=Seemann aktion=Idle_Shield_Loop y=-.95 z=.5 gr=.55 ; gast name=Seemann aktion=Idle_Shield_Loop y=-1.12 z=-.6 gr=1.28 saum=#ffffff kraft=2.6 ; schein x=0 y=.3 r=.9 kraft=.5 hinten=1 ; funken n=8 weit=1''', pal=LW, hell=1.25)
k(H + 'schwan', 'licht', 'nacht', (0, .2), '''
 schwan x=-.12 y=-.5 z=.1 gr=1.02 ry=12 ; mondsee ; schein x=0 y=.2 r=.8 kraft=.35 hinten=1 ; funken n=8 weit=1''', pal=LN, hell=1.25)
k(H + 'niemand', 'gewebe', 'nacht', (0, .1), '''
 haube farbe=#7a94b8 saum=@metall:#dfe8f4:.14 y=.02 gr=1.06 z=.1 ; leeresgesicht ; funken n=10 weit=1''', pal=LS, hell=1.25)
MOTIVE['leeresgesicht'] = lambda: leer([lege(kugel(.25, S.glut('#d8ecff', 1.4), 4, form=lambda c: V((c.x * .85, c.y * 1.3, c.z * .5))), 0, .03, .12)])
