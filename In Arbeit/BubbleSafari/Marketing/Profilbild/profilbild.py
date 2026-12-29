"""TikTok-Profilbild: Fuchs (vor Blau aufgenommen) in einer Seifenblase. Aufruf im Ordner: python profilbild.py"""
import numpy as np
from PIL import Image, ImageFilter
N = 1080; R = 512; M = N / 2
glatt = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
yy, xx = np.mgrid[0:N, 0:N] + 0.5
dx, dy = (xx - M) / R, (yy - M) / R; r = np.hypot(dx, dy); w = np.arctan2(dy, dx)
# Hintergrund: Regenbogen hinter dem Kopf, weich und etwas heller
h = Image.open("hintergrund.jpg").convert("RGB").crop((560, 130, 1360, 930)).resize((N, N), Image.LANCZOS).filter(ImageFilter.GaussianBlur(7))
bild = np.asarray(h, np.float32) / 255; bild = bild * 0.82 + 0.18
# Fuchs freistellen
f = np.asarray(Image.open("fuchs-blau.jpg").convert("RGB"), np.float32) / 255
k = f[..., 2] - np.maximum(f[..., 0], f[..., 1])
a = 1 - glatt(0.35, 0.8, k)
a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255
blau = (a > 0.02) & (a < 0.98); f = f.copy(); f[..., 2] = np.where(blau, np.minimum(f[..., 2], np.maximum(f[..., 0], f[..., 1])), f[..., 2])
s = 1.0; kx, ky = 990, 555  # Punkt im Foto, der in die Mitte kommt
box = (kx - M / s, ky - M / s, kx + M / s, ky + M / s)
def holen(x, art):
    p = np.pad(x, ((300, 300), (0, 0)) + ((0, 0),) * (x.ndim - 2), mode="edge")
    b = (box[0], box[1] + 300, box[2], box[3] + 300)
    return np.asarray(Image.fromarray((p * 255).astype(np.uint8)).resize((N, N), art, box=b), np.float32) / 255
ff, fa = holen(f, Image.BICUBIC), holen(a, Image.BICUBIC)[..., None]
sch = np.asarray(Image.fromarray((fa[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(22)), np.float32)[..., None] / 255
bild = bild * (1 - 0.35 * sch); bild = bild * (1 - fa) + ff * fa
# Seifenblase: schillernder Rand, Glanzlichter
farbe = np.stack([0.72 + 0.28 * np.cos(2 * w + p) for p in (0.4, 2.5, 4.6)], -1)
rand = (glatt(0.80, 1.0, r) ** 1.6 * 0.75)[..., None]; bild = bild * (1 - rand) + farbe * rand
linie = np.exp(-((r - 0.975) / 0.012) ** 2)[..., None] * 0.9; bild = bild * (1 - linie) + linie
def bogen(mitte, breite, radius, dick, st):
    d = np.angle(np.exp(1j * (w - np.radians(mitte)))); return np.exp(-(np.abs(d) / np.radians(breite)) ** 4 - ((r - radius) / dick) ** 2) * st
gl = np.clip(bogen(-140, 21, 0.86, 0.030, 1) + bogen(-108, 4, 0.86, 0.026, 0.95) + bogen(42, 16, 0.89, 0.016, 0.7), 0, 1)[..., None]
bild = bild * (1 - gl) + gl
# ausserhalb der Blase (bei TikTok abgeschnitten): Himmelblau
aus = glatt(0.995, 1.003, r)[..., None]; himmel = np.array((0.42, 0.80, 1.0)) ; bild = bild * (1 - aus) + himmel * aus
o = Image.fromarray((np.clip(bild, 0, 1) * 255).astype(np.uint8)); o.save("profilbild.png")
# Vorschau, wie TikTok es zeigt
v = Image.new("RGB", (1560, 640), (18, 18, 18)); x = 30
for g in (580, 300, 160, 80, 48):
    m = Image.new("L", (g * 4, g * 4), 0); from PIL import ImageDraw; ImageDraw.Draw(m).ellipse((0, 0, g * 4, g * 4), fill=255)
    v.paste(o.resize((g, g), Image.LANCZOS), (x, 320 - g // 2), m.resize((g, g), Image.LANCZOS)); x += g + 40
v.save("vorschau.png")
