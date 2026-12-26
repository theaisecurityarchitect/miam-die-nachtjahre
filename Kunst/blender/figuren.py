"""Die Klassen: wer trägt was, in welchen Farben."""
from schmiede import *
HAENDE = ('hand', 'index', 'middle', 'ring', 'pinky', 'thumb')
def sichtbar(hals=0.):
    return lambda s, i: s.dom[i].startswith(('Head', 'neck') + HAENDE) or (hals and s.bv[i].z > s.B['neck_01'].z - hals and abs(s.bv[i].x) < .13)

def ruestung(s, saum=.42, lagen=3, mat=SILBER, schulter=1.):
    s.hose(); s.stiefel(.34, LEDER, None); s.oberteil(STOFF, .010, 1., rim=None)
    s.rock(STOFF, saum, .085, .012, offen=.05, spalt=.35, falten=13, saat=2)
    s.panzer(mat); s.schoss(mat, 2 if mat == SILBER else 1); s.guertel(off=.040); s.schulter(lagen, mat, g=schulter); s.armschiene(mat)
    if mat == SILBER: s.beinschiene()
    s.haut_beschneiden(sichtbar())
def krieger(s): ruestung(s); s.umhang(STOFF, 1.14, auf=.052); s.langes_haar(.22, .068); s.helm()
def klinge_(s): ruestung(s, .5, 2, schulter=.86); s.umhang(STOFF2, .86, auf=.052); s.langes_haar(.30, .068); s.stirnreif(SILBER)
def bogner(s): ruestung(s, .52, 2, LEDER, .82); s.umhang(STOFF, .95, auf=.045); s.koecher(); s.langes_haar(.26, .060); s.stirnreif(GOLD)

def gewand(s, aermel=.86, weit=.95, saum=.03, umhang=False):
    """Untergewand hell, darüber offener Mantel mit Schleppe und weiten Ärmeln"""
    s.stiefel(.16, LEDER, None); s.oberteil(STOFF2, .009, 1.); s.rock(STOFF2, saum + .015, .11, .010, falten=17, tiefe=.024, saat=5)
    s.oberteil(STOFF, .017, aermel, flare=weit, it=9, collar=s.B['neck_01'].z - .035)
    s.rock(STOFF, saum, .15, .024, offen=.16, spalt=.34, falten=14, tiefe=.034, saat=7); s.guertel(off=.034); s.haut_beschneiden(sichtbar(.05))
def magier(s): gewand(s, .90, 1.15); s.umhang(STOFF, 1.26, 1.05, auf=.045); s.blattkragen(STOFF2, hoch=.12); s.langes_haar(.30, .062); s.stirnreif(SILBER)
def priester(s): gewand(s, .90, 1.2); s.umhang(STOFF2, 1.24, auf=.045); s.blattkragen(GOLD, 11, .11, hoch=.09); s.langes_haar(.34, .062); s.stirnreif(GOLD)
def heiler(s): gewand(s, .62, .55, .06); s.blattkragen(STOFF2, 13, .12, hoch=0); s.langes_haar(.30, .05); s.stirnreif(SILBER)
def bewohnerin(s): gewand(s, .74, .8); s.langes_haar(.32, .035)
def bewohner(s):
    s.hose(); s.stiefel(.32); s.oberteil(STOFF2, .009, 1.); s.oberteil(STOFF, .022, .52, flare=.25, it=9, collar=s.B['neck_01'].z - .03)
    s.rock(STOFF, .56, .075, .020, offen=.10, spalt=.30, falten=13, tiefe=.024, saat=9); s.guertel(off=.032); s.armschiene(LEDER); s.haut_beschneiden(sichtbar(.05)); s.langes_haar(.24, .035)

# ---- Seevolk ----
def gebunden(s): # an Bord und am Strand: helle Kleider, zerrissen; Stricke nur gelockert
    s.lumpen(.40 if s.weib else .56, .26); s.seilguertel(); s.handseil(); s.haut_beschneiden(nackt(.045)); s.langes_haar(.22, .032)
def seefrau(s): gewand(s, .66, 1.0); s.perlen(); s.perlen(30, .17); s.langes_haar(.36, .040); s.stirnreif(SILBER)
def seemann(s):
    s.hose(STOFF2); s.oberteil(STOFF2, .010, .62, flare=.5, it=8); s.rock(STOFF, .66, .06, .018, offen=.10, spalt=.45, falten=11, saat=4); s.guertel(off=.030); s.perlen(24, .09, r=.007, off=.018); s.stiefel(.22)
    s.haut_beschneiden(lambda s, i: s.dom[i].startswith('lowerarm') or sichtbar(.05)(s, i)); s.langes_haar(.22, .032)
# ---- Waldelben ----
def waldlaeufer(s):
    s.hose(LEDER); s.stiefel(.36); s.oberteil(STOFF2, .009, 1., rim=None); s.panzer(LEDER); s.rock(STOFF, .60, .07, .016, offen=.10, spalt=.40, falten=11, saat=6); s.schoss(STOFF, 2); s.guertel(off=.044); s.armschiene(LEDER)
    s.umhang(STOFF, 1.02, auf=.05); s.blattkragen(STOFF, 13, .16, hoch=0); s.koecher(); s.haut_beschneiden(sichtbar()); s.langes_haar(.24, .064)
def waldfrau(s): s.hose(LEDER); s.stiefel(.34); s.oberteil(STOFF, .012, .55, flare=.4, it=8); s.rock(STOFF, .50, .10, .016, falten=13, saat=8); s.schoss(STOFF2, 2); s.guertel(off=.044); s.armschiene(LEDER); s.blattkragen(STOFF2, 13, .13, hoch=0); s.haut_beschneiden(sichtbar(.05)); s.langes_haar(.40, .046); s.stirnreif(HOLZ)
# ---- Orks und Goblins: Fell, Leder, Rüstungsteile, die nicht zusammenpassen ----
def ork(s):
    s.hose(SACK); s.stiefel(.24, LEDER, None); s.fellschurz(.30); s.guertel(off=.030, schliesse=False); s.eisenplatte(s.taille + .27, s.taille + .04, 0, .85); s.riemen(1); s.riemen(-1, off=.027); s.fellkragen(); s.zahnkette()
    j = s.B['upperarm_l']; s.grid(lambda u, v: Vector((j.x - .05 + v * .20, j.y - .01 + sin((u - .5) * 3) * (.125 + .02 * sin(v * 7)), j.z + cos((u - .5) * 3) * (.125 + .02 * sin(v * 7)) - .01 - .03 * v)), 12, 8, EISEN, lambda p: {'upperarm_l': .6, 'clavicle_l': .4}, thick=.007, su=.3, sv=.2, rim=EISEN, rim_r=.007)
    for k in range(3): p = Vector((j.x + .0 + k * .05, j.y - .01, j.z + .115)); s.cord([p, p + Vector((.02, 0, .05)), p + Vector((.045, 0, .085))], lambda t: .013 * (1.05 - t), KNOCHEN, lambda q: {'upperarm_l': .6, 'clavicle_l': .4})
    binden(s); s.haut_beschneiden(lambda s, i: not s.dom[i].startswith(('foot', 'ball', 'pelvis', 'thigh')) and s.bv[i].z > .3)
def binden(s):
    for sd, b in ((1, 'l'), (-1, 'r')):
        e, h = s.B['lowerarm_' + b], s.B['hand_' + b]; c0 = e.lerp(h, .45); P = []
        for i in range(150): a = i / 22 * 2 * pi; c = c0.lerp(h, i / 165); d = Vector((0, sin(a), cos(a))); q = s.seite[b].ray_cast(c + d * .14, -d)[0]; P.append((q if q is not None else c + d * .035) + d * .004)
        s.cord(P, .010, LEDER, lambda p, b=b: {'lowerarm_' + b: 1}, seg=5, flat=.5)
def orkin(s): s.hose(SACK); s.stiefel(.26, LEDER, None); s.oberteil(LEDER, .012, .18, rim=None, it=8, collar=s.B['neck_01'].z - .06); s.fellschurz(.34); s.guertel(off=.034, schliesse=False); s.eisenplatte(s.taille + .20, s.taille + .03, 0, .8, off=.034); s.fellkragen(.06, .13); s.zahnkette(); binden(s); s.haut_beschneiden(lambda s, i: s.dom[i].startswith(('Head', 'neck', 'lowerarm', 'upperarm') + HAENDE) or s.bv[i].z > s.B['neck_01'].z - .10)
def goblin(s): goblinleib(s); s.lumpen(.66, .10, LEDER, saat=8, zacken=.10); s.seilguertel(); s.fellkragen(.05, .10); s.zahnkette(); binden(s); s.haut_beschneiden(nackt(.045))
def goblinknecht(s): goblinleib(s); s.lumpen(.60, .10, SACK, saat=5, zacken=.12); s.seilguertel(); s.handseil(0, EISEN, hals=True, fuss=False); s.haut_beschneiden(nackt(.045))
def kobold(s): # klein, Kapuze, Beutel; mehr Bergnebel als Fleisch
    goblinleib(s); s.lumpen(.58, .22, STOFF, saat=21, zacken=.16); s.blattkragen(STOFF, 9, .17, hoch=.02); s.seilguertel(); s.fellkragen(.04, .09); binden(s); s.haut_beschneiden(nackt(.045))
def goblinleib(s): # großer Kopf, lange Ohren und Nase; die Größe setzt das Spiel
    z = s.B['Head'].z
    for me in (s.body.data, s.eyes.data, s.hair.data):
        for v in me.vertices:
            p = v.co; k = smooth(z - .03, z + .05, p.z) if abs(p.x) < .25 else 0
            if k: p.x *= 1 + .28 * k + 1.6 * k * smooth(.085, .13, abs(p.x)); p.y = p.y * (1 + .22 * k) - (.045 * k * smooth(-.085, -.125, p.y) if abs(p.x) < .03 else 0); p.z = z + (p.z - z) * (1 + .20 * k) + (.5 * k * max(0, abs(p.x) - .12) if abs(p.x) > .12 else 0)
        me.update()
    bpy.data.objects.remove(s.hair); s.hair = None; s.bv = [v.co.copy() for v in s.body.data.vertices]
# ---- Nachtelb ----
def nachtelbkrieger(s): s.spinne = True; ruestung(s, .5, 3); s.umhang(STOFF, 1.10, auf=.052); s.langes_haar(.36, .068); s.stirnreif(SILBER)
def nachtelbpriesterin(s): s.spinne = True; gewand(s, .88, 1.3); s.umhang(STOFF2, 1.24, auf=.045); s.blattkragen(SILBER, 9, .13, hoch=.13); s.langes_haar(.34, .062); s.stirnreif(SILBER)
# ---- Taurosto, die Krieger Morcános: schwarzes Eisen, dunkles Waldgrün, Rot ----
def taurwacht(s): ruestung(s, .46, 3, schulter=1.05); s.fellkragen(.06, .11); s.helm()
def taurklinge(s): ruestung(s, .60, 2, schulter=.9); s.umhang(STOFF2, 1.05, auf=.052); s.fellkragen(.05, .11); s.langes_haar(.30, .068); s.stirnreif(SILBER)
def taurjaeger(s): waldlaeufer(s); s.fellkragen(.05, .10)
def taurmeisterin(s): # Kettenmeisterin und Antreiberin: Lederpanzer über langem Rock, Kettenstücke an der Hüfte
    s.hose(LEDER); s.stiefel(.40); s.oberteil(STOFF2, .009, 1., rim=None); s.panzer(LEDER); s.rock(STOFF, .24, .11, .018, offen=.14, spalt=.42, falten=13, saat=14); s.guertel(off=.044, breite=.075); s.armschiene(SILBER); s.schulter(2, SILBER, g=.82); s.riemen(1); s.blattkragen(STOFF2, 9, .13, hoch=.10); s.haut_beschneiden(sichtbar()); s.langes_haar(.34, .062); s.stirnreif(SILBER)
def morcano(s): ruestung(s, .36, 4, schulter=1.16); s.umhang(STOFF2, 1.24, 1.05, auf=.052); s.fellkragen(.08, .13); s.blattkragen(SILBER, 9, .12, hoch=.12); s.langes_haar(.34, .068); s.stirnreif(GOLD)
# ---- Wüstenelben, Menschen, Zwerge ----
def wueste(s): s.hose(STOFF2); s.stiefel(.26); s.oberteil(STOFF2, .009, 1.); s.oberteil(STOFF, .018, .80, flare=.8, it=9); s.rock(STOFF, .30, .12, .022, offen=.14, spalt=.40, falten=13, saat=12); s.guertel(off=.034); s.blattkragen(STOFF2, 11, .11, hoch=.05); s.umhang(STOFF2, 1.12, auf=.045); s.haut_beschneiden(sichtbar(.05)); s.langes_haar(.20, .060)
def mensch(s):
    if s.weib: gewand(s, .80, .5, .05); s.langes_haar(.20, .036)
    else: s.hose(); s.stiefel(.34); s.oberteil(STOFF2, .009, 1.); s.oberteil(STOFF, .020, .70, flare=.2, it=9); s.rock(STOFF, .48, .07, .020, offen=.10, spalt=.30, falten=11, saat=3); s.guertel(off=.034); s.umhang(STOFF, 1.05, auf=.045); s.haut_beschneiden(sichtbar(.05)); s.langes_haar(0, .055)
def zwerg(s): s.hose(); s.stiefel(.30, LEDER, SILBER); s.oberteil(STOFF, .012, 1., rim=None); s.panzer(EISEN); s.rock(LEDER, .50, .07, .026, offen=.05, spalt=.2, falten=9, saat=2); s.guertel(off=.044, breite=.075); s.schulter(2, EISEN, g=.95); s.armschiene(EISEN); s.haut_beschneiden(sichtbar()); s.bart()
def nackt(hals=0.): return lambda s, i: s.dom[i].startswith(('Head', 'neck', 'lowerarm', 'upperarm', 'clavicle', 'calf', 'foot', 'ball', 'thigh') + HAENDE) or s.bv[i].z > s.B['neck_01'].z - hals

# Name: (weiblich, Bauplan, Stoff, Zweitstoff, Leder, Federn[, Volk, Metall, Zier])
STAHL, GOLDTON = (.80, .83, .88), (.83, .55, .20); NACHTSTAHL, NACHTZIER = (.085, .080, .115), (.50, .42, .62); SCHWARZEISEN, BLUTZIER = (.13, .13, .14), (.42, .16, .10)
KLASSEN = {
    'Krieger': (False, krieger, (.020, .055, .20), (.62, .66, .72), (.055, .035, .028), (.80, .83, .90)),
    'Klinge': (True, klinge_, (.13, .012, .030), (.60, .60, .62), (.050, .030, .025), (.8, .8, .85)),
    'Bogenschuetze': (False, bogner, (.050, .100, .045), (.42, .44, .33), (.105, .060, .030), (.75, .78, .70)),
    'Magier': (False, magier, (.020, .020, .085), (.24, .28, .48), (.05, .04, .06), (.8, .8, .9)),
    'Priesterin': (True, priester, (.72, .70, .64), (.60, .52, .36), (.16, .10, .06), (.9, .9, .85)),
    'Heilerin': (True, heiler, (.10, .23, .17), (.70, .70, .60), (.12, .075, .045), (.8, .85, .8)),
    'Bewohnerin': (True, bewohnerin, (.045, .19, .21), (.68, .69, .66), (.12, .075, .045), (.8, .85, .8)),
    'Bewohner': (False, bewohner, (.065, .17, .24), (.62, .62, .56), (.10, .060, .035), (.8, .85, .8)),
    'SeevolkGebunden': (False, gebunden, (.48, .52, .52), (.5, .5, .48), (.10, .06, .035), (.8, .85, .8)),
    'SeevolkGebundene': (True, gebunden, (.52, .54, .50), (.5, .5, .48), (.10, .06, .035), (.8, .85, .8)),
    'Seefrau': (True, seefrau, (.060, .26, .30), (.72, .76, .76), (.12, .075, .045), (.90, .88, .84)),
    'Seemann': (False, seemann, (.045, .20, .27), (.66, .70, .70), (.10, .060, .035), (.90, .88, .84)),
    'Waldlaeufer': (False, waldlaeufer, (.040, .085, .030), (.16, .14, .075), (.090, .050, .024), (.55, .50, .40)),
    'Waldfrau': (True, waldfrau, (.085, .115, .040), (.20, .095, .030), (.090, .050, .024), (.55, .50, .40)),
    'Ork': (False, ork, (.10, .07, .05), (.16, .13, .09), (.060, .034, .020), (.3, .25, .2), 'Orc'),
    'Orkin': (True, orkin, (.10, .07, .05), (.16, .13, .09), (.075, .040, .022), (.3, .25, .2), 'Orc'),
    'Goblin': (False, goblin, (.10, .07, .05), (.16, .13, .09), (.070, .042, .022), (.3, .25, .2), 'Orc'),
    'Goblinknecht': (False, goblinknecht, (.20, .16, .11), (.16, .13, .09), (.070, .042, .022), (.3, .25, .2), 'Orc'),
    'Nachtelbkrieger': (False, nachtelbkrieger, (.055, .012, .085), (.10, .09, .13), (.022, .018, .026), (.7, .7, .75), 'Elf', NACHTSTAHL, NACHTZIER),
    'Nachtelbpriesterin': (True, nachtelbpriesterin, (.020, .012, .030), (.10, .010, .035), (.022, .018, .026), (.7, .7, .75), 'Elf', (.42, .40, .52), NACHTZIER),
    'Kobold': (False, kobold, (.050, .070, .105), (.10, .11, .13), (.060, .045, .035), (.20, .22, .26), 'Orc'),
    'Taurwacht': (False, taurwacht, (.018, .034, .020), (.19, .014, .012), (.035, .024, .018), (.10, .085, .07), 'Elf', SCHWARZEISEN, BLUTZIER),
    'Taurklinge': (False, taurklinge, (.022, .038, .024), (.20, .014, .012), (.035, .024, .018), (.10, .085, .07), 'Elf', SCHWARZEISEN, BLUTZIER),
    'Taurjaeger': (False, taurjaeger, (.026, .050, .026), (.10, .085, .055), (.055, .034, .020), (.12, .10, .08), 'Elf', SCHWARZEISEN, BLUTZIER),
    'Taurmeisterin': (True, taurmeisterin, (.024, .036, .024), (.20, .014, .012), (.042, .026, .018), (.10, .085, .07), 'Elf', SCHWARZEISEN, BLUTZIER),
    'Morcano': (False, morcano, (.014, .022, .016), (.24, .012, .010), (.030, .020, .016), (.06, .05, .045), 'Elf', (.15, .15, .17), (.62, .30, .14)),
    'Wuestenelb': (False, wueste, (.50, .34, .17), (.62, .54, .42), (.14, .070, .032), (.8, .7, .6)),
    'Mensch': (False, mensch, (.16, .050, .030), (.50, .46, .38), (.075, .042, .024), (.6, .5, .4), 'Mensch'),
    'Menschenfrau': (True, mensch, (.17, .10, .040), (.56, .52, .44), (.075, .042, .024), (.6, .5, .4), 'Mensch'),
    'Zwerg': (False, zwerg, (.13, .035, .022), (.3, .25, .2), (.080, .044, .024), (.22, .085, .030), 'Mensch'),
}
def farben(n): k = KLASSEN[n]; return (*k[2:6], *(k[7:9] if len(k) > 7 else (STAHL, GOLDTON)))
def baue(name):
    k = KLASSEN[name]; s = Figur(k[0], k[6] if len(k) > 6 else 'Elf'); k[1](s); return s, s.mesh('Kleidung')
