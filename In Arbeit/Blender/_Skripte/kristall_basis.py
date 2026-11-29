# Gemeinsame Bausteine fuer die Kristallhoehlen-Tiere (aus kristalldrache.py herausgeloest).
# Vor dem exec setzen: TIERNAME (Dateiname), PREFIX (Objekt-Praefix), optional EXTRA_GRAD {name: [hex...]}, SEED.
#   exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kristall_basis.py"), encoding="utf-8").read())
# Atlas: Volltoene links (4x4), Verlaeufe rechts (max. 8 Streifen). Materialindex: 0 Panzer, 1 Kristall/Glow, 2 Haut, 3 Auge.
import bpy, bmesh, math, random, os, sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGS[0]
os.makedirs(os.path.join(OUT, "Renders"), exist_ok=True)
D = bpy.data; C = bpy.context
K = 1.0 / 0.574
rnd = random.Random(SEED if "SEED" in globals() else 11)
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
SOLID.update(globals().get("SOLID_OVERRIDE", {}))
GRAD.update(globals().get("GRAD_OVERRIDE", {}))
GRAD.update(globals().get("EXTRA_GRAD", {}))
assert len(GRAD) <= 8, "max. 8 Verlaeufe im Atlas"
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
    img = D.images.new(PREFIX + "_Atlas", N, N, alpha=False); img.pixels = px
    img.filepath_raw = os.path.join(OUT, TIERNAME + "_atlas.png"); img.file_format = "PNG"; img.save()
    return img


IMG = atlas()


def material(name, emission=0.0, rough=0.45, back=False, metall=0.0):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = IMG; t.interpolation = "Linear"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metall
    if emission > 0:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emission
    m.use_backface_culling = False
    return m


M_PANZER = material(PREFIX + "_Panzer", rough=0.38)
M_GLOW = material(PREFIX + "_Kristall", emission=0.75, rough=0.15)
M_HAUT = material(PREFIX + "_Haut", emission=0.35, rough=0.6)
M_AUGE = material(PREFIX + "_Auge", emission=4.0, rough=0.2)
M_GOLD = material(PREFIX + "_Gold", rough=0.25, metall=1.0)
MATS = [M_PANZER, M_GLOW, M_HAUT, M_AUGE, M_GOLD]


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
        gold = {tuple(round(c, 5) for c in uv_s(g)) for g in globals().get("GOLD_NAMEN", ())}
        if gold:
            s.f = [(f[0], f[1], 4) if f[2] == 0 and all(tuple(round(c, 5) for c in u) in gold for u in f[1]) else f for f in s.f]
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


def schuppe(g, p, nrm, vor, L, B, H, basis, farben=None):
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
        g.face([um[k], um[k2], ob[k2], ob[k]], uv_s(farben[2]) if farben else uv_s(f"p{min(4, basis + 2)}"), 0, innen=innen)   # Fase hell
    grat_v = p + f * (L * -0.34) + n * (H * 1.5); grat_h = p + f * (L * 0.5) + n * (H * 2.3)
    top = uv_s(f"p{basis}"); top2 = uv_s(f"p{min(4, basis + 1)}")
    if farben: top, top2 = uv_s(farben[0]), uv_s(farben[1])
    g.face([ob[0], ob[1], ob[2], grat_h, grat_v], top, 0, innen=innen)
    g.face([ob[2], ob[3], grat_h], top, 0, innen=innen)
    g.face([ob[0], grat_v, grat_h, ob[4], ob[5]], top2, 0, innen=innen)
    g.face([ob[4], grat_h, ob[3]], top2, 0, innen=innen)




# ---------------------------------------------------------------- Metaball-Koerper
class MB:
    """Sammelt Metaball-Elemente; mesh() macht daraus einen facettierten Koerper (Smooth + Decimate, flach)."""
    def __init__(s, res=0.05):
        s.mb = D.metaballs.new(PREFIX + "_MB"); s.mb.resolution = res; s.mb.render_resolution = res; s.mb.threshold = 0.6

    def cap(s, a, b, r, neg=False):
        a, b = V(a), V(b); d = b - a
        e = s.mb.elements.new(); e.type = 'CAPSULE'; e.co = (a + b) / 2
        e.rotation = V((1, 0, 0)).rotation_difference(d.normalized()); e.radius = r * K; e.size_x = d.length / 2
        e.stiffness = 2.0; e.use_negative = neg

    def ell(s, c, size, axis=(1, 0, 0), neg=False):
        e = s.mb.elements.new(); e.type = 'ELLIPSOID'; e.co = V(c); e.radius = 1.0; e.stiffness = 2.0
        e.rotation = V((1, 0, 0)).rotation_difference(V(axis).normalized())
        e.size_x, e.size_y, e.size_z = size[0] * K, size[1] * K, size[2] * K; e.use_negative = neg

    def kbox(s, c, L, B, H, tilt, rund=0.0, typ='CUBE', neg=False):
        """lokale x-Achse = nach hinten (+y), tilt kippt die Vorderseite nach unten; L/B/H halbe Laenge/Breite/Hoehe."""
        from mathutils import Quaternion
        e = s.mb.elements.new(); e.type = typ; e.co = V(c); e.stiffness = 2.0; e.use_negative = neg
        e.rotation = Quaternion((1, 0, 0), math.radians(tilt)) @ Quaternion((0, 0, 1), math.pi / 2)
        if typ == 'CUBE':
            e.radius = rund * K
            e.size_x, e.size_y, e.size_z = max(L - rund, 0.005), max(B - rund, 0.005), max(H - rund, 0.005)
        else:
            e.radius = 1.0; e.size_x, e.size_y, e.size_z = L * K, B * K, H * K

    def mesh(s, ziel_flaechen=7000, faerben=None):
        mo = D.objects.new(PREFIX + "_MB", s.mb); C.scene.collection.objects.link(mo)
        C.view_layer.update(); dg = C.evaluated_depsgraph_get()
        me = D.meshes.new_from_object(mo.evaluated_get(dg)); D.objects.remove(mo); D.metaballs.remove(s.mb)
        me.name = PREFIX + "_Koerper"
        o = D.objects.new(PREFIX + "_Koerper", me); C.scene.collection.objects.link(o)
        n0 = len(me.polygons)
        for mod, kw in (("SMOOTH", dict(factor=0.6, iterations=3)), ("DECIMATE", dict(ratio=min(1.0, ziel_flaechen / max(1, n0))))):
            m = o.modifiers.new(mod, mod)
            for k_, v_ in kw.items(): setattr(m, k_, v_)
            with C.temp_override(object=o, active_object=o, selected_objects=[o]):
                bpy.ops.object.modifier_apply(modifier=m.name)
        for m in MATS: me.materials.append(m)
        uvl = me.uv_layers.new(name="UVMap")
        for p in me.polygons:
            p.use_smooth = False; p.material_index = 0
            uv = uv_s("k0" if rnd.random() < 0.6 else "k1")
            if faerben:
                r = faerben(p)
                if r: p.material_index, uv = r
            for li in p.loop_indices: uvl.data[li].uv = uv
        print(f"MESH {o.name}: {sum(len(p.vertices) - 2 for p in me.polygons)} Dreiecke (aus {n0})")
        return o


class Oberflaeche:
    """Raycasts/Zufallspunkte auf dem Koerper-Mesh (nur gegen den Koerper, nie gegen die Szene)."""
    def __init__(s, body):
        import bisect
        s.body = body; s.bisect = bisect
        bm = bmesh.new(); bm.from_mesh(body.data); bm.faces.ensure_lookup_table()
        s.bvh = BVHTree.FromBMesh(bm); bm.free()
        s.polys = body.data.polygons; s.verts = body.data.vertices
        s.kum = []; acc = 0.0
        for p in s.polys:
            acc += p.area; s.kum.append(acc)

    def treffer(s, von, richtung):
        loc, nrm, idx, dist = s.bvh.ray_cast(V(von), V(richtung).normalized())
        return (loc, nrm) if loc is not None else (None, None)

    def punkt(s, p_innen, aussen):
        a = V(aussen).normalized()
        return s.treffer(V(p_innen) + a * 4.0, -a)

    def zufall(s):
        i = s.bisect.bisect_left(s.kum, rnd.uniform(0, s.kum[-1])); poly = s.polys[min(i, len(s.polys) - 1)]
        vs = [s.verts[v].co for v in poly.vertices[:3]]
        a, b = rnd.random(), rnd.random()
        if a + b > 1: a, b = 1 - a, 1 - b
        return vs[0] + (vs[1] - vs[0]) * a + (vs[2] - vs[0]) * b, poly.normal.copy()


def streuen(ofl, anzahl, groesse, gesperrt=None, abstand=0.5, zelle=0.12):
    """Dart-Throwing: liefert [(p, n, L)] ohne Ueberlappung; groesse(p) -> Plattenlaenge oder None."""
    raster = {}; out = []

    def nah(p, d):
        cx, cy, cz = int(p.x // zelle), int(p.y // zelle), int(p.z // zelle); r = int(d // zelle) + 1
        for i in range(cx - r, cx + r + 1):
            for j in range(cy - r, cy + r + 1):
                for k in range(cz - r, cz + r + 1):
                    for q in raster.get((i, j, k), ()):
                        if (q - p).length < d: return True
        return False
    for _ in range(anzahl):
        p, n = ofl.zufall()
        if gesperrt and gesperrt(p, n): continue
        L = groesse(p)
        if not L or nah(p, L * abstand): continue
        raster.setdefault((int(p.x // zelle), int(p.y // zelle), int(p.z // zelle)), []).append(p)
        out.append((p, n, L))
    return out


def ketten_fluss(ketten):
    """ketten: Liste von Punktlisten (in Fliessrichtung). Liefert f(p) -> (abstand, richtung, kettenindex)."""
    segs = []
    for ki, P in enumerate(ketten):
        P = [V(q) for q in P]
        for i in range(len(P) - 1): segs.append((P[i], P[i + 1], (P[i + 1] - P[i]).normalized(), ki))

    def f(p):
        best = None
        for a, b, fl, ki in segs:
            ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared)); d = (p - (a + ab * t)).length
            if best is None or d < best[0]: best = (d, fl, ki)
        return best
    return f


# ---------------------------------------------------------------- Szene + Renders
def szene_rendern(ansichten, blend_name, kuerzel, nur=None):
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
    sc.render.film_transparent = True
    try:
        nt = D.node_groups.new(PREFIX + "_Comp", "CompositorNodeTree")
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
    for name, pos, ziel in ansichten:
        if nur and not name.startswith(nur): continue
        co.location = pos; co.rotation_euler = (V(ziel) - V(pos)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(OUT, "Renders", f"{kuerzel}_{name}.png")
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, blend_name))
    print("FERTIG")
