"""Ein Blender-Tier setzt sich Block fuer Block zusammen (fuer die Serie "Prompt -> Tier", prompt_bauen.py).
blender -b <tier.blend> --factory-startup --python blockbau.py -- <Name, z. B. Magmaraptor> <Zielordner> <Bilder> [einzelne Bildnummer ...]"""
import bpy, math, os, sys
import numpy as np
from mathutils import Vector
LILA = os.environ.get("LILA")  # Platte und Licht lila statt orange (Void)
NAME, ZIEL, N, *NUR = sys.argv[sys.argv.index("--") + 1:]; N = int(N); ZIEL = os.path.abspath(ZIEL); os.makedirs(ZIEL, exist_ok=True)
REIHE = ["Leg", "Body", "Tail", "Wing", "Arm", "Neck", "Jaw", "Head", "Geweih", ""]
sc = bpy.context.scene; rng = np.random.default_rng(3); dg = bpy.context.evaluated_depsgraph_get()
teile = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(NAME + "_")]
for o in bpy.data.objects:
    if o not in teile: o.hide_render = True
INS = []; ganz = []
for o in teile:
    me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    ka = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", ka); ka = ka.reshape(-1, 2); nr = np.arange(n)
    while True:  # zusammenhaengende Bloecke finden
        alt = nr.copy(); m = np.minimum(nr[ka[:, 0]], nr[ka[:, 1]]); np.minimum.at(nr, ka[:, 0], m); np.minimum.at(nr, ka[:, 1], m)
        if (alt == nr).all(): break
    mw = np.array(o.matrix_world); welt = co @ mw[:3, :3].T + mw[:3, 3]; ganz.append(welt); r = o.name.split("_")[1]
    rang = next(i for i, k in enumerate(REIHE) if r.startswith(k))
    for k in np.unique(nr): v = np.flatnonzero(nr == k); INS.append([rang, "Trim" in o.name, o, v, co[v], co[v].mean(0), welt[v].mean(0), np.linalg.inv(mw[:3, :3])])
    INS.sort(key=lambda x: 0)
alle = np.concatenate(ganz); mi, ma = alle.min(0), alle.max(0); mitte, hoch = (mi + ma) / 2, ma[2] - mi[2]
INS.sort(key=lambda x: (x[0], x[6][2] * (1 if x[0] != 2 else 0) + (x[6][1] if x[0] == 2 else 0) + .25 * hoch * x[1]))
FERTIG, DAUER = .86 * N, .085 * N  # alle Bloecke sitzen nach 86 %
for i, x in enumerate(INS): x.append(1 + (FERTIG - DAUER) * (i / len(INS)) ** .85); x.append((x[6] - mitte) / np.linalg.norm(x[6] - mitte) + np.array((0, 0, .9)) + rng.normal(0, .25, 3)); x.append(rng.normal(0, 1, 3))
np.save(os.path.join(ZIEL, "zeiten.npy"), np.array([x[8] + DAUER * .7 for x in INS]))
def dreh(a): x, y, z = a; cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z); return np.array(((cy * cz, sx * sy * cz - cx * sz, cx * sy * cz + sx * sz), (cy * sz, sx * sy * sz + cx * cz, cx * sy * sz - sx * cz), (-sy, sx * cy, cx * cy)))
# Buehne: dunkler Boden, der in den Hintergrund uebergeht, runde Platte mit Leuchtrand
def stoff(name, farbe, glanz=.9, leucht=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*farbe, 1); b.inputs["Roughness"].default_value = glanz
    if leucht: b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; b.inputs["Emission Color"].default_value = (*farbe, 1); b.inputs["Emission Strength"].default_value = leucht
    return m
r = .62 * max(ma[0] - mi[0], ma[1] - mi[1])
def zyl(rad, z, h, m): bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=rad, depth=h, location=(mitte[0], mitte[1], z - h / 2), rotation=(0, 0, math.pi / 8)); bpy.context.object.data.materials.append(m)
zyl(r, mi[2], .12, stoff("Platte", (.035, .013, .024))); zyl(r * 1.03, mi[2] - .05, .05, stoff("Rand", (.75, .03, 1) if LILA else (1, .2, .01), leucht=1.1)); zyl(60, mi[2] - .3, .1, stoff("Boden", (.045, .018, .055), leucht=.95))
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; next(x for x in w.node_tree.nodes if x.type == "BACKGROUND").inputs[0].default_value = (.045, .018, .055, 1)
def licht(pos, kraft, farbe, gr): d = bpy.data.lights.new("L", "AREA"); d.energy, d.color, d.size = kraft, farbe, gr; o = bpy.data.objects.new("L", d); sc.collection.objects.link(o); o.location = Vector(mitte) + Vector(pos) * hoch; o.rotation_euler = (Vector(mitte) - o.location).to_track_quat("-Z", "Y").to_euler()
licht((-1.2, -1.9, 1.9), 1900, (1, .95, .9), 2); licht((2.1, -1.0, .6), 800, (.85, .7, 1) if LILA else (1, .72, .5), 2.5); licht((.9, 2.1, 1.4), 2400 if LILA else 1500, (.95, .35, 1) if LILA else (1, .42, .15), 2); licht((-2.1, .8, .5), 700, (.6, .4, 1), 2)
kd = bpy.data.cameras.new("K"); kam = bpy.data.objects.new("K", kd); sc.collection.objects.link(kam); sc.camera = kam; kd.lens = 50; kd.sensor_fit = "VERTICAL"; kd.sensor_height = 36
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1440, 2560, 100; sc.render.film_transparent = False; sc.render.use_compositing = False; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 96
sc.eevee.taa_render_samples = 24; sc.view_settings.exposure = 1.0 if LILA else .55
for f in ([int(x) for x in NUR] or range(N)):
    for o in teile: o.hide_render = True
    jetzt = {}
    for rang, tr, o, v, co, mk, mw, inv, t0, weg, rot in INS:
        x = (f - t0) / DAUER; co2 = jetzt.setdefault(o, np.zeros((len(o.data.vertices), 3), np.float32))
        if x <= 0: co2[v] = mk; continue
        o.hide_render = False
        if x >= 1: co2[v] = co; continue
        e = 1 - (1 - x) ** 3; g = e + .35 * math.sin(math.pi * min(x * 1.05, 1)) * x; rest = (1 - x) ** 2.2
        co2[v] = (co - mk) @ dreh(rot * rest * 1.6).T * g + mk + inv @ (weg * rest * hoch * .55)
    for o, c in jetzt.items(): o.data.vertices.foreach_set("co", c.ravel()); o.data.update()
    u = f / N; az = math.radians(-78 + 112 * (u * u * (3 - 2 * u))); ab = hoch * (3.2 - .2 * u) * (1.1 if LILA else 1); ziel = Vector(mitte) + Vector((0, 0, .10 * hoch))
    kam.location = ziel + Vector((math.sin(az) * ab, -math.cos(az) * ab, hoch * (.75 - .35 * u))); kam.rotation_euler = (ziel - kam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(ZIEL, f"b{f:04d}.jpg"); bpy.ops.render.render(write_still=True)
print("BLOECKE", len(INS), "Masse", mi, ma)
