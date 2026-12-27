"""Die Figuren und Handgegenstände von Akt VII: ErsterGlutwahrer, Zaehlmeister, Flammentaenzerin, Waffen (glutstab, stempelstab, zaehlbuch).
blender -b --factory-startup -P akt7_figuren_export.py -- Name [Einbau]
Ohne Einbau landet alles in /tmp/akt7figuren/roh/, mit Einbau in Assets/Nachtjahre/Figuren/.
Die Baupläne stehen in figuren.py, hier nur die zusätzlichen Werkstoffe (malen.py kennt sie nicht) und die Ausgabe."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import malen; from malen import *
A = sys.argv[sys.argv.index('--') + 1:]; name = A[0]; ROH = '/tmp/akt7figuren/roh/'; os.makedirs(ROH, exist_ok=True); FIG = malen.ZIEL; ZIEL = FIG if 'Einbau' in A else ROH; malen.ZIEL = ZIEL
HIER = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(HIER, '../../Assets/Nachtjahre/Bausatz/')
alt = malen.werkstoff
def werkstoff(k, pal, ranke, brokat):
    """TUCH, WEISS und SCHWARZ sind glatte Stoffe ohne Goldranke, GLUT leuchtet warm"""
    if k < TUCH: return alt(k, pal, ranke, brokat)
    m = bpy.data.materials.new('W%d' % k); N = Netz(m); M = N.m; at = N.n.new('ShaderNodeAttribute'); at.attribute_name = 'muster'; sp = N.n.new('ShaderNodeSeparateColor'); N.t.links.new(at.outputs[0], sp.inputs[0]); u = M('MULTIPLY', M('SUBTRACT', sp.outputs[0], .5), 10.); v = M('MULTIPLY', M('SUBTRACT', sp.outputs[1], .5), 10.); d = sp.outputs[2]
    pos = N.n.new('ShaderNodeTexCoord').outputs['Object']; ao = N.n.new('ShaderNodeAmbientOcclusion'); ao.samples = 12; ao.inputs['Distance'].default_value = .10; ao = ao.outputs[1]; gross, fein = N.rausch(pos, 7, 4), N.rausch(pos, 160, 2); metall = 0.; ems = (0., 0., 0.); tief = .0010
    if k in (TUCH, WEISS, SCHWARZ):
        c = pal[0] if k == TUCH else pal[1] if k == WEISS else (.020, .020, .023); koeper = M('SINE', M('MULTIPLY', M('ADD', u, v), 1900.)); farbe = N.mix(gross, tuple(x * .84 for x in c), tuple(min(1, x * 1.14) for x in c)); farbe = N.mix(M('MULTIPLY', fein, .35), farbe, tuple(x * .72 for x in c)); rau = .80 if k == TUCH else .74 if k == WEISS else .46; hoehe = M('ADD', M('MULTIPLY', koeper, .16), M('MULTIPLY', gross, .3))
        if k == TUCH: st = M('MULTIPLY', M('GREATER_THAN', d, .0075), M('LESS_THAN', d, .0095)); farbe = N.mix(M('MULTIPLY', st, .6), farbe, tuple(x * .35 for x in c)); farbe = N.mix(M('MULTIPLY', M('GREATER_THAN', M('SINE', M('MULTIPLY', u, 420.)), .93), .22), farbe, tuple(min(1, x * 1.7) for x in c)) # Steppnaht und feiner Nadelstreif
    elif k == GLUT: farbe = N.mix(N.rampe(gross, .35, .65), (.55, .10, .015), (.95, .34, .05)); rau = .35; hoehe = gross; ems = N.mix(N.rampe(gross, .38, .66), (.42, .05, .004), (1., .36, .05))
    elif k == PAPIER: bl = M('SINE', M('MULTIPLY', v, 2600.)); farbe = N.mix(gross, (.46, .38, .25), (.72, .64, .47)); farbe = N.mix(M('MULTIPLY', M('GREATER_THAN', bl, .2), .4), farbe, (.24, .18, .11)); rau = .88; hoehe = M('MULTIPLY', bl, .7)
    else: ma = N.rausch(N.vec(M('MULTIPLY', u, 5.), M('MULTIPLY', v, 60.)), 6, 4); farbe = N.mix(ma, (.030, .016, .009), (.125, .066, .032)); rau = .46; hoehe = M('MULTIPLY', ma, .5)
    farbe = N.mix(1., farbe, N.mix(N.rampe(ao, .1, .95), (.38, .36, .42), (1., 1., 1.)), 'MULTIPLY') if k != GLUT else farbe
    b = N.n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .8; b.inputs['Distance'].default_value = tief; N.setz(b.inputs['Height'], hoehe); p = N.n.new('ShaderNodeBsdfDiffuse'); N.t.links.new(b.outputs[0], p.inputs['Normal']); paesse = dict(farbe=farbe, maske=N.vec(metall, ao, M('SUBTRACT', 1., rau)), licht=ems); ziel = N.n.new('ShaderNodeTexImage'); N.n.active = ziel; ziel.select = True
    def stelle(pass_, im):
        ziel.image = im
        if pass_ == 'normal': N.t.links.new(p.outputs[0], N.aus.inputs[0]); return
        for l in list(N.em.inputs[0].links): N.t.links.remove(l)
        N.setz(N.em.inputs[0], paesse[pass_]); N.t.links.new(N.em.outputs[0], N.aus.inputs[0])
    return m, stelle
malen.werkstoff = werkstoff

# ---------- Handgegenstände aus dem Bausatz: Griff im Ursprung, Schaft entlang z, Schauseite -y ----------
WERK = {'Eiche': EICHE, 'Tempelgold': GOLD, 'Bronze': GOLD, 'Leder': LEDER, 'Kohle': DUNKEL, 'Glut': GLUT, 'Eisen': EISEN, 'Asche': PAPIER, 'Banner': STOFF}
DINGE = {'glutstab': ('G_Glutstab', Matrix.Rotation(math.radians(-38), 4, 'Z')), 'stempelstab': ('D_Stempelstab', Matrix.Rotation(math.radians(20), 4, 'X') @ Matrix.Scale(.90, 4) @ Matrix.Translation((0, 0, -.40))), # weiter vorn gefasst und leicht nach außen geneigt, sonst schleift der Kopf am Boden oder stößt ans Buch
         'zaehlbuch': ('D_BuchZu', Matrix.Scale(.68, 4) @ Matrix.Translation((0, 0, -.072)))}
def ding(n):
    kit, lage = DINGE[n]; da = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=KIT + kit + '.fbx'); q = next(o for o in bpy.data.objects if o not in da); s = Waffe(); M = lage @ q.matrix_world; me = q.data; R = M.to_3x3(); mats = [WERK[m.name.split('.')[0]] for m in me.materials]; V = [M @ v.co for v in me.vertices]
    for f in me.polygons:
        P = [V[i] for i in f.vertices]; no = (R @ f.normal).normalized(); a = (P[1] - P[0]).normalized(); b = no.cross(a); ac = max(range(3), key=lambda i: abs(no[i])); mat = mats[f.material_index]; t = s.teil; k = len(t.v); t.v += P; t.w += [{'w': 1}] * len(P); t.f.append(list(range(k, k + len(P)))); t.m.append(mat); t.smooth.append(f.use_smooth); t.haut.append(True); t.innen.append(False)
        t.uv.append([({0: p.y, 1: p.x, 2: p.x}[ac], p.y if ac == 2 else p.z, .1) for p in P])
    [bpy.data.objects.remove(o) for o in set(bpy.data.objects) - da]; o = s.mesh(n); return o, s.teil
def dreiecke(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)

if __name__ == '__main__':
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True)
    if name == 'Waffen':
        O = [ding(n) for n in DINGE]
        for i, (o, _) in enumerate(O): o.location.x = i * 1.5
        bpy.context.view_layer.update(); abwickeln(O); backen('Waffen_Akt7', O, ((.20, .014, .012), (.1, .1, .1), (.050, .026, .015), (.8, .8, .8), STAHL, (.74, .47, .17)), 1024)
        for o, _ in O: o.location.x = 0; einfach(o, 'Waffen'); fbx(ZIEL + 'W_%s.fbx' % o.name, [o]); print('##', o.name, dreiecke(o))
    else:
        s, o = baue(name); s.arm.name = 'Elb'; teile = dict(Haut=s.body, Augen=s.eyes, Haar=s.hair, Brauen=s.brauen)
        for n, x in teile.items():
            if x: x.name = n
        abwickeln([(o, s.teil)]); [setattr(x, 'hide_render', True) for x in (s.eyes, s.hair, s.brauen) if x]; backen(name, [(o, s.teil)], farben(name), 2048 if name != 'Flammentaenzerin' else 1024)
        einfach(o, 'Kleidung'); [einfach(x, n) for n, x in teile.items() if x]; print('##', name, {n: dreiecke(x) for n, x in dict(teile, Kleidung=o).items() if x}, 'ungewichtet', sum(not v.groups for v in o.data.vertices)); fbx(ZIEL + 'F_%s.fbx' % name, [x for x in (s.arm, s.body, s.eyes, s.hair, s.brauen, o) if x])
    print('FERTIG', name, '%.1f s' % (time.time() - t0))
