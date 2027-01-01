# Modelle der grossen COSMIC BUBBLE nach Konzepte/blasen-cosmic: Planeten (Radius 1), Himmelsscherben (Breite ~1), schwebende Truemmer (in Studs). Farben = Felder der Karte UI/weltall/karte.png.
# Aufruf: blender -b --python szene_weltall.py -- <ausgabe-ordner>
import bpy, bmesh, sys, random, math
from mathutils import Vector, Matrix
O = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
R = random.Random(11); platz = 0
def feld(i): return ((i % 8 + .5) / 16, 1 - (i // 8 + .5) / 16)
LILA, EIS, ORANGE, SCHNEE, ERDE, GRAS, HOLZ = 0, 8, 16, 24, 32, 40, 48
WEISS, ROSA, GELB, FLIEDER, LICHT, DACH, STEIN, STEIN2 = range(56, 64)
def objekt(name, bm):
    global platz
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); o = bpy.data.objects.new(name, m); o.location = (platz, 0, 0); platz += 14; bpy.context.collection.objects.link(o); print(name, len(m.polygons)); return o
def farbe(bm, faces, f): # f = Feldnummer oder Funktion(Flaeche) -> Feldnummer
    l = bm.loops.layers.uv.verify()
    for x in faces:
        u = feld(f(x) if callable(f) else f)
        for s in x.loops: s[l].uv = u
def quader(bm, ort, gr, f, dreh=None, spitz=1):
    v = [Vector((x * (spitz if z < 0 else 1), y * (spitz if z < 0 else 1), z)) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]
    v = [bm.verts.new((dreh or Matrix()) @ Vector((p.x * gr[0], p.y * gr[1], p.z * gr[2])) + Vector(ort)) for p in v]
    F = [bm.faces.new([v[i] for i in q]) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    farbe(bm, F, f); return F
sonne = Vector((-.45, -.6, .65)).normalized()
def schattiert(ab): return lambda f: ab + max(0, min(7, round(3.4 + 3.1 * f.normal.dot(sonne) + R.uniform(-.9, .9))))
def kugel(bm, fein, wackel, ab, form=None):
    bmesh.ops.create_icosphere(bm, subdivisions=fein, radius=1)
    for v in bm.verts:
        v.co = (v.co + Vector([R.uniform(-wackel, wackel) for _ in range(3)])).normalized() * R.uniform(.975, 1.01)
        if form: v.co = form(v.co)
    bm.normal_update(); farbe(bm, list(bm.faces), schattiert(ab))
# ---- Planeten ----
bm = bmesh.new(); kugel(bm, 3, .05, LILA); objekt("Lila", bm)
def ring(name, baender):
    bm = bmesh.new(); n = 72
    for r0, r1 in baender:
        k = [[bm.verts.new((r * math.cos(w), r * math.sin(w), z)) for w in (2 * math.pi * i / n for i in range(n))] for r, z in ((r0, .008), (r1, .008), (r1, -.008), (r0, -.008))]
        for i in range(n):
            j = (i + 1) % n
            for a in range(4): bm.faces.new((k[a][i], k[a][j], k[(a + 1) % 4][j], k[(a + 1) % 4][i]))
    farbe(bm, list(bm.faces), GELB); objekt(name, bm)
ring("RingA", ((1.34, 1.43), (1.62, 1.78))); ring("RingB", ((1.47, 1.58), (1.84, 1.93)))
bm = bmesh.new(); kugel(bm, 3, .05, EIS)
g = .15 # Schneekappe aus Bloecken, oben und ein Fleck am Rand
for x in range(-7, 8):
    for y in range(-7, 8):
        for z in range(-7, 8):
            p = Vector((x, y, z)) * g
            if not .93 < p.length < 1.06: continue
            n = p.normalized(); rand = .48 + .2 * math.sin(4 * math.atan2(n.y, n.x) + 1) + .1 * math.sin(9 * math.atan2(n.y, n.x))
            if n.z > rand or n.dot(Vector((-.85, -.45, .2)).normalized()) > .93: quader(bm, p, (g, g, g), lambda f: SCHNEE + max(0, min(7, round(4 + 3.5 * f.normal.dot(sonne)))))
bm.normal_update(); l = bm.loops.layers.uv.verify(); objekt("Eis", bm)
biss = Vector((.95, -.25, .2))
def beissen(c): # Punkte im Biss auf die Innenseite der Beisskugel schieben (Strahl vom Mittelpunkt)
    if (c - biss).length > .6: return c
    n = c.normalized(); h = n.dot(biss); return n * (h - math.sqrt(max(0, h * h - biss.length_squared + .36))) * R.uniform(.95, 1.05)
bm = bmesh.new(); kugel(bm, 4, .02, ORANGE, beissen); objekt("Orange", bm)
# ---- Scherben des Tageshimmels: gezackte Platte, vorn und hinten Himmel mit Wolken, Kante weissgold ----
for s in range(5):
    k = R.choice((5, 6, 7)); e = []
    for i in range(k):
        w = (i + R.uniform(-.3, .3)) / k * 2 * math.pi; r = R.uniform(.34, .62); e.append((r * math.cos(w) * 1.25, r * math.sin(w) * .8))
    bm = bmesh.new(); l = bm.loops.layers.uv.verify(); u0, v0 = R.uniform(.5, .56), R.uniform(.5, .56)
    a = [bm.verts.new((x, -.02, y)) for x, y in e]; b = [bm.verts.new((x, .02, y)) for x, y in e]; ai = [bm.verts.new((x * .9, -.035, y * .9)) for x, y in e]; bi = [bm.verts.new((x * .9, .035, y * .9)) for x, y in e]
    for F in (bm.faces.new(ai), bm.faces.new(bi[::-1])):
        for p in F.loops: p[l].uv = (u0 + .2 + p.vert.co.x * .27, v0 + .2 + p.vert.co.z * .3)
    for i in range(k):
        j = (i + 1) % k
        for q in ((a[i], a[j], b[j], b[i]), (ai[i], ai[j], a[j], a[i]), (b[i], b[j], bi[j], bi[i])): farbe(bm, [bm.faces.new(q)], LICHT if i % 3 else WEISS)
    objekt(f"Scherbe{s + 1}", bm)
# ---- Truemmer ----
hell = lambda ab: lambda f: ab + max(0, min(7, round(3.5 + 3 * f.normal.dot(sonne) + R.uniform(-.6, .6))))
for s in range(3): # Grasinsel mit Blumen, unten spitz zulaufend
    bm = bmesh.new(); b, t = ((3.4, 2.8), (2.4, 2.6), (4.2, 3))[s]
    quader(bm, (0, 0, .2), (b, t, .5), GRAS + 5)
    for i in range(9): # haengendes Gras
        for y, x in ((-t / 2, None), (t / 2, None)): h = R.uniform(.15, .5); quader(bm, (-b / 2 + (i + .5) * b / 9, y, .2 - h / 2), (b / 9, .1, .5 + h), GRAS + R.randint(2, 6))
        for x in (-b / 2, b / 2): h = R.uniform(.15, .5); quader(bm, (x, -t / 2 + (i + .5) * t / 9, .2 - h / 2), (.1, t / 9, .5 + h), GRAS + R.randint(2, 6))
    for z, f in ((-.4, .95), (-1, .72), (-1.5, .42)): quader(bm, (R.uniform(-.1, .1), R.uniform(-.1, .1), z), (b * f, t * f, .75), ERDE + R.randint(2, 6), None, .78)
    for _ in range(5 + s * 2):
        x, y, h, f = R.uniform(-.4, .4) * b, R.uniform(-.4, .4) * t, R.uniform(.3, .6), R.choice((WEISS, ROSA, FLIEDER, WEISS)); quader(bm, (x, y, .45 + h / 2), (.08, .08, h), GRAS + 1)
        for dx, dy in ((.16, 0), (-.16, 0), (0, .16), (0, -.16)): quader(bm, (x + dx, y + dy, .5 + h), (.17, .17, .1), f)
        quader(bm, (x, y, .53 + h), (.16, .16, .14), GELB)
    objekt(f"Insel{s + 1}", bm)
bm = bmesh.new()
quader(bm, (0, 0, 0), (5.2, .95, .34), HOLZ + 4); quader(bm, (0, 0, .18), (5, .3, .03), HOLZ + 6)
for x in (-2.3, 2.3): quader(bm, (x, 0, .2), (.16, .16, .05), DACH)
objekt("Brett", bm)
bm = bmesh.new() # Zaunstueck mit Laterne
for x in (-2.4, 2.4): quader(bm, (x, 0, 0), (.6, .6, 2.6), HOLZ + 2)
for z in (.75, -.25): quader(bm, (0, 0, z), (4.6, .28, .42), HOLZ + 4)
quader(bm, (-2.4, 0, 1.75), (.8, .8, .95), LICHT); quader(bm, (-2.4, 0, 2.35), (1.2, 1.2, .28), DACH); quader(bm, (-2.4, 0, 2.6), (.7, .7, .25), DACH); quader(bm, (-2.4, 0, 1.3), (1, 1, .2), DACH)
for x in (-.38, .38):
    for y in (-.38, .38): quader(bm, (-2.4 + x, y, 1.75), (.16, .16, .95), DACH)
objekt("Zaun", bm)
for s in range(2): # kantiger Stein
    bm = bmesh.new()
    for _ in range(11): bm.verts.new(Vector([R.uniform(-1, 1) for _ in range(3)]).normalized() * R.uniform(.5, .7) * (1.3 if s else 1))
    r = bmesh.ops.convex_hull(bm, input=bm.verts); weg = [g for g in set(r["geom_interior"] + r["geom_unused"]) if isinstance(g, bmesh.types.BMVert)]; bmesh.ops.delete(bm, geom=weg, context="VERTS")
    bm.normal_update(); farbe(bm, list(bm.faces), lambda f: STEIN if f.normal.z + R.uniform(-.3, .3) > 0 else STEIN2); objekt(f"Stein{s + 1}", bm)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=O + "/weltall.fbx", use_selection=True, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="FACE", bake_anim=False)
# Vorschau
mat = bpy.data.materials.new("k"); mat.use_nodes = True; nt = mat.node_tree; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(O + "/karte.png"); nt.links.new(t.outputs[0], p.inputs["Base Color"])
for i, o in enumerate(sorted(bpy.data.objects, key=lambda o: o.location.x)):
    o.data.materials.append(mat); gr = max(o.dimensions); o.scale = [2.6 / gr] * 3; o.location = ((i % 6) * 3, 0, -(i // 6) * 3)
    if o.name.startswith("Ring"): o.rotation_euler = (1, 0, 0)
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); c.data.type = "ORTHO"; c.data.ortho_scale = 19; c.location = (7.5, -20, 2.5); c.rotation_euler = (math.radians(78), 0, 0); bpy.context.collection.objects.link(c)
s = bpy.context.scene; s.camera = c; l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); l.data.energy = 3; l.rotation_euler = (.7, -.5, 0); bpy.context.collection.objects.link(l)
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .5, .6, 1)
s.render.resolution_x, s.render.resolution_y, s.render.filepath = 1200, 760, O + "/vorschau_modelle.png"; s.view_settings.view_transform = "Standard"; bpy.ops.render.render(write_still=True)
