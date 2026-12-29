"""Quadratisches Spiel-Symbol / Profilbild aus vorschaubild.png + figur.png (rund beschneidbar). Version 3: wie Version 2, Figur ganz nah. Aufruf: python symbol3.py"""
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
N = 1080
glatt = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
yy, xx = np.mgrid[0:N, 0:N] + 0.5
fl = lambda im: np.asarray(im, np.float32) / 255
def wuchs(m, r):  # Maske um r Bildpunkte wachsen lassen (rund, weich)
    g = m
    while r > 0: s = min(r, 6); g = g.filter(ImageFilter.GaussianBlur(s * .8)).point(lambda v: 255 if v > 26 else 0); r -= s
    return g.filter(ImageFilter.GaussianBlur(1.3))
src = Image.open("vorschaubild.png").convert("RGB")
BX, BY, R = 722, 304, 290   # Blase
# Hintergrund: Landschaft aus dem Vorschaubild, Figur/Blase/Strahlen herausgerechnet (Luecken aus der Umgebung gefuellt)
q = np.asarray(src, np.float32)[:, :941] / 255; weg = Image.fromarray(((np.asarray(Image.open("figur.png").split()[3]) > 8) * 255).astype(np.uint8)); z = ImageDraw.Draw(weg)
z.polygon([(560, 330), (640, 250), (800, 225), (1000, 225), (1000, 600), (780, 590), (640, 560), (560, 540)], fill=255)
gut = 1 - (fl(wuchs(weg, 22))[:, :941] > .02).astype(np.float32)
h = np.arange(941)[:, None, None] / 941; g = glatt(.66, .80, h)  # Luecken: oben heller Himmel, unten Wiesengruen
fuell = (np.array((.16, .58, 1)) * (1 - h / .7).clip(0, 1) + np.array((.55, .88, 1)) * (h / .7).clip(0, 1)) * (1 - g) + np.array((.42, .82, .16)) * g
weich = fl(Image.fromarray((gut * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(16))); weich = (glatt(.5, 1, weich) * gut)[..., None]
voll = q * weich + fuell * (1 - weich)
bild = fl(Image.fromarray((voll * 255).astype(np.uint8)).resize((N, N), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3.5)))
w = np.arctan2(yy - BY, xx - BX); st = (glatt(-.15, .15, np.sin(w * 14)) * .13 * (1 - glatt(500, 800, np.hypot(xx - BX, yy - BY))))[..., None]; bild = bild * (1 - st) + st
def drauf(bild, farbe, maske): m = maske[..., None] if maske.ndim == 2 else maske; return bild * (1 - m) + farbe * m
# Blase: Leuchten aussen, innen lila -> gold
r = np.hypot(xx - BX, yy - BY) / R
bild = drauf(bild, np.array((1, .75, 1)), np.exp(-np.clip(r - 1, 0, 9) * 9) * .75 * (r > 1))
bunt = np.stack([.62 + .38 * np.cos(w + 3.2 * r + p) for p in (.2, 2.4, 4.3)], -1) * np.array((1, .9, 1.05))
mi = np.array((1, .97, .72)); k = glatt(.05, .8, r)[..., None]; innen = np.clip(mi * (1 - k) + bunt * k, 0, 1)
bild = drauf(bild, innen, (1 - glatt(.985, 1, r)) * .93)
stern = (glatt(.2, .6, np.sin(w * 11 + .4)) * (1 - glatt(.3, 1, r)) * .35); bild = drauf(bild, 1.0, stern)
# Tier: schwarze Flaeche aus dem Vorschaubild
a = np.asarray(src).astype(int); h = a.max(2) < 62; h[:, :1022] = 0; h[782:] = 0; h[:128] = 0; h[:200, 1255:1420] = 0
t = Image.fromarray((h * 255).astype(np.uint8))
assert h[480, 1410]; mark = t.copy(); ImageDraw.floodfill(mark, (1410, 480), 128); t = Image.fromarray(((np.asarray(mark) == 128) * 255).astype(np.uint8))
s = .665; box = (1022, 128, 1672, 790); g = (int((box[2] - box[0]) * s), int((box[3] - box[1]) * s)); X, Y = BX - g[0] // 2 - 2, BY - g[1] // 2 - 16
def setze(im, gr, x, y): e = Image.new(im.mode, (N, N)); e.paste(im.resize(gr, Image.LANCZOS), (x, y)); return e
tm = setze(t.crop(box).filter(ImageFilter.GaussianBlur(2.2)), g, X, Y).point(lambda v: min(255, max(0, int((v - 90) * 3.4))))
# Fragezeichen neu und groesser
loch = Image.new("L", (N, N)); ImageDraw.Draw(loch).rectangle((X + int(215 * s), Y + int(320 * s), X + int(365 * s), Y + int(505 * s)), fill=255)
tm = Image.fromarray(np.maximum(np.asarray(tm), np.asarray(loch)))
bild = drauf(bild, 1.0, fl(wuchs(tm, 9))); bild = drauf(bild, np.array((.02, .01, .05)), fl(tm))
import glob, os
from PIL import ImageFont
schrift = ImageFont.truetype(glob.glob(os.environ["LOCALAPPDATA"] + "/Roblox/Versions/*/content/fonts/FredokaOne-Regular.ttf")[0], 200)
fm = Image.new("L", (N, N)); ImageDraw.Draw(fm).text((X + 288 * s, Y + 405 * s), "?", font=schrift, fill=255, anchor="mm", stroke_width=3); bild = drauf(bild, 1.0, fl(fm))
# Blasenrand und Glanz
farbe = np.stack([.72 + .28 * np.cos(2 * w + p) for p in (.4, 2.5, 4.6)], -1)
bild = drauf(bild, farbe, glatt(.80, 1, r) ** 1.5 * .8 * (r < 1)); bild = drauf(bild, 1.0, np.exp(-((r - .985) / .02) ** 2))
bogen = lambda mi, br, ra, di, x: np.exp(-(np.abs(np.angle(np.exp(1j * (w - np.radians(mi))))) / np.radians(br)) ** 4 - ((r - ra) / di) ** 2) * x
bild = drauf(bild, 1.0, np.clip(bogen(-140, 19, .87, .036, 1) + bogen(-111, 4, .87, .03, 1) + bogen(40, 15, .90, .016, .8), 0, 1))
for x, y, k in ((262, 330, 50), (140, 425, 28), (372, 190, 26)):  # kleine Blasen
    e = np.hypot(xx - x, yy - y) / k; ww = np.arctan2(yy - y, xx - x)
    bild = drauf(bild, np.stack([.75 + .25 * np.cos(2 * ww + p) for p in (.4, 2.5, 4.6)], -1), glatt(.3, 1, e) * (e < 1) * .8); bild = drauf(bild, 1.0, np.clip(np.exp(-((e - .95) / .07) ** 2) + np.exp(-(np.hypot(xx - x + k * .4, yy - y + k * .4) / (k * .2)) ** 2), 0, 1))
# Figur: drehen, setzen, sauberer weisser Rand
fig = Image.open("figur.png").convert("RGBA"); p = np.asarray(fig).copy(); e = p[540:590, 95:140]; gn = e[..., 1].astype(int) > np.maximum(e[..., 0], e[..., 2]).astype(int) + 8; e[gn, :3] = 255; rand = np.asarray(fig.split()[3].filter(ImageFilter.MinFilter(9))) < 200; pi = p[..., :3].astype(int); p[rand & (pi.mean(2) > 150) & (pi.max(2) - pi.min(2) < 45), :3] = 255; fig = Image.fromarray(p)  # gruener Rest unter dem Arm
S = 1.78; KX, KY, W = 290, 640, 15; c, si = np.cos(np.radians(W)) / S, np.sin(np.radians(W)) / S
fig = Image.merge("RGBA", (*Image.composite(fig.convert("RGB"), Image.new("RGB", fig.size, "white"), fig.split()[3]).split(), fig.split()[3]))
fig = fig.transform((N, N), Image.AFFINE, (c, si, 262 - c * KX - si * KY, -si, c, 430 + si * KX - c * KY), Image.BICUBIC); fig = Image.merge('RGBA', (*fig.convert('RGB').filter(ImageFilter.UnsharpMask(2.2, 90, 2)).split(), fig.split()[3]))
fm = fig.split()[3]; bild = drauf(bild, 0.0, fl(wuchs(fm, 6).filter(ImageFilter.GaussianBlur(16))) * .45); bild = drauf(bild, 1.0, fl(wuchs(fm, 5))); bild = drauf(bild, fl(fig.convert("RGB")), fl(fm))
o = Image.fromarray((np.clip(bild, 0, 1) * 255).astype(np.uint8)); o.save("symbol3.png")
vs = Image.new("RGB", (1560, 640), (18, 18, 18)); x = 30
for g in (580, 300, 160, 80, 48):
    m = Image.new("L", (g * 4, g * 4)); ImageDraw.Draw(m).ellipse((0, 0, g * 4, g * 4), fill=255); vs.paste(o.resize((g, g), Image.LANCZOS), (x, 320 - g // 2), m.resize((g, g), Image.LANCZOS)); x += g + 40
vs.save("symbol3_vorschau.png")
