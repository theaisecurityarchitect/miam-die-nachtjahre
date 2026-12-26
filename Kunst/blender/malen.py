"""Texturen backen und Modelle ausgeben.
blender -b --factory-startup -P malen.py -- Klasse|Waffen [Auflösung]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figuren import *
ZIEL = os.path.expanduser('~/Projekte/Miam-Nachtjahre/Assets/Nachtjahre/Figuren/'); os.makedirs(ZIEL, exist_ok=True)

# ---------- Ornamente ----------
def bild(name, A):
    h, w = A.shape; im = bpy.data.images.new(name, w, h, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
    px = np.ones((h, w, 4), np.float32); px[..., :3] = A[..., None]; im.pixels.foreach_set(px.ravel()); im.pack(); return im
def linie(D, X, Y, P, r):
    """Abstand zu einem Linienzug, Dicke r(t)"""
    n = len(P)
    for i in range(n - 1):
        a, b = np.array(P[i]), np.array(P[i + 1]); d = b - a; q = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / (d @ d + 1e-12), 0, 1); np.minimum(D, np.hypot(X - a[0] - q * d[0], Y - a[1] - q * d[1]) - r(i / n), out=D)
def blattform(D, X, Y, p, w, L, b):
    c, s_ = cos(w), sin(w); x = (X - p[0]) * c + (Y - p[1]) * s_; y = -(X - p[0]) * s_ + (Y - p[1]) * c; t = np.clip(x / L, 0, 1); k = b * np.sin(np.pi * t ** .8) * (1 - .3 * t)
    d = np.maximum(np.abs(y) - k, np.maximum(-x, x - L)); d = np.where(np.abs(y) < b * .10, np.maximum(d, b * .10 - np.abs(y)), d); np.minimum(D, d, out=D)
def maske(D, weich): return np.clip(.5 - D / weich, 0, 1)
def ranke_bild():
    W, H = 1024, 256; X, Y = np.meshgrid((np.arange(W) + .5) / W * 4, (np.arange(H) + .5) / H); D = np.full(X.shape, 9.)
    for o in (-4, 0, 4): # Periode 4, Wellenranke mit Blättern und Spiralen, eingefasst von zwei Borten
        linie(D, X, Y, [(o + t / 24, .5 + .17 * sin(t / 24 * pi)) for t in range(97)], lambda t: .030)
        for k in range(4):
            sg = 1 if k % 2 == 0 else -1; x = o + k + .5
            linie(D, X, Y, [(x - .30 + .34 * q - .16 * sin(q * 5) * q, .5 + sg * (.13 - .30 * q + .10 * q * q * 1.6)) for q in [i / 14 for i in range(15)]], lambda t: .024 * (1.1 - .6 * t))
            blattform(D, X, Y, (x - .02, .5 + sg * .19), -sg * .9, .40, .085); blattform(D, X, Y, (x + .06, .5 + sg * .17), -sg * .1, .30, .06); blattform(D, X, Y, (x - .12, .5 + sg * .18), pi + sg * .75, .26, .055)
    for y in (.045, .955): np.minimum(D, np.abs(Y - y) - .026, out=D)
    return maske(D, .02)
def brokat_bild():
    N = 512; X, Y = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N); D = np.full(X.shape, 9.)
    for cx, cy, g in ((.5, .5, 1), (0, 0, .62), (1, 0, .62), (0, 1, .62), (1, 1, .62)):
        for k in range(8): blattform(D, X, Y, (cx + cos(k * pi / 4) * .02, cy + sin(k * pi / 4) * .02), k * pi / 4, (.17 if k % 2 == 0 else .10) * g, .022 * g)
        np.minimum(D, np.abs(np.hypot(X - cx, Y - cy) - .205 * g) - .005, out=D)
    for a, b in (((.5, .5), (0, 0)), ((.5, .5), (1, 0)), ((.5, .5), (0, 1)), ((.5, .5), (1, 1))):
        a, b = np.array(a), np.array(b); d = b - a; w = math.atan2(d[1], d[0]); m = a + d * .52; 
        for sg in (1, -1): blattform(D, X, Y, m, w + sg * .8, .10, .020); blattform(D, X, Y, m, w + pi + sg * .8, .10, .020)
    return maske(D, .010)

# ---------- Werkstoffe ----------
class Netz:
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.t.nodes.clear(); s.n = s.t.nodes; s.aus = s.n.new('ShaderNodeOutputMaterial'); s.em = s.n.new('ShaderNodeEmission')
    def setz(s, soc, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, soc)
        elif isinstance(v, tuple) and len(v) == 3 and soc.type == 'RGBA': soc.default_value = (*v, 1)
        else: soc.default_value = v
    def m(s, op, *a):
        n = s.n.new('ShaderNodeMath'); n.operation = op; [s.setz(n.inputs[i], x) for i, x in enumerate(a)]; return n.outputs[0]
    def mix(s, f, a, b, art='MIX'):
        n = s.n.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = art; s.setz(n.inputs[0], f); s.setz(n.inputs[6], a); s.setz(n.inputs[7], b); return n.outputs[2]
    def rampe(s, x, a, b, c=0., d=1.):
        n = s.n.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; [s.setz(n.inputs[i], v) for i, v in enumerate((x, a, b, c, d))]; return n.outputs[0]
    def vec(s, x, y, z=0.): n = s.n.new('ShaderNodeCombineXYZ'); [s.setz(n.inputs[i], v) for i, v in enumerate((x, y, z))]; return n.outputs[0]
    def rausch(s, vek, scale, detail=3): n = s.n.new('ShaderNodeTexNoise'); s.setz(n.inputs['Vector'], vek); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; return n.outputs[0]
    def tex(s, im, vek): n = s.n.new('ShaderNodeTexImage'); n.image = im; s.setz(n.inputs[0], vek); return n.outputs[0]

def werkstoff(k, pal, ranke, brokat):
    zier = pal[5]
    m = bpy.data.materials.new('W%d' % k); N = Netz(m); M = N.m
    at = N.n.new('ShaderNodeAttribute'); at.attribute_name = 'muster'; sp = N.n.new('ShaderNodeSeparateColor'); N.t.links.new(at.outputs[0], sp.inputs[0])
    u = M('MULTIPLY', M('SUBTRACT', sp.outputs[0], .5), 10.); v = M('MULTIPLY', M('SUBTRACT', sp.outputs[1], .5), 10.); d = sp.outputs[2]
    pos = N.n.new('ShaderNodeTexCoord').outputs['Object']; ao = N.n.new('ShaderNodeAmbientOcclusion'); ao.samples = 12; ao.inputs['Distance'].default_value = .10; ao = ao.outputs[1]
    gross = N.rausch(pos, 7, 4); fein = N.rausch(pos, 160, 2); metall = 0.; rau = .7; hoehe = 0.; tief = .0012; ems = (0., 0., 0.); GOLDTON = pal[5]
    kante = N.rampe(d, .0, .005, 1., 0.)
    if k in (STOFF, STOFF2, FEDER):
        c = pal[{STOFF: 0, STOFF2: 1, FEDER: 3}[k]]; faden = M('MULTIPLY', M('SINE', M('MULTIPLY', u, 2600.)), M('SINE', M('MULTIPLY', v, 2600.)))
        farbe = N.mix(gross, tuple(x * .78 for x in c), tuple(min(1, x * 1.22) for x in c)); hoehe = M('MULTIPLY', faden, .10); rau = .82
        if k == FEDER: rau = .55; hoehe = M('MULTIPLY', M('SINE', M('MULTIPLY', M('ADD', u, v), 1500.)), .5)
        else:
            b = N.tex(brokat, N.vec(M('MULTIPLY', u, 7.), M('MULTIPLY', v, 7.))); hell = tuple(min(1, x * 1.55 + .02) for x in c) if sum(c) < 1.2 else tuple(x * .80 for x in c)
            farbe = N.mix(M('MULTIPLY', b, .75), farbe, hell); rau = M('SUBTRACT', rau, M('MULTIPLY', b, .28)); hoehe = M('ADD', hoehe, M('MULTIPLY', b, .35))
            B = .046 if k == STOFF else .034; lage = M('DIVIDE', M('SUBTRACT', d, .006), B); drin = M('MULTIPLY', M('GREATER_THAN', lage, 0.), M('LESS_THAN', lage, 1.))
            r = M('MULTIPLY', N.tex(ranke, N.vec(M('DIVIDE', M('ADD', u, v), B * 4), lage)), drin); farbe = N.mix(M('MULTIPLY', drin, .45), farbe, tuple(x * .45 for x in c) if sum(c) < 1.2 else tuple(x * y for x, y in zip(c, (.45, .55, .75))))
            farbe = N.mix(r, farbe, zier); metall = M('MULTIPLY', r, .85); rau = M('SUBTRACT', rau, M('MULTIPLY', r, .42)); hoehe = M('ADD', hoehe, r)
    elif k in (SILBER, GOLD):
        c = pal[4] if k == SILBER else GOLDTON; metall = 1.; fleck = N.rampe(gross, .35, .7)
        farbe = N.mix(fleck, tuple(x * .86 for x in c), c); farbe = N.mix(N.rampe(ao, .25, .85, .85, 0.), farbe, (.10, .10, .13) if k == SILBER else (.16, .075, .025)); rau = M('ADD', .20, M('MULTIPLY', fleck, .13)); rau = M('ADD', rau, N.rampe(ao, .3, .8, .25, 0.))
        kratz = N.rausch(N.vec(M('MULTIPLY', u, 40.), M('MULTIPLY', v, 900.)), 1, 2); hoehe = M('ADD', M('MULTIPLY', fein, .12), M('MULTIPLY', kratz, .08)); farbe = N.mix(M('MULTIPLY', kante, .5), farbe, tuple(min(1, x * 1.15) for x in c))
        if k == SILBER: # Ätzung: feine Blattranken auf den Platten
            r = N.tex(ranke, N.vec(M('MULTIPLY', v, 9.), M('MULTIPLY', u, 16.))); g = M('MULTIPLY', r, N.rampe(d, .010, .016)); farbe = N.mix(M('MULTIPLY', g, .30), farbe, (.38, .42, .52)); rau = M('ADD', rau, M('MULTIPLY', g, .10)); hoehe = M('SUBTRACT', hoehe, M('MULTIPLY', g, .22))
    elif k == LEDER:
        c = pal[2]; farbe = N.mix(gross, tuple(x * .6 for x in c), tuple(x * 1.5 for x in c)); farbe = N.mix(M('MULTIPLY', kante, .6), farbe, tuple(min(1, x * 2.4) for x in c)); rau = M('ADD', .42, M('MULTIPLY', gross, .3)); hoehe = M('MULTIPLY', N.rausch(pos, 260, 3), .7)
        r = N.tex(ranke, N.vec(M('MULTIPLY', v, 9.), M('MULTIPLY', u, 16.))); hoehe = M('SUBTRACT', hoehe, M('MULTIPLY', r, .55)); farbe = N.mix(M('MULTIPLY', r, .45), farbe, tuple(x * .4 for x in c))
    elif k == HOLZ:
        ma = N.rausch(N.vec(M('MULTIPLY', u, 5.), M('MULTIPLY', v, 60.)), 6, 4); farbe = N.mix(ma, (.34, .25, .16), (.66, .56, .42)); rau = .48; hoehe = M('MULTIPLY', ma, .5)
    elif k == KETTE:
        a, b = M('MULTIPLY', u, 700.), M('MULTIPLY', v, 700.); r = M('MULTIPLY', M('ADD', M('SINE', a), 1.), M('ADD', M('SINE', M('ADD', b, M('MULTIPLY', M('SIGN', M('SINE', M('MULTIPLY', a, .5))), 1.57))), 1.)); metall = 1.; rau = .38; hoehe = r; tief = .002; farbe = N.mix(M('MULTIPLY', r, .4), (.07, .08, .10), (.55, .58, .64))
    elif k == SACK:
        c = pal[0]; faden = M('MULTIPLY', M('SINE', M('MULTIPLY', u, 1400.)), M('SINE', M('MULTIPLY', v, 1400.))); farbe = N.mix(gross, tuple(x * .55 for x in c), tuple(min(1, x * 1.15) for x in c)); farbe = N.mix(N.rampe(N.rausch(pos, 3.2, 5), .52, .70, 0., .6), farbe, tuple(x * y for x, y in zip(c, (.42, .34, .26)))); farbe = N.mix(N.rampe(d, 0., .05, .65, 0.), farbe, tuple(x * y for x, y in zip(c, (.38, .32, .26)))); rau = .92; hoehe = M('ADD', M('MULTIPLY', faden, .35), M('MULTIPLY', gross, .4))
    elif k == SEIL: farbe = N.mix(fein, (.14, .090, .045), (.42, .31, .17)); rau = .9; hoehe = M('SINE', M('ADD', M('MULTIPLY', u, 1100.), M('MULTIPLY', v, 300.)))
    elif k == FELL: st_ = N.rausch(N.vec(M('MULTIPLY', u, 220.), M('MULTIPLY', v, 22.)), 1, 3); c = pal[3]; farbe = N.mix(st_, tuple(x * .25 for x in c), tuple(x * .85 for x in c)); farbe = N.mix(gross, farbe, tuple(x * .5 for x in c)); rau = .85; hoehe = st_; tief = .003
    elif k == EISEN: ro = N.rampe(N.rausch(pos, 14, 6), .48, .66); farbe = N.mix(ro, (.30, .29, .29), (.16, .065, .028)); metall = M('SUBTRACT', .95, M('MULTIPLY', ro, .8)); rau = M('ADD', .42, M('MULTIPLY', ro, .4)); hoehe = N.rausch(pos, 45, 3); tief = .004
    elif k == KNOCHEN: farbe = N.mix(gross, (.42, .33, .20), (.78, .70, .54)); rau = .5; hoehe = M('MULTIPLY', fein, .3)
    elif k == KRISTALL: farbe = (.20, .45, .85); rau = .06; ems = (.25, .60, 1.); 
    else: farbe = N.mix(gross, (.018, .019, .024), (.038, .038, .046)); rau = .72; hoehe = M('MULTIPLY', fein, .4)
    farbe = N.mix(1., farbe, N.mix(N.rampe(ao, .1, .95), (.38, .36, .42), (1., 1., 1.)), 'MULTIPLY')
    b = N.n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .8; b.inputs['Distance'].default_value = tief; N.setz(b.inputs['Height'], hoehe); p = N.n.new('ShaderNodeBsdfDiffuse'); N.t.links.new(b.outputs[0], p.inputs['Normal'])
    glatt = M('SUBTRACT', 1., rau); 
    paesse = dict(farbe=farbe, maske=N.vec(metall, ao, glatt), licht=ems)
    ziel = N.n.new('ShaderNodeTexImage'); N.n.active = ziel; ziel.select = True
    def stelle(pass_, im):
        ziel.image = im
        if pass_ == 'normal': N.t.links.new(p.outputs[0], N.aus.inputs[0])
        else:
            for l in list(N.em.inputs[0].links): N.t.links.remove(l)
            N.setz(N.em.inputs[0], paesse[pass_])
            N.t.links.new(N.em.outputs[0], N.aus.inputs[0])
    return m, stelle

# ---------- Abwicklung ----------
def abwickeln(objekte):
    """Jeder Baustein bringt seine Abwicklung in Metern mit; nur Hautlagen werden aufgetrennt."""
    ts = bpy.context.tool_settings
    for o, t in objekte:
        me = o.data; uv = me.uv_layers[0]; L = np.zeros(len(me.loops) * 2, np.float32); i = 0
        for f, q, inn in zip(t.f, t.uv, t.innen):
            g = .3 if inn else 1
            for (a, b, _) in q: L[i] = a * g; L[i + 1] = b * g; i += 2
        uv.data.foreach_set('uv', L)
        if any(t.haut):
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; ts.mesh_select_mode = (False, False, True)
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('select', t.haut); bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.uv.smart_project(angle_limit=math.radians(80), island_margin=0, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
            uv = me.uv_layers[0]; uv.data.foreach_get('uv', L); A = A3 = 0; idx = []
            for p, h in zip(me.polygons, t.haut):
                if not h: continue
                ls = list(p.loop_indices); idx += ls; A3 += p.area; q = [(L[2 * k], L[2 * k + 1]) for k in ls]; A += abs(sum(q[k - 1][0] * q[k][1] - q[k][0] * q[k - 1][1] for k in range(len(q)))) / 2
            g = math.sqrt(A3 / max(A, 1e-9))
            for k in idx: L[2 * k] *= g; L[2 * k + 1] *= g
            uv.data.foreach_set('uv', L)
    bpy.ops.object.select_all(action='DESELECT')
    for o, _ in objekte: o.select_set(True)
    bpy.context.view_layer.objects.active = objekte[0][0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', margin_method='FRACTION', margin=.0012, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')

def backen(name, objekte, pal, gr):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 6; sc.cycles.use_denoising = False
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in pr.devices]; sc.cycles.device = 'GPU'
    R, B = bild('ranke', ranke_bild()), bild('brokat', brokat_bild()); st = []; used = sorted({m for _, t in objekte for m in t.m})
    for k in used:
        m, f = werkstoff(k, pal, R, B); st.append(f); [o.data.materials.append(m) for o, _ in objekte]
    for o, t in objekte: o.data.polygons.foreach_set('material_index', [used.index(m) for m in t.m]); o.data.update()
    for pass_, g in (('farbe', gr), ('maske', gr), ('normal', gr), ('licht', gr // 2)):
        im = bpy.data.images.new(name + '_' + pass_, g, g, alpha=pass_ == 'maske', float_buffer=False); im.alpha_mode = 'CHANNEL_PACKED' if pass_ == 'maske' else 'NONE'; im.colorspace_settings.name = 'sRGB' if pass_ in ('farbe', 'licht') else 'Non-Color'
        for f in st: f(pass_, im)
        for i, (o, _) in enumerate(objekte):
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
            if pass_ == 'normal': bpy.ops.object.bake(type='NORMAL', margin=6, use_clear=i == 0)
            else: bpy.ops.object.bake(type='EMIT', margin=1 if pass_ == 'licht' else 6, use_clear=i == 0)
        if pass_ == 'maske': # Unity liest Metall aus R, Verdeckung aus G, Glätte aus A
            px = np.empty(g * g * 4, np.float32); im.pixels.foreach_get(px); px[3::4] = px[2::4]; im.pixels.foreach_set(px)
        im.filepath_raw = ZIEL + 'T_%s_%s.png' % (name, pass_); im.file_format = 'PNG'; im.save()

def einfach(o, name): o.data.materials.clear(); m = bpy.data.materials.new(name); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); [o.data.color_attributes.remove(a) for a in list(o.data.color_attributes)]
def fbx(pfad, obs):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]
    bpy.ops.export_scene.fbx(filepath=pfad, use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', use_tspace=False, mesh_smooth_type='OFF', use_mesh_modifiers=False)

if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; name = A[0]; gr = int(A[1]) if len(A) > 1 else 2048; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True)
    if name == 'Basis': # Körpertexturen übernehmen, Haar neutral machen, damit jede Haarfarbe rein wirkt
        import shutil
        for v in ('Elf', 'Orc'):
            for g in ('Male', 'Female'):
                for a, b in (('BaseColor_1', 'farbe'), ('Normal', 'normal')): shutil.copy(src('races/*/Textures/T_%s_%s_%s.png' % (v, g, a)), ZIEL + 'T_Haut_%s_%s_%s.png' % (v, g, b))
        for g in ('Male', 'Female'):
            f = lambda *w: next(x for x in glob.glob(Q + 'base/**/T_Superhero_%s_*.png' % g, recursive=True) if any(k in os.path.basename(x) for k in w))
            shutil.copy(f('Ligh'), ZIEL + 'T_Haut_Mensch_%s_farbe.png' % g); shutil.copy(f('Normal'), ZIEL + 'T_Haut_Mensch_%s_normal.png' % g)
        for a in ('Green', 'Brown', 'Orc'): shutil.copy(src('races/*/Textures/T_Eye_%s.png' % a), ZIEL + 'T_Auge_%s.png' % a)
        shutil.copy(src('races/*/Textures/T_FantasyHair_Normal.png'), ZIEL + 'T_Haar_normal.png')
        im = bpy.data.images.load(src('races/*/Textures/T_FantasyHair_BaseColor_1.png')); n = len(im.pixels); A = np.empty(n, np.float32); im.pixels.foreach_get(A); A = A.reshape(-1, 4); h = A[:, :3] @ np.array([.4, .45, .15], np.float32); m = np.median(h[h > .05]); A[:, :3] = np.clip(.72 * (h / m) ** 1.25, 0, 1)[:, None]
        im.pixels.foreach_set(A.ravel()); im.filepath_raw = ZIEL + 'T_Haar_farbe.png'; im.file_format = 'PNG'; im.save(); print('FERTIG Basis'); sys.exit()
    if name == 'Waffen':
        O = []
        for i, (n, f) in enumerate(WAFFEN.items()): s = Waffe(); f(s); o = s.mesh(n); o.location.x = i * 1.5; O.append((o, s.teil))
        bpy.context.view_layer.update(); abwickeln(O); t1 = time.time(); backen('Waffen', O, farben('Krieger'), gr)
        for o, _ in O: o.location.x = 0; einfach(o, 'Waffen'); fbx(ZIEL + 'W_%s.fbx' % o.name, [o])
    else:
        s, o = baue(name); w = 'Elbin' if s.weib else 'Elb'; s.arm.name = 'Elb'; teile = dict(Haut=s.body, Augen=s.eyes, Haar=s.hair, Brauen=s.brauen)
        for n, x in teile.items():
            if x: x.name = n
        abwickeln([(o, s.teil)]); t1 = time.time(); [setattr(x, 'hide_render', True) for x in (s.eyes, s.hair, s.brauen) if x]; backen(name, [(o, s.teil)], farben(name), gr)
        einfach(o, 'Kleidung'); [einfach(x, n) for n, x in teile.items() if x]; fbx(ZIEL + 'F_%s.fbx' % name, [x for x in (s.arm, s.body, s.eyes, s.hair, s.brauen, o) if x])
    print('FERTIG', name, 'Aufbau %.1f s, gesamt %.1f s' % (t1 - t0, time.time() - t0))
