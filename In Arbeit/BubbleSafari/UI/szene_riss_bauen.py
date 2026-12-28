# Malt die Bilder fuer die Szene "Dimensionsbruch" (IntroDimensionBreak.lua): innen, rand, riss, splitter -> szenen/dimensionsbruch/*.png
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
N, G = 1024, 2048
O = "szenen/dimensionsbruch/"
R = np.random.default_rng(12)
yy, xx = np.mgrid[0:N, 0:N] / (N / 2) - 1
def rausch(f, okt=5, saat=0):  # weiches Wolkenrauschen
    q = np.random.default_rng(saat); s = np.zeros((N, N)); a = 1
    for i in range(okt):
        k = f * 2 ** i
        g = Image.fromarray((q.random((k + 1, k + 1)) * 255).astype("uint8")).resize((N, N), Image.BICUBIC)
        s += a * np.asarray(g, float) / 255; a *= 0.55
    return (s - s.min()) / (s.max() - s.min())
def P(p): return [((x + 1) * G / 2, (y + 1) * G / 2) for x, y in p]
def leer(): return Image.new("L", (G, G), 0)
def arr(i): return np.asarray(i.resize((N, N), Image.LANCZOS), float) / 255
def weich(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r)), float) / 255
def speichern(name, rgb, a): Image.fromarray((np.clip(np.dstack([rgb, a]), 0, 1) * 255).astype("uint8")).save(O + name + ".png")
def leuchten(l): return np.clip(l + 0.85 * weich(l, 5) * 1.6 + 0.9 * weich(l, 16) * 1.8 + 0.7 * weich(l, 42) * 1.6, 0, 1)

# Oeffnung: unregelmaessiger Stern wie gesprungenes Glas
W = np.sort(np.linspace(0, 2 * np.pi, 15)[:-1] + R.uniform(-0.12, 0.12, 14))
POLY = []
for i, w in enumerate(W):
    r = (0.66 if i % 2 == 0 else 0.4) * R.uniform(0.88, 1.1)
    POLY.append((r * np.cos(w), r * np.sin(w)))
    n = W[(i + 1) % 14] + (2 * np.pi if i == 13 else 0)
    m = (w + n) / 2  # kleiner Knick in jeder Kante
    POLY.append((R.uniform(0.47, 0.55) * np.cos(m), R.uniform(0.47, 0.55) * np.sin(m)))
def riss(d, x, y, w, l, dick, tiefe=0):  # gezackter Riss mit Aesten
    p = [(x, y)]
    n = max(3, int(l / 0.075))
    for i in range(n):
        w2 = w + R.uniform(-0.75, 0.75)
        s = l / n * R.uniform(0.7, 1.3)
        x, y = x + s * np.cos(w2), y + s * np.sin(w2)
        if max(abs(x), abs(y)) > 0.95: break
        q = p[-1]; p.append((x, y))
        b = dick * (1 - i / n) ** 0.8
        d.line(P([q, (x, y)]), fill=255, width=max(2, int(b)))
        if tiefe < 2 and R.random() < 0.42: riss(d, x, y, w + R.choice([-1, 1]) * R.uniform(0.5, 1.1), l * (1 - i / n) * 0.55, b * 0.6, tiefe + 1)

m = leer(); ImageDraw.Draw(m).polygon(P(POLY), fill=255); maske = arr(m)
# 1) innen: violetter Sturm mit Tiefe, Sterne, zur Mitte dunkel (davor steht das Tier)
r = np.hypot(xx, yy); wi = np.arctan2(yy, xx)
n1, n2 = rausch(4, 6, 3), rausch(7, 5, 8)
dreh = 0.5 + 0.5 * np.sin(wi * 3 + r * 9 + n1 * 7)
w = np.clip(0.15 + 1.1 * (n1 - 0.35) + 0.45 * dreh * n2, 0, 1) * np.clip(r / 0.42, 0.18, 1)
rgb = np.dstack([0.05 + 0.62 * w ** 1.5 + 0.35 * w ** 5, 0.015 + 0.2 * w ** 2.2 + 0.4 * w ** 6, 0.13 + 0.85 * w ** 1.1])
st = np.zeros((N, N)); 
for _ in range(90): a, b = R.integers(150, N - 150, 2); st[a, b] = R.uniform(0.5, 1)
st = np.clip(st * 1.0 + weich(st, 1.6) * 12, 0, 1); rgb += st[..., None] * 0.9
kante = np.clip(maske - weich(maske, 26), 0, 1) * 2.0  # Kanten leuchten nach innen
rgb += kante[..., None] * np.array([0.75, 0.35, 1.0])
speichern("innen", np.clip(rgb, 0, 1), maske)
# 2) rand: helle Bruchkante mit langen Rissen nach aussen
l = leer(); d = ImageDraw.Draw(l)
d.line(P(POLY + POLY[:2]), fill=255, width=13, joint="curve")
for i in range(0, len(POLY), 4):
    x, y = POLY[i]; riss(d, x, y, np.arctan2(y, x), 0.5, 11)
for i in range(2, len(POLY), 8):
    x, y = POLY[i]; riss(d, x, y, np.arctan2(y, x), 0.4, 7)
a = leuchten(arr(l)); a *= np.clip((1 - np.maximum(abs(xx), abs(yy))) / 0.06, 0, 1)
speichern("rand", np.ones((N, N, 3)), a)
# 3) riss: erster Sprung in der Luft, von der Mitte aus
l = leer(); d = ImageDraw.Draw(l)
for w0 in (0.35, 1.5, 2.75, 3.7, 4.9, 5.7): riss(d, 0, 0, w0 + R.uniform(-0.15, 0.15), R.uniform(0.6, 0.95), 17)
a = leuchten(arr(l)); a *= np.clip((1 - np.maximum(abs(xx), abs(yy))) / 0.06, 0, 1)
speichern("riss", np.ones((N, N, 3)), a)
# 4) splitter: Kranz aus durchsichtigen Glasstuecken fuer den Ausbruch
fl, ka = np.zeros((N, N)), leer(); d = ImageDraw.Draw(ka)
for i in range(46):
    w0 = R.uniform(0, 2 * np.pi); r0 = R.uniform(0.3, 0.82); L = R.uniform(0.07, 0.26) * (0.5 + r0); B = L * R.uniform(0.22, 0.42)
    c, s = np.cos(w0), np.sin(w0)
    pk = [(r0 - L * 0.5, 0), (r0 + R.uniform(-0.1, 0.1) * L, B), (r0 + L * 0.6, R.uniform(-0.2, 0.2) * B), (r0 + R.uniform(-0.2, 0.2) * L, -B * R.uniform(0.6, 1))]
    q = [(np.clip(a * c - b * s, -0.96, 0.96), np.clip(a * s + b * c, -0.96, 0.96)) for a, b in pk]
    f = leer(); ImageDraw.Draw(f).polygon(P(q), fill=255); fl = np.maximum(fl, arr(f) * R.uniform(0.22, 0.6))
    d.line(P(q + q[:1]), fill=int(R.uniform(150, 255)), width=5); d.line(P([q[0], q[2]]), fill=110, width=3)
for i in range(60):  # feine Strahlen
    w0 = R.uniform(0, 2 * np.pi); r0 = R.uniform(0.2, 0.5); r1 = r0 + R.uniform(0.15, 0.45)
    d.line(P([(r0 * np.cos(w0), r0 * np.sin(w0)), (r1 * np.cos(w0), r1 * np.sin(w0))]), fill=int(R.uniform(60, 160)), width=3)
a = np.clip(fl + arr(ka) + 0.8 * weich(arr(ka), 7), 0, 1) * np.clip((1 - r) / 0.08, 0, 1)
speichern("splitter", np.ones((N, N, 3)), a)
# Vorschau auf dunklem und hellem Grund
def ueber(g, name, farbe, plus=False):
    b = np.asarray(Image.open(O + name + ".png"), float) / 255; f = b[..., :3] * farbe
    return np.clip(g + f * b[..., 3:] * 1.6, 0, 1) if plus else g * (1 - b[..., 3:]) + f * b[..., 3:]
h = np.ones((N, N, 3)) * [0.12, 0.2, 0.36]; v = [0.72, 0.36, 1]
z = [ueber(h, "riss", v, True), ueber(ueber(h, "innen", [1, 1, 1]), "rand", v, True), ueber(h, "splitter", v, True)]
Image.fromarray((np.hstack(z) * 255).astype("uint8")).resize((1800, 600)).save("szenen/dimensionsbruch_vorschau.jpg", quality=85)
