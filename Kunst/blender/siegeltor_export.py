"""Siegelring, Glutschrein und Säule (Entwurf: claude.ai, siehe siegeltor.py) für den Bausatz: Namen, Maßstab der Texturen, weniger Dreiecke."""
import bpy, bmesh, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import siegeltor
from mathutils import Matrix
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
siegeltor.SPREAD = False
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/Nachtjahre/Bausatz/'))
for o, name, anteil in zip(siegeltor.build(), ('Siegelring', 'Glutschrein', 'Saeule'), (.5, .5, .22)):
    o.name = name; o.parent = None; o.matrix_world = Matrix.Identity(4)
    if name == 'Glutschrein':  # die Flamme kommt im Spiel aus Teilchen
        bm = bmesh.new(); bm.from_mesh(o.data); g = [i for i, m in enumerate(o.data.materials) if m.name == 'Glut'][0]
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == g and f.calc_center_median().z > 1.2], context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.transform(Matrix.Scale(1.3, 4))
    bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = anteil; bpy.ops.object.modifier_apply(modifier='d')
    me = o.data; uv = me.uv_layers.active.data
    for f in me.polygons:
        n = [abs(x) for x in f.normal]; a = n.index(max(n))
        for l in f.loop_indices: c = me.vertices[me.loops[l].vertex_index].co; uv[l].uv = [(c.y, c.z), (c.x, c.z), (c.x, c.y)][a][0] * .5, [(c.y, c.z), (c.x, c.z), (c.x, c.y)][a][1] * .5
    for m in me.materials:
        if m.name == 'Stein': m.name = 'Werkstein'
    for q in bpy.data.objects: q.select_set(False)
    me.transform(Matrix.Rotation(3.14159265, 4, 'Z')); o.select_set(True); print('TEIL', name, len(me.polygons), [round(x, 2) for x in o.dimensions], [m.name for m in me.materials])
    bpy.ops.export_scene.fbx(filepath=f'{OUT}/{name}.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
