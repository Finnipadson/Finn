# Boden- und Wandtexturen fuer Biome 4-6 (Konzepte/biom-wueste, biom-schnee, biom-kristall).
#   Boden 96x96 px (nahtlos, x8 Nearest): sand_wueste.png, schnee_gipfel.png, kristall_hoehle.png
#   Wand 16x32 px (wie erde_varianten.py B_schichten, x32 Nearest): wand_wueste.png, wand_schnee.png, wand_kristall.png
# Aufruf: python biome456_texturen.py <ausgabeordner>
import sys, os, random, math
from PIL import Image

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
def hexf(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def rauschen(W, perioden, seed):
    rnd = random.Random(seed); summe = [[0.0] * W for _ in range(W)]; gew = 0
    for P, amp in perioden:
        g = [[rnd.random() for _ in range(P)] for _ in range(P)]
        for y in range(W):
            for x in range(W):
                fx, fy = x / W * P, y / W * P; x0, y0 = int(fx), int(fy); tx, ty = fx - x0, fy - y0
                tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
                a = g[y0 % P][x0 % P]; b = g[y0 % P][(x0 + 1) % P]; c = g[(y0 + 1) % P][x0 % P]; d = g[(y0 + 1) % P][(x0 + 1) % P]
                summe[y][x] += amp * ((a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty)
        gew += amp
    return [[v / gew for v in r] for r in summe]

def boden(name, stufen, flecken, halme, punkte, seed):
    W = 96; rnd = random.Random(seed)
    n = rauschen(W, [(3, 1.0), (6, 0.6), (12, 0.3)], seed)
    m = rauschen(W, [(4, 1.0), (8, 0.5)], seed + 7)
    st = [hexf(c) for c in stufen]
    img = Image.new("RGB", (W, W)); px = img.load()
    for y in range(W):
        for x in range(W):
            v = n[y][x] + (rnd.random() - 0.5) * 0.12
            px[x, y] = st[max(0, min(len(st) - 1, int((v - 0.25) / 0.5 * len(st))))]
            for (schwelle, farbe) in flecken:
                if m[y][x] > schwelle and rnd.random() > 0.15: px[x, y] = hexf(farbe)
    for _ in range(240):
        x, y = rnd.randrange(W), rnd.randrange(W); c = hexf(rnd.choice(halme))
        for k in range(rnd.randint(1, 2)): px[(x + k) % W, y] = c
    for (anzahl, farben) in punkte:
        for _ in range(anzahl): px[rnd.randrange(W), rnd.randrange(W)] = hexf(rnd.choice(farben))
    img.resize((W * 8, W * 8), Image.NEAREST).save(os.path.join(OUT, name))

# Sand: warmes Gelb-Orange mit Wellen-Rippeln (halme waagerecht) und Kieseln
boden("sand_wueste.png", ["#d9a85a", "#e0b264", "#e6bb6e", "#ecc379", "#f0cb84"],
      [(0.76, "#d39a50")], ["#c8914a", "#f4d696", "#cf9a52"],
      [(30, ["#a8835a", "#bfa07a"]), (10, ["#8c6a4a"])], 61)
# Schnee: Weiss-Hellblau mit blauen Schatten und Glitzer
boden("schnee_gipfel.png", ["#dfe8f2", "#e6eef6", "#edf3f9", "#f3f7fb", "#f8fbfd"],
      [(0.76, "#cddbea")], ["#d4e1ee", "#ffffff", "#c9d8e8"],
      [(30, ["#ffffff"]), (12, ["#b8d6f0", "#a6c8ea"]), (8, ["#8d97a3"])], 71)
# Kristallhoehle: dunkles Lila-Blau mit Kristallsplittern (Leuchtpunkte)
boden("kristall_hoehle.png", ["#2a2540", "#2f2a48", "#352f50", "#3a3458", "#403960"],
      [(0.74, "#2a3350"), (0.8, "#31406a")], ["#4b4378", "#221e36", "#4f4a80"],
      [(30, ["#6b6490", "#585180"]), (16, ["#8ef1ff", "#b8f6ff"]), (12, ["#c59bff", "#e0c4ff"])], 81)

# ---------- Waende (Schichten mit dunkler Fuge) ----------
W, H, SKALA = 16, 32, 32
def wand(name, farben, fuge, kruemel, seed, glitzer=None):
    rnd = random.Random(seed)
    grenzen, y = [], 0
    while y < H:
        d = rnd.randint(5, 8)
        if y + d > H - 3: d = H - y
        grenzen.append((y + d, rnd.choice((0, 1, 1)), rnd.random() * math.tau, rnd.choice([1, 2])))
        y += d
    def idx(x, y):
        for i, (g, a, ph, fr) in enumerate(grenzen):
            if y < g + round(a * math.sin(ph + x / W * math.tau * fr)): return i
        return len(grenzen) - 1
    f = [hexf(c) for c in farben]
    img = Image.new("RGB", (W, H)); px = img.load()
    for y in range(H):
        for x in range(W): px[x, y] = f[idx(x, y) % len(f)]
    for y in range(H):
        for x in range(W):
            if y + 1 < H and idx(x, y) != idx(x, y + 1): px[x, y] = hexf(fuge)
    for y in range(H):
        for x in range(W):
            if rnd.random() < 0.015: px[x, y] = hexf(kruemel)
    if glitzer:
        for _ in range(glitzer[0]): px[rnd.randrange(W), rnd.randrange(H)] = hexf(rnd.choice(glitzer[1]))
    img.resize((W * SKALA, H * SKALA), Image.NEAREST).save(os.path.join(OUT, name))

wand("wand_wueste.png", ["#e8a75c", "#c9663a", "#f2c27a", "#d9824a", "#b8553a"], "#8e3f2a", "#f7d9a0", 23)
wand("wand_schnee.png", ["#8a97a8", "#748296", "#9aa7b6", "#7f8da0"], "#4e5a6c", "#e9f1f8", 33, (10, ["#ffffff", "#dceaf6"]))
wand("wand_kristall.png", ["#3b3358", "#2f2948", "#463d66", "#352e50"], "#1d1930", "#5c5288", 43, (8, ["#8ef1ff", "#c59bff"]))
print("ok")
