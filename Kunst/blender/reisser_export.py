"""Baut den Reißer (Entwurf: claude.ai, siehe reisser.py) und exportiert die Einzelteile, jedes mit dem Gelenk im Ursprung. Mit '-- Bild' ein Prüfbild nach /tmp/reisser.png."""
import bpy, sys, os
from math import radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reisser
from mathutils import Matrix, Vector
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/Nachtjahre/Bausatz/'))
if 'Bild' in sys.argv:
    reisser.preview(reisser.build()); s = bpy.context.scene; bpy.context.view_layer.update()
    for n, c in (('Fell', (.12, .09, .07, 1)), ('Haut', (.16, .10, .09, 1)), ('Horn', (.4, .33, .22, 1)), ('Glut', (1, .5, .1, 1)), ('Fleisch', (.3, .05, .04, 1))):
        m = bpy.data.materials.get(n)
        if m: m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = c
    for i, (ort, ziel) in enumerate((((3.4, -3.6, 2.2), (0, 0, .8)), ((-4.4, 0, 1.4), (0, 0, .75)))):
        k = bpy.data.objects.new('K', bpy.data.cameras.new('K')); s.collection.objects.link(k); k.location = ort; k.rotation_euler = (Vector(ziel) - k.location).to_track_quat('-Z', 'Y').to_euler(); k.data.lens = 45; s.camera = k
        if i == 0:
            for p, e, f in (((3, -4, 5), 700, (1, .8, .6)), ((-5, 1, 4), 600, (.6, .7, 1))): l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'AREA')); l.data.energy = e; l.data.color = f; l.data.size = 3; l.location = p; l.rotation_euler = (Vector((0, 0, .8)) - l.location).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(l)
        s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x, s.render.resolution_y = 1000, 750; s.render.filepath = f'/tmp/reisser{i}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
for o in reisser.build():
    o.parent = None; o.matrix_world = Matrix.Identity(4); me = o.data; uv = (me.uv_layers.active or me.uv_layers.new()).data
    for f in me.polygons:
        n = [abs(q) for q in f.normal]; a = n.index(max(n))
        for l in f.loop_indices: c = me.vertices[me.loops[l].vertex_index].co; uv[l].uv = [q * .9 for q in [(c.y, c.z), (c.x, c.z), (c.x, c.y)][a]]
    me.transform(Matrix.Rotation(radians(180), 4, 'Z'))
    for q in bpy.data.objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.material_slot_remove_unused(); print('TEIL', o.name, sum(len(p.vertices) - 2 for p in me.polygons), [[round(g(v.co[i] for v in me.vertices), 2) for g in (min, max)] for i in range(3)], [m.name for m in me.materials])
    bpy.ops.export_scene.fbx(filepath=f'{OUT}/{o.name}.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
