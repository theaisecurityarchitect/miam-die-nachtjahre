"""Fähigkeiten: je Zeile Kennung, Element, Hintergrund, Lichtmitte, Szene (Sprache: symbol_szene.py)."""
from symbol_szene import *
def k(id, el, grund, mitte, text, **o): bild('Koennen/' + id, el, grund, mitte, **o)(lambda: szene(text))

# ================================================================== Schildwacht
k('schildwacht_stoss', 'erde', 'zug:42', (.35, .35), '''
 speer l=3.6 kopf=1.3 breit=.31 von=.74,.76,.55 bis=1.4,1.44,.9 leucht=@glut:#ffb050:3 rolle=8 mat=@metall:#e8ecf4:.24
 schweif pts=-1.3,-.6,-.4|-.25,.35,-.1|.85,1.25,.3 breite=.3 mitte=1 kraft=3 ; schweif pts=-.6,-1.3,-.4|.35,-.25,-.1|1.25,.85,.3 breite=.3 mitte=1 kraft=3 keim=5
 schein x=.76 y=.78 r=.1 kraft=1.1 kreuz=.8 ; funken n=60 m=.7,.7 weit=.8 zug=.05''')
k('schildwacht_ramme', 'erde', 'zug:12', (.4, .1), '''
 schild farbe=#7a3d26 x=.12 y=.1 z=.1 ry=38 rz=-14 gr=.95
 schweif pts=-1.3,.62,-.5|-.6,.6,-.3|.2,.75,-.2 breite=.34 mitte=1 kraft=3 ; schweif pts=-1.3,.0,-.5|-.6,-.02,-.3|.1,.0,-.2 breite=.4 mitte=1 kraft=3 keim=4 ; schweif pts=-1.3,-.6,-.5|-.6,-.62,-.3|.2,-.7,-.2 breite=.34 mitte=1 kraft=3 keim=8
 fels r=.12 n=14 streu=1.,.25,.5 y=-.8 z=.2 mat=@stein spiel=.5 ; schein x=.72 y=.2 r=.2 kraft=1. ; funken n=70 m=.7,.15 weit=.8 zug=.06''')
k('schildwacht_erdruf', 'erde', 'strahlen', (0, -.2), '''
 boden mat=@stein:#6b5444:#ff6a10:4 y=-.62
 fels r=.3 n=9 kranz=.62 gr=1 y=-.36 z=-.2 rx=-58 mat=@stein:#7d654f wirr=9 spiel=.3 form=.6,1.9,.6
 welle r=.95 breite=.4 y=-.42 kipp=70 kraft=4 ; hand pose=faust aermel=@metall:#8a8f9c:.3 y=.42 z=.35 rz=180 ry=18 gr=1.05
 licht x=0 y=-.5 z=.6 farbe=#ff9a40 kraft=22 ; schein x=0 y=-.42 r=.22 kraft=1.4 ; funken n=60 m=0,-.4 weit=1 zug=.05''')
k('schildwacht_standhaft', 'licht', 'strahlen', (0, .1), '''
 huelle r=1.0 kraft=1.5 hart=2.6 z=-.2 ; schild farbe=#a8793a z=.1 y=.06 gr=.86 leucht=@glut:#fff0b4:4
 schein x=0 y=.18 r=.16 kraft=1.2 kreuz=1 ; funken n=40 weit=1.1''')
k('schildwacht_ondotarna', 'erde', 'boden', (.2, .5), '''
 boden mat=@stein:#5a463a:#ff5a08:4 y=-.75
 fels r=.5 x=.18 y=.12 z=.4 mat=@stein:#75604e:#ff5a08:3.5 ; fels r=.27 x=-.62 y=.42 z=0 mat=@stein:#75604e:#ff5a08:3.5 ; fels r=.2 x=.78 y=.68 z=-.4 mat=@stein:#6a5646
 fels r=.13 x=-.32 y=-.36 z=.5 mat=@stein:#6a5646 ; fels r=.11 n=12 streu=1,.12,.5 y=-.7 mat=@stein spiel=.6
 flammenzug pts=.75,1.5,-.4|.5,.8,-.2|.2,.0,.0 breite=1.25 farbe=feuer kraft=3 ; flammenzug pts=-.3,1.3,-.5|-.45,.8,-.3|-.62,.32,-.2 breite=.66 farbe=feuer kraft=3 keim=5
 funken n=70 m=.1,-.5 weit=1 zug=.05 farbe=#ffb060''')
# ================================================================== Fackelklinge
k('fackelklinge_schnitt', 'feuer', 'zug:30', (0, .1), '''
 schweif pts=-1.05,-.6,-.1|-.85,.35,0|-.1,.86,.1|.62,.62,.2|.9,.1,.3 breite=.85 farbe=feuer kraft=8 keim=2 ; schweif pts=-.7,-1.1,-.2|-.5,-.2,-.1|.1,.2,0|.62,.0,.1|.82,-.35,.2 breite=.4 farbe=feuer kraft=5 keim=9
 schwert l=1.75 breit=.16 leucht=@glut:#ffa030:5 mat=@metall:#e8ecf4:.26 von=-.5,-.68,.4 bis=.9,.3,.7 rolle=8 gr=1.08 ; funken n=70 m=.6,.3 weit=.9 zug=.05''')
k('fackelklinge_sprung', 'feuer', 'nacht', (.1, 0), '''
 flammenzug pts=.55,-.25,-.4|.3,.55,-.4|-.35,.7,-.4|-.85,.0,-.4|-1.0,-1.0,-.4 breite=.9 farbe=feuer kraft=4 ; flammenzug pts=.75,-.6,-.5|.6,.35,-.5|0,.9,-.5|-.7,.55,-.5|-1.1,-.3,-.5 breite=.5 farbe=feuer kraft=3 keim=6
 figur name=Klinge aktion=Sword_Dash t=.5 mat=@schatten:#140606:#ff8a30:1.6 x=.42 y=-.8 z=.3 ry=50 rz=-14 gr=.95
 funken n=80 m=-.2,.2 weit=1 zug=.05''')
k('fackelklinge_wirbel', 'feuer', 'wirbel', (0, 0), '''
 strudel r=1.05 arme=5 windung=.55 breite=.62 farbe=feuer kraft=5 feuer=1 ; schwert l=.85 breit=.09 n=3 kranz=.12 z=.4 leucht=@glut:#ffb040:4 mat=@metall:#d8dce4:.15
 funken n=110 weit=1.2 zug=.05 ; schein r=.2 kraft=1.2''')
k('fackelklinge_schatten', 'dunkel', 'tief', (0, .2), '''
 haube farbe=#1c1220 augen=#ff5a10 y=-.08 z=.1 gr=1.02 saum=@metall:#5a4a58:.35
 flammenzug pts=-.6,-1.1,-.2|-.95,-.2,-.2|-.6,.6,-.2|-.1,1.1,-.2 breite=.7 kraft=1.6 ; flammenzug pts=.6,-1.1,-.2|.95,-.2,-.2|.6,.6,-.2|.1,1.1,-.2 breite=.7 kraft=1.6 keim=4
 funken n=26 weit=1.2 farbe=#ff7a28 richtung=90 zug=.02''', saum=1.3)
k('fackelklinge_tausend', 'feuer', 'nacht', (0, 0), '''
 fackel l=1. flamme=.5 n=7 kranz=.78 innen=1 z=0 gr=.9 ; figur name=Klinge aktion=Sword_Idle mat=@schatten:#140606:#ffb050:1.6 y=-.36 z=.2 gr=.44 ; schein r=.5 kraft=.9 farbe=#ff8a30 hinten=1
 funken n=110 weit=1.1 zug=.04''')
# ================================================================== Grenzläufer
k('grenzlaeufer_pfeil', 'sturm', 'zug:45', (.2, .2), '''
 pfeil l=1.55 kopf=.38 von=.74,.76,.4 bis=1.4,1.44,.6 rolle=20 gr=1.7
 schweif pts=-1.2,-.5,-.3|-.2,.45,-.1|.9,1.4,.1 breite=.24 mitte=1 kraft=3 ; schweif pts=-.5,-1.2,-.3|.45,-.2,-.1|1.4,.9,.1 breite=.24 mitte=1 kraft=3 keim=6
 funken n=36 m=.6,.6 weit=.8 zug=.08 richtung=45''')
k('grenzlaeufer_faecher', 'sturm', 'strahlen', (0, -.4), '''
 pfeil l=1.55 kopf=.34 n=5 faecher=104 y=-.95 z=.1 gr=1.12 mat=@metall:#d8dcf0:.18 leucht=@glut:#b9a7ff:2
 funken n=50 m=0,.1 weit=1.1 zug=.07 ; schein x=0 y=-.95 r=.35 kraft=1.6''')
MOTIVE['pfeilfaecher'] = lambda n=5, winkel=104., r=1.72, l=1.5, kopf=.34, leucht=None: leer([lege([lege(pfeil(l, None, '#d8d2e8', kopf, leucht=leucht), 0, r)], rz=-(i / (n - 1) - .5) * winkel, z=-abs(i / (n - 1) - .5) * .3) for i in range(n)])
k('grenzlaeufer_faecher', 'sturm', 'strahlen', (0, -.7), '''
 pfeilfaecher y=-1.05 z=.1 r=1.78 winkel=62 l=1.7 kopf=.42 ; funken n=50 m=0,.1 weit=1.1 zug=.07 ; schein x=0 y=-1 r=.4 kraft=1.8''')
k('grenzlaeufer_blitz', 'sturm', 'nacht', (.1, .1), '''
 pfeil l=2.1 kopf=.46 von=.68,-.72,.6 bis=1.4,-1.46,1. rolle=30 gr=1.2 leucht=@glut:#d8ccff:5
 blitz a=-1,1,-.1 b=.75,-.8,.4 d=.055 aeste=6 zack=.2 ; blitz a=-.4,1.1,-.1 b=.7,-.7,.5 d=.03 aeste=3 zack=.24 ; blitz a=-1.1,.2,-.1 b=.6,-.7,.5 d=.03 aeste=3 zack=.24
 schein x=.66 y=-.7 r=.16 kraft=1.6 kreuz=.8 ; funken n=50 m=.6,-.6 weit=.8 zug=.06''')
k('grenzlaeufer_nebel', 'eis', 'wolken', (0, .2), '''
 rauch m=0,.2 weit=1.2 farbe=#a8d8ec dicht=1 ; figur name=Bogenschuetze aktion=Sprint_Loop t=.3 mat=@schatten:#06101c:#8fd6ff:1.2 y=-.86 z=.1 ry=52 gr=.98
 rauch m=-.2,-1.0 weit=.75 farbe=#9fd0e6 dicht=1.2 vorn=1 keim=77 ; funken n=30 weit=1''')
k('grenzlaeufer_nandemar', 'sturm', 'nacht', (.2, .6), '''
 boden mat=@stein:#4a4460 y=-.8
 pfeil l=1.1 kopf=.24 n=11 streu=.85,.45,.6 rz=160 y=.25 mat=@metall:#d8dcf0:.18 leucht=@glut:#a890ff:2.5
 welle r=.5 breite=.24 x=.3 y=-.72 kipp=74 kraft=4 ; welle r=.36 breite=.2 x=-.5 y=-.66 kipp=74 kraft=3 ; pfeil l=1.1 kopf=.2 x=.3 y=-.75 z=.4 rz=162 gr=1.1 ; pfeil l=1.1 kopf=.2 x=-.5 y=-.72 z=.2 rz=158
 funken n=60 m=0,.2 weit=1.2 zug=.09 richtung=70''')
# ================================================================== Elementarmagier
k('frostsaenger_nadel', 'eis', 'tief', (0, .35), '''
 kristall l=1.5 r=.13 spitz=.66 fuss=.3 x=.02 y=-.5 z=.5 rz=-16 mat=@eis:#1a7fd0:#e8fbff:1.1 ; hand pose=schale aermel=@tuch:#2c4a78 x=-.16 y=-1.3 z=.3 rx=-14 rz=-8 gr=1.3 ry=-14 
 reif r=.3 d=.016 mat=@glut:#8fd6ff:3 x=.05 y=-.1 z=.5 rx=72 ; reif r=.2 d=.012 mat=@glut:#8fd6ff:3 x=.14 y=.3 z=.5 rx=72
 schein x=.48 y=.98 r=.12 kraft=1.4 kreuz=1 ; funken n=36 m=.1,.2 weit=.8''')
k('frostsaenger_speer', 'eis', 'zug:45', (.2, .2), '''
 eisspeer von=1.05,1.1,-.5 bis=-.6,-.66,.5 ; fels r=.08 n=10 streu=.45,.4,.4 x=-.5 y=-.6 z=.5 mat=@eis spiel=.5
 schweif pts=-.95,-.3,.4|.0,.55,0|.9,1.35,-.8 breite=.22 mitte=1 kraft=2 ; schweif pts=-.3,-.95,.4|.55,0,0|1.35,.9,-.8 breite=.22 mitte=1 kraft=2
 schein x=-.62 y=-.7 r=.12 kraft=1.2 kreuz=.8 ; funken n=50 m=-.55,-.6 weit=.7 zug=.04''')
MOTIVE['eisspeer'] = lambda: leer([klinge(2.3, lambda q: .24 * min(1, q / .62 + .12) if q < .62 else .24 * (1 - (q - .62) / .38), .16, eis(kraft=1.), n=12)] + [lege(kristall(.62, .1, eis(), keim=i), .1 * (-1) ** i, .2 + i * .2, .05, rz=-(-1) ** i * 38, rx=10) for i in range(6)])
k('frostsaenger_atem', 'eis', 'strahlen', (0, 0), '''
 kristall l=.75 r=.12 n=14 kranz=.42 wirr=8 spiel=.35 mat=@eis:#1470c4:#e0f8ff:1 ; kristall l=.5 r=.09 n=10 kranz=.36 z=.3 wirr=12 spiel=.3 mat=@eis:#1a86d8:#f0fcff:1.1 ab=17
 flocke r=.42 z=.5 d=.028 mat=@glut:#c4f0ff:2.4 ; schein r=.3 kraft=1. ; funken n=70 weit=1.2 zug=.05''')
k('frostsaenger_klarheit', 'licht', 'strahlen', (0, 0), '''
 auge farbe=#4fb4ff r=.56 z=.0 gr=1.6 y=-.05 lid=@haut:#c99c86 ; stern r=.28 mat=@glut:#fff4c8:5 zacken=8 innen=.22 dicke=.05 y=-.05 z=1.0
 schein x=0 y=-.05 r=.13 kraft=1.4 kreuz=2 ; funken n=34 weit=1.1''')
k('frostsaenger_hagel', 'eis', 'boden', (.2, .7), '''
 boden mat=@eis:#0d3f74:#8fd0f0:.5 y=-.85 ; kristall l=1.15 r=.17 spitz=.5 x=.35 y=.72 z=.5 rz=160 ; kristall l=.85 r=.13 spitz=.5 x=-.4 y=.98 z=.2 rz=162 ; kristall l=.6 r=.1 spitz=.5 x=-.75 y=.3 z=.1 rz=160 ; kristall l=.7 r=.1 spitz=.5 x=.95 y=1.0 z=-.3 rz=160 ; kristall l=.5 r=.08 spitz=.5 x=-.1 y=.15 z=-.2 rz=160
 kristall l=.4 r=.09 n=11 faecher=150 x=.0 y=-.82 z=.3 spiel=.4 ; fels r=.06 n=12 streu=.7,.2,.4 y=-.5 z=.4 mat=@eis spiel=.5 ; schein x=0 y=-.66 r=.22 kraft=1.4 ; funken n=60 m=0,-.2 weit=1.1 zug=.08 richtung=70''')
# ================================================================== Glutwahrerin
k('glutwahrerin_funke', 'licht', 'tief', (0, .25), '''
 hand pose=schale aermel=@tuch:#e8dcc0 x=-.12 y=-1.3 z=.3 rx=-14 rz=-4 gr=1.25 ry=-14 ; stern r=.36 mat=@glut:#ff9a18:2.6:#fff0a0 zacken=8 innen=.3 dicke=.12 x=.05 y=.38 z=.3 rz=12
 faden pts=.05,.32,.3|.5,.55,.2|.62,.05,.1|.1,-.18,.2|-.5,.05,.2|-.72,.6,0|-.2,.95,-.1 d=.018 farbe=#ffd98a ; licht x=.05 y=.3 z=.7 farbe=#ffd070 kraft=16 ; schein x=.05 y=.38 r=.2 kraft=.6 kreuz=1 ; funken n=60 m=0,.3 weit=.8''')
k('glutwahrerin_lanze', 'licht', 'zug:45', (-.6, -.6), '''
 sonne r=.36 x=-.62 y=-.64 z=-.1 ; speer l=2.6 kopf=1.05 breit=.27 mat=@glut:#f08a10:2.2:#ffe080 leucht=@glut:#fff0b0:6 schaft=@glut:#ffc850:3 von=.7,.72,.5 bis=1.6,1.64,1.4 rolle=10 
 strahl a=-.7,-.7,-.1 b=.9,.9,.2 breite=.62 kraft=3 kern=.02 ; schein x=.74 y=.76 r=.1 kraft=.8 kreuz=1 ; funken n=50 m=.5,.5 weit=.8 zug=.06''')
k('glutwahrerin_flamme', 'feuer', 'tief', (0, -.1), '''
 boden mat=@stein:#6a5648 y=-.8 ; reif r=.72 d=.03 mat=@gold y=-.66 rx=74 ; reif r=.6 d=.016 mat=@glut:#ffc050:5 y=-.65 rx=74 ; stern r=.6 mat=@glut:#ff9a30:3 zacken=8 innen=.3 dicke=.02 y=-.66 rx=-74
 feuer l=1.55 b=.42 n=9 y=-.72 z=.1 ; licht x=0 y=-.3 z=.8 farbe=#ff9a40 kraft=20 ; funken n=60 m=0,.2 weit=.9 richtung=90 zug=.03''')
k('glutwahrerin_nachtgebet', 'dunkel', 'nacht', (0, .4), '''
 mond r=.66 sichel=.45 x=.16 y=.34 z=-.4 rz=-28 ; hand pose=offen x=-.09 y=-.98 z=.2 ry=78 rx=-6 rz=-3 gr=1.12 aermel=@tuch:#4a2f6e ; hand pose=offen links=1 x=.09 y=-.98 z=.2 ry=-78 rx=-6 rz=3 gr=1.12 aermel=@tuch:#4a2f6e
 schein x=.0 y=.12 r=.12 farbe=#ffe0a0 kraft=1.6 kreuz=.6 ; funken n=30 m=0,.3 weit=.8''')
k('glutwahrerin_baeume', 'licht', 'nacht', (0, .3), '''
 boden mat=@stein:#5a4c3c y=-.88 ; baum h=1.55 mat=@holz:#e0d4c0 krone=@glut:#7fa8e8:1.5:#dcecff keim=3 x=-.46 y=-.86 z=-.1 blatt=.05 ; baum h=1.55 mat=@holz:#b8863c krone=@glut:#e88a10:1.7:#ffcc40 keim=8 x=.46 y=-.86 z=.1 blatt=.05
 schein x=-.44 y=.3 r=.42 farbe=#a8d0ff kraft=.7 hinten=1 ; schein x=.44 y=.3 r=.42 farbe=#ffc050 kraft=.9 hinten=1 ; funken n=50 m=0,.1 weit=1''')
# ================================================================== Fadenheilerin
k('fadenheilerin_faden', 'gewebe', 'zug:35', (.2, .2), '''
 nadel l=1.05 d=.065 von=.84,.72,.5 bis=1.6,1.3,.8 ; nadel l=1.05 d=.065 von=.78,-.16,.5 bis=1.6,.14,.8 
 seil pts=-.02,.12,.2|-.35,.42,.1|-.6,-.02,0|-.95,.1,-.2|-1.3,-.3,-.3 d=.075 farbe=#7fe0c0 leucht=.7 ; seil pts=-.2,-.5,.2|-.45,-.82,.1|-.75,-.5,0|-1.2,-.8,-.2 d=.075 farbe=#ff8a78 leucht=.6
 schweif pts=-.6,.6,-.3|.1,.8,-.1|.8,.72,.3 breite=.3 kraft=4 ; schweif pts=-.6,-.25,-.3|.1,-.05,-.1|.75,-.16,.3 breite=.3 kraft=4 keim=4 ; funken n=40 m=.7,.3 weit=.7 zug=.05''')
k('fadenheilerin_fessel', 'gewebe', 'strahlen', (0, 0), '''
 knoten r=.66 d=.12 farbe=#5cc8a6 leucht=.25 z=.2 rz=30 ; seil pts=-1.3,-.9,-.3|-.7,-.55,0|-.3,-.2,.1 d=.07 farbe=#5cc8a6 leucht=.25 ; seil pts=1.3,-.9,-.3|.7,-.55,0|.3,-.2,.1 d=.07 farbe=#5cc8a6 leucht=.25 ; seil pts=0,1.3,-.3|.05,.8,0|0,.3,.1 d=.07 farbe=#5cc8a6 leucht=.25
 schein r=.2 kraft=1.6 ; funken n=40 weit=1''')
k('fadenheilerin_naht', 'gewebe', 'tief', (0, 0), '''
 wunde rz=32 y=-.1 z=-.1 ; nadel l=1.0 d=.05 von=.2,.3,.95 bis=-.6,-.5,.2 ; faden pts=.62,.72,.9|.9,.4,.8|.72,.0,.6|.5,.2,.3 d=.026 kraft=3 ; schein x=.2 y=.26 r=.1 kraft=1.2 kreuz=.6 ; funken n=40 weit=.9''')
k('fadenheilerin_flickwerk', 'licht', 'strahlen', (0, .1), '''
 flickenschild y=.08 gr=.92 z=.1 rz=-5 ; nadel l=.8 d=.04 von=.38,-.42,.75 bis=-.4,.1,.4 ; faden pts=.9,-.78,.8|1.0,-.3,.6|.7,.1,.4|.2,.0,.35 d=.02 farbe=#b2ffe4 kraft=3 ; funken n=40 weit=1.1''')
k('fadenheilerin_gewebe', 'gewebe', 'wirbel', (0, 0), '''
 strudel r=1.35 arme=9 windung=.42 breite=.17 kraft=4 ; seil n=8 kranz=1.15 innen=1 pts=0,0,.1|.22,.35,.1|.18,.75,.2|0,1.05,.3 d=.05 farbe=#7fe0c0 leucht=.9 ; knoten r=.26 d=.07 farbe=#e8fff6 leucht=1.6 z=.5
 schein r=.24 kraft=1.6 ; funken n=60 weit=1.2 zug=.05''')
# ================================================================== Schattenweberin
k('schattenweberin_splitter', 'dunkel', 'zug:-40', (.1, .1), '''
 nachtsplitter von=.8,.9,-.2 bis=-.6,-.66,.5 ; kristall l=.26 r=.05 n=8 streu=.7,.6,.4 x=.1 y=.1 mat=@obsidian spiel=.5 wirr=80
 schweif pts=1.2,.7,-.6|.4,.05,-.2|-.4,-.7,.3 breite=.34 mitte=1 kraft=3 ; schweif pts=.7,1.2,-.6|.05,.4,-.2|-.7,-.4,.3 breite=.34 mitte=1 kraft=3 ; schein x=-.5 y=-.58 r=.12 kraft=1.5 kreuz=.6 ; funken n=40 m=-.3,-.3 weit=.8 zug=.05''')
MOTIVE['nachtsplitter'] = lambda: leer([lege(kristall(2.0, .27, S.obsidian(), 5, .55, .3, 11), 0, 0), lege(kristall(1.1, .13, S.obsidian(), 5, .6, .3, 5), .24, .05, 0, rz=-9), lege(kristall(.9, .11, S.obsidian(), 5, .6, .3, 7), -.22, .1, .1, rz=10)])
k('schattenweberin_netz', 'gewebe', 'tief', (.25, .25), '''
 netz r=1.05 speichen=9 ringe=5 d=.024 mat=@glut:#c8a0ff:2.6 x=.26 y=.28 z=-.1 rx=-14 ry=22 ; hand pose=kralle aermel=@tuch:#2a1a40 mat=@haut:#6c5a92 x=-.52 y=-.98 z=.4 rx=-8 rz=-34 gr=1.1 ry=170 
 schein x=.26 y=.28 r=.2 farbe=#d8b0ff kraft=1. ; funken n=36 m=.2,.2 weit=.9 farbe=#d8b0ff''', pal=('#0a0414', '#3c2a80', '#d0b0ff', '#7fe0c0'))
k('schattenweberin_stille', 'dunkel', 'tief', (0, .1), '''
 kopf name=Nachtelbpriesterin y=.12 z=-.1 gr=1.15 ; hand pose=zeig mat=@haut:#6c5a92 aermel=@tuch:#241536 x=.03 y=-.98 z=.9 ry=180 gr=.86
 huelle r=1.12 kraft=1. hart=3 z=-.4 ; funken n=20 weit=1''')
k('schattenweberin_lichtnarbe', 'licht', 'strahlen', (0, .1), '''
 hand pose=offen mat=@narbe aermel=@tuch:#241536 x=-.02 y=-.72 z=.3 rz=-6 gr=1.42 ; licht x=0 y=.1 z=1.2 farbe=#ffd070 kraft=6 ; schein x=0 y=.0 r=.3 kraft=.8 ; funken n=50 m=0,.2 weit=1 zug=.03''', pal=('#160a1c', '#a8701c', '#ffe9a8', '#9a5bd6'))
@S.stoff
def _narbe(): 
    v = rausch(4.2, voronoi=True); n = rausch(3, 3); r = (1. - v.glatt(0., .05)) * n.glatt(.38, .5); return S._bsdf('#4a3a68', 0, .45, .5, kante=.1, leucht='#ffc850', leuchtkraft=r * 14.)
FEST['narbe'] = _narbe
k('schattenweberin_sternlos', 'dunkel', 'nacht', (0, .6), '''
 boden mat=@stein:#2c2240 y=-.85 ; stern r=.66 mat=@obsidian zacken=8 innen=.36 dicke=.22 x=.12 y=.12 z=.4 rz=14 rx=-10 ; stern r=.3 mat=@schatten:#040208:#a060ff:1.6 zacken=8 innen=.36 dicke=.12 x=-.62 y=.55 z=.1 rz=30 ; stern r=.22 mat=@schatten:#040208:#a060ff:1.6 zacken=8 innen=.36 dicke=.1 x=.78 y=.78 z=-.2 rz=5
 flammenzug pts=.85,1.5,-.2|.5,.8,-.1|.14,.1,.1 breite=1.1 kraft=2.6 ; flammenzug pts=-.2,1.3,-.2|-.4,.9,-.1|-.62,.5,0 breite=.5 kraft=2.6 ; welle r=.7 breite=.35 y=-.78 kipp=76 kraft=4 ; funken n=60 m=.1,-.2 weit=1.1 zug=.05''')
