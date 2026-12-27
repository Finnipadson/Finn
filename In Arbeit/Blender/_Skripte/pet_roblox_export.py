"""pet_roblox_export.py - Bubble-Safari-Pet (.blend) -> Roblox-FBX mit EINER Paletten-Textur.
Headless: blender -b <pet>.blend --python pet_roblox_export.py -- <out_dir> <Name> [hoehe_studs]
- Umriss (Solidify BK_Outline*) und Bevel werden weggelassen (Bevel verdreifacht die Dreiecke).
- Alle Farben in eine 256-px-Palette (8x8 Zellen a 32 px); jede Flaeche bekommt die UV der Zellmitte.
- Nicht leuchtende Flaechen -> Panzer_1..n (je <= 18000 Dreiecke), leuchtende -> Glow (in Roblox Neon).
- 1 BU = 1 Stud, Boden bei 0, mittig, Vorderseite (-Y in Blender) -> -Z in Roblox.
- --glieder: je Blender-Teil (Body, Head, Jaw, Tail, WingL, EarR, ...) eigene Meshes <Teil>, <Teil>_Glow, <Teil>_2 ...;
  das Manifest bekommt "joints" {Teil: {parent, pivot}} (pivot relativ zur Bounding-Box-Mitte, Studs, Blender-Achsen)
  -> Idle-Animation in Roblox (PetIdle.client.lua)."""
import bpy, bmesh, sys, os, json
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:]
OUT, NAME = argv[0], argv[1]; H = float(argv[2]) if len(argv) > 2 else 4.0
MAX_TRIS, GRID, CELLPX = 18000, 8, 32
os.makedirs(OUT, exist_ok=True)

def lin2srgb(c): return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
def mat_color(m):
    if m.get("bk_color") is not None: return tuple(lin2srgb(v) for v in tuple(m["bk_color"])[:3])
    if m.use_nodes:
        bs = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bs: return tuple(lin2srgb(v) for v in tuple(bs.inputs[0].default_value)[:3])
    return tuple(m.diffuse_color[:3])

src = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and "Pedestal" not in o.name and "Plate" not in o.name]
for o in src:
    for md in o.modifiers:
        if md.type in ("SOLIDIFY", "BEVEL"): md.show_viewport = False
bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get()
GLIEDER = "--glieder" in argv
ZWEI = {"HeadL": "Head", "JawL": "Jaw", "HeadR": "Head2", "JawR": "Jaw2"}      # Zweikopf-Tiere: Skripte im Spiel erwarten Head/Jaw, der zweite Kopf heisst Head2/Jaw2
if any(o.name.split("_")[1:2] == ["Head"] for o in src): ZWEI = {}                 # drei Koepfe (Frost-Zerberus): Head, HeadL, HeadR bleiben, wie sie heissen
key_of = lambda o: (lambda k: ZWEI.get(k, k))(o.name.split("_")[1]) if o.name.count("_") >= 1 else None   # <Pet>_<Teil>[_Trim|_Print]
joints = {}
for o in src:
    kk = key_of(o)
    if kk and kk not in joints and not o.name.endswith(("_Trim", "_Print")):
        joints[kk] = {"parent": key_of(o.parent) if o.parent else None, "pivot_bu": tuple(o.matrix_world.translation)}
faces, colors = [], {}          # faces: (glow, colour index, [world coords], joint key)
for o in src:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(deps)); me.transform(o.matrix_world)
    for p in me.polygons:
        m = me.materials[p.material_index] if p.material_index < len(me.materials) else None
        if m is None or m.name in ("BK_Outline", "Material") or m.name.startswith("BK_Outline"): continue
        c = tuple(round(v, 3) for v in mat_color(m)); glow = bool(m.get("bk_glow", 0))
        ci = colors.setdefault(c, len(colors))
        faces.append((glow, ci, [me.vertices[i].co.copy() for i in p.vertices], key_of(o) or "Body"))
    bpy.data.meshes.remove(me)
if len(colors) > GRID * GRID:                                          # sehr aehnliche Toene zusammenlegen (kleinster Abstand x kleinere Flaechenzahl zuerst)
    cnt = {}; roh = len(colors); inv = {i: c for c, i in colors.items()}; ziel = {i: i for i in inv}
    for _, ci, *_r in faces: cnt[ci] = cnt.get(ci, 0) + 1
    lebt = set(inv); D = lambda a, b: sum(w * (inv[a][n] - inv[b][n]) ** 2 for n, w in enumerate((.3, .59, .11)))
    while len(lebt) > GRID * GRID:
        L_ = sorted(lebt); a, b = min(((a, b) for i, a in enumerate(L_) for b in L_[i + 1:]), key=lambda p: D(*p) * min(cnt.get(p[0], 1), cnt.get(p[1], 1)) ** .25)
        if cnt.get(a, 0) < cnt.get(b, 0): a, b = b, a
        ziel[b] = a; cnt[a] = cnt.get(a, 0) + cnt.get(b, 0); lebt.discard(b)
    def wurzel(i):
        while ziel[i] != i: i = ziel[i]
        return i
    neu = {i: n for n, i in enumerate(sorted(lebt))}; faces = [(g, neu[wurzel(c)], v, kk) for g, c, v, kk in faces]; colors = {inv[i]: n for i, n in neu.items()}; print("FARBEN", roh, "->", len(colors))

# Innenflaechen weglassen: eine Flaeche bleibt nur, wenn von ihr aus ein Strahl ins Freie kommt (je Glied getrennt, damit beim Bewegen nichts fehlt)
gedreht = [0]
def nur_sichtbare(faces, m=48):
    from mathutils.bvhtree import BVHTree
    import math
    R = [Vector((math.cos(i * 2.39996) * math.sqrt(1 - z * z), math.sin(i * 2.39996) * math.sqrt(1 - z * z), z)) for i in range(m) for z in [1 - (2 * i + 1) / m]]; aus = []
    for kk in {f[3] for f in faces}:
        fl = [f for f in faces if f[3] == kk]; vs, ps = [], []
        for f in fl:                                                                                 # Dreiecke statt Vielecke: leicht verdrehte Vierecke sind nicht eben, sonst liegt der Messpunkt unter der Oberflaeche
            k0 = len(vs); vs += f[2]; ps += [(k0, k0 + i, k0 + i + 1) for i in range(1, len(f[2]) - 1)]
        bvh = BVHTree.FromPolygons(vs, ps, epsilon=0.0)
        for f in fl:
            z = {1: 0, -1: 0}; Q = f[2]
            for i in range(1, len(Q) - 1):
                P = (Q[0], Q[i], Q[i + 1]); n = (P[1] - P[0]).cross(P[2] - P[0])
                if n.length < 1e-9: continue
                n.normalize(); c = (P[0] + P[1] + P[2]) / 3
                for p in [c] + [c.lerp(v, .85) for v in P]:
                    for sg in (1, -1): o = p + n * sg * 3e-4; z[sg] += sum(1 for d in R if d.dot(n) * sg > .05 and bvh.ray_cast(o, d)[0] is None)
            if z[1] + z[-1] == 0:                                                                     # fast verdeckt: mit dichtem Punktraster nachsehen, sonst fehlt spaeter ein sichtbarer Zipfel (Loch neben dem Krakenauge)
                for i in range(1, len(Q) - 1):
                    P = (Q[0], Q[i], Q[i + 1]); n = (P[1] - P[0]).cross(P[2] - P[0])
                    if n.length < 1e-9: continue
                    n.normalize(); g_ = max(3, min(14, int(max((P[0] - P[1]).length, (P[1] - P[2]).length, (P[0] - P[2]).length) / .025)))
                    for a_ in range(g_ + 1):
                        for b_ in range(g_ + 1 - a_):
                            u_, v_ = (a_ + .3) / (g_ + .9), (b_ + .3) / (g_ + .9); p = P[0] * (1 - u_ - v_) + P[1] * u_ + P[2] * v_
                            for sg in (1, -1): o = p + n * sg * 3e-4; z[sg] += sum(1 for d in R if d.dot(n) * sg > .05 and bvh.ray_cast(o, d)[0] is None)
                if z[1] + z[-1] == 0: continue
            if z[-1] > z[1]: f = (f[0], f[1], Q[::-1], f[3]); gedreht[0] += 1                       # Roblox zeichnet nur die Vorderseite: nach innen zeigende Flaechen umdrehen
            aus.append(f)
    return aus
def rundum(alle, aus, richt=int(os.environ.get("RICHT", 60)), G=int(os.environ.get("RASTER", 230))):
    """Rundum-Blick auf das ganze Modell: jede Flaeche, die man aus einer Richtung wirklich sieht, muss von dieser Seite da sein (sonst Loch in Roblox)."""
    from mathutils.bvhtree import BVHTree
    import math
    vs, ps, wer = [], [], []
    for i, f in enumerate(alle):
        k0 = len(vs); vs += f[2]
        for j in range(1, len(f[2]) - 1): ps.append((k0, k0 + j, k0 + j + 1)); wer.append((i, j))
    bvh = BVHTree.FromPolygons(vs, ps, epsilon=0.0); mi = Vector([(min(v[i] for v in vs) + max(v[i] for v in vs)) / 2 for i in range(3)]); rad = max((v - mi).length for v in vs)
    schl = lambda Q: tuple(sorted(tuple(round(c, 5) for c in v) for v in Q)); nrm = lambda Q: sum(((Q[j] - Q[0]).cross(Q[j + 1] - Q[0]) for j in range(1, len(Q) - 1)), Vector()); da = {}
    for f in aus: da.setdefault(schl(f[2]), []).append(nrm(f[2]))
    tr = {}
    for i in range(richt):
        z = 1 - (2 * i + 1) / richt; w = i * 2.39996; d = Vector((math.cos(w) * math.sqrt(1 - z * z), math.sin(w) * math.sqrt(1 - z * z), z)); a = d.orthogonal().normalized(); b = d.cross(a)
        for u in range(G):
            for v in range(G):
                h = bvh.ray_cast(mi + d * rad * 1.1 + a * ((u + .5) / G * 2 - 1) * rad + b * ((v + .5) / G * 2 - 1) * rad, -d)
                if h[0] is not None: f = wer[h[2]]; Q = alle[f[0]][2]; s = 1 if (Q[f[1]] - Q[0]).cross(Q[f[1] + 1] - Q[0]).dot(d) > 0 else -1; tr[(f, s)] = tr.get((f, s), 0) + 1
    neu = 0
    for ((i, j), s), n in tr.items():                                                                 # einzelne Dreiecke (verdrehte Vierecke koennen halb nach innen zeigen), hauchduenn versetzt, damit sie nicht mit der Rueckseite verschmelzen
        f = alle[i]; Q = f[2]; N = nrm(Q)
        if any((1 if N.dot(m_) > 0 else -1) == s for m_ in da.get(schl(Q), ())): continue
        T_ = [Q[0], Q[j], Q[j + 1]][::s]; nn = (T_[1] - T_[0]).cross(T_[2] - T_[0])
        if nn.length < 1e-9: continue
        aus.append((f[0], f[1], [v + nn.normalized() * .0015 for v in T_], f[3])); neu += 1
    print("RUNDUM ergaenzt", neu); return aus
def flach(fl):
    """Verdrehte (nicht ebene) Vielecke gleich in Dreiecke teilen: sonst teilt Blender sie spaeter anders als geprueft, und es bleibt ein Loch."""
    from mathutils.geometry import tessellate_polygon
    aus = []
    for f in fl:
        Q = f[2]; N = sum(((Q[j] - Q[0]).cross(Q[j + 1] - Q[0]) for j in range(1, len(Q) - 1)), Vector())
        if len(Q) < 4 or N.length < 1e-9 or max(abs((v - Q[0]).dot(N.normalized())) for v in Q) < 2e-3: aus.append(f); continue
        for i, j, k_ in tessellate_polygon([Q]):
            T_ = [Q[i], Q[j], Q[k_]]; n = (T_[1] - T_[0]).cross(T_[2] - T_[0])
            if n.length > 1e-9: aus.append((f[0], f[1], T_ if n.dot(N) >= 0 else T_[::-1], f[3]))
    return aus
if "--innen" not in argv: vorher = len(faces); alle = flach(faces); faces = rundum(alle, nur_sichtbare(alle)); print("INNEN", vorher, "->", len(faces), "gedreht", gedreht[0])

# Farbfelder wie beim letzten Export belassen: die Mutationsbilder im Spiel sind umgefaerbte Paletten und passen nur bei gleicher Reihenfolge
_alt = os.path.join(OUT, f"{NAME}_palette.png")
if os.path.exists(_alt):
    im = bpy.data.images.load(_alt); im.colorspace_settings.name = "Non-Color"; px = im.pixels[:]; w_ = im.size[0]; hx = lambda c: tuple(int(round(max(0, min(1, v)) * 255)) for v in c[:3])
    felder = {}
    for i in range(GRID * GRID): o_ = 4 * (((i // GRID) * CELLPX + CELLPX // 2) * w_ + (i % GRID) * CELLPX + CELLPX // 2); felder.setdefault(hx(px[o_:o_ + 3]), []).append(i)
    um = {}
    for c, i in sorted(colors.items(), key=lambda q: q[1]):
        if felder.get(hx(c)): um[i] = felder[hx(c)].pop(0)
    leer = [i for i in range(GRID * GRID) if i not in um.values()]
    for i in sorted(colors.values()):
        if i not in um: um[i] = leer.pop(0); print("FARBE NEU", i, "->", um[i])
    colors = {c: um[i] for c, i in colors.items()}; faces = [(g, um[c], v, kk) for g, c, v, kk in faces]; bpy.data.images.remove(im)

# palette texture (written as PNG by hand - Blender's img.pixels + save() gave a black image)
import zlib, struct
W = GRID * CELLPX; rows = []
cell = {i: c for c, i in colors.items()}
for y in range(W):
    cy = (W - 1 - y) // CELLPX; r = bytearray(1)     # filter byte 0; PNG row 0 = top = UV v 1
    for x in range(W):
        c = cell.get(cy * GRID + x // CELLPX, (1.0, 1.0, 1.0)); r += bytes(int(round(max(0, min(1, v)) * 255)) for v in c)
    rows.append(bytes(r))
def chunk(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
tex = os.path.join(OUT, f"{NAME}_palette.png")
SIG = bytes([137, 80, 78, 71, 13, 10, 26, 10])
open(tex, "wb").write(SIG + chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + chunk(b"IEND", b""))
img = bpy.data.images.load(tex)
uv_of = lambda i: (((i % GRID) + 0.5) / GRID, ((i // GRID) + 0.5) / GRID)

allp = [v for f in faces for v in f[2]]
lo = Vector([min(v[i] for v in allp) for i in range(3)]); hi = Vector([max(v[i] for v in allp) for i in range(3)])
k = H / (hi.z - lo.z); off = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
em = bpy.data.materials.new(f"RBX_{NAME}"); em.use_nodes = True
bs = next(n for n in em.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
it = em.node_tree.nodes.new("ShaderNodeTexImage"); it.image = img; em.node_tree.links.new(it.outputs["Color"], bs.inputs[0])

def simplify(fl):
    """Merges coplanar neighbour faces of the SAME colour (lossless for the blocky look), then triangulates.
    Returns [(colour index, [3 coords])]."""
    if not fl: return []
    bm = bmesh.new()
    for glow, ci, vs, *_ in fl:
        try: nf = bm.faces.new([bm.verts.new((v - off) * k) for v in vs]); nf.material_index = ci
        except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.normal_update()
    if SIMPLIFY:
        bmesh.ops.dissolve_limit(bm, angle_limit=0.0175, use_dissolve_boundaries=False, verts=list(bm.verts), edges=list(bm.edges), delimit={"MATERIAL"})
    bm.normal_update(); bmesh.ops.triangulate(bm, faces=list(bm.faces))
    out = [(f.material_index, [v.co.copy() for v in f.verts]) for f in bm.faces]; bm.free(); return out

SIMPLIFY = "--raw" not in argv
groups = {}
if GLIEDER:
    for kk in sorted({f[3] for f in faces}):
        gl = simplify([f for f in faces if f[0] and f[3] == kk]); bo = simplify([f for f in faces if not f[0] and f[3] == kk])
        if gl: groups[f"{kk}_Glow"] = gl
        for n, i in enumerate(range(0, len(bo), MAX_TRIS)): groups[kk if n == 0 else f"{kk}_{n + 1}"] = bo[i:i + MAX_TRIS]
else:
    glow_t = simplify([f for f in faces if f[0]]); body_t = simplify([f for f in faces if not f[0]])
    groups = {"Glow": glow_t}; n = 1
    for i in range(0, max(len(body_t), 1), MAX_TRIS): groups[f"Panzer_{n}"] = body_t[i:i + MAX_TRIS]; n += 1
objs, manifest = [], {"name": NAME, "height_studs": H, "colors": len(colors), "tris_raw": sum(len(f[2]) - 2 for f in faces), "parts": []}
for g, fl in groups.items():
    if not fl: continue
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    for ci, vs in fl:
        try: nf = bm.faces.new([bm.verts.new(v) for v in vs])
        except ValueError: continue
        for l in nf.loops: l[uvl].uv = uv_of(ci)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)   # UVs live on loops, colour borders stay sharp
    me = bpy.data.meshes.new(g); bm.to_mesh(me); bm.free(); me.materials.append(em)
    ob = bpy.data.objects.new(g, me); bpy.context.scene.collection.objects.link(ob); objs.append(ob)
    manifest["parts"].append({"mesh": g, "tris": len(fl), "neon": g == "Glow" or g.endswith("_Glow")})
bpy.ops.object.select_all(action="DESELECT")
for ob in objs: ob.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
fbx = os.path.join(OUT, f"{NAME}.fbx")
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
                         path_mode="COPY", embed_textures=True, use_mesh_modifiers=False)
manifest["size_studs"] = [round(v * k, 2) for v in (hi - lo)]
mid = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2))
if GLIEDER: manifest["joints"] = {kk: {"parent": j["parent"], "pivot": [round(v, 3) for v in (Vector(j["pivot_bu"]) - mid) * k]} for kk, j in joints.items()}
json.dump(manifest, open(os.path.join(OUT, f"{NAME}_manifest.json"), "w"), indent=1)
print("EXPORT", NAME, json.dumps(manifest))
