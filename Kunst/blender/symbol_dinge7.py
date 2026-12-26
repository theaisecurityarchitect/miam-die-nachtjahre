"""Dinge des Grundhorchers: Trommeln, Pfähle, Erdschichten, Brunnen, der schlafende Berg."""
from symbol_dinge6 import *
def gruenspan(): return metall('#58b89c', .42)
def kupferrot(): return metall('#cc7440', .26)
def erdreich(): return S.stein('#8a5a30')
def fellhaut(): return S.tuch('#f4dcae')
def lava(k=2.4): return S.glut('#ff6a14', k, '#ffe090')
def quell(): return S.edelstein('#3aa88c', '#eafff4', .85)
@motiv
def grundtrommel(schein_=0):
    """Goblintrommel: bauchiges Holz, rohes Fell, Schnüre, Ringe mit Grünspan. Fell bei y=.42."""
    t = [drehen([(0, -.62), (.36, -.62), (.4, -.5), (.54, -.1), (.62, .28), (.62, .42), (0, .42)], holz('#9a5a30'), 44), lege(kugel(.6, S.glut('#ffe0a0', 1.4) if schein_ else fellhaut(), 4, form=lambda c: V((c.x, c.y * .08, c.z))), 0, .42), lege(reif(.62, .055, gruenspan(), n=48), 0, .36, 0, rx=90), lege(reif(.41, .05, gruenspan(), n=48), 0, -.52, 0, rx=90)]
    for i in range(7):
        a = -1.45 + i * .42; t.append(rohr([(math.sin(a) * .65, .3, math.cos(a) * .65), (math.sin(a + .2) * .47, -.46, math.cos(a + .2) * .47), (math.sin(a + .4) * .65, .3, math.cos(a + .4) * .65)], .024, S.tuch('#fff0cc'), glatt=False, fein=2, seg=7))
    return leer(t)
@motiv
def schlegel(l=1.4):
    """Trommelstab: Kopf im Ursprung, Stiel nach unten."""
    return leer([lege(kugel(.18, S.tuch('#d8582c'), 4)), lege(reif(.09, .035, gruenspan(), n=24), 0, -.18, 0, rx=90), rohr([(0, -.1, 0), (.01, -l * .5, 0), (0, -l, 0)], [.05, .055, .045], holz('#8a5230'), seg=12)])
@motiv
def fellscheibe(r=.4):
    """Trommel von oben."""
    t = [lege(kugel(r, fellhaut(), 4, form=lambda c: V((c.x, c.y, c.z * .1)))), reif(r, r * .13, gruenspan(), n=48), lege(kugel(r * .36, S.tuch('#c87438'), 3, form=lambda c: V((c.x, c.y, c.z * .12))), z=r * .08)]
    return leer(t + [lege(kugel(r * .07, kupferrot(), 2), math.cos(a) * r, math.sin(a) * r, r * .13) for a in (TAU * i / 8 for i in range(8))])
@motiv
def grundpfahl(h=1.6, b=.2, kerben='#ffb040', kraft=2.2, ring=1, farbe='#a86a3a'):
    """Aufgestellter Pfahl, Fuß bei y=0: schräge Kerben, Spirale, Ring mit Grünspan. Zeichen, keine Schrift."""
    t = [drehen([(0, 0), (b * 1.08, 0), (b, h * .3), (b * .94, h * .8), (b * 1.05, h * .84), (b * .98, h), (0, h * 1.02)], holz(farbe), 20)]; g = S.glut(kerben, kraft)
    t += [rohr([(-b * .72, h * y + b * .5, b * .72), (0, h * y, b * 1.02), (b * .72, h * y - b * .5, b * .72)], [.01, b * .15, .01], g, seg=8) for y in (.2, .36)]
    t.append(lege(spirale(b * .62, 1.7, b * .12, g), 0, h * .6, b * 1.0))
    if ring: t.append(lege(reif(b * 1.08, b * .2, gruenspan(), n=32), 0, h * .82, 0, rx=90))
    return leer(t)
@motiv
def erdblock(riss=1):
    """Schnitt durch den Boden: Gras, Erde, ein glühender Riss."""
    t = [platte([(-1.3, -1.3), (1.3, -1.3), (1.3, .12), (.7, .2), (.1, .1), (-.5, .2), (-1.3, .08)], .4, erdreich(), .04), rohr([(-1.3, .12, .1), (-.5, .22, .1), (.1, .13, .1), (.7, .22, .1), (1.3, .14, .1)], .12, S.tuch('#8a9a3c'), seg=14)]
    if riss: t += [rohr(p, r, lava(2.6), seg=9, glatt=False) for p, r in (([(.02, .2, .46), (.12, .02, .46), (-.1, -.14, .46), (.08, -.32, .46), (-.16, -.5, .46), (.0, -.68, .46), (-.12, -.96, .46)], [.15, .12, .1, .09, .07, .05, .01]), ([(.08, -.32, .46), (.3, -.42, .46), (.38, -.6, .46), (.62, -.68, .46)], [.06, .05, .035, .005]), ([(-.16, -.5, .46), (-.36, -.56, .46), (-.42, -.74, .46)], [.045, .03, .005]))]
    return leer(t)
@motiv
def brunnen(voll=1):
    """Runder Steinbrunnen."""
    t = [lege(kugel(.6, S.glut('#58d0ac', 1.1, '#f0fff4') if voll else S.stein('#2a180c'), 4, form=lambda c: V((c.x, c.y * .04, c.z))), 0, .14 if voll else -.02)]
    for r in range(4):
        for i in range(12):
            a = TAU * (i + .5 * (r % 2)) / 12; t.append(lege([kasten(-.17, -.1, .17, .1, .2, S.stein('#b08a58' if (i + r) % 3 else '#94683c'), -.1, .035)], math.sin(a) * .66, .16 - r * .21, math.cos(a) * .66, ry=math.degrees(a)))
    return leer(t)
@motiv
def schlafberg(augen=1):
    """Breiter Berg mit geschlossenen Lidern."""
    t = [platte([(v.x, v.y) for v in weich([(-1.25, -.62, 0), (-.8, -.3, 0), (-.42, .32, 0), (-.05, .56, 0), (.3, .42, 0), (.66, -.1, 0), (1.25, -.62, 0)], 7)], .3, S.stein('#b07a44'), .1), platte([(-.34, .36), (-.2, .26), (-.08, .34), (.06, .24), (.2, .35), (.3, .4), (.12, .54), (-.05, .59), (-.22, .5)], .36, gruenspan(), .03)]
    if augen: t += [rohr([(x - .2, -.1, .34), (x, -.23, .36), (x + .2, -.1, .34)], [.02, .05, .02], S.glut('#ffe8a8', 2.2), seg=9) for x in (-.27, .27)]
    return leer(t)
@motiv
def kleiner_kessel():
    """Niedriger Feuerberg, offen, zwei Glutläufe."""
    t = [drehen([(1.05, -.7), (.74, -.42), (.5, .0), (.36, .28), (.26, .26), (.24, .1), (0, .1)], S.stein('#7a4a28'), 40), lege(kugel(.27, lava(2.6), 3, form=lambda c: V((c.x, c.y * .2, c.z))), 0, .2)]
    t += [rohr([(x * .5, .24, .24), (x * .9, .06, .5), (x * 1.5, -.3, .68), (x * 2.1, -.68, .9)], [.06, .075, .085, .1], lava(2.4), seg=10) for x in (-.24, .3)]
    return leer(t + [lege(feuer(.75, .26, 5), 0, .22, .05)])
@motiv
def gaehnmaske():
    """Holzgesicht, Augen zu, Mund weit offen."""
    g = S.glut('#ffe0a0', 1.8); return leer([lege(kugel(.74, holz('#b87440'), 5, form=lambda c: V((c.x * .9, c.y * 1.08, c.z * .3)))), lege(kugel(.27, S.stein('#1c0e06'), 4, form=lambda c: V((c.x * .9, c.y * 1.2, c.z * .3))), 0, -.36, .19), lege([reif(.27, .05, gruenspan(), n=40)], 0, -.36, .26, gr=(.92, 1.2, 1))] + [rohr([(x - .19, .18, .24), (x, .29, .28), (x + .19, .18, .24)], [.02, .055, .02], g, seg=9) for x in (-.29, .29)] + [rohr([(x - .16, .47, .2), (x, .54, .2), (x + .16, .49, .2)], [.02, .045, .02], S.stein('#5a3016'), seg=9) for x in (-.28, .28)])
