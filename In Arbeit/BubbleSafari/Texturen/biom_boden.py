# Boden-Texturen fuer Pilzwald + Sumpf (Vorlage Konzepte/biome-boden.webp); Wiese nutzt wiese_spawn.png.
#   moos_pilzwald.png : dunkles Blaugruen mit lila/tuerkisen Moosflecken, Steinpunkten, Leuchtpunkten
#   schlamm_sumpf.png : Gruenbraun mit Schlammflecken, Halmen, kleinen Pfuetzenpunkten
# 96x96 px = 24x24 Studs, nahtlos. Aufruf: python biom_boden.py <ausgabeordner>
import sys, os, random
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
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
            for (schwelle, farbe) in flecken:  # Flecken aus zweitem Rauschen
                if m[y][x] > schwelle and rnd.random() > 0.15: px[x, y] = hexf(farbe)
    for _ in range(240):
        x, y = rnd.randrange(W), rnd.randrange(W); c = hexf(rnd.choice(halme))
        for k in range(rnd.randint(1, 2)): px[x, (y + k) % W] = c
    for (anzahl, farben) in punkte:
        for _ in range(anzahl): px[rnd.randrange(W), rnd.randrange(W)] = hexf(rnd.choice(farben))
    img.resize((W * 8, W * 8), Image.NEAREST).save(os.path.join(OUT, name))

boden("moos_pilzwald.png", ["#1e463d", "#224f45", "#27594d", "#2d6354", "#336d5c"],
      [(0.74, "#3f3a62"), (0.8, "#4a4470")], ["#4f9c78", "#1e4a3f", "#58a884"],
      [(40, ["#7f8a8c", "#949fa1"]), (14, ["#7ff3ff", "#b6f7ff"]), (8, ["#c99cff"])], 31)
boden("schlamm_sumpf.png", ["#4f5a2e", "#586433", "#626e38", "#6b773e", "#757f44"],
      [(0.74, "#5a5230"), (0.8, "#5f4c2e")], ["#7d8a46", "#3f4a24", "#8a9650"],
      [(30, ["#4f6a6e", "#5a7a7e"]), (20, ["#8a7a5a"]), (6, ["#d9d27a"])], 47)
print("ok")
