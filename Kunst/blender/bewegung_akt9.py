"""Drei Haltungen für Akt IX, abgeleitet aus Clips der Universal Animation Library. bewegung.py ruft neue_clips() für Bewegung3.fbx auf.
Reiten_Loop       aus Sitting_Idle_Loop: Kniesitz auf der Reitspinne, Schenkel nach vorn außen, Unterschenkel waagrecht nach hinten, Füße über den Hüftgelenken
Idle_Offen_Loop   aus dem aufgerichteten Idle_Loop: Unterarme vorgestreckt, Handflächen nach oben, Finger offen
Idle_Muede_Loop   aus demselben Idle_Loop: runder Rücken, vorgeschobener Kopf, die Arme hängen lose, Finger halb offen"""
import bpy, math
from mathutils import Vector, Matrix
AUS = {'Reiten_Loop': 'Sitting_Idle_Loop', 'Idle_Offen_Loop': 'Idle_Loop', 'Idle_Muede_Loop': 'Idle_Loop'}; FINGER = ('index', 'middle', 'ring', 'pinky')
def rahmen(d, h): d = Vector(d).normalized(); h = Vector(h); h = (h - d * h.dot(d)).normalized(); return Matrix((d, h, d.cross(h))).transposed()
def neue_clips(arm):
    B = arm.pose.bones; upd = bpy.context.view_layer.update; W = arm.matrix_world.to_3x3().normalized()
    if not arm.animation_data: arm.animation_data_create()
    ort = lambda n: arm.matrix_world @ B[n].bone.head_local
    def lies(n): return W @ B[n].matrix.to_3x3().normalized()
    def setze(n, R): M = (W.inverted() @ R).to_4x4(); M.translation = B[n].matrix.translation; B[n].matrix = M; upd()
    ruhe = {b.name: W @ b.bone.matrix_local.to_3x3().normalized() for b in B}
    def dreh(n, von, nach): setze(n, nach @ von.inverted() @ ruhe[n]) # Rahmen der Ruhepose auf den gewünschten legen
    def reiten():
        vor = Matrix.Rotation(math.radians(9), 3, 'X') # aus der Hüfte leicht über den Hals gebeugt, der Kopf bleibt oben
        k = lies('Head'); setze('spine_01', vor @ lies('spine_01')); setze('Head', k)
        for sd, e in ((1, '_l'), (-1, '_r')):
            t, c = Vector((sd * .235, -.30, -.15)).normalized(), Vector((sd * .03, .38, -.02)).normalized(); h = t.cross(c); r = {n: (ort(b + e) - ort(a + e)) for n, a, b in (('thigh', 'thigh', 'calf'), ('calf', 'calf', 'foot'), ('foot', 'foot', 'ball'))}
            for n, z in (('thigh', t), ('calf', c), ('foot', Vector((sd * .10, .86, -.40)))): dreh(n + e, rahmen(r[n], (1, 0, 0)), rahmen(z, h))
    def muede():
        arme = {n + e: lies(n + e) for e in ('_l', '_r') for n in ('upperarm', 'lowerarm', 'hand')}; kopf = lies('Head'); X = lambda g: Matrix.Rotation(math.radians(g), 3, 'X')
        for n, g in (('spine_01', 7), ('spine_02', 14), ('spine_03', 22), ('neck_01', 30)): roh = lies(n); setze(n, X(g - {'spine_01': 0, 'spine_02': 7, 'spine_03': 14, 'neck_01': 22}[n]) @ roh)
        setze('Head', X(13) @ kopf)
        for sd, e in ((1, '_l'), (-1, '_r')):
            for n, g in (('upperarm', 1), ('lowerarm', -5), ('hand', 3)): setze(n + e, X(g) @ Matrix.Rotation(math.radians(sd * 3), 3, 'Y') @ arme[n + e])
            H = lies('hand' + e) @ ruhe['hand' + e].inverted()
            for i, f in enumerate(FINGER):
                g = 0
                for j in (1, 2, 3): g += (16, 24, 16)[j - 1] + i * 2; n = '%s_%02d%s' % (f, j, e); setze(n, H @ Matrix.Rotation(math.radians(sd * g), 3, 'Y') @ ruhe[n])
    fest = {}
    def offen():
        for sd, e in ((1, '_l'), (-1, '_r')):
            o, u = Vector((sd * .26, .02, -1)), Vector((sd * .32, -.82, -.52)); hd = Vector((sd * .28, -.92, -.26)); auf = Vector((-sd * .22, -.10, 1))
            # (Verlauf in Ruhe, Handfläche in Ruhe) -> Ziel. In der T-Haltung zeigt die Handfläche nach unten
            for n, z, p in (('upperarm', o, Vector((-sd * .3, -1, .2))), ('lowerarm', u, Vector((-sd * .75, 0, .8))), ('hand', hd, auf)):
                if n + e not in fest: w = {'upperarm': 'lowerarm', 'lowerarm': 'hand', 'hand': 'middle_01'}[n]; fest[n + e] = rahmen(z, p) @ rahmen(ort(w + e) - ort(n + e), (0, 0, -1)).inverted() @ ruhe[n + e] @ lies(n + e).inverted()
                setze(n + e, fest[n + e] @ lies(n + e)) # fester Versatz: das Atmen des Ausgangsclips bleibt
            H = lies('hand' + e) @ ruhe['hand' + e].inverted()
            for i, f in enumerate(FINGER):
                g = 0
                for j in (1, 2, 3): g += (7, 11, 8)[j - 1] + i * 1.5; n = '%s_%02d%s' % (f, j, e); setze(n, H @ Matrix.Rotation(math.radians(sd * g), 3, 'Y') @ Matrix.Rotation(math.radians(sd * (i - 1.2) * -4), 3, 'Z') @ ruhe[n])
            for j in (1, 2, 3): n = 'thumb_%02d%s' % (j, e); setze(n, H @ ruhe[n])
    neu = []
    for name, quelle in AUS.items():
        q = bpy.data.actions[quelle]; arm.animation_data.action = q; a, z = (round(x) for x in q.frame_range); lagen = []
        for f in range(a, z + 1): bpy.context.scene.frame_set(f); lagen.append({b.name: b.matrix_basis.copy() for b in B})
        n = bpy.data.actions.new(name); n.use_fake_user = True; arm.animation_data.action = n; fest.clear(); alt = {}
        for f, L in enumerate(lagen):
            for b in B: b.rotation_mode = 'QUATERNION'; b.matrix_basis = L[b.name]
            upd(); {'Reiten_Loop': reiten, 'Idle_Offen_Loop': offen, 'Idle_Muede_Loop': muede}[name]()
            for b in B:
                w = b.rotation_quaternion.copy()
                if b.name in alt and w.dot(alt[b.name]) < 0: b.rotation_quaternion = -w
                alt[b.name] = b.rotation_quaternion.copy(); [b.keyframe_insert(k, frame=f) for k in ('location', 'rotation_quaternion', 'scale')]
        neu.append(n)
    arm.animation_data.action = None; return neu
