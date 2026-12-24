"""Bubble Safari: Voxel-Modelle sparsamer machen (FPS).
blender -b --factory-startup --python voxel_sparen.py -- <ziel.fbx> <genau|fern1|fern2> <quelle.fbx> [...]
genau: gleiche Form und Farben, gleichfarbige Nachbarflaechen verschmolzen (ohne T-Stoesse, keine Luecken)
fern1/fern2:  2-3x / 4-6x groebere Bloecke fuer weit entfernte Welten (gleiche Palette, Bounding-Box wird in Roblox auf die Originalgroesse gezogen)"""
import bpy, bmesh, sys, os, math
from collections import Counter, defaultdict
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]
ziel, art, quellen = A[0], A[1], A[2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
for q in quellen: bpy.ops.import_scene.fbx(filepath=q)
NB = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]

def zellen(me):
    """Flaechen -> {(x,y,z feste Zelle, Richtung): uv}"""
    uv = me.uv_layers.active.data
    el = min((me.vertices[e.vertices[0]].co - me.vertices[e.vertices[1]].co).length for e in me.edges)
    # Zellgroesse = groesster gemeinsamer Teiler der Kanten entlang der Achsen (min. Kante reicht bei Voxeln)
    o = Vector([min(v.co[i] for v in me.vertices) for i in range(3)])
    F = {}
    for p in me.polygons:
        a = max(range(3), key=lambda i: abs(p.normal[i]))
        s = 1 if p.normal[a] > 0 else -1
        u, w = [i for i in range(3) if i != a]
        Q = [((me.vertices[i].co - o)[u] / el, (me.vertices[i].co - o)[w] / el) for i in p.vertices]
        L = p.loop_indices
        c = (sum(uv[i].uv.x for i in L) / len(L), sum(uv[i].uv.y for i in L) / len(L))
        k = round((me.vertices[p.vertices[0]].co - o)[a] / el) - (1 if s > 0 else 0)
        n = len(Q)
        for x in range(math.floor(min(q[0] for q in Q) + .01), math.ceil(max(q[0] for q in Q) - .01)):
            for y in range(math.floor(min(q[1] for q in Q) + .01), math.ceil(max(q[1] for q in Q) - .01)):
                px, py = x + .45, y + .47
                d = [(Q[(i + 1) % n][0] - Q[i][0]) * (py - Q[i][1]) - (Q[(i + 1) % n][1] - Q[i][1]) * (px - Q[i][0]) for i in range(n)]
                if all(t >= -1e-4 for t in d) or all(t <= 1e-4 for t in d):
                    z = [0, 0, 0]; z[a] = k; z[u] = x; z[w] = y
                    r = [0, 0, 0]; r[a] = s
                    F[(tuple(z), tuple(r))] = (round(c[0], 5), round(c[1], 5))
    return F, el, o

def grob(F, f, alles=False):
    fest = defaultdict(set); farbe = defaultdict(Counter); alle = defaultdict(Counter)
    for (z, r), c in F.items():
        g = tuple(q // f for q in z)
        fest[g].add(z); farbe[(g, r)][c] += 1; alle[g][c] += 1
    # duenne Teile behalten, einzelne Kruemel weglassen
    S = {g for g, s in fest.items() if alles or len(s) >= max(2, f * f // 2)} or set(fest)
    lo = [min(g[i] for g in S) - 1 for i in range(3)]; hi = [max(g[i] for g in S) + 1 for i in range(3)]
    luft = {tuple(lo)}; st = [tuple(lo)]
    while st:
        g = st.pop()
        for n in NB:
            h = tuple(g[i] + n[i] for i in range(3))
            if h in luft or h in S or any(h[i] < lo[i] or h[i] > hi[i] for i in range(3)): continue
            luft.add(h); st.append(h)
    G = {}
    for g in S:
        haupt = alle[g].most_common(1)[0][0]
        for n in NB:
            if tuple(g[i] + n[i] for i in range(3)) in luft:
                c = farbe.get((g, n))
                G[(g, n)] = c.most_common(1)[0][0] if c else haupt
    # Farbrauschen glaetten: eine Flaeche nimmt die Farbe an, die in ihrer Ebene ringsum klar ueberwiegt
    H = {}
    for (g, n), c in G.items():
        a = [i for i in range(3) if n[i]][0]; u, w = [i for i in range(3) if i != a]
        z = Counter({c: 1.6})
        for du in (-1, 0, 1):
            for dw in (-1, 0, 1):
                if du or dw:
                    q = list(g); q[u] += du; q[w] += dw
                    e = G.get((tuple(q), n))
                    if e: z[e] += 1
        H[(g, n)] = z.most_common(1)[0][0]
    return H

def netz(name, F, el, o, mat):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); V = {}
    def vert(k):
        if k not in V: V[k] = bm.verts.new(o + Vector(k) * el)
        return V[k]
    for (z, r), c in F.items():
        a = [i for i in range(3) if r[i]][0]; u, w = [i for i in range(3) if i != a]
        e = []
        for du, dw in ((0, 0), (1, 0), (1, 1), (0, 1)):
            k = list(z); k[a] += 1 if r[a] > 0 else 0; k[u] += du; k[w] += dw; e.append(vert(tuple(k)))
        f = bm.faces.new(e); f.normal_update()
        if f.normal.dot(Vector(r)) < 0: f.normal_flip()
        for lp in f.loops: lp[uvl].uv = c
    bmesh.ops.dissolve_limit(bm, angle_limit=0.01, use_dissolve_boundaries=False, verts=bm.verts[:], edges=bm.edges[:], delimit={'UV'})
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if mat: me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob

alt = [o for o in bpy.context.scene.objects if o.type == "MESH"]
neu, su = [], [0, 0]
for o in alt:
    me = o.data; me.transform(o.matrix_world); me.update()
    me.calc_loop_triangles(); vor = len(me.loop_triangles)
    F, el, urs = zellen(me)
    n = max(max(v.co[i] for v in me.vertices) - min(v.co[i] for v in me.vertices) for i in range(3)) / el
    name = o.name; o.name = "alt_" + name
    if art != "genau":
        # Faktor nach Aufloesung: grosse Hingucker 2x, Kleines 3x
        f = (2 if n > 34 else 3) * (2 if art == "fern2" else 1)
        while f > 2 and n / f < 3: f -= 1
        leucht = name.endswith("_G") # Leuchtteile sind duenn: nichts weglassen
        e = netz(name, grob(F, f, leucht), el * f, urs, me.materials[0] if me.materials else None)
        if len(e.data.polygons) > vor * .75: # bringt nichts: noch groeber
            bpy.data.objects.remove(e); f += 1
            e = netz(name, grob(F, f, leucht), el * f, urs, me.materials[0] if me.materials else None)
    else:
        f = 1; e = netz(name, F, el, urs, me.materials[0] if me.materials else None)
        ga = sum(p.area for p in me.polygons); gn = sum(p.area for p in e.data.polygons)
        assert abs(ga - gn) < ga * 1e-3, (name, "Oberflaeche anders", ga, gn)
    def mass(m): return [max(v.co[i] for v in m.vertices) - min(v.co[i] for v in m.vertices) for i in range(3)]
    if art != "genau" and not leucht and any(abs(a - b) > max(.15 * a, 1.1 * el * f) for a, b in zip(mass(me), mass(e.data))): # duenne Teile fielen weg
        bpy.data.objects.remove(e); e = netz(name, grob(F, f, True), el * f, urs, me.materials[0] if me.materials else None)
    nach = len(e.data.polygons); su[0] += vor; su[1] += nach; neu.append(e)
    if art == "genau": print("X", name, "zellen", len(F), "breite %.0f" % n, "f", f, vor, "->", nach)
    d = [max(v.co[i] for v in me.vertices) - min(v.co[i] for v in me.vertices) for i in range(3)]
    d2 = [max(v.co[i] for v in e.data.vertices) - min(v.co[i] for v in e.data.vertices) for i in range(3)]
    if art != "genau" and any(abs(a - b) > max(.2 * a, 1.6 * el * f) for a, b in zip(d, d2)): print("X  Achtung Groesse", name, [round(q, 2) for q in d], [round(q, 2) for q in d2])
for o in alt: bpy.data.objects.remove(o)
print("X", os.path.basename(ziel), "gesamt", su[0], "->", su[1], len(neu), "Modelle")
bpy.ops.object.select_all(action="DESELECT")
for e in neu: e.select_set(True)
bpy.ops.export_scene.fbx(filepath=ziel, use_selection=True, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", path_mode="COPY", embed_textures=False)
