"""Die Figuren und Waffen von Akt IX ausgeben.
blender -b --factory-startup -P akt9_figuren_export.py -- Name|Waffen|Haut [Einbau]
Namen: Nachtelbklinge Nachtelbschuetze Nachtelbweberin Nachtelbwache Loescherin Amme Morniel Achte Versunkener Tuerklopfer Weisshaar Naglerin Dorffrau Dorfmann
Ohne Einbau landet alles in /tmp/akt9/roh/, mit Einbau in Assets/Nachtjahre/Figuren/ dieser Arbeitskopie.
Baupläne in akt9_figuren.py, hier die zusätzlichen Werkstoffe und die Ausgabe."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import malen; from malen import *; import akt9_figuren as N9; from akt9_figuren import *
A = sys.argv[sys.argv.index('--') + 1:]; name = A[0]; HIER = os.path.dirname(os.path.abspath(__file__)); FIG = os.path.normpath(os.path.join(HIER, '../../Assets/Nachtjahre/Figuren')) + '/'; ROH = '/tmp/akt9/roh/'; os.makedirs(ROH, exist_ok=True); ZIEL = malen.ZIEL = FIG if 'Einbau' in A else ROH
alt = malen.werkstoff; SCHEIN = SCHEIN9.get(name, (.62, .20, 1.)); NASS = name == 'Versunkener'
DORF = name in ('Tuerklopfer', 'Weisshaar', 'Naglerin', 'Dorffrau', 'Dorfmann')
def werkstoff(k, pal, ranke, brokat):
    if DORF: ranke = bpy.data.images.get('leer') or bpy.data.images.new('leer', 8, 8) # einfache Leute tragen kein geprägtes Leder
    if k < SEIDE and not (NASS and k in (STOFF, SILBER)): return alt(k, pal, ranke, brokat)
    if k < SEIDE: return nass(k, *alt(k, pal, ranke, brokat))
    m = bpy.data.materials.new('W%d' % k); N = Netz(m); M = N.m; at = N.n.new('ShaderNodeAttribute'); at.attribute_name = 'muster'; sp = N.n.new('ShaderNodeSeparateColor'); N.t.links.new(at.outputs[0], sp.inputs[0]); u = M('MULTIPLY', M('SUBTRACT', sp.outputs[0], .5), 10.); v = M('MULTIPLY', M('SUBTRACT', sp.outputs[1], .5), 10.); d = sp.outputs[2]
    pos = N.n.new('ShaderNodeTexCoord').outputs['Object']; ao = N.n.new('ShaderNodeAmbientOcclusion'); ao.samples = 12; ao.inputs['Distance'].default_value = .10; ao = ao.outputs[1]; gross, fein = N.rausch(pos, 7, 4), N.rausch(pos, 160, 2); metall = 0.; ems = (0., 0., 0.); tief = .0010; mal = lambda c, f: tuple(min(1, x * f) for x in c)
    if k in (SEIDE, SEIDE2): # weicher Glanz in Längsbahnen, am Saum eine Netzborte: Speichen und durchhängende Bögen
        c = pal[0 if k == SEIDE else 1]; bahn_ = N.rausch(N.vec(M('MULTIPLY', u, 26.), M('MULTIPLY', v, 2.2)), 1, 3); farbe = N.mix(N.rampe(bahn_, .32, .70), mal(c, .66), mal(c, 1.36)); rau = M('SUBTRACT', .50, M('MULTIPLY', bahn_, .20)); hoehe = M('MULTIPLY', bahn_, .5)
        B = .052 if k == SEIDE else .040; lage = M('DIVIDE', M('SUBTRACT', d, .007), B); drin = M('MULTIPLY', M('GREATER_THAN', lage, 0.), M('LESS_THAN', lage, 1.)); q = M('FRACT', M('DIVIDE', M('ADD', u, v), B * 1.15)); hang = M('MULTIPLY', M('MULTIPLY', q, M('SUBTRACT', 1., q)), .9)
        sp1 = M('LESS_THAN', M('MINIMUM', q, M('SUBTRACT', 1., q)), .035); bogen_ = M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', M('FRACT', M('MULTIPLY', M('ADD', lage, hang), 3.2)), .5)), .085); r = M('MULTIPLY', M('MAXIMUM', sp1, bogen_), drin)
        farbe = N.mix(M('MULTIPLY', drin, .40), farbe, mal(c, .42)); farbe = N.mix(r, farbe, pal[5]); rau = M('SUBTRACT', rau, M('MULTIPLY', r, .12)); hoehe = M('ADD', hoehe, r); metall = M('MULTIPLY', r, .35)
    elif k == CHITIN: # dunkler Panzer mit Wuchsringen, Farbe kippt fleckig nach Violett und Blaugrün, Kanten blank
        c = pal[4] if name != 'Waffen' else (.060, .056, .088); kipp = N.rampe(N.rausch(pos, 5.5, 3), .36, .66); farbe = N.mix(kipp, tuple(x * y for x, y in zip(c, (1.25, .70, 1.50))), tuple(x * y for x, y in zip(c, (.62, 1.15, 1.30)))); wuchs = M('SINE', M('MULTIPLY', M('ADD', v, M('MULTIPLY', gross, .035)), 260.)); wuchs = M('MULTIPLY', wuchs, N.rampe(N.rausch(pos, 12, 2), .38, .62)); farbe = N.mix(M('MULTIPLY', N.rampe(wuchs, .2, 1.), .22), farbe, mal(c, 1.8)); farbe = N.mix(N.rampe(d, 0., .010, .85, 0.), farbe, (.34, .31, .44)); poren = N.rampe(N.rausch(pos, 90, 2), .62, .72); farbe = N.mix(M('MULTIPLY', poren, .5), farbe, mal(c, .4))
        rau = M('ADD', .17, M('MULTIPLY', gross, .16)); metall = .30; hoehe = M('SUBTRACT', M('MULTIPLY', wuchs, .12), M('MULTIPLY', poren, .30)); tief = .0016
    elif k == FADEN: farbe = N.mix(fein, (.55, .53, .62), (.88, .87, .94)); rau = .42; hoehe = M('SINE', M('ADD', M('MULTIPLY', u, 1500.), M('MULTIPLY', v, 500.))); ems = (.050, .046, .066)
    elif k == SCHALE: ru = N.rampe(N.rausch(pos, 26, 5), .40, .62); farbe = N.mix(ru, (.30, .22, .15), (.040, .036, .036)); metall = M('SUBTRACT', .75, M('MULTIPLY', ru, .65)); rau = M('ADD', .42, M('MULTIPLY', ru, .40)); hoehe = N.rausch(pos, 60, 3); tief = .002
    elif k == GAZE: # dünner grauer Schleier: Längsfäden, Aschestaub zum Saum hin
        c = (.150, .153, .170); laengs = N.rausch(N.vec(M('MULTIPLY', u, 90.), M('MULTIPLY', v, 3.)), 1, 4); farbe = N.mix(N.rampe(laengs, .30, .72), mal(c, .58), mal(c, 1.30)); z = N.n.new('ShaderNodeSeparateXYZ'); N.t.links.new(pos, z.inputs[0]); asche = M('MULTIPLY', N.rampe(z.outputs[2], .55, .0), N.rampe(N.rausch(pos, 9, 5), .30, .62)); farbe = N.mix(M('MULTIPLY', asche, .75), farbe, (.070, .068, .072)); weben = M('MULTIPLY', M('SINE', M('MULTIPLY', u, 2300.)), M('SINE', M('MULTIPLY', v, 2300.))); rau = .72; hoehe = M('ADD', M('MULTIPLY', laengs, .8), M('MULTIPLY', weben, .15)); farbe = N.mix(N.rampe(d, 0., .012, .5, 0.), farbe, mal(c, 1.5))
    elif k in (WOLLE, LEINEN):
        c = pal[0 if k == WOLLE else 1]; g = 1100. if k == WOLLE else 2100.; weben = M('MULTIPLY', M('SINE', M('MULTIPLY', M('ADD', u, v) if k == WOLLE else u, g)), M('SINE', M('MULTIPLY', v, g))); farbe = N.mix(gross, mal(c, .74), mal(c, 1.24)); farbe = N.mix(M('MULTIPLY', fein, .35), farbe, mal(c, .62)); rau = .88 if k == WOLLE else .80; hoehe = M('ADD', M('MULTIPLY', weben, .22), M('MULTIPLY', fein, .5 if k == WOLLE else .15)); farbe = N.mix(N.rampe(d, 0., .010, .30, 0.), farbe, mal(c, .5)); tief = .0016 if k == WOLLE else .0009
    else: farbe = mal(SCHEIN, .5); rau = .08; hoehe = 0.; ems = SCHEIN
    if k != JUWEL: farbe = N.mix(1., farbe, N.mix(N.rampe(ao, .1, .95), (.38, .36, .44), (1., 1., 1.)), 'MULTIPLY')
    return fertig9(N, m, farbe, metall, ao, rau, ems, hoehe, tief)
def fertig9(N, m, farbe, metall, ao, rau, ems, hoehe, tief):
    b = N.n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .8; b.inputs['Distance'].default_value = tief; N.setz(b.inputs['Height'], hoehe); p = N.n.new('ShaderNodeBsdfDiffuse'); N.t.links.new(b.outputs[0], p.inputs['Normal']); paesse = dict(farbe=farbe, maske=N.vec(metall, ao, N.m('SUBTRACT', 1., rau)), licht=ems); ziel = N.n.new('ShaderNodeTexImage'); N.n.active = ziel; ziel.select = True
    def stelle(pass_, im):
        ziel.image = im
        if pass_ == 'normal': N.t.links.new(p.outputs[0], N.aus.inputs[0]); return
        for l in list(N.em.inputs[0].links): N.t.links.remove(l)
        N.setz(N.em.inputs[0], paesse[pass_]); N.t.links.new(N.em.outputs[0], N.aus.inputs[0])
    return m, stelle
def nass(k, m, stelle):
    """Stahl und Tuch der Versunkenen: Kalkränder und Algen, zum Boden hin dichter. Hängt sich zwischen Farbe und Ausgabe"""
    t = m.node_tree; pos = t.nodes.new('ShaderNodeTexCoord').outputs['Object']; tn = t.nodes.new('ShaderNodeTexNoise'); t.links.new(pos, tn.inputs['Vector']); tn.inputs['Scale'].default_value = 9 if k == SILBER else 5; tn.inputs['Detail'].default_value = 6; mr = t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; t.links.new(tn.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = .46; mr.inputs[2].default_value = .66; mr.inputs[4].default_value = .80 if k == SILBER else .60
    mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; t.links.new(mr.outputs[0], mx.inputs[0]); mx.inputs[7].default_value = (.060, .085, .078, 1) if k == SILBER else (.045, .040, .042, 1); em = next(n for n in t.nodes if n.type == 'EMISSION'); aus = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL')
    def neu(pass_, im):
        stelle(pass_, im)
        if pass_ == 'farbe': q = em.inputs[0].links[0].from_socket; t.links.new(q, mx.inputs[6]); t.links.new(mx.outputs[2], em.inputs[0])
    return m, neu
malen.werkstoff = werkstoff
def vier(o):
    """Unity rechnet mit höchstens vier Knochen je Punkt"""
    for v in o.data.vertices:
        G = sorted(((g.weight, g.group) for g in v.groups), reverse=True); t = sum(w for w, _ in G[:4]) or 1
        if len(G) > 4: [o.vertex_groups[g].remove([v.index]) for _, g in G[4:]]; [o.vertex_groups[g].add([v.index], w / t, 'REPLACE') for w, g in G[:4]]
HOECHSTENS = dict(Versunkener=41800)
def ausduennen(o, ziel):
    """Nach dem Backen: flache Stellen zusammenfassen. Fäden und Augengespinst bleiben, Abwicklung und Gewichte werden mitgeführt"""
    me = o.data; fein = {v for p in me.polygons if o.data.materials[p.material_index].name.startswith('W%d' % FADEN) for v in p.vertices}; g = o.vertex_groups.new(name='halt'); [g.add([v.index], .15 if v.index in fein else 1., 'REPLACE') for v in me.vertices]
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ziel / dreiecke(o); d.vertex_group = 'halt'; d.vertex_group_factor = 1.; d.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_move_to_index(modifier='d', index=0); bpy.ops.object.modifier_apply(modifier='d'); o.vertex_groups.remove(o.vertex_groups['halt']); vier(o); o.data.validate()
def dreiecke(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)

# ---------- Haut und Augen ----------
def bild_lesen(n): im = bpy.data.images.load(FIG + n); im.colorspace_settings.name = 'Non-Color'; w = im.size[0]; a = np.empty(w * w * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(w, w, 4)
def bild_sichern(a, n): w = a.shape[0]; im = bpy.data.images.new('aus', w, w); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.clip(a, 0, 1).astype(np.float32).ravel()); im.filepath_raw = ZIEL + n; im.file_format = 'PNG'; im.save(); print('BILD', ZIEL + n)
def haut():
    """Obsidian: die gelieferte Haut nach ihrer Helligkeit umgefärbt. Schatten fast schwarz, Lichter kühl violett, damit Gesicht und Hände in der Nacht lesbar bleiben"""
    kurve = lambda l, T: np.stack([np.interp(l, [t for t, _ in T], [c[i] for _, c in T]) for i in range(3)], -1)
    for g, k in (('Female', 'F'), ('Male', 'M')):
        a = bild_lesen('T_Haut_Elf_%s_farbe.png' % g).reshape(1024, 2, 1024, 2, 4).mean((1, 3)); l = a[..., :3] @ np.array([.35, .45, .20], np.float32); l = l / np.median(l); rot = np.clip((a[..., 0] - a[..., 1]) / np.maximum(a[..., 0], .05) - .25, 0, .4)[..., None] * 1.0; b = a.copy()
        b[..., :3] = kurve(l, [(.25, (.055, .045, .075)), (.70, (.140, .125, .185)), (1., (.225, .205, .290)), (1.25, (.360, .335, .440)), (1.6, (.52, .49, .60))]) * (1 - rot * .5) + rot * np.array((.10, .015, .07)); bild_sichern(b, 'T_Haut_Nachtelb%s_farbe.png' % k)
        if k == 'M': # ertrunken: ausgebleicht, bläulich, Schatten grün
            b[..., :3] = kurve(l, [(.25, (.13, .16, .17)), (.70, (.34, .40, .41)), (1., (.52, .58, .58)), (1.3, (.68, .73, .72)), (1.7, (.80, .84, .82))]) - rot * np.array((.10, .04, .0)); bild_sichern(b, 'T_Haut_Versunkener_farbe.png')
            b[..., :3] = kurve(l, [(.25, (.085, .078, .100)), (.70, (.205, .190, .225)), (1., (.330, .312, .355)), (1.25, (.47, .45, .49)), (1.6, (.62, .60, .63))]) * (1 - rot * .4) + rot * np.array((.09, .03, .06)); bild_sichern(b, 'T_Haut_Weisshaar_farbe.png') # alt: aschig, matter
    e = bild_lesen('T_Auge_Green.png'); m = e.shape[0]; Y, X = np.mgrid[0:m, 0:m]; r = np.hypot(X - m * .4985, Y - m * .5005) / m
    for n, iris, weiss in (('NachtelbF', (.80, .36, 1.), (.62, .54, .70)), ('NachtelbM', (1., .10, .10), (.66, .50, .54)), ('Versunkener', (.72, .80, .78), (.70, .76, .74)), ('Weisshaar', (.52, .46, .66), (.62, .58, .62))):
        q = np.array(iris) * (.62 + .38 * np.clip((.100 - r) / .05, 0, 1))[..., None]; q = np.where((r < (.026 if n != 'Versunkener' else 0))[..., None], .04, q); rand = np.clip((r - .098) * 90, 0, 1)[..., None]; q = q * (1 - .55 * np.clip((r - .080) * 60, 0, 1)[..., None]); b = e.copy(); b[..., :3] = q * (1 - rand) + np.array(weiss) * (.80 + .20 * e[..., :3].mean(-1, keepdims=True)) * rand; bild_sichern(b, 'T_Auge_%s.png' % n)

if __name__ == '__main__':
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True)
    if name == 'Haut': haut()
    elif name == 'Waffen':
        O = []
        for i, (n, f) in enumerate(WAFFEN9.items()): s = Waffe(); s.spinne = True; f(s); juwel(s); o = s.mesh(n); o.location.x = i * 1.5; O.append((o, s.teil))
        bpy.context.view_layer.update(); abwickeln(O); backen('Waffen_Akt9', O, ((.05, .02, .055), (.40, .38, .46), (.045, .034, .044), (.8, .8, .8), (.50, .48, .60), (.52, .44, .62)), 2048)
        for o, _ in O: o.location.x = 0; einfach(o, 'Waffen'); fbx(ZIEL + 'W_%s.fbx' % o.name, [o]); print('##', o.name, dreiecke(o))
    else:
        s, o = baue(name); s.arm.name = 'Elb'; teile = dict(Haut=s.body, Augen=s.eyes, Haar=s.hair, Brauen=s.brauen); dazu = getattr(s, 'dazu', [])
        for n, x in teile.items():
            if x: x.name = n
        alle = [(o, s.teil)] + dazu; [vier(q) for q, _ in alle]; abwickeln(alle); [setattr(x, 'hide_render', True) for x in (s.eyes, s.hair, s.brauen) if x]
        backen(name, alle, farben(name), 2048); name in HOECHSTENS and ausduennen(o, HOECHSTENS[name]); [einfach(q, 'Kleidung') for q, _ in alle]; [einfach(x, n) for n, x in teile.items() if x]
        print('##', name, {q.name: dreiecke(q) for q in [x for x in teile.values() if x] + [q for q, _ in alle]}, 'ungewichtet', sum(not v.groups for q, _ in alle for v in q.data.vertices), 'zu viele Knochen', sum(len(v.groups) > 4 for q, _ in alle for v in q.data.vertices)); fbx(ZIEL + 'F_%s.fbx' % name, [x for x in (s.arm, s.body, s.eyes, s.hair, s.brauen) if x] + [q for q, _ in alle])
    print('FERTIG', name, '%.1f s' % (time.time() - t0))
