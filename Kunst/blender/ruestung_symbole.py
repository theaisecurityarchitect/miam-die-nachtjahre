"""Symbole der Ausrüstung aus denselben Modellen: Resources/Symbole/Stuecke/<platz>_<aussehen>_<pracht>.png, 256 px, freigestellt.
blender -b -P ruestung_symbole.py -- <platz> [form ...]     platz: ruestung helm schultern handschuhe guertel stiefel umhang waffe"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from ruestung_schau import *; from ruestung_waffen import *; from math import radians
ZIEL = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'Assets/Nachtjahre/Resources/Symbole/Stuecke/'); G = 256
# Blickrichtung (Grad um die Hochachse, Grad von oben) und Anteil des Bildes
BLICK = dict(ruestung=(28, 8, .90), helm=(34, 4, .86), schultern=(24, 14, .92), handschuhe=(20, 6, .88), guertel=(24, 16, .92), stiefel=(38, 14, .88), umhang=(150, 6, .90), waffe=(0, 0, .92))
TON = dict(platte='Krieger', leder='Bogenschuetze', tuch='Magier', segel='Krieger', feder='Bogenschuetze', pelz='Magier'); LICHT = {1: 'weiss', 2: 'blau', 3: 'blau', 4: 'gold'}
def farben(o, p, klasse): g = GRUND[klasse]; faerbe(o, p, tuple(x * 1.5 for x in HAUS['Krieger']), g['zweit'], g['leder'], (1., .50, .10) if p == 4 else SCHEIN[LICHT[p]], (.8, .8, .8, .42)[p - 1])
def fest(o):
    """Netz in seiner Haltung einfrieren, ohne Skelett"""
    d = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(d), depsgraph=d); me.transform(o.matrix_world); n = bpy.data.objects.new('S', me); bpy.context.scene.collection.objects.link(n); return n
def halb(o, links=True):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if (v.co.x < 0) == links], context='VERTS'); b.to_mesh(o.data); b.free()
def stelle(c, obs, rund, oben, anteil):
    """Kamera so weit, dass alles hineinpasst"""
    r, h = radians(rund), radians(oben); weg = Vector((sin(r) * cos(h), -cos(r) * cos(h), sin(h))); c.rotation_euler = weg.to_track_quat('Z', 'Y').to_euler(); M = c.rotation_euler.to_matrix(); P = []
    for o in obs: a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3); W = np.array(o.matrix_basis); P.append(a @ W[:3, :3].T + W[:3, 3])
    P = np.concatenate(P); X = np.array(M); u, v, w = P @ X[:, 0], P @ X[:, 1], P @ X[:, 2]; mitte = X[:, 0] * (u.min() + u.max()) / 2 + X[:, 1] * (v.min() + v.max()) / 2 + X[:, 2] * (w.max() + 3); c.location = mitte; g = max(np.ptp(u), np.ptp(v)); c.data.type = 'ORTHO'; c.data.ortho_scale = g / anteil; c.data.clip_end = 30; return Vector(mitte) - weg * 3, g, M
def lichter(z, g, M):
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == 'LIGHT']; f = g * g
    for (x, y, t), e, fa, gr in (((-1.1, 1.2, 1.5), 62, (1, .86, .68), .9), ((1.5, .6, -1.1), 95, (.42, .66, 1), .8), ((-1.3, -.2, -1.2), 48, (.5, .72, 1), .8), ((.6, -.4, 2.), 14, (.9, .92, 1), 1.6)): licht(z + M @ Vector((x, y, t)) * g, z, e * f, fa, gr * g)
def weich(a, s):
    r = int(s * 3); k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * s * s)); k /= k.sum()
    for ax in (0, 1): a = np.apply_along_axis(lambda z: np.convolve(np.pad(z, r), k, 'valid'), ax, a)
    return a
def fertigbild(name, p):
    """Doppelt groß gemalt, verkleinert, dunkler Saum für helle Gründe, ab Pracht 3 ein Hof aus Licht"""
    q = '/tmp/kl_symbol.png'; male(q); im = bpy.data.images.load(q); a = np.empty(4 * (2 * G) ** 2, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); a = a.reshape(2 * G, 2 * G, 4); a[..., :3] *= a[..., 3:]; a = a.reshape(G, 2, G, 2, 4).mean((1, 3)); al = a[..., 3]
    saum = np.clip(weich(al, 2.2) * 1.5, 0, 1) * .75; hof = {1: 0, 2: 0, 3: .30, 4: .85}[p]; f = np.array({3: (.35, .62, 1.), 4: (1., .74, .30)}.get(p, (0, 0, 0))); g = np.clip(weich(al, 11) * 1.25 + weich(al, 5) * .5, 0, 1) * hof
    ra = saum + g * (1 - saum); rc = f * (g[..., None] * (.35 + .65 * (1 - saum[..., None]))); aus = np.empty_like(a); aus[..., 3] = al + ra * (1 - al); aus[..., :3] = (a[..., :3] + rc * (1 - al[..., None])) / np.maximum(aus[..., 3:], 1e-4); aus = np.clip(aus, 0, 1)
    n = bpy.data.images.new('aus', G, G, alpha=True); n.pixels.foreach_set(aus.astype(np.float32).ravel()); n.filepath_raw = ZIEL + name + '.png'; n.file_format = 'PNG'; n.save(); bpy.data.images.remove(n)
def kleidung(platz, form, p):
    k = Schneider(False); o = stueck(k, platz, form, p); farben(o, p, TON[form])
    if platz not in ('handschuhe',): pose(k.arm, 'Idle_Loop', 5)
    bpy.context.view_layer.update(); n = fest(o)
    if platz == 'handschuhe': return haende(n)
    if platz == 'schultern' and form != 'tuch': # beide Schultern zusammengerückt, ohne den Riemen am Arm
        b = bmesh.new(); b.from_mesh(n.data); offen, inseln = set(b.verts), []
        while offen:
            w = [offen.pop()]; ins = list(w)
            while w: v = w.pop(); neu = [e.other_vert(v) for e in v.link_edges if e.other_vert(v) in offen]; offen.difference_update(neu); w += neu; ins += neu
            inseln.append(ins)
        oben = max(v.co.z for v in b.verts); weg = [v for i in inseln if max(v.co.z for v in i) < oben - .13 for v in i]; bmesh.ops.delete(b, geom=weg, context='VERTS'); innen = min(abs(v.co.x) for v in b.verts) - .012
        for v in b.verts: v.co.x -= math.copysign(innen, v.co.x)
        b.to_mesh(n.data); b.free()
    return [n]
def haende(n):
    """Linke Hand aufgerichtet, die zweite gespiegelt und versetzt dahinter"""
    halb(n); me = n.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); me.transform(Matrix.Translation(-Vector(v.mean(0)))); me.transform(Matrix.Rotation(-pi / 2, 4, 'Y')); me.transform(Matrix.Rotation(pi / 2 * 1.15, 4, 'Z')); m = bpy.data.objects.new('S2', me.copy()); bpy.context.scene.collection.objects.link(m); m.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); m.data.flip_normals()
    b = np.ptp((np.array([x.co.x for x in me.vertices]))); n.matrix_basis = Matrix.Translation((-b * .40, 0, .01)) @ Matrix.Rotation(-.22, 4, 'Y'); m.matrix_basis = Matrix.Translation((b * .40, .16, .05)) @ Matrix.Rotation(.22, 4, 'Y'); return [n, m]
def waffenbild(form, p):
    kl = next(n for n, g in GRUND.items() if g['waffe'] == form)
    if FAMILIEN[form][1] == 'haende':
        we = GRUND[kl]['weib']; ge = 'Female' if we else 'Male'; k = Schneider(we); k.neu(p); getattr(k, form)(); o = fertig(k, 'f'); farben(o, p, kl); n, h = fest(o), fest(k.body); w = k.B['hand_l']; x0 = abs(w.x) - .05
        h.data.materials.clear(); h.data.materials.append(koerperstoff('HautS' + ge, f'T_Haut_Elf_{ge}_farbe.png', f'T_Haut_Elf_{ge}_normal.png')); b = bmesh.new(); b.from_mesh(h.data); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(x0, 0, 0), plane_no=(1, 0, 0), clear_inner=True); b.to_mesh(h.data); b.free(); halb(n)
        for q in (n, h): q.data.transform(Matrix.Translation(-w)); q.data.transform(Matrix.Rotation(-pi / 2, 4, 'Y')); q.data.transform(Matrix.Rotation(-pi / 2 * 1.1, 4, 'Z')); q.matrix_basis = Matrix.Rotation(.45, 4, 'Y')
        return [n, h], None
    o = waffe(form, p); farben(o, p, kl); O = [o]
    if form == 'schuldbuch': # aufgeschlagen, ohne die lange Kette
        b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, -.185), plane_no=(0, 0, 1), clear_inner=True); b.to_mesh(o.data); b.free(); o.matrix_basis = Matrix.Rotation(radians(-9), 4, 'Y') @ Matrix.Rotation(radians(-30), 4, 'X') @ Matrix.Rotation(radians(-16), 4, 'Z'); return O, None
    z = np.array([v.co.z for v in o.data.vertices]); hoch = z.max(); lang = np.ptp(z); zeige = {'speer': .95, 'kristallstab': .80, 'sternstab': .80, 'spinnenstab': .80, 'krummstab': .66, 'bootshaken': .62, 'streitkolben': .56, 'grossaxt': .60, 'schmiedehammer': .50, 'lanze': .72, 'trommelstab': .56}.get(form, lang)
    if form == 'bogen': o.data.transform(Matrix.Diagonal((2.1, 1.6, 1, 1)) @ Matrix.Rotation(-pi / 2, 4, 'Z')) # kräftiger, sonst bei 48 px nur ein Strich
    if zeige < lang: # nur das obere Ende, der Schaft läuft schräg aus dem Bild
        b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, hoch - zeige), plane_no=(0, 0, 1), clear_inner=True); b.to_mesh(o.data); b.free()
    dreh = Matrix.Rotation(radians(42 if form != 'bogen' else 30), 4, 'Y') @ Matrix.Rotation(radians(-18), 4, 'Z'); o.matrix_basis = dreh
    if form == 'dolche': # gekreuzt
        n = o.copy(); n.data = o.data; bpy.context.scene.collection.objects.link(n); m = Vector((0, 0, hoch - lang * .5)); [setattr(x, 'matrix_basis', Matrix.Translation((0, y, 0)) @ Matrix.Rotation(radians(g), 4, 'Y') @ Matrix.Rotation(radians(-18 if g > 0 else 198), 4, 'Z') @ Matrix.Translation(-m)) for x, g, y in ((o, 42, 0), (n, -42, .06))]; O.append(n)
    if form == 'harfe': o.matrix_basis = Matrix.Rotation(radians(8), 4, 'Y') @ Matrix.Rotation(radians(-22), 4, 'Z')
    if form == 'speer':
        s = waffe('schild', p); farben(s, p, kl); q = Matrix.Rotation(radians(-10), 4, 'Y') @ Matrix.Rotation(radians(-22), 4, 'Z'); m = dreh @ Vector((0, 0, hoch - zeige * .62)); c = sum((v.co for v in s.data.vertices), Vector()) / len(s.data.vertices); s.matrix_basis = Matrix.Translation(m + Vector((0, .35, 0)) - (q @ c) * .62) @ q @ Matrix.Scale(.62, 4); O.append(s)
    return O, None
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; platz = A[0]; os.makedirs(ZIEL, exist_ok=True); t = time.time(); aktionen() if platz not in ('waffe', 'handschuhe') else None; c = szene(2 * G, 2 * G, transp=True); bpy.context.scene.eevee.taa_render_samples = 32
    for form in A[1:] or (list(FAMILIEN) if platz == 'waffe' else PLAETZE[platz][1]):
        for p in (1, 2, 3, 4):
            [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o != c]; O = waffenbild(form, p)[0] if platz == 'waffe' else kleidung(platz, form, p)
            for o in bpy.data.objects: o.hide_render = o not in O and o.type != 'LIGHT'
            z, g, M = stelle(c, O, *((14, 10, .92) if platz == 'schultern' and form != 'tuch' else BLICK[platz])); lichter(z, g, M); fertigbild(f'{platz}_{form}_{p}', p)
    print('FERTIG %.0f s' % (time.time() - t))
