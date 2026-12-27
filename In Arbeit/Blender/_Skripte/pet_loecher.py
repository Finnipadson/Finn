"""pet_loecher.py - sucht Loecher im exportierten FBX: Stellen, an denen Roblox (nur Vorderseiten) den Hintergrund zeigt, obwohl dort Modell ist.
blender -b --factory-startup --python pet_loecher.py -- <x.fbx> <bild.png> [Breite 0..1 = nur oberer Teil des Modells]   -> LOCH <Pixel gesamt> + Bild der schlechtesten Ansichten (Loch = magenta)"""
import bpy, sys, math, os
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_homefile(use_empty=True); bpy.ops.import_scene.fbx(filepath=a[0]); sc = bpy.context.scene
P = [o.matrix_world @ Vector(c) for o in sc.objects if o.type == "MESH" for c in o.bound_box]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); m = (lo + hi) / 2
for mt in bpy.data.materials: mt.use_backface_culling = True
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = (hi - lo).length * 1.02; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); sc.camera = o; sc.world = sc.world or bpy.data.worlds.new("w")
r = sc.render; r.engine = "BLENDER_WORKBENCH"; s = sc.display.shading; s.light = "STUDIO"; s.color_type = "TEXTURE"; r.film_transparent = True; r.resolution_x = r.resolution_y = 700; sc.view_settings.view_transform = "Standard"; sc.display.render_aa = "OFF"
def bild(cull):
    s.show_backface_culling = cull; f = a[1] + ".tmp.png"; r.filepath = f; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(f); x = np.array(i.pixels[:]).reshape(700, 700, 4); bpy.data.images.remove(i); os.remove(f); return x
Z = []
for el in (-15, 5, 25, 50):
    for az in range(0, 360, 30):
        A, E = math.radians(az), math.radians(el); d = Vector((math.sin(A) * math.cos(E), -math.cos(A) * math.cos(E), math.sin(E))); o.location = m + d * 20; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        k = bild(True); v = bild(False); h = (v[..., 3] > .5) & (k[..., 3] < .5); n = h[1:-1, 1:-1] & h[:-2, 1:-1] & h[1:-1, :-2]; k[~(k[..., 3] > .5)] = (.93, .94, .97, 1); k[h] = (1, 0, 1, 1); Z.append((int(n.sum()), az, el, k))
Z.sort(key=lambda z: -z[0]); print("LOCH", os.path.basename(a[0]), sum(z[0] for z in Z), [z[:3] for z in Z[:6]])
g = np.concatenate([z[3] for z in Z[:4]], 1); i = bpy.data.images.new("g", g.shape[1], 700); i.pixels = g.ravel().tolist(); i.filepath_raw = a[1]; i.file_format = "PNG"; i.save()
