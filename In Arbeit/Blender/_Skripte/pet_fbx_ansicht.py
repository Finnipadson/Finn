"""pet_fbx_ansicht.py - zeigt das exportierte FBX so, wie Roblox es zeichnet (nur Vorderseiten). blender -b --factory-startup --python pet_fbx_ansicht.py -- <x.fbx> <bild.png> [azimut]"""
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_homefile(use_empty=True); bpy.ops.import_scene.fbx(filepath=a[0]); sc = bpy.context.scene
P = [o.matrix_world @ Vector(c) for o in sc.objects if o.type == "MESH" for c in o.bound_box]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); m = (lo + hi) / 2
for mt in bpy.data.materials: mt.use_backface_culling = True
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = max(hi - lo) * 1.15; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); az, el = math.radians(float(a[2]) if len(a) > 2 else 35), math.radians(12)
d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); o.location = m + d * 20; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); sc.camera = o
if not sc.world: sc.world = bpy.data.worlds.new("w")
r = sc.render; r.engine = "BLENDER_WORKBENCH"; s = sc.display.shading; s.light = "STUDIO"; s.color_type = "TEXTURE"; s.show_backface_culling = True; r.resolution_x = r.resolution_y = 500; r.filepath = a[1]; sc.view_settings.view_transform = "Standard"; bpy.ops.render.render(write_still=True)
