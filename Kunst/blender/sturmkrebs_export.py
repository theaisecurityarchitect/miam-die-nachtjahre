"""Baut die Alte der Brandung (Entwurf: claude.ai, siehe sturmkrebs.py), rendert ein Prüfbild und exportiert die Einzelteile."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sturmkrebs
from mathutils import Vector, Matrix
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
if 'Bild' in sys.argv: sturmkrebs.preview(); obs = []
else: obs = sturmkrebs.build()
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/Nachtjahre/Bausatz/'))
print('SLOTS', [[m.name for m in o.data.materials] for o in obs], 'UV', [len(o.data.uv_layers) for o in obs])
if 'Bild' in sys.argv:
    s = bpy.context.scene
    for n, c, e in (('Panzer', (.03, .045, .06, 1), 0), ('Glut', (.1, .5, .9, 1), 4), ('Fleisch', (.3, .2, .17, 1), 0)):
        m = bpy.data.materials[n]; m.use_nodes = True; q = m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = c; q.inputs['Roughness'].default_value = .3; q.inputs['Emission Color'].default_value = c; q.inputs['Emission Strength'].default_value = e
    cam = bpy.data.objects.new('K', bpy.data.cameras.new('K')); bpy.context.collection.objects.link(cam); cam.location = (0.6, -7.6, 6.2); cam.rotation_euler = (Vector((0, .1, .8)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 45; s.camera = cam
    for p, e, f in (((3, -4, 5), 900, (1, .75, .5)), ((-5, 3, 4), 900, (.45, .5, 1))):
        l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'AREA')); l.data.energy = e; l.data.color = f; l.data.size = 3; l.location = p; l.rotation_euler = (Vector((0, 0, 1)) - l.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(l)
    bpy.ops.mesh.primitive_plane_add(size=30)
    s.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in s.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    s.render.resolution_x, s.render.resolution_y = 1200, 800; s.render.filepath = '/tmp/sturmkrebs.png'; bpy.ops.render.render(write_still=True)
else:
    for o in obs: o.parent = None
    for o in obs:
        o.matrix_world = Matrix.Identity(4)
        for q in bpy.data.objects: q.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=f'{OUT}/Krebs{o.name}.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
