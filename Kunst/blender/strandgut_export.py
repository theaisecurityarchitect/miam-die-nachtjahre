"""Schwanenwrack, Lampe, Boot, Treibgut und Plankentor (Entwurf: claude.ai, siehe strandgut.py) für den Strandbausatz. Mit '-- Bild' ein Vorschaubild nach /tmp/strandgut.png."""
import bpy, sys, os
from math import radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import strandgut
from mathutils import Matrix, Vector
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/Nachtjahre/Bausatz/'))
teile = strandgut.build()
if 'Bild' in sys.argv:
    x = 0
    for o in teile: b = [v.co.x for v in o.data.vertices]; o.location.x = x - min(b); x += max(b) - min(b) + .8
    sc = bpy.context.scene; k = bpy.data.objects.new('k', bpy.data.cameras.new('k')); sc.collection.objects.link(k); sc.camera = k; k.location = (x / 2 + 3, -17, 7.5); k.rotation_euler = (Vector((x / 2, 0, 1.9)) - k.location).to_track_quat('-Z', 'Y').to_euler(); k.data.lens = 32
    for p, e, f in (((x / 2 - 6, -9, 10), 2600, (1, .9, .8)), ((x / 2 + 9, 5, 8), 2000, (.5, .7, 1))): l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); l.data.energy = e; l.data.size = 5; l.data.color = f; l.location = p; l.rotation_euler = (Vector((x / 2, 0, 1)) - l.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l)
    sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = 1900; sc.render.resolution_y = 800; sc.render.filepath = '/tmp/strandgut.png'; bpy.ops.render.render(write_still=True); sys.exit()
for o, name in zip(teile, ('S_Siegelring', 'S_Glutschrein', 'S_Grab', 'S_Schutt', 'S_Siegeltuer')):
    o.name = name; o.parent = None; o.matrix_world = Matrix.Identity(4); me = o.data; uv = me.uv_layers.active.data
    if name == 'S_Siegeltuer': me.transform(Matrix.Scale(1.05, 4))
    for f in me.polygons:
        n = [abs(q) for q in f.normal]; a = n.index(max(n))
        for l in f.loop_indices: c = me.vertices[me.loops[l].vertex_index].co; uv[l].uv = [q * .5 for q in [(c.y, c.z), (c.x, c.z), (c.x, c.y)][a]]
    for m in me.materials: m.name = {'Glut': 'Kristall', 'Fels': 'Klippe' if name == 'S_Glutschrein' else 'Sand', 'Klippe': 'Sand', 'Sand': 'Klippe' if name == 'S_Glutschrein' else 'Sand'}.get(m.name, m.name)
    for q in bpy.data.objects: q.select_set(False)
    me.transform(Matrix.Rotation(radians(90 if name == 'S_Grab' else 180), 4, 'Z'))
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.material_slot_remove_unused(); lo = [min(v.co[i] for v in me.vertices) for i in range(3)]; hi = [max(v.co[i] for v in me.vertices) for i in range(3)]
    print('TEIL', name, sum(len(p.vertices) - 2 for p in me.polygons), 'Dreiecke', [round(q, 2) for q in lo], [round(q, 2) for q in hi], [m.name for m in me.materials])
    g = [i for i, m in enumerate(me.materials) if m.name == 'Kristall']
    if g: z = [me.vertices[v].co for p in me.polygons if p.material_index == g[0] for v in p.vertices]; print('  Kristall z', round(min(q.z for q in z), 2), round(max(q.z for q in z), 2), 'x', round(sum(q.x for q in z) / len(z), 2), 'y', round(sum(q.y for q in z) / len(z), 2))
    bpy.ops.export_scene.fbx(filepath=f'{OUT}/{name}.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
