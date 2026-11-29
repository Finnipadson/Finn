# Bubble Safari: Wiesen-Tiere als Voxel-Meshes (Vorlage BubbleSafari/Konzepte/tiere-v2-wiese.webp).
# Je Tier EIN Mesh "Tier_<Id>" (Paletten-Textur). Front -Y, Boden z=0, Mitte x=0.
# Headless: blender -b --python voxel_tiere_wiese.py -- <ausgabeordner>
import os, math
NAME = "tiere_wiese"
PAL = {
    "hase0": "#a8784a", "hase1": "#bc8a58", "hase2": "#8f6238", "creme0": "#f1e2c6", "creme1": "#fbf0dc",
    "rosa0": "#f39ab0", "rosa1": "#ffc0cf", "nase": "#e0708a", "auge0": "#2b1a12", "auge1": "#5a3a26", "glanz": "#ffffff",
    "wolle0": "#f4f0ea", "wolle1": "#ffffff", "wolle2": "#e2dcd2", "huf": "#6b4a32", "gesicht": "#f7e6dc",
    "stachel0": "#6b4228", "stachel1": "#83532f", "igel0": "#e8cfa4", "igel1": "#f3dfba",
    "fuchs0": "#e3742a", "fuchs1": "#f08a3a", "fuchs2": "#c95f20", "weiss0": "#f5f2ec", "weiss1": "#ffffff", "socke": "#4a2e1c",
    "hirsch0": "#b37a44", "hirsch1": "#c88e56", "hirsch2": "#9a6536", "geweih0": "#7a5232", "geweih1": "#946640", "dunkel": "#3a2618",
    "pfau0": "#2a5ad6", "pfau1": "#3f74ec", "pfau2": "#1f46b0", "feder0": "#2bb3c9", "feder1": "#4fd0dd", "feder2": "#1e93b0",
    "fauge_g": "#f2c64a", "fauge_p": "#e85ad0", "fauge_l": "#ff9ae8", "schnabel": "#55585e", "bein": "#2a3050",
    "einhorn0": "#e6d6f5", "einhorn1": "#f3e8fb", "einhorn2": "#d4c0ec", "gold0": "#e0a92a", "gold1": "#ffd45a",
    "rb_r": "#ff7ab8", "rb_g": "#ffd860", "rb_b": "#7ad0ff", "rb_l": "#b892ff", "rb_t": "#7af0d0", "blau_auge": "#3aa6e8",
    "blatt0": "#3f9a32", "blatt1": "#5cbf45", "bl_rosa": "#ff8ab8", "bl_hell": "#ffc2dc", "bl_weiss": "#ffffff", "bl_lila": "#b98cf0",
    "bl_gelb": "#ffd84a", "bl_mitte": "#ffcf3a", "rose0": "#e0405a", "rose1": "#ff7a94"
}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voxelladen_basis.py"), encoding="utf-8").read())
V = 0.2  # feinere Voxel als bei Gebaeuden; Groesse wird in Roblox ohnehin angepasst

# ---------- Helfer ----------
def ell(Z, c, r, lab, nur_leer=False, rausch=0.0, s=0):
    cx, cy, cz = c; rx, ry, rz = r
    for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for z in range(int(cz - rz) - 1, int(cz + rz) + 2):
                d = ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 + ((z + 0.5 - cz) / rz) ** 2
                if rausch: d -= (hsh(x, y, z, s) - 0.5) * rausch
                if d <= 1 and (not nur_leer or (x, y, z) not in Z): Z[(x, y, z)] = lab
def kette(Z, punkte, radien, lab, nur_leer=False):
    for i in range(len(punkte) - 1):
        a, b = punkte[i], punkte[i + 1]
        n = 6
        for t in range(n + 1):
            f = t / n
            p = tuple(a[k] + (b[k] - a[k]) * f for k in range(3))
            r = radien[i] + (radien[i + 1] - radien[i]) * f
            ell(Z, p, (r, r, r), lab, nur_leer)
def vorne(Z, x, z, lab, tiefe=1):
    """Faerbt die vorderste Flaeche (kleinstes y) bei (x, z)."""
    ys = [k[1] for k in Z if k[0] == x and k[2] == z]
    if not ys: return None
    y0 = min(ys)
    for d in range(tiefe):
        if (x, y0 + d, z) in Z: Z[(x, y0 + d, z)] = lab
    return y0
def seite(Z, y, z, sx, lab):
    xs = [k[0] for k in Z if k[1] == y and k[2] == z]
    if not xs: return
    Z[((max(xs) if sx > 0 else min(xs)), y, z)] = lab
def auge(Z, cx, cz, w=2, h=3, iris="auge0"):
    """Grosses Kulleraugen-Feld auf die Vorderseite gemalt: dunkel, unten etwas heller, Glanzpunkt oben."""
    for dx in range(w):
        for dz in range(h):
            lab = iris if dz > 0 else "auge1"
            vorne(Z, cx + dx, cz + dz, lab)
    vorne(Z, cx + (0 if cx < 0 else w - 1), cz + h - 1, "glanz")
def bluete(Z, p, farbe, gross=False):
    x, y, z = p
    for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1)) + (((1, 1), (-1, 1), (1, -1), (-1, -1)) if gross else ()):
        Z[(x + a, y, z + b)] = farbe
    Z[(x, y, z)] = "bl_mitte"
def kranz(Z, c, rx, ry, farben, n_bl=7, s=0, dicke=1):
    """Blaetterkranz (waagerechter Ring) mit Blueten, z.B. um den Hals."""
    cx, cy, cz = c
    schritte = int(2 * math.pi * max(rx, ry) * 1.5)
    for i in range(schritte):
        w = i / schritte * 2 * math.pi
        x, y = int(round(cx + math.cos(w) * rx)), int(round(cy + math.sin(w) * ry))
        for dz in range(-dicke, dicke + 1):
            Z[(x, y, cz + dz)] = "blatt0" if hsh(x, y, cz + dz, s) > 0.5 else "blatt1"
    for i in range(n_bl):
        w = (i + 0.5) / n_bl * 2 * math.pi + s
        x, y = int(round(cx + math.cos(w) * (rx + 1))), int(round(cy + math.sin(w) * (ry + 1)))
        f = farben[i % len(farben)]
        for (a, b) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if a == 0 and b == 0: continue
            Z[(x + a, y, cz + b)] = f
        Z[(x, y, cz)] = "bl_mitte"
def oberflaeche_blueten(Z, labels, anzahl, farben, s, zmin=-99):
    """Streut Blueten auf die Oberseite von Voxeln mit bestimmtem Label."""
    kand = [k for k, l in Z.items() if l in labels and (k[0], k[1], k[2] + 1) not in Z and k[2] >= zmin]
    kand.sort(key=lambda k: hsh(k[0], k[1], k[2], s))
    gesetzt = []
    for k in kand:
        if len(gesetzt) >= anzahl: break
        if any(abs(k[0] - g[0]) + abs(k[1] - g[1]) < 4 for g in gesetzt): continue
        gesetzt.append(k)
        f = farben[len(gesetzt) % len(farben)]
        x, y, z = k[0], k[1], k[2] + 1
        for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1)): Z[(x + a, y + b, z)] = f
        Z[(x, y, z)] = "bl_mitte"
        Z[(x, y, z + 1)] = f

# ---------- Tiere (Einheiten = Voxel, Front -Y) ----------
def hase():
    Z = {}
    ell(Z, (0, 2, 7), (6, 7, 6.5), "hase")                 # Koerper (sitzend)
    ell(Z, (0, -3.5, 6.5), (4, 2.5, 4.5), "creme")          # Bauch
    for sx in (-1, 1):
        ell(Z, (sx * 4, 1, 1.2), (2.2, 4.5, 1.4), "hase")    # Hinterpfoten
        ell(Z, (sx * 2.3, -5.5, 1.2), (1.6, 2.2, 1.3), "hase")  # Vorderpfoten
    ell(Z, (0, -3, 15), (5.5, 5, 5), "hase")                # Kopf
    ell(Z, (0, -7.4, 13.2), (3, 1.5, 2), "creme")           # Schnauze
    for sx in (-1, 1):
        box(Z, sx * 3 - 1 if sx > 0 else -4, sx * 3 + 2 if sx > 0 else -1, -3, 0, 19, 31, "hase")   # Ohren
        box(Z, 3 if sx > 0 else -3, 4 if sx > 0 else -2, -4, -3, 21, 30, "rosa")                  # Ohr innen
    ell(Z, (0, 9, 6), (2.6, 2, 2.6), "wolle")               # Stummelschwanz
    auge(Z, -4, 14); auge(Z, 2, 14)
    vorne(Z, 0, 13, "nase"); vorne(Z, -1, 13, "nase")
    kranz(Z, (0, -2, 10), 5.5, 5, ["bl_rosa", "bl_weiss", "bl_hell"], 6, 1)
    bluete(Z, (4, -4, 27), "bl_weiss"); bluete(Z, (4, -4, 24), "bl_rosa")
    return Z

def lamm():
    Z = {}
    for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        box(Z, sx * 4 - 1, sx * 4 + 1, sy * 4 - 1, sy * 4 + 1, 0, 2, "huf")
        box(Z, sx * 4 - 1, sx * 4 + 1, sy * 4 - 1, sy * 4 + 1, 2, 6, "gesicht")
    ell(Z, (0, 0, 9), (6.5, 8, 5.5), "wolle", rausch=0.5, s=3)   # wolliger Koerper
    ell(Z, (0, -8, 13), (4.3, 4, 4.3), "gesicht")                  # Kopf
    ell(Z, (0, -7, 17), (4.2, 3.6, 2.6), "wolle", rausch=0.4, s=4)   # Wollschopf
    for sx in (-1, 1):
        box(Z, 4 if sx > 0 else -8, 8 if sx > 0 else -4, -9, -6, 13, 15, "gesicht")   # Schlappohren
        box(Z, 5 if sx > 0 else -7, 7 if sx > 0 else -5, -10, -9, 13, 14, "rosa")
    auge(Z, -3, 12, 2, 2); auge(Z, 1, 12, 2, 2)
    vorne(Z, 0, 10, "nase"); vorne(Z, -1, 10, "nase")
    ell(Z, (0, -11.5, 7.5), (1.3, 1.2, 1.4), "gold")             # Glocke
    kranz(Z, (0, -6.5, 9), 4.5, 3.5, ["bl_rosa", "bl_weiss"], 5, 2)
    oberflaeche_blueten(Z, ("wolle",), 5, ["bl_rosa", "bl_hell", "bl_rosa"], 5, zmin=18)
    oberflaeche_blueten(Z, ("wolle",), 3, ["bl_rosa", "bl_weiss"], 9, zmin=12)
    return Z

def igel():
    Z = {}
    ell(Z, (0, 1, 4.5), (6, 8, 5.5), "igel")                      # Bauch/Koerper
    for k in [k for k in list(Z) if k[2] >= 4 and k[1] > -4]:     # Stachelkleid oben/hinten
        Z[k] = "stachel"
    for k, l in list(Z.items()):                                  # Stacheln nach aussen
        if l == "stachel" and (k[0], k[1], k[2] + 1) not in Z and hsh(*k, 11) > 0.55:
            Z[(k[0], k[1] + 1, k[2] + 1)] = "stachel"
            if hsh(*k, 12) > 0.5: Z[(k[0], k[1] + 2, k[2] + 2)] = "stachel"
    ell(Z, (0, -6.5, 4), (4, 3.5, 3.5), "igel")                   # Gesicht
    ell(Z, (0, -10, 3.5), (1.6, 1.6, 1.3), "igel")                # Schnaeuzchen
    for sx in (-1, 1):
        ell(Z, (sx * 3.5, -5, 7.5), (1.2, 0.8, 1.2), "rosa")       # Oehrchen
        for sy in (-3, 4): box(Z, sx * 3 - 1, sx * 3 + 1, sy - 1, sy + 1, 0, 1, "huf")
    auge(Z, -3, 4, 2, 2); auge(Z, 1, 4, 2, 2)
    vorne(Z, 0, 3, "dunkel"); vorne(Z, -1, 3, "dunkel")
    oberflaeche_blueten(Z, ("stachel",), 8, ["bl_rosa", "bl_lila", "bl_hell", "bl_rosa"], 7)
    return Z

def fuchs():
    Z = {}
    for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        kette(Z, [(sx * 2.5, sy * 5.5, 8), (sx * 2.5, sy * 5.5, 0.8)], [1.6, 1.3], "fuchs")
        box(Z, int(sx * 2.5) - 1, int(sx * 2.5) + 2, int(sy * 5.5) - 2, int(sy * 5.5) + 1, 0, 3, "socke")
    ell(Z, (0, 0.5, 9), (4, 7.5, 4), "fuchs")                     # Koerper
    ell(Z, (0, -5.5, 9.5), (3, 2.2, 3.5), "weiss")                # Brust
    ell(Z, (0, -7.5, 15), (4.6, 4, 4), "fuchs")                   # Kopf
    ell(Z, (0, -11.3, 13.5), (2.2, 2, 1.6), "weiss")              # Schnauze
    ell(Z, (-3, -9, 13.5), (1.6, 1.2, 1.4), "weiss"); ell(Z, (3, -9, 13.5), (1.6, 1.2, 1.4), "weiss")  # Wangen
    for sx in (-1, 1):
        for i, w in enumerate((4, 3, 3, 2, 2, 1)):               # spitze Ohren
            x0 = int(sx * 2.5 - w / 2) if sx > 0 else int(sx * 2.5 - w / 2)
            box(Z, x0, x0 + w, -8, -6, 18 + i, 19 + i, "fuchs" if i < 4 else "socke")
        Z[(int(sx * 2.5), -9, 19)] = "rosa"; Z[(int(sx * 2.5), -9, 20)] = "rosa"
    auge(Z, -3, 15, 2, 2, "auge1"); auge(Z, 1, 15, 2, 2, "auge1")
    vorne(Z, 0, 14, "dunkel"); vorne(Z, -1, 14, "dunkel")
    kette(Z, [(0, 7, 10), (0, 10.5, 13), (0, 12, 17), (0, 11, 20)], [2.4, 3.2, 3.2, 2.6], "fuchs")   # buschiger Schweif
    ell(Z, (0, 11, 21.5), (3.4, 3.4, 3.2), "weiss", rausch=0.6, s=6)   # Pusteblumen-Spitze
    kranz(Z, (0, -5, 12), 4.2, 3, ["bl_rosa", "bl_weiss", "bl_hell"], 6, 3)
    oberflaeche_blueten(Z, ("fuchs",), 3, ["bl_rosa", "bl_weiss"], 13, zmin=15)
    return Z

def hirsch():
    Z = {}
    for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        kette(Z, [(sx * 2.5, sy * 5.5, 12), (sx * 2.5, sy * 5.5, 1)], [1.4, 1.1], "hirsch")
        box(Z, int(sx * 2.5) - 1, int(sx * 2.5) + 1, int(sy * 5.5) - 1, int(sy * 5.5) + 1, 0, 2, "dunkel")
        box(Z, int(sx * 2.5) - 1, int(sx * 2.5) + 1, int(sy * 5.5) - 1, int(sy * 5.5) + 1, 2, 3, "creme")
    ell(Z, (0, 0.5, 14), (4, 8, 4.5), "hirsch")                     # Koerper
    ell(Z, (0, -6, 13), (3, 2.5, 3.5), "creme")                      # Brust
    ell(Z, (0, 8, 15), (1.6, 1.2, 2), "creme")                       # Spiegel/Schwanz
    kette(Z, [(0, -6, 16), (0, -8, 21)], [2.6, 2.2], "hirsch")      # Hals
    ell(Z, (0, -9, 23), (3, 3, 3), "hirsch")                         # Kopf
    ell(Z, (0, -12, 22), (1.8, 2, 1.6), "creme")                     # Schnauze
    for sx in (-1, 1):
        ell(Z, (sx * 4.3, -8, 24.5), (1.8, 0.9, 1), "hirsch")         # Ohren
        Z[(int(sx * 4.3), -9, 24)] = "rosa"
        # Geweih mit Verzweigungen, Blueten an den Enden
        kette(Z, [(sx * 1.5, -8.5, 25), (sx * 3, -8, 29), (sx * 5, -7, 33), (sx * 7.5, -6, 36)], [0.9, 0.9, 0.8, 0.7], "geweih")
        kette(Z, [(sx * 3, -8, 29), (sx * 6, -9, 30)], [0.8, 0.6], "geweih")
        kette(Z, [(sx * 5, -7, 33), (sx * 4, -8, 37)], [0.7, 0.6], "geweih")
        kette(Z, [(sx * 6.5, -6.5, 35), (sx * 9, -5, 35.5)], [0.6, 0.5], "geweih")
        for p in ((sx * 7.5, -6, 37), (sx * 6, -9, 31), (sx * 4, -8, 38), (sx * 9, -5, 36.5)):
            bluete(Z, (int(round(p[0])), int(round(p[1])), int(round(p[2]))), "bl_rosa" if p[2] > 33 else "bl_hell")
    auge(Z, -3, 23, 2, 2, "blau_auge"); auge(Z, 1, 23, 2, 2, "blau_auge")
    vorne(Z, 0, 22, "dunkel"); vorne(Z, -1, 22, "dunkel")
    kranz(Z, (0, -4.5, 17), 3.6, 3, ["bl_rosa", "bl_weiss", "bl_hell"], 6, 4)
    oberflaeche_blueten(Z, ("hirsch",), 4, ["bl_rosa", "bl_weiss"], 15, zmin=17)
    return Z

def pfau():
    Z = {}
    # Schwanzrad hinter dem Koerper (Halbkreis in der x/z-Ebene)
    cx, cz, R = 0, 7, 17
    for x in range(-R - 1, R + 2):
        for z in range(0, cz + R + 2):
            d = math.hypot(x + 0.5 - cx, z + 0.5 - cz)
            w = math.degrees(math.atan2(x + 0.5 - cx, z + 0.5 - cz))
            if d <= R and abs(w) <= 85 and z >= 2:
                for y in (6, 7):
                    Z[(x, y, z)] = "feder"
    for (r, n) in ((10, 5), (15, 7)):                                 # Augen der Federn
        for i in range(n):
            w = math.radians(-75 + 150 * i / (n - 1))
            fx, fz = cx + math.sin(w) * r, cz + math.cos(w) * r
            for x in range(int(fx) - 2, int(fx) + 3):
                for z in range(int(fz) - 3, int(fz) + 4):
                    dd = abs(x + 0.5 - fx) / 2.2 + abs(z + 0.5 - fz) / 3.2
                    if dd <= 1 and (x, 6, z) in Z:
                        Z[(x, 5, z)] = "fauge_g" if dd > 0.6 else ("fauge_p" if dd > 0.25 else "fauge_l")
    for sx in (-1, 1):
        kette(Z, [(sx * 1.5, 0, 5), (sx * 1.5, -0.5, 0.5)], [0.8, 0.7], "bein")
        Z[(int(sx * 1.5), 0, 4)] = "gold"; Z[(int(sx * 1.5) - (1 if sx < 0 else 0), 0, 4)] = "gold"
        box(Z, int(sx * 1.5) - 1, int(sx * 1.5) + 2, -3, 1, 0, 1, "bein")
    ell(Z, (0, 0, 9), (4.5, 5.5, 5), "pfau")                          # Koerper
    ell(Z, (0, 2, 10), (4.6, 3.5, 3.5), "pfau_fluegel")                # Fluegel-Muster
    kette(Z, [(0, -3, 12), (0, -4.5, 17), (0, -5, 20)], [2.6, 2, 2], "pfau")   # Hals
    ell(Z, (0, -5.5, 21.5), (2.6, 2.8, 2.6), "pfau")                   # Kopf
    kette(Z, [(0, -8, 21), (0, -10, 20.5)], [0.9, 0.5], "schnabel")
    for i, (x, y) in enumerate(((-1, -5), (0, -6), (1, -5), (0, -4))):    # Kopfschmuck Rosen
        bluete(Z, (x * 2, y, 25 + (i % 2)), "rose0" if i % 2 == 0 else "rose1")
    auge(Z, -2, 21, 1, 2, "blau_auge"); auge(Z, 1, 21, 1, 2, "blau_auge")
    kranz(Z, (0, -3, 13), 3.8, 3, ["rose0", "rose1", "bl_rosa"], 6, 5)
    return Z

def einhorn():
    Z = {}
    for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        kette(Z, [(sx * 2.7, sy * 5.5, 10), (sx * 2.7, sy * 5.5, 1)], [1.7, 1.5], "einhorn")
        box(Z, int(sx * 2.7) - 1, int(sx * 2.7) + 2, int(sy * 5.5) - 1, int(sy * 5.5) + 2, 0, 2, "gold")
    ell(Z, (0, 0.5, 12.5), (4.5, 8, 5), "einhorn")                       # Koerper
    kette(Z, [(0, -6, 15), (0, -8.5, 21)], [3, 2.6], "einhorn")          # Hals
    ell(Z, (0, -10, 22), (3.2, 4, 3.4), "einhorn")                       # Kopf
    ell(Z, (0, -13.5, 20.5), (2.4, 1.8, 2), "rosa")                      # Schnauze
    for sx in (-1, 1):
        ell(Z, (sx * 2.2, -8.5, 25.5), (0.9, 0.8, 1.6), "einhorn")        # Ohren
    # Horn: gold, spiralig, leicht nach vorne
    for i in range(9):
        r = 1.3 - i * 0.12
        ell(Z, (0, -11 - i * 0.35, 25.5 + i), (r, r, 0.7), "gold1" if i % 2 else "gold0")
    # Regenbogen-Maehne am Hals + Schopf, Regenbogen-Schweif
    rb = ["rb_r", "rb_g", "rb_b", "rb_l", "rb_t"]
    for i in range(10):
        t = i / 9
        p = (0, -7.5 + t * 3.5, 26 - t * 10)
        ell(Z, (p[0], p[1] + 2.2, p[2]), (1.6, 1.4, 1.4), rb[i % 5])
    for i in range(12):
        t = i / 11
        ell(Z, (math.sin(t * 5) * 1.5, 8.5 + t * 3, 14 - t * 9), (2.2 - t * 0.6, 1.8, 1.6), rb[i % 5])
    auge(Z, -3, 22, 2, 2, "blau_auge"); auge(Z, 1, 22, 2, 2, "blau_auge")
    kranz(Z, (0, -5, 16), 4, 3.2, ["bl_rosa", "bl_gelb", "bl_hell"], 7, 6)
    bluete(Z, (-2, -9, 26), "bl_rosa", True); bluete(Z, (2, -8, 26), "bl_hell")
    return Z

def farbe(lab, k, n):
    x, y, z = k
    r = hsh(x, y, z, 1)
    hell = n[2] > 0
    def stufen(base, k2=3):
        if hell and r > 0.3: return base + "1"
        if k2 == 3 and r < 0.2: return base + "2"
        return base + "0"
    if lab in ("hase", "fuchs", "hirsch", "pfau", "feder", "einhorn"): return stufen(lab)
    if lab == "pfau_fluegel": return "pfau2" if (x + z) % 3 == 0 else "pfau1"
    if lab == "wolle": return "wolle1" if hell or r > 0.6 else ("wolle2" if r < 0.15 else "wolle0")
    if lab in ("creme", "rosa", "igel", "weiss", "geweih", "gold", "blatt"): return lab + ("1" if hell or r > 0.6 else "0")
    if lab == "stachel": return "stachel1" if r > 0.5 else "stachel0"
    return lab if lab in PAL else "bl_weiss"

TIERE = [("Wiesenhase", hase), ("Bluetenlamm", lamm), ("Blumenigel", igel), ("Pusteblumenfuchs", fuchs),
         ("Bluetenhirsch", hirsch), ("Rosenpfau", pfau), ("Fruehlingseinhorn", einhorn)]

if __name__ == "__main__":
    for o in list(D.objects): D.objects.remove(o)
    mat = paletten_material()
    teile = []
    for i, (name, fn) in enumerate(TIERE):
        Z = {k: l for k, l in fn().items() if k[2] >= 0}
        zs = [k[2] for k in Z]; xs = [k[0] for k in Z]; ys = [k[1] for k in Z]
        print("TIER", name, "voxel", len(Z), "x", min(xs), max(xs), "y", min(ys), max(ys), "z", min(zs), max(zs))
        o = mesh_aus(f"Tier_{name}", Z, mat)
        o.location = ((i % 4) * 5 - 7.5, (i // 4) * 7, 0)
        teile.append(o)
    fotos = [((-20, -16, 10), (0, 3, 3), "tiere_wiese_schraeg.png")]
    for i, (name, fn) in enumerate(TIERE):
        ox, oy = (i % 4) * 5 - 7.5, (i // 4) * 7
        h = 3.5 if name in ("Bluetenhirsch", "Rosenpfau", "Fruehlingseinhorn") else 2.5
        fotos.append(((ox - 5, oy - 9, h + 3), (ox, oy, h), f"tier_{name}.png"))
    fertig_machen(teile, fotos)
