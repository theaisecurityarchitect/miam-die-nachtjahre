"""Bausatz des Flusstals (Jahr 12 bis 30): Uferböschung, Eichen, Farn, Schilf, Gras, Lagerfeuer.
Gleiche Maße und Namen wie hallen.py, mit U_ davor: Hallen.cs tauscht die Teile nach Gebiet aus.
blender -b --factory-startup -P ufer.py [-- Bild]   (Bild: Vorschau nach /tmp/ufer.png)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hallen as H, strand as S
from hallen import *
from strand import brocken as roh
H.MATS.update({'Flur': (.12, .14, .05), 'Erde': (.13, .09, .05), 'Moosfels': (.24, .26, .20), 'Rinde': (.16, .13, .09), 'Laub': (.24, .30, .06), 'Farn': (.10, .20, .05), 'Schilf': (.30, .29, .12), 'Seil': (.40, .32, .20), 'Knochen': (.58, .55, .47)})

def brocken(r, mx, mat, saat, streck, stufe, schicht=.75):
    """Große Felsen erst fein rechnen, dann ausdünnen: So bleiben die Kanten scharf."""
    if stufe < 3: return roh(r, mx, mat, saat, streck, stufe, 0)
    o = roh(r, mx, mat, saat, streck, 5 if r > .5 else 4, schicht); bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = (.055 if r > .5 else .10); bpy.ops.object.modifier_apply(modifier='d'); return o
def halme(n, weit, h0, h1, b, mat, mx=None, neige=.35, seg=3):
    """Grashalme: schmale, gebogene Streifen, einseitig, der Shader zeichnet beide Seiten."""
    bm = bmesh.new()
    for _ in range(n):
        a, r = rnd.uniform(0, 6.28), weit * rnd.random() ** .6; h = rnd.uniform(h0, h1); w = rnd.uniform(0, 6.28); k = rnd.uniform(.1, neige) * h; q = rnd.uniform(0, 6.28); V = []
        for i in range(seg + 1):
            t = i / seg; m = Vector((r * cos(a) + cos(w) * k * t * t, r * sin(a) + sin(w) * k * t * t, h * t - .03)); s = Vector((cos(q), sin(q), 0)) * b * (1 - t) ** .7
            V.append([bm.verts.new(m - s), bm.verts.new(m + s)] if i < seg else [bm.verts.new(m)])
        for i in range(seg): bm.faces.new((V[i][0], V[i][1], V[i + 1][1], V[i + 1][0]) if i < seg - 1 else (V[i][0], V[i][1], V[i + 1][0]))
    return ab(bm, mat, mx, True)
def blattwolke(mitte, r, n, g, mat='Laub', platt=.75):
    """Laub: viele kleine geknickte Blätter auf einer unruhigen Hülle."""
    bm = bmesh.new(); mitte = Vector(mitte)
    for _ in range(n):
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(); q = r * (1 + .30 * noise.noise(d * 2.1 + mitte)) * rnd.uniform(.72, 1.05); p = mitte + Vector((d.x * q, d.y * q, d.z * q * platt))
        x = (d.cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))))).normalized(); y = (d.cross(x) + d * rnd.uniform(-.5, .5) + Vector((0, 0, -.35))).normalized(); s = g * rnd.uniform(.7, 1.3)
        a, b, c, e = (bm.verts.new(p + v) for v in (-y * s, x * s * .42 + d * s * .10, y * s, -x * s * .42 + d * s * .10)); bm.faces.new((a, b, c, e))
    return ab(bm, mat, None, True)
def farn(x, y, z, g, n=8, mat='Farn'):
    """Farnwedel: gebogene Mittelrippe mit Fiederblättchen."""
    bm = bmesh.new(); o = Vector((x, y, z)); dreh_ = rnd.uniform(0, 6.28)
    for k in range(n):
        w = dreh_ + k * 6.283 / n + rnd.uniform(-.25, .25); r = Vector((cos(w), sin(w), 0)); s = Vector((-sin(w), cos(w), 0)); L = g * rnd.uniform(.75, 1.15); auf = rnd.uniform(.5, .85)
        P = lambda t: o + r * L * t * .95 + Vector((0, 0, L * (auf * t * 1.6 - 1.15 * t * t * auf * 1.05)))
        for i in range(1, 9):
            t = i / 9; p = P(t); v = (P(t + .06) - p); b = L * .26 * sin(pi * min(1, t * .9 + .12)) ** .8
            for u in (-1, 1): a1, a2, a3 = p - v * .55, p + v * .75, p + s * u * b + v * 1.1 - Vector((0, 0, b * .28)); bm.faces.new([bm.verts.new(q) for q in ((a1, a2, a3) if u > 0 else (a2, a1, a3))])
    return ab(bm, mat, None, True)
def wurzel(P, r=.07): rohr(P, lambda t: r * (1.15 - t * .85) + .012 * sin(t * 17), 'Rinde', 6)
def stamm(x, y, h, r, neig=(0, 0), saat=0, seg=11):
    """Baumstamm mit Wurzelanlauf und unruhiger Rinde."""
    bm = bmesh.new(); R = []; n = 13
    for i in range(n):
        t = i / (n - 1); z = h * t; q = r * (1 - .52 * t) + r * 1.1 * max(0, 1 - z / .75) ** 2.4; m = Vector((x + neig[0] * t ** 1.4 + .10 * sin(t * 5 + saat), y + neig[1] * t ** 1.4 + .09 * sin(t * 4.1 + saat * 2), z - .1)); ring = []
        for k in range(seg): a = k / seg * 6.2832; f = 1 + .16 * sin(a * 5 + saat + t * 2) * (1 if z < .8 else .45) + .10 * noise.noise(Vector((cos(a) * 2, sin(a) * 2, z * 1.6 + saat))); ring.append(bm.verts.new(m + Vector((cos(a), sin(a), 0)) * q * f))
        R.append(ring)
    for a, b in zip(R, R[1:]):
        for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(R[-1]); ab(bm, 'Rinde', None, True); return Vector((x + neig[0], y + neig[1], h))

def boeschung(saat, h=1.):
    """Ufer: moosige Felsen unten, Erde darüber, oben Farn und Gebüsch."""
    rnd.seed(saat)
    for x, z, r, t, m in ((-.70, .40, .82, .50, 'Moosfels'), (.60, .45, .90, .58, 'Moosfels'), (-.10, 1.45, .98, .92, 'Erde'), (.85, 1.75, .85, 1.12, 'Moosfels'), (-.95, 1.85, .86, 1.12, 'Erde')): brocken(r * rnd.uniform(.92, 1.1), M(x + rnd.uniform(-.1, .1), t + rnd.uniform(-.06, .1), z * h, rnd.uniform(0, 360)), m, saat * 10 + int(z * 7 + x * 3), 1.15, 3, .75 if m == 'Moosfels' else .3)
    for k in range(4): brocken(rnd.uniform(.12, .30), M(rnd.uniform(-.95, .95), rnd.uniform(-.25, .05), .05, rnd.uniform(0, 360)), 'Moosfels', saat + k, .8, 2)
def krone(z, r, n): 
    for k in range(3): blattwolke((rnd.uniform(-.75, .75), 1.15 + rnd.uniform(-.1, .3), z + rnd.uniform(-.25, .35)), r * rnd.uniform(.75, 1.1), n, .15, 'Laub' if k else 'Farn')
def U_WandA(): boeschung(1); krone(2.7, .85, 330); [farn(rnd.uniform(-.8, .8), rnd.uniform(-.12, .05), .10, .65, 7) for _ in range(2)]
def U_WandB():
    boeschung(2, 1.15); farn(-.5, .28, 1.35, .7); farn(.55, .18, 1.0, .8); farn(.1, -.12, .05, .6); krone(2.9, .7, 260)
def U_WandNische(): # Wurzeln, die das Wasser freigespült hat
    boeschung(3, 1.1); rnd.seed(33)
    for k in range(8): x = -.85 + k * .24; wurzel([(x + .25 * sin(k * 2.2) * t + .07 * sin(t * 9 + k), .10 - .42 * sin(t * 2.2) + .05 * sin(t * 7), 2.25 - 2.35 * t) for t in [i / 9 for i in range(10)]], rnd.uniform(.045, .10))
    krone(2.8, .75, 260)
def U_WandBruch(): # ein gestürzter Stamm auf der Böschung
    boeschung(4, .85); rnd.seed(44); rohr([(-1.25, .15, .55), (-.4, .02, 1.0), (.5, .12, 1.42), (1.2, .35, 1.75)], lambda t: .27 - .07 * t + .015 * sin(t * 23), 'Rinde', 11); farn(-.2, .1, 1.05, .6); farn(.75, .0, .06, .7); krone(2.25, .6, 200)
def U_WandNiedrig(): # Schilf und Steine am Wasser
    rnd.seed(7)
    for x, r in ((-.70, .40), (.05, .46), (.76, .38)): brocken(r, M(x, .42, .06, rnd.uniform(0, 360)), 'Moosfels', 20 + int(x * 9), .7, 3)
    halme(46, .62, .55, 1.05, .016, 'Schilf', M(-.3, .55, 0), .25); halme(34, .5, .5, .95, .016, 'Schilf', M(.6, .60, 0), .25)

def flur(saat, steine):
    rnd.seed(saat); bm = bmesh.new(); n = 12; V = []
    for j in range(n + 1):
        for i in range(n + 1): x, y = -1.01 + 2.02 * i / n, -1.01 + 2.02 * j / n; rand_ = max(0, 1 - max(abs(x), abs(y)) ** 6); q = Vector((x + saat * 4.7, y, saat)); V.append(bm.verts.new((x, y, (.075 * noise.noise(q * 1.3) + .02 * noise.noise(q * 4.1)) * rand_)))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; bm.faces.new((V[a], V[a + 1], V[a + n + 2], V[a + n + 1]))
    ab(bm, 'Flur', None, True)
    for k in range(steine): brocken(rnd.uniform(.025, .10), M(rnd.uniform(-.9, .9), rnd.uniform(-.9, .9), .0, rnd.uniform(0, 360)), 'Moosfels', k + saat * 40, .55, 2, 0)
def U_BodenA(): flur(1, 2)
def U_BodenB(): flur(2, 8)
def U_BodenC(): flur(3, 0)
def U_BodenD(): flur(4, 13)
def U_BodenSiegel(): # sieben Blätter aus hellen Flusssteinen um das Wachfeuer
    rnd.seed(5)
    for k in range(7):
        a = k * 2 * pi / 7 + pi / 2
        for t in [i / 8 for i in range(0, 9)]:
            for s in (-1, 1):
                if s > 0 and t in (0, 1): continue
                q = a + s * .30 * sin(t * pi) * (1 - .25 * t); r = 1.25 + 1.55 * t; brocken(rnd.uniform(.075, .11), M(r * cos(q), r * sin(q), .04, rnd.uniform(0, 360)), 'Kiesel', k * 9 + int(t * 8), .55, 2, 0)
def U_Pfeiler(): # Eiche: Stamm, Äste, Krone
    rnd.seed(8); s = stamm(0, 0, 4.6, .36, (.25, .15), 1)
    for k in range(5): a = k * 1.257 + .4; z = 2.9 + k * .32; L = 1.5 - k * .12; rohr([(.12 + cos(a) * L * t, .08 + sin(a) * L * t, z + 1.0 * t ** .8) for t in (0, .35, .7, 1)], lambda t: .13 * (1.1 - t), 'Rinde', 6)
    for x, y, z, r in ((.2, .1, 5.5, 1.35), (1.25, .35, 4.7, 1.0), (-.95, .6, 4.8, 1.05), (.1, 1.1, 4.7, 1.0), (.2, -.95, 4.9, .9)): blattwolke((x, y, z), r, 420, .17)
    for k in range(3): farn(.55 * cos(k * 2.2), .55 * sin(k * 2.2), 0, .55, 6)
def U_Saeule(): # Birke, schlank
    rnd.seed(18); stamm(0, 0, 5.2, .19, (.3, -.2), 4, 9)
    for x, y, z, r in ((.3, -.2, 5.5, .85), (.75, .2, 4.6, .65), (-.45, -.1, 4.4, .65), (.15, -.75, 4.1, .6)): blattwolke((x, y, z), r, 300, .12)
    halme(30, .5, .2, .5, .010, 'Schilf')
def U_PfeilerBruch(): # Stumpf mit Moos, Farn und Wurzeln
    rnd.seed(9); stamm(0, 0, .95, .42, (.05, .03), 2)
    for k in range(5): a = k * 1.257; wurzel([(.35 * cos(a) + t * .75 * cos(a + .3 * sin(t * 4 + k)), .35 * sin(a) + t * .75 * sin(a + .3 * sin(t * 4 + k)), .22 * (1 - t) ** 2 - .02) for t in (0, .3, .6, 1)], .10)
    farn(.55, .35, 0, .6, 7); farn(-.5, -.4, 0, .5, 7); brocken(.30, M(-.55, .45, .05), 'Moosfels', 3, .8, 3)
def U_Feuerbecken(): # Lagerfeuer
    rnd.seed(10)
    for k in range(11): a = k / 11 * 2 * pi; brocken(rnd.uniform(.11, .16), M(.52 * cos(a), .52 * sin(a), .06, rnd.uniform(0, 360)), 'Moosfels', 90 + k, .8, 3)
    for k in range(6): a = k * pi / 3 + rnd.uniform(-.2, .2); rohr([(.46 * cos(a), .46 * sin(a), .06), (.22 * cos(a) + .02, .22 * sin(a), .30), (-.05 * cos(a), -.05 * sin(a), .60 + .05 * (k % 3))], lambda t: .055 - .02 * t, 'Rinde', 7)
    for k in range(9): fels(rnd.uniform(.05, .10), 'Glut', M(rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), .08), 2, .4, k)
def U_Bogentor(): # zwei Weiden, über dem Weg zusammengebogen, 4 m lichte Weite
    rnd.seed(11)
    for y, g in ((-.25, 1.), (.38, .92)):
        for s in (-1, 1): rohr([(s * (2.3 * cos(t * 1.45) ** .6 + .1 * (1 - t)), y + .18 * sin(t * 3), -.3 + 4.7 * g * sin(t * 1.45) ** .9) for t in [i / 20 for i in range(21)]], lambda t: .17 * (1 - .68 * t) + .02 * sin(t * 22) * (1 - t), 'Rinde', 9)
    for k in range(13): t = -1 + k / 6; x = 2.25 * math.copysign(abs(t) ** 1.0, t); z = 4.45 * (1 - abs(t) ** 2.6) ** .6 if abs(t) < 1 else 1.2; blattwolke((x, .06, max(1.5, z)), .42, 70, .11)
    for s in (-1, 1): farn(s * 2.4, -.3, 0, .7); brocken(.34, M(s * 2.45, .3, .06), 'Moosfels', 100 + s, .9, 3)
def U_Kokon(): rnd.seed(12); farn(0, 0, 0, .95, 11); farn(.3, .25, 0, .6, 8)
def U_Gras(): rnd.seed(13); halme(34, .42, .16, .46, .011, 'Farn', None, .55); halme(9, .3, .35, .62, .008, 'Schilf', None, .4)
def U_Schilf(): rnd.seed(15); halme(60, .55, .7, 1.45, .017, 'Schilf', None, .22, 4)
def U_Netz(): # Efeu, der über die Böschung hängt
    rnd.seed(16)
    for k in range(7): x = -.9 + k * .3; L = rnd.uniform(1.1, 2.2); P = [(x + .12 * sin(t * 6 + k), .05 - .15 * sin(t * 3), 1 - t * L) for t in [i / 8 for i in range(9)]]; rohr(P, .013, 'Rinde', 4); [blattwolke(p, .13, 9, .075, 'Farn') for p in P[1:]]
def U_Treppe(): # ausgetretene Stufen hinunter zum Fluss
    rnd.seed(14)
    for k in range(9): stein(2.7, .50, .34, 'Moosfels', M(rnd.uniform(-.06, .06), -1.75 + k * .42, -.33 - k * .27, rnd.uniform(-3, 3)), .05, .035)
    for s in (-1, 1):
        for k in range(6): brocken(.60, M(s * 1.65, -1.7 + k * .72, -.25 - k * .12, k * 50), 'Moosfels', 110 + k + s, 1.0, 3)
        stein(.5, 4.0, 3.2, 'Erde', M(s * 1.7, 0, -3.4), 0, 0); farn(s * 1.7, -1.2, .25, .7); farn(s * 1.8, .6, .1, .8)
    stein(3.4, .3, 3.2, 'Leere', M(0, 2.0, -3.1), 0, 0)

def U_Trommel(): # Kesseltrommel der Rotfänge, hängt an der Hüfte
    rnd.seed(17); rohr([(0, 0, -.30), (0, 0, -.22), (0, 0, -.05), (0, 0, .10), (0, 0, .13)], lambda t: .13 + .16 * min(1, t * 1.6) ** .6, 'Rinde', 14); rohr([(0, 0, .10), (0, 0, .15)], lambda t: .305, 'Seil', 16); rohr([(0, 0, .13), (0, 0, .165)], lambda t: .27, 'Knochen', 16)
    for k in range(10): a = k * .6283; rohr([(.30 * cos(a), .30 * sin(a), .12), (.27 * cos(a + .3), .27 * sin(a + .3), -.08), (.16 * cos(a), .16 * sin(a), -.27)], .012, 'Seil', 4)

TEILE = [U_Trommel, U_WandA, U_WandB, U_WandNische, U_WandBruch, U_WandNiedrig, U_BodenA, U_BodenB, U_BodenC, U_BodenD, U_BodenSiegel, U_Pfeiler, U_PfeilerBruch, U_Saeule, U_Feuerbecken, U_Bogentor, U_Kokon, U_Gras, U_Schilf, U_Netz, U_Treppe]
if __name__ == '__main__':
    H.neu(); fertig = []
    for i, f in enumerate(TEILE):
        rnd.seed(i); f(); o = H.fuege(f.__name__); fertig.append(o)
        for q in o.data.polygons: q.use_smooth = True
        o.data.set_sharp_from_angle(angle=radians(48))
    for o in fertig: print('##', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(x, 2) for x in o.dimensions], [m.name for m in o.data.materials])
    if 'Bild' in sys.argv:
        s = bpy.context.scene
        for i, o in enumerate(fertig): o.location = ((i % 7) * 5.4, -(i // 7) * 7, 0)
        cam = bpy.data.objects.new('K', bpy.data.cameras.new('K')); s.collection.objects.link(cam); cam.location = (16, -34, 21); cam.rotation_euler = (radians(56), 0, 0); cam.data.lens = 34; s.camera = cam
        for e, r, c in ((4, (50, 0, 35), (1, .88, .70)), (1.4, (60, 0, -120), (.6, .75, 1))): l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'SUN')); l.data.energy = e; l.data.color = c; l.rotation_euler = [radians(x) for x in r]; s.collection.objects.link(l)
        s.world = bpy.data.worlds.new('W'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.20, .22, .24, 1); s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = 1700, 950; s.render.filepath = '/tmp/ufer.png'; bpy.ops.render.render(write_still=True)
    else:
        for o in fertig:
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.transform(Matrix.Rotation(pi, 4, 'Z'))
            bpy.ops.export_scene.fbx(filepath=H.OUT + o.name + '.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
