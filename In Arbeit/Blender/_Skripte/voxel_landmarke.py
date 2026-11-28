# Landmarke Sumpf: riesiger knorriger Sumpfbaum mit Wurzeln, Aesten, Laubwolken und haengendem Moos.
# Wird in Roblox ca. x3 skaliert (Voxel ~1.5 Studs). Front -Y, Boden z=0.
# Headless: blender -b --factory-startup --python voxel_landmarke.py -- <ausgabeordner>
import os, math
NAME = "landmarke"
PAL = {
    "rinde0": "#3b3128", "rinde1": "#4a3d31", "rinde2": "#5a4b3c", "rinde3": "#6a5a49",
    "laub0": "#4a5a24", "laub1": "#57692b", "laub2": "#667a33", "laub3": "#78903d",
    "moos0": "#7a8f5a", "moos1": "#93a86e", "moos2": "#a9bd84",
    "pilz": "#d9c27a", "gluehen": "#e9f59a",
}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxelladen_basis.py"), encoding="utf-8").read())

def ellipsoid(Z, cx, cy, cz, rx, ry, rz, lab, seed):
    for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for z in range(int(cz - rz) - 1, int(cz + rz) + 2):
                d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 + ((z + 0.5 - cz) / rz) ** 2
                if d <= 1 + (hsh(x, y, z, seed) - 0.5) * 0.35: Z[(x, y, z)] = lab

def ast(Z, a, b, r0, r1, lab):
    """Ast als Kette von Kugeln (dicker -> duenner)."""
    n = int(math.dist(a, b) * 1.5) + 1
    for i in range(n + 1):
        t = i / n
        p = [a[k] + (b[k] - a[k]) * t for k in range(3)]
        r = r0 + (r1 - r0) * t
        for x in range(int(p[0] - r) - 1, int(p[0] + r) + 2):
            for y in range(int(p[1] - r) - 1, int(p[1] + r) + 2):
                for z in range(int(p[2] - r) - 1, int(p[2] + r) + 2):
                    if (x + 0.5 - p[0]) ** 2 + (y + 0.5 - p[1]) ** 2 + (z + 0.5 - p[2]) ** 2 <= r * r: Z[(x, y, z)] = lab

def baue_sumpfriese():
    Z = {}
    # Stamm: dick, leicht gedreht und schraeg
    stamm = []
    for z in range(0, 34):
        ox = 2.2 * math.sin(z / 11) ; oy = 1.6 * math.sin(z / 8 + 1)
        stamm.append((ox, oy, z))
    for i in range(len(stamm) - 1):
        z = stamm[i][2]
        ast(Z, stamm[i], stamm[i + 1], 4.2 - z * 0.06, 4.2 - (z + 1) * 0.06, "rinde")
    # Wurzeln: breit ausgestellt, teils bogenfoermig
    for k in range(7):
        w = k / 7 * math.pi * 2 + 0.3
        a = (math.cos(w) * 2, math.sin(w) * 2, 6)
        m = (math.cos(w) * 7, math.sin(w) * 7, 3)
        e = (math.cos(w) * 11, math.sin(w) * 11, 0)
        ast(Z, a, m, 2.4, 1.6, "rinde"); ast(Z, m, e, 1.6, 0.9, "rinde")
    # Aeste
    top = stamm[-1]
    enden = []
    for k, (w, laenge, steig) in enumerate(((0.2, 13, 6), (1.5, 12, 8), (2.7, 14, 5), (3.9, 11, 9), (5.1, 13, 6))):
        start = stamm[24 + k * 2]
        ende = (start[0] + math.cos(w) * laenge, start[1] + math.sin(w) * laenge, start[2] + steig)
        ast(Z, start, ende, 2.2, 1.0, "rinde")
        enden.append(ende)
    enden.append((top[0], top[1], top[2] + 4))
    # Laubwolken um die Astenden (flach und breit)
    for i, (x, y, z) in enumerate(enden):
        ellipsoid(Z, x, y, z + 2, 8.5, 8.5, 4.2, "laub", i)
        ellipsoid(Z, x * 0.6, y * 0.6, z + 5, 6, 6, 3.2, "laub", i + 10)
    # haengendes Moos unter dem Laub
    unterseite = {}
    for (x, y, z), lab in Z.items():
        if lab == "laub" and (x, y, z - 1) not in Z:
            if (x, y) not in unterseite or z < unterseite[(x, y)]: unterseite[(x, y)] = z
    for (x, y), z in unterseite.items():
        if hsh(x, y, 3) > 0.78:
            for k in range(1, 3 + int(hsh(x, y, 4) * 9)):
                if (x, y, z - k) in Z: break
                Z[(x, y, z - k)] = "moos"
    # kleine Baumpilze am Stamm
    for (i, w) in ((8, 0.5), (13, 2.4), (18, 4.2)):
        x, y, z = stamm[i]
        r = 4.2 - z * 0.06
        bx, by = x + math.cos(w) * (r + 0.5), y + math.sin(w) * (r + 0.5)
        for dx in (-1, 0, 1):
            Z[(int(bx) + dx, int(by), z)] = "pilz"
    return Z

def farbe(lab, k, n):
    x, y, z = k
    r = hsh(x, y, z, 1)
    if lab == "rinde": return ["rinde0", "rinde1", "rinde2", "rinde3"][int(hsh(x // 2, y // 2, z // 3, 2) * 4)]
    if lab == "laub": return ["laub0", "laub1", "laub2", "laub3"][min(3, int(r * 3) + (1 if n[2] > 0 else 0))]
    if lab == "moos": return ["moos0", "moos1", "moos2"][int(r * 3)]
    if lab == "pilz": return "pilz"
    return "gluehen"

if __name__ == "__main__":
    for o in list(D.objects): D.objects.remove(o)
    mat = paletten_material()
    Z = baue_sumpfriese()  # zwei Meshes (Roblox-Grenze ~20k Dreiecke): Stamm + Krone, Lage bleibt beim Import erhalten
    stamm = {k: v for k, v in Z.items() if v in ("rinde", "pilz")}
    krone = {k: v for k, v in Z.items() if v not in ("rinde", "pilz")}
    teile = [mesh_aus("Sumpfriese_Stamm", stamm, mat), mesh_aus("Sumpfriese_Krone", krone, mat)]
    fertig_machen(teile, [((0, -48, 16), (0, 0, 10), "landmarke_vorne.png")])
