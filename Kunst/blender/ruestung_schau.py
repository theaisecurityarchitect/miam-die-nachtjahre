"""Vorschau der Ausrüstung in Blender: dieselben Werkstoffe wie im Spiel (Shader/Pracht.shader), Licht, Posen, Bögen."""
import sys, time, os, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ruestung import *; from ruestung_kopf import eigen
ORT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ruestung/')
FIG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'Assets/Nachtjahre/Figuren/')
# Metall, Zier und Glanz je Pracht, wie in Skripte/Kleider.cs
METALL = ((.34, .35, .38), (.62, .66, .72), (.80, .84, .90), (.46, .52, .66)); ZIER = ((.30, .24, .18), (.62, .47, .27), (1., .70, .28), (1., .78, .38)); FEDERN = ((.30, .25, .20), (.55, .51, .46), (.76, .76, .74), (.72, .78, .92)); GLANZ = (.72, .92, 1., 1.)
def bild(n, srgb, k=None):
    """Ein Feld des Bogens als eigenes, kachelndes Bild"""
    name = n + ('' if k is None else str(k)); im = bpy.data.images.get(name)
    if im: return im
    q = bpy.data.images.get(n + '.png') or bpy.data.images.load(ORT + n + '.png'); q.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; q.alpha_mode = 'CHANNEL_PACKED'
    if k is None: q.name = name; return q
    w = q.size[0]
    if n not in ROH: A = np.empty(w * w * 4, np.float32); q.pixels.foreach_get(A); ROH[n] = A.reshape(w, w, 4)
    g = w // 4; im = bpy.data.images.new(name, g, g, alpha=True); im.colorspace_settings.name = q.colorspace_settings.name; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(ROH[n][k // 4 * g:(k // 4 + 1) * g, k % 4 * g:(k % 4 + 1) * g].ravel()); im.pack(); return im
ROH = {}
class Baum:
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.n = s.t.nodes; s.t.nodes.clear()
    def setz(s, soc, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, soc)
        elif isinstance(v, tuple) and soc.type == 'RGBA': soc.default_value = (*v[:3], 1)
        else: soc.default_value = v
    def m(s, op, *a): n = s.n.new('ShaderNodeMath'); n.operation = op; [s.setz(n.inputs[i], x) for i, x in enumerate(a)]; return n.outputs[0]
    def mix(s, f, a, b, art='MIX'): n = s.n.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = art; s.setz(n.inputs[0], f); s.setz(n.inputs[6], a); s.setz(n.inputs[7], b); return n.outputs[2]
    def rampe(s, x, a, b, c=0., d=1.): n = s.n.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; [s.setz(n.inputs[i], v) for i, v in enumerate((x, a, b, c, d))]; return n.outputs[0]
    def trenn(s, x): n = s.n.new('ShaderNodeSeparateColor'); s.setz(n.inputs[0], x); return n.outputs
    def vek(s, x, y, z=0.): n = s.n.new('ShaderNodeCombineXYZ'); [s.setz(n.inputs[i], v) for i, v in enumerate((x, y, z))]; return n.outputs[0]
    def tex(s, im, v): n = s.n.new('ShaderNodeTexImage'); n.image = im; s.setz(n.inputs[0], v); return n
def stoff(k, p, haus, zweit, leder, schein, kraft=1.):
    name = 'P%d_%d_%s' % (k, p, hash((haus, zweit, leder, schein, kraft))); m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); B = Baum(m); M = B.m; aus = B.n.new('ShaderNodeOutputMaterial'); P = B.n.new('ShaderNodeBsdfPrincipled'); B.t.links.new(P.outputs[0], aus.inputs[0])
    uv = B.n.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; sp = B.n.new('ShaderNodeSeparateXYZ'); B.t.links.new(uv.outputs[0], sp.inputs[0]); r = B.n.new('ShaderNodeUVMap'); r.uv_map = 'Rand'; rs = B.n.new('ShaderNodeSeparateXYZ'); B.t.links.new(r.outputs[0], rs.inputs[0]); d = M('MULTIPLY', rs.outputs[0], .1)
    at = B.n.new('ShaderNodeAttribute'); at.attribute_name = 'Farbe'; c = B.trenn(at.outputs[0]); ao, gl, ad = c[0], c[1], c[2]
    v = uv.outputs[0]
    f = B.tex(bild('farbe', True, k), v).outputs[0]; n = B.tex(bild('normal', False, k), v).outputs[0]; q = B.tex(bild('maske', False, k), v); ma = B.trenn(q.outputs[0]); metall, tief, ader, glatt = ma[0], ma[1], ma[2], q.outputs[1]
    ton = {1: haus, 14: haus, 2: zweit, 13: zweit, 5: leder, 12: leder, 3: METALL[p - 1], 11: METALL[p - 1], 4: ZIER[p - 1], 0: (.045, .045, .055), 10: (.42, .36, .30), 9: FEDERN[p - 1], 8: tuple(.10 + .90 * x for x in schein), 15: schein}.get(k, (1., 1., 1.)); farbe = B.mix(1., f, ton, 'MULTIPLY'); emi = M('MULTIPLY', ader, ad)
    if k in (11, 12, 13): deck = M('MINIMUM', M('DIVIDE', ader, .15), 1.); farbe = B.mix(deck, farbe, ZIER[p - 1]); metall = M('MAXIMUM', metall, M('MULTIPLY', deck, .9)); glatt = M('ADD', M('MULTIPLY', glatt, M('SUBTRACT', 1., deck)), M('MULTIPLY', deck, .66)) # eingelegtes Gold
    band = lambda a, b, w=.001: M('MULTIPLY', B.rampe(d, a - w, a), B.rampe(d, b, b + w, 1., 0.))
    if k in (3, 11): # Zierrille und blank geriebene Kante
        ri = M('MULTIPLY', band(.0115, .0130), 1. if p > 1 else 0.); farbe = B.mix(1., farbe, B.mix(ri, (1., 1., 1.), (.30, .28, .30)), 'MULTIPLY'); glatt = M('SUBTRACT', glatt, M('MULTIPLY', ri, .3)); farbe = B.mix(B.rampe(d, 0., .005, .22, 0.), farbe, (1., 1., 1.))
    if k in (5, 12): # Naht
        g = 12.5 if k == 5 else 22.; na = band(.0078, .0098, .0006); st = M('MULTIPLY', na, M('GREATER_THAN', M('FRACT', M('MULTIPLY', M('ADD', sp.outputs[0], sp.outputs[1]), g)), .36)); farbe = B.mix(M('MULTIPLY', band(.0065, .0110), .5), farbe, (.02, .014, .01)); farbe = B.mix(st, farbe, (.42, .31, .19))
    if k in (1, 2, 14):
        lage = M('DIVIDE', M('SUBTRACT', d, .006), .040); drin = M('MULTIPLY', M('GREATER_THAN', lage, 0.), M('LESS_THAN', lage, 1.)); rk = B.trenn(B.tex(bild('ranke', False), B.vek(M('DIVIDE', M('ADD', M('DIVIDE', sp.outputs[0], KACHEL[k]), M('DIVIDE', sp.outputs[1], KACHEL[k])), .16), lage)).outputs[0])[0]; rk = M('MULTIPLY', M('MULTIPLY', rk, drin), 0. if p == 1 else 1.)
        farbe = B.mix(M('MULTIPLY', drin, .45 if p > 1 else 0.), farbe, B.mix(1., farbe, (.42, .42, .48), 'MULTIPLY')); farbe = B.mix(rk, farbe, ZIER[p - 1]); metall = M('MAXIMUM', metall, M('MULTIPLY', rk, .85)); glatt = M('ADD', glatt, M('MULTIPLY', rk, .4)); emi = M('ADD', emi, M('MULTIPLY', M('MULTIPLY', M('POWER', rk, 2.), .6), ad))
    if k in (3, 11, 12, 13): emi = M('ADD', emi, M('MULTIPLY', M('MULTIPLY', B.rampe(d, .0, .007, 1., 0.), ad), .45))
    emi = M('ADD', emi, gl)
    if k == 8: lw = B.n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; emi = M('MULTIPLY', emi, M('ADD', .22, M('MULTIPLY', M('POWER', M('SUBTRACT', 1., lw.outputs[1]), 2.), .78)))
    farbe = B.mix(1., farbe, B.mix(M('MULTIPLY', M('POWER', ao, 1.4), tief), (.22, .20, .24), (1., 1., 1.)), 'MULTIPLY')
    B.setz(P.inputs['Base Color'], farbe); B.setz(P.inputs['Metallic'], metall); B.setz(P.inputs['Roughness'], M('SUBTRACT', 1., M('MULTIPLY', glatt, GLANZ[p - 1]))); nn = B.n.new('ShaderNodeNormalMap'); nn.uv_map = 'UVMap'; B.setz(nn.inputs['Color'], n); B.t.links.new(nn.outputs[0], P.inputs['Normal'])
    B.setz(P.inputs['Emission Color'], schein); B.setz(P.inputs['Emission Strength'], M('MULTIPLY', emi, (0, .5, .8, 1.25)[p - 1] * kraft)); return m
def faerbe(o, p, haus, zweit, leder, schein, kraft=1.):
    me = o.data; F = np.empty(len(me.polygons), np.int32); me.attributes['feld'].data.foreach_get('value', F); nutz = sorted(set(F.tolist())); me.materials.clear(); [me.materials.append(stoff(k, p, haus, zweit, leder, schein, kraft)) for k in nutz]; me.polygons.foreach_set('material_index', np.searchsorted(nutz, F).astype(np.int32)); me.update()
def koerperstoff(name, f, nm=None, ton=(1, 1, 1), rau=.55):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); B = Baum(m); aus = B.n.new('ShaderNodeOutputMaterial'); P = B.n.new('ShaderNodeBsdfPrincipled'); B.t.links.new(P.outputs[0], aus.inputs[0]); uv = B.n.new('ShaderNodeUVMap').outputs[0]; im = bpy.data.images.load(FIG + f, check_existing=True); B.setz(P.inputs[0], B.mix(1., B.tex(im, uv).outputs[0], ton, 'MULTIPLY')); P.inputs['Roughness'].default_value = rau
    if nm: i = bpy.data.images.load(FIG + nm, check_existing=True); i.colorspace_settings.name = 'Non-Color'; n = B.n.new('ShaderNodeNormalMap'); B.setz(n.inputs['Color'], B.tex(i, uv).outputs[0]); B.t.links.new(n.outputs[0], P.inputs['Normal'])
    return m
HAUS = dict(Krieger=(.03, .085, .30), Klinge=(.24, .022, .045), Bogenschuetze=(.06, .15, .07), Magier=(.045, .05, .20), Priesterin=(.36, .30, .19), Heilerin=(.09, .26, .20), Nachtelbpriesterin=(.07, .03, .12), Nachtschuldner=(.075, .045, .16), Waldrufer=(.13, .20, .12), Nebelrufer=(.05, .13, .17), Schwurhueter=(.16, .18, .22), Tuerschatten=(.040, .052, .075), Winteraxt=(.070, .125, .18), Liedtraeger=(.30, .070, .055), Breschenschmied=(.27, .125, .045), Drachenwacht=(.115, .040, .042), Segelhand=(.050, .20, .33), Grundhorcher=(.150, .105, .062))
SCHEIN = dict(blau=(.08, .38, 1.), glut=(1., .36, .08), gruen=(.25, 1., .45), violett=(.62, .25, 1.), gold=(1., .66, .22), weiss=(.7, .85, 1.))
def aktionen():
    for n in (1, 2):
        b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=glob.glob(Q + 'anim%d/**/UAL%d_Standard.glb' % (n, n), recursive=True)[0]); [bpy.data.objects.remove(o) for o in set(bpy.data.objects) - b]
    from bewegung_aufrecht import aufrichten, AUFRECHT
    for a in bpy.data.actions:
        if a.name in AUFRECHT: aufrichten(a, *AUFRECHT[a.name])
def pose(arm, name, bild_, stab=False, beuge=False, faust=False):
    """Bewegung bei Bild; stab legt wie im Spiel den Fackelarm rechts darüber, beuge den Schildarm links, faust nur dessen geschlossene Finger"""
    if name is None: return
    for b in arm.pose.bones: b.matrix_basis = Matrix()
    def nimm(n, t):
        a = bpy.data.actions[n]; arm.animation_data_create(); arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]; bpy.context.scene.frame_set(int(t)); r = {b.name: b.matrix_basis.copy() for b in arm.pose.bones}; arm.animation_data.action = None; return r
    A = nimm(name, bild_)
    if stab: T = nimm('Idle_Torch_Loop', 5); A.update({k: v for k, v in T.items() if k.endswith('_r') and k.startswith(('clavicle', 'upperarm', 'lowerarm', 'hand') + Schneider.FINGER)})
    if beuge: T = nimm('Idle_Shield_Loop', 5); A.update({k: A[k].lerp(v, .85) for k, v in T.items() if k.endswith('_l') and k.startswith(('clavicle', 'upperarm', 'lowerarm', 'hand') + Schneider.FINGER)})
    if faust: T = nimm('Idle_Shield_Loop', 5); A.update({k: v for k, v in T.items() if k.endswith('_l') and k.startswith(Schneider.FINGER)})
    for k, v in A.items(): arm.pose.bones[k].matrix_basis = v
def szene(b, h, brenn=70, transp=False):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = b, h; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.eevee.taa_render_samples = 24; sc.render.film_transparent = transp
    w = sc.world or bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; t = w.node_tree
    if 'Himmel' not in t.nodes: # weicher Verlauf, damit Metall etwas zu spiegeln hat
        bg = t.nodes['Background']; g = t.nodes.new('ShaderNodeValToRGB'); g.name = 'Himmel'; tc = t.nodes.new('ShaderNodeTexCoord'); se = t.nodes.new('ShaderNodeSeparateXYZ'); ad = t.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .5; ad.inputs[2].default_value = .5; t.links.new(tc.outputs['Generated'], se.inputs[0]); t.links.new(se.outputs[2], ad.inputs[0]); t.links.new(ad.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], bg.inputs[0]); e = g.color_ramp.elements; e[0].color = (.012, .010, .012, 1); e[1].color = (.30, .40, .62, 1); e.new(.48).color = (.035, .035, .045, 1); e.new(.56).color = (.20, .17, .15, 1); bg.inputs[1].default_value = .8
    c = bpy.data.objects.get('Kamera')
    if not c: c = bpy.data.objects.new('Kamera', bpy.data.cameras.new('Kamera')); sc.collection.objects.link(c)
    c.data.lens = brenn; sc.camera = c; return c
def blick(c, ort, ziel): c.location = ort; c.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat('-Z', 'Y').to_euler()
def licht(ort, ziel, staerke, farbe, groesse=1.5):
    l = bpy.data.lights.new('L', 'AREA'); l.energy = staerke; l.color = farbe; l.size = groesse; o = bpy.data.objects.new('L', l); bpy.context.scene.collection.objects.link(o); blick(o, ort, ziel); return o
def zug(P, weit):
    """Was der Shader im Lauf tut: Umhang und Säume ziehen nach hinten"""
    for o in P.teile.values():
        if 'Farbe' not in o.data.attributes: continue
        g = o.vertex_groups.new(name='wind'); me = o.data; C = np.empty(len(me.loops) * 4, np.float32); me.attributes['Farbe'].data.foreach_get('color', C); L = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', L); W = np.zeros(len(me.vertices)); W[L] = C[3::4]
        for i in np.nonzero(W)[0]: g.add([int(i)], float(W[i]) ** 1.5, 'REPLACE')
        m = o.modifiers.new('Zug', 'DISPLACE'); m.direction = 'Y'; m.strength = weit; m.mid_level = 0; m.vertex_group = 'wind'
def male(pfad): bpy.context.scene.render.filepath = pfad; bpy.ops.render.render(write_still=True)

class Puppe:
    """Eine angezogene Figur: klasse, dict platz -> (form, pracht), leere Plätze zeigen das Grundkleid"""
    def __init__(s, klasse, traegt, ort=(0, 0, 0), schein='blau', waffe=None, haus=None, wp=3):
        g = GRUND[klasse]; k = s.k = Schneider(g['weib']); eigen(k, klasse); s.arm = k.arm; sc = SCHEIN[schein]; h = haus or HAUS[klasse]; z = lambda o, p: faerbe(o, p, h, g['zweit'], g['leder'], sc); s.teile = {}
        def dazu(n, f, p=1): k.neu(p); f(); o = fertig(k, n); z(o, p); s.teile[n] = o
        nackt = g.get('aermellos') and 'ruestung' not in traegt; dazu('leib', k.g_frei if nackt else k.g_leib)
        if 'ruestung' not in traegt: k.neu(); k.g_kleid(klasse); o = fertig(k, 'kleid'); z(o, k.p); s.teile['kleid'] = o
        if 'stiefel' not in traegt: dazu('schuh', k.g_schuh)
        for pl, (form, p) in traegt.items(): o = stueck(k, pl, form, p); z(o, p); s.teile[pl] = o
        if g.get('beiwerk'): # Zeichen der Klasse, mindestens in Pracht 2 getönt
            k.art = klasse; voll = 'ruestung' in traegt; p = max(2, traegt.get('ruestung', (0, 1))[1]); kopf = traegt.get('helm', ('',))[0] not in ('platte', 'leder')
            for n, da, f in (('beiwerk', True, lambda: k.beiwerk(klasse, voll)), ('schulter', 'schultern' not in traegt, getattr(k, 'bs_' + g['beiwerk'], None)), ('kopf', kopf, getattr(k, 'bk_' + g['beiwerk'], None))):
                if da and f: k.neu(3); k.sparsam = True; f(); k.sparsam = False; o = fertig(k, n); faerbe(o, p, h, g['zweit'], g['leder'], g['schein']); s.teile[n] = o
        if waffe: dazu(waffe, getattr(k, waffe), wp)
        helm = traegt.get('helm', ('',))[0] in ('platte', 'leder'); ohne = traegt.get('handschuhe', ('tuch',))[0] != 'tuch'
        if helm: k.haar_schnitt(lambda p: p.z > k.rim_(math.atan2(p.x, -(p.y - k.cy))) + .004)
        haar_lang(k, g['haar'], 'umhang' in traegt, helm, .085 if g['waffe'] == 'bogen' else 0, g.get('zopf', 0)); haut_teil(k, ohne, nackt); ge = 'Female' if g['weib'] else 'Male'; nachtelb = klasse.startswith('Nachtelb'); ei = klasse if g.get('gesicht') else None
        for o, m in ((k.body, koerperstoff('Haut' + ge + str(nachtelb) + str(g.get('haut', '')), 'T_Haut_%s_farbe.png' % (ei or 'Elf_' + ge), 'T_Haut_Elf_%s_normal.png' % ge, (.115, .14, .26) if nachtelb else g.get('haut', (1, 1, 1)))), (k.eyes, koerperstoff('Auge' + str(ei), 'T_Auge_%s.png' % (ei or 'Green'), rau=.2)), (k.hair, koerperstoff('Haar' + klasse, 'T_Haar_farbe.png', 'T_Haar_normal.png', g['haarfarbe'], .5)), (k.brauen, koerperstoff('Haar' + klasse, 'T_Haar_farbe.png', None, g['haarfarbe']))):
            if o: o.data.materials.clear(); o.data.materials.append(m); s.teile[o.name] = o
        s.arm.location = ort
    def dreiecke(s): return {n: dreiecke(o) for n, o in s.teile.items()}
