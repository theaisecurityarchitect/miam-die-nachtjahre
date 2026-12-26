"""Bausatz der Schwarzen Bucht (Jahr 0): Klippen, Felsnadeln, Sand, Walrippen, Lagerfeuer, Tang.
Gleiche Maße und Namen wie hallen.py, mit S_ davor: Hallen.cs tauscht die Teile nach Gebiet aus.
blender -b --factory-startup -P strand.py [-- Bild]   (Bild: Vorschau nach /tmp/strand.png)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hallen as H
from hallen import *
H.MATS.update({'Klippe': (.10, .105, .12), 'Sand': (.09, .085, .08), 'Kiesel': (.16, .16, .17), 'Tang': (.05, .075, .035), 'Knochen': (.62, .57, .47), 'Segel': (.62, .60, .54), 'Treibholz': (.24, .20, .16), 'Pfuetze': (.02, .03, .045)})

def brocken(r, mx, mat='Klippe', saat=0, streck=1.3, stufe=4, schicht=.5):
    """Brandungsfels: grobe Form aus Rauschen, dazu waagerechte Schichten und scharfe Kanten."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=stufe, radius=1); o = Vector((saat * 3.1, saat * 1.7, saat * .9))
    for v in bm.verts:
        q = v.co.normalized(); d = 1 + .42 * noise.noise(q * 1.25 + o) + .20 * noise.noise(q * 2.9 + o) + .07 * abs(noise.noise(q * 7 + o)) * 2
        p = q * d; k = p.z * 4.2 + .8 * noise.noise(q * 1.6 + o); p.xy *= 1 + schicht * .16 * (abs((k % 1) - .5) * 2 - .5); v.co = Vector((p.x * r, p.y * r, p.z * r * streck))
    return H.ab(bm, mat, mx)

def klippe(saat, hoch=1., offen=False):
    rnd.seed(saat)
    for x, z, r, t in ((-.75, .55, .95, .55), (.55, .6, 1.05, .62), (-.15, 2.0, 1.12, .80), (.85, 2.35, .95, .95), (-.95, 2.6, .90, 1.0), (.10, 3.7, .95, 1.15)):
        if offen and z > 2.2 and x > 0: continue
        brocken(r * rnd.uniform(.92, 1.1), M(x + rnd.uniform(-.12, .12), t + rnd.uniform(-.08, .1), z * hoch, rnd.uniform(0, 360)), saat=saat * 10 + int(z * 7 + x * 3))
    for k in range(5): brocken(rnd.uniform(.14, .34), M(rnd.uniform(-.95, .95), rnd.uniform(-.28, .05), .06, rnd.uniform(0, 360)), saat=saat + k, stufe=3, streck=.8)
def S_WandA(): klippe(1)
def S_WandB(): klippe(2, 1.12)
def S_WandNische():
    klippe(3, 1.05)
    for k in range(9): # Tang, der vom Fels hängt
        x = -.8 + k * .2; L = rnd.uniform(.7, 1.6); rohr([(x + .05 * sin(t * 7 + k), -.30 - .10 * sin(t * 3), 2.5 - t * L + rnd.uniform(0, .03)) for t in [i / 9 for i in range(10)]], lambda t: .035 * (1.1 - t), 'Tang', 5, flach=.35)
def S_WandBruch(): klippe(4, .9, True)
def S_WandNiedrig():
    rnd.seed(7)
    for x, r in ((-.72, .50), (.0, .58), (.74, .48)): brocken(r, M(x, .42, .16, rnd.uniform(0, 360)), saat=20 + int(x * 9), streck=.95)
    for k in range(5): brocken(rnd.uniform(.08, .2), M(rnd.uniform(-.9, .9), rnd.uniform(-.2, .1), .03, rnd.uniform(0, 360)), saat=30 + k, stufe=2, streck=.8, mat='Kiesel')

def sand(saat, kies=10, pfuetze=False):
    rnd.seed(saat); bm = bmesh.new(); n = 14; V = []
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = -1.01 + 2.02 * i / n, -1.01 + 2.02 * j / n; rand_ = max(0, 1 - max(abs(x), abs(y)) ** 6); q = Vector((x + saat * 4.7, y, saat))
            z = (.05 * noise.noise(q * 1.4) + .018 * sin(7.5 * (y + .35 * noise.noise(q * 1.1)) + saat)) * rand_
            if pfuetze: z -= .13 * max(0, 1 - ((x * 1.1) ** 2 + (y * 1.5) ** 2) * 1.6) ** .6
            V.append(bm.verts.new((x, y, z)))
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; bm.faces.new((V[a], V[a + 1], V[a + n + 2], V[a + n + 1]))
    H.ab(bm, 'Sand', None, True)
    if pfuetze: H.dreh([(0, -.052), (.86, -.052)], 28, 'Pfuetze', Matrix.Diagonal((1, .72, 1, 1)))
    for k in range(kies): r = rnd.uniform(.02, .075); brocken(r, M(rnd.uniform(-.92, .92), rnd.uniform(-.92, .92), .0, rnd.uniform(0, 360)), 'Kiesel', k + saat * 40, .5, 2, 0)
def S_BodenA(): sand(1, 7)
def S_BodenB(): sand(2, 16)
def S_BodenC(): sand(3, 4)
def S_BodenD(): sand(4, 9, True)
def S_BodenSiegel(): # Steinkreis: die Gestrandeten legen sieben Bögen aus hellen Kieseln, einen je Schiff
    rnd.seed(5)
    for r, n in ((2.75, 62), (1.55, 34)):
        for k in range(n): a = k / n * 2 * pi; brocken(rnd.uniform(.075, .115), M(r * cos(a) + rnd.uniform(-.03, .03), r * sin(a), .05, rnd.uniform(0, 360)), 'Knochen', k, .55, 2, 0)
    for k in range(7):
        a = k * 2 * pi / 7 + pi / 2
        for t in [i / 6 for i in range(1, 6)]: q = a + .30 * sin(t * pi); r = 1.55 + 1.2 * t; brocken(.075, M(r * cos(q), r * sin(q), .05), 'Knochen', k * 9 + int(t * 6), .55, 2, 0)

def S_Pfeiler():
    rnd.seed(8); z = 0
    for k in range(6): r = .74 - k * .085; brocken(r, M(rnd.uniform(-.10, .10) * k * .5, rnd.uniform(-.08, .08) * k * .5, .35 + k * .80, rnd.uniform(0, 360)), saat=50 + k, streck=1.15)
    for k in range(6): a = rnd.uniform(0, 6.28); brocken(rnd.uniform(.12, .28), M(.75 * cos(a), .75 * sin(a), .05), saat=60 + k, stufe=3, streck=.8)
def S_PfeilerBruch():
    rnd.seed(9)
    for k in range(3): brocken(.70 - k * .14, M(rnd.uniform(-.1, .1), rnd.uniform(-.1, .1), .3 + k * .5, rnd.uniform(0, 360)), saat=70 + k)
    for k in range(7): a = rnd.uniform(0, 6.28); brocken(rnd.uniform(.12, .34), M(.85 * cos(a), .85 * sin(a), .06), saat=80 + k, stufe=3, streck=.8)
def S_Saeule(): S_Pfeiler()
def S_Feuerbecken(): # Lagerfeuer aus Treibholz
    rnd.seed(10)
    for k in range(11): a = k / 11 * 2 * pi; brocken(rnd.uniform(.11, .16), M(.52 * cos(a), .52 * sin(a), .06, rnd.uniform(0, 360)), saat=90 + k, stufe=3, streck=.8)
    for k in range(6): a = k * pi / 3 + rnd.uniform(-.2, .2); rohr([(.46 * cos(a), .46 * sin(a), .06), (.22 * cos(a) + .02, .22 * sin(a), .30), (-.05 * cos(a), -.05 * sin(a), .60 + .05 * (k % 3))], lambda t: .055 - .02 * t, 'Treibholz', 7)
    for k in range(9): fels(rnd.uniform(.05, .10), 'Glut', M(rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), .08), 2, .4, k)
def S_Bogentor(): # zwei Paare Walrippen über dem Durchgang, 4 m lichte Weite
    rnd.seed(11)
    for y, g in ((-.28, 1.), (.42, .9)):
        for s in (-1, 1): rohr([(s * (2.25 * cos(t * 1.38) ** .62 + .1 * (1 - t)), y + .16 * sin(t * 3), -.3 + 4.9 * g * sin(t * 1.38) ** .9) for t in [i / 22 for i in range(23)]], lambda t: .19 * (1 - .72 * t) + .03 * sin(t * 20) * (1 - t), 'Knochen', 10, flach=.7)
    for s in (-1, 1):
        for k in range(4): a = rnd.uniform(0, 6.28); brocken(rnd.uniform(.22, .42), M(s * 2.35 + .3 * cos(a), .5 * sin(a), .08, rnd.uniform(0, 360)), saat=100 + k + s, stufe=3)
def S_Kokon(): # Tangbüschel
    rnd.seed(12)
    for k in range(16):
        a = rnd.uniform(0, 6.28); L = rnd.uniform(.5, 1.25); b = rnd.uniform(.25, .7); blatt(L, rnd.uniform(.04, .08), 'Tang', M(.12 * cos(a), .12 * sin(a), -.03, math.degrees(a) - 90, rnd.uniform(-24, -4)), .006, b)
def S_Gras():
    rnd.seed(13)
    for k in range(34): a = rnd.uniform(0, 6.28); r = rnd.uniform(0, .28); blatt(rnd.uniform(.35, .85), .013, 'Tang', M(r * cos(a), r * sin(a), -.03, rnd.uniform(0, 360), rnd.uniform(-20, 5)), .003, rnd.uniform(.2, .8))
def S_Netz(): # zerrissenes Segeltuch, hängt über dem Fels
    bm = bmesh.new(); n = 18; G = []
    for j in range(n + 1):
        z = []
        for i in range(n + 1): x, y = -1 + 2 * i / n, j / n; riss = .25 + .5 * abs(noise.noise(Vector((x * 2.2, 3.3, 0)))) + .35 * abs(sin(x * 9)) * .4; q = -y * (2.1 - riss); z.append(bm.verts.new((x * (1 - .12 * y), .12 * sin(x * 7 + y * 2) + .10 * noise.noise(Vector((x * 2, y * 3, 7))) + .22 * y, 1 + q)))
        G.append(z)
    for j in range(n):
        for i in range(n): bm.faces.new((G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]))
    H.ab(bm, 'Segel', None, True); rohr([(-1.15, .02, 1.02), (0, -.02, .98), (1.2, .02, 1.05)], .045, 'Treibholz', 8)
def S_Treppe(): # Felsstufen unter die Zunge
    rnd.seed(14)
    for k in range(9): stein(2.7, .50, .34, 'Klippe', M(rnd.uniform(-.06, .06), -1.75 + k * .42, -.33 - k * .27, rnd.uniform(-3, 3)), .05, .035)
    for s in (-1, 1):
        for k in range(6): brocken(.62, M(s * 1.65, -1.7 + k * .72, -.25 - k * .12, k * 50), saat=110 + k + s, streck=1.0)
        stein(.5, 4.0, 3.2, 'Klippe', M(s * 1.7, 0, -3.4), 0, 0)
    stein(3.4, .3, 3.2, 'Leere', M(0, 2.0, -3.1), 0, 0)

TEILE = [S_WandA, S_WandB, S_WandNische, S_WandBruch, S_WandNiedrig, S_BodenA, S_BodenB, S_BodenC, S_BodenD, S_BodenSiegel, S_Pfeiler, S_PfeilerBruch, S_Saeule, S_Feuerbecken, S_Bogentor, S_Kokon, S_Gras, S_Netz, S_Treppe]
if __name__ == '__main__':
    H.neu(); fertig = []
    for i, f in enumerate(TEILE):
        rnd.seed(i); f(); o = H.fuege(f.__name__); fertig.append(o)
        for q in o.data.polygons: q.use_smooth = True
        o.data.set_sharp_from_angle(angle=radians(42))
        if len(o.data.polygons) > 7000: bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = 7000 / len(o.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
    for o in fertig: print('##', o.name, len(o.data.polygons), [round(x, 2) for x in o.dimensions])
    if 'Bild' in sys.argv:
        s = bpy.context.scene
        for i, o in enumerate(fertig): o.location = ((i % 7) * 6, -(i // 7) * 8, 0)
        cam = bpy.data.objects.new('K', bpy.data.cameras.new('K')); s.collection.objects.link(cam); cam.location = (18, -40, 24); cam.rotation_euler = (radians(55), 0, 0); cam.data.lens = 33; s.camera = cam
        for e, r, c in ((4, (50, 0, 35), (.9, .95, 1)), (1.6, (60, 0, -120), (1, .7, .5))): l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'SUN')); l.data.energy = e; l.data.color = c; l.rotation_euler = [radians(x) for x in r]; s.collection.objects.link(l)
        s.world = bpy.data.worlds.new('W'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.10, .12, .16, 1); s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = 1700, 950; s.render.filepath = '/tmp/strand.png'; bpy.ops.render.render(write_still=True)
    else:
        for o in fertig:
            for q in bpy.context.selected_objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.transform(Matrix.Rotation(pi, 4, 'Z'))
            bpy.ops.export_scene.fbx(filepath=H.OUT + o.name + '.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
