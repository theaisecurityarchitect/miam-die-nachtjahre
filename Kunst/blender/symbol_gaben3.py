"""Gaben, Pfade und Mischzeichen der vier späteren Klassen. Mischzeichen nehmen aus KNAPP3 je Pfad ein einziges großes Motiv."""
from symbol_koennen3 import *
from symbol_gaben import g
from symbol_pfade import blattrand, teil, eigen, zeichenpaare
# ================================================================== Nachtschuldner
g(N + 'g_schatten', 'dunkel', 'gast name=Magier aktion=Idle_Torch_Loop x=-.3 y=-.8 z=.2 gr=.88 saum=#a898ff kraft=4 ; gast name=Magier aktion=Idle_Torch_Loop x=.32 y=-.72 z=-.2 gr=.8 saum=#6a58d0 kraft=4', SCHULD)
g(N + 'g_kalt', 'dunkel', 'hand pose=schale mat=@schatten:#0a0818:#a8b8ff:4 x=-.52 y=.5 z=.3 rz=-132 gr=.85 ; hand pose=schale links=1 aermel=@tuch:#3a3466 x=.5 y=-.6 z=.1 rz=42 gr=.85 ; flocke r=.17 d=.02 x=.0 y=-.02 z=.7 mat=@glut:#d8e8ff:3', SCHULD)
g(N + 'g_leise', 'dunkel', 'lippen ; schein x=0 y=-.05 r=.4 kraft=.3', SCHULD)
MOTIVE['lippen'] = lambda: leer([rohr([(-.5, 0, 0), (-.24, .13, .1), (-.07, .19, .14), (0, .14, .15), (.07, .19, .14), (.24, .13, .1), (.5, 0, 0)], [.01, .075, .1, .09, .1, .075, .01], S.haut('#8a6a9c'), seg=14), rohr([(-.5, -.0, 0), (-.25, -.11, .12), (0, -.16, .17), (.25, -.11, .12), (.5, 0, 0)], [.01, .09, .13, .09, .01], S.haut('#9a78ac'), seg=14), lege([hand('zeig', S.haut('#b89ac0'))], .06, -.98, .5, ry=180, gr=.95)])
g(N + 'g_liste', 'dunkel', 'schriftrolle gr=1.0', PAPIER)
MOTIVE['schriftrolle'] = lambda: leer([band([(0, .55, 0), (0, .1, .12), (0, -.35, 0), (.02, -.72, .1)], .82, S.tuch('#ecdfc0'), fein=10, richtung=(1, 0, 0)) if 0 else platte([(-.4, -.75), (.36, -.7), (.4, .6), (-.4, .6)], .03, S.tuch('#ecdfc0'), .01), rohr([(-.5, .62, .05), (.5, .62, .05)], .11, S.tuch('#d8c8a0'), fein=2, seg=18), lege(kugel(.09, metall(GOLD), 3), -.55, .62, .05), lege(kugel(.09, metall(GOLD), 3), .55, .62, .05)] + [rohr([(-.28 + k * .13, .38 - r * .27, .05), (-.26 + k * .13, .2 - r * .27, .05)], .02, S.tuch('#3a1c5a'), seg=6, fein=2) for r in range(4) for k in range(4)] + [rohr([(-.33, .22 - r * .27, .07), (.2, .36 - r * .27, .07)], .02, S.tuch('#8a2ad0'), seg=6, fein=2) for r in range(3)])
g(N + 'g_geduld', 'erde', 'sanduhr sand=#8fd060 rahmen=@metall:#b08850:.3 stand=.75 gr=.9 z=.1', ROSTIG)
g(N + 'g_rost', 'erde', 'scharnier gr=1.05 rz=-8', ROSTIG)
MOTIVE['scharnier'] = lambda: leer([rohr([(0, -.5, 0), (0, .5, 0)], .11, S._rost2(), fein=2, seg=16), lege(kugel(.12, S._rost2(), 3), 0, .55), lege(kugel(.12, S._rost2(), 3), 0, -.55)] + [lege(platte([(.06, -.34), (.5, -.28), (.72, 0), (.5, .28), (.06, .34)], .09, S._rost2(), .03), 0, 0, -.05, gr=(s, 1, 1)) for s in (-1, 1)] + [lege(kugel(.065, S._rost2(), 2), s * x, y, .06) for s in (-1, 1) for x, y in ((.28, .18), (.28, -.18), (.54, 0))])
g(N + 'g_kurz', 'feuer', 'dunkelkerze h=.42 r=.27 flamme=1.0 y=-.62 z=.2 ; schein x=0 y=.2 r=.45 kraft=.5 farbe=#8a40d8 hinten=1', SCHWARZ)
g(N + 'g_blind', 'feuer', 'spiegel r=.52 y=.06 ; nachtflamme l=.72 b=.2 y=-.3 z=.35', SCHWARZ)
g(N + 'g_schlaf', 'licht', 'auge farbe=#c8a0ff r=.5 gr=1.35 offen=.3 lid=@haut:#a88ab8 ; mond r=.2 sichel=.42 x=.42 y=.55 z=.6 rz=-25 mat=@glut:#fff0c8:2.4', HELL)
g(N + 'g_blass', 'licht', 'gast name=Magier aktion=Idle_Torch_Loop y=-.86 z=.1 gr=.98 saum=#fff4d8 kraft=1.4 ; funken n=80 m=.25,.2 weit=.6 gr=1.6 farbe=#fff4d8', HELL)
# ================================================================== Waldrufer
g(W + 'g_schwarte', 'erde', 'schild farbe=#7a5230 gr=.8 zier=@bronze ; fellbesatz', MOOR)
MOTIVE['fellbesatz'] = lambda: leer([lege(klinge(zufall(.22, .34), blattbreite(.06, .3), .03, S.tuch('#8a5c34' if i % 2 else '#a8743f'), n=6), .5 * q * (1 - abs(z) * .1), .5 - .2 * z + zufall(-.03, .03), .3, rz=180 + q * 30 + zufall(-12, 12)) for i, (q, z) in enumerate((x / 6 - 1, r) for r in range(5) for x in range(13))])
g(W + 'g_speck', 'erde', 'tier art=Baer haltung=ruhe dreh=70 gr=.9 hell=.85 licht=.6 farbton=#d8a070 ; tropfen r=.13 mat=@edelstein:#ffd060:#ffffff:1 x=.0 y=.52 z=.6 ', MOOR)
g(W + 'g_spur', 'sturm', 'pfotenspur2', LUFT)
MOTIVE['pfotenspur2'] = lambda: leer([lege([lege(kugel(.2, S.glut('#a8e8ff', 1.8), 3, form=lambda c: V((c.x * 1.15, c.y * .9, c.z * .3)))), *[lege(kugel(.09, S.glut('#a8e8ff', 1.8), 3, form=lambda c: V((c.x * .8, c.y * 1.25, c.z * .3))), dx, dy, rz=-dx * 60) for dx, dy in ((-.25, .16), (-.09, .32), (.09, .32), (.25, .16))]], x, y, .2, rz=-18, gr=g_) for x, y, g_ in ((-.28, -.38, 1.), (.24, .24, 1.15))])
g(W + 'g_geweih', 'sturm', 'geweih gr=1.0', LUFT)
def _geweih():
    m = S.stein('#d8c49a'); t = []
    for s in (-1, 1):
        t.append(rohr([(s * .1, -.62, 0), (s * .36, -.3, .05), (s * .56, .15, .05), (s * .42, .66, 0)], [.085, .07, .055, .006], m, seg=10)); t += [rohr([(s * x, y, .04), (s * x2, y2, .12)], [.052, .004], m, seg=8, fein=3) for x, y, x2, y2 in ((.2, -.5, .02, -.16), (.42, -.15, .16, .2), (.55, .2, .24, .56), (.52, .1, .8, .4))]
    return leer(t)
MOTIVE['geweih'] = _geweih
g(W + 'g_stein', 'gewebe', 'ruhestein n=3 y=-.1 ; moospolster', WALD)
MOTIVE['moospolster'] = lambda: leer([lege(kugel(zufall(.07, .14), S.tuch('#7fb040' if i % 2 else '#98c850'), 2, form=lambda c: V((c.x * 1.3, c.y * .6, c.z))), zufall(-.34, .34), .42 + zufall(-.06, .06), zufall(.1, .4)) for i in range(18)] + [lege(zweig(5, '#8fc858', .5), .1, .5, .2, rz=-12)])
g(W + 'g_igel', 'gewebe', 'tier art=Igel dreh=52 gr=.92 y=.02 z=.2 hell=.8 ; eichenblatt l=.55 x=-.42 y=-.56 z=.6 rz=70 farbe=#c8702a ader=#ffd890 ; eichenblatt l=.5 x=.4 y=-.6 z=.6 rz=-62 farbe=#e0982c ader=#fff0b0', WALD)
g(W + 'g_haeher', 'eis', 'tier art=Haeher haltung=schlag dreh=48 gr=1.02 y=.04 z=.2 hell=1.0 ; schallrufe x=.56 y=.24 z=.4', LUFT)
MOTIVE['schallrufe'] = lambda: leer([reif(r, .018, S.glut('#fff0c0', 3), zu=math.radians(64), ab=math.radians(-20)) for r in (.12, .22, .32)])
g(W + 'g_reif', 'eis', 'eichenblatt l=1.35 rz=-24 farbe=#c87838 ader=#ffffff z=.1 ; flocke r=.24 d=.03 x=.02 y=.36 z=.35 mat=@glut:#e8f8ff:2 ; flocke r=.19 d=.026 x=-.3 y=-.02 z=.35 mat=@glut:#e8f8ff:2 ; flocke r=.17 d=.024 x=.24 y=-.2 z=.35 mat=@glut:#e8f8ff:2 ; funken n=60 weit=.7 farbe=#ffffff', WINTER)
g(W + 'g_fuchs', 'licht', 'tier art=Fuchs haltung=lauf dreh=76 gr=.98 y=.1 z=.2 hell=.95 licht=1. ; kugel r=.07 n=5 streu=.45,.05,.1 y=-.45 z=.4 mat=@glut:#ff9a30:3 ; schein x=0 y=-.45 r=.3 kraft=.5 farbe=#ff9a30', MONDL)
g(W + 'g_luchs', 'licht', 'luchskopf ; schein x=0 y=0 r=.6 kraft=.2 hinten=1', MONDL)
@motiv
def luchskopf(fell='#b88a58', hell='#f0dcc0'):
    """Luchskopf von vorn mit Pinselohren und Backenbart."""
    m = S.tuch(fell); h = S.tuch(hell); d = S.tuch('#1c1410'); t = [kugel(.46, m, 4, form=lambda c: V((c.x * 1.02, c.y * .95, c.z * .8))), lege(kugel(.2, h, 3, form=lambda c: V((c.x * 1.2, c.y * .8, c.z * .8))), 0, -.2, .3), lege(kugel(.065, S.tuch('#5a2a28'), 2, form=lambda c: V((c.x * 1.3, c.y * .8, c.z))), 0, -.1, .47), rohr([(0, -.14, .46), (0, -.22, .47), (-.12, -.27, .42)], .012, d, seg=5), rohr([(0, -.22, .47), (.12, -.27, .42)], .012, d, seg=5, fein=2)]
    for s in (-1, 1):
        t += [lege(klinge(.5, blattbreite(.19, .25), .1, m, n=14), s * .3, .26, .0, rz=-s * 16), lege(klinge(.36, blattbreite(.11, .25), .06, h, n=12), s * .3, .3, .07, rz=-s * 16), lege(klinge(.36, blattbreite(.045, .3), .04, d, n=8), s * .43, .7, .0, rz=-s * 16)]
        t += [lege(kugel(.09, S.glut('#e8b030', 1.4), 3, form=lambda c: V((c.x * 1.05, c.y * .62, c.z * .5))), s * .19, .06, .33, rz=s * 12), lege(kugel(.045, S._leucht_schwarz(), 2, form=lambda c: V((c.x * .5, c.y * 1.3, c.z))), s * .19, .06, .37), rohr([(s * .08, .08, .4), (s * .2, .16, .38), (s * .33, .1, .3)], .02, d, seg=6)]
        t += [lege(klinge(.42 - .04 * i, blattbreite(.07, .3), .04, h if i % 2 else m, n=8), s * (.38 - .03 * i), -.08 - .08 * i, .12, rz=180 + s * (52 - 14 * i)) for i in range(4)] + [lege(kugel(.028, d, 1), s * x, y, .41) for x, y in ((.14, .26), (.07, .32), (.25, .28))]
    return leer(t)
# ================================================================== Nebelrufer
g(B + 'g_platz', 'dunkel', 'ruderbank', NEBEL)
MOTIVE['ruderbank'] = lambda: lege([dunstfigur('Seemann', 'Idle_Shield_Loop') if 0 else leer([lege([dunstfigur(n, a, kraft=3.)], x, -.8, 0, gr=.86) for n, a, x in (('Seemann', 'Idle_Shield_Loop', -.56), ('Seefrau', 'Idle_Torch_Loop', .56))]), lege(reif(.24, .02, S.glut('#ffe0a0', 3)), 0, -.72, .2, rx=72), lege([laterne('#ffc860')], 0, -.38, .2, gr=.36)])
g(B + 'g_dank', 'dunkel', 'hand pose=schale mat=@schatten:#16303e:#c8f0ff:3.4 x=-.1 y=-.74 z=.2 gr=1.05 rz=-8 ; stern r=.24 x=.0 y=.3 z=.6 mat=@glut:#fff0c0:4 zacken=8 innen=.34 dicke=.06 ; schein x=0 y=.3 r=.25 kraft=.6 farbe=#ffe0a0', NEBEL)
g(B + 'g_harz', 'erde', 'teertopf', HOLZ)
MOTIVE['teertopf'] = lambda: leer([drehen([(0, -.55), (.34, -.52), (.48, -.25), (.46, .1), (.38, .22), (.44, .28), (.36, .28)], holz('#9a7244'), 32)] + [lege(reif(r, .035, metall(BRONZE, .3)), 0, y, 0, rx=90) for r, y in ((.485, -.22), (.46, .1))] + [lege(kugel(.38, S.edelstein('#e08a18', '#fff0b0', .8), 3, form=lambda c: V((c.x, c.y * .22, c.z))), 0, .24)] + [rohr([(x, .26, z), (x * 1.18, .16, z + .08), (x * 1.24, y, z + .08)], [.08, .075, .06], S.edelstein('#e08a18', '#fff0b0', .8), seg=12) for x, z, y in ((-.2, .32, -.18), (.12, .36, -.38), (.32, .2, -.05))] + [lege([rohr([(0, -.3, 0), (0, .7, 0)], [.05, .04], holz('#6a4a2c'), fein=2)], .16, .35, 0, rz=-24)])
g(B + 'g_treibholz', 'erde', 'planke l=1.4 b=.2 rz=-38 z=.2 farbe=#b89468 ; planke l=1.2 b=.17 rz=40 z=.0 farbe=#94826a ; planke l=.95 b=.13 rz=92 z=.4 y=-.1 farbe=#c8ac80', HOLZ)
g(B + 'g_gedaechtnis', 'gewebe', 'schildchen gr=.86 y=-.2 rz=4 z=.1 zeichen=1', NAMEN)
g(B + 'g_leise', 'gewebe', 'muschel x=.0 y=.02 gr=1.15 rz=150', NAMEN)
def _muschel():
    m = S._bsdf_wachs('#f0c8a8'); p = [(math.cos(a) * .045 * math.exp(.19 * a), math.sin(a) * .045 * math.exp(.19 * a), .16 - a * .008) for a in (i * .16 for i in range(82))]; r = [.4 * .045 * math.exp(.19 * i * .16) for i in range(82)]
    return leer([rohr(p, lambda q: r[min(81, int(q * 81))] * (1 + .07 * math.sin(q * 150)), m, roh=True, seg=18), lege(kugel(r[-1] * .86, S._bsdf_wachs('#a04850'), 3, form=lambda c: V((c.x, c.y * .3, c.z))), *p[-1], rz=math.degrees(81 * .16) + 14)])
MOTIVE['muschel'] = _muschel
g(B + 'g_nass', 'eis', 'umhang mat=@tuch:#2f5a74 saum=@silber gr=.82 y=.12 ; tropfen r=.08 mat=@edelstein:#5ab8f0:#ffffff:1 x=-.42 y=-.72 z=.6 ; tropfen r=.08 mat=@edelstein:#5ab8f0:#ffffff:1 x=.02 y=-.8 z=.6 ; tropfen r=.08 mat=@edelstein:#5ab8f0:#ffffff:1 x=.45 y=-.7 z=.6 ; tropfen r=.06 mat=@edelstein:#5ab8f0:#ffffff:1 x=.3 y=-.1 z=.6', NEBEL)
g(B + 'g_sicht', 'eis', 'auge farbe=#a8dcf0 r=.5 gr=1.35 lid=@haut:#8aa8b4 ; schweif pts=-1,-.35,.7|-.3,-.22,.8|.3,-.4,.8|1,-.28,.7 breite=.36 mitte=1 kraft=2 ; schweif pts=-1,.42,.7|-.3,.52,.8|.3,.38,.8|1,.5,.7 breite=.24 mitte=1 kraft=2 keim=4', NEBEL)
g(B + 'g_wache', 'licht', 'kerze h=.62 r=.13 flamme=.46 y=-.55 z=.4 ; dunstfigur name=Seefrau aktion=Idle_Shield_Loop x=0 y=-.82 z=-.3 gr=.95 farbe=#22405a kraft=1.8 ; schein x=0 y=.2 r=.3 kraft=.5 farbe=#ffd080', RUHE)
g(B + 'g_docht', 'licht', 'boot y=-.42 z=.1 gr=.92 ry=22 rx=16', RUHE)
# ================================================================== Schwurhüter
g(L + 'g_last', 'licht', 'schultern mat=@metall:#c8ccd8:.26 y=.0 gr=.98 ; fels r=.3 y=.52 z=-.1 mat=@stein:#8a8078 form=1.4,.8,1', EID)
g(L + 'g_stand', 'licht', 'stiefel mat=@metall:#c0c6d4:.26 zier=@gold paar=0 hoch=.6 y=.16 gr=.88 z=.1 ; fels r=.5 y=-.72 mat=@stein:#7a7488 form=1.3,.4,.8', EID)
g(L + 'g_nachhall', 'licht', 'glocke joch=0 gr=.84 y=.02 z=.1 ; schallbogen gr=.72', EID)
g(L + 'g_gewicht', 'licht', 'streitkolben l=1.25 y=.28 gr=1.05 x=.2 rz=-30 z=.1', EID)
g(L + 'g_glut', 'erde', 'glutrest', LAGER)
MOTIVE['glutrest'] = lambda: leer([lege(fels(.2, S.stein('#4a2c22', '#ff7a18', 8.), i + 5, 18, (1.2, .8, 1)), x, y, z) for i, (x, y, z) in enumerate(((-.36, -.3, 0), (.02, -.34, .15), (.38, -.3, 0), (-.18, -.06, 0), (.2, -.05, 0), (.0, .16, 0)))] + [lege(zunge(.42, .13, S.flammen(FEUER, 5.)), .02, .24, .1)])
g(L + 'g_platz', 'erde', 'lagerfeuer l=.85 b=.26 y=-.32 rx=20 gr=.9 z=.0 ; baumstumpf x=-.62 y=-.34 z=.4 ; baumstumpf x=.62 y=-.34 z=.4', LAGER)
MOTIVE['baumstumpf'] = lambda: leer([drehen([(0, -.18), (.2, -.18), (.17, 0), (.17, .14), (0, .14)], holz('#8a6440'), 20), lege(kugel(.165, S.tuch('#e0c090'), 2, form=lambda c: V((c.x, c.y * .1, c.z))), 0, .145)])
g(L + 'g_ruhig', 'gewebe', 'bindenrolle', GNADE)
MOTIVE['bindenrolle'] = lambda: lege([leer([rohr([(math.cos(a) * (.08 + a * .021), math.sin(a) * (.08 + a * .021), 0) for a in (i * .2 for i in range(95))], .3, S.tuch('#f4ecd8'), roh=True, seg=4, flach=.12) if 0 else lege(drehen([(0, -.24), (.46, -.24), (.48, -.2), (.48, .2), (.46, .24), (0, .24)], S.tuch('#f0e6d0'), 40), rx=64), *[lege(reif(r, .016, S.tuch('#c8b898')), 0, .22, .11, rx=-26) for r in (.12, .22, .32, .41)], band([(.44, -.1, .05), (.6, -.3, .2), (.35, -.5, .35), (.62, -.68, .4)], .36, S.tuch('#f4ecd8')), lege([herz(S.glut('#ff7a70', 1.4), .13)], .0, -.12, .52)])], -.12, .1, 0)
g(L + 'g_wasser', 'gewebe', 'schale_ gr=.01 ; wasserschale', GNADE)
MOTIVE['schale_'] = lambda: leer([])
MOTIVE['wasserschale'] = lambda: leer([drehen([(0, -.42), (.16, -.42), (.2, -.36), (.1, -.28), (.3, -.18), (.56, .06), (.62, .2), (.55, .2)], metall(SILBER, .22), 40), lege(kugel(.55, S.edelstein('#38a8d8', '#e8ffff', .7), 3, form=lambda c: V((c.x, c.y * .1, c.z))), 0, .16), lege(tropfen(.16, S.edelstein('#38b8e8', '#ffffff', .9)), 0, .6, .1)] + [lege(reif(r, .014, S.glut('#d8ffff', 2)), 0, .23, 0, rx=80) for r in (.2, .36)])
g(L + 'g_erinnern', 'dunkel', 'knoten_schnur', BANN)
MOTIVE['knoten_schnur'] = lambda: leer([seil([(-.75, .35, 0), (-.3, .1, .05), (.3, .12, .05), (.75, .38, 0)], .06, '#e0c890', .15)] + [seil([(x, .16 + abs(x) * .22, .05), (x * 1.05, -.2, .08), (x, -.6 + abs(x) * .25, .05)], .042, c, .25) for x, c in ((-.46, '#c8a8ff'), (0, '#ffd890'), (.46, '#c8a8ff'))] + [lege(kugel(.095, S.tuch(c), 3), x, y, .1) for x, y, c in ((-.46, -.05, '#c8a8ff'), (-.47, -.3, '#c8a8ff'), (0, -.1, '#ffd890'), (.0, -.35, '#ffd890'), (0, -.58, '#ffd890'), (.47, -.1, '#c8a8ff'))])
g(L + 'g_schweigen', 'dunkel', 'glocke joch=0 gr=.8 y=.04 z=.0 mat=@metall:#8a80a8:.3 ; stoffbinde', BANN)
MOTIVE['stoffbinde'] = lambda: leer([lege(reif(.36, .085, S.tuch('#5a3aa0'), flach=.8), 0, -.06, 0, rx=82, rz=-8), lege(reif(.4, .075, S.tuch('#6a48b8'), flach=.8), 0, -.16, 0, rx=80, rz=9), lege([tuchbahn(.16, .5, S.tuch('#6a48b8'), 1., .05, .3, .1)], .22, -.18, .42, rz=8), lege([tuchbahn(.15, .42, S.tuch('#5a3aa0'), 1., .05, .3, -.08)], .1, -.18, .44, rz=-10)])
# ================================================================== Pfade
PFADE3 = {
 'nachtbund': {
  'pakt': ('dunkel', 'nacht', 'gast name=Magier aktion=Idle_Torch_Loop y=-.74 z=.1 gr=.84 saum=#a898ff kraft=4 ; mond r=.36 sichel=.42 x=.0 y=.3 z=-.6 rz=-25 mat=@glut:#d8d0ff:2 ; funken n=20 weit=.7', SCHULD),
  'fluch': ('dunkel', 'strahlen', 'buch gr=.68 rx=-30 y=-.06 z=.1 leucht=@glut:#6a30d8:2.4:#a070ff ; schein x=0 y=.3 r=.3 kraft=.4 ; funken n=26 m=0,.3 weit=.5', PAPIER),
  'verfall': ('erde', 'tief', 'sanduhr gr=.78 rz=10 sand=#ffc070 rahmen=@metall:#a8683a:.32 z=.1 ; salz r=.08 x=-.46 y=-.3 z=.2 rx=30 ry=30 ; salz r=.06 x=.46 y=-.36 z=.2 rx=20 ry=50 ; funken n=20 weit=.7', ROSTIG),
  'schwarzfeuer': ('feuer', 'strahlen', 'nachtflamme l=1.35 b=.4 y=-.68 z=.1 kraft=5 saum=#c078ff ; schein x=0 y=-.1 r=.6 kraft=.7 farbe=#8a40d8 hinten=1 ; funken n=30 weit=.7 richtung=90 zug=.03', SCHWARZ),
  'opfer': ('licht', 'strahlen', 'muenze r=.44 y=-.06 z=.1 ry=16 ; tropfen r=.12 mat=@blut y=.58 z=.2 ; schein x=0 y=-.06 r=.5 kraft=.4 ; funken n=20 weit=.7', HELL)},
 'waldrufer': {
  'baer': ('erde', 'strahlen', 'tier art=Baer kopf=1 dreh=58 gr=.8 z=.1 hell=1. licht=1. farbton=#d8a070', MOOR),
  'wolf': ('sturm', 'nacht', 'mond r=.42 x=.12 y=.2 z=-.8 ; tier art=Wolf haltung=heul dreh=80 gr=.76 y=-.14 z=.2 hell=.6 licht=2. saumkraft=.7 saum=#c8e8ff', LUFT),
  'hain': ('gewebe', 'strahlen', 'baum h=1.35 y=-.72 z=.1 krone=@tuch:#a8e058 keim=5 blatt=.095 weite=.8 ; schein x=0 y=.2 r=.5 kraft=.3 hinten=1', WALD),
  'wetter': ('eis', 'tief', 'wolkenbank gr=.72 y=.26 z=.0 farbe=#a8b8cc ; flocke r=.2 d=.026 x=-.26 y=-.26 z=.2 mat=@glut:#d8f4ff:2.4 ; flocke r=.16 d=.022 x=.26 y=-.3 z=.2 mat=@glut:#d8f4ff:2.4 ; flocke r=.14 d=.02 x=.0 y=-.6 z=.2 mat=@glut:#d8f4ff:2.4', WINTER),
  'mond': ('licht', 'nacht', 'mondhaelften gr=.72 x=.12 ; funken n=20 weit=.7', MONDL)},
 'nebelrufer': {
  'schemen': ('dunkel', 'nacht', 'nebelgesicht gr=.86 y=.28 z=.0 kraft=1.6 ; schein x=-.12 y=.06 r=.06 kraft=1.4 ; schein x=.12 y=.06 r=.06 kraft=1.4 ; rauch m=0,-.6 weit=.6 dicht=.9 vorn=1 farbe=#a8c8d4', NEBEL),
  'spanten': ('erde', 'strahlen', 'rippenbrust gr=.72 z=.1', HOLZ),
  'namen': ('gewebe', 'tief', 'schildchen gr=.8 y=-.2 z=.1 rz=-4 ; schein x=0 y=-.2 r=.4 kraft=.3', NAMEN),
  'nebel': ('eis', 'nacht', 'laterne farbe=#c4f0ff el_metall=@silber gr=.7 y=.04 z=-.2 ; schwaden gr=.75 ; schein x=0 y=.02 r=.3 kraft=.6 farbe=#8ad8ff', NEBEL),
  'ruhe': ('licht', 'nacht', 'boot y=-.36 z=.1 gr=.78 ry=22 rx=16 ; schein x=0 y=.06 r=.3 kraft=.5 farbe=#ffc060 ; schweif pts=-.8,-.5,.5|-.3,-.42,.6|.3,-.56,.6|.8,-.46,.5 breite=.22 mitte=1 farbe=eis kraft=2', RUHE)},
 'lichtschwur': {
  'schwur': ('licht', 'strahlen', 'schwurring gr=.62 ; haende gr=.62 z=.3', EID),
  'hammer': ('licht', 'tief', 'streitkolben l=1.2 x=.24 y=.28 z=.1 rz=-34 gr=.98 leucht=@glut:#ffe8a0:4 ; schein x=.24 y=.3 r=.4 kraft=.3 hinten=1', EID),
  'aura': ('erde', 'nacht', 'lagerfeuer l=1.1 b=.3 y=-.42 rx=18 gr=.82 z=.1 ; funken n=24 m=0,.3 weit=.5 richtung=90 zug=.02', LAGER),
  'gnade': ('gewebe', 'strahlen', 'hand pose=schale aermel=@tuch:#e8e0cc x=-.26 y=-.72 z=.2 rz=8 gr=.68 ; hand pose=schale links=1 aermel=@tuch:#e8e0cc x=.26 y=-.72 z=.2 rz=-8 gr=.68 ; herz r=.24 y=.28 z=.2 mat=@glut:#ffb090:2.4 ; schein x=0 y=.28 r=.36 kraft=.6', GNADE),
  'bann': ('dunkel', 'strahlen', 'ringbruch r=.5 d=.085 rz=20 z=.1 glueh=#ffe0a0 ; schein r=.3 kraft=.4', BANN)},
}
# Je Pfad genau ein kräftiges Motiv ohne Beiwerk, dazu die Größe: so bleiben die Mischzeichen auch bei 48 Pixel lesbar.
KNAPP3 = {
 'nachtbund': {'pakt': 'mond r=.62 sichel=.4 rz=-25 x=.15 mat=@glut:#c8c0ff:1.8', 'fluch': 'buchzu ein=#c09868 ry=16 rz=-6 gr=.98', 'verfall': 'sanduhr sand=#ffc070 rahmen=@metall:#c88850:.3 gr=.95', 'schwarzfeuer': 'nachtflamme l=1.6 b=.5 y=-.8 kraft=6 saum=#e0a8ff n=2', 'opfer': 'muenze r=.66 ry=14'},
 'waldrufer': {'baer': 'pranke fell=#8a5c34 gr=.98 y=-.0', 'wolf': 'pfote', 'hain': 'eichenblatt l=1.75 farbe=#a0d850 ader=#f0ffc0 rz=-14', 'wetter': 'flocke r=.75 d=.085 mat=@glut:#c8ecff:1.5', 'mond': 'mond r=.62'},
 'nebelrufer': {'schemen': 'geist farbe=eis l=1.6 b=.46 y=.3 gr=.95', 'spanten': 'spant h=.95 w=.6 farbe=#d0aa78 gr=1.02', 'namen': 'schildchen gr=1.0 y=-.25', 'nebel': 'schwaden3', 'ruhe': 'boot y=-.5 gr=1.0 ry=16 rx=14 l=.85 b=.3 h=.3'},
 'lichtschwur': {'schwur': 'reif r=.58 d=.12 mat=@gold ; stern r=.36 mat=@glut:#fff0b8:3 zacken=8 innen=.4 dicke=.1 z=.1', 'hammer': 'streitkolben l=1.25 y=.42 x=.22 rz=-26 gr=1.2', 'aura': 'feuer l=1.5 b=.42 n=4 y=-.75', 'gnade': 'herz r=.62 mat=@glut:#ff9a80:1.3 y=.0', 'bann': 'ringbruch r=.6 d=.13 mat=@metall:#a890e0:.22 glueh=#ffe0a0 rz=20'}}
MOTIVE['pfote'] = lambda: leer([lege(kugel(.36, S.glut('#b8ecff', 1.5), 3, form=lambda c: V((c.x * 1.15, c.y * .9, c.z * .4))), 0, -.24), *[lege(kugel(.17, S.glut('#b8ecff', 1.5), 3, form=lambda c: V((c.x * .8, c.y * 1.25, c.z * .4))), dx, dy, rz=-dx * 50) for dx, dy in ((-.46, .12), (-.17, .42), (.17, .42), (.46, .12))]])
MOTIVE['schwaden3'] = lambda: leer([rohr([(-.75, y, 0), (-.35, y + .12, .05), (.05, y - .02, .05), (.4, y - .12, .05), (.75, y + .04, 0)], [.02, .1, .12, .1, .01], S.glut(c, 1.5), seg=12) for y, c in ((.38, '#8ac8e0'), (.0, '#d8f4ff'), (-.38, '#8ac8e0'))])
for _k, _p in PFADE3.items():
    for _n, _d in _p.items():
        def _f(d=_d): blattrand(d[0]); teil(d, (0, 0, 1))
        bild('Koennen/%s_p_%s' % (_k, _n), _d[0], _d[1], (0, .05), form='blatt', pal=eigen(_d), hell=1.1)(_f)
zeichenpaare(PFADE3, KNAPP3)
