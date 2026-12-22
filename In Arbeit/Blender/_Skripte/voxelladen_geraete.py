# Geraete-Laden (Trainingsgeraete kaufen) fuer Bubble Safari. Vorlage: BubbleSafari/Konzepte/shop-geraeteladen.webp (1 px = 0,098 Voxel, Mitte x=247, Boden y=497)
# Teile: Laden_Haus + Laden_Schild (fest), Laden_Horn (wippt), Laden_Glocke (schwingt), Laden_ZahnradA/B (drehen), Laden_Podest (dreht mit dem Geraet).
# Die Seifenblase am Horn, das Ausstellungsgeraet und die Schrift macht Roblox. Blender-X kommt in Roblox gespiegelt an (Front -Z).
# Headless: blender -b --factory-startup --python voxelladen_geraete.py -- <ausgabeordner>
import os, math
NAME = "laden_geraete"
PAL = {
    "stein0": "#8f8b88", "stein1": "#a5a19c", "stein2": "#b9b4ad", "fuge": "#75716e",
    "wand0": "#dcc7ad", "wand1": "#e9d8bf", "wand2": "#cfb79d", "wand3": "#f3e6cf", "moertel": "#b39c86", "innen0": "#a08c78", "innen1": "#ad9984",
    "holz0": "#54301b", "holz1": "#6e4024", "holz2": "#87502c", "holz3": "#a36537",
    "blau0": "#143cb4", "blau1": "#1a4bd4", "blau2": "#2459ea", "blau3": "#3a74f5", "blau_u": "#122f86",
    "gold0": "#d99712", "gold1": "#f2b21a", "gold2": "#ffc62e", "gold3": "#ffdb62", "rahmen": "#b06f10",
    "orange0": "#d95a10", "orange1": "#f06d17", "orange2": "#ff8425", "orange3": "#ff9c42", "schlund": "#8f3408",
    "creme0": "#f6ebd0", "creme1": "#e6d6b4", "mark0": "#f5701c", "mark1": "#de5c12",
    "grau0": "#2c3344", "grau1": "#3a4256", "grau2": "#505a72", "stahl0": "#9fb0d0", "stahl1": "#c3d0e8",
    "licht0": "#ffc93a", "licht1": "#ffe98c", "blatt0": "#3f9a30", "blatt1": "#57bd3c", "blatt2": "#74d455",
    "rosa": "#f58ac0", "gelb": "#ffd84a", "lila": "#b892ff", "weiss": "#ffffff", "hellblau": "#8cc8ff",
}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxelladen_basis.py"), encoding="utf-8").read())
from mathutils import Matrix

R0, R1 = 6, 20            # Ausstellungsraum rechts (x)
BLUMEN = ["bl_rosa", "bl_gelb", "bl_lila", "bl_weiss", "bl_hellblau"]
def dach(i):              # Dachstufe i -> x0, x1, y0, y1 (rechts flach, sonst steil)
    return -19 + int(i * .7), 20 - int(i * 1.75), -8 + int(i * .95), 11 - int(i * .7)

def baue_haus():
    Z = {}
    box(Z, -21, 21, -11, 13, 0, 3, "stein"); box(Z, -10, 8, -14, -11, 0, 2, "stein")
    # Werkstatt links: Steinwand, Nische mit Theke
    box(Z, -19, R0, -7, 10, 3, 20, "wand"); weg(Z, -7, 5, -7, -1, 3, 20)
    for x in range(-7, 5):
        for z in range(3, 20): Z[(x, -1, z)] = "innen"
    for y in range(-7, -1):
        for z in range(3, 20): Z[(-8, y, z)] = "innen"; Z[(5, y, z)] = "innen"
    for x0, y0 in ((-20, 8), (-10, -9), (R0 - 1, -9), (R0 - 1, 9)): box(Z, x0, x0 + 2, y0, y0 + 2, 3, 20, "balken")
    box(Z, -20, -18, -8, -6, 3, 20, "eckstein")
    # Ausstellungsraum rechts: Rueckwand, Pfosten, Streben, Decke
    box(Z, R0, R1 - 1, 8, 9, 3, 19, "wand"); box(Z, R0, R1 - 1, 9, 10, 7, 9, "balken")
    for y0 in (-8, 8): box(Z, R1 - 2, R1, y0, y0 + 2, 3, 20, "balken")
    for i in range(4):
        for x in (R0 + 1 + i, R1 - 3 - i):
            for y in (-8, 9): Z[(x, y, 15 + i)] = "balken"
        for y in (-6 + i, 7 - i): Z[(R1 - 1, y, 15 + i)] = "balken"
    # Traufe (Gold) und Dach in Stufen
    box(Z, -20, 21, -9, 12, 19, 20, "unter"); box(Z, -21, 21, -10, 12, 20, 22, "gold")
    for i in range(9):
        a, b, c, d = dach(i)
        box(Z, a, b, c, d, 22 + i, 23 + i, "dach")
        if i in (2, 4, 6): box(Z, b - 4, b, c, d, 22 + i, 23 + i, "gold")
    a, b, c, d = dach(8); box(Z, a + 1, b - 1, c + 1, d - 1, 31, 32, "gold")
    # Markise orange/creme rundum am Ausstellungsraum
    for k in range(4):
        z = 20 - k
        for x in range(R0 + 1, 21 + k): Z[(x, -9 - k, z)] = "mark_x"; Z[(x, 11 + (k if k < 2 else 2), z)] = "mark_x"
        for y in range(-9 - k, 12 + min(k, 2)): Z[(20 + min(k, 3), y, z)] = "mark_y"
    for x in range(R0 + 1, 24):
        if (x // 2) % 2: Z[(x, -12, 16)] = "mark_x"
    # Schornstein
    box(Z, -16, -11, 1, 6, 29, 31, "gold"); box(Z, -15, -12, 2, 5, 31, 36, "gold"); box(Z, -16, -11, 1, 6, 35, 37, "gold"); weg(Z, -14, -13, 3, 4, 36, 37)
    # Sockel fuer das Horn
    box(Z, -7, -1, -1, 5, 30, 32, "gold"); box(Z, -6, -2, 0, 4, 32, 35, "gold")
    # Bogen unter dem Schild (Stufen), Theke mit Schraubenschluessel
    for x0 in (-8, 4): box(Z, x0, x0 + 2, -10, -8, 3, 14, "gold")
    for x in range(-8, 6):
        d = abs(x + 1 + .5 - .5 + (0 if x < -1 else -0)) if False else abs(x + .5 + 1)
        h = 18 - int(max(0, d - 2) * .85)
        box(Z, x, x + 1, -10, -8, h - 2, h, "gold")
    box(Z, -6, 4, -8, -4, 3, 8, "theke"); box(Z, -7, 5, -9, -3, 8, 9, "holz_hell")
    for x, y in [(-4, -7), (-4, -5), (-3, -7), (-3, -6), (-3, -5), (-2, -6), (-1, -6), (0, -6), (1, -6), (2, -7), (2, -6), (2, -5)]: Z[(x, y, 9)] = "stahl"
    # Laternen am Eingang
    for x0 in (-10, 5):
        box(Z, x0, x0 + 3, -13, -10, 10, 11, "holz_d"); box(Z, x0, x0 + 3, -13, -10, 11, 14, "licht"); box(Z, x0 - 1, x0 + 4, -14, -9, 14, 15, "holz_d"); box(Z, x0 + 1, x0 + 2, -12, -9, 15, 16, "holz_d")
    # Rundfenster vorne und an der linken Seite, hinten Fenster, Tuer, Kiste
    scheibe_xz(Z, -13.5, -8, 15.5, 3.4, "rahmen"); scheibe_xz(Z, -13.5, -8, 15.5, 2.6, "licht")
    for k in range(-3, 3): Z[(-14, -8, 15 + k)] = "rahmen"; Z[(-14 + k + 1, -8, 15)] = "rahmen"
    box(Z, -20, -19, -2, 5, 11, 17, "rahmen"); box(Z, -20, -19, -1, 4, 12, 16, "licht"); box(Z, -20, -19, 1, 2, 12, 16, "gold"); box(Z, -20, -19, -1, 4, 14, 15, "gold")
    box(Z, -8, -1, 10, 11, 11, 17, "rahmen"); box(Z, -7, -2, 10, 11, 12, 16, "licht"); box(Z, -5, -4, 10, 11, 12, 16, "gold"); box(Z, -7, -2, 10, 11, 14, 15, "gold")
    box(Z, -17, -10, 10, 11, 3, 15, "gold"); box(Z, -16, -11, 10, 11, 3, 14, "theke"); Z[(-12, 11, 8)] = "gold"
    box(Z, -7, -2, 10, 13, 3, 8, "holz_d"); box(Z, -6, -3, 10, 14, 4, 7, "theke")
    # Gewichte: 4 Scheiben mit Rille
    for i in range(4): zyl(Z, 18, -9, 1.6, 3 + i * 2, 4 + i * 2, "gewicht_d"); zyl(Z, 18, -9, 2.3, 4 + i * 2, 5 + i * 2, "gewicht")
    # Ranken: linke Vorderecke, Dachkanten, rechts; Blumen am Sockel
    for z in range(3, 24):
        for x, y in ((-21, -8), (-21, -7), (-20, -9), (-19, -9), (-18, -9)):
            if hsh(x, y, z, 3) > .35 + .35 * (x == -18) + .2 * (x == -19): Z[(x, y, z)] = "blatt"
    for i in range(9):
        a, b, c, d = dach(i)
        for x in range(a, b):
            for y in range(c, d):
                rand_l = x < a + 2 and y < c + 5; rand_r = x > b - 4 and y > d - 6; hinten = -4 < x < 3 and y > d - 2 and i < 4
                if (rand_l or rand_r or hinten) and hsh(x, y, i, 6) > .42: Z[(x, y, 23 + i)] = "blatt"
    for x in range(-21, 21):
        for y in (-11, -10, 12):
            if y < 0 and (-10 <= x < 8 or x > 14): continue
            if y == 12 and (-17 <= x < -1): continue
            r = hsh(x, y, 5)
            if r > .3: Z[(x, y, 3)] = "blatt"
            if r > .62: Z[(x, y, 4)] = BLUMEN[int(hsh(x, y, 8) * 5)]
    for y in range(-10, 12):
        r = hsh(3, y, 9)
        if r > .5: Z[(-21, y, 3)] = "blatt"
        if r > .75: Z[(-21, y, 4)] = BLUMEN[int(hsh(4, y, 8) * 5)]
    for x, y, z in ((-17, -7, 24), (12, -7, 25), (17, -8, 23), (9, 9, 26), (-19, -9, 22)): Z[(x, y, z)] = BLUMEN[(x + z) % 5]
    return Z

def baue_schild():
    Z = {}
    box(Z, -12, 9, -12, -10, 19, 28, "gold"); box(Z, -10, 7, -13, -12, 21, 26, "schild")
    box(Z, -12, 9, -13, -12, 19, 21, "gold"); box(Z, -12, 9, -13, -12, 26, 28, "gold"); box(Z, -12, -10, -13, -12, 19, 28, "gold"); box(Z, 7, 9, -13, -12, 19, 28, "gold")
    for x in (-9, 4): box(Z, x, x + 2, -12, -9, 28, 29, "gold")
    return Z

def horn_lokal():         # Achse = +y, Kehle bei y=0, eckiger Trichter in Stufen
    Z = {}
    for y in range(0, 16):
        r = 2 if y < 4 else 2 + int((y - 2) / 3.2 + .3)
        lab = "gold" if y < 4 else "horn"
        if y >= 14: r += 1
        for x in range(-r, r):
            for z in range(-r, r):
                if y >= 14 and (abs(x + .5) > r - 1 and abs(z + .5) > r - 1): continue
                if y >= 9 and max(abs(x + .5), abs(z + .5)) < r - (2 if y >= 14 else 1): continue
                Z[(x, y, z)] = "schlund" if y == 8 and max(abs(x + .5), abs(z + .5)) < r - 1 else lab
    return Z
def horn_matrix():        # Kehle auf dem Sockel, zeigt nach vorne rechts oben
    ri = Vector((.62, -.62, .50)).normalized(); hoch = Vector((0, 0, 1)); s = ri.cross(hoch).normalized(); o = s.cross(ri)
    return Matrix.Translation(Vector((-5.5, 3, 34.5)) * .5) @ Matrix((s, ri, o)).transposed().to_4x4()

def baue_glocke():        # halbe Voxel, Aufhaengung bei x=-1, z=16
    Z = {}
    for z in range(23, 32):
        r = 4.8 if z < 25 else (3.9 if z < 27 else 3.3 if z < 30 else 2.2)
        zyl(Z, -2, -18, r, z, z + 1, "gold_g")
    zyl(Z, -2, -18, 1.4, 21, 23, "gold_d"); zyl(Z, -2, -18, 1.2, 32, 34, "gold_d")
    return Z
def baue_zahnrad(cx, cz, R):   # halbe Voxel, 8 klare Zaehne, dunkler Ring, Nabe vorn; Tiefe y -18..-16
    Z = {}
    for x in range(-R - 1, R + 2):
        for z in range(-R - 1, R + 2):
            d = math.hypot(x, z); a, b = sorted((abs(x), abs(z)))
            if d <= R + .1 or (b == R + 1 and a <= 1) or (a >= R - 1 and b <= R):
                ring = 1.5 <= d <= R - 1.2
                for y in range(-18 if not ring else -17, -16): Z[(cx + x, y, cz + z)] = "rahmen" if ring else "gold_g"
                if d < 1.5: Z[(cx + x, -19, cz + z)] = "gold_g"
    return Z
def baue_podest():
    Z = {}
    zyl(Z, 12.5, 0, 6, 3, 4, "gold_d"); zyl(Z, 12.5, 0, 6.6, 4, 5, "gold")
    return Z

def farbe(lab, k, n):
    x, y, z = k
    r = hsh(x, y, z, 1); u = y if abs(n[0]) > 0 else x
    if lab == "stein":
        if n[2] == 0 and (u + (z // 2) * 2) % 5 == 0: return "fuge"
        return ["stein0", "stein1", "stein2", "stein2"][int(hsh((u + (z // 2) * 2) // 5, z // 2 if n[2] == 0 else y // 3, 3) * 4)]
    if lab in ("wand", "eckstein"):
        if n[2] != 0: return "wand2"
        b, h = (5, 3) if lab == "wand" else (2, 3); s = (z // h) % 2 * 2
        if z % h == 0 and hsh((u + s) // b, z // h, 2) > .45: return "moertel"
        return ["wand0", "wand1", "wand2", "wand3"][int(hsh((u + s) // b, z // h, 5 + (n[0] != 0)) * 4)]
    if lab == "innen": return "innen0" if hsh(u // 4, z // 3, 2) > .5 else "innen1"
    if lab == "unter": return "blau_u"
    if lab == "dach":
        if n[2] < 0: return "blau_u"
        s = (z % 2) * 1
        return ["blau0", "blau1", "blau1", "blau2", "blau2", "blau3"][int(hsh((u + s) // 2, z, (y // 2) if n[2] else 1, 2) * 6)]
    if lab == "gold":
        return ["gold1", "gold2", "gold2", "gold3"][int(hsh(x // 2, y // 2, z // 2, 4) * 4)] if n[2] >= 0 else "gold0"
    if lab == "gold_g": return "gold3" if n[2] > 0 else "gold0" if n[2] < 0 else "gold2" if n[1] < 0 else "gold1"
    if lab == "gold_d": return "gold0" if r > .3 else "gold1"
    if lab == "horn": return "orange0" if n[2] < 0 else ["orange1", "orange2", "orange2", "orange3"][int(hsh(x // 2, y // 2, z // 2, 4) * 4)]
    if lab == "rahmen": return "rahmen"
    if lab == "schlund": return "schlund"
    if lab == "balken": return ["holz0", "holz1", "holz1"][int(hsh(x // 2, y // 2, z // 3) * 3)]
    if lab == "theke": return ["holz1", "holz2"][(u // 2) % 2]
    if lab == "holz_hell": return "holz3" if hsh(x // 3, y, z) > .3 else "holz2"
    if lab == "holz_d": return "holz0"
    if lab in ("mark_x", "mark_y"):
        s = ((x if lab == "mark_x" else y) // 2) % 2
        return ("mark0" if z % 2 else "mark1") if s else ("creme0" if z % 2 else "creme1")
    if lab == "licht": return "licht1" if r > .5 else "licht0"
    if lab == "gewicht": return "grau2" if n[2] > 0 else "grau1"
    if lab == "gewicht_d": return "grau0"
    if lab == "stahl": return "stahl1" if n[2] > 0 else "stahl0"
    if lab == "blatt": return ["blatt0", "blatt1", "blatt1", "blatt2"][int(r * 4)]
    if lab == "schild": return "holz1" if hsh(x // 3, z // 2, 1) > .5 else "holz0"
    if lab.startswith("bl_"): return lab[3:]
    raise KeyError(lab)

if __name__ == "__main__":
    for o in list(D.objects): D.objects.remove(o)
    mat = paletten_material()
    teile = [mesh_aus("Laden_Haus", baue_haus(), mat), mesh_aus("Laden_Schild", baue_schild(), mat), mesh_aus("Laden_Podest", baue_podest(), mat)]
    h = mesh_aus("Laden_Horn", horn_lokal(), mat); M = horn_matrix(); h.data.transform(M); teile.append(h)
    v = M @ Vector((0, 8, 0)); print("HORN Kehle", tuple(round(a, 2) for a in M.translation), "Muendung", tuple(round(a, 2) for a in v))
    V = 0.25
    teile += [mesh_aus("Laden_Glocke", baue_glocke(), mat), mesh_aus("Laden_ZahnradA", baue_zahnrad(-30, 19, 4), mat), mesh_aus("Laden_ZahnradB", baue_zahnrad(-25, 10, 3), mat)]
    if "--probe" in ARGS:   # Blase nur fuers Testbild
        bpy.ops.mesh.primitive_uv_sphere_add(radius=2.3, location=M @ Vector((0, 10, 0)))
    fertig_machen(teile, [((0, -37, 9), (0, 0, 10.5), "geraete_vorne.png"), ((17, -30, 15), (0, 0, 10.5), "geraete_schraeg.png"), ((-19, -29, 14), (0, 0, 10.5), "geraete_links.png"),
                          ((36, 0, 9), (0, 0, 10.5), "geraete_seite.png"), ((6, 37, 12), (0, 0, 10.5), "geraete_hinten.png"), ((0, -1, 46), (0, 0, 0), "geraete_oben.png")])
