"""pet_augen.py - misst Augen (Ort, Groesse, Blickrichtung) + Fellfarbe am Auge aus einer Pet-.blend, alles / Koerperhoehe, Roblox-Achsen.
Headless: blender -b <pet>.blend --python pet_augen.py -- <Name> ; Ausgabe "AUGE <Name> <Lua-Zeile>" -> pet_augen_lua.sh traegt sie in PetRevealConfig.lua ein."""
import bpy, sys, math
from mathutils import Vector
NAME = sys.argv[sys.argv.index("--") + 1]; F, lo, hi = [], [1e9] * 3, [-1e9] * 3; KOPF = "Body" if NAME in ("Kuerbisfledermaus", "Geschenkmimik") else "Head"  # Kuerbis: Gesicht sitzt auf dem Koerper
ZWEI = ('HeadL', 'HeadR') if NAME in ('Donnerdrache', 'Frostzerberus') else (); DREI = NAME == 'Frostzerberus'; F2, F3 = [], []  # zwei Koepfe: 4 Augen, erst HeadL (im Spiel Head), dann HeadR (Head2)
srgb = lambda c: 12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055
BK = {o.name for c in bpy.data.collections if c.name == "BK_" + NAME for o in c.all_objects}  # nur die Figur (Vulkan-Dateien enthalten noch die Buehne)
for o in bpy.data.objects:
    if o.type != "MESH" or o.hide_render or "Pedestal" in o.name or "Plate" in o.name or (BK and o.name not in BK): continue
    W = o.matrix_world; teil = o.name.split("_")[1] if "_" in o.name else ""
    for v in o.data.vertices:
        w = W @ v.co
        for i in range(3): lo[i] = min(lo[i], w[i]); hi[i] = max(hi[i], w[i])
    if NAME == "Leuchtkrabbe" and teil.startswith("Fuehler"): teil = KOPF  # Stielaugen
    if teil != KOPF and not (ZWEI and teil in ZWEI): continue
    for p in o.data.polygons:
        m = o.data.materials[p.material_index]; (F3 if DREI and teil == 'HeadL' else F2 if teil == 'HeadR' else F).append((m.name.split("_", 1)[-1].split(".")[0], [W @ o.data.vertices[i].co for i in p.vertices], (W.to_3x3() @ p.normal).normalized(), p.area, tuple(srgb(c) for c in tuple(m["bk_color"])[:3]) if m.get("bk_color") is not None else None))
from mathutils import Matrix
alle, farben = [], {}; GIER = [0, 36, -36]  # Frost-Zerberus: seitliche Koepfe zum Messen geradedrehen
for nr, F in enumerate((F, F3, F2) if DREI else (F, F2) if ZWEI else (F,)):
    RZ = Matrix.Rotation(GIER[nr] * math.pi / 180 if DREI else 0, 3, 'Z'); RI = RZ.inverted(); F = [(f[0], [RI @ v for v in f[1]], RI @ f[2], *f[3:]) for f in F] if DREI else F
    H = hi[2] - lo[2]; mid = Vector([(a + b) / 2 for a, b in zip(lo, hi)]); da = {f[0] for f in F}
    key = next((k for k in (("gl_l",) if NAME == "Blitzigel" else ("gl",) if NAME in ("Frostmammut", "Geschenkmimik") else ()) + ("eyew", "yel", "weissa", "glow", "glo", "iris", "weiss", "lv_l", "rimm", "gl_l") if k in da), None); aus = []
    X = [v.x for f in F if f[0] == key for v in f[1]]; cx = (min(X) + max(X)) / 2 if ZWEI else 0
    if NAME == "Vielaugenspinne":  # viele runde Augen: jede zusammenhaengende Scheibe einzeln messen
        rest = [f for f in F if f[0] == key]; K = []
        while rest:
            teil = [rest.pop()]; neu = teil
            while neu: ecken = [v for g in neu for v in g[1]]; neu = [f for f in rest if any((a - b).length < 1e-3 for a in ecken for b in f[1])]; rest = [f for f in rest if f not in neu]; teil += neu
            K.append(teil)
        for vorn in K:
            n = sum((f[2] * f[3] for f in vorn if f[2].y < -.35), Vector()); P = [v for f in vorn for v in f[1]]
            if n.length < 1e-6: continue
            n.normalize(); r = Vector((0, 0, 1)).cross(n).normalized(); u = n.cross(r); R, U, N = [sorted(v.dot(a) for v in P) for a in (r, u, n)]; q = (r * (R[0] + R[-1]) / 2 + u * (U[0] + U[-1]) / 2 + n * N[-1] - mid) / H
            aus.append("{ %s }" % ", ".join(f"{round(x, 4):g}" for x in (-q.x, q.z, q.y, (R[-1] - R[0]) / H, (U[-1] - U[0]) / H, -n.x, n.z, n.y)))
        alle += aus; break
    for s in (1, -1):
        E = [f for f in F if f[0] == key and all((v.x - cx) * s > .02 for v in f[1]) and (KOPF == "Head" or min(v.z for v in f[1]) > lo[2] + .42 * H)]; vorn = [f for f in E if f[2].y < -.35]
        if not vorn: vorn = E
        if key in ("lv_l", "weiss"):  # Vulkan-Augen: gleiche Farbe wie Lavarisse -> nur das hoechste zusammenhaengende Stueck
            oben = max(vorn, key=lambda f: max(v.z for v in f[1])); teil = [oben]; rest = [f for f in E if f is not oben]; neu = True
            while neu:
                neu = [f for f in rest if any((a - b).length < 1e-4 for g in teil for a in g[1] for b in f[1])]; teil += neu; rest = [f for f in rest if f not in neu]
            vorn = [f for f in teil if f[2].y < -.2]
        n = sum((f[2] * f[3] for f in vorn), Vector()).normalized(); n.z = max(-.1, min(.15, n.z)); n.normalize()
        if key in ("lv_l", "weiss"): n = max(vorn, key=lambda f: f[3])[2].copy()  # schraeg liegende Augen: Lid genau auf die groesste Flaeche legen
        r = Vector((0, 0, 1)).cross(n).normalized(); u = n.cross(r); P = [v for f in vorn for v in f[1]]
        R, U, N = [sorted(v.dot(a) for v in P) for a in (r, u, n)]; c = r * (R[0] + R[-1]) / 2 + u * (U[0] + U[-1]) / 2 + n * N[-1]; b, h = (R[-1] - R[0]) / H, (U[-1] - U[0]) / H; cc = RZ @ c; n = RZ @ n; q = (cc - mid) / H
        aus.append("{ %s }" % ", ".join(f"{round(x, 4):g}" for x in (-q.x, q.z, q.y, b, h, -n.x, n.z, n.y)))
        for f in F:
            if f[4] and sum(f[4]) > .5 and f[0] not in ("eyew", "yel", "yel_h", "weissa", "glow", "glo", "iris", "iris_d", "rimm", "wim", "eye", "hell", "shine", "nose", "brow", "tooth", "mund", "mouth", "dunk") and f[2].y < -.2 and (sum(f[1], Vector()) / len(f[1]) - c).length < 1.1 * max(b, h) * H: farben[f[4]] = farben.get(f[4], 0) + f[3]
    alle += aus[::-1]
fell = max(farben, key=farben.get) if farben else (.5, .5, .5)
print("AUGE", NAME, "%s, fell = rgb(%d, %d, %d)" % (", ".join(alle), *[round(c * 255) for c in fell]), "|", key)
