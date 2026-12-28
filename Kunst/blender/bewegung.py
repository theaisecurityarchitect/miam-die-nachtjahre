"""Benötigte Clips der Universal Animation Library (Quaternius, CC0) im Achsensystem der Figuren ausgeben.
blender -b --factory-startup -P bewegung.py [-- 3]     ohne Zahl alle Dateien, mit Zahl nur diese; ausgegeben wird in die Arbeitskopie, in der dieses Skript liegt"""
import bpy, os, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); ZIEL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/Fremd/Quaternius')); NUR = {int(x) for x in sys.argv[sys.argv.index('--') + 1:]} if '--' in sys.argv else set()
CLIPS = {1: 'Idle_Loop Idle_Torch_Loop Walk_Loop Jog_Fwd_Loop Sprint_Loop Roll Sword_Idle Sword_Attack Hit_Chest Hit_Head Death01 Spell_Simple_Enter Spell_Simple_Shoot Spell_Simple_Idle_Loop Spell_Simple_Exit Punch_Cross Interact Crouch_Idle_Loop Crouch_Fwd_Loop',
         2: 'Sword_Regular_A Sword_Regular_B Sword_Regular_C Sword_Regular_Combo Sword_Dash Sword_Heavy_Combo Shield_Dash Shield_OneShot Idle_Shield_Loop Hit_Knockback OverhandThrow Sword_Block Zombie_Walk_Fwd_Loop Zombie_Scratch Zombie_Idle_Loop LayToIdle Yes Idle_Lantern_Loop',
         3: 'Reiten_Loop Idle_Offen_Loop Idle_Muede_Loop'} # 3: eigene Haltungen aus Clips von 1, siehe bewegung_akt9.py
QUELLE = {3: 1}
# Die gelieferten Standbilder sind breitbeinig und geduckt; Elben stehen aufrecht und schmal. Anteil der Beine / des Rückens, der bleibt:
AUFRECHT = {'Idle_Loop': (.28, .4), 'Idle_Talking_Loop': (.28, .5), 'Idle_FoldArms_Loop': (.28, .45), 'Yes': (.28, .8), 'Idle_Torch_Loop': (.28, .4), 'Idle_Shield_Loop': (.28, .4), 'Idle_Lantern_Loop': (.28, .4), 'Spell_Simple_Idle_Loop': (.45, .6)}

def aufrichten(act, beine, ruecken):
    for bag in [b for l in act.layers for s in l.strips for b in s.channelbags]:
        bones = {}
        for fc in bag.fcurves:
            if fc.data_path.startswith('pose.bones["'):
                name, prop = fc.data_path[12:].split('"].'); bones.setdefault((name, prop), {})[fc.array_index] = fc
        for (name, prop), fcs in bones.items():
            k = beine if name.startswith(('pelvis', 'thigh', 'calf', 'foot', 'ball')) else ruecken if name.startswith(('spine', 'neck', 'Head')) else None
            if k is None or prop not in ('location', 'rotation_quaternion'): continue
            pts = [[kp.co[1] for kp in fcs[i].keyframe_points] for i in sorted(fcs)]
            assert len({len(p) for p in pts}) == 1, (act.name, name, prop)
            for j in range(len(pts[0])):
                v = [p[j] for p in pts]
                if prop == 'location': v = [x * k for x in v]
                else:
                    if v[0] < 0: v = [-x for x in v]
                    v = [1 - k + v[0] * k] + [x * k for x in v[1:]]; L = sum(x * x for x in v) ** .5; v = [x / L for x in v]
                for i, x in zip(sorted(fcs), v): fcs[i].keyframe_points[j].co[1] = x
        for fc in bag.fcurves: fc.update()

os.makedirs(ZIEL, exist_ok=True)
for n, names in CLIPS.items():
    if NUR and n not in NUR: continue
    q = QUELLE.get(n, n)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glob.glob(os.path.expanduser('~/Projekte/Miam/_downloads/quaternius/anim%d/**/UAL%d_Standard.glb' % (q, q)), recursive=True)[0])
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); want = names.split()
    for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
    if n == 3:
        from bewegung_akt9 import neue_clips
        aufrichten(bpy.data.actions['Idle_Loop'], *AUFRECHT['Idle_Loop']); neue_clips(arm)
    for a in list(bpy.data.actions):
        if a.name not in want: bpy.data.actions.remove(a)
    for a in bpy.data.actions:
        if a.name in AUFRECHT: aufrichten(a, *AUFRECHT[a.name])
    print('##', n, 'fehlt:', set(want) - {a.name for a in bpy.data.actions}, 'fps', bpy.context.scene.render.fps)
    arm.animation_data.action = None
    # Ein Körper muss mit hinein: nur über seine Bindepose kennt Unity die echte Ruhehaltung
    koerper = max((o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature() is arm), key=lambda o: len(o.data.vertices))
    for o in list(bpy.data.objects):
        if o not in (arm, koerper): bpy.data.objects.remove(o)
    bpy.context.scene.frame_set(0)
    for p in arm.pose.bones: p.rotation_mode = 'QUATERNION'; p.location = (0, 0, 0); p.rotation_quaternion = (1, 0, 0, 0); p.scale = (1, 1, 1)
    # Der Exporter lässt sonst die zuletzt gebackene Haltung als Ruhepose stehen
    ruhe = bpy.data.actions.new('Ruhe'); arm.animation_data.action = ruhe
    for p in arm.pose.bones:
        for k in ('location', 'rotation_quaternion', 'scale'): p.keyframe_insert(k, frame=0); p.keyframe_insert(k, frame=2)
    bpy.context.view_layer.update()
    print('## Ruhe', max((p.matrix.translation - p.bone.matrix_local.translation).length for p in arm.pose.bones))
    arm.name = 'Elb'; arm.select_set(True); koerper.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=os.path.join(ZIEL, 'Bewegung%d.fbx' % n), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=.5, apply_scale_options='FBX_SCALE_ALL')
