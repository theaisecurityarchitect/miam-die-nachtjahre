"""Die 75 neuen Fähigkeiten (Kennungen aus daten_koennen.py, NEU)."""
from symbol_mehr import *
from symbol_koennen import k
# ================================================================== Schildwacht
k('schildwacht_wurf', 'erde', 'zug:-20', (-.3, .2), '''
 speer l=3.0 kopf=.9 breit=.2 von=-.8,.34,.7 bis=-1.6,.62,1.1 rolle=8 mat=@metall:#e8ecf4:.24 leucht=@glut:#ffb050:3 ; schweif pts=1.3,-.75,-.4|.4,-.2,-.1|-.75,.5,.5 breite=.26 mitte=1 kraft=3 ; schweif pts=1.3,-.35,-.4|.4,.05,-.1|-.75,.2,.5 breite=.2 mitte=1 kraft=3 keim=5
 hand pose=offen aermel=@metall:#8a8f9c:.3 x=.62 y=-1.0 z=.1 rz=22 ry=150 gr=.95 ; schein x=-.8 y=.34 r=.1 kraft=1 kreuz=.7 ; funken n=40 m=-.6,.3 weit=.7 zug=.06''')
k('schildwacht_spalt', 'erde', 'boden', (0, .3), '''
 boden mat=@stein:#5b4638 y=-.62 rx=24 ; risslinie rx=24 ; licht x=0 y=-.2 z=.4 farbe=#ff7a20 kraft=16 ; schweif pts=0,-.5,-2|.1,-.2,-1.9|0,.7,-2 breite=.9 mitte=1 farbe=feuer kraft=2.4 ; funken n=80 m=0,-.1 weit=1 richtung=90 zug=.05 farbe=#ffa040''')
k('schildwacht_ruf', 'sturm', 'strahlen', (.45, .2), '''
 horn x=-.1 y=-.02 z=.2 gr=1.12 ; reif r=.42 d=.02 mat=@glut:#cfc2ff:3 x=.62 y=.4 z=.2 ry=48 rx=-30 ; reif r=.6 d=.016 mat=@glut:#b9a7ff:2.4 x=.78 y=.56 z=.1 ry=48 rx=-30 ; reif r=.8 d=.012 mat=@glut:#9a86f0:2 x=.95 y=.72 z=0 ry=48 rx=-30 ; funken n=40 m=.6,.4 weit=.8 zug=.06''')
k('schildwacht_bollwerk', 'erde', 'tief', (0, 0), '''
 mauer farbe=#5a4a3e z=-.6 y=-.05 gr=1 ; schild farbe=#8fa6bc x=0 y=.05 z=.15 gr=.9 ; dornstrahl ; schein x=0 y=.1 r=.8 kraft=.35 ; funken n=40 weit=1.1 zug=.05''')
MOTIVE['dornstrahl'] = lambda: leer([lege([lege(klinge(.42, lambda q: .075 * (1 - q), .05, metall(GOLD), n=10), 0, .68)], 0, -.02, 0, rz=30 * i + 15, gr=(1, 1.15, 1)) for i in range(12)])
k('schildwacht_banner', 'sturm', 'nacht', (.1, .4), '''
 boden mat=@stein:#4c4658 y=-.86 ; banner farbe=#4a3a9c h=2.2 b=1.1 l=1.3 y=.0 z=.1 rz=-6 wind=.5 ; welle r=.55 breite=.3 y=-.82 kipp=76 kraft=4 ; blitz a=-1,.9,-.4 b=-.35,-.2,-.4 d=.02 aeste=3 ; funken n=40 weit=1 zug=.05''')
k('schildwacht_hammer', 'feuer', 'zug:-60', (-.2, -.3), '''
 hammer l=1.7 x=-.18 y=-.16 z=.4 rz=-38 ry=16 gr=1.02 leucht=@glut:#ff6a10:5 mat=@metall:#a0a4b0:.32 ; schweif pts=.95,-.2,-.2|.75,.75,-.1|-.1,.85,0|-.62,.1,.2 breite=.7 farbe=feuer kraft=5 seite=1 ; schein x=-.58 y=-.42 r=.18 kraft=1.4 ; funken n=80 m=-.55,-.4 weit=.8 zug=.06''')
k('schildwacht_amboss', 'feuer', 'strahlen', (0, .05), '''
 amboss y=-.32 z=.2 ry=-16 gr=1.05 mat=@metall:#7a7e8a:.36 ; welle r=1.0 breite=.5 y=-.02 kipp=72 farbe=feuer kraft=5 ; welle r=.6 breite=.3 y=.05 kipp=72 farbe=feuer kraft=5 keim=5 ; schein x=-.05 y=-.02 r=.2 kraft=2 ; funken n=120 m=0,.0 weit=1.1 zug=.07''')
k('schildwacht_schmelze', 'feuer', 'boden', (0, .3), '''
 boden mat=@stein:#4a3a34 y=-.72 ; flammenzug pts=.1,-.05,-2.2|-.35,-.45,-1|.3,-.6,0|-.1,-.85,1.2 breite=.9 farbe=feuer kraft=5 ; kessel x=.1 y=.42 z=-.3 rz=52 gr=.75 ; schweif pts=-.25,.35,.0|-.36,.0,.0|-.32,-.6,.1 breite=.24 mitte=1 farbe=feuer kraft=9 ; funken n=60 m=-.2,-.4 weit=.9 richtung=90 zug=.03''')
MOTIVE['kessel'] = lambda: leer([drehen([(0, -.45), (.3, -.42), (.46, -.2), (.48, .1), (.4, .34), (.46, .4), (.38, .4), (.34, .3)], metall('#6a5a54', .4), 36), lege(kugel(.36, S.glut('#ff7a10', 4), 3, form=lambda c: V((c.x, c.y * .15, c.z))), 0, .28), lege(reif(.45, .035, metall(GOLD), n=40), 0, .38, rx=90)])
k('schildwacht_lichtstoss', 'licht', 'zug:90', (0, .5), '''
 speer l=3 kopf=1.1 breit=.28 von=0,.78,.7 bis=0,1.7,1.3 mat=@glut:#ffb030:2:#fff0b0 leucht=@glut:#fff4d0:6 ; schweif pts=-.3,-1.3,-.2|-.32,-.3,0|-.1,1.1,.2 breite=.3 mitte=1 kraft=3 ; schweif pts=.3,-1.3,-.2|.32,-.3,0|.1,1.1,.2 breite=.3 mitte=1 kraft=3 keim=4
 fluegelpaar gr=.7 y=-.1 z=-.2 ; schein x=0 y=.78 r=.14 kraft=1.4 kreuz=1.4 ; funken n=40 m=0,.3 weit=.9''')
MOTIVE['fluegelpaar'] = lambda mat=None: leer([lege(fluegel(1.25, 9, mat or S.glut('#f0a030', 1.4, '#ffe9a8'), None, s, 80, 10), .12 * s, .1, 0, rz=s * 26) for s in (-1, 1)])
k('schildwacht_opfer', 'licht', 'nacht', (0, .3), '''
 figur name=Krieger aktion=Idle_Shield_Loop y=-.95 z=.1 gr=1.02 ry=8 ; huelle r=1.05 kraft=1.2 hart=2.6 z=-.3 y=.0 ; schein x=0 y=.1 r=.6 kraft=.6 hinten=1 ; kugel r=.035 n=7 kranz=.98 mat=@glut:#fff0b4:6 z=.3 ; funken n=50 weit=1''')
# ================================================================== Fackelklinge
k('fackelklinge_stich', 'feuer', 'zug:0', (.4, 0), '''
 schwert l=2.0 breit=.13 von=-.95,-.1,-.3 bis=.95,.06,.8 rolle=8 mat=@metall:#e8ecf4:.26 leucht=@glut:#ff8a20:6 ; schein x=.82 y=.05 r=.14 kraft=1.6 kreuz=1 ; strudel r=.62 arme=5 windung=.4 breite=.32 farbe=feuer feuer=1 x=.62 y=.03 z=-.1 ; funken n=60 m=.7,.05 weit=.8 zug=.07''')
k('fackelklinge_wurf', 'sturm', 'nacht', (.1, .1), '''
 fackel l=1.2 flamme=.95 x=.12 y=.02 z=.3 rz=-52 gr=1. ; schweif pts=-1.2,-.7,-.2|-.7,.35,-.1|-.05,.5,0|.55,.1,.1 breite=.3 mitte=1 farbe=feuer kraft=5 ; blitz a=.25,.1,.1 b=1.1,.85,-.2 d=.03 aeste=3 ; blitz a=.4,.0,.1 b=1.0,-.9,-.2 d=.028 aeste=3 ; funken n=50 m=.2,.2 weit=.9 zug=.05 farbe=#ffb060''')
k('fackelklinge_tanz', 'feuer', 'wirbel', (0, .1), '''
 schweif pts=-1.05,.35,-.2|-.4,-.55,-.1|.4,.1,0|1.05,-.5,.1 breite=.5 farbe=feuer kraft=6 ; schweif pts=-1.0,-.65,-.2|-.2,.35,-.1|.5,.75,0|1.0,.3,.1 breite=.42 farbe=feuer kraft=5 keim=6 ; figur name=Klinge aktion=Sword_Regular_B t=.35 y=-.8 z=.35 gr=.92 ry=20 mat=@schatten:#140606:#ffa050:1.6 
 funken n=70 weit=1 zug=.05''')
k('fackelklinge_spur', 'feuer', 'boden', (0, .2), '''
 boden mat=@stein:#4a3a34 y=-.55 ; fussspur mat=@glut:#ff6a08:2:#ffd060 x=-.3 y=-.62 z=.9 rx=-62 rz=8 gr=.6 ; fussspur mat=@glut:#ff6a08:2:#ffd060 x=.2 y=-.42 z=.1 rx=-66 rz=-4 gr=.62 ; fussspur mat=@glut:#ff6a08:2:#ffd060 x=-.15 y=-.4 z=-1.1 rx=-70 gr=.62
 feuer l=.75 b=.2 x=.25 y=-.38 z=-.1 ; feuer l=.6 b=.2 x=-.22 y=-.32 z=-1.2 ; feuer l=.95 b=.2 x=-.42 y=-.6 z=.6 ; feuer l=.5 b=.2 x=.12 y=-.25 z=-2 ; funken n=60 m=0,.2 weit=1 richtung=90 zug=.03''')
k('fackelklinge_asche', 'dunkel', 'wolken', (0, .2), '''
 rauch m=0,.1 weit=1.1 farbe=#6a5a62 dicht=.8 ; haubenmantel y=-.05 gr=.95 z=.1 ; strudel r=1.1 arme=5 windung=.5 breite=.4 kraft=1.2 z=-.3 ; rauch m=0,-.9 weit=.7 farbe=#8a7a80 dicht=1.2 vorn=1 ; funken n=80 weit=1.1 farbe=#ff7a30 richtung=60 zug=.02''')
MOTIVE['haubenmantel'] = lambda: lege(figur('Klinge', 'Idle_Torch_Loop', .3, S.schatten('#120c14', '#ff9a50', 1.2)), 0, -.95, 0, gr=1.05)
k('fackelklinge_kehle', 'dunkel', 'zug:20', (0, 0), '''
 dolch l=1.25 mat=@obsidian:#0e0814:#b080ff:1.6 von=-.55,-.5,.4 bis=.7,.4,.7 rolle=10 gr=1.25 ; schweif pts=-1.05,.3,0|-.3,.72,.1|.5,.5,.1|1.0,-.3,.2 breite=.42 kraft=4 ; schweif pts=-.9,.0,.2|0,.18,.3|.95,-.15,.2 breite=.07 mitte=1 farbe=feuer kraft=9 ; funken n=40 m=.5,.3 weit=.8 zug=.05 farbe=#ff6a50''')
k('fackelklinge_gewitter', 'sturm', 'wirbel', (0, .6), '''
 schwert l=1.45 breit=.12 x=0 y=-.55 z=.3 mat=@metall:#e8ecff:.22 leucht=@glut:#d8ccff:6 gr=1.0 ; blitz a=.1,1.25,.1 b=0,.75,.3 d=.055 aeste=2 ; blitz a=-.9,1.1,0 b=-.02,.4,.3 d=.03 aeste=4 ; blitz a=.95,1.0,0 b=.02,.3,.3 d=.03 aeste=4 ; hand pose=faust aermel=@leder:#3a2030 x=0 y=-1.12 z=.3 ry=180 gr=1.0 ; strudel r=1.1 arme=5 windung=.4 breite=.24 kraft=2 z=-.3 ; schein x=0 y=.8 r=.16 kraft=1.6 kreuz=.8 ; funken n=50 m=0,.5 weit=.9 zug=.05''')
ROT = ('#180205', '#a01422', '#ff9a8c', '#ff9a40')
k('fackelklinge_aderlass', 'feuer', 'tief', (0, .1), '''
 dolch l=1.15 von=.5,.72,.3 bis=-.35,-.35,.6 rolle=10 gr=1.15 mat=@metall:#dfe3ec:.22 leucht=@glut:#ff2a20:3 ; tropfen r=.15 mat=@blut x=-.42 y=-.68 z=.6 ; tropfen r=.085 mat=@blut x=-.12 y=-.5 z=.6 ; tropfen r=.06 mat=@blut x=-.66 y=-.42 z=.5 ; schweif pts=-1.05,.4,0|-.5,-.1,.1|.1,-.42,.2|.95,-.55,.1 breite=.34 farbe=feuer kraft=4 ; funken n=40 m=-.3,-.4 weit=.8 zug=.04''', pal=ROT)
k('fackelklinge_blutzoll', 'feuer', 'strahlen', (0, .2), '''
 hand pose=schale x=-.05 y=-1.2 z=.2 rx=-18 ry=-10 gr=1.35 aermel=@leder:#4a1c1c ; tropfen r=.24 mat=@blut x=.0 y=.38 z=.4 ; reif r=.44 d=.02 mat=@glut:#ff5a40:4 x=0 y=.38 z=.3 rx=66 ; reif r=.44 d=.014 mat=@glut:#ff5a40:4 x=0 y=.38 z=.3 rx=66 ry=0 rz=60 ; schein x=0 y=.38 r=.4 kraft=.5 farbe=#ff4a30 hinten=1 ; funken n=40 m=0,.4 weit=.8''', pal=ROT)
k('fackelklinge_herzblut', 'feuer', 'strahlen', (0, 0), '''
 herz r=.5 y=-.05 z=.3 rz=-8 ; strudel r=1.1 arme=7 windung=.3 breite=.45 farbe=feuer feuer=1 z=-.2 ; schein r=.75 kraft=.6 farbe=#ff3020 hinten=1 ; tropfen r=.06 n=9 kranz=.85 mat=@blut z=.3 ; funken n=90 weit=1.2 zug=.06''', pal=ROT)
# ================================================================== Grenzläufer
k('grenzlaeufer_splitter', 'erde', 'strahlen', (.3, .3), '''
 pfeil l=1.4 kopf=.32 von=.12,.12,.3 bis=.6,.6,.45 gr=1.4 rolle=20 ; pfeil l=.8 kopf=.34 von=.88,.4,.3 bis=1.5,.55,.4 ; pfeil l=.8 kopf=.34 von=.4,.88,.3 bis=.55,1.5,.4 ; pfeil l=.8 kopf=.34 von=.74,.74,.5 bis=1.4,1.4,.8 ; pfeil l=.7 kopf=.3 von=.8,-.1,.2 bis=1.6,-.3,.2 ; pfeil l=.7 kopf=.3 von=-.1,.8,.2 bis=-.3,1.6,.2
 schein x=.2 y=.2 r=.12 kraft=1. ; klinge l=.26 breite=.03 dicke=.02 mat=@holz:#c89a60 n=7 kranz=.2 x=.18 y=.18 z=.4 ; funken n=60 m=.2,.2 weit=.8 zug=.05''')
MOTIVE['klinge'] = lambda l=1., breite=.1, dicke=.03, mat=None: S.klinge(l, blattbreite(breite, .4), dicke, mat or metall())
k('grenzlaeufer_dornen', 'erde', 'boden', (0, .1), '''
 boden mat=@stein:#4f4a34 y=-.72 ; fangfalle x=0 y=-.22 z=.1 rx=-52 gr=1.25 ; schein x=0 y=-.2 r=.3 kraft=.7 farbe=#c0ff70 hinten=1 ; zweig blaetter=5 l=.6 x=-.7 y=-.55 z=.5 rz=30 ; zweig blaetter=5 l=.6 x=.74 y=-.6 z=.5 rz=-34 ; funken n=26 m=0,-.1 weit=.8 farbe=#d8ff90''', pal=('#0e0d05', '#6a6a24', '#e8f0a0', '#ffb070'))
k('grenzlaeufer_boee', 'sturm', 'zug:8', (.35, .1), '''
 strudel r=.75 arme=4 windung=.85 breite=.26 kraft=5 x=.3 y=.08 z=.1 dreh=-1 ; schweif pts=-1.3,.62,0|-.5,.74,.1|.2,.82,.1|.8,.6,.1 breite=.24 mitte=1 kraft=5 ; schweif pts=-1.3,-.3,0|-.7,-.22,.1|-.1,-.42,.1|.5,-.6,.1 breite=.26 mitte=1 kraft=5 keim=3 ; schweif pts=-1.3,-.75,0|-.6,-.68,.1|.1,-.85,.1|.9,-.7,.1 breite=.2 mitte=1 kraft=5 keim=8 ; schweif pts=-1.3,.2,0|-.8,.26,.1|-.3,.2,.1 breite=.18 mitte=1 kraft=5 keim=12
 klinge l=.36 breite=.1 mat=@tuch:#8fae58 x=.1 y=.45 z=.4 rz=-70 ; klinge l=.3 breite=.09 mat=@tuch:#b8983a x=-.55 y=-.1 z=.4 rz=-110 ; klinge l=.32 breite=.09 mat=@tuch:#8fae58 x=.55 y=-.5 z=.5 rz=-40 ; feder l=.5 b=.075 x=-.35 y=-.55 z=.4 rz=-75 ; funken n=50 weit=1.1 zug=.08 richtung=8''')
k('grenzlaeufer_zeichen', 'sturm', 'nacht', (0, .1), '''
 auge farbe=#ffb030 schlitz=0 r=.42 gr=1.05 z=-.1 y=.02 lid=@tuch:#2c2450 ; reif r=.8 d=.035 mat=@glut:#cfc2ff:4 z=.4 ; klinge l=.52 breite=.075 dicke=.03 n=4 kranz=1.0 innen=1 mat=@glut:#cfc2ff:4 z=.4 ; klinge l=.3 breite=.05 dicke=.03 n=4 ab=45 kranz=.93 innen=1 mat=@glut:#cfc2ff:4 z=.4 ; funken n=30 weit=1.1''')
k('grenzlaeufer_falke', 'sturm', 'wirbel', (.1, .1), '''
 falke x=.02 y=.04 z=.2 rx=16 ry=-6 rz=152 gr=.86 ; blitz a=-.95,.95,-.5 b=-.2,-.1,-.3 d=.022 ; blitz a=.95,.9,-.6 b=.6,-.7,-.4 d=.02 ; funken n=36 weit=1. zug=.08 richtung=60''')
k('grenzlaeufer_reifpfeil', 'eis', 'zug:-30', (.3, -.2), '''
 pfeil l=1.6 kopf=.4 von=.8,-.42,.5 bis=1.6,-.86,.8 gr=1.5 rolle=20 mat=@eis:#2a8fe0:#f0fcff:1.2 ; kristall l=.3 r=.06 n=6 streu=.6,.35,.1 x=.0 y=-.3 z=-.2 mat=@eis wirr=60 spiel=.4 ; schweif pts=-1.2,.45,-.2|-.2,.1,0|.7,-.55,-.1 breite=.5 mitte=1 kraft=2 ; schein x=.8 y=-.42 r=.12 kraft=1.4 kreuz=.8 ; funken n=60 m=.4,-.2 weit=.9 zug=.03''')
k('grenzlaeufer_dunst', 'eis', 'wolken', (0, .1), '''
 rauch m=0,.0 weit=1.4 farbe=#d8ecf4 dicht=1.1 ; haube farbe=#2a4a5c augen=#8fe8ff y=.02 z=0 gr=.95 ; rauch m=-.5,-.6 weit=.9 farbe=#e0f2fa dicht=1.3 vorn=1 keim=31 ; rauch m=.7,-.1 weit=.7 farbe=#e0f2fa dicht=1.2 vorn=1 keim=8''')
GIFT = ('#050f05', '#3f7a24', '#c8ff80', '#b080ff')
k('grenzlaeufer_giftpfeil', 'gewebe', 'zug:-60', (.2, -.2), '''
 pfeil l=1.6 kopf=.42 von=.36,-.72,.5 bis=.8,-1.5,.7 gr=1.5 rolle=16 mat=@metall:#2c3a2c:.2 schaft=@holz:#1e1814 feder=#4a6a30 ; tropfen r=.11 mat=@gift x=.5 y=-.82 z=.7 ; tropfen r=.07 mat=@gift x=.12 y=-.72 z=.7 ; tropfen r=.08 mat=@gift x=-.0 y=-.2 z=.6 ; schweif pts=-.75,1.1,-.2|-.3,.3,0|.35,-.8,-.2 breite=.5 mitte=1 kraft=2 ; schein x=.38 y=-.72 r=.2 kraft=.9 farbe=#a0ff50 ; funken n=40 m=.2,-.4 weit=.8 zug=.03''', pal=GIFT)
@S.stoff
def _gift(): q = rand_(.4); return S._bsdf('#3a7a10', 0, .06, .9, leucht=verlauf(q, (0., '#c8ff50'), (.6, '#5ab818'), (1., '#123a04')), leuchtkraft=1.4, kante=0., dunkel=.2, lack=1.)
FEST['gift'] = _gift
k('grenzlaeufer_ranken', 'gewebe', 'boden', (0, .4), '''
 boden mat=@stein:#3c4430 y=-.8 ; dornranke pts=-.7,-.95,.3|-.75,-.3,.3|-.3,.2,.3|-.35,.75,.2|.05,.7,.1 d=.085 n=13 ; dornranke pts=.7,-.95,.3|.7,-.2,.3|.25,.1,.4|.4,.6,.2|.1,.95,.1 d=.085 n=13 ; dornranke pts=.05,-1,.5|-.2,-.5,.6|.2,-.1,.6|-.05,.3,.5 d=.07 n=11 ; dornranke pts=-1.1,-.5,.1|-.95,.2,0|-.7,.7,0 d=.06 n=8 ; schein x=0 y=0 r=.5 kraft=.6 hinten=1 ; funken n=30 weit=1''', pal=GIFT)
k('grenzlaeufer_dornenkleid', 'gewebe', 'strahlen', (0, .1), '''
 brustharnisch mat=@leder:#4a3a28 y=.02 gr=1.05 ; dornranke pts=-.62,.5,.2|-.2,.35,.62|.3,.1,.62|.55,-.15,.3 d=.06 n=12 blatt=3 ; dornranke pts=.62,.5,.2|.2,.3,.66|-.25,-.1,.62|-.5,-.4,.3 d=.06 n=12 blatt=3 ; dornranke pts=-.45,-.75,.3|0,-.5,.62|.45,-.5,.4 d=.05 n=9 blatt=2 ; funken n=30 weit=1''', pal=GIFT)
# ================================================================== Elementarmagier
k('frostsaenger_glut', 'feuer', 'zug:35', (.2, .15), '''
 kugel r=.36 mat=@sonnenhaut:#ff5a08:#ffd870:3 x=.32 y=.22 z=.3 ; flammenzug pts=.5,.35,.1|.0,.05,0|-.6,-.4,-.1|-1.2,-.9,-.2 breite=1.15 farbe=feuer kraft=4 ; strudel r=.62 arme=5 windung=.35 breite=.4 farbe=feuer feuer=1 x=.32 y=.22 z=.1 ; funken n=80 m=.0,.0 weit=1 zug=.06 richtung=38''')
MOTIVE['flammenzug'] = lambda pts=((-.9, -.5), (0, .7), (.9, -.2)), breite=.5, farbe=None, kraft=5., gross=1., keim=1.: flammenzug(pts, breite, farbe, kraft, gross, keim)
k('frostsaenger_feuerhauch', 'feuer', 'tief', (.3, .1), '''
 hand pose=offen aermel=@tuch:#5a2430 x=-1.1 y=-.45 z=.5 rz=-72 ry=-40 gr=1.05 ; feuerkegel x=-.35 y=-.12 z=.3 ; schein x=-.3 y=-.1 r=.2 kraft=1.4 ; licht x=-.3 y=0 z=.9 farbe=#ff9a40 kraft=14 ; funken n=90 m=.4,.1 weit=1 zug=.07 richtung=8''')
MOTIVE['feuerkegel'] = lambda: leer([band([(0, 0, 0), (.55, .06 + d * .45, .05), (1.5, .1 + d * 1.35, .1)], [.18, .7, 1.1], S.flammen(FEUER, 5., 1.1, 3 + d * 7, .8), fein=12) for d in (-.5, -.2, .1, .4)])
k('frostsaenger_flammenkranz', 'feuer', 'nacht', (0, 0), '''
 feuer l=.55 b=.17 n=6 kranz=.62 gr=1 z=.2 ; reif r=.62 d=.02 mat=@glut:#ff9a30:4 z=.1 ; figur name=Magier aktion=Spell_Simple_Idle_Loop mat=@schatten:#160806:#ffa050:1.5 y=-.42 z=.0 gr=.5 ; schein r=.6 kraft=.5 hinten=1 ; funken n=60 weit=1.1 zug=.03''')
MOTIVE['feuer'] = lambda l=1., b=.35, n=5, farben=FEUER, kraft=5.: S_feuer(l, b, farben)
k('frostsaenger_sonnensturz', 'feuer', 'boden', (.3, .6), '''
 boden mat=@stein:#4a3630:#ff5a08:2 y=-.82 ; fels r=.6 mat=@stein:#5a3a2c:#ff7a10:6 x=-.08 y=-.05 z=.3 ; flammenzug pts=-.12,-.15,.1|.3,.45,0|.7,1.0,-.2|1.1,1.5,-.4 breite=1.7 farbe=feuer kraft=4 ; flammenzug pts=-.5,.0,.4|-.1,.6,.2|.3,1.2,0 breite=.6 farbe=feuer kraft=4 keim=5 ; schein x=-.1 y=-.75 r=.4 kraft=1. ; funken n=90 m=0,-.3 weit=1.1 zug=.06''')
k('frostsaenger_blitzfaden', 'sturm', 'tief', (0, 0), '''
 blitz a=-1.05,.6,0 b=-.3,.05,.2 d=.05 aeste=2 ; blitz a=-.3,.05,.2 b=.4,.45,.2 d=.045 aeste=2 ; blitz a=.4,.45,.2 b=1.05,-.35,0 d=.04 aeste=2 ; blitz a=-.3,.05,.2 b=.25,-.65,.2 d=.035 aeste=2 ; kugel r=.1 mat=@glut:#e8e0ff:6 x=-.3 y=.05 z=.25 ; kugel r=.09 mat=@glut:#e8e0ff:6 x=.4 y=.45 z=.25 ; kugel r=.08 mat=@glut:#e8e0ff:6 x=.25 y=-.65 z=.25 
 schein x=-.3 y=.05 r=.16 kraft=1.2 ; schein x=.4 y=.45 r=.14 kraft=1.2 ; schein x=.25 y=-.65 r=.13 kraft=1.2 ; funken n=50 weit=1.1 zug=.04''')
k('frostsaenger_kugelblitz', 'sturm', 'wirbel', (0, 0), '''
 huelle r=.58 kraft=2 hart=1.6 ; kugel r=.2 mat=@glut:#cfc2ff:7 ; blitzstern n=9 ; blitz a=.5,.3,.2 b=1.1,.8,0 d=.024 ; blitz a=-.5,-.3,.2 b=-1.1,-.7,0 d=.024 ; blitz a=-.35,.45,.2 b=-.7,1.1,0 d=.02 ; blitz a=.4,-.4,.2 b=.8,-1.1,0 d=.02 ; schein r=.3 kraft=1.5 ; funken n=50 weit=1.1 zug=.05''')
MOTIVE['blitzstern'] = lambda n=8, r=.55: leer([blitz((0, 0, .1), (math.cos(w) * r, math.sin(w) * r, .25), .022, None, 6., 1, .2, 6) for w in (TAU * i / n for i in range(n))])
k('frostsaenger_sturmschritt', 'sturm', 'zug:0', (0, 0), '''
 figur name=Magier aktion=Sprint_Loop t=.3 mat=@schatten:#0c0820:#d8ccff:2.4 x=.4 y=-.84 z=.3 ry=62 gr=.98 ; figur name=Magier aktion=Sprint_Loop t=.3 mat=@dunst:#8a78f0:.9:1.6 x=-.1 y=-.84 z=0 ry=62 gr=.96 ; figur name=Magier aktion=Sprint_Loop t=.3 mat=@dunst:#6a58d0:.5:1.6 x=-.55 y=-.84 z=-.3 ry=62 gr=.94
 blitz a=-1.1,.5,-.1 b=.4,.1,.2 d=.03 aeste=3 ; blitz a=-1.1,-.5,-.1 b=.4,-.2,.2 d=.026 aeste=3 ; funken n=50 weit=1.1 zug=.09 richtung=0''')
k('frostsaenger_gewitter', 'sturm', 'nacht', (0, .7), '''
 rauch m=0,.85 weit=1.0 farbe=#4a3f86 dicht=1.4 vorn=1 keim=5 ; schweif pts=-1.1,-.72,.2|-.4,-.62,.3|.3,-.75,.3|1.1,-.65,.2 breite=.4 mitte=1 farbe=eis kraft=1.6 ; schweif pts=-1.1,-.92,.4|-.3,-.84,.5|.4,-.95,.5|1.1,-.86,.4 breite=.34 mitte=1 farbe=eis kraft=1.6 keim=6
 blitz a=-.55,.95,0 b=-.65,-.62,.2 d=.05 aeste=5 zack=.12 ; blitz a=.1,1.0,-.1 b=.2,-.6,.1 d=.065 aeste=5 zack=.12 ; blitz a=.7,.95,-.1 b=.75,-.5,0 d=.04 aeste=4 zack=.12 ; schein x=.2 y=-.62 r=.2 kraft=1.4 ; schein x=-.65 y=-.64 r=.14 kraft=1.2 ; funken n=60 m=0,-.4 weit=1 zug=.05''')
k('frostsaenger_erststein', 'erde', 'zug:25', (.2, .2), '''
 fels r=.52 mat=@stein:#8f7a62:#ffb050:3 x=.22 y=.14 z=.4 form=1.05,.95,1 ; fels r=.1 n=9 streu=.6,.5,.3 x=-.4 y=-.3 mat=@stein spiel=.5 ; schweif pts=-1.2,-.3,-.2|-.4,.1,0|.3,.5,.2 breite=.42 mitte=1 kraft=3 ; schweif pts=-1.1,-.9,-.2|-.3,-.4,0|.4,-.15,.2 breite=.42 mitte=1 kraft=3 keim=5 ; funken n=40 m=.2,.1 weit=.9 zug=.05 richtung=28''')
k('frostsaenger_wand', 'erde', 'wolken', (0, .5), '''
 boden mat=@stein:#6a5848 y=-.75 ; felszacken ; rauch m=0,-.85 weit=.8 farbe=#c8a880 dicht=1.1 vorn=1 ; funken n=20 weit=1''')
MOTIVE['felszacken'] = lambda n=7: leer([lege(kristall(1.25 + .35 * math.sin(i * 2.1), .27, S.stein('#6e5642', '#ffb050', 1.2), 6, .32, .1, 20 + i), (i - (n - 1) / 2) * .33, -.95, -.15 + .2 * (i % 2), rz=-(i - (n - 1) / 2) * 3, rx=-6 + 5 * (i % 3)) for i in range(n)])
k('frostsaenger_steinzahn', 'erde', 'boden', (-.3, .4), '''
 boden mat=@stein:#5f4c3c:#ff7a20:3 y=-.72 ; steinzahnreihe ; schein x=.3 y=-.5 r=.3 kraft=.6 ; funken n=50 m=.2,-.3 weit=1 richtung=90 zug=.05''')
MOTIVE['steinzahnreihe'] = lambda: leer([lege(kristall(.45 + i * .27, .1 + i * .045, S.stein('#7a5c42', '#ff8a28', 3.), 6, .6, .1, 40 + i), -.85 + i * .36, -.85, -1.2 + i * .42, rz=-14 + zufall(-6, 6), rx=8) for i in range(6)])
k('frostsaenger_bergschritt', 'erde', 'strahlen', (0, -.4), '''
 boden mat=@stein:#5f4c3c:#ff8a30:4 y=-.68 ; bergfuss y=-.3 z=.2 ; welle r=1.05 breite=.45 y=-.62 kipp=74 kraft=4 ; fels r=.12 n=9 kranz=.85 y=-.45 mat=@stein spiel=.5 ; funken n=60 m=0,-.5 weit=1 zug=.05''')
MOTIVE['bergfuss'] = lambda: leer([lege(fels(.34, S.stein('#8a745e', '#ffa040', 3.), 5, 26, (1, 1.5, 1)), 0, .72, -.1), lege(fels(.36, S.stein('#8a745e', '#ffa040', 3.), 6, 26, (1, 1.1, 1)), 0, .25, 0), lege(fels(.4, S.stein('#8a745e', '#ffa040', 3.), 7, 26, (1.15, .7, 1.5)), 0, -.22, .25)] + [lege(fels(.17, S.stein('#8a745e'), 8 + i, 18, (1, .8, 1.3)), (i - 1) * .27, -.3, .82) for i in range(3)])
k('frostsaenger_lichtfaden', 'licht', 'strahlen', (.6, .5), '''
 hand pose=zupf aermel=@tuch:#e8dcc0 x=-.7 y=-1.02 z=.3 rz=-36 ry=-20 gr=1.05 ; strahl a=-.28,-.32,.5 b=.95,.85,.1 breite=.34 kraft=5 kern=.03 ; faden pts=-.28,-.32,.5|.1,.25,.55|.35,.1,.45|.6,.7,.3|.95,.85,.1 d=.018 farbe=#b2ffe4 kraft=3 ; stern r=.2 mat=@glut:#ffd870:4 x=.8 y=.7 z=.2 innen=.3 dicke=.08 ; schein x=.8 y=.7 r=.2 kraft=1.3 kreuz=1 ; funken n=50 m=.3,.3 weit=.9''')
k('frostsaenger_prisma', 'licht', 'tief', (0, 0), '''
 prisma r=.52 y=-.05 z=.2 ; strahl a=-1.2,-.25,0 b=-.1,.0,.1 breite=.2 kraft=6 kern=.025 ; strahl a=.15,.05,.1 b=1.3,.75,.1 breite=.22 farbe=feuer kraft=4 kern=.02 ; strahl a=.15,.02,.1 b=1.3,.36,.1 breite=.22 farbe=licht kraft=4 kern=.02 ; strahl a=.15,-.02,.1 b=1.3,.0,.1 breite=.22 farbe=gewebe kraft=4 kern=.02 ; strahl a=.15,-.05,.1 b=1.3,-.36,.1 breite=.22 farbe=eis kraft=4 kern=.02 ; strahl a=.15,-.08,.1 b=1.3,-.74,.1 breite=.22 farbe=dunkel kraft=4 kern=.02
 schein x=-.1 y=0 r=.12 kraft=1.3 ; funken n=30 weit=1''')
k('frostsaenger_kristall', 'licht', 'nacht', (0, .1), '''
 kristallgruppe y=-.72 ; reif r=.7 d=.014 mat=@glut:#fff0b4:4 y=.1 rx=68 ; reif r=.9 d=.011 mat=@glut:#ffe0a0:3 y=.1 rx=68 rz=0 ; reif r=.5 d=.016 mat=@glut:#fff0b4:4 y=.1 rx=68 ; schein x=0 y=.1 r=.4 kraft=.7 hinten=1 ; schein x=.05 y=.62 r=.1 kraft=1.3 kreuz=1 ; funken n=50 weit=1.1''')
MOTIVE['kristallgruppe'] = lambda: leer([kristall(1.5, .22, S.eis('#d08a20', '#fff6d0', 1.), 6, .32, .1, 3)] + [lege(kristall(l, .12, S.eis('#d08a20', '#fff6d0', .9), 6, .35, .1, 5 + i), x, .02, .1, rz=w) for i, (l, x, w) in enumerate(((.85, -.18, 22), (.75, .2, -26), (.55, -.3, 44), (.5, .32, -48)))])
# ================================================================== Glutwahrerin
k('glutwahrerin_kerze', 'licht', 'strahlen', (.25, .35), '''
 stab l=2.4 kopf=stern x=.3 y=.38 z=.3 rz=-34 gr=1.15 ; schweif pts=-1.0,.4,0|-.4,.95,.1|.4,.95,.1|1.0,.3,.2 breite=.4 kraft=4 ; schein x=.32 y=.45 r=.24 kraft=1.4 kreuz=1 ; funken n=60 m=.3,.4 weit=.8 zug=.05''')
k('glutwahrerin_rad', 'licht', 'zug:0', (.1, 0), '''
 rad r=.55 x=.15 y=0 z=.2 ry=-26 rx=10 gr=1.05 ; schweif pts=-1.2,.62,-.3|-.5,.75,-.2|.2,.72,0 breite=.26 mitte=1 kraft=4 ; schweif pts=-1.2,-.62,-.3|-.5,-.75,-.2|.2,-.72,0 breite=.26 mitte=1 kraft=4 keim=4 ; schweif pts=-1.2,0,-.3|-.7,.05,-.2|0,0,-.1 breite=.5 mitte=1 kraft=3 keim=7 ; schein x=.15 y=0 r=.2 kraft=1 ; funken n=50 weit=1.1 zug=.06 richtung=0''')
k('glutwahrerin_band', 'feuer', 'tief', (0, 0), '''
 hand pose=schale aermel=@tuch:#e8dcc0 x=-.95 y=-.72 z=.2 rz=-50 ry=-20 gr=.95 ; hand pose=schale links=1 aermel=@tuch:#8a4a3a x=.95 y=.72 z=.2 rz=130 ry=-20 gr=.95 ; schweif pts=-.55,-.35,.5|-.32,.0,.5|-.12,-.18,.5|.08,.16,.5|.28,.02,.5|.55,.4,.5 breite=.3 mitte=1 farbe=feuer kraft=6 ; faden pts=-.55,-.35,.5|-.32,.0,.5|-.12,-.18,.5|.08,.16,.5|.28,.02,.5|.55,.4,.5 d=.024 farbe=#ffc060 kraft=4 ; schein r=.3 kraft=.7 ; funken n=50 weit=.9''')
k('glutwahrerin_kreis', 'licht', 'nacht', (0, 0), '''
 stern r=.24 n=7 kranz=.68 mat=@glut:#ffb030:2.4:#fff0b0 innen=.35 dicke=.1 z=.2 ; reif r=.68 d=.014 mat=@glut:#ffe0a0:3 ; reif r=.4 d=.01 mat=@glut:#ffe0a0:2 ; figur name=Priesterin aktion=Spell_Simple_Idle_Loop y=-.4 z=.1 gr=.46 ; schein r=.5 kraft=.5 hinten=1 ; funken n=40 weit=1.1''')
k('glutwahrerin_laterne', 'feuer', 'nacht', (0, .1), '''
 laterne y=-.08 z=.2 gr=.98 rz=-7 ; rohr pts=-.95,.98|-.5,1.05|.1,.98 r=.05 mat=@holz:#6b4226 ; schein x=0 y=-.1 r=.8 kraft=.55 hinten=1 ; funken n=50 m=0,-.1 weit=.9 zug=.02''')
MOTIVE['rohr'] = lambda pts, r=.05, mat=None, zu=0: S.rohr(pts, r, mat or metall(), zu=bool(zu))
k('glutwahrerin_waage', 'licht', 'nacht', (0, .2), '''
 waage neig=0 gr=.98 y=.05 z=.2 ; kugel r=.17 mat=@sonnenhaut x=-.69 y=.16 z=.25 ; mond r=.17 x=.69 y=.16 z=.25 ; schein x=-.72 y=.16 r=.3 kraft=.7 farbe=#ffb040 ; schein x=.72 y=.16 r=.3 kraft=.6 farbe=#a0b8ff ; schein x=0 y=.6 r=.12 kraft=1.2 kreuz=1 ; funken n=40 weit=1''')
k('glutwahrerin_mondsplitter', 'dunkel', 'nacht', (-.4, .5), '''
 mond r=.42 x=-.5 y=.52 z=-.3 ; kristall l=1.0 r=.13 spitz=.6 mat=@eis:#8a80c8:#ffffff:.9 x=-.1 y=.2 z=.3 rz=-128 ; kristall l=.7 r=.09 spitz=.6 mat=@eis:#8a80c8:#ffffff:.9 x=.1 y=.5 z=.2 rz=-122 ; kristall l=.65 r=.09 spitz=.6 mat=@eis:#8a80c8:#ffffff:.9 x=-.4 y=-.1 z=.2 rz=-134 
 schweif pts=-.6,.5,0|0,.05,.1|.85,-.6,.2 breite=.4 mitte=1 kraft=3 ; schein x=.7 y=-.4 r=.12 kraft=1.2 kreuz=.8 ; funken n=40 m=.2,0 weit=.9 zug=.04 richtung=-36''')
k('glutwahrerin_neumond', 'dunkel', 'nacht', (0, .3), '''
 mond r=.56 mat=@schatten:#030106:#c8a0ff:5 y=.32 z=-.1 ; figur name=Priesterin aktion=Crouch_Idle_Loop mat=@schatten:#0a0614:#b080ff:1.4 y=-.95 z=.3 gr=.66 ry=0 ; welle r=.8 breite=.4 y=-.86 kipp=76 kraft=3 ; schein x=0 y=.32 r=.7 kraft=.5 hinten=1 ; funken n=30 weit=1''')
k('glutwahrerin_spruch', 'licht', 'nacht', (0, .3), '''
 boden mat=@stein:#6a5a44 y=-.8 ; strahl a=0,1.4,0 b=0,-.75,.1 breite=.9 kraft=5 kern=.07 ; strahl a=-.62,1.4,-.3 b=-.62,-.62,-.2 breite=.34 kraft=3 kern=.02 ; strahl a=.62,1.4,-.3 b=.62,-.62,-.2 breite=.34 kraft=3 kern=.02 ; welle r=.62 breite=.35 y=-.74 kipp=76 kraft=5 ; welle r=1 breite=.3 y=-.74 kipp=76 kraft=3 ; schein x=0 y=-.72 r=.25 kraft=1.6 ; funken n=70 m=0,-.3 weit=1 richtung=90 zug=.05''')
k('glutwahrerin_urteil', 'licht', 'strahlen', (0, .3), '''
 schwert l=1.5 breit=.14 x=0 y=.62 z=.3 rz=180 mat=@metall:#f4e8c8:.22 leucht=@glut:#ffd060:5 gr=1.05 ; reif r=.66 d=.03 mat=@gold y=.12 z=0 ; stern r=.14 n=8 kranz=.66 mat=@glut:#ffc040:3 y=.12 z=.05 dicke=.05 ; schein x=0 y=-.9 r=.2 kraft=1.4 ; schein x=0 y=.12 r=.6 kraft=.4 hinten=1 ; funken n=50 m=0,-.5 weit=.9 zug=.05''')
# ================================================================== Fadenheilerin
k('fadenheilerin_nadel', 'gewebe', 'zug:-40', (.3, -.3), '''
 nadel l=1.9 d=.085 von=.72,-.68,.7 bis=1.5,-1.4,1 mat=@metall:#eef2f6:.14 ; faden pts=-.62,.7,.1|-.95,.35,0|-.4,.1,.1|-.7,-.4,0|-1.1,-.3,0 d=.028 farbe=#7fffd0 kraft=3 ; schein x=.72 y=-.68 r=.14 kraft=1.6 kreuz=1.2 ; schweif pts=-.9,1.1,-.2|.0,.25,0|.75,-.55,.3 breite=.2 mitte=1 kraft=3 ; funken n=40 m=.6,-.6 weit=.7 zug=.05''')
k('fadenheilerin_lebensband', 'gewebe', 'tief', (0, 0), '''
 herz r=.3 x=-.58 y=-.42 z=.2 rz=8 ; herz r=.26 x=.62 y=.5 z=.1 rz=-8 mat=@edelstein:#2a7a68:#b2ffe4:.8 ; seil pts=-.5,-.3,.3|-.42,-.02,.3|-.18,-.12,.3|-.02,.14,.3|.2,.06,.3|.36,.32,.3|.55,.45,.2 d=.05 farbe=#ff4a4a leucht=1.6 ; schein x=-.58 y=-.42 r=.35 kraft=.6 farbe=#ff5a4a ; funken n=60 weit=.9 farbe=#ff8a80''')
k('fadenheilerin_muster', 'gewebe', 'tief', (0, 0), '''
 tuchstueck rx=-24 gr=1.05 y=-.05 ; schere auf=20 x=.42 y=.18 z=.55 rz=118 gr=.72 ; schein x=-.1 y=-.02 r=.1 kraft=1. ; funken n=24 weit=1''')
MOTIVE['tuchstueck'] = lambda: leer([platte([(-.95, -.8), (.9, -.85), (.95, .75), (-.9, .8)], .02, S.tuch('#2f6f66'), 0)] + [rohr([(math.cos(w) * .62 * (1 + .28 * math.cos(5 * w)), math.sin(w) * .6 * (1 + .28 * math.cos(5 * w)), .04) for w in (TAU * (i + a) / 34 for a in (0, .28, .55))], .018, S.glut('#c8ffe8', 3), seg=6, fein=3) for i in range(34)])
k('fadenheilerin_kokon', 'gewebe', 'strahlen', (0, 0), '''
 kokon h=.82 z=.1 ; faden pts=-1.1,1.0,-.2|-.3,.6,.1|.2,.4,.3 d=.014 kraft=2 ; faden pts=1.1,1.0,-.2|.3,.7,.1|-.1,.5,.3 d=.014 kraft=2 ; faden pts=-1.1,-.9,-.2|-.3,-.5,.1|.2,-.3,.3 d=.014 kraft=2 ; faden pts=1.1,-.9,-.2|.3,-.6,.1|-.1,-.4,.3 d=.014 kraft=2 ; schein r=.75 kraft=.5 hinten=1 ; funken n=40 weit=1''')
k('fadenheilerin_spindel', 'gewebe', 'wirbel', (0, 0), '''
 spindel leucht=.6 y=-.02 z=.2 rz=-20 gr=1.1 ; strudel r=.95 arme=4 windung=.6 breite=.16 kraft=4 kipp=60 ; faden pts=.26,.85,.2|.8,.7,.1|.9,.1,.3|.3,-.2,.6|-.5,-.1,.5|-.95,.3,0|-.7,.8,-.2 d=.02 kraft=3 ; funken n=40 weit=1 zug=.03''')
k('fadenheilerin_schnitt', 'licht', 'strahlen', (0, .2), '''
 schere auf=32 y=-.18 z=.2 gr=1.12 l=1.2 mat=@glut:#ffb838:2:#fff4c8 ; schweif pts=-.95,.3,.1|-.4,.75,.2|0,.6,.3 breite=.3 kraft=4 ; schweif pts=0,.6,.3|.4,.75,.2|.95,.3,.1 breite=.3 kraft=4 keim=4 ; schein x=0 y=.3 r=.16 kraft=1.4 kreuz=1 ; funken n=60 m=0,.4 weit=.9 zug=.06''')
SAAT = ('#0a1004', '#5a7a24', '#e0ffa0', '#ffb070')
k('fadenheilerin_dornsaat', 'erde', 'boden', (0, .3), '''
 boden mat=@stein:#5a4630 y=-.6 ; samen x=-.6 y=-.42 z=.3 gr=.8 rz=16 ; samen x=.05 y=-.5 z=.7 gr=1.05 ; samen x=.68 y=-.4 z=.2 gr=.75 rz=-14 ; funken n=40 m=0,-.1 weit=1 richtung=90 zug=.02''', pal=SAAT)
def _samen():
    t = [lege(kugel(.2, S.holz('#7a4a28'), 4, form=lambda c: V((c.x * .8, c.y * 1.2, c.z * .8))), 0, 0)] + [rohr([(0, .15, 0), (.05 * s, .45, .05), (.28 * s, .62 + .1 * s, .05), (.24 * s, .9, 0)], [.05, .04, .03, .002], S.holz('#4a7a34'), seg=9) for s in (-1, 1)]
    return leer(t + [rohr([(.1 * s, .5 + .15 * i, .05), (.24 * s, .56 + .15 * i, .1)], [.03, .001], metall('#e8d8a0', .4), seg=6) for s in (-1, 1) for i in range(2)] + [lege(klinge(.4, blattbreite(.09, .4), .02, S.tuch('#7fb050'), n=12), 0, .3, .05, rz=s * 50, rx=20) for s in (-1, 1)])
MOTIVE['samen'] = _samen
k('fadenheilerin_beet', 'erde', 'boden', (0, .5), '''
 boden mat=@stein:#4a3a26 y=-.72 ; zweig l=1.3 blume=#ffd040 x=-.02 y=-.05 z=.3 ; zweig l=1.05 blume=#ffffff x=-.6 y=-.22 z=.1 rz=12 farbe=#8fb860 ; zweig l=1.05 blume=#c090ff x=.6 y=-.2 z=.1 rz=-12 farbe=#5f9a58 ; schein x=0 y=-.1 r=.8 kraft=.4 hinten=1 ; funken n=50 weit=1''', pal=SAAT)
k('fadenheilerin_wildwuchs', 'erde', 'strahlen', (0, 0), '''
 baum h=1.5 mat=@holz:#6b4a2c krone=@glut:#6ab030:1.3:#d0ff80 keim=5 y=-.62 z=0 blatt=.07 ; wurzelkranz y=-.62 ; welle r=1 breite=.35 y=-.66 kipp=74 kraft=3 ; funken n=60 weit=1.1''', pal=SAAT)
MOTIVE['wurzelkranz'] = lambda: leer([rohr([(0, .1, 0), (math.cos(w) * .4, .08, math.sin(w) * .4), (math.cos(w) * .8, -.1 + zufall(0, .25), math.sin(w) * .7), (math.cos(w) * 1.15, -.15, math.sin(w) * 1.)], [.11, .08, .05, .005], S.holz('#6b4a2c'), seg=9) for w in (.2, .9, 1.57, 2.3, 2.95, 4., 5.4)])
k('fadenheilerin_ahninnen', 'licht', 'nacht', (0, .3), '''
 geist farbe=gewebe x=-.55 y=-.02 z=0 gr=.78 ; geist farbe=licht x=0 y=.1 z=.3 gr=.95 ; geist farbe=eis x=.55 y=-.02 z=0 gr=.78 ; funken n=50 weit=1.1''')
# ================================================================== Schattenweberin
k('schattenweberin_dorn', 'gewebe', 'zug:-45', (.2, -.2), '''
 dolch l=1.35 mat=@metall:#2c3a34:.18 leucht=@glut:#a0ff50:5 von=-.5,.55,.3 bis=.55,-.5,.6 rolle=8 gr=1.2 ; tropfen r=.12 mat=@gift x=.66 y=-.78 z=.6 ; tropfen r=.07 mat=@gift x=.36 y=-.62 z=.6 ; schweif pts=-1.1,.6,-.1|-.4,.35,0|.7,-.5,.2 breite=.5 mitte=1 kraft=2 ; schein x=.62 y=-.6 r=.16 kraft=1.1 farbe=#a0ff50 ; funken n=40 m=.5,-.5 weit=.7 zug=.03''', pal=GIFT)
k('schattenweberin_finsternis', 'dunkel', 'nacht', (0, .1), '''
 mond r=.62 mat=@schatten:#020104:#6a30b0:1.5 z=.1 y=.05 ; reif r=.65 d=.03 mat=@glut:#ffd0a0:5 z=0 y=.05 ; strahlenkranz y=.05 z=-.1 ; schein x=.44 y=.52 r=.12 kraft=1.8 farbe=#ffe8d0 kreuz=1.2 ; schein x=0 y=.05 r=.85 kraft=.5 hinten=1 ; funken n=30 weit=1.2''')
MOTIVE['strahlenkranz'] = lambda n=26: leer([lege([lege(klinge(zufall(.25, .75), lambda q: .03 * (1 - q), .01, S.glut('#b070ff', 1.8)), 0, .64)], rz=360 * i / n + zufall(-5, 5)) for i in range(n)])
k('schattenweberin_fluch', 'gewebe', 'tief', (0, 0), '''
 netz r=1.1 speichen=8 ringe=5 d=.018 mat=@glut:#a0f060:2 z=-.1 ; auge farbe=#a0ff40 schlitz=.9 r=.3 lid=@tuch:#1c2a1c gr=1.1 z=.0 ; kugel r=.06 mat=@glut:#d0ff80:5 n=8 kranz=.72 z=.1 ; schein r=.5 kraft=.4 farbe=#80ff40 ; funken n=30 weit=1''', pal=GIFT)
k('schattenweberin_schleier', 'dunkel', 'wolken', (0, .1), '''
 figur name=Nachtelbpriesterin aktion=Walk_Loop t=.3 mat=@schatten:#1a0a2c:#d0a0ff:2 y=-1.0 z=0 gr=1.1 ry=25 ; schweif pts=-1.2,-.75,.6|-.4,-.45,.8|.3,-.85,.8|1.2,-.55,.6 breite=.7 mitte=1 kraft=2.6 ; schweif pts=-1.2,-.15,.4|-.3,.15,.6|.3,-.25,.6|1.2,.05,.4 breite=.5 mitte=1 kraft=2 keim=4 ; schweif pts=1.2,.6,.3|.3,.3,.5|-.3,.6,.5|-1.2,.35,.3 breite=.3 mitte=1 kraft=1.6 keim=9
 rauch m=0,-1 weit=1 farbe=#7a4ab8 dicht=1.2 vorn=1 ; funken n=40 weit=1''')
k('schattenweberin_brut', 'gewebe', 'nacht', (0, .2), '''
 netz r=1.3 speichen=8 ringe=5 d=.012 mat=@glut:#5ac0a0:1.1 z=-.5 ; spinne gr=.92 panzer=@metall:#4a3866:.2 zeichen=@glut:#86ffc0:5 x=.05 y=.2 z=.3 rx=-38 rz=8 ; spinne gr=.55 panzer=@metall:#4a3866:.2 zeichen=@glut:#86ffc0:4 x=-.58 y=-.52 z=.5 rx=-38 rz=26 ; spinne gr=.55 panzer=@metall:#4a3866:.2 zeichen=@glut:#86ffc0:4 x=.6 y=-.56 z=.5 rx=-38 rz=-24 ; funken n=20 weit=1''')
k('schattenweberin_seuche', 'gewebe', 'boden', (0, .3), '''
 boden mat=@stein:#2a2c30 y=-.85 ; pilz h=.95 farbe=#4a2a7a leucht=@glut:#a0ff50:3 x=.05 y=.12 z=.3 ; pilz h=.6 farbe=#4a2a7a leucht=@glut:#a0ff50:3 x=-.62 y=-.22 z=.2 rz=10 ; pilz h=.5 farbe=#4a2a7a leucht=@glut:#a0ff50:3 x=.68 y=-.32 z=.3 rz=-12 ; schein x=0 y=-.1 r=.6 kraft=.4 farbe=#80ff40 ; funken n=90 m=0,-.1 weit=1 richtung=90''', pal=GIFT)
k('schattenweberin_schritt', 'dunkel', 'tief', (0, 0), '''
 schlund r=.45 x=-.52 y=.05 z=-.3 ry=30 ; figur name=Nachtelbpriesterin aktion=Sprint_Loop t=.25 mat=@schatten:#0a0414:#c890ff:2.6 x=.32 y=-.85 z=.3 ry=60 gr=1.0 ; schweif pts=-.6,.3,-.1|-.1,.3,0|.4,.35,.1 breite=.34 mitte=1 kraft=3 ; schweif pts=-.6,-.3,-.1|-.1,-.3,0|.4,-.4,.1 breite=.34 mitte=1 kraft=3 keim=5 ; funken n=40 weit=1 zug=.05 richtung=0''')
k('schattenweberin_koenigin', 'gewebe', 'nacht', (0, .5), '''
 netz r=1.4 speichen=9 ringe=5 d=.012 mat=@glut:#5ac0a0:1 z=-.7 ; spinne gr=1.25 panzer=@metall:#2f2442:.2 zeichen=@glut:#ff5a70:5 y=.05 z=.0 rx=-52 rz=180 ; krone gebrochen=1 gr=.62 x=0 y=.5 z=1. rz=-10 mat=@gold ; schein x=0 y=.1 r=.8 kraft=.35 hinten=1 ; funken n=24 weit=1''')
BLUT = ('#14020a', '#8a1230', '#ff9aa0', '#b070ff')
k('schattenweberin_blutfaden', 'dunkel', 'tief', (0, 0), '''
 hand pose=kralle mat=@haut:#6c5a92 aermel=@tuch:#241536 x=-.75 y=-.98 z=.3 rz=-36 ry=165 gr=1.1 ; seil pts=1.2,.95,-.2|.7,.35,.1|.2,.5,.3|.0,.0,.5|-.35,-.1,.6 d=.05 farbe=#ff2a3a leucht=1.5 ; seil pts=1.2,.2,-.2|.6,-.05,.1|.25,-.45,.4|-.2,-.25,.6 d=.035 farbe=#ff2a3a leucht=1.3 ; tropfen r=.08 mat=@blut x=.25 y=-.75 z=.4 ; tropfen r=.06 mat=@blut x=.68 y=.05 z=.3 ; schein x=-.3 y=-.15 r=.25 kraft=.9 farbe=#ff4050 ; funken n=40 weit=1 farbe=#ff7080''', pal=BLUT)
k('schattenweberin_blutmond', 'dunkel', 'nacht', (0, .2), '''
 mond r=.72 mat=@blutmond y=.12 z=-1 ; figur name=Nachtelbpriesterin aktion=Idle_Torch_Loop mat=@schatten:#0c0208:#ff5060:2 y=-1.05 z=.3 gr=.98 ; schein x=0 y=.12 r=.9 kraft=.6 farbe=#ff2a30 hinten=1 ; tropfen r=.05 n=8 streu=.9,.4,.2 y=-.1 mat=@blut ; funken n=40 weit=1.1 farbe=#ff5060''', pal=BLUT)
