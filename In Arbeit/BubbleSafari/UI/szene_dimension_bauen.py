# Bildschirmfuellende Bilder fuer "Dimensionsbruch" (IntroDimensionBreak.lua): himmel, wirbel, blitz, rahmen, sprung -> szenen/dimensionsbruch/*.png (splitter und riss: szene_riss_bauen.py)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
N, G = 1024, 2048
O = "szenen/dimensionsbruch/"
R = np.random.default_rng(5)
yy, xx = np.mgrid[0:N, 0:N] / (N / 2) - 1
r, wi = np.hypot(xx, yy), np.arctan2(yy, xx)
def rausch(f, okt, saat):
    q = np.random.default_rng(saat); s = np.zeros((N, N)); a = 1
    for i in range(okt):
        k = f * 2 ** i
        s += a * np.asarray(Image.fromarray((q.random((k + 1, k + 1)) * 255).astype("uint8")).resize((N, N), Image.BICUBIC), float) / 255; a *= 0.55
    return (s - s.min()) / (s.max() - s.min())
def polar(f, okt, saat, drall): # Rauschen in Strudelform (nahtlos im Kreis)
    n = rausch(f, okt, saat); w = wi + drall * np.log(r + 0.12); q = 0.25 + 0.7 * np.sqrt(r / 1.42)
    a = np.clip(((np.cos(w) * q * 0.7 + 1) * N / 2).astype(int), 0, N - 1); b = np.clip(((np.sin(w) * q * 0.7 + 1) * N / 2).astype(int), 0, N - 1)
    return n[b, a]
def P(p): return [((x + 1) * G / 2, (y + 1) * G / 2) for x, y in p]
def leer(): return Image.new("L", (G, G), 0)
def arr(i): return np.asarray(i.resize((N, N), Image.LANCZOS), float) / 255
def weich(a, s): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(s)), float) / 255
def speichern(name, rgb, a): Image.fromarray((np.clip(np.dstack([rgb, a]), 0, 1) * 255).astype("uint8")).save(O + name + ".png")
def leuchten(l): return np.clip(l + 1.3 * weich(l, 4) + 1.5 * weich(l, 14) + 1.1 * weich(l, 40), 0, 1)
WEISS = np.ones((N, N, 3))
rand = np.clip((1 - np.maximum(abs(xx), abs(yy))) / 0.08, 0, 1)
# 1) himmel: Strudel aus violetten Wolken um ein grelles Licht, davor steht der Schatten
a, b = polar(5, 6, 3, 1.5), polar(9, 5, 7, 2.1)
arme = 0.5 + 0.5 * np.sin(wi * 5 + 7 * np.log(r + 0.1) + 5 * (a - 0.5))
w = np.clip(0.75 * a + 0.4 * b * arme + 0.18 * arme - 0.28, 0, 1)
licht = 0.95 * np.exp(-(r / 0.4) ** 1.7)
hell = w * (0.4 + 0.75 * np.exp(-((r - 0.35) / 0.5) ** 2))
rgb = np.dstack([0.035 + 0.95 * hell ** 1.25, 0.01 + 0.42 * hell ** 2.1, 0.11 + 1.25 * hell ** 0.95])
blau = np.clip(polar(3, 3, 21, 1.2) - 0.5, 0, 1) * 1.6 * hell
rgb += np.dstack([-0.35 * blau, 0.25 * blau, 0.3 * blau]) + licht[..., None] * np.array([1.05, 0.72, 1.1])
st = np.zeros((N, N))
for _ in range(420): i, j = R.integers(6, N - 6, 2); st[i, j] = R.uniform(0.3, 1) ** 2
rgb += (np.clip(st + weich(st, 1.3) * 9, 0, 1) * np.clip(1.1 - hell * 1.2, 0, 1))[..., None]
speichern("himmel", np.clip(rgb, 0, 1), np.ones((N, N)))
# 2) wirbel: helle Lichtarme und Strahlen, dreht sich zusaetzlich davor
s = np.clip(np.sin(wi * 4 + 5.5 * np.log(r + 0.08) + 3 * (a - 0.5)), 0, 1) ** 5 * (0.35 + 0.9 * b)
q = np.random.default_rng(9); stra = np.zeros((N, N))
for _ in range(34):
    d = np.angle(np.exp(1j * (wi - q.uniform(-np.pi, np.pi)))); stra += q.uniform(0.15, 0.55) * np.exp(-(d / q.uniform(0.008, 0.035)) ** 2)
x = (0.75 * s + 0.6 * stra * np.clip(r / 0.2, 0, 1)) * np.clip((1 - r) / 0.55, 0, 1) ** 1.3 + 0.5 * np.exp(-(r / 0.15) ** 2)
speichern("wirbel", WEISS, x)
# 3) blitz: grosse Blitze vom Rand zur Mitte
l = leer(); d = ImageDraw.Draw(l)
def zack(p, q, dick, t=0):
    pk = [np.array(p, float), np.array(q, float)]; v = 0.16 * np.linalg.norm(pk[1] - pk[0]) * 1.5
    for _ in range(6):
        n = [pk[0]]
        for u, z in zip(pk, pk[1:]):
            c = z - u; m = (u + z) / 2 + np.array([-c[1], c[0]]) / (np.linalg.norm(c) + 1e-9) * R.uniform(-v, v); n += [m, z]
        pk = n; v *= 0.52
    m = len(pk)
    for i in range(m - 1): d.line(P([pk[i], pk[i + 1]]), fill=255, width=max(2, int(dick * (1 - 0.75 * i / m))))
    if t < 2:
        for _ in range(4 - t):
            i = R.integers(m // 8, m * 3 // 4); c = pk[min(i + 6, m - 1)] - pk[i]; w0 = np.arctan2(c[1], c[0]) + R.choice([-1, 1]) * R.uniform(0.4, 0.9); L = R.uniform(0.18, 0.4) / (t + 1)
            zack(pk[i], pk[i] + L * np.array([np.cos(w0), np.sin(w0)]), dick * 0.5, t + 1)
for w0 in (0.35, 1.9, 2.75, 3.75, 5.5): zack((1.02 * np.cos(w0), 1.02 * np.sin(w0)), (0.3 * np.cos(w0 + 0.3), 0.3 * np.sin(w0 + 0.3)), 17)
speichern("blitz", WEISS, leuchten(arr(l)) * rand)
# Scherbennetz: Strahlen von der Mitte, dazwischen Querspruenge
K = 19; W = np.sort(np.linspace(0, 2 * np.pi, K + 1)[:-1] + R.uniform(-0.11, 0.11, K)); RING = [0.0, 0.13, 0.27, 0.45, 0.68, 0.95, 1.5]
KN = []
for w0 in W:
    z = []
    for j, g in enumerate(RING):
        e = g * (1 + (R.uniform(-0.2, 0.2) if 0 < j < 6 else 0)); u = w0 + (R.uniform(-0.07, 0.07) if j else 0); z.append((e * np.cos(u), e * np.sin(u)))
    KN.append(z)
# 4) sprung: der ganze Bildschirm ist gesprungen
l, fein = leer(), leer(); d = ImageDraw.Draw(l); f = ImageDraw.Draw(fein)
for i in range(K):
    for j in range(6): d.line(P([KN[i][j], KN[i][j + 1]]), fill=255, width=[4, 8, 9, 7, 6, 4][j])
    for j in range(1, 6):
        if R.random() < 0.72: d.line(P([KN[i][j], KN[(i + 1) % K][j]]), fill=int(R.uniform(130, 255)), width=int(R.uniform(3, 8)))
        if R.random() < 0.4: f.line(P([KN[i][j], KN[(i + 1) % K][min(6, j + 1)]]), fill=150, width=3)
glas = np.zeros((N, N))
for i in range(K):
    for j in range(6):
        if R.random() < 0.45: e = leer(); ImageDraw.Draw(e).polygon(P([KN[i][j], KN[i][j + 1], KN[(i + 1) % K][j + 1], KN[(i + 1) % K][j]]), fill=255); glas = np.maximum(glas, arr(e) * R.uniform(0.05, 0.2))
speichern("sprung", WEISS, np.clip(leuchten(arr(l)) * 0.95 + arr(fein) * 0.7 + glas, 0, 1) * np.clip((1 - np.maximum(abs(xx), abs(yy))) / 0.3, 0, 1) * (1 - 0.35 * np.exp(-(r / 0.12) ** 2)))
# 5) rahmen: dunkle Glaszacken am Bildrand mit leuchtender Kante, die Mitte ist offen
m, k = leer(), leer(); dm, dk = ImageDraw.Draw(m), ImageDraw.Draw(k)
T = 34; pk = []; W2 = np.cumsum(R.uniform(0.45, 1.6, T)); W2 = W2 / W2[-1] * 2 * np.pi
for i, w0 in enumerate(W2):
    e = max(abs(np.cos(w0)), abs(np.sin(w0))) # Rechteck statt Kreis
    g = (R.uniform(0.7, 0.92) if i % 2 == 0 else R.uniform(0.9, 1.12)) / e ** 0.85; pk.append((g * np.cos(w0), g * np.sin(w0)))
dm.rectangle((0, 0, G, G), fill=255); dm.polygon(P(pk), fill=0)
dk.line(P(pk + pk[:2]), fill=255, width=6, joint="curve")
facette = np.zeros((N, N))
for i in range(0, T, 2):
    x0, y0 = pk[i]; g = 1.6 / max(abs(x0), abs(y0)); dk.line(P([(x0, y0), (x0 * g + R.uniform(-0.12, 0.12), y0 * g + R.uniform(-0.12, 0.12))]), fill=150, width=4)
    e = leer(); ImageDraw.Draw(e).polygon(P([pk[i], pk[(i + 1) % T], (pk[(i + 1) % T][0] * 1.7, pk[(i + 1) % T][1] * 1.7), (x0 * g, y0 * g)]), fill=255); facette = np.maximum(facette, arr(e) * R.uniform(0.3, 1))
maske, kante = arr(m), leuchten(arr(k)); inn = np.clip(kante, 0, 1)
rgb = np.dstack([0.05 + 0.13 * facette, 0.02 + 0.05 * facette, 0.12 + 0.24 * facette]) + inn[..., None] * np.array([0.82, 0.45, 1.0]) + (np.clip(inn - 0.75, 0, 1) * 1.6)[..., None]
speichern("rahmen", np.clip(rgb, 0, 1), np.maximum(maske * 0.96, inn))
# Vorschau
def ueber(g, n, farbe=(1, 1, 1), plus=0):
    b = np.asarray(Image.open(O + n + ".png"), float) / 255; c = b[..., :3] * farbe
    return np.clip(g + c * b[..., 3:] * plus, 0, 1) if plus else g * (1 - b[..., 3:]) + c * b[..., 3:]
v = (0.72, 0.36, 1); h = np.ones((N, N, 3)) * [0.12, 0.2, 0.16]
tor = ueber(np.zeros((N, N, 3)), "himmel"); voll = ueber(ueber(ueber(tor, "wirbel", v, 0.8), "blitz", (0.85, 0.7, 1), 1), "rahmen")
z = [ueber(h, "sprung", v, 1.4), tor, voll]
Image.fromarray((np.vstack([np.asarray(Image.fromarray((q * 255).astype("uint8")).resize((1200, 675))) for q in z]))).save("szenen/dimensionsbruch_vorschau.jpg", quality=85)
