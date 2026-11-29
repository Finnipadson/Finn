# Biom-Boegen fuer Biome 4-6 (Wuestenoase, Schneegipfel, Kristallhoehle), gleiche Masse wie voxel_biombogen.py:
# Pfeiler_<B> (Sockel 10x10, Hoehe 56+), Balken_<B> (32 lang, kachelbar laengs X), Schild_<B> (Brett 40x12 + Medaillon).
# Voxel = 0,5 Einheiten, in Roblox x2.4 skaliert. Front -Y, Boden z=0.
# Headless: blender -b --python voxel_biombogen456.py -- <ausgabeordner>
import os, math
NAME = "biombogen456"
PAL = {
    # Wueste: Sandstein in Schichten, Ornamente, Gold, Laterne, Kaktus
    "sand0": "#e8b86a", "sand1": "#f2c97e", "sand2": "#dca55a", "sandrot0": "#c9663a", "sandrot1": "#b8553a",
    "orn": "#f08a3a", "gold0": "#c9922a", "gold1": "#f0c95a", "laterne": "#4a2c17", "licht": "#ffd36a",
    "kaktus0": "#4f9c3a", "kaktus1": "#63b347", "sonne": "#ff9a2a",
    # Schnee: blaugrauer Stein, Schnee, Eiszapfen, dunkles Holz
    "fels0": "#7f8da0", "fels1": "#9aa7b6", "fels2": "#6d7a8e", "schnee0": "#f4f8fc", "schnee1": "#e3ecf5",
    "eis0": "#a9dcff", "eis1": "#cdeeff", "kholz0": "#4d3a2c", "kholz1": "#5f4836", "flocke": "#ffffff",
    # Kristall: dunkler Hoehlenstein, Kristalle, Leuchtadern
    "hst0": "#3b3358", "hst1": "#463d66", "hst2": "#2f2948", "kv0": "#8c46eb", "kv1": "#b98cff",
    "kc0": "#28bee8", "kc1": "#8ef1ff", "kp0": "#e650be", "kp1": "#ff9adf", "ader": "#c59bff",
    # Schild
    "rahmen": "#4a2c17", "bolzen": "#9aa0a8", "brett0": "#a0663a", "brett1": "#b5784a", "brett2": "#8a5530",
    "srahmen": "#8fbfe0", "sbrett0": "#7d6a58", "sbrett1": "#8f7a66", "silber0": "#aab6c4", "silber1": "#dfe8f0",
    "krahmen": "#2a2440", "kbrett0": "#3f3560", "kbrett1": "#4a3f70", "weiss": "#f2f4f7", "auge": "#1f1f24",
}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxelladen_basis.py"), encoding="utf-8").read())

def mantel(H, r=5):
    for z in range(6, H):
        for (x, y) in [(x, -r) for x in range(-r, r)] + [(x, r - 1) for x in range(-r, r)] + [(-r, y) for y in range(-r, r)] + [(r - 1, y) for y in range(-r, r)]:
            yield x, y, z

def kristall_stab(Z, x, y, z, dx, dy, dz, laenge, farbe):
    """Schraeg wachsender Kristall: dicker Fuss, helle Spitze."""
    for t in range(laenge):
        px, py, pz = int(round(x + dx * t)), int(round(y + dy * t)), int(round(z + dz * t))
        lab = farbe + ("1" if t >= laenge - 2 else "0")
        Z[(px, py, pz)] = lab
        if t < laenge - 2:
            for (ox, oy, oz) in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                Z.setdefault((px + ox, py + oy, pz + oz), farbe + "0")

def pfeiler(thema):
    Z = {}
    H = 56
    if thema == "wueste":
        box(Z, -6, 6, -6, 6, 0, 5, "sandrot")
        box(Z, -5, 5, -5, 5, 5, H, "sand")
        for z0 in range(10, H - 4, 12):  # rote Baender + Ornament-Rauten vorne/hinten
            box(Z, -5, 5, -5, 5, z0, z0 + 1, "sandrot")
            for y in (-6, 5):
                for (dx, dz) in ((0, 3), (-1, 4), (1, 4), (0, 5), (-2, 5), (2, 5), (-1, 6), (1, 6), (0, 7)):
                    Z[(dx, y, z0 + dz)] = "orn"
                Z[(0, y, z0 + 5)] = "gold"
        box(Z, -7, 7, -7, 7, H, H + 2, "sandrot"); box(Z, -6, 6, -6, 6, H + 2, H + 4, "sand")
        for x in range(-7, 7, 2): Z[(x, -8, H)] = "gold"; Z[(x, 7, H)] = "gold"
        # Laterne vorne-aussen an einem Arm (wie im Konzept)
        for t in range(3): Z[(-6 - t, -2, 34)] = "laterne"
        box(Z, -10, -7, -4, -1, 28, 33, "laterne"); box(Z, -9, -8, -3, -2, 29, 32, "licht")
        Z[(-10, -3, 30)] = "licht"; Z[(-7, -3, 30)] = "licht"; Z[(-9, -4, 30)] = "licht"
        # Kaktus am Fuss
        for z in range(0, 8): Z[(7, -7, z)] = "kaktus"
        for z in range(3, 6): Z[(8, -7, z)] = "kaktus"; Z[(9, -7, z + 1)] = "kaktus"
        for z in range(0, 5): Z[(-8, 6, z)] = "kaktus"
    elif thema == "schnee":
        box(Z, -6, 6, -6, 6, 0, 6, "fels")
        box(Z, -5, 5, -5, 5, 6, H, "fels")
        for z0 in (18, 34, 48):  # Simse mit Schnee und Eiszapfen
            box(Z, -6, 6, -6, 6, z0, z0 + 1, "fels")
            box(Z, -6, 6, -6, 6, z0 + 1, z0 + 2, "schnee")
            for x in range(-6, 6):
                for y in (-6, 5):
                    if hsh(x, y, z0) > 0.45:
                        for k in range(1, 2 + int(hsh(x, z0, y) * 3)): Z[(x, y, z0 - k)] = "eis"
        box(Z, -7, 7, -7, 7, H, H + 2, "fels"); box(Z, -7, 7, -7, 7, H + 2, H + 4, "schnee")
        for x in range(-7, 7):
            for y in range(-7, 7):
                if hsh(x, y, 77) > 0.55: Z[(x, y, H + 4)] = "schnee"
                if y in (-7, 6) and hsh(x, y, 78) > 0.4:
                    for k in range(1, 2 + int(hsh(y, x, 79) * 4)): Z[(x, y, H - k)] = "eis"
        for (x, y) in ((-8, -7), (7, -8), (8, 6), (-7, 7)):  # Eiskristalle am Fuss
            for z in range(0, 3 + int(hsh(x, y, 3) * 4)): Z[(x, y, z)] = "eis"
        for x in range(-8, 8):
            for y in range(-8, 8):
                if (x, y, 0) not in Z and hsh(x, y, 9) > 0.45: Z[(x, y, 0)] = "schnee"
    else:  # Kristall
        box(Z, -6, 6, -6, 6, 0, 6, "hst")
        box(Z, -5, 5, -5, 5, 6, H, "hst")
        for (x, y, z) in mantel(H):  # Leuchtadern
            if hsh(x, y, z, 7) > 0.94: Z[(x, y, z)] = "ader"
        for (z, x, y, dx, dy, f) in ((14, -5, -2, -1, -0.3, "kv"), (24, 4, -3, 1, -0.4, "kc"), (36, -5, 1, -1, -0.5, "kp"), (46, 4, 0, 1, 0.3, "kv")):
            kristall_stab(Z, x, y, z, dx, dy, 0.8, 7, f)
        box(Z, -6, 6, -6, 6, H, H + 2, "hst")
        for (x, y, dx, dy, l, f) in ((-2, -2, -0.3, -0.3, 9, "kc"), (1, -1, 0.3, -0.2, 7, "kv"), (-1, 2, -0.2, 0.4, 6, "kp"), (2, 2, 0.4, 0.3, 5, "kc")):
            kristall_stab(Z, x, y, H + 2, dx, dy, 1, l, f)
        for (x, y, f) in ((-8, -7, "kv"), (7, -8, "kc"), (8, 6, "kp")):
            kristall_stab(Z, x, y, 0, 0.2 if x > 0 else -0.2, 0, 1, 5, f)
    return Z

def balken(thema):
    Z = {}
    if thema == "wueste":
        box(Z, -16, 16, -3, 3, 0, 6, "sand")
        box(Z, -16, 16, -4, 4, 2, 3, "sandrot")
        for x in range(-16, 16, 4): Z[(x, -4, 4)] = "gold"; Z[(x, 3, 4)] = "gold"
        for x in range(-16, 16):
            for y in range(-3, 3):
                if hsh(x, y, 6) > 0.55: Z[(x, y, 6)] = "sand"
    elif thema == "schnee":
        box(Z, -16, 16, -3, 3, 0, 6, "kholz")
        for x in range(-16, 16):
            for y in range(-4, 4):
                Z[(x, y, 6)] = "schnee"
                if hsh(x, y, 61) > 0.5: Z[(x, y, 7)] = "schnee"
            for y in (-4, 3):
                if hsh(x, y, 62) > 0.55:
                    for k in range(1, 2 + int(hsh(x, y, 63) * 4)): Z[(x, y, 6 - k)] = "eis"
            for y in (-3, 2):
                if hsh(x, y, 64) > 0.7:
                    for k in range(1, 2 + int(hsh(y, x, 65) * 3)): Z[(x, y, -k)] = "eis"
    else:
        box(Z, -16, 16, -3, 3, 0, 6, "hst")
        for x in range(-16, 16):
            for z in range(0, 6):
                for y in (-4, 3):
                    if hsh(x, z, y, 8) > 0.9: Z[(x, y, z)] = "ader"
        for x0 in range(-14, 16, 7):
            f = ("kv", "kc", "kp")[int(hsh(x0, 1, 2) * 3)]
            kristall_stab(Z, x0, -1, 6, 0.2, -0.2, 1, 3 + int(hsh(x0, 3, 4) * 3), f)
    return Z

def schild(thema):
    Z = {}
    rahmen, brett, med = {"wueste": ("sandrot", "brett", "gold"), "schnee": ("srahmen", "sbrett", "silber"), "kristall": ("krahmen", "kbrett", "kv")}[thema]
    box(Z, -20, 20, 0, 2, 0, 12, rahmen)
    for x in range(-19, 19):
        for z in range(1, 11): Z[(x, -1, z)] = brett
    for x in (-20, 19):
        for z in range(0, 12): Z[(x, -1, z)] = rahmen
    for z in (0, 11):
        for x in range(-20, 20): Z[(x, -1, z)] = rahmen
    for (x, z) in ((-19, 1), (18, 1), (-19, 10), (18, 10)): Z[(x, -2, z)] = "bolzen"
    for x in range(-7, 7):
        for z in range(10, 24):
            if abs(x + 0.5) + abs(z + 0.5 - 17) <= 9 and abs(x + 0.5) <= 6.5 and abs(z + 0.5 - 17) <= 6.5:
                Z[(x, 0, z)] = med; Z[(x, -1, z)] = med
    def mal(punkte, lab):
        for (x, z) in punkte: Z[(x, -2, z)] = lab
    if thema == "wueste":  # Sonne
        for x in range(-3, 3):
            for z in range(14, 20):
                if (x + 0.5) ** 2 + (z + 0.5 - 17) ** 2 <= 7: Z[(x, -2, z)] = "sonne"
        mal([(-1, 21), (0, 21), (-1, 12), (0, 12), (-5, 17), (4, 17), (-4, 20), (3, 20), (-4, 13), (3, 13)], "sonne")
    elif thema == "schnee":  # Schneeflocke
        for t in range(-4, 4):
            Z[(t, -2, 17)] = "flocke"; Z[(-1 if t < 0 else 0, -2, 17 + t)] = "flocke"
        mal([(-3, 14), (2, 14), (-3, 20), (2, 20), (-2, 15), (1, 15), (-2, 19), (1, 19)], "flocke")
    else:  # Kristall-Symbol
        for z in range(12, 23):
            w = 2 - abs(z - 17) // 3
            for x in range(-1 - max(0, w), 1 + max(0, w)): Z[(x, -2, z)] = "kc" if z < 19 else "kc1"
    return Z

def farbe(lab, k, n):
    x, y, z = k
    r = hsh(x, y, z, 1)
    u = y if abs(n[0]) > 0 else x
    if lab == "sand": return ["sand0", "sand1", "sand2"][int(hsh(u // 2, z // 2, 3) * 3)]
    if lab == "sandrot": return "sandrot0" if r > 0.4 else "sandrot1"
    if lab == "fels": return ["fels0", "fels1", "fels2"][int(hsh(u // 2, z // 2, 3) * 3)]
    if lab == "schnee": return "schnee0" if n[2] > 0 or r > 0.4 else "schnee1"
    if lab == "eis": return "eis1" if r > 0.5 else "eis0"
    if lab == "kholz": return "kholz1" if hsh(u // 2, z // 3, 2) > 0.5 else "kholz0"
    if lab == "hst": return ["hst0", "hst1", "hst2"][int(hsh(u // 2, z // 2, 3) * 3)]
    if lab == "kaktus": return "kaktus1" if r > 0.5 else "kaktus0"
    if lab == "gold": return "gold1" if n[1] < 0 and r > 0.2 else "gold0"
    if lab == "silber": return "silber1" if n[1] < 0 and r > 0.3 else "silber0"
    if lab == "brett": return ["brett0", "brett1", "brett2"][(z // 3) % 3] if r > 0.15 else "brett2"
    if lab == "sbrett": return "sbrett1" if (z // 3) % 2 else "sbrett0"
    if lab == "kbrett": return "kbrett1" if (z // 3) % 2 else "kbrett0"
    if lab in ("kv", "kc", "kp"): return lab + "0"
    return lab if lab in PAL else "weiss"

if __name__ == "__main__":
    for o in list(D.objects): D.objects.remove(o)
    mat = paletten_material()
    teile = []
    for i, (thema, B) in enumerate((("wueste", "Wueste"), ("schnee", "Schnee"), ("kristall", "Kristall"))):
        for j, (name, Z) in enumerate((("Pfeiler", pfeiler(thema)), ("Balken", balken(thema)), ("Schild", schild(thema)))):
            if name == "Balken":
                zs = [k[2] for k in Z]
                print("BALKEN", B, "zmin", min(zs), "zmax", max(zs))
            o = mesh_aus(f"{name}_{B}", Z, mat)
            o.location = (i * 30 - 30, j * 14, 0)
            teile.append(o)
    fertig_machen(teile, [((0, -70, 30), (0, 10, 10), "biombogen456_vorne.png")])
