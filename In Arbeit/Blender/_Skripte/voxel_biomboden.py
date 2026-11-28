# Boden-Deko fuer die Schlucht-Biome (Vorlage: BubbleSafari/Konzepte/biome-boden.webp)
# Eine FBX: Pilz_Lila, Pilz_Leucht, Farn, Moosstamm, Moosstein, Trittstein, Bruecke, Steg, Toter_Baum, Frosch.
# Front jeweils -Y, Boden z=0. 1 Voxel = 0.5 Studs.
# Headless: blender -b --factory-startup --python voxel_biomboden.py -- <ausgabeordner>
import os, math
NAME = "biomboden"
PAL = {
    "stiel0": "#e6dcc4", "stiel1": "#f4ecd8", "lila0": "#7a3fb0", "lila1": "#9c5fd6", "lila2": "#b98ae8", "punkt": "#f6f0ff",
    "lamelle": "#d9c8e8", "leucht0": "#3fd8f0", "leucht1": "#8ff4ff", "leucht2": "#d8fcff",
    "farn0": "#2f7f3a", "farn1": "#3f9a48", "farn2": "#58b45a",
    "holz0": "#4a2c17", "holz1": "#633c20", "holz2": "#7b4c29", "holz3": "#935e34", "holz4": "#a96d3e", "ring": "#c9a070",
    "moos0": "#3f7a3a", "moos1": "#4f9442", "moos2": "#66ad50",
    "stein0": "#7d7a74", "stein1": "#938f88", "stein2": "#a9a59d", "stein3": "#bdb9b0",
    "tot0": "#4f4438", "tot1": "#5f5244", "tot2": "#706152", "haengemoos0": "#7a8f5a", "haengemoos1": "#93a86e",
    "frosch0": "#4fa83c", "frosch1": "#7fcf5a", "auge": "#1f1f24", "weiss": "#f2f4f7",
    "seerose0": "#3c8f3a", "seerose1": "#52a84a", "rot": "#e05a4a", "rosa": "#ff8fbf",
}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxelladen_basis.py"), encoding="utf-8").read())

def kappe(Z, cx, cy, z0, r, h, lab, unten="lamelle"):
    """Pilzhut als flache Kuppel (Rand unten = Lamellen)."""
    for z in range(h):
        rz = r * math.sqrt(max(0.0, 1 - (z / h) ** 2)) + 0.3
        for x in range(int(cx - rz) - 1, int(cx + rz) + 2):
            for y in range(int(cy - rz) - 1, int(cy + rz) + 2):
                if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= rz * rz:
                    Z[(x, y, z0 + z)] = unten if z == 0 else lab

def baue_pilz_lila():
    Z = {}
    zyl(Z, 0, 0, 1.8, 0, 9, "stiel")
    zyl(Z, 0, 0, 2.4, 6, 7, "stiel")  # Manschette
    kappe(Z, 0, 0, 9, 6.2, 5, "lila")
    for (x, y) in ((2, 1), (-3, -2), (-1, 3), (3, -3), (-4, 1), (0, -4)):  # Punkte oben/seitlich
        top = max(z for (a, b, z) in Z if a == x and b == y) if any((a, b) == (x, y) for (a, b, _) in Z) else None
        if top: Z[(x, y, top)] = "punkt"
    return Z

def baue_pilz_leucht():
    Z = {}
    for (cx, cy, h, r) in ((0, 0, 5, 2.2), (3, 2, 3, 1.5), (-3, 1, 4, 1.7), (1, -3, 2, 1.3)):
        zyl(Z, cx, cy, 0.7, 0, h, "stiel")
        kappe(Z, cx, cy, h, r, 2, "leucht", "leucht")
    return Z

def baue_farn():
    Z = {}
    for k in range(6):
        w = k / 6 * math.pi * 2 + 0.3
        for t in range(1, 8):
            x, y = round(math.cos(w) * t * 0.9), round(math.sin(w) * t * 0.9)
            z = int(4 * math.sin(t / 8 * math.pi)) + 1
            Z[(x, y, z)] = "farn"
            if t % 2 == 0:  # Fiederblaettchen seitlich
                Z[(x + round(-math.sin(w)), y + round(math.cos(w)), z)] = "farn"
                Z[(x - round(-math.sin(w)), y - round(math.cos(w)), z)] = "farn"
    box(Z, -1, 1, -1, 1, 0, 2, "farn")
    return Z

def baue_moosstamm():
    Z = {}
    for x in range(-12, 12):
        for y in range(-3, 3):
            for z in range(0, 6):
                if (y + 0.5) ** 2 + (z + 0.5 - 3) ** 2 <= 3.1 ** 2:
                    Z[(x, y, z)] = "ring" if x in (-12, 11) and (y + 0.5) ** 2 + (z + 0.5 - 3) ** 2 < 4 else "rinde"
    for x in range(-11, 11):  # Moos oben
        for y in range(-2, 2):
            if hsh(x, y, 1) > 0.25: Z[(x, y, 6)] = "moos"
            if hsh(x, y, 2) > 0.85: Z[(x, y, 7)] = "moos"
    for (x, y) in ((-6, -3), (4, 2)):  # kleine Pilze am Stamm
        Z[(x, y - 1, 3)] = "stiel"; Z[(x, y - 1, 4)] = "rot"; Z[(x + 1, y - 1, 4)] = "rot"
    return Z

def baue_moosstein():
    Z = {}
    for x in range(-6, 6):
        for y in range(-5, 5):
            for z in range(0, 6):
                d = ((x + 0.5) / 6) ** 2 + ((y + 0.5) / 5) ** 2 + ((z + 0.5) / 5.5) ** 2
                if d <= 1 + (hsh(x, y, z) - 0.5) * 0.25: Z[(x, y, z)] = "stein"
    for (x, y, z) in list(Z):
        if (x, y, z + 1) not in Z and z >= 2 and hsh(x, y, 4) > 0.3: Z[(x, y, z + 1)] = "moos"
    return Z

def baue_trittstein():
    Z = {}
    for x in range(-4, 4):
        for y in range(-3, 3):
            if ((x + 0.5) / 4) ** 2 + ((y + 0.5) / 3) ** 2 <= 1.05:
                Z[(x, y, 0)] = "stein"
                if ((x + 0.5) / 3.2) ** 2 + ((y + 0.5) / 2.3) ** 2 <= 1: Z[(x, y, 1)] = "stein"
    return Z

def baue_bruecke():
    Z = {}
    for x in range(-8, 8):  # Planken quer (laengs x), leicht gewoelbt
        h = 2 + int(1.6 * math.cos((x + 0.5) / 8 * math.pi / 2))
        for y in range(-4, 4): Z[(x, y, h)] = "planke"
        for y in (-5, 4):
            for z in range(0, h + 1):
                if x in (-8, -3, 2, 7): Z[(x, y, z)] = "pfosten"
            Z[(x, y, h + 3)] = "gelaender"
        for y in (-5, 4):
            if x in (-8, -3, 2, 7):
                for z in range(h + 1, h + 3): Z[(x, y, z)] = "pfosten"
    return Z

def baue_steg():
    Z = {}
    for y in range(-8, 8):
        for x in range(-3, 3): Z[(x, y, 2)] = "planke"
    for (x, y) in ((-3, -8), (2, -8), (-3, 7), (2, 7)):
        for z in range(0, 2): Z[(x, y, z)] = "pfosten"
    return Z

def baue_toter_baum():
    Z = {}
    for z in range(0, 24):  # Stamm, leicht schraeg
        ox = int(z * 0.12)
        r = 1.8 if z < 6 else 1.3
        zyl(Z, ox, 0, r, z, z + 1, "tot")
    for (dx, dy, z0, l) in ((1, 0, 14, 7), (-1, 0, 18, 6), (0, 1, 20, 5), (1, -1, 22, 4)):  # Aeste
        x, y, z = int(z0 * 0.12), 0, z0
        for t in range(l):
            x += dx; y += dy; z += (1 if t % 2 else 0)
            Z[(x, y, z)] = "tot"
            if t > 1 and hsh(x, y, z) > 0.35:  # haengendes Moos
                for k in range(1, 3 + int(hsh(x, y, 9) * 4)): Z.setdefault((x, y, z - k), "haengemoos")
    for x in range(-3, 4):  # Wurzeln
        for y in range(-3, 4):
            if abs(x) + abs(y) == 3 and hsh(x, y, 5) > 0.4: Z[(x, y, 0)] = "tot"
    return Z

def baue_frosch():
    Z = {}
    for x in range(-4, 4):
        for y in range(-4, 4):
            if math.hypot(x + 0.5, y + 0.5) <= 3.8 and not (x >= 0 and abs(y + 0.5) < 0.6): Z[(x, y, 0)] = "seerose"
    box(Z, -1, 2, -1, 2, 1, 3, "frosch")
    box(Z, -2, -1, -1, 2, 1, 2, "frosch"); box(Z, 2, 3, -1, 2, 1, 2, "frosch")
    Z[(-1, -2, 3)] = "auge"; Z[(1, -2, 3)] = "auge"; Z[(-1, -1, 3)] = "weiss"; Z[(1, -1, 3)] = "weiss"
    return Z

def farbe(lab, k, n):
    x, y, z = k
    r = hsh(x, y, z, 1)
    u = y if abs(n[0]) > 0 else x
    if lab == "stiel": return "stiel1" if r > 0.4 else "stiel0"
    if lab == "lila": return ["lila0", "lila1", "lila2"][min(2, int(r * 2) + (1 if n[2] > 0 else 0))]
    if lab == "lamelle": return "lamelle"
    if lab == "punkt": return "punkt"
    if lab == "leucht": return ["leucht0", "leucht1", "leucht2"][min(2, int(r * 2) + (1 if n[2] > 0 else 0))]
    if lab == "farn": return ["farn0", "farn1", "farn2"][int(r * 3)]
    if lab == "rinde": return ["holz1", "holz2", "holz3"][int(hsh(u // 2, z, 3) * 3)]
    if lab == "ring": return "ring"
    if lab == "moos": return ["moos0", "moos1", "moos2"][int(r * 3)]
    if lab == "stein": return ["stein1", "stein2", "stein3"][int(r * 3)] if n[2] > 0 else ["stein0", "stein1"][int(r * 2)]
    if lab == "planke": return "holz4" if (u // 2) % 2 else "holz3"
    if lab == "pfosten": return "holz1"
    if lab == "gelaender": return "holz2"
    if lab == "tot": return ["tot0", "tot1", "tot2"][int(r * 3)]
    if lab == "haengemoos": return "haengemoos1" if r > 0.5 else "haengemoos0"
    if lab == "frosch": return "frosch1" if n[2] > 0 else "frosch0"
    if lab == "auge": return "auge"
    if lab == "weiss": return "weiss"
    if lab == "seerose": return "seerose1" if r > 0.4 else "seerose0"
    if lab == "rot": return "rot"
    return "weiss"

if __name__ == "__main__":
    for o in list(D.objects): D.objects.remove(o)
    mat = paletten_material()
    teile = [mesh_aus("Pilz_Lila", baue_pilz_lila(), mat), mesh_aus("Pilz_Leucht", baue_pilz_leucht(), mat),
             mesh_aus("Farn", baue_farn(), mat), mesh_aus("Moosstamm", baue_moosstamm(), mat),
             mesh_aus("Moosstein", baue_moosstein(), mat), mesh_aus("Trittstein", baue_trittstein(), mat),
             mesh_aus("Bruecke", baue_bruecke(), mat), mesh_aus("Steg", baue_steg(), mat),
             mesh_aus("Toter_Baum", baue_toter_baum(), mat), mesh_aus("Frosch", baue_frosch(), mat)]
    for i, o in enumerate(teile): o.location = ((i % 5) * 9 - 18, (i // 5) * 10, 0)
    fertig_machen(teile, [((0, -40, 22), (0, 5, 2), "biomboden_vorne.png")])
