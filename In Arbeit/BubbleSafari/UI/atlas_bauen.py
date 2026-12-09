# Schneidet Icons, Seifenflaschen und UI-Rahmen aus den Konzeptbildern (weisser Hintergrund -> transparent)
# und packt sie in zwei Atlanten fuer Roblox (ImageRectOffset/ImageRectSize). Ausgabe: atlas_icons.png,
# atlas_rahmen.png, atlas.lua (Rechtecke + Slice-Mitten).
# Aufruf: python atlas_bauen.py  (im Ordner BubbleSafari/UI)
import json
from collections import deque
import numpy as np
from PIL import Image

K = "../Konzepte/"


def freistellen(bild, tol=60):
    """Weiss, das vom Rand her erreichbar ist, wird transparent; weiche Kante ueber Weisse-Abstand."""
    a = np.asarray(bild.convert("RGB")).astype(int)
    H, W, _ = a.shape
    weiss = np.abs(a - 255).sum(2)
    bg = np.zeros((H, W), bool)
    q = deque()
    for x in range(W):
        for y in (0, H - 1):
            if weiss[y, x] < tol and not bg[y, x]: bg[y, x] = True; q.append((y, x))
    for y in range(H):
        for x in (0, W - 1):
            if weiss[y, x] < tol and not bg[y, x]: bg[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < H and 0 <= nx < W and not bg[ny, nx] and weiss[ny, nx] < tol:
                bg[ny, nx] = True; q.append((ny, nx))
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    # Kante: Hintergrund-Pixel neben Vordergrund halbtransparent je nach Weisse
    rand = bg & (np.roll(~bg, 1, 0) | np.roll(~bg, -1, 0) | np.roll(~bg, 1, 1) | np.roll(~bg, -1, 1))
    alpha[rand] = np.clip(weiss[rand] * 255 // tol, 0, 255).astype(np.uint8)
    rgba = np.dstack([a.astype(np.uint8), alpha])
    return Image.fromarray(rgba, "RGBA")


def zuschneiden(img):
    bb = img.getbbox()
    return img.crop(bb) if bb else img


def kruemel_weg(img, anteil=0.03):
    """Entfernt kleine abgeschnittene Teile, die den Zellrand beruehren (Reste der Nachbarzelle)."""
    a = np.asarray(img).copy()
    m = a[:, :, 3] > 40
    H, W = m.shape
    lab = np.zeros((H, W), int)
    teile = []
    for y in range(H):
        for x in range(W):
            if m[y, x] and not lab[y, x]:
                k = len(teile) + 1; q = deque([(y, x)]); lab[y, x] = k; px = []; rand = False
                while q:
                    cy, cx = q.popleft(); px.append((cy, cx))
                    if cy in (0, H - 1) or cx in (0, W - 1): rand = True
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < H and 0 <= nx < W and m[ny, nx] and not lab[ny, nx]:
                            lab[ny, nx] = k; q.append((ny, nx))
                teile.append((px, rand))
    gross = max(len(t[0]) for t in teile) if teile else 0
    for px, rand in teile:
        if rand and len(px) < gross * 0.25:
            for cy, cx in px: a[cy, cx, 3] = 0
    return Image.fromarray(a, "RGBA")


def einpassen(img, w, h, rand=4):
    img = zuschneiden(kruemel_weg(img))
    s = min((w - 2 * rand) / img.width, (h - 2 * rand) / img.height)
    img = img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)
    zelle = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    zelle.paste(img, ((w - img.width) // 2, (h - img.height) // 2), img)
    return zelle


def zelle_greifen(src, x0, y0, x1, y1, extra=28):
    """Schneidet eine Rasterzelle mit Zugabe aus und behaelt nur Teile, deren Mitte in der Zelle liegt.
    So werden Icons, die ueber das starre Raster hinausragen, nicht mehr abgeschnitten, und
    Nachbar-Icons fallen trotzdem weg."""
    bx0, by0 = max(0, x0 - extra), max(0, y0 - extra)
    bx1, by1 = min(src.width, x1 + extra), min(src.height, y1 + extra)
    a = np.asarray(src.crop((bx0, by0, bx1, by1))).copy()
    m = a[:, :, 3] > 40
    H, W = m.shape
    lab = np.zeros((H, W), bool)
    behalten = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            if m[y, x] and not lab[y, x]:
                q = deque([(y, x)]); lab[y, x] = True; px = []
                while q:
                    cy, cx = q.popleft(); px.append((cy, cx))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < H and 0 <= nx < W and m[ny, nx] and not lab[ny, nx]:
                            lab[ny, nx] = True; q.append((ny, nx))
                ys = [p[0] for p in px]; xs = [p[1] for p in px]
                my, mx = (min(ys) + max(ys)) / 2 + by0, (min(xs) + max(xs)) / 2 + bx0
                if x0 <= mx < x1 and y0 <= my < y1:
                    for p in px: behalten[p] = True
    # halbtransparente Kantenpixel neben behaltenen Teilen mitnehmen
    nah = behalten | np.roll(behalten, 1, 0) | np.roll(behalten, -1, 0) | np.roll(behalten, 1, 1) | np.roll(behalten, -1, 1)
    a[~nah, 3] = 0
    return Image.fromarray(a, "RGBA")


rects = {}

# --- Atlas 1: Icons (6x5) + Seifen (2 Spalten x 4 Reihen) ---
ICONS = ["Muenze", "Rucksack", "Pfote", "Tasche", "Zaun", "Seife",
         "Weite", "Klee", "Schloss", "Haken", "Kreuz", "Truhe",
         "Krone", "Uhr", "Geldsack", "Buch", "PfeilKurve", "PfeilHoch",
         "Wiese", "Pilzwald", "Sumpf", "Wueste", "Schnee", "Kristall",
         "Blase", "Stab", "Blasebalg", "Stern", "Boost", "Tuer"]
src = freistellen(Image.open(K + "ui-icons.webp"))
A1 = Image.new("RGBA", (1024, 800), (0, 0, 0, 0))
cw, ch = src.width / 6, src.height / 5
for i, n in enumerate(ICONS):
    c, r = i % 6, i // 6
    zelle = zelle_greifen(src, round(c * cw), round(r * ch), round((c + 1) * cw), round((r + 1) * ch))
    x, y = c * 128, r * 128
    A1.paste(einpassen(zelle, 128, 128), (x, y))
    rects["I_" + n] = {"a": 1, "x": x, "y": y, "w": 128, "h": 128}
src = freistellen(Image.open(K + "seifen-flaschen.webp"))
cw, ch = src.width / 4, src.height / 2
for i in range(8):
    c, r = i % 4, i // 4
    zelle = src.crop((round(c * cw), round(r * ch), round((c + 1) * cw), round((r + 1) * ch)))
    x, y = 768 + (i % 2) * 128, (i // 2) * 160
    A1.paste(einpassen(zelle, 128, 160), (x, y))
    rects["Seife%d" % (i + 1)] = {"a": 1, "x": x, "y": y, "w": 128, "h": 160}
# Seife9..15: umgefaerbte Varianten vorhandener Flaschen (nur bunte Pixel bekommen den neuen Farbton)
def umfaerben(img, ziel_h, sat=1.0, val=1.0):
    a = np.asarray(img)
    hsv = np.asarray(img.convert("RGB").convert("HSV")).astype(float)
    h, s_, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    bunt = s_ > 60
    h = np.where(bunt, ziel_h * 255 / 360, h)
    s_ = np.where(bunt, np.clip(s_ * sat, 0, 255), s_)
    v = np.where(bunt, np.clip(v * val, 0, 255), v)
    rgb = Image.fromarray(np.dstack([h, s_, v]).astype(np.uint8), "HSV").convert("RGB")
    return Image.merge("RGBA", (*rgb.split(), Image.fromarray(a[..., 3])))
VARIANTEN = [  # (Quelle SeifeN, Farbton in Grad, Saettigung, Helligkeit)
    (1, 38, 1.0, 1.05),   # Seife9  Honig (bernstein)
    (1, 160, 0.85, 1.0),  # Seife10 Minze
    (4, 265, 0.7, 1.0),   # Seife11 Lavendel
    (2, 28, 1.4, 1.15),   # Seife12 Herbst (orange Blatt)
    (8, 200, 1.2, 0.85),  # Seife13 Ozean
    (8, 352, 1.1, 0.95),  # Seife14 Rubin
    (8, 140, 1.0, 0.95),  # Seife15 Smaragd
]
for k, (q, hz, sa, va) in enumerate(VARIANTEN):
    r = rects["Seife%d" % q]
    neu = umfaerben(A1.crop((r["x"], r["y"], r["x"] + 128, r["y"] + 160)), hz, sa, va)
    x, y = k * 128, 640
    A1.paste(neu, (x, y))
    rects["Seife%d" % (9 + k)] = {"a": 1, "x": x, "y": y, "w": 128, "h": 160}
A1.save("atlas_icons.png")

# --- Atlas 2: Rahmen (halbe Groesse), Slice-Rand je Element ---
RAHMEN = [  # name, (x0, x1, y0, y1) im Konzeptbild, Slice-Rand (in Atlas-Pixeln)
    ("Panel", (24, 752, 12, 424), 40),
    ("KnopfGruen", (792, 1156, 44, 212), 26),
    ("KnopfRot", (1180, 1520, 44, 212), 26),
    ("KnopfOrange", (792, 1156, 236, 404), 26),
    ("KnopfGrau", (1180, 1520, 236, 404), 26),
    ("BlaseRund", (32, 260, 432, 656), 0),
    ("PilleHolz", (304, 756, 440, 536), 22),
    ("Balken", (796, 1516, 472, 596), 28),
    ("PilleBlase", (296, 764, 540, 652), 26),
    ("KarteGrau", (24, 244, 668, 956), 24),
    ("KarteBlau", (260, 480, 668, 956), 24),
    ("KarteLila", (492, 712, 668, 956), 24),
    ("KarteGold", (720, 940, 668, 956), 24),
    ("KarteRegenbogen", (952, 1172, 668, 956), 24),
    ("Abzeichen", (1276, 1436, 668, 824), 0),
    ("Band", (1188, 1520, 832, 960), 0),
]
src = freistellen(Image.open(K + "ui-rahmen.webp"))
A2 = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
x = y = zeile = 0
for name, (x0, x1, y0, y1), sl in RAHMEN:
    teil = zuschneiden(src.crop((x0 - 6, y0 - 6, x1 + 6, y1 + 6)))
    teil = teil.resize((teil.width // 2, teil.height // 2), Image.LANCZOS)
    if x + teil.width > 1024:
        x, y, zeile = 0, y + zeile + 4, 0
    A2.paste(teil, (x, y))
    rects["R_" + name] = {"a": 2, "x": x, "y": y, "w": teil.width, "h": teil.height, "s": sl}
    x += teil.width + 4
    zeile = max(zeile, teil.height)
hoehe = y + zeile
A2 = A2.crop((0, 0, 1024, hoehe))
A2.save("atlas_rahmen.png")
json.dump(rects, open("atlas.json", "w"), indent=0)
print("Atlas 2 Hoehe", hoehe, "Elemente", len(rects))
