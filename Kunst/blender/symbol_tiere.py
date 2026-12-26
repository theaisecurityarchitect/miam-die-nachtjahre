"""Die Tiere des Waldrufers als Motive: gelesen aus Resources/Tiere (Kopf 'TIER', Knochen, Punkte, Dreiecke, siehe Werkzeuge/tiere_bauen.py)."""
import struct
from symbol_szene import *
TIERE = WURZEL + '/Assets/Nachtjahre/Resources/Tiere/'
_tier = {}
def _lies(name):
    if name in _tier: return _tier[name]
    b = open(TIERE + name + '.bytes', 'rb').read(); nk, nv, nt = struct.unpack('<iii', b[4:16]); o = 16; kn = []
    for _ in range(nk):
        r = []
        for _ in range(2): l = b[o]; r.append(b[o + 1:o + 1 + l].decode()); o += 1 + l
        a = struct.unpack('<6f', b[o:o + 24]); o += 24; kn.append((r[0], r[1], np.array((-a[0], a[1], a[2]))))
    d = np.frombuffer(b, np.dtype([('p', '<3f4'), ('n', '<3f4'), ('uv', '<2f4'), ('i', '<4u1'), ('g', '<4f4')]), nv, o); o += nv * 52; f = np.frombuffer(b, '<u2', nt, o).reshape(-1, 3)
    p = d['p'].astype(float) * (-1, 1, 1); _tier[name] = kn, p, d['uv'], d['i'], d['g'], f[:, ::1]; return _tier[name]
@S.stoff
def _fell(name, hell=1.5, licht=6., farbton=None, saum='#fff1d8', saumkraft=.5):
    """Gemaltes Fell mit hellem Rand, damit sich das Tier vom Grund löst; Augen aus der Lichtkarte."""
    t = K.n('ShaderNodeTexImage'); t.image = bpy.data.images.load(TIERE + name + '_farbe.bytes', check_existing=True); l = K.n('ShaderNodeTexImage'); l.image = bpy.data.images.load(TIERE + name + '_licht.bytes', check_existing=True); c = mix(1., K(t.outputs[0]), (hell,) * 3, 'MULTIPLY')
    if farbton: c = mix(.75, c, farbton, 'MULTIPLY')
    f = rand_(.42); e = mix(1., mix(1., K(l.outputs[0]), (licht,) * 3, 'MULTIPLY'), mix((f ** 3.) * saumkraft, (0, 0, 0), saum), 'ADD'); return S._bsdf(c, 0, .62, .3, kante=0., dunkel=.45, leucht=e, leuchtkraft=1.)
S._fell = _fell
LAUF = dict(VR1=(-38, 0, 0), VR2=(30, 0, 0), VL1=(-60, 0, 0), VL2=(22, 0, 0), HR1=(42, 0, 0), HR2=(-14, 0, 0), HL1=(56, 0, 0), HL2=(-10, 0, 0), Hals=(14, 0, 0), Schwanz=(38, 0, 0))
HALTUNG = {
 'ruhe': {}, 'lauf': LAUF, 'sprung': {**LAUF, 'Becken': (-16, 0, 0)},
 'auf': dict(Becken=(-66, 0, 0), Hals=(34, 0, 0), Kopf=(48, 0, 0), Kiefer=(16, 0, 0), VR1=(-10, 0, -24), VR2=(-40, 0, 0), VR3=(22, 0, 0), VL1=(-32, 0, 28), VL2=(-34, 0, 0), VL3=(22, 0, 0)),
 'heul': dict(Hals=(-34, 0, 0), Kopf=(-36, 0, 0), Kiefer=(26, 0, 0)), 'senk': dict(Hals=(52, 0, 0), Kopf=(24, 0, 0), VR1=(-22, 0, 0), VL1=(8, 0, 0), HR1=(20, 0, 0)), 'knurr': dict(Hals=(8, 0, 0), Kiefer=(26, 0, 0)),
 'flug': dict(FR1=(0, 0, 14), FL1=(0, 0, -14), FR2=(0, 0, 10), FL2=(0, 0, -10)), 'schlag': dict(FR1=(0, 0, 48), FL1=(0, 0, -48), FR2=(0, 0, -20), FL2=(0, 0, 20)), 'wind': {'G%d' % i: (0, (-1) ** (i // 3) * 34, 0) for i in range(12)}}
@motiv
def tier(art='Wolf', haltung='ruhe', mat=None, kopf=0, dreh=0., neig=0., kipp=0., hell=.85, saum='#fff1d8', farbton=None, saumkraft=.35, licht=5.):
    """Tier, größte Seite 1.6, Mitte im Ursprung, Blick zum Betrachter; dreh=90 schaut nach rechts, neig kippt nach vorn. kopf=1 nur Kopf und Hals."""
    kn, p, uv, ix, g, f = _lies(art); h = HALTUNG[haltung]; nr = {k[0]: i for i, k in enumerate(kn)}; M = []
    for n, e, a in kn:
        if haltung == 'auf' and n in ('VR1', 'VL1'): e = 'Brust'
        elif not e and n[:2] in ('VR', 'VL', 'HR', 'HL') and n[2] != '1': e = n[:2] + str(int(n[2]) - 1)
        q = Matrix.Translation(V(a)) @ Euler([math.radians(w) for w in h.get(n, (0, 0, 0))], 'XYZ').to_matrix().to_4x4() @ Matrix.Translation(-V(a)); M.append(M[nr[e]] @ q if e in nr and nr[e] < len(M) else q)
    A = np.array([np.array(m) for m in M]); hp = np.c_[p, np.ones(len(p))]; aus = np.zeros((len(p), 3))
    for k in range(4): aus += g[:, k:k + 1] * np.einsum('nij,nj->ni', A[np.minimum(ix[:, k], len(kn) - 1)][:, :3], hp)
    if kopf: w = sum(g[:, k] * np.isin(ix[:, k], [nr[n] for n in ('Kopf', 'Kiefer', 'Hals') if n in nr]) for k in range(4)); f = f[(w[f] > .5).all(1)]
    R = np.array(Euler((math.radians(neig), math.radians(dreh), math.radians(kipp)), 'XYZ').to_matrix()); aus = aus @ R.T; b = aus[np.unique(f)]; mi, ma = b.min(0), b.max(0); aus = (aus - (mi + ma) / 2) * 1.6 / max((ma - mi)[:2])
    u = np.unique(f); neu = np.full(len(p), -1); neu[u] = np.arange(len(u)); me = [tuple(int(neu[x]) for x in t) for t in f if len(set(t)) == 3]
    return netz_('Tier', aus[u], me, mat or _fell(art, hell, float(licht), farbton, saum, saumkraft), True, [tuple(map(float, uv[i])) for i in u])
