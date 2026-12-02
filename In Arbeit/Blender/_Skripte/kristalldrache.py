# Kristalldrache (Bubble Safari, Kristallhoehle) nach Konzept:
#   BubbleSafari/Konzepte/turnaround-kristalldrache.webp + detailblatt-kristalldrache.webp
# Aufbau wie Lavadrache: glatter Metaball-Koerper -> facettiert (Decimate, flach schattiert),
# darauf dichte Panzerschuppen (Dart-Throwing auf der Oberflaeche, entlang der "Fliessrichtung" zum Schwanz/zu den Fuessen),
# Kristallreihen (Ruecken, Seiten, Krone, Beine, Krallen, Schwanzklinge), Fluegel mit Verlaufs-Haut.
# Eine Atlas-Textur (Volltoene links, Verlaeufe rechts) -> spaeter eine Textur pro Roblox-MeshPart.
# Front -Y, oben +Z, Boden z=0.
# Headless: blender -b --factory-startup --python kristalldrache.py -- <Ordner Kristalldrache>
import bpy, bmesh, math, random, os, sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGS[0] if ARGS else r"C:\Users\finns\OneDrive\Desktop\Claude\Games\In Arbeit\Blender\BubbleSafari\Kristalldrache"
os.makedirs(os.path.join(OUT, "Renders"), exist_ok=True)
D = bpy.data; C = bpy.context
K = 1.0 / 0.574
rnd = random.Random(11)
Z = V((0, 0, 1))

for o in list(D.objects): D.objects.remove(o)

# ---------------------------------------------------------------- Atlas
SOLID = {"k0": "#120c2c", "k1": "#1a123e", "p0": "#261b5a", "p1": "#2f226c", "p2": "#392983",
         "p3": "#5440b4", "p4": "#7058dc", "knochen": "#2a1f63", "zahn": "#f4f0ff", "kralle": "#e8e0ff"}
GRAD = {"kcyan": ["#1b2a8f", "#2f5fff", "#38c8ff", "#8aeaff"],
        "kmag": ["#3a168f", "#8a2be0", "#f03ae6", "#ff90f2"],
        "kmix": ["#4a1cc0", "#d83ee6", "#4aa8ff", "#90e6ff"],
        "haut": ["#1c1350", "#33208f", "#7a2fe0", "#ff45e6"],
        "auge": ["#2fd0ff", "#8ff0ff", "#ffffff", "#ffffff"],
        "rachen": ["#5a0f66", "#ff3ad8", "#ff8af0", "#ffd0fa"]}
SN = list(SOLID); GN = list(GRAD)
N = 256


def srgb(h):
    h = h.lstrip("#"); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def uv_s(name):
    i = SN.index(name); return ((i % 4 + 0.5) * 0.125, (i // 4 + 0.5) * 0.25)


def uv_g(name, t):
    j = GN.index(name); return (0.5 + (j + 0.5) / 16, 0.02 + 0.96 * max(0.0, min(1.0, t)))


def atlas():
    px = [0.0] * (N * N * 4)
    for y in range(N):
        for x in range(N):
            u, v = (x + 0.5) / N, (y + 0.5) / N
            if u < 0.5:
                i = int(u / 0.125) + 4 * int(v / 0.25)
                col = srgb(SOLID[SN[i]]) if i < len(SN) else [0, 0, 0]
            else:
                j = int((u - 0.5) * 16)
                if j < len(GN):
                    st = [srgb(h) for h in GRAD[GN[j]]]
                    t = max(0.0, min(1.0, (v - 0.02) / 0.96)) * (len(st) - 1)
                    k = min(int(t), len(st) - 2); f = t - k
                    col = [st[k][c] * (1 - f) + st[k + 1][c] * f for c in range(3)]
                else:
                    col = [0, 0, 0]
            k4 = (y * N + x) * 4; px[k4:k4 + 4] = [*col, 1.0]
    img = D.images.new("KD_Atlas", N, N, alpha=False); img.pixels = px
    img.filepath_raw = os.path.join(OUT, "kristalldrache_atlas.png"); img.file_format = "PNG"; img.save()
    return img


IMG = atlas()


def material(name, emission=0.0, rough=0.45, back=False):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = IMG; t.interpolation = "Linear"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emission > 0:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emission
    m.use_backface_culling = False
    return m


M_PANZER = material("KD_Panzer", rough=0.38)
M_GLOW = material("KD_Kristall", emission=0.75, rough=0.15)
M_HAUT = material("KD_Haut", emission=0.35, rough=0.6)
M_AUGE = material("KD_Auge", emission=4.0, rough=0.2)
MATS = [M_PANZER, M_GLOW, M_HAUT, M_AUGE]


# ---------------------------------------------------------------- Geometrie-Sammler
class Geo:
    def __init__(s, name): s.name = name; s.v = []; s.f = []

    def face(s, pts, uvs, mat=0, innen=None):
        P = [V(p) for p in pts]
        U = uvs if isinstance(uvs, list) else [uvs] * len(P)
        if innen is not None:
            n = (P[1] - P[0]).cross(P[2] - P[0]); m = sum(P, V()) / len(P)
            if n.dot(m - V(innen)) < 0: P.reverse(); U = list(reversed(U))
        b = len(s.v); s.v.extend(P); s.f.append((list(range(b, b + len(P))), U, mat))

    def obj(s, grenze=18000):
        """Ein Objekt je max. 'grenze' Dreiecke (Roblox-Grenze pro MeshPart ~20k)."""
        teile, akt, n = [], [], 0
        for f in s.f:
            t = len(f[0]) - 2
            if n + t > grenze and akt: teile.append(akt); akt, n = [], 0
            akt.append(f); n += t
        if akt: teile.append(akt)
        objs = []
        for i, fl in enumerate(teile):
            name = s.name if len(teile) == 1 else f"{s.name}_{i + 1}"
            idx = sorted({j for f in fl for j in f[0]}); neu = {j: k for k, j in enumerate(idx)}
            me = D.meshes.new(name)
            me.from_pydata([tuple(s.v[j]) for j in idx], [], [[neu[j] for j in f[0]] for f in fl])
            uvl = me.uv_layers.new(name="UVMap")
            for poly, (_, U, mat) in zip(me.polygons, fl):
                poly.material_index = mat
                for li, uv in zip(poly.loop_indices, U): uvl.data[li].uv = uv
            for m in MATS: me.materials.append(m)
            me.validate(); me.update()
            o = D.objects.new(name, me); C.scene.collection.objects.link(o)
            print(f"MESH {name}: {sum(len(p.vertices) - 2 for p in me.polygons)} Dreiecke")
            objs.append(o)
        return objs


def rahmen(d):
    d = V(d).normalized(); h = Z if abs(d.z) < 0.9 else V((1, 0, 0))
    x = d.cross(h).normalized(); return d, x, d.cross(x)


def prisma(g, a, b, r0, r1, uv, n=5, mat=0):
    a, b = V(a), V(b); d, x, y = rahmen(b - a)
    A = [a + (x * math.cos(k * 2 * math.pi / n) + y * math.sin(k * 2 * math.pi / n)) * r0 for k in range(n)]
    B = [b + (x * math.cos(k * 2 * math.pi / n) + y * math.sin(k * 2 * math.pi / n)) * r1 for k in range(n)]
    m = (a + b) / 2
    for k in range(n):
        k2 = (k + 1) % n; g.face([A[k], A[k2], B[k2], B[k]], uv, mat, innen=m)
    g.face(A, uv, mat, innen=m); g.face(B, uv, mat, innen=m)


def kristall(g, basis, richtung, L, r, grad, flach=1.0, versenkt=0.22, n=None):
    """Facettierter Kristallsplitter: Fuss, breiteste Stelle, Schulter, schiefe Spitze; Verlauf Fuss->Spitze."""
    d, x, y = rahmen(richtung)
    n = n or rnd.choice((5, 6, 6))
    dr = rnd.uniform(0, 6.28)
    b = V(basis) - d * L * versenkt
    def ring(c, rr):
        return [c + (x * math.cos(dr + k * 2 * math.pi / n) * rr + y * math.sin(dr + k * 2 * math.pi / n) * rr * flach) for k in range(n)]
    R = [ring(b, r * 0.75), ring(b + d * L * 0.3, r), ring(b + d * L * 0.55, r * 0.72)]
    T = [0.05, 0.38, 0.62]
    spitze = b + d * L + x * r * rnd.uniform(-0.25, 0.25)
    achse = [b, b + d * L * 0.3, b + d * L * 0.55]
    for i in range(2):
        for k in range(n):
            k2 = (k + 1) % n; o = -0.16 if k % 2 else 0.0      # zweifarbige Facetten (hell/dunkel) wie im Konzept
            g.face([R[i][k], R[i][k2], R[i + 1][k2], R[i + 1][k]],
                   [uv_g(grad, T[i] + o), uv_g(grad, T[i] + o), uv_g(grad, T[i + 1] + o), uv_g(grad, T[i + 1] + o)], 1,
                   innen=(achse[i] + achse[i + 1]) / 2)
    for k in range(n):
        k2 = (k + 1) % n; o = -0.16 if k % 2 else 0.0
        g.face([R[2][k], R[2][k2], spitze], [uv_g(grad, 0.62 + o), uv_g(grad, 0.62 + o), uv_g(grad, 1.0 + o * 0.5)], 1, innen=achse[2])


def buendel(g, basis, richtung, L, r, grad, flach=1.0, versenkt=0.15):
    """Hauptkristall + 2 kleinere Nebensplitter, leicht aufgefaechert."""
    d, x, y = rahmen(richtung)
    kristall(g, basis, d, L, r, grad, flach, versenkt)
    for s in (-1, 1):
        w = rnd.uniform(0.3, 0.5)
        dd = (d + x * s * w + y * rnd.uniform(-0.15, 0.15)).normalized()
        kristall(g, V(basis) + x * s * r * 0.9, dd, L * rnd.uniform(0.4, 0.6), r * 0.55,
                 "kcyan" if grad != "kcyan" else "kmag", flach, versenkt)


def schuppe(g, p, nrm, vor, L, B, H, basis):
    """Flache Panzerplatte wie ein Dachziegel: 6-eckiger Umriss, helle Fase rundum, dunkle Oberseite mit Mittelgrat.
    Spitze zeigt in Fliessrichtung und hebt sich leicht ab."""
    n = V(nrm).normalized(); f = V(vor) - n * V(vor).dot(n)
    if f.length < 1e-4: f = n.orthogonal()
    f.normalize(); s = f.cross(n)
    p = V(p) - n * 0.02
    o = [(-0.42, 0.0), (-0.24, 0.5), (0.22, 0.47), (0.6, 0.0), (0.22, -0.47), (-0.24, -0.5)]
    hub = [0.0, 0.2, 0.55, 1.0, 0.55, 0.2]          # hinten (Spitze) hebt sich ab
    um = [p + f * (L * a) + s * (B * b) + n * (H * 0.6 * h) for (a, b), h in zip(o, hub)]
    ob = [p + f * (L * a * 0.8) + s * (B * b * 0.78) + n * (H + H * 0.6 * h) for (a, b), h in zip(o, hub)]
    innen = p - n * 0.3
    for k in range(6):
        k2 = (k + 1) % 6
        g.face([um[k], um[k2], ob[k2], ob[k]], uv_s(f"p{min(4, basis + 2)}"), 0, innen=innen)   # Fase hell
    grat_v = p + f * (L * -0.34) + n * (H * 1.5); grat_h = p + f * (L * 0.5) + n * (H * 2.3)
    top = uv_s(f"p{basis}"); top2 = uv_s(f"p{min(4, basis + 1)}")
    g.face([ob[0], ob[1], ob[2], grat_h, grat_v], top, 0, innen=innen)
    g.face([ob[2], ob[3], grat_h], top, 0, innen=innen)
    g.face([ob[0], grat_v, grat_h, ob[4], ob[5]], top2, 0, innen=innen)
    g.face([ob[4], grat_h, ob[3]], top2, 0, innen=innen)


# ---------------------------------------------------------------- Skelett / Form
SPINE = [V(p) for p in [(0, -3.2, 4.25), (0, -2.7, 4.45), (0, -2.25, 4.6), (0, -2.0, 4.15), (0, -1.85, 3.55),
                        (0, -1.55, 3.0), (0, -0.9, 2.65), (0, 0.0, 2.5), (0, 0.85, 2.45), (0, 1.6, 2.2),
                        (0, 2.3, 1.8), (0, 3.0, 1.3), (0, 3.65, 0.9), (0, 4.25, 0.7), (0, 4.8, 0.75), (0, 5.3, 0.95)]]
BEINE = {}
for sx in (-1, 1):
    BEINE[("v", sx)] = [V((sx * 0.66, -0.8, 2.45)), V((sx * 0.9, -0.6, 1.45)), V((sx * 0.92, -0.85, 0.45)), V((sx * 0.94, -1.05, 0.2))]
    BEINE[("h", sx)] = [V((sx * 0.66, 0.88, 2.35)), V((sx * 0.95, 0.4, 1.4)), V((sx * 0.95, 1.15, 0.65)), V((sx * 0.95, 0.9, 0.2))]

SEGS = []
for i in range(len(SPINE) - 1):
    SEGS.append((SPINE[i], SPINE[i + 1], (SPINE[i + 1] - SPINE[i]).normalized(), "kopf" if i < 2 else "rumpf"))
for key, P in BEINE.items():
    for i in range(3):
        SEGS.append((P[i], P[i + 1], (P[i + 1] - P[i]).normalized(), "bein"))


def naechstes(p):
    best = None
    for a, b, fl, tag in SEGS:
        ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared)); d = (p - (a + ab * t)).length
        if best is None or d < best[0]: best = (d, fl, tag)
    return best


def z_unten(y):
    """Oberkante Unterkiefer (Maul weit offen, vorne tiefer)."""
    return 3.93 + (y + 3.1) * 0.62


def im_maul(p, rand=0.0):
    return p.y < -2.55 and abs(p.x) < 0.24 + rand and z_unten(p.y) - 0.04 - rand < p.z < 4.22 + rand


def koerper():
    from mathutils import Quaternion
    mb = D.metaballs.new("KD_MB"); mb.resolution = 0.05; mb.render_resolution = 0.05; mb.threshold = 0.6

    def kbox(c, L, B, H, tilt, rund=0.0, typ='CUBE', neg=False):
        """Kopfteil: lokale x-Achse = nach hinten (+y), tilt kippt die Vorderseite nach unten."""
        e = mb.elements.new(); e.type = typ; e.co = V(c); e.stiffness = 2.0; e.use_negative = neg
        e.rotation = Quaternion((1, 0, 0), math.radians(tilt)) @ Quaternion((0, 0, 1), math.pi / 2)
        if typ == 'CUBE':
            e.radius = rund * K
            e.size_x, e.size_y, e.size_z = max(L - rund, 0.005), max(B - rund, 0.005), max(H - rund, 0.005)
        else:
            e.radius = 1.0; e.size_x, e.size_y, e.size_z = L * K, B * K, H * K

    def cap(a, b, r, neg=False):
        a, b = V(a), V(b); d = b - a
        e = mb.elements.new(); e.type = 'CAPSULE'; e.co = (a + b) / 2
        e.rotation = V((1, 0, 0)).rotation_difference(d.normalized()); e.radius = r * K; e.size_x = d.length / 2
        e.stiffness = 2.0; e.use_negative = neg

    def ell(c, size, axis=(1, 0, 0), neg=False, stiff=2.0):
        e = mb.elements.new(); e.type = 'ELLIPSOID'; e.co = V(c); e.radius = 1.0; e.stiffness = stiff
        e.rotation = V((1, 0, 0)).rotation_difference(V(axis).normalized())
        e.size_x, e.size_y, e.size_z = size[0] * K, size[1] * K, size[2] * K; e.use_negative = neg

    # Rumpf (Brust breit und tief, Hueften kraeftig)
    ell((0, -0.7, 2.35), (0.9, 0.85, 0.85), axis=(0, 1, 0))
    ell((0, 0.1, 2.25), (0.88, 0.72, 0.72), axis=(0, 1, 0))
    ell((0, 0.88, 2.3), (0.7, 0.7, 0.72), axis=(0, 1, 0))
    cap(SPINE[6], SPINE[7], 0.52); cap(SPINE[7], SPINE[8], 0.52)
    # Hals (S-Bogen)
    cap(SPINE[6], SPINE[5], 0.6); cap(SPINE[5], SPINE[4], 0.5); cap(SPINE[4], SPINE[3], 0.43); cap(SPINE[3], SPINE[2], 0.4)
    cap((0, -1.4, 2.75), (0, -1.7, 3.3), 0.46)   # Kehle
    # Kopf: Schaedel, Oberkiefer, offener Unterkiefer, Maul ausgeschnitten
    # kantig: Schaedel rund, Schnauze/Kiefer als abgerundete Kisten (Keilform), Maul weit offen
    kbox((0, -2.38, 4.56), 0.48, 0.56, 0.4, 0, typ='ELLIPSOID')         # Schaedel (breit auf Augenhoehe)
    kbox((0, -2.85, 4.5), 0.42, 0.3, 0.14, 8, 0.1)                       # Stirn/Nasenruecken
    for sx in (-1, 1):
        kbox((sx * 0.22, -2.76, 4.62), 0.22, 0.14, 0.08, 15, 0.06)       # Brauenwulst
    kbox((0, -3.1, 4.38), 0.55, 0.27, 0.13, 4, 0.08)                     # Oberkiefer (lang)
    kbox((0, -3.7, 4.31), 0.16, 0.11, 0.1, 14, 0.05)                     # Schnauzenspitze (spitz, leicht nach unten)
    kbox((0, -2.95, 3.88), 0.55, 0.2, 0.06, 30, 0.06)                    # Unterkiefer (lang, schmal)
    kbox((0, -3.42, 3.63), 0.14, 0.11, 0.06, 30, typ='ELLIPSOID')         # Kinn
    for sx in (-1, 1):
        kbox((sx * 0.22, -2.55, 4.2), 0.3, 0.18, 0.22, 10, typ='ELLIPSOID')   # Kiefermuskeln
    cap((0, -2.4, 4.1), (0, -2.1, 3.9), 0.36)
    kbox((0, -3.1, 4.05), 0.6, 0.19, 0.06, 18, 0.05, neg=True)           # Maul ausschneiden
    # Beine (dick, hohe Haltung)
    for sx in (-1, 1):
        v = BEINE[("v", sx)]; h = BEINE[("h", sx)]
        ell((sx * 0.58, -0.72, 2.15), (0.45, 0.55, 0.7))
        cap(v[0], v[1], 0.47); cap(v[1], v[2], 0.41); cap(v[2], v[3] + V((0, 0, 0.1)), 0.34)
        ell((sx * 0.66, 0.72, 1.9), (0.66, 0.5, 0.8), axis=(h[1] - h[0]))
        cap(h[1], h[2], 0.37); cap(h[2], h[3] + V((0, 0, 0.1)), 0.31)
        for leg in (v, h):
            fo = leg[3]
            ell(fo + V((0, -0.06, 0)), (0.37, 0.46, 0.2), axis=(0, 1, 0))
            for k in (-1.5, -0.5, 0.5, 1.5):
                cap(fo + V((k * 0.15, -0.22, -0.02)), fo + V((k * 0.21, -0.5, -0.08)), 0.09)
    # Schwanz
    cap(SPINE[8], SPINE[9], 0.52)
    rad = [0.48, 0.42, 0.36, 0.3, 0.24, 0.18, 0.13]
    for i in range(9, 15):
        cap(SPINE[i], SPINE[i + 1], rad[i - 9])
    mo = D.objects.new("KD_MB", mb); C.scene.collection.objects.link(mo)
    C.view_layer.update(); dg = C.evaluated_depsgraph_get()
    me = D.meshes.new_from_object(mo.evaluated_get(dg)); D.objects.remove(mo); D.metaballs.remove(mb)
    me.name = "KD_Koerper"
    o = D.objects.new("KD_Koerper", me); C.scene.collection.objects.link(o)
    n0 = len(me.polygons)
    for mod, kw in (("SMOOTH", dict(factor=0.6, iterations=3)), ("DECIMATE", dict(ratio=min(1.0, 7000 / max(1, n0))))):
        m = o.modifiers.new(mod, mod)
        for k_, v_ in kw.items(): setattr(m, k_, v_)
        with C.temp_override(object=o, active_object=o, selected_objects=[o]):
            bpy.ops.object.modifier_apply(modifier=m.name)
    for m in MATS: me.materials.append(m)
    uvl = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        p.use_smooth = False; p.material_index = 0
        uv = uv_s("k0" if rnd.random() < 0.6 else "k1")
        if p.center.y < -2.75 and p.center.z > 3.5:     # Kiefer: facettierte Haut wirkt selbst wie Panzer
            uv = uv_s(rnd.choice(("p0", "p1", "p1", "p2")))
        if im_maul(p.center, 0.02):          # Maulinneres leuchtet magenta
            p.material_index = 1; uv = uv_g("rachen", 0.08 + 0.35 * max(0.0, min(1.0, (-2.55 - p.center.y) / 0.9)))
        for li in p.loop_indices: uvl.data[li].uv = uv
    print(f"MESH KD_Koerper: {sum(len(p.vertices) - 2 for p in me.polygons)} Dreiecke (aus {n0})")
    return o


body = koerper()
bm = bmesh.new(); bm.from_mesh(body.data); bm.faces.ensure_lookup_table()
BVH = BVHTree.FromBMesh(bm)


def treffer(von, richtung):
    loc, nrm, idx, dist = BVH.ray_cast(V(von), V(richtung).normalized())
    return (loc, nrm) if loc is not None else (None, None)


def oberflaeche(p_innen, aussen):
    """Punkt auf der Oberflaeche in Richtung 'aussen' vom inneren Punkt aus."""
    a = V(aussen).normalized()
    return treffer(V(p_innen) + a * 4.0, -a)


# ---------------------------------------------------------------- Kopf-Ausschluss (Augen, Maul)
AUGEN = {}
for sx in (-1, 1):
    ziel = V((sx * 0.3, -2.84, 4.56)); von = V((sx * 0.75, -4.6, 4.72))
    p, n = treffer(von, ziel - von)
    AUGEN[sx] = (p, n)


def gesperrt(p):
    for sx, (q, n) in AUGEN.items():
        if q is not None and (p - q).length < 0.2: return True
    # Maulspalt + Lippen
    if p.y < -2.8 and p.z < 4.42: return True     # keine Platten auf den Kiefern (sonst klumpig)
    return im_maul(p, 0.06)


# ---------------------------------------------------------------- Schuppen + kleine Kristalle
SCH = Geo("KD_Schuppen"); KRI = Geo("KD_Kristalle")
polys = body.data.polygons; verts = body.data.vertices
flaechen = [(p.area, p.center.copy(), p.normal.copy(), p.index) for p in polys]
gesamt = sum(f[0] for f in flaechen)
kum = []; acc = 0.0
for f in flaechen:
    acc += f[0]; kum.append(acc)
import bisect
raster = {}; CELL = 0.12
punkte = []


def nah(p, abstand):
    cx, cy, cz = int(p.x // CELL), int(p.y // CELL), int(p.z // CELL); r = int(abstand // CELL) + 1
    for i in range(cx - r, cx + r + 1):
        for j in range(cy - r, cy + r + 1):
            for k in range(cz - r, cz + r + 1):
                for q in raster.get((i, j, k), ()):
                    if (q - p).length < abstand: return True
    return False


def zufallspunkt():
    i = bisect.bisect_left(kum, rnd.uniform(0, gesamt)); poly = polys[i]
    vs = [verts[v].co for v in poly.vertices[:3]]
    a, b = rnd.random(), rnd.random()
    if a + b > 1: a, b = 1 - a, 1 - b
    return vs[0] + (vs[1] - vs[0]) * a + (vs[2] - vs[0]) * b, poly.normal.copy()


for _ in range(42000):
    p, n = zufallspunkt()
    if p.z < 0.12 or gesperrt(p): continue
    d, fl, tag = naechstes(p)
    L = max(0.14, min(0.42, d * (0.78 if tag != "kopf" else 0.5)))
    if p.y > 3.6: L = max(0.14, L * 0.85)
    if nah(p, L * 0.5): continue
    raster.setdefault((int(p.x // CELL), int(p.y // CELL), int(p.z // CELL)), []).append(p)
    punkte.append((p, n, fl, L, tag))

print("Schuppen:", len(punkte))
for p, n, fl, L, tag in punkte:
    schuppe(SCH, p, n, fl, L, L * 0.82, L * 0.07, rnd.choice((0, 0, 1, 1, 2)))
    # Kristalle zwischen den Platten (oben/aussen, nicht unter dem Bauch)
    if n.z > -0.1 and tag != "kopf" and rnd.random() < 0.16:
        kristall(KRI, p, n * 0.75 + fl * 0.55 + Z * 0.2, L * rnd.uniform(1.3, 2.0), L * 0.17, rnd.choice(("kcyan", "kmag", "kmix")))


# ---------------------------------------------------------------- Ruecken-, Seiten- und Schwanzreihen
def spine_punkt(s):
    """s in Bogenlaenge ab Hals oben (SPINE[3]) bis Schwanzende."""
    pts = SPINE[3:]
    for i in range(len(pts) - 1):
        l = (pts[i + 1] - pts[i]).length
        if s <= l: return pts[i] + (pts[i + 1] - pts[i]) * (s / l), (pts[i + 1] - pts[i]).normalized()
        s -= l
    return pts[-1], (pts[-1] - pts[-2]).normalized()


laenge = sum((SPINE[i + 1] - SPINE[i]).length for i in range(3, len(SPINE) - 1))
s = 0.12; i = 0
while s < laenge - 0.15:
    p, t = spine_punkt(s)
    up = V((0, -t.z, t.y)); up = up if up.z >= 0 else -up
    up.normalize()
    rel = s / laenge
    # Groessenprofil: Hals mittel, Schultern/Ruecken gross, Schwanz abnehmend
    if rel < 0.2: L = 0.55 + rel * 2.2
    elif rel < 0.45: L = 1.0 - (rel - 0.2) * 0.4
    else: L = 0.9 - (rel - 0.45) * 1.1
    q, nn = oberflaeche(p, up)
    if q is not None:
        buendel(KRI, q, up + t * 0.18, L * 1.25, L * 0.2, "kmag" if i % 2 == 0 else "kcyan", versenkt=0.12)
        for sx in (-1, 1):
            side = (up * math.cos(math.radians(50)) + V((sx, 0, 0)) * math.sin(math.radians(50))).normalized()
            q2, n2 = oberflaeche(p + t * 0.13, side)
            if q2 is not None and rel > 0.05:
                kristall(KRI, q2, side * 0.75 + t * 0.6, L * 0.6, L * 0.1, "kmix" if i % 2 else "kcyan")
    s += 0.3 if rel < 0.5 else 0.24; i += 1

# Bauchplatten: breite, quer liegende Baender unter Hals, Bauch und Schwanz (erst unterhalb des Kopfes)
s = 0.75
while s < laenge - 0.3:
    p, t = spine_punkt(s)
    up = V((0, -t.z, t.y)); up = up if up.z >= 0 else -up
    up.normalize()
    q, nn = oberflaeche(p, -up)
    d, fl, tag = naechstes(q) if q is not None else (0, t, "")
    if q is not None and nn.z < 0.2:
        breite = max(0.18, min(0.75, d * 1.25))
        schuppe(SCH, q, nn, t, 0.24 if s / laenge < 0.6 else 0.18, breite, 0.03, 2)
    s += 0.17

# Schwanzklinge
pe, te = SPINE[-1], (SPINE[-1] - SPINE[-2]).normalized()
kristall(KRI, pe - te * 0.1, te + Z * 0.25, 1.3, 0.26, "kmix", flach=0.4, versenkt=0.1, n=6)
for sx in (-1, 1):
    kristall(KRI, pe - te * 0.35, te + V((sx * 0.55, 0, 0.35)), 0.55, 0.13, "kmag", flach=0.5)

# ---------------------------------------------------------------- Kopf: Krone, Wangen, Kinn, Augen, Brauen, Zaehne, Rachen
HC = V((0, -2.35, 4.52))
krone = [((0, 0.55, 1), 1.0, "kcyan"), ((0, 1, 0.45), 0.85, "kmag"), ((0, 0.2, 1), 0.7, "kmag")]
for sx in (-1, 1):
    krone += [((sx * 0.45, 0.5, 1), 0.9, "kmix"), ((sx * 0.85, 0.55, 0.7), 0.78, "kcyan"), ((sx * 1, 0.45, 0.25), 0.66, "kmag"),
              ((sx * 0.9, 0.7, -0.1), 0.52, "kcyan"), ((sx * 0.3, 0.95, 0.75), 0.75, "kcyan"), ((sx * 0.62, 0.95, 0.25), 0.62, "kmix"),
              ((sx * 0.25, -0.15, 1), 0.42, "kcyan"), ((sx * 0.55, 0.1, 1), 0.58, "kmag"), ((sx * 0.75, 0.25, 0.85), 0.6, "kmix")]
for d, L, gr in krone:
    d = V((d[0], d[1] + 0.6, d[2]))          # nach hinten gekaemmt wie im Konzept
    q, n = oberflaeche(HC, d)
    if q is not None: kristall(KRI, q, V(d), L * 1.3, L * 0.15, gr)
for _ in range(14):   # dichte kleinere Kronen-Kristalle dazwischen
    d = V((rnd.uniform(-1, 1), rnd.uniform(0.1, 1), rnd.uniform(0.1, 1)))
    q, n = oberflaeche(HC, d)
    if q is not None: kristall(KRI, q, d, rnd.uniform(0.45, 0.75), 0.07, rnd.choice(("kcyan", "kmag", "kmix")))
# Gesichtsrahmen: Wangen-/Kiefer-Kristalle seitlich nach hinten, Stirnkristall, kleine Spitzen auf dem Nasenruecken
for sx in (-1, 1):
    for innen, d, L, gr in (((sx * 0.15, -2.6, 4.3), (sx * 1, 0.35, 0.15), 0.7, "kcyan"),
                            ((sx * 0.15, -2.5, 4.15), (sx * 1, 0.45, -0.3), 0.62, "kmag"),
                            ((sx * 0.1, -2.45, 4.0), (sx * 0.9, 0.5, -0.75), 0.5, "kcyan"),
                            ((sx * 0.05, -2.6, 3.95), (sx * 0.35, 0.3, -1), 0.4, "kmix"),
                            ((sx * 0.05, -3.0, 3.75), (sx * 0.5, 0.2, -1), 0.28, "kmag"),
                            ((sx * 0.15, -2.45, 4.45), (sx * 1, 0.3, 0.55), 0.75, "kmix"),
                            ((sx * 0.1, -2.2, 3.85), (sx * 1, 0.3, -0.5), 0.5, "kmag"),
                            ((sx * 0.08, -3.2, 4.4), (sx * 0.6, 0.3, 1), 0.2, "kcyan")):
        q, n = oberflaeche(innen, d)
        if q is not None: kristall(KRI, q, V(d), L, L * 0.15, gr)
for innen, d, L, gr in (((0, -2.7, 4.55), (0, 0.25, 1), 0.55, "kcyan"), ((0, -3.05, 4.45), (0, 0.45, 1), 0.26, "kmag"),
                        ((0, -3.35, 4.4), (0, 0.5, 1), 0.18, "kcyan")):
    q, n = oberflaeche(innen, d)
    if q is not None: kristall(KRI, q, V(d), L, L * 0.17, gr)
# Reihen kleiner Kristalle seitlich auf dem Nasenruecken + Stacheln unter dem Unterkiefer
for sx in (-1, 1):
    for k, y in enumerate((-3.55, -3.35, -3.15, -2.95)):
        q, n = oberflaeche(V((sx * 0.08, y, 4.38)), V((sx * 0.55, 0.3, 1)))
        if q is not None: kristall(KRI, q, V((sx * 0.5, 0.6, 1)), 0.16 + k * 0.05, 0.035, "kcyan" if k % 2 else "kmag")
    for k, y in enumerate((-3.3, -3.0, -2.7)):
        q, n = oberflaeche(V((sx * 0.05, y, z_unten(y) - 0.1)), V((sx * 0.6, 0.2, -1)))
        if q is not None: kristall(KRI, q, V((sx * 0.5, 0.7, -1)), 0.2 + k * 0.08, 0.045, "kmag" if k % 2 else "kcyan")

for sx, (p, n) in AUGEN.items():
    if p is None: print("AUGE fehlt", sx); continue
    f = V((0, -1, 0)); f = (f - n * f.dot(n)).normalized(); u = n.cross(f).normalized()
    if u.z < 0: u = -u
    # schraeges Mandelauge: aussen/hinten hoch, innen/vorne tief (boese)
    um = [p - f * 0.26 + u * 0.12, p + u * 0.09 - f * 0.02, p + f * 0.2 - u * 0.05, p - u * 0.07 - f * 0.05]
    top = p + n * 0.07
    for k in range(4):
        KRI.face([um[k], um[(k + 1) % 4], top], [uv_g("auge", 0.1), uv_g("auge", 0.1), uv_g("auge", 0.95)], 3, innen=p - n * 0.2)
    # Braue: kantige Platte schraeg ueber dem Auge (innen tief = boese)
    a = p - f * 0.22 + u * 0.17 + n * 0.04; b = p + f * 0.2 + u * 0.05 + n * 0.05
    prisma(SCH, a, b, 0.085, 0.06, uv_s("p3"), n=4)

# Zaehne (oben nach unten, unten nach oben), vorne Fangzaehne
ZAHN = Geo("KD_Zaehne")
ZAHN_N = 0
for sx in (-1, 1):
    for k in range(10):
        y = -3.5 + k * 0.08; xr = 0.06 + k * 0.016
        zmid = (4.17 + z_unten(y)) / 2
        for richtung in (1, -1):           # 1 = Oberkiefer (Zahn zeigt nach unten), -1 = Unterkiefer
            q, n = treffer((sx * xr, y, zmid), (0, 0, richtung))
            if q is None or abs(q.z - zmid) > 0.3: continue
            if richtung == 1: L = 0.24 if k < 2 else rnd.uniform(0.11, 0.16)
            else: L = 0.2 if k < 2 else rnd.uniform(0.08, 0.13)
            d = V((0, 0.15, -richtung)).normalized()
            b = q - d * 0.03; spitze = q + d * L
            d0, x0, y0 = rahmen(d)
            rz = 0.04 if k < 2 else 0.03
            ring = [b + (x0 * math.cos(j * 2 * math.pi / 3) + y0 * math.sin(j * 2 * math.pi / 3)) * rz for j in range(3)]
            for j in range(3):
                ZAHN.face([ring[j], ring[(j + 1) % 3], spitze], uv_s("zahn"), 0, innen=b)
            ZAHN_N += 1
print("Zaehne:", ZAHN_N)

# ---------------------------------------------------------------- Beine: Kristall-Buendel + Krallen
for sx in (-1, 1):
    v = BEINE[("v", sx)]; h = BEINE[("h", sx)]
    bl = [(v[1] * 0.5 + v[0] * 0.5, V((sx * 0.8, -0.3, 0.6)), 0.55), (v[1], V((sx * 0.7, -0.5, 0.5)), 0.5),
               (v[2] * 0.6 + v[1] * 0.4, V((sx * 0.4, -0.8, 0.45)), 0.42), (v[2], V((sx * 0.3, -0.85, 0.6)), 0.36),
               (h[1], V((sx * 0.8, -0.2, 0.5)), 0.5), (h[0] * 0.5 + h[1] * 0.5, V((sx * 0.85, 0.3, 0.6)), 0.55),
               (h[2], V((sx * 0.5, 0.7, 0.55)), 0.42), (h[3] + V((0, 0, 0.18)), V((sx * 0.3, -0.7, 0.75)), 0.3),
               (v[3] + V((0, 0, 0.18)), V((sx * 0.3, -0.7, 0.75)), 0.3)]
    for c, d, L in bl:
        L *= 1.35
        for j in range(4):
            dj = (V(d).normalized() + V((rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), rnd.uniform(-0.1, 0.3)))).normalized()
            q, n = oberflaeche(c, dj)
            if q is not None:
                kristall(KRI, q, dj + Z * 0.2, L * (1.0 if j == 0 else rnd.uniform(0.55, 0.8)), L * 0.17, rnd.choice(("kcyan", "kmag", "kmix")))
    for leg in (v, h):
        fo = leg[3]
        for k in (-1.5, -0.5, 0.5, 1.5):
            tip = fo + V((k * 0.21, -0.5, -0.08))
            kristall(KRI, tip + V((0, 0.06, 0.02)), V((k * 0.15, -1, -0.6)), 0.4, 0.075, "kmix" if abs(k) > 1 else "kcyan", versenkt=0.3)
            # zwei Panzerplaettchen oben auf jeder Zehe
            basis = fo + V((k * 0.15, -0.22, -0.02))
            for tt in (0.25, 0.7):
                m = basis + (tip - basis) * tt
                q, n = oberflaeche(m, V((0, -0.2, 1)))
                if q is not None: schuppe(SCH, q, n, tip - basis, 0.17, 0.15, 0.03, 1)
    # grosse Ruestungsplatten an Schulter/Ellbogen/Huefte/Knie (aussen), Fliessrichtung nach unten
    for c, aus in ((v[0] * 0.55 + v[1] * 0.45, V((sx, -0.2, 0.35))), (v[1], V((sx, -0.35, 0.1))),
                   (v[1] * 0.5 + v[2] * 0.5, V((sx, -0.5, 0))), (h[0] * 0.5 + h[1] * 0.5, V((sx, 0.1, 0.3))),
                   (h[1], V((sx, -0.4, 0.1))), (h[2], V((sx, 0.5, 0)))):
        for j, dz in enumerate((0.12, -0.12)):
            q, n = oberflaeche(c + V((0, 0, dz)), aus)
            if q is not None: schuppe(SCH, q + n * 0.03, n, V((0, 0, -1)), 0.46 - j * 0.08, 0.4, 0.07, 1 + j)

# Brust-Chevrons (V-Platten auf der Brustmitte)
for k in range(7):
    t = k / 6
    innen = V((0, -1.0 - 0.3 * (1 - t), 1.75 + 1.25 * (1 - t)))
    for sx in (-1, 1):
        d = V((sx * 0.5, -1, -0.1)).normalized()
        q, n = oberflaeche(innen + V((sx * 0.14, 0, 0)), d)
        if q is None: continue
        schuppe(SCH, q + n * 0.04, n, V((-sx * 0.7, 0, -1)), 0.62 - t * 0.12, 0.48, 0.09, 2)

# ---------------------------------------------------------------- Fluegel
FL = Geo("KD_Fluegel")
for sx in (-1, 1):
    # Arm bildet die Oberkante (Schulter -> Ellbogen -> Handgelenk oben aussen), Finger haengen nach unten
    W0, W1, W2 = V((sx * 0.45, -0.55, 2.95)), V((sx * 1.7, -0.05, 4.55)), V((sx * 3.2, 0.2, 5.15))
    F = [V((sx * 4.65, 0.4, 4.2)), V((sx * 4.5, 0.55, 3.15)), V((sx * 3.95, 0.68, 2.35)), V((sx * 3.15, 0.8, 1.95)),
         V((sx * 2.15, 0.85, 2.05))]
    B = V((sx * 0.6, 0.55, 2.6))
    # Fluegel nach hinten anwinkeln (von der Seite sieht man die Haut wie im Konzept)
    def sw(q): return V((q.x, q.y + max(0.0, abs(q.x) - 0.5) * 0.5, q.z))
    W1, W2, B = sw(W1), sw(W2), sw(B); F = [sw(f) for f in F]
    # Knochen (kraeftiger Arm, Finger verjuengt)
    prisma(FL, W0, W1, 0.22, 0.18, uv_s("knochen"), n=6); prisma(FL, W1, W2, 0.18, 0.13, uv_s("knochen"), n=6)
    for f in F: prisma(FL, W2, f, 0.1, 0.035, uv_s("knochen"))
    # Panzerplatten auf dem Arm
    for a, b in ((W0, W1), (W1, W2)):
        for j in range(6):
            t = (j + 0.5) / 6; p = a + (b - a) * t
            for out, bs in ((V((0, -0.5, 1)).normalized(), 1), (V((0, -1, -0.2)).normalized(), 2)):
                schuppe(FL, p + out * 0.13, out, b - a, 0.3, 0.26, 0.04, bs)
    # Plaettchen auf den Fingern (Vorderseite) + Adern in der Haut
    for f in F:
        for t in (0.15, 0.35, 0.55, 0.75):
            p = W2 + (f - W2) * t; rr = 0.1 + (0.035 - 0.1) * t
            schuppe(FL, p + V((0, -rr - 0.01, 0)), V((0, -1, 0.15)), f - W2, 0.2 - t * 0.08, 0.15 - t * 0.05, 0.025, 1)
    # Haut (doppelseitig, leicht gewoelbt, Verlauf dunkel->magenta zum Rand)
    kette = F + [B]

    def haut(a, b, c, ta, tb, tc):
        for flip in (False, True):
            nn = (b - a).cross(c - a).normalized() * (0.012 if not flip else -0.012)
            P = [a + nn, b + nn, c + nn]; U = [uv_g("haut", ta), uv_g("haut", tb), uv_g("haut", tc)]
            if flip: P.reverse(); U.reverse()
            FL.face(P, U, 2)
    for k in range(len(kette) - 1):
        a, b = kette[k], kette[k + 1]
        bucht = W2 + ((a + b) / 2 - W2) * 0.72
        mitte = W2 + ((a + b) / 2 - W2) * 0.45 + V((0, 0.14, 0))
        tb = 0.98 if k < len(kette) - 2 else 0.55
        haut(W2, a, mitte, 0.08, 0.98, 0.45); haut(a, bucht, mitte, 0.98, 0.8, 0.45)
        haut(bucht, b, mitte, 0.8, tb, 0.45); haut(b, W2, mitte, tb, 0.08, 0.45)
        # Adern: vom Handgelenk zur Bucht und kurze Seitenaeste
        prisma(FL, W2 + (mitte - W2) * 0.15, bucht + (W2 - bucht) * 0.08, 0.022, 0.01, uv_s("knochen"), n=4)
        for tt in (0.45, 0.7):
            q = W2 + (bucht - W2) * tt
            for z_ in (a, b):
                prisma(FL, q, q + (z_ - q) * 0.35, 0.014, 0.006, uv_s("knochen"), n=3)
    haut(W1, W2, B, 0.1, 0.08, 0.5); haut(W0, W1, B, 0.1, 0.1, 0.45)
    haut(W0, W1, W0 + (W1 - W0) * 0.5 + V((0, -0.35, 0.15)), 0.1, 0.1, 0.6)
    haut(W1, W2, W1 + (W2 - W1) * 0.5 + V((sx * 0.05, -0.3, 0.1)), 0.1, 0.1, 0.6)
    # Kristalle: Vorderkante (Arm) + Fingerspitzen + entlang der Finger
    for a, b, nn in ((W0, W1, 6), (W1, W2, 6)):
        for j in range(nn):
            t = (j + 0.5) / nn; p = a + (b - a) * t
            d = (b - a).normalized(); out = (V((0, -0.3, 1)) + V((sx * 0.35, 0, 0))).normalized()
            kristall(FL, p + out * 0.12, out + d * 0.45, rnd.uniform(0.7, 1.05), 0.11, rnd.choice(("kcyan", "kmag", "kmix")))
    kristall(FL, W2 + V((0, -0.05, 0.08)), V((sx * 0.3, -0.2, 1)), 0.85, 0.12, "kcyan")
    for k, f in enumerate(F):
        d = (f - W2).normalized()
        kristall(FL, f - d * 0.05, d, 0.95 if k > 0 else 0.75, 0.085, "kmix" if k % 2 else "kmag", versenkt=0.15)
        for t in (0.3, 0.6):
            p = W2 + (f - W2) * t
            kristall(FL, p + V((0, -0.08, 0)), d * 0.7 + V((0, -0.5, 0.3)), 0.35, 0.055, "kcyan" if t < 0.5 else "kmag")

# Fluegel-Kristalle liegen in FL mit Material 1 -> beim Export eigene Teile; fuer Render egal
OBJS = [body] + SCH.obj() + KRI.obj() + ZAHN.obj() + FL.obj()

# ---------------------------------------------------------------- Szene + Renders
sc = C.scene
try: sc.render.engine = "BLENDER_EEVEE_NEXT"
except TypeError: sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x = sc.render.resolution_y = 900
w = D.worlds.new("Hell"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (0.92, 0.92, 0.96, 1); bg.inputs["Strength"].default_value = 0.55
for nm, e, rot in (("Sonne", 3.0, (50, 8, -30)), ("Fuell", 1.1, (60, 0, 150))):
    l = D.lights.new(nm, "SUN"); l.energy = e; lo = D.objects.new(nm, l); sc.collection.objects.link(lo)
    lo.rotation_euler = [math.radians(a) for a in rot]
sc.render.film_transparent = True   # Hintergrund spaeter weiss (wie Konzept)
try:
    nt = D.node_groups.new("KD_Comp", "CompositorNodeTree")
    nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = nt.nodes.new("CompositorNodeRLayers"); gl = nt.nodes.new("CompositorNodeGlare"); go = nt.nodes.new("NodeGroupOutput")
    gl.inputs["Type"].default_value = "Bloom"
    for nm, v in (("Threshold", 0.9), ("Strength", 0.4), ("Size", 0.5)):
        if nm in gl.inputs: gl.inputs[nm].default_value = v
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"]); nt.links.new(gl.outputs["Image"], go.inputs[0])
    sc.compositing_node_group = nt
except Exception as ex:
    print("BLOOM nicht gesetzt:", ex)

cam = D.cameras.new("Kamera"); cam.lens = 50
co = D.objects.new("Kamera", cam); sc.collection.objects.link(co); sc.camera = co
ANSICHTEN = [("vorne", (0, -12.2, 3.6), (0, 0.3, 2.95)), ("seite", (13.6, 0.7, 3.4), (0, 0.7, 2.75)),
             ("hinten", (0, 13.2, 3.8), (0, 0.5, 2.95)), ("schraeg", (7.8, -8.6, 4.6), (0, 0.6, 2.75)),
             ("kopf", (2.2, -6.2, 4.9), (0, -2.7, 4.3)), ("kopf_vorne", (0, -7.6, 4.75), (0, -2.8, 4.4)),
             ("kopf_seite", (5.4, -2.75, 4.5), (0, -2.75, 4.35))]
if len(ARGS) > 1 and ARGS[1] == "kopf":
    ANSICHTEN = [a for a in ANSICHTEN if a[0].startswith("kopf")]
for name, pos, ziel in ANSICHTEN:
    co.location = pos; co.rotation_euler = (V(ziel) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(OUT, "Renders", f"kd_{name}.png")
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "kristalldrache.blend"))
print("FERTIG")
