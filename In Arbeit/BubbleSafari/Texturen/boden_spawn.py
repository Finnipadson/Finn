# Spawn-Umbau (Vorlage Konzepte/spawn-gesamt.webp):
#   wiese_spawn.png    : Kessel-Wiese, mittleres Gruen mit hellen/dunklen Flecken, Halmen, Klee, Bluetenpunkten
#                        96x96 px = 24x24 Studs (4 px/Stud), nahtlos (periodisches Rauschen)
#   pflaster_beige.png : gedaempftes Beige-Pflaster mit braunen Fugen + Moos (32x32 px = 8x8 Studs)
#   bordstein_grau.png : dunklere Bordsteine (16x16 px = 4x4 Studs)
#   erde_fleck.png     : ausgetretene Erde mit Kieseln (32x32 px = 8x8 Studs)
# Aufruf: python boden_spawn.py <ausgabeordner>
import sys, os, random, math
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
def hexf(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def rauschen(W, perioden, seed):
    """Periodisches Wertrauschen 0..1 (nahtlos kachelbar)."""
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

# --- Wiese ---
W = 96; rnd = random.Random(11)
n = rauschen(W, [(3, 1.0), (6, 0.6), (12, 0.3)], 4)
stufen = [hexf("#4a9a36"), hexf("#539f3a"), hexf("#5aa83f"), hexf("#62b044"), hexf("#6cb94a")]
img = Image.new("RGB", (W, W)); px = img.load()
for y in range(W):
    for x in range(W):
        v = n[y][x] + (rnd.random() - 0.5) * 0.12
        i = max(0, min(4, int((v - 0.25) / 0.5 * 5)))
        px[x, y] = stufen[i]
for _ in range(260):  # Halme: 1-2 px senkrecht, heller oder dunkler
    x, y = rnd.randrange(W), rnd.randrange(W)
    c = hexf(rnd.choice(["#78c455", "#7fcb5a", "#3f8a2e", "#458f31"]))
    for k in range(rnd.randint(1, 2)): px[x, (y + k) % W] = c
for _ in range(10):  # Kleeflecken
    cx, cy = rnd.randrange(W), rnd.randrange(W)
    for _ in range(14):
        x, y = (cx + rnd.randint(-3, 3)) % W, (cy + rnd.randint(-3, 3)) % W
        px[x, y] = hexf(rnd.choice(["#6fbf4c", "#77c653"]))
    if rnd.random() < 0.7: px[cx % W, cy % W] = hexf("#f2f2ea")
for _ in range(16):  # einzelne Bluetenpunkte
    px[rnd.randrange(W), rnd.randrange(W)] = hexf(rnd.choice(["#f4e04a", "#f2f2ea", "#f58fb8", "#a9c8ff"]))
img.resize((W * 8, W * 8), Image.NEAREST).save(os.path.join(OUT, "wiese_spawn.png"))

# --- Pflaster beige ---
def pflaster(name, farben, fuge, moos, seed, n_moos):
    W = 32; rnd = random.Random(seed)
    img = Image.new("RGB", (W, W), hexf(fuge)); px = img.load()
    y = 0
    while y < W:
        h = rnd.choice([4, 4, 5]); x = rnd.randint(-3, 0)
        while x < W:
            w = rnd.choice([4, 5, 6]); c = hexf(rnd.choice(farben))
            for dy in range(h - 1):
                for dx in range(w - 1):
                    v = rnd.random()
                    cc = c if v > 0.15 else tuple(max(0, k - 16) for k in c)
                    if dy == 0 and v > 0.6: cc = tuple(min(255, k + 10) for k in c)
                    if dy == h - 2 and v > 0.5: cc = tuple(max(0, k - 12) for k in c)
                    px[(x + dx) % W, (y + dy) % W] = cc
            x += w
        y += h
    for _ in range(n_moos):
        x, y = rnd.randrange(W), rnd.randrange(W)
        if px[x, y] == hexf(fuge): px[x, y] = hexf(rnd.choice(moos))
    img.resize((W * 16, W * 16), Image.NEAREST).save(os.path.join(OUT, name))
pflaster("pflaster_beige.png", ["#c4b08c", "#b8a27c", "#cdbb97", "#ab9572", "#bfa985"], "#7a6850", ["#5f9e3a", "#6aa842"], 21, 40)

# --- Bordstein grau ---
W = 16; rnd = random.Random(8)
img = Image.new("RGB", (W, W), hexf("#6f695f")); px = img.load()
for (x0, y0, w, h) in ((0, 0, 8, 8), (8, 0, 8, 8), (4, 8, 8, 8), (12, 8, 4, 8), (0, 8, 4, 8)):
    c = hexf(rnd.choice(["#a59e91", "#9a9386", "#aea79a"]))
    for dy in range(h - 1):
        for dx in range(w - 1):
            px[(x0 + dx) % W, (y0 + dy) % W] = c if rnd.random() > 0.15 else tuple(k - 14 for k in c)
for _ in range(5): px[rnd.randrange(W), rnd.randrange(W)] = hexf("#5f9e3a")
img.resize((W * 32, W * 32), Image.NEAREST).save(os.path.join(OUT, "bordstein_grau.png"))

# --- Erde (ausgetreten) ---
W = 32; rnd = random.Random(3)
img = Image.new("RGB", (W, W)); px = img.load()
for y in range(W):
    for x in range(W):
        px[x, y] = hexf(rnd.choice(["#8a6a45", "#8f6f49", "#836340", "#94744d"]))
for _ in range(26):
    x, y = rnd.randrange(W), rnd.randrange(W)
    c = hexf(rnd.choice(["#a9a091", "#9a9183", "#b4ab9b"]))
    px[x, y] = c
    if rnd.random() < 0.5: px[(x + 1) % W, y] = c
for _ in range(10): px[rnd.randrange(W), rnd.randrange(W)] = hexf("#6a5236")
img.resize((W * 16, W * 16), Image.NEAREST).save(os.path.join(OUT, "erde_fleck.png"))
print("ok")
