"""Prüfbilder der Spinnen von Akt IX und der Amme mit ihren sechs Seidenarmen. Die Beine werden gerechnet wie in Gegner.cs (Spinne.Gelenke).
Aufruf über akt9_spinnen_export.py -- Bild Name [Einbau]. Bilder nach /tmp/akt9/bild/."""
import akt9_schau as F; from akt9_schau import *; import akt9_spinnen_export as T9; from akt9_spinnen_export import SITZ, KIT, ROH, FARBEN, werkstoff
from akt9_figuren import AMMENSITZ
LA, LB, LC = .35, 1.5, 2.1; NETZ = {}; WO = [ROH]
def teil(n):
    if n not in NETZ:
        p = WO[0] + n + '.fbx'; p = p if os.path.exists(p) else KIT + n + '.fbx'; o = lade(p)[0]; o.data.transform(o.matrix_world); m = o.data; [m.materials.__setitem__(i, werkstoff(q.name.split('.')[0])) for i, q in enumerate(list(m.materials))]; bpy.data.objects.remove(o); NETZ[n] = m
    return NETZ[n]
def setz(n, M): o = bpy.data.objects.new(n, teil(n)); o.matrix_world = M; bpy.context.scene.collection.objects.link(o); return o
def richte(n, von, nach, g):
    x = (nach - von).normalized(); z = Vector((0, 0, 1)) - x * x.z; z = z.normalized() if z.length > .03 else Vector((0, -1, 0)); y = z.cross(x); R = Matrix((x, y, z)).transposed().to_4x4(); return setz(n, Matrix.Translation(von) @ R @ Matrix.Scale(g, 4))
def spinne(form, g, ort=(0, 0), dreh=0., gang=0., biss=0., duck=0., heb=0.):
    """Gibt die Lage des Leibes zurück, damit ein Reiter aufsitzen kann"""
    bein = form if os.path.exists(WO[0] + form + 'LegFemur.fbx') else 'Spinne'; W = Matrix.Translation((*ort, 0)) @ Matrix.Rotation(math.radians(dreh), 4, 'Z'); h = 1.15 * g * (1 - duck * .45); vor = biss * .55 * g - duck * .3 * g
    L = W @ Matrix.Translation((0, -vor, h)) @ Matrix.Rotation(math.radians(-biss * 24 + duck * 10), 4, 'X') @ Matrix.Scale(g, 4); setz(form + 'Body', L); setz(form + 'Abdomen', L @ Matrix.Translation((0, .62, .05)) @ Matrix.Rotation(math.radians(8 + biss * 22), 4, 'X'))
    for i in range(8):
        se, k = (1, i) if i < 4 else (-1, i - 4); w = math.radians((38, 72, 106, 142)[k]); r = Vector((sin(w) * se, -cos(w), 0)); gr = (k + (se < 0)) % 2; H = W @ Vector((r.x * .42 * g, r.y * .55 * g - vor, h + .02 * g)); fu = Vector((r.x * 2.35, r.y * 2.45, 0)) * g
        if gang: fu += Vector((0, -.62 if gr else .55, .42 if gr else 0)) * g * gang
        if heb and k == 0: fu = Vector((r.x * 1.5, -2.5, 1.5 + .3 * se)) * g * heb + fu * (1 - heb)
        f = W @ fu; zu = f - H; fl = Vector((zu.x, zu.y, 0)).normalized(); a1 = H + (fl + Vector((0, 0, .35))).normalized() * LA * g; richte(bein + 'LegCoxa', H, a1, g); d = f - a1; l = max(.7 * g, min(d.length, (LB + LC) * g * .995)); c = max(-1, min(1, ((LB * g) ** 2 + l * l - (LC * g) ** 2) / (2 * LB * g * l))); n = d.cross(Vector((0, 0, 1))).normalized()
        kn = a1 + (Matrix.Rotation(math.acos(c), 3, n) @ d.normalized()) * LB * g; richte(bein + 'LegFemur', a1, kn, g); richte(bein + 'LegTibia', kn, a1 + d.normalized() * l, g)
    return L
def reiter(e, L, g, clip='Reiten_Loop', anteil=.2):
    """Setzt den Reiter mit dem Becken auf den Sattel, wie class Sitz im Vorschlag (akt9_einbau.md)"""
    a = bpy.data.actions[clip].frame_range; e.stell(clip, a[0] + (a[1] - a[0]) * anteil)
    be = e.W('pelvis').translation; dg = bpy.context.evaluated_depsgraph_get(); q = L.to_quaternion().to_matrix().to_4x4(); ziel = L @ SITZ; M = Matrix.Translation(ziel + q @ Vector((0, 0, .105))) @ q @ Matrix.Translation(-be); aus = []
    for o in e.netze: k = bpy.data.objects.new('R', bpy.data.meshes.new_from_object(o.evaluated_get(dg))); k.matrix_world = M @ o.matrix_world; aus.append(k)
    for w, b, rel in e.halt.values(): k = bpy.data.objects.new('R', w.data); k.matrix_world = M @ starr(e.W(b)) @ rel; aus.append(k)
    [bpy.context.scene.collection.objects.link(k) for k in aus]
def amme(e, name, anteil, ort, dreh, griff=0.):
    g = 1.45; r = bpy.data.actions[name].frame_range; M = Matrix.Translation((*ort, 0)) @ Matrix.Rotation(math.radians(dreh), 4, 'Z') @ Matrix.Scale(g, 4); e.null(); ruhe = e.W('spine_03').copy(); e.stand(name, anteil, ort, dreh, g); K = M @ e.W('spine_03') @ ruhe.inverted()
    for k, (x, y, z) in enumerate(AMMENSITZ):
        for sd in (1, -1):
            s = K @ Vector((sd * x, y, z)); R = K.to_quaternion(); o = R @ Vector((sd * (.95, 1., .80)[k], (.30, .34, .40)[k], (.62, .10, -.42)[k])).normalized(); u = R @ (Vector((sd * (.12, .30, .30)[k], -1, (.42, .10, -.12)[k])).normalized().lerp(Vector((-sd * .45, -1, .05)), griff)); hd = R @ Vector((-sd * .25, -1, -.05 - .3 * griff)); a = s + o.normalized() * .62 * g; b = a + u.normalized() * .70 * g; richte('AmmeArmOben', s, a, g); richte('AmmeArmUnten', a, b, g); richte('AmmeHand', b, b + hd, g)
def foto9(n, von, ziel, b, h, br): foto(n, von, ziel, b, h, br)
def zeige(name, rest):
    bpy.ops.wm.read_factory_settings(use_empty=True); WO[0] = KIT if 'Einbau' in rest else ROH; F.ORT9 = S.FIG if 'Einbau' in rest else F.ORT9
    if name in ('Amme', 'Reitspinne', 'Spiel'): aktionen()
    buehne()
    if name in ('Spiegelspinne', 'Spiegelkoenigin', 'Reitspinne'):
        reit = name == 'Reitspinne'; e = Elb('Nachtelbschuetze') if reit else None
        for i, (d, k) in enumerate(((25, {}), (90, {}), (205, {}))): L = spinne(name, .8, ((i - 1) * 4.6, 0), d, **k); (reiter(e, L, .8) if reit and i else None)
        for i, (d, k) in enumerate(((30, dict(gang=1)), (30, dict(biss=1, heb=1)), (30, dict(duck=1)))): L = spinne(name, .8, ((i - 1) * 4.6, 40), d, **k); (reiter(e, L, .8) if reit else None)
        L = spinne(name, .8, (0, 80), 28); (reiter(e, L, .8) if reit else None); e and e.weg(); [leuchten((x, y), 2.0) for x, y in ((-4.6, 0), (0, 0), (4.6, 0), (-4.6, 40), (0, 40), (4.6, 40), (0, 80))]
        for r, y in (('ansicht', 0), ('posen', 40)): foto(name + '_' + r, (0, -15, 6.0), (0, y, .85), 2000, 720, 43)
        if reit: spinne(name, .8, (0, 120), 28); [leuchten((0, 120), 2.0)]; foto(name + '_sattel', (-2.2, -3.0, 2.6), (0, 120, 1.15), 1500, 900, 60)
        foto(name + '_nah', (-.3, -4.6, 2.3), (0, 80, .95), 1500, 900, 48)
    if name == 'Amme':
        e = Elb('Amme')
        for i, d in enumerate((20, 90, 200)): amme(e, 'Idle_Loop', .1, ((i - 1) * 3.4, 0), d)
        for i, (n, t, gf) in enumerate((('Walk_Loop', .3, .3), ('Spell_Simple_Shoot', .35, 1.), ('Hit_Chest', .4, 0.))): amme(e, n, t, ((i - 1) * 3.4, 40), 25, gf)
        e.weg(); [leuchten((x, y), 1.8) for x in (-3.4, 0, 3.4) for y in (0, 40)]
        for r, y in (('arme', 0), ('arme_posen', 40)): foto('Amme_' + r, (0, -14, 3.4), (0, y, 1.35), 2000, 800, 52)
    if name == 'Spiel':
        spinne('Spiegelkoenigin', 1.6, (0, 2.6), 15, heb=1); L = spinne('Reitspinne', .8, (-4.6, .4), 40, gang=1); e = Elb('Nachtelbschuetze'); reiter(e, L, .8); e.weg(); [spinne('Spiegelspinne', .42, p, d, gang=.7) for p, d in (((3.6, -.6), -30), ((5.3, .5), -50), ((2.4, -1.9), 10))]; spinne('Spinne', .42, (-1.2, -1.7), 20)
        a = Elb('Amme'); amme(a, 'Idle_Loop', .1, (5.4, 3.6), -20, .3); a.weg(); k = Elb('Nachtelbklinge'); k.stand('Idle_Loop', .1, (.6, -1.6), 20); k.weg(); kamera_spiel(1280, 800, (0, .6, .5)); nacht(); licht((2, -2, 4), (0, 1, 1), 260, (1, .65, .35), 3); male(AUS + 'Spinnen_spiel.png')
