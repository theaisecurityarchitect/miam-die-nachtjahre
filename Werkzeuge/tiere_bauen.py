"""Baut die Tiere des Waldes für das Spiel: ein Netz je Tier, mit Knochen, Fellzotten, Adern und gebackenen Farben.
Aufruf:  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P Werkzeuge/tiere_bauen.py -- [Namen …] [--bild Ordner] [--nurbild]
Ausgabe: Assets/Nachtjahre/Resources/Tiere/<Name>.bytes (Netz), <Name>_farbe/_normal/_licht.bytes (JPG). Gelesen von Skripte/Wildtier.cs.
Maße in Metern wie in Unity: x rechts, y oben, z vorn. Die Körper sind glatte Vereinigungen runder Kegel (Abstandsfeld), daraus wird ein Netz gezogen."""
import bpy, bmesh, sys, os, math, struct, random
import numpy as np, openvdb
HIER = os.path.dirname(os.path.abspath(__file__)); AUS = os.path.join(HIER, '../Assets/Nachtjahre/Resources/Tiere'); V = lambda *a: np.array(a, float)
FELL, HORN, AUGE, RINDE, MOOS, BLATT = range(6)

class Tier:
    def __init__(s, name, voxel, dreiecke, bild=1024):
        s.name, s.voxel, s.ziel, s.bild = name, voxel, dreiecke, bild; s.knochen = []; s.nr = {}; s.kegel = []; s.zusatz = []; s.adern = []; s.fern = lambda p: 0; s.zuege = 1.; s.fell = None; s.kamm = lambda p, n: (0, -.5, -1)
    def k(s, name, ort, ende, eltern=''): s.nr[name] = len(s.knochen); s.knochen.append((name, np.array(ort, float), np.array(ende, float), eltern))
    def c(s, bone, a, ra, b, rb, k=.06, sx=1., spiegel=False, hart=False):
        s.kegel.append((s.nr[bone], np.array(a, float), ra, np.array(b, float), rb, k, sx, hart))
        if spiegel: s.kegel.append((s.nr[bone], V(-a[0], *a[1:]), ra, V(-b[0], *b[1:]), rb, k, sx, hart))
    def bein(s, vorn, x, S, E, W, P, radien, k=.06, fuss=None, seit=.0):
        """S Schulter oder Hüfte, E Ellbogen oder Knie, W Handwurzel oder Ferse, P Tritt; je (y, z). radien: Muskel oben, Ellbogen, Handwurzel, Fuß."""
        for n, sg in (('R', 1), ('L', -1)):
            v = 'V' if vorn else 'H'; q = lambda t, d=0: V(sg * (x + d), t[0], t[1]); s.k(f'{v}{n}1', q(S), q(E)); s.k(f'{v}{n}2', q(E), q(W)); s.k(f'{v}{n}3', q(W), q(P)); r = radien
            s.c(f'{v}{n}1', q(S, seit), r[0], q(E), r[1], k * 1.6); s.c(f'{v}{n}2', q(E), r[1] * 1.02, q(W), r[2], k * .6); s.c(f'{v}{n}3', q(W), r[2], q((P[0] + r[3], P[1])), r[3] * .92, k * .4)
            if fuss: s.c(f'{v}{n}3', q((P[0] + r[3] * .75, P[1] - r[3] * .2)), r[3] * .85, q((P[0] + r[3] * .62, P[1] + fuss)), r[3] * .72, k * .35, 1.12)
    # Felder
    def feld(s, P):
        alle = []; d = None
        for b, a, ra, e, rb, k, sx, hart in s.kegel:
            q = P - a; ba = e - a; m = q.copy(); 
            if sx != 1: mitte = a[0]; m[..., 0] = m[..., 0] / sx; ba = ba.copy(); ba[0] /= sx
            L = max(1e-6, ba @ ba); t = np.clip((m @ ba) / L, 0, 1); w = np.linalg.norm(m - t[..., None] * ba, axis=-1) - (ra + (rb - ra) * t); w *= min(1, sx); alle.append((b, w))
            if d is None: d = w.copy(); continue
            if k <= 1e-4: d = np.minimum(d, w); continue
            h = np.maximum(k - np.abs(d - w), 0) / k; d = np.minimum(d, w) - h * h * k * .25
        return d, alle
    def gewichte(s, P, weich):
        d, alle = s.feld(P); n = len(s.knochen); W = np.zeros((len(P), n)); m = np.min([w for _, w in alle], axis=0)
        for b, w in alle: W[:, b] = np.maximum(W[:, b], np.exp(-(w - m) / weich))
        # je Punkt die stärksten vier
        ix = np.argsort(-W, 1)[:, :4]; g = np.take_along_axis(W, ix, 1); g[g < .04] = 0; g /= g.sum(1, keepdims=True); return ix, g

def huelle(t):
    a = np.min([np.minimum(k[1] - k[2] * max(1, k[6]), k[3] - k[4] * max(1, k[6])) for k in t.kegel], 0) - 4 * t.voxel; e = np.max([np.maximum(k[1] + k[2] * max(1, k[6]), k[3] + k[4] * max(1, k[6])) for k in t.kegel], 0) + 4 * t.voxel
    n = np.ceil((e - a) / t.voxel).astype(int); g = np.stack(np.meshgrid(*[a[i] + np.arange(n[i]) * t.voxel for i in range(3)], indexing='ij'), -1); f, _ = t.feld(g.reshape(-1, 3)); F = f.reshape(n).astype(np.float32); w = 3 * t.voxel; F = np.clip(F, -w, w)
    gr = openvdb.FloatGrid(w); gr.gridClass = openvdb.GridClass.LEVEL_SET; gr.copyFromArray(F, tolerance=0); p, d, q = gr.convertToPolygons(isovalue=0., adaptivity=0.); return p * t.voxel + a, [tuple(x) for x in d] + [tuple(x) for x in q]

def nach_b(p): return np.stack([-p[:, 0], -p[:, 2], p[:, 1]], 1)  # Unity nach Blender: gleiche Händigkeit wechselt, darum x gespiegelt
def nach_u(p): return np.stack([-p[:, 0], p[:, 2], -p[:, 1]], 1)

def bau(t):
    P, F = huelle(t); me = bpy.data.meshes.new(t.name); me.from_pydata(nach_b(P).tolist(), [], F); me.update(); o = bpy.data.objects.new(t.name, me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    m = o.modifiers.new('g', 'SMOOTH'); m.iterations = 2; m.factor = .5; bpy.ops.object.modifier_apply(modifier='g'); n = sum(len(p.vertices) - 2 for p in me.polygons); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, t.ziel / n); bpy.ops.object.modifier_apply(modifier='d')
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); me = o.data
    P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', P); P = nach_u(P.reshape(-1, 3)); N = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('normal', N); N = nach_u(N.reshape(-1, 3)); ix, g = t.gewichte(P, t.voxel * 1.8); T = np.empty(len(me.polygons) * 3, int); me.polygons.foreach_get('vertices', T); T = T.reshape(-1, 3)
    farbe = np.array([t.ton(p, n) for p, n in zip(P, N)]); art = np.zeros(len(P))
    def haut(k): # dicht unterteilt, jeder Punkt auf den nächsten Hautpunkt gezogen
        K = np.array(k); K = np.concatenate([K[:-1] + (K[1:] - K[:-1]) * q for q in (0, .25, .5, .75)]).reshape(4, -1, 3).transpose(1, 0, 2).reshape(-1, 3).tolist() + [K[-1].tolist()]; aus = []
        for p in K: d = np.linalg.norm(P - p, axis=1); i = np.argsort(d)[:6]; w = 1 / (d[i] + 1e-4); aus.append((P[i] * w[:, None]).sum(0) / w.sum())
        return aus
    t.adern = [haut(k) for k in t.adern]
    # Zusätze: Zotten, Hörner, Rinde, Blätter
    VP, VF, VC, VA, VIx, VG = [P], [T], [farbe], [art], [ix], [g]; basis = len(P); bpy.data.objects.remove(o)
    for z in t.zusatz:
        for p, f, c, a, wo in z(P, N, ix, g):
            p = np.array(p); VP.append(p); VF.append(np.array(f) + basis); VC.append(np.broadcast_to(np.array(c), (len(p), 3)) if np.ndim(c) == 1 else np.array(c)); VA.append(np.full(len(p), a)); VIx.append(np.repeat(np.array(wo[0])[None], len(p), 0)); VG.append(np.repeat(np.array(wo[1])[None], len(p), 0)); basis += len(p)
    P, T, C, A, ix, g = np.concatenate(VP), np.concatenate(VF), np.concatenate(VC), np.concatenate(VA), np.concatenate(VIx), np.concatenate(VG)
    # Haare: Kammrichtung und Länge je Hautpunkt; um Augen, Nase und Krallen herum bleibt es kurz
    t.haar = np.zeros((len(P), 4)); t.haar[:, 2] = -1; m = len(farbe)
    if t.fell:
        hart = P[m:][(A[m:] == HORN) | (A[m:] == AUGE)]; r = .05 * t.zuege; k = np.array([min(1., np.min(np.linalg.norm(hart - p, axis=1)) / r) if len(hart) else 1. for p in P[:m]]); L = np.array([t.fell(p, n) for p, n in zip(P[:m], N)]) * (k * k * (3 - 2 * k) * .9 + .1)
        K = np.array([t.kamm(p, n) for p, n in zip(P[:m], N)], float); t.haar[:m, :3] = K / np.linalg.norm(K, axis=1, keepdims=True); t.haar[:m, 3] = L
    me = bpy.data.meshes.new(t.name); me.from_pydata(nach_b(P).tolist(), [], T.tolist()); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(t.name, me); bpy.context.scene.collection.objects.link(o)
    for n, w in (('farbe', np.concatenate([C, np.ones((len(C), 1))], 1)), ('werte', np.stack([np.zeros(len(P)), A / 8, np.clip(P[:, 1] / 2, 0, 1), np.ones(len(P))], 1))): at = me.color_attributes.new(n, 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', w.astype(np.float32).ravel())
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.002, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT'); return o, ix, g

# ------------------------------------------------------------ Bausteine für Zusätze
def rahmen(d): d = d / (np.linalg.norm(d) + 1e-9); a = np.cross(d, V(0, 1, 0)) if abs(d[1]) < .95 else np.cross(d, V(1, 0, 0)); a /= np.linalg.norm(a); return a, np.cross(a, d)
def rohr(punkte, radien, n=5):
    K = [np.array(p, float) for p in punkte]; v, f = [], []
    for i, (p, r) in enumerate(zip(K, radien)):
        d = K[min(i + 1, len(K) - 1)] - K[max(i - 1, 0)]; a, b = rahmen(d); v += [p + (a * math.cos(w) + b * math.sin(w)) * r for w in np.arange(n) * 2 * math.pi / n]
    for i in range(len(K) - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; f += [(a, b, b + n), (a, b + n, a + n)]
    m = len(v); v += [K[0], K[-1]]
    for j in range(n): f += [(m, (j + 1) % n, j), (m + 1, m - n + j, m - n + (j + 1) % n)]
    return v, f
def richtig(v, f):
    """Außenseite nach außen (Vorzeichen des Rauminhalts), in Unity-Achsen umgekehrt wie in Blender"""
    v = np.array(v); f = np.array(f); m = v.mean(0); a, b, c = v[f[:, 0]] - m, v[f[:, 1]] - m, v[f[:, 2]] - m; return (v, f[:, ::-1]) if np.einsum('ij,ij->', a, np.cross(b, c)) > 0 else (v, f)
def zotte(p, n, zug, L, b, bogen=.35):
    """Eine Fellzotte: drei Stufen, flach, oben spitz. Liegt an und hebt die Spitze."""
    zug = zug - n * (zug @ n); zug /= np.linalg.norm(zug) + 1e-9; q = np.cross(n, zug); a = p - n * b * .4; v = []
    for s, w in ((0, .7), (.45, .9)): m = a + zug * L * s + n * (L * bogen * s * 1.1 + b * (.35 if s else -.45)); v += [m - q * b * w, m + n * b * .45 * w, m + q * b * w]
    v.append(a + zug * L + n * L * bogen * .75); return v, [(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4), (3, 4, 6), (4, 5, 6), (2, 0, 3), (2, 3, 5), (5, 3, 6)]
def zotten(anzahl, wo, zug, lang, breit, ton, saat=3, bogen=.35, art=FELL):
    def f(P, N, ix, g):
        r = random.Random(saat); w = np.array([max(0., wo(p, n)) for p, n in zip(P, N)]); w = w / w.sum(); w = np.cumsum(w)
        for _ in range(anzahl):
            i = min(len(P) - 1, int(np.searchsorted(w, r.random()))); p, n = P[i], N[i]; z = np.array(zug(p, n), float) + V(r.uniform(-.25, .25), r.uniform(-.25, .25), r.uniform(-.2, .2)); L = lang(p) * r.uniform(.7, 1.3); v, fa = richtig(*zotte(p, n, z, L, breit * r.uniform(.75, 1.25), bogen)); c = np.clip(np.array(ton(p, n)) * r.uniform(.78, 1.18), 0, 1); yield v, fa, np.array([c * .62] * 3 + [c * .95] * 3 + [np.clip(c * 1.35, 0, 1)]), art, (ix[i], g[i])
    return f
def an(t, bone): i = [t.nr[bone], 0, 0, 0]; return (i, [1, 0, 0, 0])
def fest(t, bone, v, f, c, art): v, f = richtig(v, f); return (v, f, c, art, an(t, bone))
def kugel(m, r, n=8):
    m = np.array(m); r = np.broadcast_to(np.array(r, float), 3); v = [m + V(0, r[1], 0)]; f = []
    for i in range(1, n // 2): h = math.pi * i / (n // 2); v += [m + r * V(math.sin(h) * math.cos(w), math.cos(h), math.sin(h) * math.sin(w)) for w in np.arange(n) * 2 * math.pi / n]
    v.append(m - V(0, r[1], 0)); k = n // 2 - 1
    for j in range(n): f.append((0, 1 + j, 1 + (j + 1) % n)); f.append((len(v) - 1, 1 + (k - 1) * n + (j + 1) % n, 1 + (k - 1) * n + j))
    for i in range(k - 1):
        for j in range(n): a, b = 1 + i * n + j, 1 + i * n + (j + 1) % n; f += [(a, a + n, b + n), (a, b + n, b)]
    return v, f
def augen(t, bone, m, r, c):
    def f(*_):
        x = np.linspace(.0, .4, 400); d, _ = t.feld(np.stack([x, np.full(400, m[1]), np.full(400, m[2])], 1)); innen = x[d < 0]; x0 = innen.max() - r * .35 if len(innen) else m[0]
        for s in (1, -1): yield fest(t, bone, *kugel((x0 * s, m[1], m[2]), r), c, AUGE)
    return f
def krallen(t, bones, orte, L, r, c=(.10, .08, .07)):
    def f(*_):
        for b, (x, y, z) in zip(bones, orte):
            for d in (-1, 0, 1): a = V(x + d * r * 2.4, y, z); yield fest(t, b, *rohr([a, a + V(0, .1 * L, .55 * L), a + V(0, -.45 * L, L)], [r, r * .75, r * .1], 5), c, HORN)
    return f
def blatt(p, d, n, L, b):
    d = d / np.linalg.norm(d); q = np.cross(d, n); q /= np.linalg.norm(q) + 1e-9; n = np.cross(q, d); a = [p, p + d * L * .4 + q * b + n * b * .3, p + d * L * .4 - q * b + n * b * .3, p + d * L * .45, p + d * L - n * b * .4]; v = a + [x - n * .002 for x in a]; f = [(0, 1, 3), (0, 3, 2), (1, 4, 3), (3, 4, 2)]; return v, f + [(x + 5, z + 5, y + 5) for x, y, z in f]
def mische(a, b, t): t = min(1, max(0, t)); return tuple(x + (y - x) * t for x, y in zip(a, b))
def stufe(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def ranke(kurve, zweige):
    """Blattader: ein Hauptzug und schräge Seitenadern, die nach hinten laufen"""
    K = [np.array(p, float) for p in kurve]; aus = [K]
    for i in range(1, len(K)):
        for s in (1, -1): d = K[i] - K[i - 1]; L = np.linalg.norm(d); d = d / L; hoch = V(0, 1, 0) - d * d[1]; aus.append([K[i - 1] + d * L * .4, K[i - 1] + d * L * .4 + (d * .8 + hoch * s) * zweige * (1 - .5 * i / len(K))])
    return aus
def spiegeln(kurven): return kurven + [[V(-p[0], p[1], p[2]) for p in map(np.array, k)] for k in kurven]

# ------------------------------------------------------------ Die vier großen Gestalten
def Baer():
    t = Tier('Baer', .022, 8200); t.k('Becken', (0, .98, -.55), (0, 1.0, -.1)); t.k('Brust', (0, 1.02, -.08), (0, 1.1, .5), 'Becken'); t.k('Hals', (0, 1.08, .50), (0, 1.12, .82), 'Brust'); t.k('Kopf', (0, 1.10, .84), (0, 1.0, 1.3), 'Hals'); t.k('Kiefer', (0, 1.01, .96), (0, .93, 1.24), 'Kopf'); t.k('Schwanz', (0, 1.02, -.86), (0, .92, -.98), 'Becken')
    t.bein(True, .27, (.98, .42), (.60, .36), (.20, .42), (0, .47), (.21, .135, .10, .105), .09, .13, -.03); t.bein(False, .25, (.88, -.58), (.56, -.44), (.22, -.66), (0, -.60), (.25, .15, .095, .10), .10, .15, -.04)
    t.c('Becken', (0, .94, -.62), .37, (0, .93, -.25), .41, .12, .92); t.c('Becken', (0, .84, -.30), .36, (0, .84, .05), .37, .12, .95); t.c('Brust', (0, .96, .0), .41, (0, .98, .38), .39, .14, .92); t.c('Brust', (0, 1.22, .22), .22, (0, 1.20, .48), .20, .16, 1.0); t.c('Brust', (0, .80, .30), .30, (0, .86, .52), .27, .12)
    t.c('Hals', (0, 1.08, .50), .29, (0, 1.10, .82), .225, .14); t.c('Hals', (0, .95, .56), .20, (0, .98, .80), .15, .12); t.c('Kopf', (0, 1.13, .88), .195, (0, 1.12, 1.0), .175, .08, 1.05); t.c('Kopf', (0, 1.05, 1.02), .115, (0, 1.015, 1.24), .078, .07, 1.0); t.c('Kopf', (.10, 1.06, .93), .10, (.09, 1.04, 1.0), .08, .06, spiegel=True); t.c('Kiefer', (0, .97, .98), .075, (0, .955, 1.20), .05, .025, 1.1)
    t.c('Kopf', (.150, 1.285, .86), .066, (.168, 1.345, .855), .052, .03, spiegel=True); t.c('Schwanz', (0, 1.0, -.90), .09, (0, .93, -1.0), .06, .06)
    braun, dunkel, hell, moos = (.155, .098, .060), (.060, .042, .032), (.30, .20, .115), (.16, .23, .07)
    def ton(p, n): c = mische(dunkel, braun, stufe(.15, .9, p[1])); c = mische(c, hell, stufe(.98, 1.2, p[2]) * .7); r = stufe(.55, .92, n[1]) * stufe(.15, .75, math.sin(p[2] * 13 + 1) * math.cos(p[0] * 15) * .6 + .4 * math.sin(p[2] * 31 + p[0] * 22)) * (1 - stufe(.45, .65, p[2])); c = mische(c, moos, r * .7); return mische(c, (.03, .025, .025), stufe(1.265, 1.30, p[2]))
    t.ton = ton; zug = lambda p, n: (0, -.55 - (.5 if p[1] < .7 else 0), -1) if p[1] > .45 else (0, -1, -.15)
    t.kamm = zug
    def fell(p, n):
        L = mische((.090,), (.125,), stufe(.25, .55, p[2]))[0] + .035 * stufe(.85, .60, p[1]) * (abs(p[2]) < .5); L = L + (.050 - L) * stufe(.62, .42, p[1]); L = L + (.022 - L) * stufe(.22, .08, p[1]); L = L + (.050 - L) * stufe(.80, .92, p[2]); L = L + (.014 - L) * stufe(.98, 1.16, p[2]); return .028 if p[1] > 1.27 and p[2] > .8 else L
    t.fell = fell
    t.zusatz.append(augen(t, 'Kopf', (.098, 1.145, 1.035), .021, (.95, .75, .25))); t.zusatz.append(krallen(t, ['VR3', 'VL3', 'HR3', 'HL3'], [(.27, .07, .66), (-.27, .07, .66), (.25, .06, -.40), (-.25, .06, -.40)], .10, .013)); t.zusatz.append(lambda *_: [fest(t, 'Kopf', *kugel((0, 1.045, 1.315), (.04, .028, .025)), (.02, .018, .018), HORN)])
    t.adern = spiegeln(ranke([(.36, 1.02, .52), (.40, .96, .3), (.405, .9, .05), (.40, .9, -.25), (.36, .92, -.55), (.24, .95, -.86)], .17) + ranke([(.36, .85, .42), (.37, .65, .38), (.36, .42, .40), (.34, .2, .46)], .07) + ranke([(.13, 1.27, .96), (.185, 1.18, .9), (.24, 1.12, .75), (.32, 1.08, .55)], .06)); t.glut = (.62, .95, .30); return t

def Keiler():
    t = Tier('Keiler', .018, 7800); t.k('Becken', (0, .72, -.42), (0, .76, -.05)); t.k('Brust', (0, .78, -.05), (0, .82, .35), 'Becken'); t.k('Hals', (0, .78, .36), (0, .74, .58), 'Brust'); t.k('Kopf', (0, .74, .58), (0, .52, 1.06), 'Hals'); t.k('Kiefer', (0, .58, .70), (0, .47, .98), 'Kopf'); t.k('Schwanz', (0, .80, -.66), (0, .50, -.74), 'Becken')
    t.bein(True, .17, (.68, .30), (.42, .24), (.17, .29), (0, .31), (.165, .082, .046, .045), .07, .05, -.02); t.bein(False, .155, (.64, -.44), (.42, -.32), (.21, -.49), (0, -.45), (.175, .088, .046, .043), .07, .05, -.02)
    t.c('Becken', (0, .70, -.47), .235, (0, .70, -.15), .29, .10, .86); t.c('Brust', (0, .72, -.05), .32, (0, .74, .25), .33, .12, .84); t.c('Brust', (0, .96, .10), .14, (0, .95, .32), .13, .14, .8); t.c('Brust', (0, .58, .10), .22, (0, .60, .34), .21, .10, .9)
    t.c('Hals', (0, .77, .34), .27, (0, .72, .58), .21, .12, .86); t.c('Kopf', (0, .72, .60), .185, (0, .62, .80), .125, .08, .88); t.c('Kopf', (0, .63, .78), .11, (0, .53, 1.06), .062, .06, .95); t.c('Kopf', (0, .535, 1.05), .062, (0, .525, 1.09), .060, .02, 1.05); t.c('Kiefer', (0, .57, .74), .085, (0, .485, .99), .036, .03, .95)
    t.c('Kopf', (.115, .86, .60), .045, (.165, .99, .575), .018, .03, spiegel=True); t.c('Schwanz', (0, .80, -.67), .026, (0, .55, -.75), .014, .02)
    grund, dunkel, hell = (.115, .085, .066), (.045, .036, .032), (.24, .185, .135)
    def ton(p, n): c = mische(dunkel, grund, stufe(.15, .7, p[1])); c = mische(c, hell, stufe(.7, 1.0, p[2]) * .75); return mische(c, (.14, .075, .065), stufe(1.075, 1.10, p[2]))
    t.ton = ton; t.kamm = lambda p, n: (0, -.6, -1) if p[1] > .4 else (0, -1, 0); t.fell = lambda p, n: (.012 if p[2] > .86 else .024 if p[2] > .62 else .050 + .055 * stufe(.6, .95, n[1]) * stufe(-.6, .1, p[2])) * (1 if p[1] > .42 else mische((.35,), (1,), stufe(.12, .42, p[1]))[0])
    def reisig(P, N, ix, g):
        r = random.Random(4)
        for i_ in range(120):
            z = r.uniform(-.55, .66); x = r.gauss(0, .045); d = (P[:, 0] - x) ** 2 + (P[:, 2] - z) ** 2 - .05 * P[:, 1]; i = int(np.argmin(d)); p = P[i]; L = (.13 + .20 * math.exp(-((z - .25) / .3) ** 2)) * r.uniform(.7, 1.25); hin = V(x * 3 + r.gauss(0, .25), 1, -.55 + r.gauss(0, .2)); hin /= np.linalg.norm(hin); a = p - hin * .03; m = a + hin * L * .55 + V(0, 0, -.02); e = m + (hin + V(0, -.12, -.35)) * L * .45; c = mische((.13, .085, .055), (.34, .24, .15), r.random()); yield (*richtig(*rohr([a, m, e], [.0085, .006, .0015], 4)), c, RINDE, (ix[i], g[i]))
            if r.random() < .55: s = m + (V(r.choice((-1, 1)) * .8, .5, -.4)) * L * .28; yield (*richtig(*rohr([m, s], [.005, .001], 3)), c, RINDE, (ix[i], g[i]))
            if r.random() < .16: yield (*blatt(e, V(r.gauss(0, 1), .4, -1), V(0, 1, .2), .075, .021), mische((.28, .34, .08), (.42, .24, .06), r.random()), BLATT, (ix[i], g[i]))
    t.zusatz.append(reisig)
    def hauer(*_):
        for s in (1, -1): yield fest(t, 'Kiefer', *rohr([(s * .055, .53, .90), (s * .105, .55, .95), (s * .125, .63, .98), (s * .105, .71, .955)], [.020, .019, .014, .002], 6), (.80, .72, .56), HORN); yield fest(t, 'Kopf', *rohr([(s * .06, .56, .93), (s * .10, .585, .955), (s * .10, .63, .955)], [.014, .012, .003], 5), (.76, .68, .52), HORN)
        for b, x, z in (('VR3', .17, .34), ('VL3', -.17, .34), ('HR3', .155, -.42), ('HL3', -.155, -.42)):
            for d in (-1, 1): yield fest(t, b, *rohr([(x + d * .02, .075, z - .02), (x + d * .023, .03, z + .02), (x + d * .02, .004, z + .055)], [.024, .026, .010], 6), (.045, .035, .03), HORN)
        yield fest(t, 'Kopf', *kugel((.022, .53, 1.145), .010, 6), (.02, .01, .01), HORN); yield fest(t, 'Kopf', *kugel((-.022, .53, 1.145), .010, 6), (.02, .01, .01), HORN)
    t.zusatz.append(hauer); t.zusatz.append(augen(t, 'Kopf', (.098, .705, .755), .015, (1., .62, .18))); t.adern = spiegeln(ranke([(.25, .85, .36), (.275, .78, .15), (.27, .72, -.1), (.22, .74, -.4), (.10, .82, -.66)], .12) + ranke([(.27, .66, .30), (.25, .48, .24), (.22, .3, .27)], .05) + ranke([(.08, .68, .9), (.12, .74, .74), (.17, .80, .58)], .04)); t.glut = (1., .62, .22); return t

def Wolf():
    t = Tier('Wolf', .016, 7600); t.k('Becken', (0, .80, -.42), (0, .82, -.05)); t.k('Brust', (0, .82, -.05), (0, .84, .30), 'Becken'); t.k('Hals', (0, .87, .32), (0, 1.04, .56), 'Brust'); t.k('Kopf', (0, 1.06, .57), (0, .98, .94), 'Hals'); t.k('Kiefer', (0, .99, .65), (0, .93, .87), 'Kopf'); t.k('Schwanz', (0, .82, -.60), (0, .60, -.82), 'Becken'); t.k('Schwanz2', (0, .60, -.82), (0, .36, -.95), 'Schwanz')
    t.bein(True, .125, (.76, .27), (.53, .19), (.21, .23), (0, .26), (.115, .062, .038, .040), .06, .07, -.01); t.bein(False, .115, (.74, -.42), (.50, -.31), (.25, -.53), (0, -.47), (.135, .068, .034, .038), .06, .07, -.01)
    t.c('Becken', (0, .78, -.46), .155, (0, .77, -.15), .165, .08, .84); t.c('Brust', (0, .75, -.05), .20, (0, .76, .24), .215, .10, .80); t.c('Brust', (0, .64, .12), .13, (0, .68, .30), .13, .08, .85); t.c('Brust', (0, .90, .10), .10, (0, .92, .26), .11, .09)
    t.c('Hals', (0, .85, .28), .175, (0, 1.03, .54), .120, .10, .92); t.c('Kopf', (0, 1.055, .58), .108, (0, 1.04, .68), .092, .05, 1.0); t.c('Kopf', (0, 1.00, .68), .060, (0, .965, .90), .034, .045, .95); t.c('Kiefer', (0, .965, .68), .040, (0, .938, .87), .022, .014, .95); t.c('Kopf', (.055, 1.01, .60), .06, (.05, 1.0, .66), .045, .04, spiegel=True)
    t.c('Kopf', (.062, 1.14, .565), .036, (.082, 1.255, .55), .010, .02, spiegel=True); t.c('Schwanz', (0, .81, -.60), .055, (0, .62, -.80), .075, .05); t.c('Schwanz2', (0, .62, -.80), .078, (0, .38, -.94), .030, .04)
    grau, dunkel, hell, schilf = (.170, .175, .185), (.050, .054, .064), (.37, .36, .335), (.27, .25, .17)
    def ton(p, n): c = mische(hell, grau, stufe(.45, .75, p[1]) if p[2] < .5 else stufe(.90, 1.03, p[1])); c = mische(c, dunkel, stufe(.55, .95, n[1]) * (p[1] > .75) * .85); c = mische(c, dunkel, stufe(.45, .05, p[1]) * .55); c = mische(c, schilf, .30 * (math.sin(p[2] * 17 + p[1] * 9) > .2)); return mische(c, (.02, .02, .025), stufe(.915, .93, p[2]))
    t.ton = ton; t.kamm = lambda p, n: (0, -1, -.45) if p[2] < -.58 and p[1] > .3 else (0, -.7, -1) if p[2] > .1 and p[1] > .5 else (0, -.45, -1) if p[1] > .5 else (0, -1, -.1)
    def fell(p, n):
        L = .055 + .075 * stufe(.02, .22, p[2]) * stufe(.55, .66, p[1]) + .025 * stufe(.5, .9, n[1]); L = L + (.024 - L) * stufe(.58, .44, p[1]); L = L + (.012 - L) * stufe(.22, .08, p[1]) * (p[2] > -.7); L = L + (.030 - L) * stufe(.52, .62, p[2]); L = L + (.007 - L) * stufe(.66, .80, p[2]); return .085 if p[2] < -.62 and abs(p[0]) < .10 and p[1] > .33 else .014 if p[1] > 1.13 and p[2] > .5 else L
    t.fell = fell; t.zusatz.append(augen(t, 'Kopf', (.060, 1.055, .752), .0135, (.55, .90, 1.))); t.zusatz.append(krallen(t, ['VR3', 'VL3', 'HR3', 'HL3'], [(.125, .028, .345), (-.125, .028, .345), (.115, .028, -.385), (-.115, .028, -.385)], .035, .006))
    def zaehne(*_):
        yield fest(t, 'Kopf', *kugel((0, .985, .932), (.021, .017, .015), 6), (.02, .02, .02), HORN)
        for s in (1, -1): yield fest(t, 'Kopf', *rohr([(s * .024, .955, .875), (s * .025, .922, .882)], [.007, .001], 4), (.85, .82, .72), HORN); yield fest(t, 'Kiefer', *rohr([(s * .017, .945, .86), (s * .019, .972, .872)], [.006, .001], 4), (.85, .82, .72), HORN)
    t.zusatz.append(zaehne); t.adern = spiegeln(ranke([(.155, .90, .30), (.175, .82, .12), (.155, .78, -.12), (.15, .80, -.36), (.08, .84, -.58)], .09) + ranke([(.135, .70, .26), (.16, .54, .19), (.15, .34, .22)], .035) + ranke([(.05, 1.10, .74), (.095, 1.08, .62), (.13, 1.0, .48)], .03)); t.glut = (.42, .82, 1.); return t

def Hirsch():
    t = Tier('Hirsch', .017, 7400); t.k('Becken', (0, 1.16, -.50), (0, 1.18, -.05)); t.k('Brust', (0, 1.18, -.05), (0, 1.20, .35), 'Becken'); t.k('Hals', (0, 1.22, .36), (0, 1.66, .66), 'Brust'); t.k('Kopf', (0, 1.68, .67), (0, 1.54, 1.04), 'Hals'); t.k('Kiefer', (0, 1.60, .76), (0, 1.50, .98), 'Kopf'); t.k('Schwanz', (0, 1.20, -.72), (0, 1.02, -.80), 'Becken')
    t.bein(True, .15, (1.08, .32), (.78, .24), (.40, .30), (0, .32), (.135, .068, .036, .034), .07, None, -.02); t.bein(False, .14, (1.08, -.52), (.76, -.40), (.46, -.64), (0, -.56), (.175, .082, .036, .034), .08, None, -.02)
    t.c('Becken', (0, 1.13, -.55), .205, (0, 1.12, -.18), .215, .10, .84); t.c('Brust', (0, 1.08, -.08), .235, (0, 1.10, .28), .235, .11, .78); t.c('Brust', (0, 1.0, .22), .15, (0, 1.06, .40), .14, .09, .8); t.c('Hals', (0, 1.18, .32), .175, (0, 1.45, .54), .118, .11, .82); t.c('Hals', (0, 1.45, .54), .115, (0, 1.67, .66), .092, .06, .88)
    t.c('Kopf', (0, 1.675, .68), .092, (0, 1.65, .78), .076, .05, .95); t.c('Kopf', (0, 1.64, .78), .062, (0, 1.545, 1.03), .037, .04, .92); t.c('Kiefer', (0, 1.60, .78), .042, (0, 1.525, .99), .024, .016, .9); t.c('Kopf', (.085, 1.70, .64), .030, (.215, 1.725, .60), .014, .02, spiegel=True); t.c('Schwanz', (0, 1.19, -.73), .045, (0, 1.05, -.79), .025, .03)
    rot, dunkel, hell = (.30, .175, .092), (.095, .062, .044), (.60, .50, .38)
    def ton(p, n): c = mische(hell, rot, stufe(.92, 1.06, p[1]) if p[2] < .45 else 1); c = mische(c, dunkel, stufe(.80, .35, p[1])); c = mische(c, dunkel, .75 * stufe(.30, .5, p[2]) * stufe(1.60, 1.38, p[1]) * stufe(.95, 1.1, p[1])); c = mische(c, hell, stufe(-.70, -.76, p[2]) * .9); f = math.sin(p[2] * 21) * math.sin(p[1] * 27 + p[2] * 9); c = mische(c, hell, .55 * stufe(.72, .86, f) * (p[1] > 1.1) * (p[2] < .3)); return mische(c, (.03, .025, .025), stufe(1.045, 1.06, p[2]))
    t.ton = ton; t.kamm = lambda p, n: (0, -1, -.35) if p[2] > .28 and p[1] > .98 else (0, -.35, -1) if p[1] > .95 else (0, -1, -.05); t.fell = lambda p, n: .010 if p[2] > .70 or p[1] > 1.68 else .085 if p[2] < -.70 else .028 + .072 * stufe(.26, .42, p[2]) * stufe(1.0, 1.1, p[1]) * stufe(1.68, 1.45, p[1]) * stufe(.3, -.4, n[1] - .2) if p[1] > .9 else .012
    def geweih(*_):
        r = random.Random(8); holz, spitze = (.62, .50, .34), (.82, .74, .58)
        for s in (1, -1):
            q = lambda x, y, z: V(s * x, y, z); haupt = [q(.045, 1.75, .66), q(.11, 1.86, .60), q(.24, 2.00, .52), q(.33, 2.17, .50), q(.34, 2.34, .56), q(.29, 2.48, .64)]; yield fest(t, 'Kopf', *rohr(haupt, [.030, .026, .023, .019, .014, .004], 7), holz, RINDE)
            enden = [(1, q(.13, 1.92, .80), q(.12, 2.02, .90)), (2, q(.30, 2.03, .68), q(.31, 2.13, .78)), (3, q(.44, 2.24, .46), q(.50, 2.36, .47)), (4, q(.42, 2.44, .52), q(.46, 2.55, .56)), (4, q(.28, 2.42, .46), q(.27, 2.55, .42)), (1, q(.09, 1.84, .76), q(.085, 1.90, .86))]
            for i, m, e in enden: yield fest(t, 'Kopf', *rohr([haupt[i], m, e], [.017, .013, .003], 6), mische(holz, spitze, .4), RINDE)
            for a, b in list(zip(haupt[1:], haupt[2:])) + [(m, e) for _, m, e in enden]:
                for _ in range(3): p = a + (b - a) * r.random(); d = V(r.gauss(0, 1), r.uniform(.0, 1), r.gauss(0, 1)); yield fest(t, 'Kopf', *blatt(p, d, V(r.gauss(0, .5), 1, r.gauss(0, .5)), r.uniform(.07, .11), r.uniform(.018, .027)), mische((.34, .52, .13), (.58, .66, .22), r.random()), BLATT)
        for b, x, z in (('VR3', .15, .32), ('VL3', -.15, .32), ('HR3', .14, -.56), ('HL3', -.14, -.56)):
            for d in (-1, 1): yield fest(t, b, *rohr([(x + d * .016, .095, z - .015), (x + d * .020, .04, z + .02), (x + d * .017, .003, z + .065)], [.026, .026, .010], 6), (.035, .03, .03), HORN)
        yield fest(t, 'Kopf', *kugel((0, 1.555, 1.062), (.026, .02, .015), 6), (.02, .02, .02), HORN)
    t.zusatz.append(geweih); t.zusatz.append(augen(t, 'Kopf', (.066, 1.665, .815), .016, (1., .90, .55))); t.adern = spiegeln(ranke([(.17, 1.26, .34), (.185, 1.18, .12), (.175, 1.14, -.14), (.18, 1.16, -.42), (.10, 1.22, -.70)], .11) + ranke([(.16, 1.04, .32), (.17, .80, .24), (.16, .55, .28)], .04) + ranke([(.06, 1.72, .72), (.10, 1.55, .58), (.13, 1.36, .44)], .045)); t.glut = (1., .88, .48); return t

# ------------------------------------------------------------ Die Helfer: kleiner, einfacher, gleiche Machart
def klein(name, L, H, R, kopf, schnauze, ohr, schwanz, ton, voxel, dreiecke, auge, zot, hals=(.6, .8), glut=(1, .9, .5), bild=512, bein=.30, breit=.95):
    """L Rumpflänge, H Schulterhöhe, R Rumpfdicke; kopf Halbmesser, schnauze (Länge, Dicke), ohr (Höhe, Dicke, Spitze), schwanz (Länge, dick, dünn, Senkung)"""
    t = Tier(name, voxel, dreiecke, bild); t.zuege = max(.35, L); v, h = L * .42, -L * .42; ky, kz = H + R * hals[0], v + R * hals[1] + kopf; t.k('Becken', (0, H, h), (0, H, 0)); t.k('Brust', (0, H, 0), (0, H, v), 'Becken'); t.k('Hals', (0, H + R * .1, v), (0, ky, kz - kopf), 'Brust'); t.k('Kopf', (0, ky, kz - kopf * .8), (0, ky - kopf * .3, kz + schnauze[0]), 'Hals'); t.k('Kiefer', (0, ky - kopf * .45, kz), (0, ky - kopf * .55, kz + schnauze[0] * .9), 'Kopf')
    sl, sd, se, ss = schwanz; a, m, e = (0, H + R * .2, h - R * .6), (0, H - ss * .4, h - R * .6 - sl * .5), (0, H - ss, h - R * .6 - sl); t.k('Schwanz', a, m, 'Becken'); t.k('Schwanz2', m, e, 'Schwanz'); b = bein * R; x = R * .58
    t.bein(True, x, (H - R * .15, v * .85), (H * .55, v * .70), (H * .22, v * .84), (0, v * .92), (R * .55, b * 1.15, b * .82, b * .85), R * .4, b * 1.7); t.bein(False, x * .95, (H - R * .15, h * .9), (H * .55, h * .62), (H * .27, h * 1.12), (0, h * .98), (R * .62, b * 1.25, b * .78, b * .82), R * .4, b * 1.8)
    t.c('Becken', (0, H, h), R * .92, (0, H * 1.02, 0), R, R * .5, breit); t.c('Brust', (0, H * 1.02, 0), R, (0, H, v), R * .95, R * .5, breit); t.c('Hals', (0, H + R * .1, v), R * .8, (0, ky, kz - kopf * .5), kopf * .86, R * .5); t.c('Kopf', (0, ky, kz - kopf * .3), kopf, (0, ky - kopf * .1, kz + kopf * .15), kopf * .88, kopf * .4, 1.04); t.c('Kopf', (0, ky - kopf * .2, kz + kopf * .3), schnauze[1] * 1.45, (0, ky - kopf * .35, kz + kopf * .4 + schnauze[0]), schnauze[1], kopf * .5); t.c('Kiefer', (0, ky - kopf * .55, kz + kopf * .3), schnauze[1] * .9, (0, ky - kopf * .55, kz + kopf * .35 + schnauze[0] * .85), schnauze[1] * .62, kopf * .12)
    if ohr: t.c('Kopf', (kopf * .62, ky + kopf * .62, kz - kopf * .35), ohr[1], (kopf * .85, ky + kopf * .62 + ohr[0], kz - kopf * .42), ohr[2], kopf * .2, spiegel=True)
    t.c('Schwanz', a, sd * .8, m, sd, R * .3); t.c('Schwanz2', m, sd, e, se, sd * .4); m_ = dict(L=L, H=H, R=R, ky=ky, kz=kz, kopf=kopf, h=h, v=v); t.ton = lambda p, n: ton(p, n, m_)
    lang = zot[1] * .62; t.kamm = lambda p, n: (0, -ss * .8, -sl) if p[2] < h - R * .8 else (0, -.4, -1) if p[1] > H * .5 else (0, -1, 0); t.fell = lambda p, n: lang * 1.25 if p[2] < h - R * .8 and abs(p[0]) < sd * 1.6 and p[1] > H * .3 else lang * .22 if p[2] > kz - kopf * .2 or p[1] > ky + kopf * .75 else lang * .35 if p[1] < H * .5 else lang
    t.zusatz.append(augen(t, 'Kopf', (0, ky + kopf * .12, kz + kopf * .42), kopf * .135, auge)); t.zusatz.append(lambda *_: [fest(t, 'Kopf', *kugel((0, ky - kopf * .28, kz + kopf * .4 + schnauze[0] + schnauze[1] * .85), schnauze[1] * .42, 6), (.02, .018, .018), HORN)]); t.glut = glut; t.adern = spiegeln(ranke([(R * .8, H + R * .4, v), (R, H + R * .3, 0), (R * .8, H + R * .3, h)], R * .45)); t.m = m_; return t
def Dachs():
    def ton(p, n, m):
        c = mische((.05, .045, .045), (.33, .32, .31), stufe(m['H'] * .85, m['H'] * 1.15, p[1]))
        if p[2] > m['v'] + m['R'] * .35 and p[1] > m['ky'] - m['kopf'] * .7: a = abs(p[0]) / m['kopf']; c = mische((.72, .70, .64), (.03, .03, .035), stufe(.22, .34, a) * (1 - stufe(.82, .95, a)))
        return c
    t = klein('Dachs', .62, .27, .165, .098, (.10, .034), (.018, .026, .022), (.13, .045, .02, .06), ton, .0105, 3600, (.9, .8, .6), (260, .075, .012), (-.05, .7), (.95, .75, .4), bein=.27, breit=1.12); return t
def Otter():
    ton = lambda p, n, m: mische((.38, .29, .20), (.135, .082, .050), stufe(m['H'] - m['R'] * .4, m['H'] + m['R'] * .2, p[1])); return klein('Otter', .66, .19, .105, .078, (.045, .036), (.008, .016, .014), (.46, .050, .014, .10), ton, .0088, 3200, (.6, .9, 1), (150, .035, .008), (.35, .6), (.45, .85, 1.), bein=.30)
def Fuchs():
    def ton(p, n, m): c = mische((.70, .64, .55), (.52, .20, .055), stufe(m['H'] - m['R'] * .5, m['H'], p[1]) if p[2] < m['v'] + m['R'] else stufe(m['ky'] - m['kopf'] * .5, m['ky'] - m['kopf'] * .1, p[1])); c = mische(c, (.045, .035, .035), stufe(m['H'] * .62, m['H'] * .35, p[1]) * (p[2] > m['h'] - m['R'])); c = mische(c, (.05, .04, .04), stufe(m['ky'] + m['kopf'] * 1.15, m['ky'] + m['kopf'] * 1.5, p[1])); return mische(c, (.80, .76, .68), stufe(m['h'] - m['R'] * .6 - .32, m['h'] - m['R'] * .6 - .38, p[2]))
    return klein('Fuchs', .50, .36, .098, .072, (.10, .020), (.085, .030, .006), (.44, .066, .018, .18), ton, .0088, 3400, (1, .75, .25), (260, .065, .009), (.95, .95), (1., .62, .22), bein=.27)
def Luchs():
    def ton(p, n, m): c = mische((.62, .56, .46), (.36, .255, .155), stufe(m['H'] - m['R'] * .5, m['H'], p[1])); f = math.sin(p[2] * 47 + p[0] * 13) * math.sin(p[1] * 53 + p[2] * 11); c = mische(c, (.09, .06, .045), stufe(.45, .68, f) * .8); c = mische(c, (.03, .025, .025), stufe(m['h'] - m['R'] * .6 - .10, m['h'] - m['R'] * .6 - .13, p[2])); return mische(c, (.03, .025, .025), stufe(m['ky'] + m['kopf'] * 1.35, m['ky'] + m['kopf'] * 1.6, p[1]))
    t = klein('Luchs', .66, .52, .135, .105, (.035, .044), (.10, .036, .005), (.16, .036, .034, .05), ton, .0115, 3600, (.85, 1, .45), (240, .055, .011), (.75, .8), (.8, 1., .45), bein=.33); ky, kz, k = t.m['ky'], t.m['kz'], .105
    def pinsel(*_):
        for s in (1, -1):
            yield fest(t, 'Kopf', *rohr([(s * k * .84, ky + k * .62 + .09, kz - k * .42), (s * k * .95, ky + k * .62 + .165, kz - k * .52)], [.007, .001], 4), (.03, .025, .025), HORN)
            for d in range(5): yield fest(t, 'Kopf', *zotte(V(s * k * .85, ky - k * (.1 + .16 * d), kz - k * .15), V(s, 0, .2), V(s * .4, -1, -.3), .10, .014, .2), (.60, .55, .46), FELL)
    t.zusatz.append(pinsel); return t
def Igel():
    t = Tier('Igel', .0062, 1800, 512); t.zuege = .3; t.k('Becken', (0, .10, -.08), (0, .10, 0)); t.k('Brust', (0, .10, 0), (0, .10, .08), 'Becken'); t.k('Hals', (0, .09, .08), (0, .085, .12), 'Brust'); t.k('Kopf', (0, .085, .12), (0, .06, .21), 'Hals'); t.bein(True, .055, (.07, .07), (.05, .06), (.025, .07), (0, .075), (.03, .018, .013, .013), .02, .02); t.bein(False, .055, (.07, -.07), (.05, -.05), (.028, -.08), (0, -.07), (.03, .018, .013, .013), .02, .02)
    t.c('Becken', (0, .10, -.07), .088, (0, .105, 0), .098, .04, 1.05); t.c('Brust', (0, .105, 0), .098, (0, .095, .07), .082, .04, 1.05); t.c('Kopf', (0, .085, .11), .055, (0, .062, .19), .016, .03); t.c('Kopf', (.032, .125, .125), .014, (.036, .135, .125), .012, .01, spiegel=True); t.ton = lambda p, n: mische((.36, .27, .18), (.10, .07, .05), stufe(.09, .13, p[1]) * (p[2] < .11)); t.glut = (1, .8, .4)
    def stacheln(P, N, ix, g):
        r = random.Random(2); w = [i for i in range(len(P)) if P[i][1] > .075 and P[i][2] < .10 and (P[i][2] < .06 or P[i][1] > .12)]
        for i in r.choices(w, k=300): d = N[i] + V(r.gauss(0, .22), r.gauss(0, .2), -.45 + r.gauss(0, .2)); d /= np.linalg.norm(d); L = r.uniform(.045, .07); v, f = richtig(*rohr([P[i] - d * .008, P[i] + d * L * .6, P[i] + d * L], [.0036, .003, .0004], 3)); yield v, f, np.array([(.10, .065, .045)] * 3 + [(.62, .50, .33)] * 3 + [(.12, .08, .05)] * (len(v) - 6)), HORN, (ix[i], g[i])
    t.zusatz.append(stacheln); t.zusatz.append(augen(t, 'Kopf', (0, .092, .155), .0075, (.5, .4, .3))); t.zusatz.append(lambda *_: [fest(t, 'Kopf', *kugel((0, .061, .208), .009, 6), (.02, .015, .015), HORN)]); return t
def Natter():
    t = Tier('Natter', .0072, 2200, 512); t.zuege = .4; n = 12; L = 1.05; z = lambda i: L * (.5 - i / n); r = lambda i: .010 + .021 * math.sin(math.pi * min(1, (n - i) / n * .78 + .06)); t.k('Kopf', (0, .034, z(0)), (0, .034, z(0) + .07))
    for i in range(n): t.k(f'G{i}', (0, .03, z(i)), (0, .03, z(i + 1)), 'Kopf' if i == 0 else f'G{i - 1}'); t.c(f'G{i}', (0, r(i), z(i)), r(i), (0, r(i + 1), z(i + 1)), r(i + 1), .01)
    t.c('Kopf', (0, .034, z(0)), .026, (0, .031, z(0) + .055), .015, .012, 1.15); t.ton = lambda p, n: mische(mische((.55, .54, .40), (.115, .155, .085), stufe(-.2, .25, n[1])), (.85, .72, .20), (abs(p[2] - z(0) + .012) < .013) * (n[1] > -.2) * 1.); t.zusatz.append(augen(t, 'Kopf', (0, .042, z(0) + .03), .0055, (.9, .7, .2))); t.glut = (.6, 1, .4); t.adern = [[(0, 2 * r(i), z(i)) for i in range(n)]]; return t
def vogel(name, L, R, kopf, schnabel, spann, tiefe, ton, feder, spitze, glut, auge, scheibe=False, haube=0):
    """Vogel im Flug, Flügel gespannt. Knochen: Becken (Leib), Kopf, FR1/FR2, FL1/FL2, Schwanz."""
    t = Tier(name, R * .11, 1700, 512); t.zuege = .4; t.k('Becken', (0, 0, -L * .3), (0, 0, L * .3)); t.k('Kopf', (0, R * .2, L * .36), (0, R * .2, L * .36 + kopf * 2), 'Becken'); t.k('Schwanz', (0, 0, -L * .45), (0, 0, -L * .95), 'Becken')
    for n, s in (('R', 1), ('L', -1)): t.k(f'F{n}1', (s * R * .7, R * .35, L * .18), (s * spann * .42, R * .35, L * .24), 'Becken'); t.k(f'F{n}2', (s * spann * .42, R * .35, L * .24), (s * spann, R * .35, L * .05), f'F{n}1'); t.c(f'F{n}1', (s * R * .6, R * .3, L * .16), R * .34, (s * spann * .42, R * .35, L * .24), R * .17, R * .3); t.c(f'F{n}2', (s * spann * .42, R * .35, L * .24), R * .17, (s * spann * .72, R * .35, L * .19), R * .07, R * .05)
    t.c('Becken', (0, 0, -L * .28), R * .62, (0, 0, L * .16), R, R * .5); t.c('Becken', (0, 0, L * .16), R, (0, R * .15, L * .34), kopf * .95, R * .5); t.c('Kopf', (0, R * .2, L * .40), kopf, (0, R * .2, L * .40 + kopf * .4), kopf * .9, R * .3, 1.08 if scheibe else 1.); t.c('Schwanz', (0, 0, -L * .3), R * .5, (0, 0, -L * .55), R * .2, R * .2); t.ton = lambda p, n: ton(p, n)
    kz = L * .40 + kopf * 1.2
    def federn(*_):
        r = random.Random(1); y = R * .35
        for n, s in (('R', 1), ('L', -1)):
            for reihe, (lang, wo, h) in enumerate(((1., 15, 0.), (.52, 13, R * .07))):
                for i in range(wo):
                    u = i / (wo - 1); x = R * .7 + (spann * .80 - R * .7) * u; z0 = L * (.18 + .06 * min(1, u / .5) - .10 * max(0, u - .5) * 2); d = V(s * (.05 + 1.25 * u ** 2.2), -.02, -1); d /= np.linalg.norm(d); le = tiefe * lang * (1 + .55 * u * (1 if spitze else .35)) * r.uniform(.95, 1.04); p = V(s * x, y + h - .002 * i, z0); b = tiefe * .085 * (1.35 if reihe == 0 else 1.5); v, f = blatt(p, d, V(0, 1, 0), le, b); q = np.array(v); f_ = np.array(feder(u, reihe)); yield fest(t, f'F{n}{2 if u > .46 else 1}', q, f, f_ * r.uniform(.85, 1.15), BLATT)
        for i in range(9): w = (i - 4) / 4 * (.42 if scheibe else .30); v, f = blatt(V(w * R * .5, -.001 * abs(i - 4), -L * .42), V(math.sin(w), 0, -math.cos(w)), V(0, 1, 0), L * (.42 if scheibe else .60), R * .20); yield fest(t, 'Schwanz', v, f, feder(.8, 0), BLATT)
        sl, sd = schnabel; yield fest(t, 'Kopf', *rohr([(0, R * .2 - kopf * .05, kz - kopf * .15), (0, R * .2 - kopf * .12, kz + sl * .6), (0, R * .2 - kopf * .12 - sd * (1.6 if scheibe else .7), kz + sl)], [sd, sd * .7, sd * .1], 6), (.10, .09, .08) if not scheibe else (.45, .36, .2), HORN)
        for i in range(haube): yield fest(t, 'Kopf', *zotte(V((i - haube / 2) * .004, R * .2 + kopf * .85, kz - kopf * (.9 + .1 * i)), V(0, 1, 0), V(0, .4, -1), kopf * 1.1, kopf * .22, .4), feder(.3, 1), BLATT)
        if scheibe:
            for s in (1, -1):
                for i in range(11): w = i / 11 * 2 * math.pi; m = V(s * kopf * .42, R * .2 + kopf * .12, kz - kopf * .02); d = V(math.cos(w), math.sin(w), -.35); v, f = blatt(m + d * kopf * .16, d, V(0, 0, 1), kopf * .52, kopf * .13); yield fest(t, 'Kopf', v, f, (.72, .62, .46) if i % 2 else (.60, .48, .33), BLATT)
        for s in (1, -1): yield fest(t, 'Kopf', *kugel((s * kopf * .42, R * .2 + kopf * .12, kz + kopf * .05), kopf * .20, 8) if scheibe else kugel((s * kopf * .80, R * .2 + kopf * .2, kz - kopf * .50), kopf * .16, 6), auge, AUGE)
    t.zusatz.append(federn); t.zusatz.append(zotten(150, lambda p, n: 1. if abs(p[0]) < R * 1.1 and p[2] < L * .42 else 0, lambda p, n: (0, 0, -1), lambda p: R * .55, R * .12, t.ton, 3, .12)); t.glut = glut; return t
def Eule(): return vogel('Eule', .36, .085, .078, (.022, .010), .62, .19, lambda p, n: mische((.66, .56, .40), (.33, .225, .13), stufe(-.3, .3, n[1])), lambda u, r: mische((.42, .30, .18), (.22, .15, .095), .5 + .5 * math.sin(u * 40)) if r else mische((.50, .38, .24), (.24, .17, .11), u), False, (1, .92, .6), (1, .78, .30), True)
def Kraehe(): return vogel('Kraehe', .34, .062, .043, (.060, .013), .50, .17, lambda p, n: (.035, .037, .048), lambda u, r: (.030, .032, .045) if r else (.022, .024, .034), True, (.45, .75, 1.), (.50, .75, 1.))
def Haeher(): return vogel('Haeher', .26, .048, .036, (.034, .009), .33, .125, lambda p, n: mische((.60, .46, .38), (.44, .28, .22), stufe(-.3, .3, n[1])), lambda u, r: (mische((.12, .36, .75), (.70, .82, .92), .5 + .5 * math.sin(u * 60)) if u > .35 else (.42, .27, .21)) if r else mische((.36, .26, .22), (.03, .03, .04), stufe(.15, .4, u)), False, (.5, .8, 1.), (.8, .85, 1.), False, 5)

ALLE = {f.__name__: f for f in (Baer, Keiler, Wolf, Hirsch, Dachs, Otter, Fuchs, Luchs, Igel, Natter, Eule, Kraehe, Haeher)}

# ------------------------------------------------------------ Backen und Ausgeben
def stoff(t):
    m = bpy.data.materials.new(t.name); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = T.nodes
    def nd(art, **k):
        n = N.new('ShaderNode' + art)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def verb(a, b): T.links.new(a, b)
    def setz(s, v): verb(v, s) if isinstance(v, bpy.types.NodeSocket) else setattr(s, 'default_value', (*v, 1) if isinstance(v, tuple) and len(v) == 3 and s.type == 'RGBA' else v)
    def ma(op, *a): n = nd('Math', operation=op); [setz(n.inputs[i], x) for i, x in enumerate(a)]; return n.outputs[0]
    def mix(f, a, b, art='MIX'): n = nd('Mix', data_type='RGBA', blend_type=art); setz(n.inputs[0], f); setz(n.inputs[6], a); setz(n.inputs[7], b); return n.outputs[2]
    def rampe(x, a, b, c=0., d=1.): n = nd('MapRange', interpolation_type='SMOOTHSTEP'); [setz(n.inputs[i], v) for i, v in enumerate((x, a, b, c, d))]; return n.outputs[0]
    def rausch(vek, sk, det=3): n = nd('TexNoise'); verb(vek, n.inputs['Vector']); n.inputs['Scale'].default_value = sk; n.inputs['Detail'].default_value = det; return n.outputs[0]
    fa = nd('Attribute', attribute_name='farbe').outputs[0]; w = nd('SeparateColor'); verb(nd('Attribute', attribute_name='werte').outputs[0], w.inputs[0]); art = ma('MULTIPLY', w.outputs[1], 8.); karte = nd('TexImage', interpolation='Linear'); ader = nd('SeparateColor'); verb(karte.outputs[0], ader.inputs[0]); ader = ader.outputs[0]; pos = nd('TexCoord').outputs['Object']
    # Strähnen laufen am Rumpf längs, an den Beinen hinab
    g = t.zuege; ml = nd('Mapping', vector_type='TEXTURE'); verb(pos, ml.inputs[0]); ml.inputs['Scale'].default_value = (.018 * g, .13 * g, .020 * g); laengs = rausch(ml.outputs[0], 1., 3); mb = nd('Mapping', vector_type='TEXTURE'); verb(pos, mb.inputs[0]); mb.inputs['Scale'].default_value = (.016 * g, .016 * g, .12 * g); hinab = rausch(mb.outputs[0], 1., 3)
    sep = nd('SeparateXYZ'); verb(pos, sep.inputs[0]); bein = rampe(sep.outputs[2], t.beinhoehe * .8, t.beinhoehe * 1.15, 1., 0.); str_ = nd('Mix', data_type='FLOAT'); setz(str_.inputs[0], bein); setz(str_.inputs[2], laengs); setz(str_.inputs[3], hinab); str_ = str_.outputs[0]; gross = rausch(pos, 5 / g, 4); fein = rausch(pos, 70 / g, 3)
    ist = lambda k: ma('LESS_THAN', ma('ABSOLUTE', ma('SUBTRACT', art, float(k))), .5); fell = ma('ADD', ist(FELL), ist(MOOS)); rinde = ist(RINDE); auge = ist(AUGE)
    c = mix(fell, fa, mix(rampe(str_, .30, .72), mix(1., fa, (.42, .42, .46), 'MULTIPLY'), mix(1., fa, (1.75, 1.70, 1.60), 'MULTIPLY'))); c = mix(rinde, c, mix(rampe(laengs, .35, .65), mix(1., fa, (.40, .38, .36), 'MULTIPLY'), mix(1., fa, (1.5, 1.45, 1.4), 'MULTIPLY'))); c = mix(ma('MULTIPLY', rampe(gross, .4, .7), .35), c, mix(1., c, (.55, .55, .6), 'MULTIPLY'))
    ao = nd('AmbientOcclusion', samples=16); ao.inputs['Distance'].default_value = .22 * g; ao = ao.outputs[1]; c = mix(1., c, mix(rampe(ao, .10, .95), (.30, .28, .34), (1.06, 1.06, 1.04)), 'MULTIPLY')
    unruhe = ma('MULTIPLY', ma('SUBTRACT', fein, .5), .016 * g); d = ma('ADD', ma('MULTIPLY', ader, .2), unruhe); breit = .0036 * g; linie = ma('MULTIPLY', rampe(d, breit * .55, breit * 1.25, 1., 0.), fell); hof = ma('MULTIPLY', rampe(d, breit, breit * 5, .09, 0.), fell); glut = ma('MULTIPLY', ma('ADD', linie, hof), ma('ADD', .45, ma('MULTIPLY', rampe(gross, .35, .65), .75))); c = mix(ma('MULTIPLY', linie, .7), c, t.glut)
    licht = mix(auge, mix(1., t.glut, nd_grau(nd, setz, glut), 'MULTIPLY'), fa); hoehe = ma('ADD', ma('MULTIPLY', str_, 1.), ma('MULTIPLY', fein, .25)); bump = nd('Bump'); bump.inputs['Strength'].default_value = .9; bump.inputs['Distance'].default_value = .012 * g; setz(bump.inputs['Height'], hoehe); dif = nd('BsdfDiffuse'); verb(bump.outputs[0], dif.inputs['Normal']); aus = nd('OutputMaterial'); em = nd('Emission'); ziel = nd('TexImage'); N.active = ziel; ziel.select = True
    def pass_(n, im):
        ziel.image = im
        if n == 'ort': verb(pos, em.inputs[0]); verb(em.outputs[0], aus.inputs[0])
        elif n == 'normal': verb(dif.outputs[0], aus.inputs[0])
        else: setz(em.inputs[0], c if n == 'farbe' else licht); verb(em.outputs[0], aus.inputs[0])
    return m, pass_, karte
def nd_grau(nd, setz, v): n = nd('CombineColor'); [setz(n.inputs[i], v) for i in range(3)]; return n.outputs[0]

def backe(t, o):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in pr.devices]; sc.cycles.device = 'GPU'; m, pass_, karte = stoff(t); o.data.materials.append(m); bilder = {}
    im = bpy.data.images.new('ort', t.bild, t.bild, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; pass_('ort', im); bpy.ops.object.bake(type='EMIT', margin=5); O = np.empty(t.bild ** 2 * 4, np.float32); im.pixels.foreach_get(O); O = nach_u(O.reshape(-1, 4)[:, :3]); ader = np.full(len(O), .2, np.float32)
    for K in t.adern:
        K = np.array(K)
        for a, b in zip(K[:-1], K[1:]): d = b - a; q = np.clip(((O - a) @ d) / (d @ d + 1e-9), 0, 1); ader = np.minimum(ader, np.linalg.norm(O - a - q[:, None] * d, axis=1))
    ab = bpy.data.images.new('ader', t.bild, t.bild, alpha=False, float_buffer=True); ab.colorspace_settings.name = 'Non-Color'; q = np.ones((len(O), 4), np.float32); q[:, :3] = (ader / .2)[:, None]; ab.pixels.foreach_set(q.ravel()); ab.update(); karte.image = ab
    for n, g in (('farbe', t.bild), ('normal', t.bild), ('licht', t.bild // 2)):
        im = bpy.data.images.new(t.name + '_' + n, g, g, alpha=False); im.colorspace_settings.name = 'Non-Color' if n == 'normal' else 'sRGB'; pass_(n, im); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='NORMAL' if n == 'normal' else 'EMIT', margin=5); sc.render.image_settings.file_format = 'JPEG'; im.file_format = 'JPEG'; im.filepath_raw = os.path.join(AUS, f'{t.name}_{n}.bytes'); im.save(quality=91); bilder[n] = im
    return bilder
def schreibe(t, o, ix, g):
    """Kopf 'TIER', Knochen (Name, Eltern, Gelenk, Ende), Punkte (Ort, Normale, UV, 4 Knochen, 4 Gewichte), Dreiecke, Haare (Kammrichtung, Länge). UV-Nähte trennen Punkte."""
    me = o.data; uv = me.uv_layers.active.data; punkte = {}; v = []; tri = []; nor = me.corner_normals
    for p in me.polygons:
        e = []
        for l in p.loop_indices:
            i = me.loops[l].vertex_index; q = uv[l].uv; s = (i, round(q[0], 5), round(q[1], 5)); j = punkte.get(s)
            if j is None: punkte[s] = j = len(v); n = nor[l].vector; c = me.vertices[i].co; v.append(((-c[0], c[2], -c[1]), (-n[0], n[2], -n[1]), (q[0], q[1]), ix[i], g[i], t.haar[i]))
            e.append(j)
        tri += [e[0], e[2], e[1]]
    name = lambda s: struct.pack('<B', len(s)) + s.encode()
    with open(os.path.join(AUS, t.name + '.bytes'), 'wb') as f:
        f.write(b'TIER' + struct.pack('<iii', len(t.knochen), len(v), len(tri)))
        for n, a, b, e in t.knochen: f.write(name(n) + name(e) + struct.pack('<6f', *a, *b))
        for a, n, q, i, w, _ in v: f.write(struct.pack('<8f', *a, *n, *q) + struct.pack('<4B4f', *[int(x) for x in i], *[float(x) for x in w]))
        f.write(struct.pack(f'<{len(tri)}H', *tri) if len(v) < 65536 else b''); assert len(v) < 65536
        for x in v: f.write(struct.pack('<3bf', *[int(round(q * 127)) for q in x[5][:3]], float(x[5][3])))
    print('TIER', t.name, len(v), 'Punkte', len(tri) // 3, 'Dreiecke')

def schau(t, o, bilder, ordner):
    from mathutils import Vector
    m = bpy.data.materials.new('schau'); m.use_nodes = True; T = m.node_tree; b = T.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .8; tx = {}
    for n, im in bilder.items(): q = T.nodes.new('ShaderNodeTexImage'); q.image = im; tx[n] = q
    T.links.new(tx['farbe'].outputs[0], b.inputs['Base Color']); T.links.new(tx['licht'].outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.2; nm = T.nodes.new('ShaderNodeNormalMap'); T.links.new(tx['normal'].outputs[0], nm.inputs[1]); T.links.new(nm.outputs[0], b.inputs['Normal']); o.data.materials.clear(); o.data.materials.append(m)
    s = bpy.context.scene; P = [v.co for v in o.data.vertices]; h = max(p.z for p in P); L = max(max(p.y for p in P) - min(p.y for p in P), h); mi = Vector((0, sum(p.y for p in P) / len(P), h * .5)); bpy.ops.mesh.primitive_plane_add(size=30); bo = bpy.context.object; bm = bpy.data.materials.new('boden'); bm.use_nodes = True; bm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.10, .11, .10, 1); bo.data.materials.append(bm); weg = [bo]
    for p, e, f in (((3, -4, 5), 420, (1, .82, .62)), ((-5, 1, 4), 380, (.55, .68, 1)), ((2, 5, 3), 260, (.7, .8, 1))): l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'AREA')); l.data.energy = e * L * L * .25; l.data.color = f; l.data.size = 2 * L * .5; l.location = Vector(p) * L * .5; l.rotation_euler = (mi - l.location).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(l); weg.append(l)
    s.world = s.world or bpy.data.worlds.new('w'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.03, .035, .045, 1); s.render.engine = 'BLENDER_EEVEE'; s.view_settings.view_transform = 'AgX'; s.render.resolution_x, s.render.resolution_y = 900, 700; s.render.image_settings.file_format = 'PNG'
    for i, r in enumerate(((1.0, -.9, .45), (-1.35, -.02, .12), (.55, -.75, 1.25))): k = bpy.data.objects.new('K', bpy.data.cameras.new('K')); s.collection.objects.link(k); k.location = mi + Vector(r).normalized() * L * 2.3; k.rotation_euler = (mi - k.location).to_track_quat('-Z', 'Y').to_euler(); k.data.lens = 58; s.camera = k; s.render.filepath = os.path.join(ordner, f'{t.name}_{i}.png'); bpy.ops.render.render(write_still=True); weg.append(k)
    for x in weg: bpy.data.objects.remove(x)

if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; ordner = A[A.index('--bild') + 1] if '--bild' in A else None; namen = [a for a in A if a in ALLE] or list(ALLE); os.makedirs(AUS, exist_ok=True)
    for n in namen:
        bpy.ops.wm.read_factory_settings(use_empty=True); t = ALLE[n](); hoch = [k for k in t.knochen if k[0] in ('VR1', 'HR1')]; t.beinhoehe = min(k[1][1] for k in hoch) * .72 if hoch else -9; o, ix, g = bau(t); b = backe(t, o); schreibe(t, o, ix, g)
        if ordner: schau(t, o, b, ordner)
