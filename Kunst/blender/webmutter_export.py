"""Baut die Webmutter (Entwurf: claude.ai, siehe webmutter.py), rendert ein Prüfbild und exportiert die Einzelteile."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import webmutter
from mathutils import Vector, Matrix
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
obs = webmutter.build()
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/Nachtjahre/Bausatz/'))
print('SLOTS', [[m.name for m in o.data.materials] for o in obs], 'UV', [len(o.data.uv_layers) for o in obs])
if 'Bild' in sys.argv:
    s = bpy.context.scene; body, coxa = obs[0], obs[2]
    k = body['leg_sockets']
    for i in range(8):
        if i == 1: continue
        kop = {}
        for o in obs[2:]:
            c = o.copy(); bpy.context.collection.objects.link(c); kop[o] = c
        kop[obs[3]].parent = kop[obs[2]]; kop[obs[4]].parent = kop[obs[3]]
        kop[obs[2]].location = Vector(k[i*4:i*4+3]); kop[obs[2]].rotation_euler = (0, 0, math.radians(k[i*4+3]))
    cam = bpy.data.objects.new('K', bpy.data.cameras.new('K')); bpy.context.collection.objects.link(cam); cam.location = (4.6, -6.2, 4.4); cam.rotation_euler = (Vector((0, .1, .8)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 45; s.camera = cam
    for p, e, f in (((3, -4, 5), 900, (1, .75, .5)), ((-5, 3, 4), 900, (.45, .5, 1))):
        l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'AREA')); l.data.energy = e; l.data.color = f; l.data.size = 3; l.location = p; l.rotation_euler = (Vector((0, 0, 1)) - l.location).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(l)
    bpy.ops.mesh.primitive_plane_add(size=30)
    s.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in s.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    s.render.resolution_x, s.render.resolution_y = 1200, 800; s.render.filepath = '/tmp/webmutter.png'; bpy.ops.render.render(write_still=True)
else:
    for o in obs: o.parent = None
    for o in obs:
        o.matrix_world = Matrix.Identity(4)
        for q in bpy.data.objects: q.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=f'{OUT}/Spinne{o.name}.fbx', use_selection=True, object_types={'MESH'}, bake_anim=False, apply_scale_options='FBX_SCALE_ALL', bake_space_transform=True, mesh_smooth_type='FACE')
