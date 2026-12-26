"""Pfadzeichen in Blattform und Mischzeichen, die zwei davon in einem geteilten Blatt verbinden."""
from symbol_szene import *
def blattrand(el, el2=None):
    """Silberfassung mit Knospen, darin eine Leuchtader in der Elementfarbe."""
    n = 60; ys = [.955 - 1.93 * (.5 - .5 * math.cos(math.pi * i / n)) for i in range(n + 1)]; b = [float(S.blattform(y)) for y in ys]; re = [(x, y, .25) for x, y in zip(b, ys)]; li = [(-x, y, z) for x, y, z in re[1:-1][::-1]]; g = metall(SILBER, .2) if not el2 else metall(GOLD, .24)
    t = [rohr(re + li, .048, g, roh=True, zu=True, seg=10)]
    for s, e in ((1, el2 or el), (-1, el)): t.append(rohr([(x * .925 * s, y * .925, .27) for x, y, _ in re], .011, glut(PAL[e][2], 3), roh=True, seg=6))
    x_ = lambda y: float(S.blattform(y)); g2 = metall(GOLD, .24) if not el2 else metall(SILBER, .2)
    for s in (1, -1):
        for y, l, r in ((-.02, .2, 0), (-.05, .15, 34), (-.05, .15, -34)): t.append(lege(klinge(l, blattbreite(l * .26, .45), .05, g2, n=10), (x_(y) + .012) * s, y - .03, .27, rz=s * (90 + r)))
        for y, k in ((.62, 1), (-.66, -1)): t.append(rohr([(x_(y + k * .16) * s * .98, y + k * .16, .29), (x_(y) * s * .8, y + k * .06, .31), (x_(y) * s * .74, y - k * .07, .31), (x_(y) * s * .9, y - k * .08, .31), (x_(y) * s * .88, y - k * .01, .31)], [.03, .026, .02, .014, .003], g2, seg=8))
    t += [lege(kugel(.06, S.glut(PAL[el][2], 3), 2, form=lambda c: V((c.x * .8, c.y * 1.4, c.z))), 0, .86, .3), lege(kugel(.05, S.glut(PAL[el2 or el][2], 3), 2, form=lambda c: V((c.x * .8, c.y * 1.4, c.z))), 0, -.9, .3)]; return leer(t)
# Klasse: Pfad: (Element, Hintergrund, Szene in einem Feld von etwa ±.75)
PFADE = {
 'schildwacht': {
  'wall': ('grau', 'strahlen', 'mauer farbe=#7d7064 z=-.45 y=.1 gr=.8 ; schild farbe=#7d6a58 gr=.68 y=.08 z=.1'),
  'furt': ('erde', 'tief', 'fels r=.4 x=0 y=.02 z=0 mat=@stein:#8a7460:#ff9a3c:4 form=.9,1.25,.8 ; fels r=.26 x=-.38 y=-.2 z=.1 mat=@stein:#7d6854 ; fels r=.24 x=.38 y=-.22 z=.1 mat=@stein:#7d6854 ; schweif pts=-.85,-.3,.3|-.4,-.12,.45|0,-.4,.5|.4,-.2,.45|.85,-.42,.3 breite=.3 farbe=eis kraft=3 mitte=1 ; schweif pts=-.85,-.55,.3|-.4,-.4,.45|0,-.62,.5|.4,-.44,.45|.85,-.62,.3 breite=.26 farbe=eis kraft=3 mitte=1 keim=4'),
  'banner': ('erde', 'strahlen', 'banner farbe=#a83224 h=1.75 b=.8 l=1.05 y=.02 rz=-5'),
  'esse': ('feuer', 'tief', 'amboss y=-.32 gr=.78 z=.0 ry=-18 ; hammer l=1.0 x=.02 y=.32 z=.25 rz=-52 rx=0 gr=.68 leucht=@glut:#ff7a20:5 ; schein x=-.18 y=-.08 r=.14 kraft=1.6 ; funken n=60 m=-.18,-.08 weit=.6 zug=.05'),
  'eid': ('licht', 'strahlen', 'hand pose=segen y=-.62 z=.1 gr=1.12 rz=0 aermel=@metall:#b8bcc8:.25 ; reif r=.36 d=.018 mat=@glut:#ffe9a8:4 y=.36 z=-.1 ; schein x=0 y=.4 r=.2 kraft=1. ; funken n=20 weit=.7')},
 'fackelklinge': {
  'brand': ('feuer', 'tief', 'feuer l=1.35 b=.4 n=9 y=-.6 ; funken n=40 m=0,.2 weit=.7 richtung=90 zug=.03'),
  'tanz': ('feuer', 'wirbel', 'schwert l=1.15 breit=.1 x=-.36 y=-.42 z=.1 rz=-36 ; schwert l=1.15 breit=.1 x=.36 y=-.42 z=.25 rz=36 ; schweif pts=-.72,.05,-.1|-.4,.5,-.1|0,.66,-.1|.4,.5,-.1|.72,.05,-.1 breite=.36 farbe=feuer kraft=5'),
  'russ': ('dunkel', 'tief', 'haube farbe=#221626 augen=#ff5a10 gr=.68 y=.04 ; funken n=20 weit=.7 farbe=#ff7a28 richtung=90 zug=.03'),
  'blitz': ('sturm', 'strahlen', 'blitzkeil gr=.78 z=.1 ; blitz a=-.6,.5,-.1 b=.5,-.5,-.1 d=.016 aeste=4 ; funken n=26 weit=.7 zug=.04'),
  'blut': ('feuer', 'tief', 'tropfen r=.33 mat=@blut y=-.12 z=.1 ; feuer l=.75 b=.2 n=3 y=-.22 z=.45 gr=.62 ; welle r=.42 breite=.2 y=-.56 kipp=72 farbe=feuer kraft=2.5')},
 'grenzlaeufer': {
  'sehne': ('sturm', 'strahlen', 'bogen h=1.45 zug=.34 rz=48 x=.06 y=.06 z=0 ; pfeil l=1.25 kopf=.26 von=.5,.56,.1 bis=1,1.1,.1 rolle=30'),
  'sturm': ('sturm', 'wirbel', 'windhose h=1.35 r=.62 ; blitz a=.42,.7,.3 b=-.1,-.62,.4 d=.026 aeste=2 ; funken n=26 weit=.7 zug=.05 richtung=20'),
  'wildnis': ('gewebe', 'strahlen', 'falke mat=@tuch:#b08a58 deck=@tuch:#5a3f26 gr=.66 y=-.02 z=.1 rx=12', ('#04120a', '#3f7a3c', '#dcffb0', '#ffc070')),
  'nebel': ('eis', 'nacht', 'mond r=.42 y=.2 z=-.2 ; schweif pts=-.85,.05,.1|-.3,.2,.2|.2,-.02,.2|.85,.14,.1 breite=.3 mitte=1 kraft=2.6 ; schweif pts=-.85,-.24,.2|-.3,-.1,.3|.2,-.32,.3|.85,-.16,.2 breite=.34 mitte=1 kraft=2.6 keim=5 ; schweif pts=-.7,-.52,.2|-.2,-.4,.3|.2,-.6,.3|.7,-.46,.2 breite=.28 mitte=1 kraft=2.6 keim=9'),
  'dorn': ('gewebe', 'tief', 'dornranke pts=-.42,-.72|.3,-.42,.1|-.3,.0,.2|.32,.34,.1|-.06,.74 d=.085 n=15 blatt=0 farbe=#4f7a42 ; schein x=0 y=0 r=.3 kraft=.5 hinten=1 farbe=#a0f060')},
 'frostsaenger': {
  'eis': ('eis', 'strahlen', 'flocke r=.62 d=.045 mat=@eis:#1a86d8:#f0fcff:1.2:.6 z=.1 ; schein r=.14 kraft=.8 ; funken n=20 weit=.7'),
  'feuer': ('feuer', 'strahlen', 'kugel r=.33 mat=@sonnenhaut:#ff5a08:#ffd060:2.6 y=-.14 z=.1 ; strudel r=.66 arme=6 windung=.35 breite=.44 farbe=feuer feuer=1 y=-.12 z=0 ; feuer l=1.05 b=.34 n=7 y=-.35 z=-.1 ; funken n=30 weit=.7'),
  'sturm': ('sturm', 'wirbel', 'huelle r=.55 kraft=1.6 hart=1.8 z=.1 ; blitz a=0,0,.2 b=.4,.45,.2 d=.03 aeste=2 ; blitz a=0,0,.2 b=-.45,.3,.2 d=.03 aeste=2 ; blitz a=0,0,.2 b=.1,-.55,.2 d=.03 aeste=2 ; blitz a=0,0,.2 b=.55,-.2,.2 d=.026 aeste=1 ; blitz a=0,0,.2 b=-.42,-.35,.2 d=.026 aeste=1 ; schein r=.16 kraft=1.6 ; reif r=.68 d=.022 mat=@silber rx=68 rz=0 ry=14'),
  'erde': ('erde', 'strahlen', 'fels r=.44 mat=@stein:#86705c:#ffa040:7 y=.04 z=.1 ; fels r=.11 n=9 kranz=.62 mat=@stein:#86705c spiel=.4 ; schein r=.5 kraft=.5 hinten=1'),
  'licht': ('licht', 'strahlen', 'stern r=.66 mat=@metall:#ffd070:.2 zacken=8 innen=.3 dicke=.2 z=.1 ; stern r=.36 mat=@glut:#fff0b4:4 zacken=8 innen=.4 dicke=.28 z=.1 rz=22.5 ; faden pts=-.72,-.2|-.2,-.36,.4|.5,-.2,.3|.6,.2,-.1|.0,.36,-.2|-.6,.16,.1 zu=1 d=.016 farbe=#b2ffe4 ; schein r=.12 kraft=1. kreuz=1')},
 'glutwahrerin': {
  'sonne': ('licht', 'strahlen', 'sonne r=.33 z=.1 ; schein r=.3 kraft=.8'),
  'herd': ('feuer', 'tief', 'schale r=.5 flamme=1.0 y=-.1 gr=.92 ; funken n=30 m=0,.3 weit=.6 richtung=90 zug=.03'),
  'stern': ('licht', 'nacht', 'reif r=.58 d=.045 mat=@silber ; stern r=.5 mat=@metall:#dfe8ff:.15 zacken=8 innen=.34 dicke=.2 z=.1 ; kugel r=.045 mat=@glut:#fff4d0:6 n=8 kranz=.58 z=.1 ; schein r=.14 kraft=1.2 kreuz=.8', ('#050a1c', '#3a5a9c', '#e8f0ff', '#ffd98a')),
  'nacht': ('dunkel', 'nacht', 'mond r=.58 sichel=.42 rz=-25 x=.12 z=.1 ; stern r=.17 mat=@glut:#ffe9a8:5 zacken=8 innen=.3 dicke=.05 x=.16 y=.08 z=.2 ; schein x=.16 y=.08 r=.12 kraft=1 farbe=#ffe9a8 kreuz=.7'),
  'urteil': ('licht', 'strahlen', 'waage neig=9 gr=.86 y=-.02 z=.1 ; schein x=0 y=.62 r=.12 kraft=1. kreuz=.8')},
 'fadenheilerin': {
  'naht': ('gewebe', 'strahlen', 'nadel l=1.45 d=.06 von=.46,-.62,.3 bis=1,-1.3,.4 ; seil pts=-.44,.55,.3|-.62,.1,.2|-.2,-.12,.4|.3,.12,.2|.52,.42,.1|.2,.6,0|-.1,.3,-.1 d=.05 farbe=#ff8f80 leucht=.9'),
  'knoten': ('gewebe', 'tief', 'knoten r=.6 d=.13 farbe=#7fe0c0 leucht=.6 rz=30'),
  'schere': ('gewebe', 'strahlen', 'schere y=-.02 gr=.8 auf=24 z=.1 ; faden pts=-.7,.42|-.2,.5,.1|-.02,.42,.1 d=.022 farbe=#ff9a88 ; faden pts=.7,.5|.3,.36,.1|.06,.46,.1 d=.022 farbe=#ff9a88 ; schein x=0 y=.42 r=.09 kraft=1.2'),
  'kraut': ('gewebe', 'tief', 'zweig blaetter=9 l=1.35 farbe=#7fc05a blume=#fff0c8 y=-.06 gr=.95 z=.1', ('#04140a', '#3c7a34', '#d0ffa8', '#ffd98a')),
  'seele': ('gewebe', 'nacht', 'geist l=1.4 gr=.8 y=.12 z=.1 ; schein x=0 y=.4 r=.3 kraft=.4 hinten=1 ; funken n=26 weit=.7')},
 'schattenweberin': {
  'gift': ('gewebe', 'tief', 'phiole farbe=#8fe83c y=-.04 gr=.92 z=.1 rz=-8 ; schein x=0 y=-.2 r=.36 kraft=.5 farbe=#8fe83c hinten=1', ('#071204', '#3f7a1c', '#c8ff80', '#b070ff')),
'schleier': ('dunkel', 'tief', 'kopf name=Nachtelbpriesterin gr=.95 y=.14 z=-.1 ; schleiertuch gr=.95 y=.14 z=-.06 ; schein x=0 y=.2 r=.7 kraft=.3 hinten=1'),
  'brut': ('dunkel', 'tief', 'spinne gr=.74 y=.04 z=.1 rx=-28 rz=0 zeichen=@glut:#86ffc0:5 panzer=@metall:#4a3866:.2'),
  'blutmond': ('dunkel', 'nacht', 'mond r=.54 mat=@blutmond y=.1 z=-.1 ; tropfen r=.12 mat=@blut x=0 y=-.6 z=.3 ; tropfen r=.07 mat=@blut x=-.26 y=-.52 z=.3 ; tropfen r=.06 mat=@blut x=.24 y=-.5 z=.3 ; schein x=0 y=.1 r=.6 farbe=#ff2a30 kraft=.6 hinten=1', ('#0e0208', '#7a1030', '#ff9aa0', '#9a5bd6')),
  'abgrund': ('dunkel', 'wirbel', 'schlund r=.56 z=.1 ; funken n=40 weit=.8 zug=.05')},
}
@motiv
def blitzkeil(): 
    u = [(.12, .85), (-.42, -.02), (-.06, -.02), (-.2, -.85), (.44, .18), (.08, .18), (.36, .85)]; return leer([lege(platte(u, .16, S.metall('#e8dcff', .15), .03), 0, 0, -.08), lege(platte([(x * .72 + .005, y * .8) for x, y in u], .06, S.glut('#cdbfff', 4), .0), 0, .005, .06)])
@S.stoff
def _blut(): q = rand_(.4); return S._bsdf('#7a0410', 0, .06, .9, leucht=verlauf(q, (0., '#ff2a20'), (.6, '#b00812'), (1., '#3a0006')), leuchtkraft=1.1, kante=0., dunkel=.2, lack=1.)
FEST['blut'] = _blut
@S.stoff
def _blutmond(): n = rausch(2.4, 7, .3); c = mix(n.glatt(.4, .62) * .8, '#ff5a44', '#5a0818'); return S._bsdf(c, 0, .9, .2, bump=n, bumpkraft=.5, kante=0., dunkel=0., leucht=c, leuchtkraft=1.1)
FEST['blutmond'] = _blutmond
@S.stoff
def _schleiertuch(): f = rausch(40, 2); return S._leucht('#8a5cc8', .55, .72 + (f - .5) * .4)
FEST['schleiertuch'] = _schleiertuch
@motiv
def falkenkopf(farbe='#6a5238', hell='#d8c49a'):
    """Falkenkopf im Profil, Schnabel nach rechts."""
    m = S.tuch(farbe); h = S.tuch(hell); t = [kugel(.5, m, 4, form=lambda c: V((c.x * 1.05, c.y * .92 + c.x * .08, c.z * .62)))]
    t.append(lege(rohr([(0, 0, 0), (.2, .02, 0), (.4, -.08, 0), (.5, -.3, 0), (.47, -.42, 0)], [.2, .19, .15, .06, .004], metall('#e0a83a', .25), seg=16, flach=.7), .42, .06, 0)); t.append(lege(rohr([(0, 0, 0), (.2, -.05, 0), (.28, -.12, 0)], [.12, .08, .01], metall('#a87420', .3), seg=12), .42, -.14, 0))
    for lage, (n, r, l, mt) in enumerate(((9, .3, .72, m), (8, .22, .56, h), (7, .12, .4, m))):
        for i in range(n): q = i / (n - 1); w = 100 + q * 118; t.append(lege(feder(l, .1, mt, .06), -.12 + math.cos(math.radians(w)) * r, -.05 + math.sin(math.radians(w)) * r, .02 + lage * .1 - abs(q - .5) * .1, rz=w - 90))
    t += [lege(kugel(.105, S.glut('#ffc030', 2.6, '#ffe890'), 3), .2, .12, .27), lege(kugel(.055, metall('#05040a', .1), 2), .225, .12, .355), rohr([(.02, .2, .3), (.2, .27, .34), (.4, .18, .27)], [.03, .045, .02], m, seg=8), rohr([(.16, -.02, .3), (.1, -.2, .3), (-.02, -.36, .24)], [.05, .06, .01], S.tuch('#1c1410'), seg=8)]
    return lege([leer(t)], -.1, .0)
def eigen(p): return p[3] if len(p) > 3 else PAL[p[0]]
def teil(p, ort):
    """Ein Pfadzeichen an einem Ort, mit seinen eigenen Farben."""
    alt = Z.el, Z.pal, Z.ort; Z.el, Z.pal, Z.ort = p[0], eigen(p), ort; o = szene(p[2]); lege(o, ort[0], ort[1], 0, gr=ort[2]); Z.el, Z.pal, Z.ort = alt
# Mischzeichen: je Pfad genau ein kräftiges Motiv ohne Beiwerk, damit sie bei 48 Pixel lesbar bleiben (neuere Klassen: symbol_gaben3.py).
KNAPP = {
 'schildwacht': {'wall': 'schild farbe=#a08468 gr=.86 y=.08', 'furt': 'fels r=.62 mat=@stein:#a08468:#ffb050:4 form=1.1,.9,.8', 'banner': 'banner farbe=#d03c2a h=1.9 b=1.15 l=1.25 y=.02', 'esse': 'hammer l=1.6 x=.1 y=.3 rz=-34 gr=1.05 leucht=@glut:#ff7a20:5', 'eid': 'hand pose=segen y=-.8 gr=1.5 aermel=@metall:#b8bcc8:.25'},
 'fackelklinge': {'brand': 'feuer l=1.5 b=.42 n=4 y=-.75', 'tanz': 'schwert l=1.5 breit=.17 x=-.5 y=-.5 rz=-42 ; schwert l=1.5 breit=.17 x=.5 y=-.5 z=.2 rz=42', 'russ': 'haube farbe=#54386a augen=#ff6a18 gr=.95 y=.05', 'blitz': 'blitzkeil gr=.92', 'blut': 'tropfen r=.42 mat=@blut y=-.1'},
 'grenzlaeufer': {'sehne': 'bogen h=1.75 zug=.34 rz=48 x=.1 y=.1 ; pfeil l=1.5 kopf=.34 von=.6,.66,.1 bis=1.1,1.21,.1 rolle=30', 'sturm': 'windhose h=1.6 r=.78', 'wildnis': 'falkenkopf gr=.98', 'nebel': 'schwaden3', 'dorn': 'dornranke pts=-.5,-.8|.35,-.42,.1|-.35,.05,.2|.38,.4,.1|-.05,.8 d=.13 n=9 blatt=0 farbe=#6fa050'},
 'frostsaenger': {'eis': 'flocke r=.75 d=.085 mat=@glut:#c8ecff:1.5', 'feuer': 'feuer l=1.5 b=.42 n=4 y=-.75', 'sturm': 'blitzkeil gr=.92', 'erde': 'fels r=.62 mat=@stein:#a07c5c:#ffa040:7', 'licht': 'stern r=.82 mat=@metall:#ffd070:.2 zacken=8 innen=.38 dicke=.2 ; stern r=.46 mat=@glut:#fff0b4:3 zacken=8 innen=.45 dicke=.28 z=.1 rz=22.5'},
 'glutwahrerin': {'sonne': 'sonne r=.44', 'herd': 'schale r=.66 flamme=1.15 y=-.22', 'stern': 'stern r=.84 mat=@glut:#cfe0ff:1.7 zacken=8 innen=.36 dicke=.16', 'nacht': 'mond r=.66 sichel=.4 rz=-25 x=.15 mat=@glut:#d8ccff:1.8', 'urteil': 'schwert l=1.45 breit=.19 y=.55 rz=180'},
 'fadenheilerin': {'naht': 'nadel l=1.9 d=.11 von=.55,-.7,.2 bis=1.1,-1.4,.2 ; seil pts=-.5,.6,.3|-.7,.1,.2|-.2,-.2,.4|.35,.1,.3|.6,.55,.2 d=.1 farbe=#ff8f80 leucht=.9', 'knoten': 'knoten r=.52 d=.15 farbe=#7fe0c0 leucht=.6 rz=30', 'schere': 'schere gr=1.05 auf=36', 'kraut': 'eichenblatt l=1.7 farbe=#8fd058 ader=#f0ffc0 rz=-18', 'seele': 'geist farbe=gewebe l=1.6 b=.46 y=.3 gr=.95'},
 'schattenweberin': {'gift': 'phiole farbe=#8fe83c gr=1.05 y=-.05', 'schleier': 'haube farbe=#8a62c8 augen=#ffffff gr=.95 y=.05', 'brut': 'spinne gr=1.0 y=.04 rx=-28 zeichen=@glut:#86ffc0:5 panzer=@metall:#7a5ca8:.2', 'blutmond': 'mond r=.64 mat=@blutmond', 'abgrund': 'schlund r=.64'}}
def zeichenpaare(pfade, knapp):
    """Legt für jede Klasse zu je zwei Pfaden ein Mischzeichen an."""
    for k, p in pfade.items():
        l = list(p)
        for i, x in enumerate(l):
            for y in l[i + 1:]:
                a, b = ((p[q][0], 'tief', knapp[k][q], eigen(p[q])) for q in (x, y))
                def f(a=a, b=b): blattrand(a[0], b[0]); teil(a, (-.25, -.25, .47)); teil(b, (.25, .27, .47))
                bild('Koennen/%s_m_%s_%s' % (k, x, y), a[0], 'tief', (0, 0), form='blatt', zweit=b[3], pal=a[3], hell=1.5, hof=.6)(f)
for _k, _p in PFADE.items():
    for _n, _d in _p.items():
        def _f(d=_d): blattrand(d[0]); teil(d, (0, 0, 1))
        bild('Koennen/%s_p_%s' % (_k, _n), _d[0], _d[1], (0, .05), form='blatt', pal=eigen(_d), hell=1.1)(_f)
zeichenpaare(PFADE, KNAPP)
