"""Bausteine für Symbole: Waffen, Hände, Figuren, Tiere, Gerät. Achse +Y, Schauseite +Z, Mitte oder Fuß im Ursprung."""
from symbol import *
from symbol import _bm
import symbol as S

# ------------------------------------------------------------------ Ranken und Fassungen
def ranke(pts, d, mat, blatt=0, gr=.12):
    """Silberranke mit Blättchen."""
    t = [rohr(pts, lambda q: d * (1 - q * .75), mat, seg=7, fein=10)]; p = weich(pts, 10)
    for i in range(blatt): j = int((i + 1) / (blatt + 1) * (len(p) - 2)); r = (p[j + 1] - p[j]).normalized(); s = V((-r.y, r.x, .15)) * (1 if i % 2 else -1); t.append(nach(klinge(gr, blattbreite(gr * .22), gr * .07, mat, n=10), p[j], p[j] + r + s * .9))
    return leer(t)
def spirale(r, windung, d, mat, dreh=1, ab=0., fein=26): return rohr([(math.cos(ab + dreh * q * windung * TAU) * r * (1 - q) ** .8, math.sin(ab + dreh * q * windung * TAU) * r * (1 - q) ** .8, 0) for q in (i / fein for i in range(fein))], lambda t: d * (1 - t * .5), mat, seg=8, roh=True)

# ------------------------------------------------------------------ Waffen
def speerblatt(l=.8, b=.17, mat=None, ranken=True, leucht=None):
    """Elbische Speerspitze, Tülle im Ursprung."""
    m = mat or metall(SILBER, .2); t = [lege(klinge(l, lambda q: b * (1.0 * min(1, (q + .06) / .28) ** .8 if q < .24 else max(0, 1 - ((q - .24) / .76) ** 1.35)) if q < 1 else 0, .055, m, hohl=.25), 0, .05), drehen([(.05, -.22), (.062, -.2), (.05, -.12), (.058, 0), (.075, .05), (.04, .16)], metall(GOLD, .25))]
    if ranken: t += [rohr([(.05 * s, -.02, .02), (b * 1.15 * s, .06, .02), (b * 1.35 * s, .22, 0), (b * .98 * s, .3, 0)], [.022, .02, .014, .003], metall(GOLD, .25), seg=7) for s in (-1, 1)]
    if leucht: t.append(lege(klinge(l * .78, lambda q: .018 * (1 - q), .062, leucht), 0, .07))
    return leer(t)
def speer(l=2.6, kopf=.8, breit=.17, schaft=None, mat=None, leucht=None, wimpel=None):
    """Speer: Spitze bei y = 0, Schaft nach hinten."""
    t = [lege(speerblatt(kopf, breit, mat, leucht=leucht), 0, -kopf), rohr([(0, -kopf - .1, 0), (0, -l, 0)], .034, schaft or holz('#5b3620'), fein=2)]
    t += [lege(drehen([(.035, 0), (.048, .015), (.035, .03)], metall(GOLD)), 0, -kopf - .3 - i * .055) for i in range(3)]
    return leer(t)
def schwert(l=1.6, breit=.085, mat=None, griff=None, krumm=.0, leucht=None, zier=None):
    """Schwert: Parier im Ursprung, Klinge nach +Y."""
    g = zier or metall(GOLD, .25); kr = lambda q: krumm * q * q; t = [klinge(l, lambda q: breit * (1 - .25 * math.sin(q * 3.1) * .5) * (1 if q < .72 else max(0, 1 - ((q - .72) / .28) ** 1.7)), .032, mat or metall(SILBER, .16), krumm=kr, hohl=.35)]
    if leucht: t.append(klinge(l * .82, lambda q: .017 * (1 - q * .7), .036, leucht, krumm=lambda q: krumm * (q * .82) ** 2))
    t += [rohr([(0, .0, 0), (.13 * s, .015, 0), (.27 * s, .1, 0), (.33 * s, .2, 0)], [.05, .042, .032, .004], g, seg=8, flach=.8) for s in (-1, 1)]; t += [lege(klinge(.26, blattbreite(.07), .05, g, n=12), 0, -.03), rohr([(0, 0, 0), (0, -.38, 0)], [.036, .046, .034], griff or leder('#3a2018'), fein=4), lege(kugel(.062, g, 2), 0, -.42)]
    t += [lege(reif(.044, .007, g, n=16, seg=6), 0, -.08 - i * .07, rx=80) for i in range(4)]; return leer(t)
def pfeil(l=1.7, mat=None, feder='#d8d2e8', kopf=.26, schaft=None, leucht=None):
    """Pfeil: Spitze bei y = 0."""
    m = mat or metall(SILBER, .18); t = [lege(klinge(kopf, lambda q: kopf * .3 * max(0, 1 - q) ** .8 * min(1, .55 + q * 4), .035, m, n=14), 0, -kopf), rohr([(0, -kopf + .02, 0), (0, -l, 0)], .019, schaft or holz('#7a5636'), seg=8, fein=2)]
    for w in (0, 120, 240): t.append(leer([lege(platte([(.01, -l + .02), (.105, -l - .06), (.12, -l + .14), (.075, -l + .3), (.01, -l + .4)], .008, tuch(feder), 0), 0, 0, 0)])); t[-1].rotation_euler = (0, math.radians(w + 25), 0)
    if leucht: t.append(rohr([(0, -kopf * .3, 0), (0, -l * .8, 0)], [.03, .012], leucht, seg=8, fein=2))
    return leer(t)
def bogen(h=1.9, mat=None, zug=.0, zier=None, sehne=None):
    """Bogen steht längs Y, Bauch zeigt nach +X, Sehne bei −X."""
    m = mat or holz('#6e4a30'); g = zier or metall(SILBER, .22); a = h / 2; t = [rohr([(-.28 * 1, s * a, 0), (-.1, s * a * .9, 0), (.12, s * a * .62, 0), (.2, s * a * .3, 0), (.15, 0, 0)], [.008, .022, .04, .046, .042], m, flach=.6) for s in (-1, 1)]
    t += [rohr([(-.28, s * a, 0), (-.34, s * a * 1.03, 0), (-.33, s * a * 1.1, 0), (-.25, s * a * 1.1, 0)], [.022, .02, .014, .003], g, seg=7) for s in (-1, 1)] + [rohr([(.15, -.16, 0), (.15, .16, 0)], .052, leder('#3a2430'), fein=4)] + [lege(klinge(.34, blattbreite(.05), .06, g, n=12), .16, s * .14, 0, rz=180 if s < 0 else 0) for s in (-1, 1)]
    t.append(rohr([(-.27, a * .98, 0), (-.27 - zug, 0, 0), (-.27, -a * .98, 0)], .008, sehne or glut('#e8e0ff', 1.5), seg=6, roh=True)); return leer(t)
def stab(l=2.2, kopf='kristall', el='eis'):
    """Zauberstab: Kopf bei y = 0, Schaft nach unten."""
    g = metall(SILBER, .2); t = [rohr([(0, -.25, 0), (.02, -l * .5, 0), (0, -l, 0)], [.045, .035, .025], holz('#4a3a44'))]
    if kopf == 'kristall': t += [lege(kristall(.7, .15, eis(), keim=4), 0, -.3)] + [rohr([(0, -.32, 0), (.2 * s, -.2, .02 * s), (.25 * s, .06, 0), (.12 * s, .26, 0)], [.045, .035, .022, .003], g, seg=8) for s in (-1, 1)]
    if kopf == 'stern': t += [lege(stern(.36, glut('#ffd978', 2.2), 8, .3, .1), 0, .1), lege(reif(.4, .022, metall(GOLD)), 0, .1)] + [rohr([(0, -.4, 0), (.16 * s, -.34, 0), (.26 * s, -.2, 0)], [.04, .03, .004], metall(GOLD), seg=8) for s in (-1, 1)]
    if kopf == 'spinne': t += [lege(kugel(.17, edelstein('#7a2fd0', '#f0c8ff', 1.2)), 0, 0)] + [rohr([(0, -.3, 0), (math.cos(w) * .22, -.2, math.sin(w) * .22), (math.cos(w) * .32, .08, math.sin(w) * .32), (math.cos(w) * .14, .3, math.sin(w) * .14)], [.04, .03, .02, .003], metall('#6a5a80', .25), seg=7) for w in (.4, 1.45, 2.5, 3.6, 4.7, 5.8)]
    return leer(t)
def hammer(l=1.5, mat=None, leucht=None):
    """Schmiedehammer: Kopf quer bei y = 0."""
    m = mat or metall('#7d818c', .35); g = metall(GOLD); t = [platte([(-.42, -.2), (-.42, .2), (-.3, .16), (.12, .16), (.3, .2), (.5, .05), (.5, -.05), (.3, -.2), (.12, -.16), (-.3, -.16)], .36, m, .035), lege(platte([(-.06, -.22), (.06, -.22), (.06, .22), (-.06, .22)], .42, g, .02), 0, 0, -.03), rohr([(0, .28, .18), (0, -l, .18)], [.05, .042, .05], holz('#5b3620'), fein=3), lege(kugel(.075, g, 2), 0, -l, .18)]
    if leucht: t.append(lege(platte([(-.45, -.16), (-.45, .16), (-.41, .16), (-.41, -.16)], .3, leucht, 0), 0, 0, .03))
    return leer([lege(leer(t), 0, 0, -.18)])
def schere(auf=26, l=1.0, mat=None):
    """Schere: Gelenk im Ursprung, Klingen nach +Y."""
    m = mat or metall(SILBER, .16); g = metall(GOLD); t = []
    for s in (-1, 1): t.append(lege([klinge(l, lambda q: .1 * (1 - q) ** .7 * min(1, .5 + q * 3), .025, m, krumm=lambda q: -s * .05 * q), rohr([(0, .02, 0), (.05 * s, -.2, 0), (.03 * s, -.36, 0)], [.05, .04, .032], g, seg=8), lege(reif(.19, .036, g, n=32, seg=10), .1 * s, -.55, 0, gr=(.85, 1.15, 1))], 0, 0, .02 * s, rz=s * auf))
    return leer(t + [lege(drehen([(.0, -.05), (.05, -.04), (.055, .04), (0, .06)], g), 0, 0, 0, rx=90)])
def nadel(l=1.6, d=.045, mat=None):
    """Nähnadel: Spitze bei y = 0, Öhr hinten."""
    m = mat or metall(SILBER, .12); o = [(-.0, -l, 0)]; t = [rohr([(0, 0, 0), (0, -l * .25, 0), (0, -l * .82, 0)], [.002, d * .8, d], m, fein=8)]; t += [rohr([(0, -l * .81, 0), (d * 1.35 * s, -l * .88, 0), (d * 1.25 * s, -l * .95, 0), (0, -l, 0)], [d * .9, d * .62, d * .62, d * .7], m, seg=8) for s in (-1, 1)]; return leer(t)
def faden_(pts, d=.018, farbe=None, kraft=2.2, fein=12): return rohr(pts, d, glut(farbe or Z.pal[2], kraft), seg=7, fein=fein)
def spindel(garn='#7fe0c0', leucht=.6):
    """Spindel: Spitze oben bei y = .75, Garn in der Mitte."""
    h = holz('#7a4c2c'); t = [rohr([(0, -.8, 0), (0, 0, 0), (0, .78, 0)], [.012, .045, .035, .012], h), drehen([(.0, -.42), (.24, -.4), (.27, -.34), (.2, -.28), (.0, -.26)], metall(GOLD)), rohr([(0, .72, 0), (.05, .84, 0), (.0, .9, 0), (-.04, .84, 0)], .012, metall(GOLD), seg=6)]
    m = _garn(garn, leucht); n = 13
    for i in range(n): q = i / (n - 1); r = .07 + .17 * math.sin(math.pi * (q * .86 + .1)) ** .9; t.append(lege(reif(r, .036, m, n=28, seg=8), 0, -.24 + q * .68, 0, rx=90 + 7 * (-1) ** i, rz=4))
    return leer(t)
@S.stoff
def _garn(farbe='#7fe0c0', leucht=.5): n = rausch(30, 3); c = mix(n.glatt(.35, .65) * .6, farbe, misch(farbe, '#04060a', .5)); return S._bsdf(c, 0, .7, .3, bump=n, bumpkraft=.4, kante=.2, leucht=farbe, leuchtkraft=leucht)
def garn(farbe='#7fe0c0', leucht=.5): return _garn(farbe, leucht)

# ------------------------------------------------------------------ Schilde, Banner, Laternen
def schildumriss(b=.72, o=.62, u=1.05, n=10): r = [(0, o * 1.12), (b * .42, o * .93), (b * .96, o * .98), (b, .1), (b * .72, -u * .55), (0, -u)]; r = weich(r, n); return [(p.x, p.y) for p in r] + [(-p.x, p.y) for p in r[1:-1][::-1]]
def schild(farbe='#5b4030', zier=None, stein_=None, leucht=None):
    """Blattschild mit Mittelgrat, Ranken und Stein."""
    g = zier or metall(GOLD, .24); u = schildumriss(); t = [schale(u, lambda r: .26 * (1 - r * r), metall(farbe, .35), 12), rohr([(*p, .0) for p in u], .045, g, roh=True, zu=True, seg=10)]
    h = lambda x, y: .26 * (1 - min(1, math.hypot(x / .72, y / (.68 if y > 0 else 1.05))) ** 2) + .02
    t.append(lege(klinge(1.45, blattbreite(.075, .5), .05, g, n=26), 0, -.88, .2, rx=0))
    for s in (-1, 1):
        for a in ([(.03, -.62), (.3, -.36), (.36, -.02), (.16, .08), (.1, -.08), (.2, -.12)], [(.03, .0), (.28, .22), (.5, .24), (.54, .42), (.4, .46), (.37, .36)]): t.append(rohr([(x * s, y, h(x, y) + .01) for x, y in a], [.034, .03, .024, .018, .012, .006], g, seg=8))
    t.append(lege(kugel(.13, stein_ or edelstein(Z.pal[1], Z.pal[2], .8), 3, form=lambda c: V((c.x * .8, c.y * 1.3, c.z * .6))), 0, .12, .29)); t.append(lege(reif(.135, .024, g, n=32, seg=8), 0, .12, .28, gr=(.85, 1.32, 1)))
    if leucht: t.append(rohr([(p[0] * .86, p[1] * .86, .1) for p in u], .014, leucht, roh=True, zu=True, seg=6))
    return leer(t)
def misch_hex(a, b, t): return '#%02x%02x%02x' % tuple(int(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))
def tuchbahn(b, h, mat, wellen=2.2, tief=.12, zacken=0, wind=0., n=36, saum=None):
    """Stoffbahn, Oberkante auf y = 0, hängt nach −Y. zacken: Schwalbenschwanz-Tiefe."""
    ec, fl = [], []; f = lambda u, v: V(((u - .5) * b + wind * v * v, -h * v * (1 - zacken * (1 - abs(u - .5) * 2) * v), math.sin(u * wellen * TAU + v * 3) * tief * (.25 + v) + math.sin(v * 5 + u * 2) * tief * .5 * v))
    for i in range(n + 1): ec += [f(k / n, i / n) for k in range(n + 1)]
    m = n + 1; fl = [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(n) for k in range(n)]; o = netz_('Tuch', ec, fl, mat); mo = o.modifiers.new('d', 'SOLIDIFY'); mo.thickness = .02
    if saum: r = [f(k / n, 1) for k in range(n + 1)]; return leer([o, rohr([f(0, i / n) for i in range(n + 1)] + r[1:] + [f(1, i / n) for i in range(n, -1, -1)][1:], .017, saum, roh=True, seg=6)])
    return o
def laterne(farbe='#ffc860', el_metall=None, kraft=6.):
    """Elbenlaterne: Mitte im Ursprung, etwa 1.3 hoch."""
    g = el_metall or metall(GOLD, .24); t = [drehen([(0, -.62), (.06, -.6), (.1, -.52), (.3, -.46), (.33, -.41), (.26, -.38), (0, -.38)], g), drehen([(.34, .36), (.36, .4), (.27, .48), (.13, .6), (.07, .74), (.02, .84), (0, .85)], g), lege(reif(.11, .02, g, n=28, seg=8), 0, .95)]
    for i in range(6): w = TAU * i / 6 + .26; c, s = math.cos(w), math.sin(w); t.append(rohr([(c * .27, -.42, s * .27), (c * .38, -.15, s * .38), (c * .4, .12, s * .4), (c * .31, .4, s * .31)], .022, g, seg=7)); t.append(lege(klinge(.2, blattbreite(.035), .02, g, n=8), c * .39, -.08, s * .39, ry=-math.degrees(w) + 90))
    t += [lege(zunge(.62, .2, S.flammen(FEUER if farbe != '#c4f0ff' else farbfeuer('eis'), kraft)), 0, -.34, .02), lege(kugel(.27, dunst(farbe, 1.4, 1.6), 3, form=lambda c: V((c.x, c.y * 1.25, c.z))), 0, 0, 0), lege(kugel(.075, glut(farbe, 9), 2), 0, -.16)]; licht(0, 0, 0, farbe, 14).parent = t[0]; return leer(t)
def zunge(l=1., b=.3, mat=None, knick=0.): return band([(0, 0, 0), (knick * .5 * l, l * .33, 0), (-knick * .6 * l, l * .66, 0), (knick * l * .4, l, 0)], b * 2.4, mat or flammen())
def feuer(l=1., b=.35, n=5, farben=FEUER, kraft=5., gr=1.):
    """Flammenbüschel ab dem Ursprung nach oben."""
    t = [lege(zunge(l, b, flammen(farben, kraft, gr, keim=round(zufall(0, 50), 2)), .15), 0, 0, 0)]
    for i in range(n): s = (-1) ** i; q = zufall(.45, .8); t.append(lege(zunge(l * q, b * zufall(.45, .7), flammen(farben, kraft * .8, gr, keim=round(zufall(0, 50), 2)), zufall(-.25, .25)), s * b * zufall(.2, .75), zufall(-.02, .06), zufall(-.12, .16), rz=-s * zufall(4, 22)))
    return leer(t)
def fackel(l=1.7, flamme=1.1, farben=FEUER):
    """Fackel: Korb bei y = 0, Stiel nach unten."""
    g = metall(BRONZE, .35); t = [rohr([(0, .02, 0), (0, -l, 0)], [.06, .05, .045], holz('#4d2f1c'), fein=3), drehen([(.06, -.22), (.075, -.2), (.09, -.08), (.15, .04), (.17, .1), (.13, .1), (.1, .02)], g)]
    for i in range(5): w = TAU * i / 5 + .3; c, s = math.cos(w), math.sin(w); t.append(rohr([(c * .09, -.1, s * .09), (c * .2, .06, s * .2), (c * .2, .2, s * .2), (c * .13, .3, s * .13)], [.028, .026, .018, .003], g, seg=7))
    t += [rohr([(math.cos(q * 2.6) * .064, -.3 - q * .045, math.sin(q * 2.6) * .064) for q in range(12)], .014, leder('#6b4a2e'), seg=6)]; t.append(lege(feuer(flamme, .3, 5, farben), 0, -.02, .05)); licht(0, .4, .5, farben[2], 22).parent = t[0]; return leer(t)

# ------------------------------------------------------------------ Hände und Figuren aus den Körpern des Spiels
_lager = {}
def _hole(name):
    if name not in _lager:
        vor = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=FIG + 'F_%s.fbx' % name); neu = [o for o in bpy.data.objects if o not in vor]; frau = name in ('Priesterin', 'Heilerin', 'Nachtelbpriesterin', 'Taurmeisterin', 'Seefrau', 'Klagende')
        for o in neu:
            o.name = 'Lager_%s_%s' % (name, o.name.split('.')[0]); o.hide_render = True
        _lager[name] = {o.name.split('_')[-1]: o for o in neu}
        a = next(o for o in neu if o.type == 'ARMATURE'); a.animation_data_clear(); _lager[name]['Elb'] = a; _lager[name]['frau'] = frau
    return _lager[name]
_akt = {}
def _aktion(n):
    if not _akt:
        for i in (1, 2):
            vor = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=WURZEL + '/Assets/Fremd/Quaternius/Bewegung%d.fbx' % i)
            for o in list(bpy.data.objects):
                if o not in vor: bpy.data.objects.remove(o)
        for a in bpy.data.actions: a.use_fake_user = True; _akt[a.name.split('|')[-1]] = a
    return _akt[n]
def _netz_von(o, mat, nur=None, schwelle=.3):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev, depsgraph=dg); me.transform(o.matrix_world)
    if nur:
        ids = {g.index for g in o.vertex_groups if nur(g.name)}; ok = {v.index for v in o.data.vertices if sum(g.weight for g in v.groups if g.group in ids) > schwelle}; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in ok], context='VERTS'); bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(mat); me.shade_smooth(); r = bpy.data.objects.new('Koerper', me); bpy.context.scene.collection.objects.link(r); return r
def _ruhe(a):
    for p in a.pose.bones: p.rotation_mode = 'QUATERNION'; p.location = (0, 0, 0); p.rotation_quaternion = (1, 0, 0, 0); p.scale = (1, 1, 1)
HAND = {'offen': (8, 10, 8, 4, 0, 8), 'greif': (62, 68, 74, 78, 22, 0), 'kralle': (28, 26, 28, 32, 5, 20), 'faust': (88, 90, 92, 92, 38, 0), 'zeig': (3, 78, 84, 88, 35, 0), 'schale': (26, 24, 22, 24, 0, 6), 'segen': (4, 4, 70, 76, 34, 0), 'zupf': (42, 36, 22, 12, 24, 4)}
def hand(pose='offen', mat=None, aermel=None, name='Magier', saum=None, links=False):
    """Hand: Handwurzel im Ursprung, Finger nach +Y, Handfläche zeigt auf den Betrachter, Daumen bei +X. Länge 1."""
    q = _hole(name); a = q['Elb']; a.animation_data_clear(); _ruhe(a); k = HAND[pose]
    for f, w in zip(('index', 'middle', 'ring', 'pinky'), k):
        for g, m in (('01', 1.), ('02', 1.08), ('03', .8)): a.pose.bones['%s_%s_r' % (f, g)].rotation_quaternion = Quaternion((1, 0, 0), math.radians(w * m))
        s = {'index': -1, 'middle': -.25, 'ring': .4, 'pinky': 1.1}[f]; p = a.pose.bones[f + '_01_r']; p.rotation_quaternion = Quaternion((0, 0, 1), math.radians(s * k[5])) @ p.rotation_quaternion
    for g, m in (('01', .5), ('02', 1.), ('03', 1.)): a.pose.bones['thumb_%s_r' % g].rotation_quaternion = Quaternion((1, 0, 0), math.radians(k[4] * m))
    o = _netz_von(q['Haut'], mat or haut(), lambda n: n.endswith('_r') and n.split('_')[0] in ('hand', 'index', 'middle', 'ring', 'pinky', 'thumb', 'lowerarm'), .5); o.modifiers.new('s', 'SUBSURF').render_levels = 2
    o.data.transform(Matrix(((0, -1, 0, .03), (-1, 0, 0, -.735), (0, 0, -1, 1.42), (0, 0, 0, 1)))); o.data.transform(Matrix.Scale(5.2, 4)); _ruhe(a); t = [o]
    if aermel: t += [drehen([(.3, .06), (.26, .1), (.235, .06), (.24, -.2), (.36, -.8), (.5, -1.5)], aermel, 32), lege(reif(.275, .03, saum or metall(GOLD), n=32, seg=8), 0, .06, 0, rx=90)]
    r = leer(t); return lege([r], gr=(-1, 1, 1)) if links else r
def _stoffe(name, frau, schatten_=None):
    if schatten_: return dict.fromkeys(('Haut', 'Haar', 'Kleidung', 'Augen', 'Bart'), schatten_)
    nachtelb = name.startswith('Nachtelb'); return {'Haut': bildhaut(FIG + 'T_Haut_Elf_%s_farbe.png' % ('Female' if frau else 'Male'), farbton='#6a5a8c' if nachtelb else None), 'Haar': bildhaut(FIG + 'T_Haar_farbe.png', farbton='#ffffff' if nachtelb else None, hell=1.6 if nachtelb else 1.), 'Kleidung': bildhaut(FIG + 'T_%s_farbe.png' % name), 'Augen': bildhaut(FIG + 'T_Auge_Brown.png')}
def figur(name='Krieger', aktion=None, t=.5, mat=None, nur=None, ohne=()):
    """Ganze Figur in einer Haltung: Füße im Ursprung, Größe 1.75, Blick zum Betrachter."""
    q = _hole(name); a = q['Elb']; _ruhe(a)
    if aktion:
        ac = _aktion(aktion); a.animation_data_create(); a.animation_data.action = ac
        if ac.slots: a.animation_data.action_slot = ac.slots[0]
        f0, f1 = ac.frame_range; bpy.context.scene.frame_set(int(f0 + (f1 - f0) * t))
    st = _stoffe(name, q['frau'], mat); te = [_netz_von(o, st.get(n, st['Kleidung']), nur) for n, o in q.items() if n not in ('Elb', 'frau') and n not in ohne and o.type == 'MESH']; a.animation_data_clear(); _ruhe(a)
    return lege([lege(te, rx=-90)])
def kopf(name='Priesterin', mat=None, ohne=()):
    """Büste: Augenhöhe im Ursprung, Kopfhöhe etwa 1."""
    f = figur(name, None, 0, mat, lambda n: n in ('Head', 'neck_01', 'spine_03', 'clavicle_l', 'clavicle_r'), ohne); return lege([lege(f, 0, -1.66 * 3.6, 0, gr=3.6)])

# ------------------------------------------------------------------ Tiere
def feder(l=.8, b=.09, mat=None, krumm=.12, kiel=None):
    m = mat or tuch('#e8e4dc'); return leer([klinge(l, lambda q: b * (min(1, q / .18) ** .7 if q < .18 else (1 - ((q - .18) / .82) ** 2.6)) if q < 1 else 0, .014, m, krumm=lambda q: krumm * l * q * q, n=22), rohr([(krumm * l * (i / 8) ** 2, l * i / 8 - (.12 * l if i == 0 else 0), .016) for i in range(9)], [.014, .01, .002], kiel or m, seg=6, roh=True)])
def fluegel(l=1.2, n=9, mat=None, deck=None, s=1, faecher=95, ab=0):
    """Schwinge: Schulter im Ursprung, spannt nach +X (s = 1), Federn nach unten gefächert."""
    t = []; arm = weich([(0, 0, 0), (.28 * l, .2 * l, .04), (.55 * l, .24 * l, .02), (.8 * l, .1 * l, 0)], 8); m = len(arm) - 1; an = lambda q: arm[min(m, int(q * m))]
    for lage, (k, le, br, ma, z) in enumerate(((n, .75, .1, mat, 0), (n + 1, .42, .085, deck or mat, .03), (n + 2, .22, .07, deck or mat, .055))):
        for i in range(k): q = i / (k - 1); p = an(.12 + q * .88); w = -178 + ab + faecher * q ** 1.25 ; g = le * l * (.62 + .5 * q); t.append(lege(feder(g, br * l, ma, .1 * -1), p.x, p.y, z - i * .003, rz=w))
    t.append(rohr([tuple(p) for p in arm[::4]] + [tuple(arm[-1])], [.075 * l, .06 * l, .04 * l, .015], deck or mat, seg=10)); r = leer(t); return lege([r], gr=(s, 1, 1))
def falke(mat=None, deck=None, schnabel=None, auge=None):
    """Falke im Sturz, Kopf nach +Y, Schwingen halb angelegt; Rücken zum Betrachter."""
    a, b = mat or tuch('#8a7bd0'), deck or tuch('#4a3f86'); t = [lege(fluegel(1.15, 9, a, b, s, 88, 10), .1 * s, .22, 0, rz=s * 14, ry=s * -18) for s in (-1, 1)]
    t += [rohr([(0, -.42, 0), (0, -.1, .03), (0, .25, .05), (0, .46, .05), (0, .6, .04), (0, .72, .0)], [.05, .14, .19, .14, .12, .04], b, seg=16)] + [lege(feder(.62, .075, a, .0), 0, -.32, -.02, rz=180 + w) for w in (-24, -14, -5, 5, 14, 24)]
    t.append(rohr([(0, .66, .02), (0, .78, .03), (0, .84, -.03)], [.06, .038, .004], schnabel or metall(GOLD, .3), seg=8)); t += [lege(kugel(.026, auge or glut('#fff2b0', 6), 2), .075 * s, .63, .1) for s in (-1, 1)]; return leer(t)
def spinne(gr=1., panzer=None, zeichen=None, beine=1., hoch=.32):
    """Spinne von oben, Kopf nach +Y."""
    m = panzer or metall('#2a2036', .22); g = zeichen or glut(Z.pal[2], 5); f = lambda c: V((c.x * .86, c.y * 1.22, c.z * .85)); t = [lege(kugel(.3, m, 4, form=f), 0, -.42, .1), lege(kugel(.17, m, 3, form=lambda c: V((c.x, c.y * 1.15, c.z * .7))), 0, .05, .06), lege(kugel(.1, m, 3), 0, .23, .05)]
    t += [lege(stern(.17, g, 4, .32, .05, 1.), 0, -.42, .335), lege(stern(.075, g, 4, .35, .04, 1.), 0, -.2, .27)] + [lege(kugel(.02, g, 1), x, .3, .1 + z) for x, z in ((-.05, .03), (.05, .03), (-.025, .06), (.025, .06))]
    for s in (-1, 1):
        t.append(rohr([(.05 * s, .3, .02), (.08 * s, .4, 0), (.02 * s, .47, -.04)], [.03, .022, .002], m, seg=7))
        for i, (w, l) in enumerate(((62, 1.08), (24, .92), (-16, .92), (-52, 1.2))): w = math.radians(w); c, d = math.cos(w) * s, math.sin(w); q = l * beine; t.append(rohr([(.12 * s, .06 + d * .1, .06), (c * q * .4, .05 + d * q * .4 + .04, hoch), (c * q * .72, .04 + d * q * .78, .1), (c * q * .86, d * q * 1.06, -.12)], [.045, .038, .026, .004], m, seg=8, fein=7))
    return lege([leer(t)], gr=gr)
def netz(r=1., speichen=9, ringe=6, d=.013, mat=None, haengt=.13, loch=0.):
    m = mat or glut(Z.pal[2], 2.2); t = []; w = [TAU * (i + zufall(-.12, .12)) / speichen for i in range(speichen)]; l = [r * zufall(.9, 1.15) for _ in w]
    for a, q in zip(w, l): t.append(rohr([(math.cos(a) * loch * r, math.sin(a) * loch * r, 0), (math.cos(a) * q, math.sin(a) * q, 0)], d * 1.25, m, seg=6, fein=2))
    for i in range(1, ringe + 1):
        f = (i / ringe) ** 1.15 * .95
        if f < loch: continue
        for k in range(speichen): a, b = w[k], w[(k + 1) % speichen] + (TAU if k == speichen - 1 else 0); p, q = l[k] * f, l[(k + 1) % speichen] * f; c = (a + b) / 2; h = (p + q) / 2 * math.cos((b - a) / 2) * (1 - haengt); t.append(rohr([(math.cos(a) * p, math.sin(a) * p, 0), (math.cos(c) * h, math.sin(c) * h, 0), (math.cos(b) * q, math.sin(b) * q, 0)], d * .8, m, seg=5, fein=5))
    return leer(t)

# ------------------------------------------------------------------ Natur und Himmel
def blitz(a, b, d=.035, farbe=None, kraft=7., aeste=3, zack=.16, n=9):
    """Verästelter Blitz von a nach b."""
    a, b = v3(a), v3(b); l = (b - a).length; s = (b - a).normalized(); q = V((-s.y, s.x, 0)); p = [a.lerp(b, i / n) + q * (zufall(-1, 1) * zack * l * .5 if 0 < i < n else 0) * (.55 + .45 * (-1) ** i) for i in range(n + 1)]; m = glut(farbe or Z.pal[2], kraft); t = [rohr(p, lambda u: d * (1 - u * .7), m, seg=6, roh=True, glatt=False), rohr(p, lambda u: d * 3.2 * (1 - u * .6), dunst(farbe or Z.pal[1], 1.2, 2.2), seg=10, roh=True)]
    for _ in range(aeste): i = Z.r.randrange(1, n - 1); w = math.radians(zufall(25, 60) * Z.r.choice((-1, 1))); r = V((s.x * math.cos(w) - s.y * math.sin(w), s.x * math.sin(w) + s.y * math.cos(w), zufall(-.2, .3))); t.append(blitz(p[i], p[i] + r * l * zufall(.2, .4), d * .5, farbe, kraft * .8, 0, zack * 1.2, 5))
    return leer(t)
def mond(r=.7, mat=None, sichel=None):
    """Mondscheibe mit Kratern; sichel 0..1 schiebt den Schatten."""
    @S.stoff
    def mondhaut(f='#e8e0d0'): n = rausch(2.2, 7, .3); k = rausch(3.5, voronoi=True); return S._bsdf(mix(n.glatt(.4, .62) * .75, f, misch(f, '#3a3450', .65)), 0, .9, .2, bump=n, bumpkraft=.5, kante=0., dunkel=0., leucht=mix(n.glatt(.4, .62) * .75, f, misch(f, '#2a2440', .7)), leuchtkraft=.7)
    if sichel is None: return kugel(r, mat or mondhaut(), 5)
    n = 48; ec, fl = [], []; m = mat or mondhaut()
    for i in range(n + 1):
        a = math.pi / 2 + math.pi * i / n; o = V((math.cos(a) * r, math.sin(a) * r, 0)); q = V((math.cos(a) * r * sichel, math.sin(a) * r * .97, 0)); d = (o - q).length * .32
        ec += [o, o.lerp(q, .3) + V((0, 0, d)), o.lerp(q, .7) + V((0, 0, d)), q, o.lerp(q, .5) - V((0, 0, d))]
    for i in range(n):
        for k in range(5): a, b = i * 5 + k, i * 5 + (k + 1) % 5; fl.append((a, b, b + 5, a + 5))
    o = netz_('Sichel', ec, fl, m); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=.8); return o
def baum(h=1.6, mat=None, krone=None, keim=1, weite=1., tiefe=5, blatt=.05):
    """Baum: Wurzel im Ursprung, mit Leuchtlaub."""
    q = random.Random(keim); m = mat or holz('#cfc3a8'); t = []; laub = []
    def ast(p, r, l, d, k):
        e = p + r * l; mi = p.lerp(e, .5) + V((q.uniform(-.08, .08), 0, q.uniform(-.08, .08))) * l; t.append(rohr([p, mi, e], [d, d * .82, d * .62], m, seg=8, fein=4))
        if k == 0 or k < 3: laub.append(e)
        if k: 
            for i in range(3 if k == tiefe else 2): w = q.uniform(.35, .75) * weite * (1 if i % 2 else -1) if i < 2 else 0; z = q.uniform(-.5, .5); r2 = (Matrix.Rotation(w, 3, 'Z') @ Matrix.Rotation(z, 3, 'X') @ r + V((0, .1, 0))).normalized(); ast(e, r2, l * q.uniform(.68, .84), d * .62, k - 1)
    ast(V((0, 0, 0)), V((0, 1, 0)), h * .3, h * .055, tiefe)
    for i in range(5): w = TAU * i / 5; t.append(rohr([(0, h * .1, 0), (math.cos(w) * .08 * h, h * .02, math.sin(w) * .08 * h), (math.cos(w) * .2 * h, -.03, math.sin(w) * .2 * h)], [h * .045, h * .03, .004], m, seg=7))
    if krone:
        for p in laub: t += [nach(klinge(blatt * 2.2, blattbreite(blatt * .5), blatt * .12, krone, n=6), p + V([q.gauss(0, blatt) for _ in range(3)]), p + V((q.gauss(0, 1), q.gauss(.2, 1), q.gauss(.4, .6)))) for _ in range(2)]
    return leer(t)
def boden(mat=None, y=-.55, riss=None, gr=1.):
    """Felsboden, der nach hinten läuft."""
    m = mat or stein('#6b5a4c'); n = 70; k = zufall(0, 90); ec = []
    for i in range(n + 1):
        for j in range(n + 1): x, z = (j / n - .5) * 5, 2.2 - i / n * 6; h = noise.noise(V((x * 1.6, z * 1.6, k))) * .16 + noise.noise(V((x * 5, z * 5, k))) * .05; ec.append((x, y + h * gr, z))
    return netz_('Boden', ec, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)], m, False)
def eisgruppe(n=7, l=.9, r=.13, faecher=70, mat=None, keim=3):
    q = random.Random(keim); t = []
    for i in range(n): u = (i / (n - 1) - .5) * 2; t.append(lege(kristall(l * (1 - abs(u) * .5) * q.uniform(.8, 1.1), r * q.uniform(.7, 1.1), mat or eis(), keim=keim * 9 + i), u * r * 1.6, 0, q.uniform(-.2, .2), rz=-u * faecher * .5 + q.uniform(-5, 5), rx=q.uniform(-8, 18)))
    return leer(t)
def flocke(r=.8, mat=None, d=.03):
    m = mat or eis(milch=.6); t = [lege(stern(r * .3, m, 6, .5, .12, 1.), 0, 0, .02)]
    for i in range(6):
        a = [rohr([(0, 0, 0), (0, r, 0)], [d, d * .8, d * .5], m, seg=6, fein=2, glatt=False), lege(klinge(r * .28, blattbreite(r * .07, .5), .04, m, n=8), 0, r * .84)]
        for s in (-1, 1): a += [rohr([(0, r * h, 0), (s * r * g, r * (h + g * .7), 0)], [d * .8, d * .35], m, seg=6, fein=2, glatt=False) for h, g in ((.32, .2), (.54, .24), (.74, .14))]
        t.append(lege(a, rz=60 * i))
    return leer(t)
def tropfen(r=.2, mat=None): return drehen([(r * math.sin(math.pi * q) ** 1. * (1 - q * .55) * 1.25 if q else 0, r * (q * 3.2 - 1)) for q in (i / 22 for i in range(23))], mat or edelstein('#c01020', '#ff9a90', .7), 28)
def auge(farbe='#ffcf5a', schlitz=0., r=.5, lid=None, offen=.62):
    """Auge mit Lidern, blickt auf den Betrachter."""
    li = lid or haut('#c98f70'); b = kugel(r * 1.0, S.iris(farbe, schlitz), 5); b.data.transform(Matrix.Scale(1 / (r * 2) * 1.0, 4)); b.scale = (r * 2,) * 3; t = [b]; w = r * 1.25; n = 24
    for s in (1, -1):
        ec, fl = [], []; rei = 9
        for i in range(n + 1):
            u = i / n * 2 - 1; x = u * w * 1.12; y0 = s * r * offen * (1 - abs(u) ** 2.1) * (1. if s > 0 else .72) + (.12 * r * u)
            for k in range(rei): q = k / (rei - 1); y = y0 + s * q * r * .95; z = math.sqrt(max(r * r * 1.18 - min(x * x * .8, r * r * .95) - min(y * y, r * r) * .55, .004)) * 1.0 + .05 * math.sin(q * math.pi) - q * q * .22; ec.append((x, y, z))
        fl = [(i * rei + k, i * rei + k + 1, (i + 1) * rei + k + 1, (i + 1) * rei + k) for i in range(n) for k in range(rei - 1)]; o = netz_('Lid', ec, fl, li); o.modifiers.new('d', 'SOLIDIFY').thickness = .05; t.append(o)
        t.append(rohr([ec[i * rei] for i in range(0, n + 1, 2)], .022 * r * 2, tuch('#140a10'), seg=7))
    return leer(t)
def amboss(mat=None):
    m = mat or metall('#6a6e7a', .38); u = [(-.75, .22), (-.35, .06), (-.2, -.02), (-.14, -.22), (-.32, -.38), (-.36, -.48), (.36, -.48), (.32, -.38), (.14, -.22), (.2, -.02), (.42, .06), (.46, .24), (-.35, .26)]; return lege([lege(platte(u, .44, m, .025), 0, 0, -.22)])
def kette(p, m=None, gr=.13, d=.035):
    """Glieder entlang der Punkte."""
    m = m or metall('#8a8f9c', .3); q = weich(p, 40); t = []; l = 0; nx = 0; i = 0
    for a, b in zip(q, q[1:]):
        l += (b - a).length
        if l >= nx: t.append(nach([lege(rohr([(math.cos(w) * gr * .62, math.sin(w) * gr + (gr * .3 if math.sin(w) > 0 else -gr * .3), 0) for w in (TAU * k / 20 for k in range(20))], d, m, roh=True, zu=True, seg=8))], a, a + (b - a).normalized(), rolle=20 + 90 * (i % 2))); nx += gr * 1.75; i += 1
    return leer(t)
