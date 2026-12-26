"""Aufrechte Haltung für die Vorschau, gleich wie in bewegung.py."""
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
