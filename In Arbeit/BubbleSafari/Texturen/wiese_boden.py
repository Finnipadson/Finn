"""Bubble Safari: durchgehender Boden der Blumenwiese (z 0..600, x -50..50), 1 Pixel = 0.5 Einheiten, 6 Bilder zu 100x100.
Spalte = x von -50 nach +50, Zeile = z von 0 nach 600. Schreibt Bilder + maske.txt (Wasser/Weg je 2 Einheiten, fuer Bauen/WieseBoden.lua)."""
import numpy as np
from PIL import Image
R = np.random.default_rng(5)
W, L = 200, 1200
X = (np.arange(W) + .5) / 2 - 50; Z = (np.arange(L) + .5) / 2
xx, zz = np.meshgrid(X, Z)
def rausch(groesse, seed):  # weiches Rauschen, Zellgroesse in Einheiten, etwa -1..1
    r = np.random.default_rng(seed); n = groesse * 2
    g = r.uniform(-1, 1, (int(L / n) + 3, int(W / n) + 3))
    a, b = np.arange(L) / n, np.arange(W) / n
    i, j = a.astype(int), b.astype(int); u, v = a - i, b - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    u, v = u[:, None], v[None, :]
    G = lambda p, q: g[np.ix_(i + p, j + q)]
    return (G(0, 0) * (1 - v) + G(0, 1) * v) * (1 - u) + (G(1, 0) * (1 - v) + G(1, 1) * v) * u
def c(h): return np.array([int(h[k:k + 2], 16) for k in (0, 2, 4)], float)
def glatt(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
korn = R.uniform(-1, 1, (L, W))
grob = np.repeat(np.repeat(R.uniform(-1, 1, (L // 2, W // 2)), 2, 0), 2, 1)  # 1-Einheit-Kloetzchen
bild = np.zeros((L, W, 3))
# ---- Gras: grosse Flecken in 5 Toenen, Richtung Pilzwald blaugruener ----
h = rausch(34, 1) * .8 + rausch(13, 2) * .5 + rausch(5, 3) * .25 + grob * .13
st = np.clip(np.floor((h + .85) / 1.7 * 5), 0, 4).astype(int)
hell = np.array([c(k) for k in ("3f9f38", "50b440", "62c648", "78d552", "93e060")])
kuehl = np.array([c(k) for k in ("2a7f55", "358f5e", "439f66", "54b06c", "6cc077")])
t = glatt(470, 600, zz + rausch(12, 4) * 25)[..., None]
bild = hell[st] * (1 - t) + kuehl[st] * t
# ---- Linien ----
def weg(z): return 13 * np.sin(z / 41 + .4) * glatt(0, 60, z) + 5 * np.sin(z / 17)
def bach(z):  # links -> quert z 268..322 -> rechts, muendet in den Pilzwald
    return -37 + 74 * glatt(262, 330, z) + 3.5 * np.sin(z / 13) * (1 - .4 * glatt(262, 275, z) * glatt(330, 317, z))
def abstand(f):  # echter Abstand zur Linie
    zs = np.arange(-10, 612, 1.0); xs = f(zs); d = np.full((L, W), 1e9)
    for a, b in zip(zs, xs): d = np.minimum(d, (xx - b) ** 2 + (zz - a) ** 2)
    return np.sqrt(d)
dw = abstand(weg); db = abstand(bach)
rand = rausch(5, 7) * 1.3 + grob * .5
bach_b = 5.2 + 1.6 * np.sin(zz / 29)
wasser = db + rausch(7, 8) * .9 < bach_b
ufer = (db + rand < bach_b + 3.2) & ~wasser
# ---- Blumenteppich z 118..262: Farbflecken, Bluete = Kreuz aus 5 Pixeln ----
F = [("ff6fae", "ffe45c"), ("ffd93d", "ff9a2e"), ("ffffff", "ffd23c"), ("6fb6ff", "fff2a0"), ("b987ff", "ffe45c"), ("ff5b57", "ffe08a")]
kern = [(R.uniform(-50, 50), R.uniform(112, 268), k % 6) for k in range(34)]
vor = np.full((L, W), 1e9); feld = np.zeros((L, W), int)
wx, wz = xx + rausch(9, 10) * 6, zz + rausch(9, 11) * 6
for a, b, k in kern:
    d = np.hypot(wx - a, wz - b); m = d < vor; vor[m] = d[m]; feld[m] = k
dicht = glatt(112, 145, zz + rausch(10, 12) * 14) * glatt(270, 244, zz + rausch(10, 12) * 14)
def bluete(i, j, k):
    if 1 <= i < L - 1 and 1 <= j < W - 1:
        bl, mi = c(F[k][0]), c(F[k][1])
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): bild[i + a, j + b] = bl * R.uniform(.9, 1)
        bild[i, j] = mi
tint = np.array([c(a) for a, _ in F])[feld]
staerke = np.array([.16, .34, .16, .34, .17, .2])[feld]  # rosa/weiss/lila auf Gruen wird sonst grau
m = (dicht * staerke * (dw > 5) * (.8 + .2 * grob))[..., None]
bild = bild * (1 - m) + tint * m
frei = (dw > 6.5) & (db > bach_b + 4)
for i in range(1, L, 4):
    for j in range(1, W, 4):
        a, b = i + R.integers(-1, 2), j + R.integers(-1, 2)
        if a >= L or b >= W or not frei[a, b]: continue
        if R.random() < dicht[a, b] * .82: bluete(a, b, feld[a, b])
        elif R.random() < .016: bluete(a, b, R.integers(0, 6))
        elif R.random() < .10:  # Grasbueschel
            s = 1.16 if R.random() < .6 else .82
            for q, w in ((0, 0), (1, 0), (0, 1)):
                if a + q < L and b + w < W: bild[a + q, b + w] = np.clip(bild[a + q, b + w] * s, 0, 255)
# ---- Kleewiese + gefallene Bluetenblaetter ab z 455 ----
klee = (rausch(15, 20) + rausch(6, 21) * .4 - .9 * (1 - glatt(430, 500, zz)) + grob * .12 > .25) & frei
bild[klee] = bild[klee] * .65 + c("3fa552") * .35
for i in range(0, L - 2, 3):
    for j in range(0, W - 2, 3):
        if klee[i, j] and R.random() < .75: bild[i:i + 2, j:j + 2] = c("5cc968") * R.uniform(.9, 1.08); bild[i, j] = c("a2e88f")
        elif zz[i, j] > 440 and frei[i, j] and R.random() < .05: bild[i, j:j + 2] = c("ffb3d1")
# ---- Weg: erst Erde (0..340), dann Steinplatten (340..600) ----
erde = np.array([c(k) for k in ("a8713f", "b98049", "c89058", "d6a36a")])
es = np.clip(np.floor((rausch(4, 30) * .7 + grob * .5 + 1) * 2), 0, 3).astype(int)
rw = dw + rand
saum = (rw < 5.6) & (rw >= 4.6); im = rw < 4.6
stein = im & (zz + rausch(6, 31) * 10 > 338)
bild[saum] = bild[saum] * .45 + c("5d7a34") * .55
bild[im] = erde[es][im]
bild[im & (korn > .93)] = c("8a5a32"); bild[im & (korn < -.95)] = c("e8c48e")
# Platten = unregelmaessige Zellen entlang des Wegs
pk = []
z = 330.0
while z < 604:
    for o in (-3.1, 0.1, 3.2): pk.append((weg(z) + o + R.uniform(-.5, .5), z + R.uniform(-.7, .7) + (1.4 if o == 0.1 else 0), R.uniform(.86, 1.1)))
    z += 3.4
d1 = np.full((L, W), 1e9); d2 = d1.copy(); ton = np.ones((L, W))
for a, b, s in pk:
    q = slice(max(0, int((b - 7) * 2)), min(L, int((b + 7) * 2)))
    if q.stop <= q.start: continue
    d = np.maximum(np.abs(xx[q] - a), np.abs(zz[q] - b)) * .6 + np.hypot(xx[q] - a, zz[q] - b) * .4
    n1 = d < d1[q]; d2[q] = np.where(n1, d1[q], np.minimum(d2[q], d)); ton[q] = np.where(n1, s, ton[q]); d1[q] = np.where(n1, d, d1[q])
fuge = d2 - d1 < .55
g = np.where(fuge[..., None], c("5a9a4c"), c("c3c0b4") * ton[..., None])
kante = (~fuge) & (d2 - d1 < 1.1); g[kante] *= .86
g = np.where(((~fuge) & (korn > .9))[..., None], g * .9, g)
moos = (~fuge) & (rausch(4, 33) > .5); g[moos] = g[moos] * .5 + c("6fae58") * .5
stein_v = stein & (rw < 4.6)
bild[stein_v] = g[stein_v]
# ---- Ufer + Bach ----
sand = np.array([c(k) for k in ("cfae6c", "dcbf7e", "e6cd92")])
bild[ufer] = sand[np.clip(((rausch(3, 40) + 1) * 1.5 + grob * .5).astype(int), 0, 2)][ufer]
bild[ufer & (korn > .9)] = c("a9a69c"); bild[ufer & (korn < -.95)] = c("ffffff")
tiefe = bach_b - db - rausch(7, 8) * .9
wt = np.where((tiefe < 1)[..., None], c("a6ecff"), np.where((tiefe < 2.4)[..., None], c("6fd2f6"), np.where((tiefe < 4)[..., None], c("49b9ec"), c("34a4e0"))))
bild[wasser] = wt[wasser]
laengs = rausch(9, 41) * .6 + np.sin(db * 2.2 + rausch(11, 42) * 5) * .5
bild[wasser & (laengs > .72) & (tiefe > 1.5)] = c("c9f5ff")
bild = np.clip(bild, 0, 255).astype(np.uint8)
Image.fromarray(np.rot90(bild)).resize((1200, 200)).save("Texturen/wiese_boden/uebersicht.png")
for k in range(6): Image.fromarray(bild[k * 200:(k + 1) * 200]).resize((1000, 1000), Image.NEAREST).save(f"Texturen/wiese_boden/boden_{k + 1}{'_wiese' if k == 5 else ''}.png")
# Maske: je 2x2 Einheiten  W Wasser, U Ufer, P Weg, B Blumenteppich + Farbe 0-5, . Gras
z = []
for i in range(0, L, 4):
    q = ""
    for j in range(0, W, 4):
        s = np.s_[i:i + 4, j:j + 4]
        q += "W" if wasser[s].mean() > .85 else "U" if (wasser | ufer)[s].any() else "P" if (rw[s] < 5.6).any() else str(feld[i + 2, j + 2]) if dicht[i + 2, j + 2] > .6 else "."
    z.append(q)
open("Texturen/wiese_boden/maske.txt", "w").write("\n".join(z))
