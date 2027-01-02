# Modelle der grossen DIVINE BREATH nach Konzepte/blasen-divine: Wolkenwirbel (Radius 1,12), Bueste des Lichtgotts und offene Hand (Hoehe ~1, Bild liegt von vorn auf dem Relief).
# Aufruf: blender -b --python szene_lichtgott.py -- <ausgabe-ordner UI/lichtgott> <bild-07.png>
import bpy, sys, math, numpy as np
from mathutils import Vector, geometry
O, BILD = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); G = np.random.default_rng(4); P2 = 2 * math.pi
def objekt(name, v, f, uv): # uv je Ecke jeder Flaeche
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); l = m.uv_layers.new()
    for i, q in enumerate(np.asarray(uv).reshape(-1, 2)): l.data[i].uv = q
    o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); print(name, len(f)); return o
# ---- Rauschen: auf dem Kreis (Winkel) nahtlos ----
def rausch(w, s, n, m, saat): # w Winkel, s Laenge; n Zellen rundum
    g = np.random.default_rng(saat).random((m, n)); a = (w / P2 % 1) * n; b = s % m; i, j = np.floor(a).astype(int), np.floor(b).astype(int); u, v = a - i, b - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    h = lambda y, x: g[y % m, x % n]; return (h(j, i) * (1 - u) + h(j, i + 1) * u) * (1 - v) + (h(j + 1, i) * (1 - u) + h(j + 1, i + 1) * u) * v
ARME, DREH = 9, 1.5
def hoehe(r): return np.interp(r, (0, .05, .12, .22, .4, .65, .85, 1, 1.15), (.66, .58, .49, .46, .44, .37, .2, -.04, -.2))
def wirbel(name, r0, r1, nr, nw): # Wolkenbaenke: schraeg uebereinander liegende Lagen, die sich als Spirale nach innen drehen; die Kanten fangen das Licht
    P = []; rs = np.geomspace(r0, r1, nr)
    for i, r in enumerate(rs):
        for k in range(nw):
            rand = i in (0, nr - 1); q = (k + .5 * (i % 2) + (0 if rand else G.uniform(-.28, .28))) / nw * P2; s = math.log(r) + (0 if rand else G.uniform(-.28, .28) * math.log(r1 / r0) / nr); P.append((q - DREH * s, math.exp(s)))
    w, r = np.array(P).T; s = np.log(r)
    def lage(w, s):
        q = w + DREH * s; n = rausch(q, s * 1.5 + 30, 7, 16, 1) * .9 + rausch(q, s * 3.6 + 60, 19, 32, 2) * .55
        return ((q / P2 * ARME + n) % 1), n
    p, n = lage(w, s); d = p ** 1.3; z = hoehe(r) - d * (.03 + .1 * r ** .8); r2 = r * (1 - .09 * d)
    v = np.stack([r2 * np.cos(w), r2 * np.sin(w), z], 1); F = []
    for i in range(nr - 1):
        for k in range(nw):
            a, b, c, e = i * nw + k, i * nw + (k + 1) % nw, (i + 1) * nw + k, (i + 1) * nw + (k + 1) % nw
            F += ([(a, c, b), (b, c, e)] if i % 2 == 0 else [(a, c, e), (a, e, b)])
    F = np.array(F); m = v[F].mean(1); rm = np.hypot(m[:, 0], m[:, 1]); pf = p[F]; kante = pf.max(1) - pf.min(1) > .5; dm = np.where(kante, .06, pf.mean(1)); nm = n[F].mean(1)
    nah = np.exp(-(rm / .2) ** 1.25); fern = np.clip((rm - .3) / .6, 0, 1); lippe = np.clip((dm - .62) / .3, 0, 1)
    gross = rausch(np.arctan2(m[:, 1], m[:, 0]), np.log(rm) * 1.2 + 9, 5, 8, 9); hell = .07 + .36 * dm ** 1.4 * (.6 + .8 * gross) + .34 * lippe * (.45 + .6 * nah + .4 * gross) + .45 * nah * (.3 + dm) + G.uniform(-.05, .05, len(F))
    ton = .1 + .5 * gross * (.4 + .6 * fern) + lippe * (.35 + .9 * nah) * (1 - .55 * fern) + .8 * nah * dm + .3 * nah
    uv = np.stack([np.clip(hell, .01, .99), 1 - np.clip(ton * .6, .01, .99)], 1); return objekt(name, v, F, np.repeat(uv, 3, 0))
wirbel("Wirbel", .035, 1.12, 40, 126)
# ---- Relief aus Bild 7 ----
b = bpy.data.images.load(BILD); W, H = b.size; px = np.array(b.pixels[:], np.float32).reshape(H, W, 4)[::-1, :, :3]; voll = px.max(2) > .30
def fleck(y0, y1, x0, x1): m = np.zeros((H, W), bool); m[y0:y1, x0:x1] = voll[y0:y1, x0:x1]; return m
def abstand(m): # Abstand zum Rand in Pixeln (Chamfer)
    d = np.where(m, 1e4, 0).astype(np.float32)
    for _ in range(260):
        e = np.pad(d, 1); n = np.minimum.reduce([e[:-2, 1:-1] + 1, e[2:, 1:-1] + 1, e[1:-1, :-2] + 1, e[1:-1, 2:] + 1, e[:-2, :-2] + 1.414, e[2:, 2:] + 1.414, e[:-2, 2:] + 1.414, e[2:, :-2] + 1.414, d]); 
        if np.abs(n - d).max() < .5: break
        d = n
    return d
def relief(name, m, tief, kasten, schritt, zurueck, biegen=None):
    x0, y0, x1, y1 = kasten; d = abstand(m); innen = d > 2.5; ys, xs = np.nonzero(innen); pts = []
    # Umriss: Zeile fuer Zeile dichte Randpunkte, innen ein versetztes Raster
    rand = (d > 2.5) & (d <= 4.2); ry, rx = np.nonzero(rand); idx = np.arange(len(ry)); G.shuffle(idx); belegt = np.zeros((H // 7 + 2, W // 7 + 2), bool)
    for i in idx:
        if not belegt[ry[i] // 7, rx[i] // 7]: belegt[ry[i] // 7, rx[i] // 7] = True; pts.append((rx[i], ry[i]))
    for j, y in enumerate(range(y0, y1, schritt)):
        for x in range(x0 + (schritt // 2) * (j % 2), x1, schritt):
            xx, yy = min(W - 1, max(0, int(x + G.uniform(-4, 4)))), min(H - 1, max(0, int(y + G.uniform(-4, 4))))
            if d[yy, xx] > schritt * .55: pts.append((xx, yy))
    vs, _, fs = geometry.delaunay_2d_cdt([Vector(p) for p in pts], [], [], 0, .01)[:3]; vs = np.array([tuple(v) for v in vs]); F = []
    for f in fs:
        c = vs[list(f)]; proben = [c.mean(0)] + [(c[i] + c[(i + 1) % 3]) / 2 for i in range(3)]
        if all(m[min(H - 1, int(q[1])), min(W - 1, int(q[0]))] for q in proben): F.append(tuple(f))
    F = np.array(F); ix = vs.astype(int); z = tief(vs[:, 0], vs[:, 1], d[ix[:, 1], ix[:, 0]]); gr = y1 - y0
    def punkte(z): 
        p = np.stack([(vs[:, 0] - (x0 + x1) / 2) / gr, -z / gr, -(vs[:, 1] - (y0 + y1) / 2) / gr], 1); return biegen(p) if biegen else p
    v = punkte(z); uv = np.stack([(vs[:, 0] - x0) / (x1 - x0), 1 - (vs[:, 1] - y0) / (y1 - y0)], 1)
    q = v[F]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); F = F[:, ::-1] if n[:, 1].mean() > 0 else F # Vorderseite nach -Y
    if zurueck: v = np.concatenate([v, punkte(-z * zurueck)]); F2 = F[:, ::-1] + len(vs); F = np.concatenate([F, F2]); uv = np.concatenate([uv, uv])
    return objekt(name, v, F, uv[F])
def gott_tief(x, y, d):
    k = 1 - ((x - 594) / 205) ** 2 - ((y - 320) / 262) ** 2; kopf = 190 * np.sqrt(np.clip(k, 0, 1)) + 40
    leib = -70 + 120 * (1 - np.exp(-d / 60)) - .05 * abs(x - 594); gesicht = (k > 0) & (y < 590); return np.where(gesicht, kopf, leib)
relief("Gott", fleck(75, 849, 40, 1126), gott_tief, (40, 75, 1146, 849), 30, 0)
def finger(p): # Finger kruemmen sich nach vorn (-Y)
    p = p.copy(); t = np.clip((p[:, 2] - .08) / .42, 0, 1); p[:, 1] -= .2 * t ** 2; p[:, 2] -= .06 * t ** 2; return p
relief("Hand", fleck(90, 816, 1115, 1629), lambda x, y, d: 6.4 * np.maximum(0, np.sqrt(d) - 1.6), (1115, 90, 1629, 816), 26, .9, finger)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=O + "/lichtgott.fbx", use_selection=True, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="FACE", bake_anim=False)
# ---- Vorschau: Blick der Spielkamera ----
def stoff(datei):
    m = bpy.data.materials.new(datei); m.use_nodes = True; m.use_backface_culling = True; n = m.node_tree; n.nodes.clear(); t = n.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{O}/{datei}.png"); e = n.nodes.new("ShaderNodeEmission"); a = n.nodes.new("ShaderNodeOutputMaterial"); n.links.new(t.outputs[0], e.inputs[0]); n.links.new(e.outputs[0], a.inputs[0]); return m
B = bpy.data.objects; w = stoff("wolkenkarte")
w.use_backface_culling = False; B["Wirbel"].data.materials.append(w); B["Wirbel"].location.y = .75
B["Gott"].data.materials.append(stoff("gott")); B["Gott"].location = (0, .55, .27); B["Gott"].scale = [.3] * 3; B["Gott"].rotation_euler = (.2, 0, 0)
B["Hand"].data.materials.append(stoff("hand")); B["Hand"].location = (.19, .4, .06); B["Hand"].scale = [.2] * 3; B["Hand"].rotation_euler = (-.5, 1.9, .5)
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); bpy.context.collection.objects.link(c); c.data.angle = 1.5; c.rotation_euler = (math.radians(112), 0, 0); c.data.clip_start = .001
s = bpy.context.scene; s.camera = c; s.view_settings.view_transform = "Standard"; s.render.resolution_x, s.render.resolution_y = 1280, 720
for i in (0, 1):
    for n in ("Gott", "Hand"): B[n].hide_render = i == 0
    s.render.filepath = f"{O}/vorschau_modelle{i}.png"; bpy.ops.render.render(write_still=True)
