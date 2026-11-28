# Biom-Boegen ueber der Schlucht (Vorlage: BubbleSafari/Konzepte/biom-boegen.webp)
# Je Biom (Wiese, Pilz, Sumpf): Pfeiler_<B>, Balken_<B> (kachelbares Stueck, laengs X), Schild_<B> (leeres Brett + Medaillon).
# In Roblox ca. x2.4 skaliert. Front -Y, Boden z=0.
# Headless: blender -b --factory-startup --python voxel_biombogen.py -- <ausgabeordner>
import os, math
NAME = "biombogen"
PAL = {
    "stein0": "#8f897e", "stein1": "#a59e91", "stein2": "#bbb4a6", "moosstein": "#6f8f4a",
    "holz0": "#5a3519", "holz1": "#7b4c29", "holz2": "#935e34", "holz3": "#a96d3e", "holz4": "#c08048",
    "dholz0": "#3f2f22", "dholz1": "#4f3b2b", "dholz2": "#5f4734",
    "tholz0": "#4f4438", "tholz1": "#655748", "tholz2": "#7a6a58",
    "rahmen": "#4a2c17", "bolzen": "#9aa0a8", "brett0": "#a0663a", "brett1": "#b5784a", "brett2": "#8a5530",
    "blatt0": "#2f8f2a", "blatt1": "#3fa832", "blatt2": "#5cbf45", "moos0": "#3f7a3a", "moos1": "#5a9a48",
    "haeng0": "#7a8f5a", "haeng1": "#93a86e",
    "rosa": "#ff7ab0", "gelb": "#ffd84a", "lila": "#b892ff", "weiss": "#f2f4f7", "blau": "#6ab4ff",
    "gold0": "#c9922a", "gold1": "#f0c95a", "pfote": "#f6ead0",
    "rot": "#e0403a", "pilzlila0": "#7a3fb0", "pilzlila1": "#9c5fd6", "stiel": "#f0e6d0", "leucht": "#7ff3ff",
    "seerose0": "#3c8f3a", "seerose1": "#52a84a", "seerosebl": "#fff0f6", "frosch": "#5fbf45", "auge": "#1f1f24",
    "schilf": "#7a9a3a", "kolben": "#6a4426", "dach": "#d94a3a", "vogelhaus": "#c99a5a",
}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxelladen_basis.py"), encoding="utf-8").read())
BL = ["bl_r", "bl_g", "bl_l", "bl_w", "bl_b"]

def pilzhut(Z, cx, cy, z0, r, lab):
    for z in range(3):
        rz = r - z * 1.4
        for x in range(int(cx - rz) - 1, int(cx + rz) + 2):
            for y in range(int(cy - rz) - 1, int(cy + rz) + 2):
                if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= rz * rz: Z[(x, y, z0 + z)] = lab

def pfeiler(thema):
    Z = {}
    H = 56
    box(Z, -5, 5, -5, 5, 0, 6, "stein")  # Steinsockel
    for z in range(6, H):
        ox = int(1.5 * math.sin(z / 9)) if thema == "sumpf" else 0
        holz = {"wiese": "holz", "pilz": "dholz", "sumpf": "tholz"}[thema]
        box(Z, -4 + ox, 4 + ox, -4, 4, z, z + 1, holz)
    box(Z, -5, 5, -5, 5, H, H + 2, {"wiese": "holz", "pilz": "dholz", "sumpf": "tholz"}[thema])
    if thema == "wiese":  # Ranken + Blueten rundum
        for z in range(4, H + 2):
            for (x, y) in [(x, -5) for x in range(-5, 5)] + [(x, 4) for x in range(-5, 5)] + [(-5, y) for y in range(-5, 5)] + [(4, y) for y in range(-5, 5)]:
                r = hsh(x, y, z, 2)
                if r > 0.55 - 0.15 * math.sin(z / 5 + x): Z.setdefault((x, y, z), "blatt")
                if r > 0.93: Z[(x, y, z)] = BL[int(hsh(x, z, y) * 5)]
        box(Z, -9, -5, -3, 1, 36, 40, "vogelhaus"); box(Z, -10, -4, -4, 2, 40, 41, "dach"); box(Z, -9, -5, -3, 1, 41, 42, "dach")
        Z[(-10, -2, 38)] = "auge"
        for x in range(-7, 7):
            for y in range(-7, 7):
                if (x, y, 0) not in Z and hsh(x, y, 9) > 0.5: Z[(x, y, 0)] = "blatt" if hsh(x, y, 8) > 0.3 else BL[int(hsh(x, y, 7) * 5)]
    elif thema == "pilz":  # Pilze wachsen seitlich heraus, Moos, Leuchtpilze unten
        for (z, x, y, r, lab) in ((14, -8, 0, 5.2, "rot"), (26, 8, -2, 5.8, "pilzlila"), (38, -8, -2, 4.8, "pilzlila"), (47, 8, 1, 4.4, "rot"), (56, -2, -2, 5.0, "pilzlila")):
            sx = 1 if x > 0 else -1
            for k in range(5): Z[(x - sx * (4 - k), y, z - 2 + k // 3)] = "stiel"
            pilzhut(Z, x, y, z, r, lab)
        for z in range(6, H + 2):
            for (x, y) in [(x, -5) for x in range(-5, 5)] + [(-5, y) for y in range(-5, 5)] + [(4, y) for y in range(-5, 5)]:
                if hsh(x, y, z, 3) > 0.8: Z.setdefault((x, y, z), "moos")
        for (x, y) in ((-7, -6), (6, -7), (7, 5), (-6, 6)):
            Z[(x, y, 0)] = "stiel"; Z[(x, y, 1)] = "leucht"; Z[(x + 1, y, 1)] = "leucht"
    else:  # Sumpf: Wurzeln, Aststummel, Haengemoos, Schilf am Fuss
        for k in range(6):
            w = k / 6 * math.pi * 2
            for t in range(4, 9):
                Z[(int(math.cos(w) * t), int(math.sin(w) * t), max(0, 5 - t // 2))] = "tholz"
        for (x, y, z0, dx) in ((4, 0, 46, 1), (-5, 0, 50, -1), (0, -5, 54, 0)):
            for t in range(5): Z[(x + dx * t, y - (t if dx == 0 else 0), z0 + t)] = "tholz"
        for z in range(10, H + 2):
            for (x, y) in [(x, -5) for x in range(-5, 5)] + [(4, y) for y in range(-5, 5)]:
                if hsh(x, y, z, 5) > 0.85: Z.setdefault((x, y, z), "haeng")
        for (x, y) in ((-8, -7), (-6, -8), (7, -7), (8, 6), (-8, 7)):
            h = 5 + int(hsh(x, y, 1) * 5)
            for z in range(h): Z[(x, y, z)] = "schilf"
            Z[(x, y, h)] = "kolben"; Z[(x, y, h + 1)] = "kolben"
    return Z

def balken(thema):
    Z = {}
    holz = {"wiese": "holz", "pilz": "dholz", "sumpf": "tholz"}[thema]
    box(Z, -16, 16, -3, 3, 0, 6, holz)
    for x in range(-16, 16):
        for y in range(-4, 4):
            r = hsh(x, y, 6, 1)
            if thema == "wiese":
                if r > 0.3: Z[(x, y, 6)] = "blatt"
                if r > 0.86: Z[(x, y, 7)] = BL[int(hsh(x, y, 2) * 5)]
                if y in (-4, 3) and hsh(x, 9, y) > 0.7:
                    for k in range(1, 2 + int(hsh(x, y, 3) * 4)): Z[(x, y, 6 - k)] = "blatt"
            elif thema == "pilz":
                if r > 0.35: Z[(x, y, 6)] = "moos"
                if r > 0.95: Z[(x, y, 7)] = "stiel"; Z[(x, y, 8)] = "rot" if hsh(x, y, 4) > 0.5 else "pilzlila"
                if y in (-4, 3) and hsh(x, 9, y) > 0.8:
                    for k in range(1, 3): Z[(x, y, 6 - k)] = "moos"
            else:
                if r > 0.5: Z[(x, y, 6)] = "moos"
                if y in (-4, 3) and hsh(x, 9, y) > 0.55:
                    for k in range(1, 4 + int(hsh(x, y, 3) * 8)): Z[(x, y, 6 - k)] = "haeng"
    return Z

def schild(thema):
    Z = {}
    box(Z, -20, 20, 0, 2, 0, 12, "rahmen")
    for x in range(-19, 19):
        for z in range(1, 11):
            Z[(x, -1, z)] = "brett"
    for x in (-20, 19):
        for z in range(0, 12): Z[(x, -1, z)] = "rahmen"
    for z in (0, 11):
        for x in range(-20, 20): Z[(x, -1, z)] = "rahmen"
    for (x, z) in ((-19, 1), (18, 1), (-19, 10), (18, 10)): Z[(x, -2, z)] = "bolzen"
    # Medaillon (Achteck) oben mittig
    for x in range(-7, 7):
        for z in range(10, 24):
            if abs(x + 0.5) + abs(z + 0.5 - 17) <= 9 and abs(x + 0.5) <= 6.5 and abs(z + 0.5 - 17) <= 6.5:
                Z[(x, 0, z)] = "gold"; Z[(x, -1, z)] = "gold"
    def mal(punkte, lab):
        for (x, z) in punkte: Z[(x, -2, z)] = lab
    if thema == "wiese":
        mal([(-1, 14), (0, 14), (-2, 15), (-1, 15), (0, 15), (1, 15), (-1, 16), (0, 16), (-4, 17), (3, 17), (-2, 19), (1, 19), (-4, 18), (3, 18), (-2, 20), (1, 20)], "pfote")
    elif thema == "pilz":
        for x in range(-5, 5):
            for z in range(16, 21):
                if (x + 0.5) ** 2 / 25 + (z - 16) ** 2 / 20 <= 1: Z[(x, -2, z)] = "pilzlila"
        mal([(-1, 13), (0, 13), (-1, 14), (0, 14), (-1, 15), (0, 15)], "stiel")
        mal([(-3, 18), (2, 18), (0, 19)], "weiss")
    else:
        for x in range(-5, 5):
            for z in range(12, 22):
                if (x + 0.5) ** 2 + (z + 0.5 - 17) ** 2 <= 22 and not (x >= 0 and abs(z + 0.5 - 17) < 0.8): Z[(x, -2, z)] = "seerose"
        mal([(-1, 17), (0, 17), (-1, 18), (0, 18), (-2, 17), (1, 18)], "seerosebl")
        box(Z, 6, 9, -1, 1, 12, 14, "frosch"); Z[(6, -2, 14)] = "auge"; Z[(8, -2, 14)] = "auge"; Z[(7, -1, 14)] = "frosch"
    return Z

def farbe(lab, k, n):
    x, y, z = k
    r = hsh(x, y, z, 1)
    u = y if abs(n[0]) > 0 else x
    if lab == "stein": return "moosstein" if n[2] > 0 and r > 0.6 else ["stein0", "stein1", "stein2"][int(hsh(u // 2, z // 2, 3) * 3)]
    if lab == "holz": return ["holz1", "holz2", "holz3", "holz4"][int(hsh(u // 2, z // 3, 2) * 4)]
    if lab == "dholz": return ["dholz0", "dholz1", "dholz2"][int(hsh(u // 2, z // 3, 2) * 3)]
    if lab == "tholz": return ["tholz0", "tholz1", "tholz2"][int(hsh(u // 2, z // 3, 2) * 3)]
    if lab == "brett": return ["brett0", "brett1", "brett2"][(z // 3) % 3] if r > 0.15 else "brett2"
    if lab == "gold": return "gold1" if n[1] < 0 and r > 0.2 else "gold0"
    if lab in ("rahmen", "bolzen", "pfote", "stiel", "leucht", "seerosebl", "frosch", "auge", "kolben", "dach", "vogelhaus", "rot", "weiss"): return lab
    if lab == "blatt": return ["blatt0", "blatt1", "blatt2"][int(r * 3)]
    if lab == "moos": return "moos1" if r > 0.5 else "moos0"
    if lab == "haeng": return "haeng1" if r > 0.5 else "haeng0"
    if lab == "pilzlila": return "pilzlila1" if n[2] > 0 or r > 0.5 else "pilzlila0"
    if lab == "seerose": return "seerose1" if r > 0.4 else "seerose0"
    if lab == "schilf": return "schilf"
    if lab.startswith("bl_"): return {"bl_r": "rosa", "bl_g": "gelb", "bl_l": "lila", "bl_w": "weiss", "bl_b": "blau"}[lab]
    return "weiss"

if __name__ == "__main__":
    for o in list(D.objects): D.objects.remove(o)
    mat = paletten_material()
    teile = []
    for i, (thema, B) in enumerate((("wiese", "Wiese"), ("pilz", "Pilzwald"), ("sumpf", "Sumpf"))):
        for j, (name, Z) in enumerate((("Pfeiler", pfeiler(thema)), ("Balken", balken(thema)), ("Schild", schild(thema)))):
            o = mesh_aus(f"{name}_{B}", Z, mat)
            o.location = (i * 30 - 30, j * 14, 0)
            teile.append(o)
    fertig_machen(teile, [((0, -70, 30), (0, 10, 10), "biombogen_vorne.png")])
