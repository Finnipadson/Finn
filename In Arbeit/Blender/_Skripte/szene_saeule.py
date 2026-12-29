# Steinsaeule der Enthuellungs-Szene "Beschwoerung der Goetter" nach Konzepte/cutscene-goetter/bild-09-saeule. 10 Einheiten hoch, Front -Y.
# Teile: Stein, Gold, Moos, Zeichen1-6 (Neon, eigener Ursprung in der Mitte), Brocken. Aufruf: blender -b --python szene_saeule.py -- <ausgabe-ordner>
import bpy, bmesh, sys, random, math
from mathutils import Vector, Matrix
O = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
R = random.Random(4)
def quader(bm, c, g, f=.07, dreh=None):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1)
    bmesh.ops.scale(b, vec=g, verts=b.verts)
    if f: bmesh.ops.bevel(b, geom=list(b.edges), offset=f, segments=1, affect="EDGES")
    if dreh: bmesh.ops.rotate(b, matrix=dreh, verts=b.verts)
    bmesh.ops.translate(b, vec=c, verts=b.verts)
    m = bpy.data.meshes.new("t"); b.to_mesh(m); b.free(); bm.from_mesh(m); bpy.data.meshes.remove(m)
def fertig(name, bm, uv=3.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    l = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for x in f.loops: p = x.vert.co; x[l].uv = ((p.y, p.x, p.x)[a] / uv, (p.z, p.z, p.y)[a] / uv)
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); return o
def reihe(bm, z, h, b, n, versatz=0):   # Ring aus Bloecken: n je Seite, duenne Fugen
    if n == 1: quader(bm, (0, 0, z + h / 2), (b, b, h - .03), .1); return
    quader(bm, (0, 0, z + h / 2), (b - .16, b - .16, h), 0)
    s = b / n
    for i in range(n):
        for j in range(n):
            if 0 < i < n - 1 and 0 < j < n - 1: continue
            w = R.uniform(-.02, .03)
            quader(bm, (-b / 2 + s * (i + .5), -b / 2 + s * (j + .5), z + h / 2), (s - .04 + w, s - .04 + w, h - .04), .08)
stein = bmesh.new(); z = 0
for h, b, n in ((1.0, 5.2, 3), (.62, 4.1, 3), (.55, 3.2, 2), (1.35, 2.5, 2), (1.25, 2.4, 2), (2.9, 2.5, 1), (.5, 2.3, 2)): reihe(stein, z, h, b, n); z += h
# z = 8.17: Goldband, Hals, Kapitell
gold = bmesh.new(); quader(gold, (0, 0, 8.42), (2.85, 2.85, .5), .06); quader(gold, (0, 0, 8.16), (2.62, 2.62, .16), .03)
reihe(stein, 8.62, .34, 2.4, 2); reihe(stein, 8.94, 1.06, 3.7, 3)
for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): quader(stein, (x * 1.62, y * 1.62, 9.46), (.6, .6, 1.18), .1)
fertig("Stein", stein); fertig("Gold", gold, 2)
moos = bmesh.new()
def ranke(x, y, z, n, b, runter):   # Buendel aus Wuerfeln, haengt nach unten schmaler werdend
    for k in range(n):
        t = k / n; g = R.uniform(.22, .36)
        lang = R.gauss(0, b * (1 - .75 * t)); tief = R.uniform(-.06, .1)
        q = Vector((x, y, z - runter * t))
        if abs(y) > abs(x): q += Vector((lang, math.copysign(tief, y), 0))
        else: q += Vector((math.copysign(tief, x), lang, 0))
        quader(moos, q, (g, g, g * R.uniform(.7, 1.1)), .03)
for _ in range(34): quader(moos, (R.uniform(-1.75, 1.75), R.uniform(-1.75, 1.75), 10.06 + R.uniform(0, .12)), (R.uniform(.3, .6),) * 2 + (R.uniform(.14, .3),), .04)
for x, y, zz, n, b, r in ((-1.2, -1.92, 10, 13, .4, 1.3), (1.3, -1.92, 10, 17, .45, 2.0), (-1.92, -.8, 10, 14, .45, 1.6), (1.92, .5, 10, 12, .5, 1.3), (.2, 1.92, 10, 14, .6, 1.5), (-1.29, -1.0, 7.9, 9, .16, 1.4), (.8, -1.3, 4.1, 13, .3, 1.5), (-1.3, .3, 3.6, 10, .4, 1.4), (-1.9, -2.6, .9, 8, .4, .8), (1.7, -2.1, 1.6, 8, .4, .6), (2.6, .4, .9, 7, .5, .7)): ranke(x, y, zz, n, b, r)
fertig("Moos", moos, 2)
# Zeichen: Rechtecke (x0, y0, x1, y1) in einem Feld 0..11
raute = [(5 + d, 0 + a, 6 + d, 1 + a + .5) for d, a in ()]
for k in range(6): raute += [(5 - k, k, 6 - k, k + 1.35), (5 + k, k, 6 + k, k + 1.35), (5 - k, 10 - k - .35, 6 - k, 11 - k), (5 + k, 10 - k - .35, 6 + k, 11 - k)]
Z = [raute,
     [(1, 0, 10, 1.6), (1, 0, 2.6, 11), (1, 9.4, 10, 11), (8.4, 0, 10, 4.2), (5, 2.9, 10, 4.2), (4.6, 2.9, 6.1, 7.6), (4.6, 6.3, 10, 7.6), (8.4, 6.3, 10, 11)],
     [(1, 0, 10, 1.5), (1, 0, 2.5, 11), (1, 9.5, 10, 11), (8.5, 3, 10, 11), (4, 3, 10, 4.5), (4, 3, 5.5, 8), (4, 6.6, 7.4, 8), (6.2, 5.4, 7.4, 8)],
     [(1, 0, 10, 1.5), (8.5, 0, 10, 11), (1, 9.5, 10, 11), (1, 3, 2.5, 11), (1, 3, 7, 4.5), (5.5, 3, 7, 8), (3.6, 6.6, 7, 8), (3.6, 5.4, 4.8, 8)],
     [(.5, 0, 10.5, 1.5), (.5, 9.5, 10.5, 11), (.5, 0, 2, 11), (9, 0, 10.5, 11), (3.4, 3, 7.6, 4.3), (3.4, 6.7, 7.6, 8), (3.4, 3, 4.7, 8), (6.3, 3, 7.6, 8)],
     [(0, 4, 7, 5.3), (0, 9.7, 7, 11), (0, 4, 1.3, 11), (5.7, 4, 7, 11), (4, 0, 11, 1.3), (4, 5.7, 11, 7), (4, 0, 5.3, 7), (9.7, 0, 11, 7)]]
for i, q in enumerate(Z):
    b = bmesh.new(); s = .175
    for x0, y0, x1, y1 in q: quader(b, (((x0 + x1) / 2 - 5.5) * s, 0, ((y0 + y1) / 2 - 5.5) * s * 1.12), ((x1 - x0) * s, .12, (y1 - y0) * s * 1.12), 0)
    fertig("Zeichen%d" % (i + 1), b)
b = bmesh.new(); quader(b, (0, 0, 0), (2, 1.8, 1.6), .22)
for v in b.verts: v.co += Vector([R.uniform(-.07, .07) for _ in range(3)])
fertig("Brocken", b)
for o in bpy.data.objects: print(o.name, tuple(round(x, 2) for x in o.dimensions), len(o.data.polygons))
bpy.ops.export_scene.fbx(filepath=O + "/szene_saeule.fbx", object_types={"MESH"}, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_UNITS", add_leaf_bones=False, mesh_smooth_type="FACE")
# Vorschau
C = {"Stein": (.68, .47, .29), "Gold": (.95, .6, .06), "Moos": (.16, .36, .02), "Brocken": (.68, .47, .29)}
for o in bpy.data.objects:
    m = bpy.data.materials.new(o.name); m.use_nodes = True; p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = C.get(o.name, (1, .5, .05)) + (1,); o.data.materials.append(m)
    if o.name[:4] == "Zeic": o.location = (0, -1.28, 6.22) if o.name[-1] == "3" else (3.4 + 2.2 * int(o.name[-1]), 0, 6)
    if o.name == "Brocken": o.location = (8, 0, 2)
c = bpy.data.objects.new("K", bpy.data.cameras.new("K")); bpy.context.collection.objects.link(c); c.location = (13, -24, 9); c.rotation_euler = (Vector((6, 0, 5)) - c.location).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.camera = c
l = bpy.data.objects.new("L", bpy.data.lights.new("L", "SUN")); l.data.energy = 4; l.rotation_euler = (.8, .2, .5); bpy.context.collection.objects.link(l)
s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = 900, 560; s.render.filepath = O + "/_saeule.png"
s.world = bpy.data.worlds.new("W"); s.world.color = (.4, .4, .45); bpy.ops.render.render(write_still=True)
