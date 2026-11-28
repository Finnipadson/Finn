# Trainings-Maschine "Riesen-Blasebalg" (Vorlage: BubbleSafari/Konzepte/training-blasebalg.webp)
# Eine FBX mit 5 Teilen, die zusammen gehoeren (relative Lage bleibt beim Import erhalten):
#   Basis  : Grassockel, Holzgestell, Messingrohr + Ring, Eimer mit Schaum, Druckanzeige, Schild, Pedal-Plattform
#   Balg   : Ziehharmonika (Stoff + Rippen + Endplatte), wird in Roblox entlang der Laengsachse gestaucht
#   Pedal  : Trittbrett (Gelenk an der Vorderkante)
#   Hebel  : Hebelarm mit Knauf (Gelenk unten)
#   Zeiger : Nadel der Druckanzeige (dreht um die Anzeigen-Mitte)
# Stufen Holz / Kupfer / Lila-Samt = gleiche Form, drei Paletten (palette_training_holz/kupfer/lila_256.png).
# Front (Duese) = -Y. 1 Voxel = 0.5 Studs.
# Headless: blender -b --factory-startup --python voxel_training.py -- <ausgabeordner>
import os, math
NAME = "training"
STUFEN = {
    "holz":   {"rahmen0": "#5a3519", "rahmen1": "#7b4c29", "rahmen2": "#935e34", "stoff0": "#d9d2c2", "stoff1": "#f2ede2",
               "rippe": "#a96d3e", "metall0": "#7d7f86", "metall1": "#a3a6ad", "ring0": "#8a8d94", "ring1": "#b9bcc3"},
    "kupfer": {"rahmen0": "#5a3519", "rahmen1": "#7b4c29", "rahmen2": "#935e34", "stoff0": "#9c5a34", "stoff1": "#b8703f",
               "rippe": "#e0a060", "metall0": "#b5652f", "metall1": "#dd8a4a", "ring0": "#c27a3a", "ring1": "#e9a160"},
    "lila":   {"rahmen0": "#3f2a4a", "rahmen1": "#5a3a6a", "rahmen2": "#6f4a82", "stoff0": "#7a3fb0", "stoff1": "#9c5fd6",
               "rippe": "#d9a838", "metall0": "#d9a838", "metall1": "#f5d36a", "ring0": "#e0b040", "ring1": "#ffe07a"},
}
PAL = {
    "gras0": "#3f8a2e", "gras1": "#4f9f3a", "gras2": "#62b044", "erde0": "#6b4a2c", "erde1": "#80583a",
    "stein0": "#8f897e", "stein1": "#a59e91", "stein2": "#bbb4a6",
    "holz0": "#4a2c17", "holz1": "#633c20", "holz2": "#7b4c29", "holz3": "#935e34",
    "weiss": "#f4f6f8", "schaum": "#e8f6ff", "wasser": "#6ec0f2", "rot": "#e24a3a", "schwarz": "#2a2a30",
    "rosa": "#ff7ab0", "gelb": "#ffd84a", "lila_b": "#b892ff", "blau": "#6ab4ff", "blatt0": "#2f7f2a", "blatt1": "#4fa83c",
    "gold": "#f0c95a",
}
for k in STUFEN["holz"]: PAL[k] = STUFEN["holz"][k]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxelladen_basis.py"), encoding="utf-8").read())

ACHSE_Z = 11          # Hoehe der Balg-/Rohrachse (Voxel)
BALG_Y = (-5, 5)      # Balg zwischen Vorderplatte (y=-6..-5) und Endplatte (y=5..6)

def baue_basis():
    Z = {}
    # Grassockel mit Erdkante
    for x in range(-12, 12):
        for y in range(-15, 17):
            if abs(x + 0.5) > 11.5 - (1 if y in (-15, 16) else 0): continue
            Z[(x, y, 0)] = "erde"; Z[(x, y, 1)] = "gras"
    # Trittfeld hinten (Holzplattform um das Pedal)
    box(Z, -4, 4, 8, 16, 2, 3, "planke")
    # Gestell: zwei Seitenrahmen + Querbalken
    for x0 in (-10, 8):
        for y0 in (-7, 6):
            box(Z, x0, x0 + 2, y0, y0 + 2, 2, ACHSE_Z + 10, "rahmen")
        box(Z, x0, x0 + 2, -7, 8, 2, 4, "rahmen")
    box(Z, -10, 10, -7, -5, 2, 4, "rahmen")
    for y0 in (-7, 6): box(Z, -10, 10, y0, y0 + 2, ACHSE_Z + 8, ACHSE_Z + 10, "rahmen")  # Querbalken oben
    # Vorderplatte (rund) mit Rohr
    for x in range(-8, 8):
        for z in range(ACHSE_Z - 8, ACHSE_Z + 8):
            if math.hypot(x + 0.5, z + 0.5 - ACHSE_Z) <= 7.6: Z[(x, -6, z)] = "rahmen"
    for y in range(-15, -6):
        for x in range(-2, 2):
            for z in range(ACHSE_Z - 2, ACHSE_Z + 2):
                if math.hypot(x + 0.5, z + 0.5 - ACHSE_Z) <= 2.1: Z[(x, y, z)] = "metall"
    box(Z, -3, 3, -10, -9, ACHSE_Z - 3, ACHSE_Z + 3, "metall")  # Rohrmanschette
    # Ring vorne (aussen r 6, innen r 4.2) - Seifenfilm macht Roblox
    for x in range(-9, 9):
        for z in range(ACHSE_Z - 9, ACHSE_Z + 9):
            d = math.hypot(x + 0.5, z + 0.5 - ACHSE_Z)
            if 5.6 < d <= 7.8: Z[(x, -16, z)] = "ring"; Z[(x, -15, z)] = "ring"
    # Stuetze unter dem Rohr
    box(Z, -1, 1, -13, -11, 2, ACHSE_Z - 2, "rahmen")
    # Eimer mit Schaum (rechts vorne)
    zyl(Z, 9.5, -11.5, 2.6, 2, 7, "eimer")
    zyl(Z, 9.5, -11.5, 1.8, 6, 7, "wasser")
    for (x, y) in ((9, -12), (10, -11), (8, -11), (10, -12), (9, -10)): Z[(x, y, 7)] = "schaum"
    for z in (3, 5):
        for x in range(6, 13):
            for y in range(-15, -8):
                if (x, y, z) in Z and Z[(x, y, z)] == "eimer" and math.hypot(x + 0.5 - 9.5, y + 0.5 + 11.5) > 2: Z[(x, y, z)] = "reif"
    # Druckanzeige (links vorne): Pfosten + runde Scheibe zur Front
    box(Z, -11, -9, -11, -9, 2, ACHSE_Z + 4, "rahmen")
    for x in range(-14, -6):
        for z in range(ACHSE_Z + 2, ACHSE_Z + 10):
            d = math.hypot(x + 0.5 + 10, z + 0.5 - (ACHSE_Z + 6))
            if d <= 3.6: Z[(x, -12, z)] = "metall" if d > 2.6 else "skala"; Z[(x, -11, z)] = "metall"
    # Schild vorne am Sockel mit Blasen-Symbol
    box(Z, -5, 5, -16, -15, 1, 5, "schild")
    for (x, z) in ((-3, 3), (-2, 3), (-3, 2), (-2, 2), (1, 3), (2, 2), (2, 3), (1, 2), (3, 4)):
        Z[(x, -17, z)] = "weiss"
    # Ranken + Blumen am Gestell und Sockel
    for x0 in (-11, 10):
        for y in (-8, -7, -6, -5, 5, 6, 7, 8):
            for z in range(2, ACHSE_Z + 8):
                if hsh(x0, y, z, 3) > 0.6 - z * 0.015 and not (-7 <= y <= -6 or 6 <= y <= 7): continue
                if hsh(x0, y, z, 3) > 0.55: Z.setdefault((x0, y, z), "blatt")
                if hsh(x0, y, z, 4) > 0.975: Z[(x0, y, z)] = ["bl_r", "bl_g", "bl_l", "bl_b"][int(hsh(y, z, x0) * 4)]
    for x in range(-10, 10):
        for y in range(-15, 17):
            if (x, y, 2) not in Z and (x, y, 1) in Z and hsh(x, y, 7) > 0.88:
                Z[(x, y, 2)] = "blatt" if hsh(x, y, 8) > 0.35 else ["bl_r", "bl_g", "bl_l", "bl_b"][int(hsh(x, y, 9) * 4)]
    return Z

def baue_balg():
    Z = {}
    y0, y1 = BALG_Y
    for y in range(y0, y1):
        rippe = (y - y0) % 3 == 0
        r = 7.6 if rippe else 7.0
        for x in range(-8, 8):
            for z in range(ACHSE_Z - 8, ACHSE_Z + 8):
                if math.hypot(x + 0.5, z + 0.5 - ACHSE_Z) <= r: Z[(x, y, z)] = "rippe" if rippe else "stoff"
    for x in range(-8, 8):  # Endplatte hinten
        for z in range(ACHSE_Z - 8, ACHSE_Z + 8):
            if math.hypot(x + 0.5, z + 0.5 - ACHSE_Z) <= 7.6: Z[(x, y1, z)] = "rahmen"
    return Z

def baue_pedal():
    Z = {}
    box(Z, -3, 3, 9, 15, 3, 4, "planke")
    box(Z, -3, 3, 9, 10, 3, 4, "rahmen")
    return Z

def baue_hebel():
    Z = {}
    box(Z, -1, 1, 7, 8, 3, ACHSE_Z + 7, "rahmen")       # Arm
    box(Z, -2, 2, 6, 9, ACHSE_Z + 7, ACHSE_Z + 9, "knauf")  # Knauf
    return Z

def baue_zeiger():
    Z = {}
    for z in range(ACHSE_Z + 6, ACHSE_Z + 9): Z[(-10, -13, z)] = "nadel"
    return Z

def farbe(lab, k, n):
    x, y, z = k
    r = hsh(x, y, z, 1)
    u = y if abs(n[0]) > 0 else x
    if lab == "gras": return ["gras0", "gras1", "gras2"][int(r * 3)] if n[2] > 0 else "gras0"
    if lab == "erde": return "erde1" if r > 0.5 else "erde0"
    if lab == "planke": return "holz3" if (u // 3) % 2 else "holz2"
    if lab == "rahmen": return ["rahmen0", "rahmen1", "rahmen2"][int(hsh(u // 2, z // 2, 5) * 3)]
    if lab == "stoff": return "stoff1" if n[2] > 0 or r > 0.5 else "stoff0"
    if lab == "rippe": return "rippe"
    if lab == "metall": return "metall1" if n[2] > 0 or r > 0.6 else "metall0"
    if lab == "ring": return "ring1" if r > 0.4 else "ring0"
    if lab == "knauf": return "ring1"
    if lab == "eimer": return "holz2" if (u % 2) else "holz1"
    if lab == "reif": return "metall0"
    if lab == "wasser": return "wasser"
    if lab == "schaum": return "schaum"
    if lab == "skala": return "weiss"
    if lab == "strich": return "schwarz"
    if lab == "nadel": return "rot"
    if lab == "schild": return "holz3" if z % 2 else "holz2"
    if lab == "weiss": return "weiss"
    if lab == "blatt": return "blatt1" if r > 0.4 else "blatt0"
    if lab.startswith("bl_"): return {"bl_r": "rosa", "bl_g": "gelb", "bl_l": "lila_b", "bl_b": "blau"}[lab]
    return "weiss"

def zusatz_paletten():
    """Kupfer + Lila: gleiche Reihenfolge, nur die Stufen-Farben ersetzt."""
    for name, farben in STUFEN.items():
        img = D.images.new("Pal_" + name, N_PIX, N_PIX, alpha=False)
        px = [0.0] * (N_PIX * N_PIX * 4)
        for i, n in enumerate(NAMEN):
            r, g, b = srgb(farben.get(n, PAL[n])); x, y = i % N_PIX, i // N_PIX; k = (y * N_PIX + x) * 4
            px[k:k + 4] = [r, g, b, 1.0]
        img.pixels = px
        img.filepath_raw = os.path.join(OUT, f"palette_training_{name}.png"); img.file_format = "PNG"; img.save()

if __name__ == "__main__":
    for o in list(D.objects): D.objects.remove(o)
    mat = paletten_material()
    zusatz_paletten()
    teile = [mesh_aus("Basis", baue_basis(), mat), mesh_aus("Balg", baue_balg(), mat), mesh_aus("Pedal", baue_pedal(), mat),
             mesh_aus("Hebel", baue_hebel(), mat), mesh_aus("Zeiger", baue_zeiger(), mat)]
    # Gelenkpunkte (Blender-Koordinaten in Studs) fuer die Animation in Roblox
    print("GELENK pedal_vorne", (0, 9 * V, 4 * V), "hebel_unten", (0, 7.5 * V, 3 * V), "zeiger_mitte", (-9.5 * V, -12.5 * V, (ACHSE_Z + 6) * V),
          "balg_vorne_y", BALG_Y[0] * V, "achse_z", ACHSE_Z * V, "ring_mitte", (0, -15.5 * V, ACHSE_Z * V))
    fertig_machen(teile, [((-26, -30, 18), (0, 0, 4), "training_vorne.png"), ((24, 26, 14), (0, 0, 4), "training_hinten.png")])
