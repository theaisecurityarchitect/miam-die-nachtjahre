"""Symbolwerk: malt alle Symbole des Spiels (Bereich D, docs/17).

  Blender -b -t 6 -P Kunst/blender/symbol.py -- [--aus ORDNER] [--teil 2/4] [--neu] muster [muster …]

muster ist ein fnmatch auf den Pfad, z. B. 'Koennen/frostsaenger_*'. Ohne --neu bleiben vorhandene Bilder stehen.
Aufbau: Leinwand x,y = -1..1 bei z = 0, Kamera sieht aus z = +5 darauf, +z kommt auf den Betrachter zu.
Ein Symbol ist eine Funktion mit @bild(pfad, element, …) in symbol_*.py. Der Gegenstand wird in Cycles mit
durchsichtigem Grund gerechnet, Hintergrund, Schein, Farbstich, Pinselglättung und Rand kommen aus numpy.
"""
import bpy, bmesh, math, os, sys, time, zlib, struct, random, fnmatch
import numpy as np
from mathutils import Vector as V, Matrix, Quaternion, Euler, noise
sys.modules['symbol'] = sys.modules[__name__]  # die Teilmodule sollen dieselbe Sitzung benutzen
HIER = os.path.dirname(os.path.abspath(__file__)); WURZEL = os.path.dirname(os.path.dirname(HIER)); sys.path.insert(0, HIER)
ZIEL = WURZEL + '/Assets/Nachtjahre/Resources/Symbole/'; FIG = WURZEL + '/Assets/Nachtjahre/Figuren/'
N = 512; TAU = math.tau

def lin(h):
    if not isinstance(h, str): return tuple(h[:3])
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
def misch(a, b, t): a, b = lin(a), lin(b); return tuple(x + (y - x) * t for x, y in zip(a, b))
# Element: tief, mittel, hell, Gegenlicht
PAL = {
 'erde': ('#1a0d06', '#8c4f24', '#ffce8c', '#7fc4d8'), 'feuer': ('#1c0402', '#c2350a', '#ffb648', '#6f86ff'), 'eis': ('#030d1c', '#1b74bd', '#c4f0ff', '#ffc58a'),
 'sturm': ('#0c0822', '#5644c4', '#cfc2ff', '#ffd49a'), 'licht': ('#1c0d03', '#c4741a', '#fff0b4', '#9cc0ff'), 'dunkel': ('#0a0214', '#6526ac', '#dba6ff', '#86ffc0'),
 'gewebe': ('#02120e', '#178470', '#b2ffe4', '#ffab98'), 'grau': ('#08080b', '#4a4650', '#e8e0d0', '#ffce8c'),
}
# ------------------------------------------------------------------ Zustand je Bild
class Z: el = 'erde'; pal = PAL['erde']; r = random.Random(1); vorn = []; hinten = []; ort = (0, 0, 1)  # ort: Verschiebung und Größe für gemalte Lichter
def zufall(a=0., b=1.): return Z.r.uniform(a, b)

# ------------------------------------------------------------------ Stoffe
class K:
    """Rechnen mit Knoten: K-Werte lassen sich mit + - * / verknüpfen."""
    t = None
    def __init__(s, x): s.x = x
    @staticmethod
    def n(typ, **k):
        o = K.t.nodes.new(typ)
        for a, b in k.items(): setattr(o, a, b)
        return o
    def m(s, op, b=None, c=None):
        o = K.n('ShaderNodeMath', operation=op)
        for i, q in enumerate((s, b, c)):
            if q is None: continue
            if isinstance(q, K): K.t.links.new(q.x, o.inputs[i])
            else: o.inputs[i].default_value = q
        return K(o.outputs[0])
    def __add__(s, b): return s.m('ADD', b)
    def __sub__(s, b): return s.m('SUBTRACT', b)
    def __mul__(s, b): return s.m('MULTIPLY', b)
    def __truediv__(s, b): return s.m('DIVIDE', b)
    def __pow__(s, b): return s.m('POWER', b)
    __radd__ = __add__; __rmul__ = __mul__
    def __rsub__(s, a): return s.m('MULTIPLY', -1.) + a
    def abs(s): return s.m('ABSOLUTE')
    def sat(s): return s.m('MINIMUM', 1.).m('MAXIMUM', 0.)
    def glatt(s, a, b):
        o = K.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); K.t.links.new(s.x, o.inputs[0]); o.inputs[1].default_value = a; o.inputs[2].default_value = b; return K(o.outputs[0])
def an(sock, wert):
    if isinstance(wert, K): K.t.links.new(wert.x, sock)
    elif isinstance(wert, (tuple, list, str)): c = lin(wert); sock.default_value = (*c, 1) if len(sock.default_value) == 4 else c
    else: sock.default_value = wert
def verlauf(k, *stufen):
    o = K.n('ShaderNodeValToRGB'); K.t.links.new(k.x, o.inputs[0]); e = o.color_ramp.elements
    while len(e) < len(stufen): e.new(.5)
    for q, (p, c) in zip(e, stufen): q.position = p
    for q, (p, c) in zip(e, stufen): q.color = (*lin(c), 1)
    return K(o.outputs[0])
def mix(t, a, b, art='MIX'):
    o = K.n('ShaderNodeMix', data_type='RGBA', blend_type=art); an(o.inputs[0], t); an(o.inputs[6], a); an(o.inputs[7], b); return K(o.outputs[2])
def rausch(gr=3., tiefe=4., verz=0., vek=None, rauh=.55, voronoi=False):
    o = K.n('ShaderNodeTexVoronoi') if voronoi else K.n('ShaderNodeTexNoise')
    o.inputs['Scale'].default_value = gr
    if voronoi: o.feature = 'DISTANCE_TO_EDGE'
    else: o.inputs['Detail'].default_value = tiefe; o.inputs['Distortion'].default_value = verz; o.inputs['Roughness'].default_value = rauh
    if vek is None: tc = K.n('ShaderNodeTexCoord'); vek = K(tc.outputs['Object'])
    K.t.links.new(vek.x, o.inputs['Vector']); return K(o.outputs[0])
def vek(x, y, z=0.):
    o = K.n('ShaderNodeCombineXYZ')
    for s, q in zip(o.inputs, (x, y, z)): an(s, q)
    return K(o.outputs[0])
def uv():
    s = K.n('ShaderNodeSeparateXYZ'); u = K.n('ShaderNodeUVMap'); K.t.links.new(u.outputs[0], s.inputs[0]); return K(s.outputs[0]), K(s.outputs[1])
def rand_(hart=.5): o = K.n('ShaderNodeLayerWeight'); o.inputs[0].default_value = hart; return K(o.outputs['Facing'])
def wert(x): o = K.n('ShaderNodeValue'); o.outputs[0].default_value = x; return K(o.outputs[0])
STOFFE = {}
def stoff(f):
    """Baumeister für Stoffe: gleiche Angaben, gleicher Stoff."""
    def g(*a, **k):
        key = (f if f.__name__ == '<lambda>' else f.__name__, a, tuple(sorted(k.items())))
        if key not in STOFFE:
            m = bpy.data.materials.new(f.__name__); m.use_fake_user = True; alt = K.t; K.t = m.node_tree; K.t.nodes.clear(); aus = K.n('ShaderNodeOutputMaterial'); s = f(*a, **k); K.t.links.new(s, aus.inputs[0]); K.t = alt; STOFFE[key] = m
        return STOFFE[key]
    return g
def _bsdf(farbe, metall=0., rau=.5, glanz=.5, bump=None, bumpkraft=.3, leucht=None, leuchtkraft=0., kante=.5, kantfarbe=None, dunkel=.75, lack=0., sss=0.):
    """Gemalter Grundstoff: Kanten hell gerieben, Winkel dunkel, sonst Principled."""
    b = K.n('ShaderNodeBsdfPrincipled'); geo = K.n('ShaderNodeNewGeometry'); bev = K.n('ShaderNodeBevel', samples=4); bev.inputs[0].default_value = .022
    dot = K.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); K.t.links.new(bev.outputs[0], dot.inputs[0]); K.t.links.new(geo.outputs['Normal'], dot.inputs[1]); kant = (1. - K(dot.outputs['Value'])).glatt(.02, .22)
    ao = K.n('ShaderNodeAmbientOcclusion', samples=4); ao.inputs['Distance'].default_value = .28; tief = K(ao.outputs['AO']).glatt(.15, .95)
    c = mix((1. - tief) * dunkel, farbe, (.012, .008, .016)); c = mix(kant * kante, c, kantfarbe or '#fff1d8')
    an(b.inputs['Base Color'], c); an(b.inputs['Metallic'], metall); an(b.inputs['Roughness'], rau); b.inputs['Specular IOR Level'].default_value = glanz; b.inputs['Coat Weight'].default_value = lack; b.inputs['Coat Roughness'].default_value = .12
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.12, .04, .02)
    if bump: q = K.n('ShaderNodeBump'); q.inputs['Strength'].default_value = bumpkraft; q.inputs['Distance'].default_value = .06; K.t.links.new(bump.x, q.inputs['Height']); K.t.links.new(q.outputs[0], b.inputs['Normal'])
    if leucht is not None: an(b.inputs['Emission Color'], leucht); an(b.inputs['Emission Strength'], leuchtkraft)
    return b.outputs[0]
@stoff
def metall(farbe='#c8ccd4', rau=.28, dunkel=.8, alt=.3):
    n = rausch(2.2, 3); f = rausch(14, 4); return _bsdf(mix(n.glatt(.35, .75) * alt, farbe, misch(farbe, '#120c10', .7)), 1., f.glatt(.2, .8) * .22 + (rau - .08), bump=f, bumpkraft=.05, kante=.65, dunkel=dunkel)
SILBER = '#cfd4de'; GOLD = '#e8b04a'; BRONZE = '#a8683a'; EISEN = '#5d6370'
@stoff
def leder(farbe='#5a3520'): n = rausch(9, 6); return _bsdf(mix(n.glatt(.3, .7), farbe, misch(farbe, '#0a0605', .6)), 0, .52, bump=rausch(38, 3), bumpkraft=.35, kante=.35, kantfarbe=misch(farbe, '#ffd9a8', .6))
@stoff
def holz(farbe='#6b4226'):
    tc = K.n('ShaderNodeTexCoord'); mp = K.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, .9, 9); K.t.links.new(tc.outputs['Object'], mp.inputs[0]); n = rausch(3, 5, .6, vek=K(mp.outputs[0]))
    return _bsdf(mix(n.glatt(.3, .7), farbe, misch(farbe, '#0c0503', .65)), 0, .5, bump=n, bumpkraft=.5, kante=.3, kantfarbe=misch(farbe, '#ffd9a8', .5))
@stoff
def tuch(farbe='#7a2a2a', innen=None, glanz=.2):
    n = rausch(4, 5); b = _bsdf(mix(n.glatt(.3, .75) * .6, farbe, misch(farbe, '#050308', .6)), 0, .85, glanz, bump=rausch(60, 2), bumpkraft=.18, kante=.25, kantfarbe=misch(farbe, '#ffffff', .45)); return b
@stoff
def stein(farbe='#77695c', riss=None, risskraft=6., gr=3.2):
    n = rausch(3, 8, .4); v = rausch(gr, voronoi=True); r = (1. - v.glatt(.0, .045)) if riss else None
    return _bsdf(mix(n.glatt(.3, .7), misch(farbe, '#ffe9cc', .12), misch(farbe, '#0b0708', .62)), 0, .82, .3, bump=rausch(7, 8), bumpkraft=.65, kante=.55, kantfarbe=misch(farbe, '#ffe2b8', .6), leucht=riss, leuchtkraft=r * risskraft if r else 0.)
@stoff
def haut(farbe='#e2ab86'): n = rausch(8, 4); return _bsdf(mix(n.glatt(.35, .7) * .5, farbe, misch(farbe, '#7a2f20', .45)), 0, .48, .4, kante=.12, dunkel=.55, sss=.12)
@stoff
def eis(tief='#0d5fae', hell='#d8f7ff', kraft=.9, milch=.35):
    """Stilisiertes Eis und Kristall: Kern glüht tief, Ränder und Kanten hell, scharfe Glanzlichter."""
    f = rand_(.42); n = rausch(2.6, 5, 1.2); v = rausch(3.4, voronoi=True); ad = (1. - v.glatt(0., .05)) * .55
    c = verlauf((f + (n - .5) * .55 + ad * .4).sat(), (0., misch(tief, '#000010', .45)), (.45, tief), (.95, hell)); return _bsdf(c, 0, .08, .9, leucht=c, leuchtkraft=(f * .9 + milch) * kraft, kante=.85, kantfarbe='#ffffff', dunkel=.35, lack=1., bump=n, bumpkraft=.12)
@stoff
def edelstein(farbe, hell='#ffffff', kraft=.5):
    """Geschliffen: Glas mit eingefärbter Tiefe und etwas Eigenlicht."""
    g = K.n('ShaderNodeBsdfGlass'); an(g.inputs['Color'], misch(farbe, '#ffffff', .12)); g.inputs['IOR'].default_value = 1.75; g.inputs['Roughness'].default_value = .0
    e = K.n('ShaderNodeEmission'); f = rand_(.4); an(e.inputs[0], verlauf(f, (0., misch(farbe, '#000000', .35)), (.6, farbe), (1., hell))); e.inputs[1].default_value = kraft
    a = K.n('ShaderNodeAddShader'); K.t.links.new(g.outputs[0], a.inputs[0]); K.t.links.new(e.outputs[0], a.inputs[1]); return a.outputs[0]
def _leucht(farbe, kraft, alpha=None):
    e = K.n('ShaderNodeEmission'); an(e.inputs[0], farbe); an(e.inputs[1], kraft)
    if alpha is None: return e.outputs[0]
    t = K.n('ShaderNodeBsdfTransparent'); m = K.n('ShaderNodeMixShader'); an(m.inputs[0], alpha); K.t.links.new(t.outputs[0], m.inputs[1]); K.t.links.new(e.outputs[0], m.inputs[2]); return m.outputs[0]
@stoff
def glut(farbe='#ff9a3c', kraft=4., kern=None): kern = kern or misch(farbe, '#ffffff', .5); f = rand_(.35); return _leucht(verlauf(f, (0., kern), (.35, misch(farbe, kern, .35)), (.85, farbe)), kraft)
@stoff
def dunst(farbe='#ff9a3c', kraft=1.5, hart=2.5): f = rand_(.5); return _leucht(farbe, kraft, ((1. - f) ** hart).sat())
FEUER = ('#5a0802', '#ff4a08', '#ffb52e', '#fff3c0')
@stoff
def flammen(farben=FEUER, kraft=5., gr=1., keim=0., wild=1., offen=False):
    """Für band(): u von der Wurzel zur Spitze, v quer. offen = Schweif statt Zunge."""
    u, v = uv(); q = v * 2. - 1.; n1 = rausch(1., 3, .8, vek=vek(q * 1.5 * gr, u * 2.6 * gr, keim)); n2 = rausch(1., 5, 1.6, vek=vek(q * 3.4 * gr, u * 5.5 * gr, keim + 7.3), rauh=.62)
    w = (u * 1.02) ** 1.2 if offen else ((u * 9.).sat() ** .5) * ((1. - u) ** .75)
    s = q + (n1 - .5) * (u * 1.7 + .15 if not offen else 1.2) * wild
    d = (w * .82 - s.abs() - (n2 - .5) * 1.25 * wild * (.35 + u if not offen else 1.2 - u)); h = (d * 1.7).sat()
    return _leucht(verlauf(h, (0., farben[0]), (.22, farben[1]), (.55, farben[2]), (.9, farben[3])), h ** .8 * kraft + .15, h.glatt(.0, .3))
@stoff
def schliere(farben=FEUER, kraft=4., streif=9., keim=0., kopf=1.3, rand='aussen'):
    """Für band(): Hiebspur. u vom Schwanz zum Kopf, v = 1 ist die harte Außenkante."""
    u, v = uv(); n = rausch(1., 4, .3, vek=vek(u * 1.3, v * streif, keim)); a = (u ** kopf) * (1. - u.glatt(.97, 1.)) if kopf else wert(1.)
    k = (v ** 2.2) * (1. - v.glatt(.93, 1.)) if rand == 'aussen' else (1. - ((v * 2. - 1.).abs() ** 2.)).sat()
    if rand != 'aussen': a = a * (1. - u.glatt(.55, 1.)) * 1.25
    h = (k * a * (n.glatt(.25, .75) * 1.1 + .35)).sat(); return _leucht(verlauf(h, (0., farben[0]), (.2, farben[1]), (.5, farben[2]), (.85, farben[3])), h * kraft + .1, h.glatt(.0, .4))
def farbfeuer(el): p = PAL[el]; return (p[0], p[1], p[2], '#ffffff') if el != 'feuer' else FEUER
@stoff
def bildhaut(pfad, licht=None, farbton=None, hell=1.): 
    t = K.n('ShaderNodeTexImage'); t.image = bpy.data.images.load(pfad, check_existing=True); c = K(t.outputs[0])
    if hell != 1.: c = mix(1., c, (hell,) * 3, 'MULTIPLY')
    if farbton: c = mix(.8, c, farbton, 'MULTIPLY')
    return _bsdf(c, 0, .5, .45, kante=.2, dunkel=.5)
@stoff
def obsidian(tief='#12041f', saum='#a050f0', kraft=2.2): f = rand_(.38); v = rausch(2.6, voronoi=True); return _bsdf(tief, 0, .22, .6, leucht=saum, leuchtkraft=((f ** 2.4) + (1. - v.glatt(0., .03)) * .35) * kraft, kante=.7, kantfarbe=misch(saum, '#ffffff', .4), dunkel=.3)
@stoff
def schatten(farbe='#0a0612', saum='#9a5bd6', kraft=2.5, breit=.55): f = rand_(breit); return _bsdf(farbe, 0, .6, .3, leucht=saum, leuchtkraft=(f ** 3.) * kraft, kante=0.)
@stoff
def iris(farbe='#ffcf5a', schlitz=.0):
    tc = K.n('ShaderNodeTexCoord'); s = K.n('ShaderNodeSeparateXYZ'); K.t.links.new(tc.outputs['Object'], s.inputs[0]); x, y, z = (K(o) for o in s.outputs); r = (x * x + y * y) ** .5; w = K(K.n('ShaderNodeMath', operation='ARCTAN2').outputs[0]); K.t.links.new(x.x, w.x.node.inputs[0]); K.t.links.new(y.x, w.x.node.inputs[1])
    fas = rausch(1., 4, .4, vek=vek(w * 7., r * 2.2)); rp = (x * x * (1. + schlitz * 9.) + y * y * (1. - schlitz * .55)) ** .5; pup = rp.glatt(.17, .21); inn = r.glatt(.46, .52)
    c = mix((r * 2.).sat() * .8, misch(farbe, '#ffffff', .5), misch(farbe, '#000000', .55)); c = mix(fas.glatt(.35, .65) * .7, c, misch(farbe, '#000000', .8)); c = mix(1. - pup, c, (.002, .002, .004)); c = mix(inn, c, misch('#e8dccb', farbe, .15))
    return _bsdf(c, 0, .12, .8, leucht=c, leuchtkraft=(1. - inn) * pup * 1.6 + .02, kante=0., dunkel=.6, lack=1.)

# ------------------------------------------------------------------ Netze
def netz_(name, ecken, flaechen, mat, glatt=True, uvs=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(e) for e in ecken], [], flaechen); me.materials.append(mat)
    if uvs:
        l = me.uv_layers.new(name='UV')
        for p in me.polygons:
            for li in p.loop_indices: l.data[li].uv = uvs[me.loops[li].vertex_index]
    me.shade_smooth() if glatt else me.shade_flat(); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def _bm(name, bm, mat, glatt=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); me.shade_smooth() if glatt else me.shade_flat(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def v3(p): return V((p[0], p[1], p[2] if len(p) > 2 else 0))
def weich(pts, n=8, zu=False):
    """Catmull-Rom durch die Punkte."""
    p = [v3(q) for q in pts]; aus = []; m = len(p)
    if m < 3 and not zu: return [p[0].lerp(p[1], i / n) for i in range(n + 1)]
    for i in range(m if zu else m - 1):
        a, b, c, d = (p[(i + j) % m] if zu else p[min(max(i + j, 0), m - 1)] for j in (-1, 0, 1, 2))
        for k in range(n): t = k / n; aus.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not zu: aus.append(p[-1])
    return aus
def fkt(r): return r if callable(r) else (lambda t: r) if not isinstance(r, (list, tuple)) else (lambda t: (lambda f: r[min(int(f), len(r) - 2)] * (1 - (f - min(int(f), len(r) - 2))) + r[min(int(f), len(r) - 2) + 1] * (f - min(int(f), len(r) - 2)))(t * (len(r) - 1)))
def rohr(pts, r, mat, seg=10, fein=8, zu=False, flach=1., glatt=True, roh=False):
    p = [v3(q) for q in pts] if roh else weich(pts, fein, zu); n = len(p); r = fkt(r); ec, fl = [], []; nor = None
    for i in range(n):
        t = ((p[(i + 1) % n] if zu or i < n - 1 else p[i]) - (p[i - 1] if zu or i > 0 else p[i])).normalized()
        nor = (nor - t * nor.dot(t)).normalized() if nor and (nor - t * nor.dot(t)).length > 1e-5 else t.orthogonal().normalized(); bi = t.cross(nor); q = max(r(i / max(n - 1, 1)), 1e-4)
        for k in range(seg): a = TAU * k / seg; ec.append(p[i] + nor * math.cos(a) * q + bi * math.sin(a) * q * flach)
    for i in range(n if zu else n - 1):
        for k in range(seg): a, b = i * seg + k, i * seg + (k + 1) % seg; j = (i + 1) % n * seg; fl.append((a, b, j + (k + 1) % seg, j + k))
    if not zu: fl += [tuple(range(seg))[::-1], tuple((n - 1) * seg + k for k in range(seg))]
    return netz_('Rohr', ec, fl, mat, glatt)
def band(pts, breite, mat, fein=10, zu=False, richtung=None, seite=0.):
    """Band zur Kamera hin, u längs, v quer. seite -1/1 = Punkte sind Innen-/Außenkante."""
    p = weich(pts, fein, zu); n = len(p); b = fkt(breite); ec, uvs, fl = [], [], []
    for i in range(n):
        t = (p[min(i + 1, n - 1)] - p[max(i - 1, 0)]).normalized(); s = (V(richtung) if richtung else t.cross(V((0, 0, 1)))).normalized(); w = b(i / (n - 1))
        for k in range(5): f = k / 4; ec.append(p[i] + s * w * (f - .5 - seite * .5)); uvs.append((i / (n - 1), f))
    for i in range(n - 1):
        for k in range(4): a = i * 5 + k; fl.append((a, a + 1, a + 6, a + 5))
    return netz_('Band', ec, fl, mat, True, uvs)
def klinge(l, breite, dicke, mat, krumm=None, n=40, hohl=0., glatt=False, kamm=.0):
    """Klinge, Blatt, Feder: Achse +Y, Breitseite nach +Z. breite(t) halbe Breite."""
    b = fkt(breite); d = fkt(dicke); kr = krumm or (lambda t: 0.); ec, fl = [], []; m = 8
    for i in range(n + 1):
        t = i / n; w = max(b(t), .0008); h = d(t) * min(1, w / .02); x = kr(t); y = l * t
        for q, z in ((-1, 0), (-.72, .5), (-.12, 1. - hohl), (.12, 1. - hohl), (.72, .5), (1, 0)): ec.append((x + w * q, y, h * z))
        for q, z in ((.12, -1.), (-.12, -1.)): ec.append((x + w * q, y, h * z))
    for i in range(n):
        for k in range(m): a, b2 = i * m + k, i * m + (k + 1) % m; fl.append((a, a + m, b2 + m, b2))
    fl += [tuple(range(m)), tuple(n * m + k for k in range(m))[::-1]]; o = netz_('Klinge', ec, fl, mat, glatt); return o
def blattbreite(b, bauch=.35, spitz=1.): return lambda t: b * (min(1, t / bauch) ** .6 if t < bauch else max(0, 1 - ((t - bauch) / (1 - bauch)) ** 1.6) ** spitz) if t < 1 else 0
def schale(umriss, hoehe, mat, ringe=10, dicke=.03, glatt=True, m=(0, 0)):
    """Gewölbte Fläche in beliebigem Umriss. hoehe(r) r = 0 Mitte … 1 Rand."""
    u = [v3(p) for p in umriss]; h = fkt(hoehe); n = len(u); c = V((m[0], m[1], 0)); ec = [c + V((0, 0, h(0)))]; fl = []
    for i in range(1, ringe + 1):
        r = i / ringe; ec += [c + (p - c) * r + V((0, 0, h(r))) for p in u]
    fl += [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    for i in range(ringe - 1):
        for k in range(n): a, b = 1 + i * n + k, 1 + i * n + (k + 1) % n; fl.append((a, a + n, b + n, b))
    j = len(ec); ec += [V((p.x, p.y, p.z + h(1) - dicke)) for p in u]; rnd = 1 + (ringe - 1) * n; fl += [(rnd + k, j + k, j + (k + 1) % n, rnd + (k + 1) % n) for k in range(n)]; fl.append(tuple(j + k for k in range(n))[::-1])
    o = netz_('Schale', ec, fl, mat, glatt); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def platte(umriss, dicke, mat, fase=.02, glatt=False):
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new(v3(p)) for p in umriss]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[q for q in r['geom'] if isinstance(q, bmesh.types.BMVert)], vec=(0, 0, dicke))
    if fase: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .5], offset=fase, segments=2, affect='EDGES', profile=.6)
    return _bm('Platte', bm, mat, glatt)
def drehen(profil, mat, seg=32, glatt=True, kant=False):
    """Drehteil um Y aus (Halbmesser, y)."""
    ec, fl, n = [], [], len(profil)
    for r, y in profil:
        for k in range(seg): a = TAU * k / seg; ec.append((max(r, 1e-4) * math.cos(a), y, max(r, 1e-4) * math.sin(a)))
    for i in range(n - 1):
        for k in range(seg): a, b = i * seg + k, i * seg + (k + 1) % seg; fl.append((a, a + seg, b + seg, b))
    fl += [tuple(range(seg)), tuple((n - 1) * seg + k for k in range(seg))[::-1]]; o = netz_('Dreh', ec, fl, mat, glatt and not kant)
    if glatt and not kant: o.data.set_sharp_from_angle(angle=.7)
    return o
def kugel(r, mat, fein=4, glatt=True, form=None):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=fein, radius=r)
    if form:
        for v in bm.verts: v.co = form(v.co.copy())
    return _bm('Kugel', bm, mat, glatt)
def fels(r, mat, keim=None, n=26, form=(1, 1, 1), fase=.03):
    q = random.Random(keim if keim is not None else Z.r.random()); bm = bmesh.new()
    for _ in range(n): d = V((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))).normalized() * r * q.uniform(.78, 1.08); bm.verts.new((d.x * form[0], d.y * form[1], d.z * form[2]))
    h = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=list({v for v in h['geom_interior'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=.22, verts=bm.verts, edges=bm.edges); bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r * fase, segments=1, affect='EDGES'); return _bm('Fels', bm, mat)
def kristall(l=1., r=.15, mat=None, seiten=6, spitz=.3, fuss=.12, keim=None):
    """Kristall ab dem Ursprung nach +Y."""
    q = random.Random(keim if keim is not None else Z.r.random()); w0 = q.random(); rad = [r * q.uniform(.82, 1.12) for _ in range(seiten)]; ec = [(0, 0, 0)]; fl = []
    for y, s in ((fuss, .72), (1 - spitz, 1.)):
        for k in range(seiten): a = TAU * (k + w0) / seiten; ec.append((math.cos(a) * rad[k] * s, l * (y + q.uniform(-.05, .05)), math.sin(a) * rad[k] * s))
    ec.append((r * q.uniform(-.2, .2), l, 0)); t = len(ec) - 1; s = seiten
    for k in range(s): j = (k + 1) % s; fl += [(0, 1 + k, 1 + j), (1 + k, 1 + s + k, 1 + s + j, 1 + j), (1 + s + k, t, 1 + s + j)]
    o = netz_('Kristall', ec, fl, mat or eis(), False); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def stern(r, mat, zacken=8, innen=.38, dicke=.2, wechsel=.55, dreh=0.):
    """Facettierter Stern, jede zweite Zacke kürzer."""
    u = []
    for i in range(zacken * 2): a = math.pi / 2 + dreh + math.pi * i / zacken; q = r * (innen if i % 2 else 1 if i % 4 == 0 else wechsel); u.append((math.cos(a) * q, math.sin(a) * q, 0))
    n = len(u); ec = u + [(0, 0, dicke), (0, 0, -dicke)]; fl = [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)]; return netz_('Stern', ec, fl, mat, False)
def reif(r, d, mat, zu=TAU, ab=0., flach=1., n=64, seg=14): return rohr([(math.cos(ab + zu * i / n) * r, math.sin(ab + zu * i / n) * r, 0) for i in range(n if zu == TAU else n + 1)], d, mat, seg=seg, roh=True, zu=zu == TAU, flach=flach)
def leer(kinder, name='Gruppe'):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    for k in kinder:
        if k: k.parent = e
    return e
def lege(o, x=0, y=0, z=0, rx=0, ry=0, rz=0, gr=1.):
    """Setzen: erst drehen (Grad, x dann y dann z), dann schieben."""
    if isinstance(o, list) or o.matrix_basis != Matrix(): o = leer(o if isinstance(o, list) else [o])
    g = gr if isinstance(gr, (tuple, list)) else (gr,) * 3; o.matrix_basis = Matrix.LocRotScale(V((x, y, z)), Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ'), V(g)); return o
def nach(o, a, b, rolle=0., gr=1.):
    """Legt ein Ding mit Achse +Y in a und richtet es nach b."""
    if isinstance(o, list) or o.matrix_basis != Matrix(): o = leer(o if isinstance(o, list) else [o])
    a, b = v3(a), v3(b); y = (b - a).normalized(); z = V((0, 0, 1)) - y * y.z
    z = z.normalized() if z.length > 1e-3 else V((0, 1, 0)); x = y.cross(z).normalized(); m = Matrix((x, y, z)).transposed().to_4x4(); o.matrix_basis = Matrix.Translation(a) @ m @ Matrix.Rotation(math.radians(rolle), 4, 'Y') @ Matrix.Scale(gr, 4); return o
def licht(x, y, z, farbe, kraft, gr=.3):
    l = bpy.data.lights.new('L', 'POINT'); l.energy = kraft; l.color = lin(farbe); l.shadow_soft_size = gr; o = bpy.data.objects.new('L', l); o.location = (x, y, z); bpy.context.scene.collection.objects.link(o); return o
def flaeche(x, y, z, farbe, kraft, gr=2., ziel=(0, 0, 0)):
    l = bpy.data.lights.new('F', 'AREA'); l.energy = kraft; l.color = lin(farbe); l.size = gr; o = bpy.data.objects.new('F', l); o.location = (x, y, z); o.rotation_euler = (V(ziel) - V((x, y, z))).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o

# ------------------------------------------------------------------ Malerei in numpy
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); X = (xx + .5) / N * 2 - 1; Y = 1 - (yy + .5) / N * 2
_f = np.hypot(np.fft.fftfreq(N)[:, None], np.fft.rfftfreq(N)[None]); _f[0, 0] = 1
def nebel(keim, beta=1.7, gr=1.):
    r = np.random.default_rng(int(keim)); s = np.fft.rfft2(r.standard_normal((N, N))) / (_f + .004 * gr) ** beta; s[0, 0] = 0; a = np.fft.irfft2(s, (N, N)); lo, hi = np.percentile(a, (2, 98)); return np.clip((a - lo) / (hi - lo), 0, 1).astype(np.float32)
def hole(a, x, y):
    """Bild a an verzerrten Orten lesen, Einheit -1..1, gekachelt."""
    u = (x + 1) * .5 * N; v = (1 - y) * .5 * N; i = np.floor(u).astype(int); j = np.floor(v).astype(int); fu, fv = u - i, v - j; q = lambda a_, b_: a[b_ % N, a_ % N]
    return (q(i, j) * (1 - fu) + q(i + 1, j) * fu) * (1 - fv) + (q(i, j + 1) * (1 - fu) + q(i + 1, j + 1) * fu) * fv
_gk = {}
def weichz(a, s):
    if s not in _gk: _gk[s] = np.exp(-2 * (math.pi * s) ** 2 * _f ** 2); _gk[s][0, 0] = 1
    if a.ndim == 3: return np.stack([weichz(a[..., i], s) for i in range(a.shape[2])], -1)
    p = 0; return np.fft.irfft2(np.fft.rfft2(a) * _gk[s], (N, N)).astype(np.float32)
def stufe(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def farbe_(h): return np.array(lin(h), np.float32)
def grund(art, pal, m, keim, hell):
    """Hintergrund mit Tiefe: strahlen, wolken, wirbel, zug (Winkel), nacht, tief, grund (Boden unten)."""
    t, mi, he = (farbe_(c) for c in pal[:3]); dx, dy = X - m[0], Y - m[1]; r = np.hypot(dx, dy); w = np.arctan2(dy, dx); n1 = nebel(keim, 1.9); n2 = nebel(keim + 1, 1.5, 3); n3 = nebel(keim + 2, 1.2, 4); art, _, zus = art.partition(':')
    fleck = n1 * .65 + n2 * .35
    if art == 'strahlen': q = hole(n3, np.cos(w) * .55, np.sin(w) * .55 + r * .05); fleck = np.clip(q * 1.5 - .35, 0, 1) * .75 + fleck * .35
    elif art == 'wirbel': a = w + 2.4 * np.log(r + .12); fleck = hole(n2, np.cos(a) * r * .8, np.sin(a) * r * .8) * .35 + hole(n1, np.cos(a) * .5, np.sin(a) * .5 + r * .25) * .75
    elif art == 'zug': g = math.radians(float(zus or 45)); a, b = X * math.cos(g) + Y * math.sin(g), -X * math.sin(g) + Y * math.cos(g); fleck = hole(n3, a * .13, b * .9) * .55 + n1 * .5
    licht_ = np.exp(-(r / (.72 if art != 'nacht' else .5)) ** 1.55); k = np.clip(licht_ * (.35 + fleck * 1.15), 0, 1.3)[..., None] * hell
    if art == 'nacht': k = k * .55
    if art == 'tief': k = k * .35
    b = t * (.35 + fleck[..., None] * .8) + mi * np.clip(k * 1.15, 0, 1) + he * np.clip(k - .5, 0, 1) ** 1.6 * 1.3
    if art == 'nacht': z = np.random.default_rng(keim).random((N, N)); s = weichz((z > .9993).astype(np.float32), 1.1) * 26 + weichz((z > .99992).astype(np.float32), 3) * 60; b = b + s[..., None] * he * stufe(-.5, .5, Y)[..., None]
    if art == 'boden': f = stufe(-.25, -.5, Y)[..., None]; b = b * (1 - f * .75)
    return b
def funken(n=40, m=(0, 0), weit=1., farbe=None, zug=0., gr=1., vorn=True, richtung=None, hell=1.):
    """Glühende Punkte und Striche um m. zug = Länge der Striche, richtung in Grad (sonst von m weg)."""
    m = (m[0] * Z.ort[2] + Z.ort[0], m[1] * Z.ort[2] + Z.ort[1]); weit *= Z.ort[2]; zug *= Z.ort[2]; q = np.random.default_rng(Z.r.randrange(1 << 30)); b = np.zeros((N, N), np.float32)
    for _ in range(n):
        w = q.uniform(0, TAU); d = weit * q.uniform(.12, 1.) ** .8; x, y = m[0] + math.cos(w) * d, m[1] + math.sin(w) * d; ri = math.radians(richtung) if richtung is not None else w; s = q.uniform(.003, .0085) * gr * (1 + (q.random() > .9) * 1.2); l = zug * q.uniform(.4, 1.3) + s
        i0, i1, j0, j1 = (int(np.clip(v, 0, N)) for v in ((x - l * 2.5 - s * 3 + 1) * N / 2, (x + l * 2.5 + s * 3 + 1) * N / 2 + 1, (1 - y - l * 2.5 - s * 3) * N / 2, (1 - y + l * 2.5 + s * 3) * N / 2 + 1))
        if i1 <= i0 or j1 <= j0: continue
        a, c = X[j0:j1, i0:i1] - x, Y[j0:j1, i0:i1] - y; u, v = a * math.cos(ri) + c * math.sin(ri), -a * math.sin(ri) + c * math.cos(ri); b[j0:j1, i0:i1] += np.exp(-(u / l) ** 2 - (v / s) ** 2) * q.uniform(.5, 1.6)
    c = farbe_(farbe or Z.pal[2]); (Z.vorn if vorn else Z.hinten).append(b[..., None] * (c * 3.4 + .2) * hell)
def schein(x, y, r, farbe=None, kraft=1., vorn=True, kreuz=0.):
    x, y, r = x * Z.ort[2] + Z.ort[0], y * Z.ort[2] + Z.ort[1], r * Z.ort[2]; d = np.hypot(X - x, Y - y); b = np.exp(-(d / r) ** 1.3) * kraft
    if kreuz: b = b + (np.exp(-np.abs(X - x) / (r * 1.7 * kreuz)) * np.exp(-((Y - y) / .010) ** 2) + np.exp(-np.abs(Y - y) / (r * 1.7 * kreuz)) * np.exp(-((X - x) / .010) ** 2)) * kraft
    (Z.vorn if vorn else Z.hinten).append(b[..., None].astype(np.float32) * farbe_(farbe or Z.pal[2]))
def rauch(m=(0, -.3), weit=.9, farbe=None, dicht=.6, vorn=False, keim=None):
    """Malt Schwaden (deckend)."""
    k = keim or Z.r.randrange(9999); a = nebel(k, 2.5, 1.); f = np.clip(a * 1.7 - .55, 0, 1) * np.exp(-(np.hypot(X - m[0], (Y - m[1]) * 1.4) / weit) ** 2) * dicht; (Z.vorn if vorn else Z.hinten).append((f[..., None], farbe_(farbe or Z.pal[1])))
def blattform(y): y = np.asarray(y, float); return .78 * np.clip(1 - np.abs((y + .04 * (1 - np.abs(y))) / .96) ** 1.75, 0, 1) ** .86  # halbe Breite des Pfadblatts
MASKE = {'rund': np.hypot(X, Y) - .95, 'blatt': (np.abs(X) - blattform(Y)) * .72 - .02}
def male(b, lagen):
    for l in lagen: b = b * (1 - l[0]) + l[1] * l[0] if isinstance(l, tuple) else b + l
    return b
def pinsel(b, r=3, an_=.75):
    """Kuwahara-Glättung über vier Viertel: macht aus Rechenkorn Pinselflächen."""
    def kasten(a): c = np.cumsum(np.cumsum(np.pad(a, ((r + 1, r), (r + 1, r)) + ((0, 0),) * (a.ndim - 2), 'edge'), 0, dtype=np.float64), 1); q = r + 1; return ((c[q:, q:] - c[:-q, q:] - c[q:, :-q] + c[:-q, :-q]) / q / q).astype(np.float32)
    g = b @ np.array([.3, .55, .15], np.float32); m = kasten(b); s = np.maximum(kasten(g * g) - kasten(g) ** 2, 0) + 1e-5; aus = 0; ges = 0
    for i, j in ((0, 0), (0, r), (r, 0), (r, r)): q = 1 / s[i:i + N, j:j + N] ** 2.2; aus = aus + m[i:i + N, j:j + N] * q[..., None]; ges = ges + q
    return b * (1 - an_) + aus / ges[..., None] * an_
def tonen(b):
    b = np.maximum(b, 0); l = b.max(-1, keepdims=True) + 1e-6; t = 1 - np.exp(-l * 1.35); treu = b / l * t; heiss = np.clip((l - 2.2) / 9, 0, .8) ** 1.3; treu = treu + (t - treu) * heiss  # Farbton bleibt, erst sehr Helles wird weiß
    return np.clip(treu * .8 + (1 - np.exp(-b * 1.35)) * .2, 0, 1)
def srgb(b): return np.where(b <= .0031308, b * 12.92, 1.055 * np.maximum(b, 1e-9) ** (1 / 2.4) - .055)
def png(pfad, a):
    h, w, k = a.shape; d = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    # Filter "Up" spart ein Drittel
    v = d.copy(); v[1:] = d[1:] - d[:-1]; roh = np.concatenate([np.full((h, 1), 2, np.uint8), v.reshape(h, -1)], 1).tobytes(); st = lambda t, x: struct.pack('>I', len(x)) + t + x + struct.pack('>I', zlib.crc32(t + x))
    os.makedirs(os.path.dirname(pfad), exist_ok=True); open(pfad, 'wb').write(b'\x89PNG\r\n\x1a\n' + st(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6 if k == 4 else 2, 0, 0, 0)) + st(b'IDAT', zlib.compress(roh, 9)) + st(b'IEND', b''))
def kleiner(b, f=2): return b.reshape(N // f, f, N // f, f, -1).mean((1, 3))
def schoen(d, k):
    """d = gerechnetes RGBA (vormultipliziert, linear) -> fertiges Bild."""
    a = np.clip(d[..., 3], 0, 1); f = d[..., :3]; frei = k['form'] == 'frei'; rund = k['form'] in MASKE
    if frei: b = np.zeros((N, N, 3), np.float32)
    else:
        b = grund(k['grund'], Z.pal, k['mitte'], k['keim'], k['hell'])
        if k['zweit']: b2 = grund(k['grund'], k["zweit"], k['mitte'], k['keim'] + 7, k['hell']); q = X * .8 + Y * .62 + .16 * np.sin(Y * 4.) - .02; b = b + (b2 - b) * stufe(-.05, .05, q)[..., None]; b = b + (np.exp(-(q / .018) ** 2) * 1.6 + np.exp(-np.abs(q) / .09) * .5)[..., None] * (farbe_(Z.pal[2]) + farbe_(k["zweit"][2])) * .5
        b = male(b, Z.hinten)
        hof = weichz(a, 16); b = b * (1 - .62 * np.clip(hof * 1.35, 0, 1) * k['hof'])[..., None]  # dunkler Hof trennt den Gegenstand vom Grund
    b = b * (1 - a[..., None]) + f; b = male(b, Z.vorn)
    h = np.maximum(b - .85, 0); h = np.minimum(h, 6); s = weichz(h, 3.5) * .26 + weichz(h, 11) * .20 + weichz(h, 36) * .22; b = b + s * k['schein']
    b = tonen(b); b = pinsel(b, 3, k['pinsel']); gr = weichz(b, 1.6); b = np.clip(b + (b - gr) * .75, 0, 1)
    if frei:
        sch = np.clip(weichz(a, 7) * 1.5, 0, 1) * .75; leucht = np.clip(s.max(-1) * 1.6, 0, 1); al = np.maximum(np.maximum(a, sch), leucht)
        b = np.concatenate([srgb(np.clip(b / np.maximum(al, 1e-2)[..., None], 0, 1)), al[..., None]], -1)
        if k['blass']: g = b[..., :3] @ np.array([.3, .59, .11], np.float32); b[..., :3] = (g[..., None] * .75 + .10) * np.array([1., .93, .82]); b[..., 3] = np.clip(a * .62 + sch * .3, 0, .62)
        rnd = stufe(1., .93, np.maximum(abs(X), abs(Y))); b[..., 3] *= rnd; p = b.copy(); p[..., :3] *= p[..., 3:]; p = kleiner(p); p[..., :3] /= np.maximum(p[..., 3:], 1e-3); return p
    g = b @ np.array([.3, .59, .11], np.float32); g = g[..., None]; b = g + (b - g) * 1.12; b = b + (farbe_(Z.pal[0]) * .5 - .01) * (1 - g) ** 4  # Schatten bekommen den Elementton
    e = np.maximum(abs(X), abs(Y)); vig = 1 - .55 * stufe(.45, 1.45, np.hypot(X, Y)) - .35 * stufe(.86, 1., e)
    if rund: m = MASKE[k['form']]; vig = 1 - .6 * stufe(-.34, -.05, m) * (1 - a)
    b = srgb(np.clip(b * vig[..., None], 0, 1)); b = np.clip(b + (b - .5) * .06, 0, 1)
    if rund: c = stufe(.03, .015, m) * np.maximum(stufe(-.02, -.045, m), a) if k['form'] == 'blatt' else stufe(.045, .03, m) * np.maximum(stufe(-.045, -.06, m), a); b = np.concatenate([b, c[..., None]], -1)
    return kleiner(b)

# ------------------------------------------------------------------ Bühne
BILDER = {}
def bild(pfad, el='erde', grund='wolken', mitte=(.1, .15), hell=1., hof=1., form='quadrat', zweit=None, blass=False, schein=1., pinsel=.7, key=1., saum=1., fuell=1., pal=None, warm='#ffe6c8'):
    def g(f): BILDER[pfad] = (f, dict(el=el, grund=grund, mitte=mitte, hell=hell, hof=hof, form=form, zweit=zweit, blass=blass, schein=schein, pinsel=pinsel, key=key, saum=saum, fuell=fuell, pal=pal, warm=warm)); return f
    return g
def buehne():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; p = bpy.context.preferences.addons['cycles'].preferences
    try: p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type != 'CPU') for d in p.devices]; c.device = 'GPU'
    except Exception as e: print('ohne GPU', e)
    c.samples = 40; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True; c.max_bounces = 7; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False
    r = s.render; r.resolution_x = r.resolution_y = N; r.film_transparent = True; r.use_persistent_data = False; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'ZIP'
    w = bpy.data.worlds.new('W'); s.world = w; K.t = w.node_tree; K.t.nodes.clear(); o = K.n('ShaderNodeOutputWorld'); b = K.n('ShaderNodeBackground'); b.name = 'BG'; tc = K.n('ShaderNodeTexCoord'); sp = K.n('ShaderNodeSeparateXYZ'); K.t.links.new(tc.outputs['Generated'], sp.inputs[0]); x, y, z = (K(q) for q in sp.outputs)
    # Spiegelwelt: helles Fenster links oben, Saumstreifen rechts, unten dunkel
    fen = (x * -.55 + y * .62 + z * .55).glatt(.72, .93); str_ = (1. - (x - .8 + y * .15).abs() * 5.).sat() * (.6 - z).sat(); him = y.glatt(-.5, 1.)
    c0 = mix(him, '#07060a', '#4a4652'); c0.x.node.name = 'Himmel'; vorne = z.glatt(.35, .98) * ((x * 7. + y * 5.).m('SINE') * .35 + .65); c1 = mix(vorne, c0, (1.5, 1.45, 1.4)); c2 = mix(fen, c1, (5., 4.6, 4.)); c3 = mix(str_, c2, '#ffffff'); c3.x.node.name = 'Saum'; an(b.inputs[0], c3); K.t.links.new(b.outputs[0], o.inputs[0])
    k = bpy.data.objects.new('Kamera', bpy.data.cameras.new('K')); k.data.sensor_width = 36; k.data.lens = 36 * 5 / 2; k.location = (0, 0, 5); s.collection.objects.link(k); s.camera = k
def raeume():
    for o in list(bpy.data.objects):
        if o.name != 'Kamera' and not o.name.startswith('Lager'): bpy.data.objects.remove(o)
    for me in list(bpy.data.meshes):
        if not me.users: bpy.data.meshes.remove(me)
    for l in list(bpy.data.lights): 
        if not l.users: bpy.data.lights.remove(l)
def rechne(pfad, aus):
    f, k = BILDER[pfad]; t0 = time.time(); raeume(); keim = zlib.crc32(pfad.encode()); Z.r = random.Random(keim); Z.el = k['el']; Z.pal = k['pal'] or PAL[k['el']]; Z.vorn, Z.hinten = [], []; k = dict(k, keim=keim % 100000); s = bpy.context.scene
    Z.ort = (0, 0, 1); f(); kf = k['key']; flaeche(-2.6, 3.2, 3.4, k['warm'], 190 * kf, 1.6); flaeche(2.9, 1.4, -2.2, misch(Z.pal[2], Z.pal[1], .25), 420 * k['saum'], 1.6); flaeche(-2.6, -1.8, -1.8, Z.pal[3], 170 * k['saum'], 1.6); flaeche(1.8, -2.4, 3, Z.pal[1], 70 * k['fuell'], 3)
    w = s.world.node_tree.nodes; w['Himmel'].inputs[7].default_value = (*misch(Z.pal[1], '#8a8894', .6), 1); w['Saum'].inputs[7].default_value = (*[4 * c for c in lin(Z.pal[2])], 1); w['BG'].inputs[1].default_value = .55
    tmp = '/tmp/symbol_%d.exr' % os.getpid(); s.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); a = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(tmp)
    a = np.nan_to_num(a.reshape(N, N, 4)[::-1]); png(aus + pfad + '.png', schoen(a, k)); print('## %-44s %.1f s' % (pfad, time.time() - t0), flush=True)
def lade():
    import importlib, glob
    for m in sorted(glob.glob(HIER + '/symbol_*.py')): importlib.import_module(os.path.basename(m)[:-3])
def haupt():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; aus = ZIEL; neu = '--neu' in a; liste = '--liste' in a; teil = (1, 1)
    if '--aus' in a: i = a.index('--aus'); aus = os.path.abspath(a[i + 1]) + '/'; del a[i:i + 2]
    if '--teil' in a: i = a.index('--teil'); teil = tuple(int(x) for x in a[i + 1].split('/')); del a[i:i + 2]
    a = [x for x in a if not x.startswith('--')]; lade(); w = [p for p in BILDER if any(fnmatch.fnmatch(p, m) for m in a)]
    if liste: print('\n'.join('# ' + p for p in BILDER)); return
    w = w[teil[0] - 1::teil[1]]; w = [p for p in w if neu or not os.path.exists(aus + p + '.png')]; buehne(); t = time.time(); fehl = []
    for p in w:
        try: rechne(p, aus)
        except Exception: import traceback; traceback.print_exc(); fehl.append(p)
    print('## fertig: %d Bilder, %.0f s' % (len(w) - len(fehl), time.time() - t), 'FEHLER: ' + ' '.join(fehl) if fehl else '')
if __name__ == '__main__': haupt()
