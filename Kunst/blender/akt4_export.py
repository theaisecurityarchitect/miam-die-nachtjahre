"""Exportiert die vier Entwürfe von claude.ai für Akt IV: drache.py, echse.py (Einzelteile mit Gelenk im Ursprung), berggut.py (Stollen), taurostogut.py (Waldfeste).
blender -b --factory-startup -P akt4_export.py -- [drache|echse|berggut|taurostogut] [Bild]   (Bild: Vorschau nach /tmp/<name>.png statt Export)"""
import bpy, sys, os, importlib
from math import radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix, Vector
NAMEN = {'drache': {}, 'echse': {}, 'berggut': {'Goldhort': 'B_Siegelring', 'Grubenfeuer': 'B_Glutschrein', 'Stollentor': 'B_Siegeltuer', 'Lore': 'B_Grab', 'Goldhaufen': 'B_Schutt'},
         'taurostogut': {'Kettenbuehne': 'T_Siegelring', 'Kettenwinde': 'T_Glutschrein', 'Waldtor': 'T_Siegeltuer', 'Waldhalle': 'T_Haus', 'Kaefigwagen': 'T_Grab', 'Speerstaender': 'T_Schutt'}}
TIER = ('drache', 'echse')  # Wesen schauen nach +Z, Bauteile nach -Z
FARBEN = {'Schuppen': (.62, .14, .04), 'Bauch': (.75, .48, .22), 'Haut': (.42, .06, .03), 'Horn': (.14, .10, .07), 'Glut': (1, .4, .05), 'Fleisch': (.3, .06, .05), 'Gold': (.9, .6, .15), 'Holz': (.2, .12, .07), 'Eisen': (.12, .11, .11), 'Eiche': (.2, .13, .08), 'Seil': (.45, .36, .22), 'Silber': (.75, .78, .82), 'Bronze': (.5, .32, .14), 'Schiffsholz': (.5, .44, .34), 'Leder': (.3, .12, .07), 'Banner': (.42, .03, .025), 'Fels': (.16, .13, .11), 'Kristall': (.2, .5, .7), 'Dach': (.08, .11, .16), 'Fenster': (1, .55, .2), 'Laub': (.10, .16, .04)}
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/Nachtjahre/Bausatz/')); arg = sys.argv[sys.argv.index('--') + 1:]; bild = 'Bild' in arg
for m in [a for a in arg if a in NAMEN]:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    teile = importlib.import_module(m).build(); teile = list(teile.values()) if isinstance(teile, dict) else list(teile); x = 0
    for i, o in enumerate(teile):
        n = o.name.split('.')[0]; o.parent = None; o.matrix_world = Matrix.Identity(4); me = o.data; uv = (me.uv_layers.active or me.uv_layers.new()).data; k = .9 if m in TIER else .55
        for f in me.polygons:
            q = [abs(v) for v in f.normal]; a = q.index(max(q))
            for l in f.loop_indices: c = me.vertices[me.loops[l].vertex_index].co; uv[l].uv = [v * k for v in [(c.y, c.z), (c.x, c.z), (c.x, c.y)][a]]
        g = [[round(h(v.co[j] for v in me.vertices), 2) for h in (min, max)] for j in range(3)]
        if bild:
            for s in me.materials: s.use_nodes = True; b = s.node_tree.nodes.get('Principled BSDF'); f = FARBEN.get(s.name.split('.')[0], (1, 0, 1)); b and b.inputs['Base Color'].__setattr__('default_value', (*f, 1))
            o.location = (x - g[0][0], 0, -min(0, g[2][0])); x += g[0][1] - g[0][0] + .6
        else:
            for q in bpy.data.objects: q.select_set(False)
            o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.material_slot_remove_unused(); m not in TIER and me.transform(Matrix.Rotation(radians(180), 4, 'Z'));  # Figuren schauen nach +Z, Bauteile nach -Z
            ziel = NAMEN[m].get(n, n)
            bpy.ops.export_scene.fbx(filepath=f'{OUT}/{ziel}.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
        print('TEIL', n, sum(len(p.vertices) - 2 for p in me.polygons), g, [s.name for s in me.materials])
    if bild:
        s = bpy.context.scene; mitte = Vector((x / 2 - .3, 0, 1.4)); weit = x * .86 + 2
        for p, e, f in (((4, -6, 6), 1, (1, .85, .65)), ((-6, -1, 5), .5, (.6, .72, 1))): l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'SUN')); l.data.energy = e * 4; l.data.color = f; l.rotation_euler = (-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(l)
        k = bpy.data.objects.new('K', bpy.data.cameras.new('K')); s.collection.objects.link(k); k.location = mitte + Vector((.45, -1, .42)).normalized() * weit; k.rotation_euler = (mitte - k.location).to_track_quat('-Z', 'Y').to_euler(); k.data.lens = 40; s.camera = k; s.world = bpy.data.worlds.new('W'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.13, .14, .16, 1)
        s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = 1500, 800; s.render.filepath = f'/tmp/{m}.png'; bpy.ops.render.render(write_still=True)
