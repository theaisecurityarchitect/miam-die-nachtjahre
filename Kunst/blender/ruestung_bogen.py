"""Prüfbögen: acht Figuren (oben Mann, unten Frau, Pracht 1 bis 4) mit Waffe, vorn, hinten, zwei Angriffe, Lauf.
blender -b -P ruestung_bogen.py -- <platte|leder|tuch|grund> <Ordner für die Einzelbilder> [Ansicht ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from ruestung_schau import *; from ruestung_waffen import *
VORN = Matrix(((-1, 0, 0), (0, 0, -1), (0, -1, 0))) # Halte() in Figurenbau.cs: Spitze nach vorn
class Bewaffnet(Puppe):
    def __init__(s, klasse, traegt, p, schein):
        super().__init__(klasse, traegt, schein=schein, waffe=GRUND[klasse]['waffe'] if FAMILIEN[GRUND[klasse]['waffe']][1] == 'haende' else None, wp=p); s.w = []; n = GRUND[klasse]['waffe']; _, halt, dazu = FAMILIEN[n]; R = lambda b: s.arm.data.bones[b].matrix_local; g = GRUND[klasse]; s.stab = halt == 'stab'
        def her(n, knochen, ort, D=VORN): o = waffe(n, p); faerbe(o, p, HAUS[klasse], g['zweit'], g['leder'], SCHEIN[schein]); s.w.append((o, knochen, R(knochen).inverted() @ (Matrix.Translation(ort) @ D.to_4x4()))); return o
        griff = lambda q: R('hand_' + q).translation.lerp(R('middle_01_' + q).translation, .85) - Vector((0, 0, .035))
        if halt in ('stab', 'hand'):
            o = her(n, 'hand_r', griff('r'))
            if s.stab: pose(s.arm, 'Idle_Loop', 5, True); bpy.context.view_layer.update(); H = s.arm.pose.bones['hand_r'].matrix; T = Vector((0, -.06, 1)).to_track_quat('Z', 'Y').to_matrix().to_4x4(); T.translation = H @ (R('hand_r').inverted() @ griff('r')); T.translation.z = -min(v.co.z for v in o.data.vertices); s.w[-1] = (o, 'hand_r', H.inverted() @ T)
        if halt == 'schwebt': # Pult links vor dem Helden, wie in Garderobe.cs
            n = Vector((-.22, .80, .55)).normalized(); z = (Vector((0, 0, 1)) - n * n.z).normalized(); M = Matrix(((-n).cross(z), -n, z)).transposed().to_4x4(); M.translation = Vector((.42, -.36, 1.24)); s.frei = waffe(FAMILIEN and GRUND[klasse]['waffe'], p); faerbe(s.frei, p, HAUS[klasse], g['zweit'], g['leder'], SCHEIN[schein]); s.w.append((s.frei, None, M))
        if dazu == 'paar': her(n, 'hand_l', griff('l'), VORN @ Matrix.Rotation(pi, 3, 'X')) # die zweite Klinge liegt am Unterarm
        s.beuge = halt == 'arm'; s.faust = dazu == 'paar'
        if s.beuge: # die Harfe steht aufrecht in der Armbeuge, wie in Figurenbau.cs
            o = her(n, 'hand_l', griff('l')); pose(s.arm, 'Idle_Loop', 5, False, True); bpy.context.view_layer.update(); H = s.arm.pose.bones['hand_l'].matrix; up = Vector((.10, .16, 1)).normalized(); y = Vector((.80, .60, 0)); y = (y - up * y.dot(up)).normalized(); T = Matrix((y.cross(up), y, up)).transposed().to_4x4(); T.translation = H @ (R('hand_l').inverted() @ griff('l')) - T.to_3x3() @ Vector((-.122, 0, .245)); s.w[-1] = (o, 'hand_l', H.inverted() @ T)
        if halt == 'links': her(n, 'hand_l', griff('l'))
        if dazu == 'schild': her('schild', 'lowerarm_l', R('lowerarm_l').translation.lerp(R('hand_l').translation, .55) + Vector((0, 0, .06)))
        if dazu == 'koecher': k = s.k; k.neu(p); k.koecher_(); o = fertig(k, 'koecher'); faerbe(o, p, HAUS[klasse], g['zweit'], g['leder'], SCHEIN[schein]); s.teile['koecher'] = o
    def stell(s, ort, dreh, akt, bild_, frei):
        pose(s.arm, akt, bild_, s.stab and not frei, s.beuge, s.faust); s.arm.rotation_mode = 'XYZ'; s.arm.rotation_euler.z = dreh; s.arm.location = ort; bpy.context.view_layer.update()
        for o, b, M in s.w: o.matrix_world = s.arm.matrix_world @ (s.arm.pose.bones[b].matrix if b else Matrix()) @ M
ALT = ('Krieger', 'Klinge', 'Bogenschuetze', 'Magier', 'Priesterin', 'Heilerin', 'Nachtelbpriesterin')
NEU = ('Nachtschuldner', 'Waldrufer', 'Nebelrufer', 'Schwurhueter', 'Tuerschatten', 'Winteraxt', 'Liedtraeger', 'Breschenschmied', 'Drachenwacht', 'Segelhand', 'Grundhorcher')
FORM = dict(platte=('segel', 'Krieger', 'Klinge', 'blau'), leder=('feder', 'Bogenschuetze', 'Klinge', 'gruen'), tuch=('pelz', 'Magier', 'Priesterin', 'gold'))
ANSICHT = dict(vorn=(.25, 'Idle_Loop', 5, False), hinten=(pi + .3, 'Idle_Loop', 5, False), hieb=(.35, 'Sword_Regular_A', 14, True), zauber=(-.5, 'Spell_Simple_Shoot', 10, True), lauf=(.9, 'Jog_Fwd_Loop', 8, False))
A = sys.argv[sys.argv.index('--') + 1:]; form, ordner = A[0], A[1]; aktionen(); PL = ('ruestung', 'helm', 'schultern', 'handschuhe', 'guertel', 'stiefel'); F = []; t = time.time()
if form == 'grund': F = [Bewaffnet(k, {}, 1, 'weiss') for k in GRUND]; breit, reihe = 1.25, 9
elif form == 'neu': # die Klassen der drei Wellen, oben im Grundkleid, unten in ihrer Rüstung
    P = [int(x) for x in os.environ.get('PRACHT', '1 3').split()]; F = [Bewaffnet(k, {} if i == 0 and len(P) > 1 else {**{x: (GRUND[k]['stil'], p) for x in PL}, 'umhang': (GRUND[k]['umhang'], p)}, p, {'Nachtschuldner': 'glut', 'Waldrufer': 'gruen', 'Nebelrufer': 'blau', 'Schwurhueter': 'gold', 'Tuerschatten': 'weiss', 'Winteraxt': 'blau', 'Liedtraeger': 'gruen', 'Breschenschmied': 'glut', 'Drachenwacht': 'glut', 'Segelhand': 'blau', 'Grundhorcher': 'gold', 'Krieger': 'blau', 'Klinge': 'glut', 'Bogenschuetze': 'gruen', 'Magier': 'blau', 'Priesterin': 'gold', 'Heilerin': 'gruen', 'Nachtelbpriesterin': 'violett'}[k]) for i, p in enumerate(P) for k in ALT + NEU if k in os.environ.get('KLASSE', ' '.join(NEU)).split()]; breit, reihe = 1.45, len(F) // len(P)
else:
    um, m, w, sch = FORM[form]; breit, reihe = 1.45, 4; F = [Bewaffnet(k, {**{x: (form, p) for x in PL}, 'umhang': (um, p)}, p, ('weiss', 'gruen', 'blau', sch if sch != 'blau' else 'glut')[p - 1]) for k in (m, w) for p in (1, 2, 3, 4)]
print('Bau %.0f s' % (time.time() - t)); mi = (reihe - 1) * breit / 2; c = szene(1800, 760, 70)
licht((mi - 3, -5, 4.5), (mi, 0, 1), 1000, (1, .84, .66), 2.5); licht((mi + 4.5, 3.5, 3.5), (mi, 0, 1.2), 1200, (.45, .68, 1), 2.5); licht((mi - 4.5, 3.5, 3), (mi, 0, 1.2), 900, (.5, .7, 1), 2.5)
b = bpy.data.meshes.new('Boden'); b.from_pydata([(-9, -9, 0), (15, -9, 0), (15, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); bo = bpy.data.objects.new('Boden', b); bpy.context.scene.collection.objects.link(bo); ma = bpy.data.materials.new('Boden'); ma.use_nodes = True; ma.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.035, .035, .04, 1); b.materials.append(ma)
blick(c, (mi, -12.5, 2.3), (mi, 0, 1.10)); c.data.lens = 36 * 12.5 / (breit * reihe + .2)
def einzeln(a):
    """nah: Kopf und Schultern bildfüllend. ruecken: dasselbe von hinten. spiel: Blick der Spielkamera"""
    hinten = a == 'ruecken'; [setattr(o, 'hide_render', False) for f in F for o in list(f.teile.values()) + [x[0] for x in f.w] if o]
    ohne = a == 'frei'; a = 'ganz' if ohne else a; [setattr(x[0], 'hide_render', ohne) for f in F for x in f.w] # frei: ohne Waffe, damit das Kleid zu sehen ist
    for i, f in enumerate(F): f.stell((i * 6, 0, 0), (pi + .5 if hinten else .35) if a != 'spiel' else .5, 'Idle_Loop', 5, False)
    L = [o for o in bpy.data.objects if o.type == 'LIGHT']; [setattr(o, 'hide_render', True) for o in L]; N = [licht((0, 0, 0), (0, 0, 1), e, fa, 1.2) for e, fa in ((170, (1, .85, .68)), (260, (.45, .68, 1)), (170, (.5, .7, 1)))]; sc = bpy.context.scene; w = (sc.render.resolution_x, sc.render.resolution_y, c.data.lens); sc.render.resolution_x, sc.render.resolution_y = 900, 900
    for i, f in enumerate(F):
        x = i * 6
        for o, d in zip(N, ((-1.4, -2.6, 3.), (1.9, 1.6, 2.4), (-1.9, 1.5, 2.2))): blick(o, (x + d[0], d[1], d[2]), (x, 0, 1.4))
        if a == 'spiel': c.data.lens = 120; blick(c, (x, -5.6, 6.6), (x, 0, .95))
        else: c.data.lens = 85; blick(c, (x + .25, -2.75, 1.85), (x, 0, 1.56))
        if a == 'ganz': c.data.lens = 85; blick(c, (x + .5, -5.2, 1.5), (x, 0, 1.0))
        male(f"{ordner}/{form}_{'frei' if ohne else a}_{i}.png")
    [bpy.data.objects.remove(o) for o in N]; [setattr(o, 'hide_render', False) for o in L]; sc.render.resolution_x, sc.render.resolution_y, c.data.lens = w; blick(c, (mi, -12.5, 2.3), (mi, 0, 1.10))
for a in A[2:] or ANSICHT:
    if a in ('nah', 'ruecken', 'spiel', 'ganz', 'frei'): einzeln(a); continue
    dr, akt, bi, frei = ANSICHT[a]
    for r in (0, 1):
        for i, f in enumerate(F):
            da = i // reihe == r; [setattr(o, 'hide_render', not da) for o in list(f.teile.values()) + [x[0] for x in f.w] if o]
            if da: f.stell((i % reihe * breit, 0, 0), dr, akt, bi, frei)
            if da and a == 'lauf': zug(f, .22)
        male(f'{ordner}/{form}_{a}_{r}.png')
print('FERTIG %.0f s' % (time.time() - t))
