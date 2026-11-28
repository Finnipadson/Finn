# Boden-Deko fuer den Spawn-Umbau (Vorlage: BubbleSafari/Konzepte/spawn-gesamt.webp + gehege.webp)
# Eine FBX: Gras_A, Gras_B, Hecke, Kiesel, Klee, Zaun, Seerose, Schilf,
#           GehegePfosten, GehegePfostenRanke, GehegeLatte, AusbauSchild. Front jeweils -Y.
# Headless: blender -b --factory-startup --python voxel_spawnboden.py -- <ausgabeordner>
import os, math
NAME = "spawnboden"
PAL = {
    "gras0": "#3f8a2e", "gras1": "#4f9f3a", "gras2": "#62b044", "gras3": "#7fcb5a",
    "blatt0": "#2f7f2a", "blatt1": "#3a9431", "blatt2": "#4fa83c", "blatt3": "#66bd4a",
    "stein0": "#8f897e", "stein1": "#a59e91", "stein2": "#bbb4a6", "stein3": "#cfc8ba",
    "holz0": "#4a2c17", "holz1": "#633c20", "holz2": "#7b4c29", "holz3": "#935e34", "holz4": "#a96d3e",
    "rosa": "#ff7ab0", "gelb": "#ffd84a", "lila": "#b892ff", "weiss": "#f2f4f7", "blau": "#6ab4ff", "rot": "#ef5a4a",
    "seerose0": "#3c8f3a", "seerose1": "#52a84a", "schilf0": "#6f9a3a", "schilf1": "#86b04a", "kolben": "#6a4426",
    "gold": "#f0c95a", "pfeil": "#f5ead0",
}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxelladen_basis.py"), encoding="utf-8").read())
BLUETEN = ["bl_r", "bl_g", "bl_l", "bl_w", "bl_b"]

def baue_gras(bx, by, seed, hoch):
    Z = {}
    for x in range(-bx, bx):
        for y in range(-by, by):
            r = hsh(x, y, 1, seed)
            d = math.hypot((x + 0.5) / bx, (y + 0.5) / by)
            if d > 1.1 or r < 0.12: continue
            h = 2 + int(hsh(x, y, 2, seed) * hoch * (1.3 - d))
            for z in range(h): Z[(x, y, z)] = "gras"
            if hsh(x, y, 3, seed) > 0.93: Z[(x, y, h)] = BLUETEN[int(hsh(x, y, 4, seed) * 5)]
    return Z

def baue_hecke():
    Z = {}
    for x in range(-8, 8):
        for y in range(-2, 2):
            top = 4 + (1 if hsh(x, y, 5) > 0.55 else 0)
            for z in range(top): Z[(x, y, z)] = "blatt"
            if hsh(x, y, 6) > 0.86: Z[(x, y, top)] = BLUETEN[int(hsh(x, y, 7) * 5)]
    for x in range(-8, 8):  # Blueten an den Seiten
        for y in (-3, 2):
            for z in range(1, 4):
                if hsh(x, y, z, 9) > 0.9: Z[(x, y, z)] = BLUETEN[int(hsh(x, z, y, 3) * 5)]
    return Z

def baue_kiesel():
    Z = {}
    for (cx, cy, r, h) in ((0, 0, 1.6, 2), (3, 1, 1.1, 1), (-2, 2, 1.0, 1), (-3, -2, 0.8, 1), (2, -3, 1.0, 1)):
        zyl(Z, cx, cy, r, 0, h, "stein")
    return Z

def baue_klee():
    Z = {}
    for x in range(-3, 3):
        for y in range(-3, 3):
            if math.hypot(x + 0.5, y + 0.5) > 3.2 or hsh(x, y, 2) < 0.2: continue
            Z[(x, y, 0)] = "klee"
            if hsh(x, y, 3) > 0.82: Z[(x, y, 1)] = "bl_w"
    return Z

def baue_zaun():
    Z = {}
    for x0 in (-8, 6):
        box(Z, x0, x0 + 2, -1, 1, 0, 6, "holz_dunkel"); box(Z, x0, x0 + 2, -1, 1, 6, 7, "holz_kappe")
    for z0 in (2, 4): box(Z, -6, 6, 0, 1, z0, z0 + 1, "planke")
    return Z

def baue_seerose():
    Z = {}
    for x in range(-3, 3):
        for y in range(-3, 3):
            if math.hypot(x + 0.5, y + 0.5) <= 3 and not (x >= 0 and abs(y + 0.5) < 0.6): Z[(x, y, 0)] = "seerose"
    box(Z, -1, 1, -1, 1, 1, 2, "bl_r"); Z[(-1, -1, 2)] = "bl_g"; Z[(0, 0, 2)] = "bl_r"
    return Z

def baue_schilf():
    Z = {}
    for x in range(-3, 3):
        for y in range(-2, 2):
            if hsh(x, y, 1) < 0.45: continue
            h = 3 + int(hsh(x, y, 2) * 5)
            for z in range(h): Z[(x, y, z)] = "schilf"
            if hsh(x, y, 3) > 0.5: Z[(x, y, h)] = "kolben"; Z[(x, y, h + 1)] = "kolben"
    return Z

def baue_pfosten(ranke):
    Z = {}
    box(Z, -1, 2, -1, 2, 0, 10, "holz_dunkel")
    box(Z, -2, 3, -2, 3, 10, 11, "holz_kappe"); box(Z, -1, 2, -1, 2, 11, 12, "holz_kappe")
    if ranke:
        for z in range(0, 10):
            for (x, y) in ((-2, -1), (-2, 0), (-2, 1), (2, -1), (2, 0), (2, 1), (-1, -2), (0, -2), (1, -2)):
                if hsh(x, y, z, 4) > 0.55 - z * 0.02: Z[(x, y, z)] = "blatt"
                if hsh(x, y, z, 5) > 0.93: Z[(x, y, z)] = BLUETEN[int(hsh(x, z, y, 6) * 5)]
        for (x, y) in ((-2, -2), (2, -2), (0, 3), (-2, 2)):
            if hsh(x, y, 10) > 0.3: Z[(x, y, 11)] = "blatt"
    return Z

def baue_latte():
    Z = {}
    box(Z, -4, 4, 0, 1, 0, 2, "planke")
    return Z

def baue_ausbauschild():
    Z = {}
    box(Z, -1, 1, 0, 2, 0, 10, "holz_dunkel")
    # achteckiges Schild 10x10 vorne am Pfosten
    for x in range(-5, 5):
        for z in range(9, 19):
            if abs(x + 0.5) + abs(z + 0.5 - 14) <= 7: Z[(x, -1, z)] = "schildholz"; Z[(x, 0, z)] = "holz_dunkel"
    for x in range(-5, 5):
        for z in range(9, 19):
            if abs(x + 0.5) + abs(z + 0.5 - 14) <= 7 and abs(x + 0.5) + abs(z + 0.5 - 14) > 6: Z[(x, -2, z)] = "holz_dunkel"
    # Pfeil nach oben
    for z in range(10, 14): box(Z, -1, 1, -2, -1, z, z + 1, "pfeil")
    for k, z in enumerate(range(14, 18)):
        box(Z, -4 + k, 4 - k, -2, -1, z, z + 1, "pfeil")
    for x in range(-3, 3):
        for y in range(-3, 3):
            if (x, y, 0) not in Z and hsh(x, y, 8) > 0.45: Z[(x, y, 0)] = "gras"
    return Z

def farbe(lab, k, n):
    x, y, z = k
    r = hsh(x, y, z, 1)
    u = y if abs(n[0]) > 0 else x
    if lab == "gras": return ["gras0", "gras1", "gras2", "gras3"][min(3, int(r * 3) + (1 if n[2] > 0 else 0))]
    if lab == "blatt": return ["blatt0", "blatt1", "blatt2", "blatt3"][min(3, int(r * 3) + (1 if n[2] > 0 else 0))]
    if lab == "klee": return "gras3" if r > 0.5 else "gras2"
    if lab == "stein": return ["stein1", "stein2", "stein3"][int(r * 3)] if n[2] > 0 else ["stein0", "stein1"][int(r * 2)]
    if lab == "holz_dunkel": return "holz1" if (z // 2 + u) % 3 else "holz0"
    if lab == "holz_kappe": return "holz3" if r > 0.4 else "holz2"
    if lab == "planke": return "holz4" if (u // 3) % 2 else "holz3"
    if lab == "schildholz": return "holz3" if (z % 2) else "holz2"
    if lab == "pfeil": return "pfeil"
    if lab == "seerose": return "seerose1" if r > 0.4 else "seerose0"
    if lab == "schilf": return "schilf1" if r > 0.5 else "schilf0"
    if lab == "kolben": return "kolben"
    if lab.startswith("bl_"): return {"bl_r": "rosa", "bl_g": "gelb", "bl_l": "lila", "bl_w": "weiss", "bl_b": "blau"}[lab]
    return "weiss"

if __name__ == "__main__":
    for o in list(D.objects): D.objects.remove(o)
    mat = paletten_material()
    teile = [
        mesh_aus("Gras_A", baue_gras(3, 3, 1, 5), mat), mesh_aus("Gras_B", baue_gras(4, 3, 2, 4), mat),
        mesh_aus("Hecke", baue_hecke(), mat), mesh_aus("Kiesel", baue_kiesel(), mat), mesh_aus("Klee", baue_klee(), mat),
        mesh_aus("Zaun", baue_zaun(), mat), mesh_aus("Seerose", baue_seerose(), mat), mesh_aus("Schilf", baue_schilf(), mat),
        mesh_aus("GehegePfosten", baue_pfosten(False), mat), mesh_aus("GehegePfostenRanke", baue_pfosten(True), mat),
        mesh_aus("GehegeLatte", baue_latte(), mat), mesh_aus("AusbauSchild", baue_ausbauschild(), mat),
    ]
    for i, o in enumerate(teile): o.location = ((i % 6) * 6 - 15, (i // 6) * 6, 0)
    fertig_machen(teile, [((0, -34, 18), (0, 3, 1), "spawnboden_vorne.png")])
