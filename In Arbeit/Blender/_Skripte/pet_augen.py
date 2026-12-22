"""pet_augen.py - misst Augen (Ort, Groesse, Blickrichtung) + Fellfarbe am Auge aus einer Pet-.blend, alles / Koerperhoehe, Roblox-Achsen.
Headless: blender -b <pet>.blend --python pet_augen.py -- <Name> ; Ausgabe "AUGE <Name> <Lua-Zeile>" -> pet_augen_lua.sh traegt sie in PetRevealConfig.lua ein."""
import bpy, sys
from mathutils import Vector
NAME = sys.argv[sys.argv.index("--") + 1]; F, lo, hi = [], [1e9] * 3, [-1e9] * 3
srgb = lambda c: 12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055
for o in bpy.data.objects:
    if o.type != "MESH" or o.hide_render or "Pedestal" in o.name or "Plate" in o.name: continue
    W = o.matrix_world; teil = o.name.split("_")[1] if "_" in o.name else ""
    for v in o.data.vertices:
        w = W @ v.co
        for i in range(3): lo[i] = min(lo[i], w[i]); hi[i] = max(hi[i], w[i])
    if teil != "Head": continue
    for p in o.data.polygons:
        m = o.data.materials[p.material_index]; F.append((m.name.split("_", 1)[-1].split(".")[0], [W @ o.data.vertices[i].co for i in p.vertices], (W.to_3x3() @ p.normal).normalized(), p.area, tuple(srgb(c) for c in tuple(m["bk_color"])[:3]) if m.get("bk_color") is not None else None))
H = hi[2] - lo[2]; mid = Vector([(a + b) / 2 for a, b in zip(lo, hi)]); da = {f[0] for f in F}
key = next((k for k in ("eyew", "yel", "weissa", "glow", "glo", "iris", "rimm") if k in da), None); aus = []; farben = {}
for s in (1, -1):
    E = [f for f in F if f[0] == key and all(v.x * s > .02 for v in f[1])]; vorn = [f for f in E if f[2].y < -.35]
    if not vorn: vorn = E
    n = sum((f[2] * f[3] for f in vorn), Vector()).normalized(); n.z = max(-.1, min(.15, n.z)); n.normalize(); r = Vector((0, 0, 1)).cross(n).normalized(); u = n.cross(r); P = [v for f in vorn for v in f[1]]
    R, U, N = [sorted(v.dot(a) for v in P) for a in (r, u, n)]; c = r * (R[0] + R[-1]) / 2 + u * (U[0] + U[-1]) / 2 + n * N[-1]; b, h = (R[-1] - R[0]) / H, (U[-1] - U[0]) / H; q = (c - mid) / H
    aus.append("{ %s }" % ", ".join(f"{round(x, 4):g}" for x in (-q.x, q.z, q.y, b, h, -n.x, n.z, n.y)))
    for f in F:
        if f[4] and sum(f[4]) > .5 and f[0] not in ("eyew", "yel", "yel_h", "weissa", "glow", "glo", "iris", "iris_d", "rimm", "wim", "eye", "hell", "shine", "nose", "brow", "tooth", "mund", "mouth", "dunk") and f[2].y < -.2 and (sum(f[1], Vector()) / len(f[1]) - c).length < 1.1 * max(b, h) * H: farben[f[4]] = farben.get(f[4], 0) + f[3]
fell = max(farben, key=farben.get) if farben else (.5, .5, .5)
print("AUGE", NAME, "%s, fell = rgb(%d, %d, %d)" % (", ".join(reversed(aus)), *[round(c * 255) for c in fell]), "|", key)
