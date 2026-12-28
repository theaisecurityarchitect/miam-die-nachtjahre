"""Prüfbilder zu Akt IX: liest die ausgegebenen FBX und Texturen zurück, nimmt Haltungen aus den Bewegungen des Spiels ein und rendert.
blender -b --factory-startup -P akt9_schau.py -- Name [ansicht|posen|nah|spiel|holz] [Einbau]     eine Figur
blender -b --factory-startup -P akt9_schau.py -- Alle reihe [Einbau]                         alle aus der Spielkamera
Waffen sitzen wie in Figurenbau.cs, die Spielkamera steht wie in Spiel.cs (51 Grad, 39 Grad Bildwinkel, 12,8 m, Steam Deck 1280 x 800)."""
import sys, os, bmesh; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ruestung_schau as S; from ruestung_schau import *
A = sys.argv[sys.argv.index('--') + 1:]; ORT9 = S.FIG if 'Einbau' in A else '/tmp/akt9/roh/'; AUS = '/tmp/akt9/bild/'; os.makedirs(AUS, exist_ok=True)
W9 = ('nachtsichel', 'dornbogen', 'spindelstab', 'glefe', 'panzerschild')
FG = dict( # wie die vorgeschlagenen Einträge in Figurenbau.cs
    Nachtelbklinge=dict(g='Female', hand='nachtsichel', haar=(.93, .93, 1.), haut='NachtelbF', auge='NachtelbF'), Nachtelbschuetze=dict(g='Male', links='dornbogen', haar=(.93, .93, 1.), haut='NachtelbM', auge='NachtelbM'),
    Nachtelbweberin=dict(g='Female', hand='spindelstab', stab=True, haar=(.93, .93, 1.), haut='NachtelbF', auge='NachtelbF'), Nachtelbwache=dict(g='Male', hand='glefe', links='panzerschild', stab=True, haar=(.93, .93, 1.), haut='NachtelbM', auge='NachtelbM'),
    Loescherin=dict(g='Female', haar=(.93, .93, 1.), haut='NachtelbF', auge='NachtelbF', gr=1.16), Amme=dict(g='Female', haar=(.93, .93, 1.), haut='NachtelbF', auge='NachtelbF', gr=1.45), Morniel=dict(g='Female', haar=(.93, .93, 1.), haut='NachtelbF', auge='NachtelbF'), Achte=dict(g='Female', haar=(.93, .93, 1.), haut='NachtelbF', auge='NachtelbF', gr=.74),
    Versunkener=dict(g='Male', hand='schwert', haar=(.40, .44, .42), haut='Versunkener', auge='Versunkener'),
    Tuerklopfer=dict(g='Male', haar=(.93, .93, 1.), haut='NachtelbM', auge='NachtelbM'), Weisshaar=dict(g='Male', haar=(.86, .86, .88), haut='Weisshaar', auge='Weisshaar'), Naglerin=dict(g='Female', haar=(.150, .055, .024), haut='Elf_Female', auge='Green', ton=(.94, .82, .74)),
    Dorffrau=dict(g='Female', haar=(.085, .045, .026), haut='Elf_Female', auge='Green', ton=(.86, .72, .62)), Dorfmann=dict(g='Male', haar=(.17, .090, .042), haut='Elf_Male', auge='Green', ton=(.90, .76, .66)))
def aktionen():
    """Clips des Spiels, dazu die Haltungen aus Bewegung3.fbx, so wie sie ausgegeben sind"""
    S.aktionen(); da = set(bpy.data.objects); alt = set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/Fremd/Quaternius/Bewegung3.fbx')); [bpy.data.objects.remove(o) for o in set(bpy.data.objects) - da]
    for a in set(bpy.data.actions) - alt: n = a.name.split('|')[-1]; a.use_fake_user = True; a.name = n
RUHE = {'Morniel': 'Idle_Offen_Loop', 'Achte': 'Idle_Offen_Loop', 'Weisshaar': 'Idle_Muede_Loop'}
def stoff_(n, pr):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); B = Baum(m); aus = B.n.new('ShaderNodeOutputMaterial'); P = B.n.new('ShaderNodeBsdfPrincipled'); B.t.links.new(P.outputs[0], aus.inputs[0]); uv = B.n.new('ShaderNodeUVMap').outputs[0]
    def im(e, srgb): i = bpy.data.images.load(pr + e + '.png'); i.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; i.alpha_mode = 'CHANNEL_PACKED'; return B.tex(i, uv)
    q = im('_maske', 0); t = B.trenn(q.outputs[0]); B.setz(P.inputs[0], im('_farbe', 1).outputs[0]); B.setz(P.inputs['Metallic'], t[0]); B.setz(P.inputs['Roughness'], B.m('SUBTRACT', 1., q.outputs[1])); nn = B.n.new('ShaderNodeNormalMap'); B.setz(nn.inputs['Color'], im('_normal', 0).outputs[0]); B.t.links.new(nn.outputs[0], P.inputs['Normal']); B.setz(P.inputs['Emission Color'], im('_licht', 1).outputs[0]); P.inputs['Emission Strength'].default_value = 2.2; return m
def lade(p): da = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p); return [o for o in bpy.data.objects if o not in da]
def koerper(n, f, nm=None, ton=(1, 1, 1), rau=.58):
    alt, S.FIG = S.FIG, S.FIG if not os.path.exists(ORT9 + f) else ORT9; m = S.koerperstoff.__globals__['koerperstoff'](n, f, None, ton, rau); S.FIG = alt
    if nm and not m.get('nm'): B = m.node_tree; i = bpy.data.images.load(alt + nm, check_existing=True); i.colorspace_settings.name = 'Non-Color'; t = B.nodes.new('ShaderNodeTexImage'); t.image = i; k = B.nodes.new('ShaderNodeNormalMap'); B.links.new(t.outputs[0], k.inputs['Color']); B.links.new(k.outputs[0], next(x for x in B.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Normal']); m['nm'] = 1
    return m
R0 = Matrix(((-1, 0, 0), (0, 0, -1), (0, -1, 0))).to_4x4() # wie „vorn“ in Figurenbau
starr = lambda M: Matrix.LocRotScale(M.translation, M.to_quaternion(), None); upd = lambda: bpy.context.view_layer.update()
class Elb:
    def __init__(s, name):
        s.name = name; s.fg = g = FG[name]; O = lade(ORT9 + 'F_%s.fbx' % name); s.arm = next(o for o in O if o.type == 'ARMATURE'); s.netze = [o for o in O if o.type == 'MESH']; s.arm.animation_data_clear(); s.halt = {}
        for o in s.netze:
            n = o.name.split('.')[0]; o.data.materials.clear(); o.data.materials.append(koerper('H' + g['haut'] + str(g.get('ton', '')), 'T_Haut_%s_farbe.png' % g['haut'], 'T_Haut_Elf_%s_normal.png' % g['g'], g.get('ton', (1, 1, 1))) if n == 'Haut' else koerper('A' + g['auge'], 'T_Auge_%s.png' % g['auge'], rau=.2) if n == 'Augen' else koerper('S' + str(g['haar']), 'T_Haar_farbe.png', None, g['haar'], .5) if n in ('Haar', 'Brauen') else stoff_('K' + name, ORT9 + 'T_' + name))
        print('##', name, {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in s.netze}, len(s.arm.data.bones)); s.null()
        for sd, k in (('r', 'hand'), ('l', 'links')):
            if k not in g: continue
            w = g[k]; p = ORT9 if w in W9 else S.FIG; q = lade(p + 'W_%s.fbx' % w)[0]; q.data.transform(q.matrix_world); q.data.materials.clear(); q.data.materials.append(stoff_('Waffen9' if w in W9 else 'Waffen', p + ('T_Waffen_Akt9' if w in W9 else 'T_Waffen')))
            if w == 'panzerschild': ul, hl = s.W('lowerarm_l').translation, s.W('hand_l').translation; s.halt[sd] = [q, 'lowerarm_l', starr(s.W('lowerarm_l')).inverted() @ Matrix.Translation(ul.lerp(hl, .55) + Vector((0, 0, .06))) @ R0]
            else: h = 'hand_' + sd; s.halt[sd] = [q, h, starr(s.W(h)).inverted() @ Matrix.Translation(s.griff(sd)) @ R0]
        if g.get('stab'):
            h = 'hand_r'; g_ = starr(s.W(h)).inverted() @ s.griff('r'); s.stell('Idle_Loop', 5); q = s.halt['r'][0]; H = starr(s.W(h)); M = Matrix.Translation(H @ g_) @ Vector((0, 0, 1)).rotation_difference(Vector((0, -.06, 1))).to_matrix().to_4x4(); m = min((M @ v.co).z for v in q.data.vertices); s.halt['r'][2] = H.inverted() @ Matrix.Translation((0, 0, -m)) @ M
    def W(s, b): return s.arm.matrix_world @ s.arm.pose.bones[b].matrix
    def griff(s, h): return s.W('hand_' + h).translation.lerp(s.W('middle_01_' + h).translation, .85) + Vector((0, 0, -.035))
    def null(s):
        for b in s.arm.pose.bones: b.rotation_mode = 'QUATERNION'; b.matrix_basis = Matrix()
        upd()
    def stell(s, n, t): s.null(); pose(s.arm, n, t, s.fg.get('stab'), s.fg.get('links') == 'panzerschild'); upd()
    def stand(s, n, anteil, ort=(0, 0), dreh=0., g=None):
        """Haltung einfrieren und als Standbild an einen Ort stellen"""
        r = bpy.data.actions[n].frame_range if n else (0, 0); s.stell(n, r[0] + (r[1] - r[0]) * anteil) if n else s.null(); dg = bpy.context.evaluated_depsgraph_get(); M = Matrix.Translation((*ort, 0)) @ Matrix.Rotation(math.radians(dreh), 4, 'Z') @ Matrix.Scale(g or s.fg.get('gr', 1), 4); aus = []
        for o in s.netze: q = bpy.data.objects.new('St', bpy.data.meshes.new_from_object(o.evaluated_get(dg))); q.matrix_world = M @ o.matrix_world; aus.append(q)
        for w, b, rel in s.halt.values(): q = bpy.data.objects.new('St', w.data); q.matrix_world = M @ starr(s.W(b)) @ rel; aus.append(q)
        for q in aus: bpy.context.scene.collection.objects.link(q)
        return aus
    def weg(s): [o.hide_set(True) or setattr(o, 'hide_render', True) for o in s.netze + [w for w, _, _ in s.halt.values()]]
def buehne(hell=True, boden=(.05, .05, .058)):
    bpy.ops.mesh.primitive_plane_add(size=160); o = bpy.context.object; m = bpy.data.materials.new('Boden'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (*boden, 1); p.inputs['Roughness'].default_value = .8; o.data.materials.append(m)
def leuchten(mitte, breit=1.):
    x, y = mitte; [licht((x + a * breit, y + b, c), (x, y, 1), e * breit, f, 2.2 * breit) for a, b, c, e, f in ((2.6, -3.4, 3.6, 260, (1, .88, .72)), (-3, -2, 2.8, 140, (.62, .76, 1)), (.6, 3.6, 3.4, 320, (.80, .84, 1)), (0, -1, 6, 160, (1, .95, .9)))]
def nacht():
    """Licht wie in Nandemar bei Nacht: blaues Umgebungslicht, Mond, ein Feuer"""
    w = bpy.context.scene.world; w.node_tree.nodes['Background'].inputs[1].default_value = 1.1; l = bpy.data.lights.new('Mond', 'SUN'); l.energy = 3.2; l.color = (.55, .65, 1); o = bpy.data.objects.new('Mond', l); o.rotation_euler = (math.radians(32), 0, math.radians(40)); bpy.context.scene.collection.objects.link(o)
def kamera_spiel(b, h, ziel=(0, 0, .9), weite=12.8, zoom=1.):
    c = szene(b, h); c.data.sensor_fit = 'VERTICAL'; c.data.angle_y = 2 * math.atan(math.tan(math.radians(19.5)) / zoom); r = math.radians(51); blick(c, Vector(ziel) + Vector((0, -math.cos(r), math.sin(r))) * weite, ziel); return c
def foto(n, von, ziel, b, h, brenn): c = szene(b, h, brenn); c.data.sensor_fit = 'AUTO'; blick(c, Vector(ziel) + Vector(von), ziel); male(AUS + n + '.png')
POSEN = (('Walk_Loop', .30), ('Jog_Fwd_Loop', .25), ('Sword_Regular_A', .42), ('Sword_Regular_C', .42), ('Spell_Simple_Shoot', .35), ('Hit_Chest', .4), ('Crouch_Idle_Loop', .3), ('Death01', .95))
if __name__ == '__main__':
    name, was = A[0], A[1] if len(A) > 1 else 'ansicht'; bpy.ops.wm.read_factory_settings(use_empty=True); aktionen(); buehne()
    if name != 'Alle':
        e = Elb(name); g = e.fg.get('gr', 1)
        if was == 'ansicht': [e.stand(RUHE.get(name, 'Idle_Loop'), .1, ((i - 1.5) * 1.55 * max(1, g * .92), 0), d, 1) for i, d in enumerate((0, 90, 180, 215))]; e.weg(); leuchten((0, 0), 1.7); foto(name + '_ansicht', (0, -9, 1.2), (0, 0, .93), 2000, 720, 50 / max(1, g * .92))
        if was == 'posen': # zwei Reihen: von schräg vorn und dieselben von schräg hinten
            for r in (0, 1): [e.stand(n, t, ((i - 3.5) * 1.62, 40 * r), 28 + 180 * r, 1) for i, (n, t) in enumerate(POSEN)]; [leuchten((x, 40 * r), 1.4) for x in (-4.5, 0, 4.5)]
            e.weg()
            for r in (0, 1): foto('%s_%d' % (name, r), (0, -22, 6.5), (0, 40 * r, .80), 2400, 560, 62)
            n = AUS + name; os.system('ffmpeg -y -v error -i %s_0.png -i %s_1.png -filter_complex vstack %s_posen.png; rm %s_?.png' % (n, n, n, n))
        if was == 'nah': e.stand(RUHE.get(name, 'Idle_Loop'), .1, (0, 0), 20, 1); e.stand(RUHE.get(name, 'Idle_Loop'), .1, (.9, .2), 200, 1); e.weg(); leuchten((0, 0)); foto(name + '_nah', (0, -3.2, .5), (.42, 0, 1.38), 1500, 900, 72)
        if was == 'holz': # Holzbund wie in Holzstoss.Aufladen: im Stand angehängt, von spine_03 getragen
            bm = bmesh.new()
            for i in range(5): bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=.055, radius2=.055, depth=.84, matrix=Matrix.Translation((0, (i // 3) * .11, (i % 3) * .11)) @ Matrix.Rotation(math.radians(90 + i * 3), 4, 'Y'))
            me = bpy.data.meshes.new('Holz'); bm.to_mesh(me); m = bpy.data.materials.new('Holz'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.10, .055, .028, 1); me.materials.append(m); q = bpy.data.objects.new('Holz', me); bpy.context.scene.collection.objects.link(q)
            e.stell('Idle_Loop', 5); e.halt['holz'] = [q, 'spine_03', starr(e.W('spine_03')).inverted() @ Matrix.Translation((0, .30, 1.30)) @ Matrix.Rotation(math.radians(8), 4, 'Y')]
            [e.stand(n, t, ((i - 2) * 1.6, 0), d, 1) for i, (n, t, d) in enumerate((('Idle_Loop', .1, 215), ('Walk_Loop', .3, 90), ('Walk_Loop', .8, 215), ('Jog_Fwd_Loop', .25, 180), ('Walk_Loop', .3, 25)))]; e.weg(); leuchten((0, 0), 2); foto(name + '_holz', (0, -10, 3.2), (0, 0, .95), 2000, 620, 50)
        if was == 'spiel': [e.stand(n, t, ((i - 2) * 1.7, 0), 45 * (i - 2) + 20) for i, (n, t) in enumerate(((RUHE.get(name, 'Idle_Loop'), .1), ('Walk_Loop', .3), ('Sword_Regular_A', .4), ('Spell_Simple_Shoot', .35), ('Jog_Fwd_Loop', .25)))]; e.weg(); kamera_spiel(1280, 420, zoom=800 / 420); nacht(); licht((1, -2, 2.5), (0, 0, 1), 60, (1, .6, .3)); male(AUS + name + '_spiel.png')
    else:
        N = [n for n in FG if os.path.exists(ORT9 + 'F_%s.fbx' % n)]
        for i, n in enumerate(N): e = Elb(n); e.stand(RUHE.get(n, 'Idle_Loop'), .1, ((i - (len(N) - 1) / 2) * 1.5, 0), 25); e.stand('Sword_Regular_A' if e.halt else 'Spell_Simple_Shoot', .4, ((i - (len(N) - 1) / 2) * 1.5 + .4, 2.6), 200); e.weg()
        kamera_spiel(1280, 800, (0, 1.2, .5)); nacht(); licht((2, -1, 3), (0, 1, 1), 160, (1, .6, .3), 3); male(AUS + 'Alle_spiel.png')
