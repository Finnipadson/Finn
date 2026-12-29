# Meteorit und Krater der Enthuellungs-Szene "Meteoriteneinschlag" nach Konzepte/cutscene-meteorit/bild-09 und bild-10.
# Meteorit: Radius 1 (Front -Y, Hoehle mit Platz fuer die Augen vorn), 14 Felsbloecke Fels1..14 (eigener Ursprung), Kern, Hoehle, Auge, Splitter. Krater: aeusserer Radius 1, KraterErde, KraterGras, KraterGlut.
# Aufruf: blender -b --python szene_meteor.py -- <ausgabe-ordner>
import bpy, bmesh, sys, random, math
from mathutils import Vector
O = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
R = random.Random(8)
def objekt(name, bm, ort=(0, 0, 0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new(name, m); o.location = ort; bpy.context.collection.objects.link(o); return o
def huelle(punkte):
    bm = bmesh.new()
    for p in punkte: bm.verts.new(p)
    r = bmesh.ops.convex_hull(bm, input=bm.verts); weg = [g for g in set(r["geom_interior"] + r["geom_unused"]) if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.delete(bm, geom=weg, context="VERTS"); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(7), verts=bm.verts, edges=bm.edges); return bm
# ---- Meteorit: Zellen auf der Kugel, Luecken dazwischen, die zwei vorderen Zellen bleiben als Hoehle offen ----
def richtung(a, h): a, h = math.radians(a), math.radians(h); return Vector((math.sin(a) * math.cos(h), -math.cos(a) * math.cos(h), math.sin(h)))
HOEHLE = [richtung(-21, 9), richtung(21, 9)]
saat = [richtung(a, h) for a, h in ((0, 62), (-62, 32), (62, 32), (-66, -16), (66, -16), (-24, -42), (26, -46), (-118, 8), (118, 8), (-160, 40), (160, 42), (180, -8), (-125, -48), (130, -50))]
FORM = Vector((1.06, .94, .97)) # leicht eifoermig
def formen(p): return Vector((p.x * FORM.x, p.y * FORM.y, p.z * FORM.z))
def ecken(i, alle): # Zelle in der Tangentialebene schneiden
    n = alle[i]; u = n.cross(Vector((0, 0, 1)) if abs(n.z) < .9 else Vector((1, 0, 0))).normalized(); v = n.cross(u)
    poly = [(1.6 * math.cos(k * math.pi / 12), 1.6 * math.sin(k * math.pi / 12)) for k in range(24)]
    for j, m in enumerate(alle):
        if j == i or n.dot(m) < -.3: continue
        d = m - n; nx, ny, c = d.dot(u), d.dot(v), -d.dot(n)
        neu = []
        for k in range(len(poly)):
            p, q = poly[k], poly[(k + 1) % len(poly)]; a, b = p[0] * nx + p[1] * ny - c, q[0] * nx + q[1] * ny - c
            if a <= 0: neu.append(p)
            if a * b < 0: f = a / (a - b); neu.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
        poly = neu
    return [(n + u * p[0] + v * p[1]).normalized() for p in poly]
for _ in range(14): # gleichmaessig verteilen, die Hoehle bleibt stehen
    alle = saat + HOEHLE
    saat = [(s * .6 + sum(ecken(i, alle), Vector()).normalized() * .4).normalized() for i, s in enumerate(saat)]
alle = saat + HOEHLE
def fels(name, e, luecke=.05):
    mitte = sum(e, Vector()).normalized()
    e = [p for k, p in enumerate(e) if (p - e[k - 1]).length > .1]
    def ring(f, r, wackel=0): return [(mitte + (p - mitte) * f).normalized() * (r + R.uniform(-wackel, wackel)) for p in e]
    rad = 1 - luecke / .45
    dick = R.uniform(1.03, 1.12); schief = Vector([R.uniform(-.07, .07) for _ in range(3)])
    P = ring(rad * .8, .7) + ring(rad, .86) + ring(rad * .97, .97, .02) + [p + schief for p in ring(rad * .56, dick, .025)]
    P = [formen(p) for p in P]; ort = sum(P, Vector()) / len(P)
    bm = huelle([p - ort for p in P]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); l = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        hell = min(.97, max(.03, .42 + .38 * f.normal.z + .1 * f.normal.x + R.uniform(-.1, .1)))
        for x in f.loops:
            p = x.vert.co + ort; r = Vector((p.x / FORM.x, p.y / FORM.y, p.z / FORM.z)).length
            x[l].uv = (hell, min(.98, max(.02, (r - .72) / .3 * .6)))
    return objekt(name, bm, ort)
for i in range(14): fels("Fels%d" % (i + 1), ecken(i, alle))
hm = richtung(0, 9)
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.845)
for v in bm.verts:
    if v.co.normalized().dot(hm) > .66: v.co *= .8 if v.co.normalized().dot(hm) < .74 else .7 # vorn liegt die Hoehle
    v.co = formen(v.co)
objekt("Kern", bm)
gross = ecken(14, alle) + ecken(15, alle)
def flach(f, r): return [(hm + (p - hm) * f).normalized() * r for p in gross]
P = [formen(p) for p in flach(.93, .87) + flach(.5, .6)]; ort = sum(P, Vector()) / len(P)
objekt("Hoehle", huelle([p - ort for p in P]), ort)
bm = bmesh.new() # Auge wie beim Tier: aussen hoch und dick, innen spitz nach unten
q = [(-.165, .085), (.15, -.055), (.1, -.075), (-.075, -.075)]
a = [bm.verts.new((x, -.02, z)) for x, z in q]; b = [bm.verts.new((x, .02, z)) for x, z in q]
bm.faces.new(a); bm.faces.new(b[::-1])
for k in range(4): bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
objekt("Auge", bm, (3, 0, 0))
bm = huelle([Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))).normalized() * R.uniform(.44, .56) for _ in range(13)]); l = bm.loops.layers.uv.new("UVMap")
for f in bm.faces:
    for x in f.loops: x[l].uv = (min(.95, max(.05, .4 + .4 * f.normal.z)), .8)
objekt("Splitter", bm, (4, 0, 0))
# ---- Krater: 12 Schollen, nach aussen geneigt. Innen .56, aussen 1.0 ----
erde, gras, glut = bmesh.new(), bmesh.new(), bmesh.new(); r = random.Random(3)
def dazu(ziel, punkte):
    b = huelle(punkte); bmesh.ops.recalc_face_normals(b, faces=b.faces); m = bpy.data.meshes.new("t"); b.to_mesh(m); b.free(); ziel.from_mesh(m); bpy.data.meshes.remove(m)
def pol(w, rad, z): return Vector((rad * math.cos(w), rad * math.sin(w), z))
for k in range(12):
    w0 = (k + .5) * math.pi / 6; b = math.pi / 12 - .035; hoch = r.uniform(.15, .21); inn, aus = r.uniform(.57, .6), r.uniform(.9, .97); kipp = r.uniform(-.015, .015)
    def scholle(ziel, i0, a0, z0, i1, a1, z1, bb): dazu(ziel, [pol(w0 + s * bb, rr, z + s * kipp) for s in (-1, 1) for rr, z in ((i0, z0), (a0, z0), (i1, z1), (a1, z1))])
    scholle(erde, inn - .05, aus + .08, -.1, inn, aus - .13, hoch, b)
    scholle(gras, inn - .012, aus - .1, hoch - .012, inn + .012, aus - .13, hoch + .032, b + .008)
    for j in range(5): # Gras haengt aussen herunter
        w = w0 + (j - 2) * b * .4; t = r.uniform(.03, .075)
        dazu(gras, [pol(w + s * b * .19, rr, z) for s in (-1, 1) for rr, z in ((aus - .135, hoch), (aus - .1, hoch + .015), (aus - .1 + t * .72, hoch - t), (aus - .135 + t * .72, hoch - t))])
    for j in range(3): # Grasbueschel
        w, rr = w0 + r.uniform(-.7, .7) * b, r.uniform(inn + .05, aus - .18); g = r.uniform(.007, .012); hh = r.uniform(.03, .06); n = r.uniform(-.02, .02)
        dazu(gras, [pol(w, rr, 0) + Vector((x * g, y * g, hoch + .02)) for x in (-1, 1) for y in (-1, 1)] + [pol(w, rr, 0) + Vector((x * g + n, y * g + n, hoch + .03 + hh)) for x in (-1, 1) for y in (-1, 1)])
    w1 = k * math.pi / 6; dazu(glut, [pol(w1 + s * .045, rr, z) for s in (-1, 1) for rr, z in ((.5, -.1), (.98, -.1), (.54, .085), (.84, .085), (.97, .012))])
objekt("KraterErde", erde, (0, 6, 0)); objekt("KraterGras", gras, (0, 6, 0)); objekt("KraterGlut", glut, (0, 6, 0))
for o in bpy.data.objects: print("TEIL", o.name, tuple(round(x, 2) for x in o.dimensions), [round(x, 3) for x in o.location], sum(len(p.vertices) - 2 for p in o.data.polygons))
bpy.ops.export_scene.fbx(filepath=O + "/szene_meteor.fbx", object_types={"MESH"}, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_UNITS", add_leaf_bones=False, mesh_smooth_type="FACE")
# Vorschau
C = {"Kern": (1, .25, .02), "Hoehle": (.003, .002, .004), "Auge": (1, 1, 1), "KraterErde": (.15, .05, .05), "KraterGras": (.2, .33, .01), "KraterGlut": (1, .35, .03)}
bild = bpy.data.images.load(O + "/felsheiss.png")
for o in bpy.data.objects:
    m = bpy.data.materials.new(o.name); m.use_nodes = True; p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); c = C.get(o.name)
    if c: p.inputs["Base Color"].default_value = c + (1,)
    else: t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bild; m.node_tree.links.new(t.outputs[0], p.inputs["Base Color"])
    if o.name in ("Kern", "Auge", "KraterGlut"): p.inputs["Emission Color"].default_value = c + (1,); p.inputs["Emission Strength"].default_value = 1.5
    o.data.materials.append(m)
auge = bpy.data.objects["Auge"]; auge.location = (-.3, -.86, .17); a2 = auge.copy(); a2.scale.x = -1; a2.location.x = .3; bpy.context.collection.objects.link(a2)
sp = bpy.data.objects["Splitter"]; sp.location = (1.5, -.4, .6); sp.scale = (.4,) * 3
s = bpy.context.scene; s.world = bpy.data.worlds.new("W"); s.world.color = (.5, .5, .5); s.render.resolution_x = s.render.resolution_y = 460
L = bpy.data.objects.new("L", bpy.data.lights.new("L", "SUN")); L.data.energy = 3; L.rotation_euler = (.7, .2, .5); s.collection.objects.link(L)
c = bpy.data.objects.new("K", bpy.data.cameras.new("K")); s.collection.objects.link(c); s.camera = c
for n, z, p in (("vorn", (0, 0, 0), (0, -5.4, .3)), ("seite", (0, 0, 0), (4.3, -3.2, 1)), ("hinten", (0, 0, 0), (.8, 5.2, 1.5)), ("krater", (0, 6, 0), (.6, 1.6, 1.5)), ("kraterO", (0, 6, 0), (0, 5.9, 5))):
    c.location = p; c.rotation_euler = (Vector(z) - c.location).to_track_quat("-Z", "Y").to_euler()
    for o in bpy.data.objects:
        if o.type == "MESH": o.hide_render = o.name.startswith("Krater") != n.startswith("krater")
    s.render.filepath = O + "/_m_" + n + ".png"; bpy.ops.render.render(write_still=True)
