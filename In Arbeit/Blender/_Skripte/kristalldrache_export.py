# Export Kristalldrache fuer Roblox: alle KD_-Meshes vereinen, nach Material trennen
# (Panzer / Kristall+Augen / Haut), je Teil max. 18000 Dreiecke, eine FBX + Atlas-PNG.
# Headless: blender -b <Tier>/<tier>.blend --python kristalldrache_export.py -- <Zielordner> [PREFIX tiername]
# (gilt fuer alle Kristall-Tiere aus kristall_basis.py; Standard KD / kristalldrache)
import bpy, bmesh, sys, os, shutil
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGS[0]
PREFIX = ARGS[1] if len(ARGS) > 1 else "KD"
TIER = ARGS[2] if len(ARGS) > 2 else "kristalldrache"
D = bpy.data; C = bpy.context
GRENZE = 18000
GRUPPE = {0: "Panzer", 1: "Kristall", 3: "Kristall", 2: "Haut", 4: "Gold"}

quellen = [o for o in D.objects if o.type == "MESH" and o.name.startswith(PREFIX + "_")]
bm_g = {}
for o in quellen:
    me = o.data
    for p in me.polygons:
        pass
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    uv = bm.loops.layers.uv.active
    for f in bm.faces:
        g = GRUPPE.get(f.material_index, "Panzer")
        bm_g.setdefault(g, []).append(([l.vert.co.copy() for l in f.loops], [l[uv].uv.copy() for l in f.loops]))
    bm.free()

mat = D.materials.get(PREFIX + "_Panzer")
neu = []
for g, faces in bm_g.items():
    teile = [faces[i:i + GRENZE] for i in range(0, len(faces), GRENZE)]
    for k, fl in enumerate(teile):
        name = g if len(teile) == 1 else f"{g}_{k + 1}"
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
        for vs, uvs in fl:
            try:
                f = bm.faces.new([bm.verts.new(v) for v in vs])
            except ValueError:
                continue
            for l, u in zip(f.loops, uvs): l[uvl].uv = u
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        me = D.meshes.new(name); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = False
        me.materials.append(mat)
        ob = D.objects.new(name, me); C.scene.collection.objects.link(ob)
        neu.append(ob); print(f"TEIL {name}: {len(me.polygons)} Dreiecke")

for o in C.scene.objects: o.select_set(False)
for o in neu: o.select_set(True)
C.view_layer.objects.active = neu[0]
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, TIER + ".fbx"), use_selection=True,
                         apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y")
shutil.copy(os.path.join(os.path.dirname(D.filepath), TIER + "_atlas.png"), os.path.join(OUT, TIER + "_atlas.png"))
print("EXPORT FERTIG")
