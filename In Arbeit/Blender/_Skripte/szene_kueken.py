# Kueken, Schirm, Schild und Scheinwerfer der Enthuellungs-Szene "Falsche Enthuellung" nach Konzepte/cutscene-kueken/bild-01, 02 und 11.
# Mass 1 = Breite des Kuekenkoerpers. Jedes Teil steht einzeln (Mitte = eigener Ursprung), Plaetze stehen in IntroKueken.lua (Tabelle PLATZ).
# Aufruf: blender -b --python szene_kueken.py -- <ausgabe-ordner>
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix
O = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
nr = 0
def objekt(name, bm, weich=False):
    global nr
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    if weich: m.shade_smooth()
    o = bpy.data.objects.new(name, m); o.location = (nr % 6 * 2, nr // 6 * 2, 0); nr += 1; bpy.context.collection.objects.link(o); return o
def kasten(x, y, z, rund, ort=(0, 0, 0), bm=None):
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1)
    for v in b.verts: v.co = Vector((v.co.x * x, v.co.y * y, v.co.z * z)) + Vector(ort)
    bmesh.ops.bevel(b, geom=b.edges[:], offset=rund, segments=2, profile=.6, affect="EDGES")
    if bm is None: return b
    m = bpy.data.meshes.new("t"); b.to_mesh(m); b.free(); bm.from_mesh(m); bpy.data.meshes.remove(m); return bm
# x = Breite, y = Tiefe, z = Hoehe
for n, x, y, z, r in (("Koerper", 1, .97, 1.03, .06), ("Fluegel", .27, .5, .36, .035), ("Bein", .21, .21, .2, .02), ("Fuss", .27, .375, .12, .025), ("SchnabelO", .27, .22, .115, .025), ("SchnabelU", .27, .19, .105, .025),
    ("SchopfM", .2, .24, .4, .022), ("SchopfS", .165, .22, .32, .02), ("Schwanz", .21, .2, .2, .025), ("Lid", .37, .1, .1, .02), ("LidZu", .37, .07, .38, .025), ("Auge", .36, .05, .36, .018),
    ("Brett", 1.5, .13, .28, .025), ("Pfosten", .27, .14, 1.55, .025), ("LampeFuss", .5, .4, .18, .025), ("LampeHals", .2, .16, .26, .02), ("LampeRuecken", .36, .36, .36, .04), ("Stiel", .06, .06, 1, .012)):
    objekt(n, kasten(x, y, z, r))
# Scheinwerferkopf: Rahmen mit vertiefter Scheibe
b = kasten(.52, .22, .52, .04)
vorn = min(b.faces, key=lambda f: f.calc_center_median().y - f.calc_area() * .01 if f.normal.y < -.9 else 9)
r = bmesh.ops.inset_region(b, faces=[vorn], thickness=.055)
for v in vorn.verts: v.co.y += .09
objekt("LampeKopf", b)
# Schirm: 8 Bahnen, abwechselnd rot und weiss, Radius 1, Spitze oben
ringe = [(0, .5), (.42, .43), (.78, .24), (1, 0)]
for n, k0 in (("SchirmRot", 0), ("SchirmWeiss", 1)):
    b = bmesh.new()
    for k in range(k0, 8, 2):
        w = [math.radians(k * 45 - 22.5 + 45 * i / 2) for i in range(3)]
        def lage(ab):
            z = []
            for r, h in ringe:
                rr = r * (math.cos(math.radians(22.5)) if False else 1)
                reihe = []
                for i, a in enumerate(w):
                    g = rr * (math.cos(math.radians(22.5)) if i == 1 else 1) # gerade Kante von Rippe zu Rippe
                    senk = .06 * (1 if i == 1 and r == 1 else 0) # Saum schwingt nach oben
                    reihe.append(b.verts.new((g * math.cos(a), g * math.sin(a), h + senk - ab)))
                z.append(reihe)
            return z
        o, u = lage(0), lage(.05)
        for j in range(3):
            for i in range(2):
                b.faces.new((o[j][i], o[j][i + 1], o[j + 1][i + 1], o[j + 1][i])); b.faces.new((u[j][i], u[j + 1][i], u[j + 1][i + 1], u[j][i + 1]))
        for i in range(2): b.faces.new((o[3][i], o[3][i + 1], u[3][i + 1], u[3][i]))
        for i in (0, 2):
            for j in range(3): b.faces.new((o[j][i], o[j + 1][i], u[j + 1][i], u[j][i]))
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0005); objekt(n, b)
# Griff: gelber Haken
b = kasten(.09, .09, .3, .02); kasten(.24, .09, .09, .02, (.075, 0, -.15), b); kasten(.09, .09, .17, .02, (.15, 0, -.1), b); objekt("Griff", b)
for o in bpy.data.objects: print("TEIL", o.name, tuple(round(x, 3) for x in o.dimensions), sum(len(p.vertices) - 2 for p in o.data.polygons))
bpy.ops.export_scene.fbx(filepath=O + "/szene_kueken.fbx", object_types={"MESH"}, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_UNITS", add_leaf_bones=False, mesh_smooth_type="FACE")
s = bpy.context.scene; s.world = bpy.data.worlds.new("W"); s.world.color = (.5, .5, .5); s.render.resolution_x, s.render.resolution_y = 900, 640
L = bpy.data.objects.new("L", bpy.data.lights.new("L", "SUN")); L.data.energy = 3; L.rotation_euler = (.7, .2, .5); s.collection.objects.link(L)
c = bpy.data.objects.new("K", bpy.data.cameras.new("K")); s.collection.objects.link(c); s.camera = c; c.location = (5, -9, 9); c.rotation_euler = (Vector((5, 3, 0)) - c.location).to_track_quat("-Z", "Y").to_euler()
s.render.filepath = O + "/_teile.png"; bpy.ops.render.render(write_still=True)
