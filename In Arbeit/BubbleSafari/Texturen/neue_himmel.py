"""Bubble Safari: Himmel der Welten 7-12 im Pixelstil. Je Welt: _s (Seite, laengs nahtlos, 3x benutzt), _v (vorn, mit Besonderheit), _o (oben), _u (unten). Raender passen zusammen."""
import os, sys, numpy as np
from PIL import Image
AUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neue_welten"); N = 256
def c(h): return np.array([int(h[k:k + 2], 16) for k in (0, 2, 4)], float)
yy, xx = np.mgrid[0:N, 0:N].astype(float)
def rausch(nx, ny, seed):                                                     # laengs periodisch
    r = np.random.default_rng(seed); g = r.uniform(-1, 1, (ny + 2, nx)); a, b = yy / N * ny, xx / N * nx; i, j = a.astype(int), b.astype(int); u, v = a - i, b - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (g[i, j] * (1 - v) + g[i, (j + 1) % nx] * v) * (1 - u) + (g[i + 1, j] * (1 - v) + g[i + 1, (j + 1) % nx] * v) * u
korn = np.random.default_rng(5).uniform(-1, 1, (N, N))
def verlauf(farben, seed, wob=.05):                                           # Zeile 0 = oben .. Horizont bei 128 .. unten
    p = [c(h) for h in farben.split()]; t = np.clip(yy / 150, 0, 1) + rausch(8, 9, seed) * wob * np.clip(yy / 40, 0, 1) + korn * .012
    return np.array(p)[np.clip((t * len(p)).astype(int), 0, len(p) - 1)]
def wolken(b, seed, farben, wo, dichte):                                      # Wolkenbaender, unten hell
    f = rausch(5, 11, seed) * .9 + rausch(13, 26, seed + 1) * .5 + rausch(32, 50, seed + 2) * .22; f = f - np.abs(yy - wo) / 62 + dichte - np.clip(1 - yy / 26, 0, 1) * 2
    for k, h in enumerate(farben.split()): b[f > k * .2] = c(h)
    return f
def sterne(b, n, seed, farben):
    r = np.random.default_rng(seed)
    for _ in range(n): x, y = r.integers(0, N), r.integers(0, 150); b[y, x] = c(farben.split()[r.integers(len(farben.split()))])
def scheibe(b, x, y, r, f): b[np.hypot(xx - x, yy - y) < r] = c(f)
def zickzack(b, x, y, seed, l=70):
    r = np.random.default_rng(seed); dx = 0
    for t in range(l):
        if t % 7 == 0: dx = r.uniform(-1.6, 1.6)
        x += dx; i = int(y + t)
        if i < N and 3 < x < N - 4: b[i, int(x) - 2:int(x) + 3] = b[i, int(x) - 2:int(x) + 3] * .4 + c("ffc83c") * .6; b[i, int(x):int(x) + 2] = c("fffbe0")
def vulkan(b, v):
    wolken(b, 11, "5a1a1e 7a2220 a83a20", 70, .1); wolken(b, 14, "3a1218 581a1c", 112, -.05)
def grusel(b, v):
    sterne(b, 60, 3, "b8a0d8 8affa0"); 
    if v:
        for r, f in ((40, "3a2a5c"), (34, "4c5a58"), (28, "7ab850"), (25, "c8ff7a"), (22, "e2ffa0")): scheibe(b, 128, 72, r, f)
        for x, y, r in ((120, 64, 5), (138, 80, 6), (132, 60, 3), (116, 82, 3)): scheibe(b, x, y, r, "b4ec68")
    wolken(b, 21, "2e1c4a 42286a 583888", 98, -.12)
def gewitter(b, v):
    wolken(b, 31, "1e2a4e 2c3c68 42568a 5c72a8", 62, .3); [zickzack(b, x, 66, 40 + x) for x in ((60, 190) if v else (120,))]; wolken(b, 34, "18223e 243258 36487a", 56, .05)
def tiefsee(b, v):
    t = np.sin((xx + yy * .35) / N * 6.2832 * 5) + np.sin((xx + yy * .35) / N * 6.2832 * 8 + 2) if v else np.sin(xx / N * 6.2832 * 5) + np.sin(xx / N * 6.2832 * 8 + 2)
    m = (t > .9) & (yy > 4) & (yy < 118 + 14 * rausch(9, 2, 7)); s = np.clip(1 - yy / 130, 0, 1)[..., None] * np.clip(yy / 14, 0, 1)[..., None] * .5; b[m] = (b * (1 - s) + c("8ff0f4") * s)[m]
    for x, y, r in np.random.default_rng(6).uniform((4, 30, 1), (252, 150, 3), (40, 3)): d = np.hypot(xx - x, yy - y); b[(d < r) & (d > r - 1.1)] = c("a0f0f8")
def ruinen(b, v):
    if v:
        for r, f in ((50, "e8541c"), (42, "f47a24"), (36, "ffa838"), (33, "ffc650")): scheibe(b, 128, 84, r, f)
        r = np.random.default_rng(9)
        for q in range(7):
            x, y, a = 128., 84., q * .9 + r.uniform(-.2, .2)
            for _ in range(34): a += r.uniform(-.5, .5); x += np.cos(a); y += np.sin(a); b[int(y), int(x)] = c("e06a1c")
    wolken(b, 51, "a8301c c84420 e0602a", 104, -.1); wolken(b, 55, "7a2018 98281a", 60, -.22)
def void(b, v):
    n = rausch(4, 6, 61) * .8 + rausch(11, 16, 62) * .4 - np.clip(1 - yy / 24, 0, 1) * 2
    for t, f in ((.1, "1c0a34"), (.32, "331058"), (.52, "561a8c"), (.72, "8a34c8")): b[n > t] = c(f)
    sterne(b, 420, 63, "ffffff d8b0ff ffb0f0 9ab8ff")
    if v:
        d = np.hypot(xx - 128, (yy - 78) * 1.5); t = np.arctan2((yy - 78) * 1.5, xx - 128); sp = np.sin(t * 2 + d * .16) + rausch(20, 20, 64) * .4
        for g, f in ((.0, "4a1478"), (.45, "8a2cd0"), (.8, "d868f0"), (1.02, "ffc0ff")): b[(d < 88) & (sp - d / 130 + .25 > g)] = c(f)
        d2 = np.hypot(xx - 128, yy - 78)
        for r, f in ((25, "ff9ae8"), (22.5, "fff4ff"), (20, "7a28c8"), (18, "030108")): b[d2 < r] = c(f)
def pilz(b, v):                                                              # Pilzwald: Daemmerung, Riesenpilze am Horizont
    sterne(b, 90, 71, "ffffff c8fff0 ffd8f8")
    wolken(b, 72, "5a74b0 7a88c4 a89ad4", 92, -.16)
    if v:
        for r, f in ((46, "4a7ca6"), (39, "78b4b4"), (33, "c8ecc4"), (30, "fbf6d0")): scheibe(b, 128, 66, r, f)
        for x, y, r in ((118, 58, 5), (138, 72, 7), (131, 52, 3)): scheibe(b, x, y, r, "e4e6b8")
    q = np.random.default_rng(74)
    for farbe, fuss, n, gr, punkt in (("3c7c94", 150, 9, 13, None), ("28587c", 158, 7, 19, "6fe8d0"), ("1a3a5c", 170, 5, 27, "8affdc")):
        for i in range(n):
            x0, R, h = (i + q.uniform(.1, .9)) * N / n, gr * q.uniform(.75, 1.2), gr * q.uniform(2.6, 3.8)
            if v and gr > 20 and abs(x0 - 128) < 66: h *= .55
            dx = (xx - x0 + N / 2) % N - N / 2; y0 = fuss - h
            b[(np.abs(dx) < R * .16 + np.clip(yy - fuss + 12, 0, 20) * .3) & (yy > y0) & (yy < 200)] = c(farbe)
            b[((dx / R) ** 2 + ((yy - y0) / (R * .62)) ** 2 < 1) & (yy < y0 + R * .1)] = c(farbe)
            if punkt:
                for _ in range(6): px, py = q.uniform(-.7, .7) * R, y0 - q.uniform(.08, .38) * R; b[(np.abs(dx - px) < 1.6) & (np.abs(yy - py) < 1.1)] = c(punkt)
        b[yy > fuss + 6 * np.sin(xx / N * 6.2832 * 3 + gr) - 6] = c(farbe)
    b[yy > 176] = c("123048")
def dunst(b, y0, hoehe, farbe, st):                                           # weicher Nebelstreifen in Stufen
    a = np.clip(1 - np.abs(yy - y0 + rausch(6, 9, int(y0)) * 7) / hoehe, 0, 1); a = np.floor(a * 4 + korn * .25) / 4 * st; b[:] = b * (1 - np.clip(a, 0, 1)[..., None]) + c(farbe) * np.clip(a, 0, 1)[..., None]
def berge(b, fuss, hoch, seed, farbe, kappe=None, zacken=5):                  # Bergkette, laengs nahtlos
    k = np.abs(rausch(zacken, 1, seed))[0] * hoch * 1.6 + np.abs(rausch(zacken * 3, 1, seed + 1))[0] * hoch * .45; k = np.round(k / 2) * 2; g = fuss - k
    m = yy > g; b[m] = c(farbe)
    if kappe: b[m & (yy < g + k * .34 + rausch(32, 40, seed + 2) * 5) & (k > hoch * .35)] = c(kappe)
def wiese(b, v):                                                              # heller Tag, dicke Wolken, Regenbogen, Huegel
    if v:
        d = np.hypot(xx - 128, yy - 160)
        for i, f in enumerate("ff6a6a ffa850 ffe860 78e070 58b8ff b088ff".split()): m = (d < 118 - i * 4) & (d >= 114 - i * 4); b[m] = b[m] * .35 + c(f) * .65
    q = np.random.default_rng(82)
    for i in range(7):
        x0, y0, g = (i + q.uniform(.1, .9)) * N / 7, q.uniform(50, 112), q.uniform(9, 17)
        if v and abs(x0 - 128) < 26: y0 = 40
        for f, o in (("b8dcf8", 3), ("e8f6ff", 1), ("ffffff", -1)):
            m = np.zeros((N, N), bool)
            for k, (a, r) in enumerate(((-1.5, .5), (-.7, .85), (.2, 1.1), (1.1, .75), (1.8, .45))): m |= np.hypot((xx - x0 - a * g + N / 2) % N - N / 2, yy - y0 - o + r * g * .3) < r * g
            b[m & (yy < y0 + o + g * .3)] = c(f)
    berge(b, 152, 20, 83, "7cd0a8"); berge(b, 160, 16, 86, "5cc478"); berge(b, 172, 14, 89, "44b050"); b[yy > 178] = c("3aa048")
def sumpf(b, v):                                                              # dunstiger Morgen, blasse Sonne, Mangroven
    if v:
        for r, f in ((44, "b4c888"), (36, "ccd894"), (29, "e6e8a4"), (24, "fbf8cc")): scheibe(b, 128, 74, r, f)
    wolken(b, 92, "6a9c80 84b08a", 60, -.2); q = np.random.default_rng(93)
    for farbe, fuss, n, h in (("76a07c", 142, 13, 40), ("4c7c68", 150, 9, 56), ("2c5650", 162, 6, 78)):
        for i in range(n):
            x0, H = (i + q.uniform(.1, .9)) * N / n, h * q.uniform(.7, 1.1)
            if v and h > 50 and abs(x0 - 128) < 40: H *= .5
            dx = (xx - x0 + N / 2) % N - N / 2; y0 = fuss - H; r = H * .34
            b[(np.abs(dx) < H * .035 + np.clip(yy - fuss + 10, 0, 20) * .4) & (yy > y0) & (yy < 200)] = c(farbe)
            krone = np.zeros((N, N), bool)
            for a, s in ((-.8, .55), (0, .8), (.8, .6)): krone |= ((dx - a * r) / (r * s * 1.25)) ** 2 + ((yy - y0 + s * 5) / (r * s * .6)) ** 2 < 1
            b[krone] = c(farbe); lang = np.abs(rausch(64, 1, 94 + n))[0] * H * .5
            b[(np.abs(dx) < r * 1.35) & (yy > y0 - 3) & (yy < y0 + lang) & (xx.astype(int) % 3 == 0)] = c(farbe)
        b[yy > fuss + 3 * np.sin(xx / N * 6.2832 * 4 + h)] = c(farbe); dunst(b, fuss - 4, 14, "d8dca0", .55)
    b[yy > 178] = c("2c5650")
def wueste(b, v):                                                             # Abendsonne, Pyramiden, Duenen
    if v:
        for r, f in ((52, "f8a078"), (43, "ffb87c"), (35, "ffd48c"), (30, "fff0b8")): scheibe(b, 128, 92, r, f)
    wolken(b, 102, "c87cb0 f098a0 ffc0a0", 58, -.1)
    for x0, h, f, g in ((38, 40, "c87858", "a85c50"), (74, 24, "c87858", "a85c50"), (206, 48, "c87858", "a85c50"), (238, 22, "c87858", "a85c50")) if v else ((70, 34, "c87858", "a85c50"), (190, 26, "c87858", "a85c50")):
        y = np.floor(yy / 3) * 3; m = (np.abs(xx - x0) < (y - (140 - h)) * 1.05) & (yy < 150); b[m] = c(f); b[m & (xx > x0)] = c(g)
    for i, (fuss, f) in enumerate((("142", "e89c60"), ("152", "d88450"), ("164", "c87044"))):
        w = int(fuss) + 6 * np.sin(xx / N * 6.2832 * (2 + i) + i * 2) + 3 * np.sin(xx / N * 6.2832 * (5 + i)); b[yy > w] = c(f); b[(yy > w) & (yy < w + 2)] = c("ffcc88")
    b[yy > 180] = c("c87044")
def schnee(b, v):                                                             # Polarlicht ueber Schneebergen
    sterne(b, 130, 111, "ffffff c8e8ff fff0c8")
    for k, (y0, f, g) in enumerate(((44, "2cd49c", "98ffd0"), (66, "28b4d0", "88f0ff"), (84, "8858e0", "d0a0ff"))):
        w = y0 + 11 * np.sin(xx / N * 6.2832 * 2 + k * 1.7) + 5 * np.sin(xx / N * 6.2832 * 5 + k); l = 26 + 16 * np.abs(rausch(32, 1, 113 + k))[0]; a = np.where((yy < w) & (yy > w - l), 1 - (w - yy) / l, 0)
        a = np.floor(a * 5 + korn * .2) / 5 * .85 * np.clip(yy / 12, 0, 1); b[:] = b * (1 - np.clip(a, 0, 1)[..., None]) + c(f) * np.clip(a, 0, 1)[..., None]; b[(yy < w) & (yy > w - 3)] = c(g)
    if v:
        for r, f in ((21, "4c7cb4"), (17, "a8d0ec"), (15, "f4fbff")): scheibe(b, 168, 40, r, f)
        for x, y, r in ((163, 36, 3), (172, 45, 3)): scheibe(b, x, y, r, "d4e6f4")
    berge(b, 150, 34, 116, "4c78b0", "d0e8fa", 6); berge(b, 160, 26, 122, "7ca4d4", "f0f8ff", 7); berge(b, 172, 14, 128, "b4d0ec", "ffffff", 8); b[yy > 176] = c("d4e6f6")
W = dict(wiese=("2c88f0 3c9cf8 54b0ff 74c4ff 9cd8ff c8ecff 3aa048", wiese), sumpf=("3c7470 4c8878 68a080 90b888 b8cc90 dce0a4 2c5650", sumpf), wueste=("4c50a8 7860b8 a86cb4 dc80a0 f8a080 ffc488 c87044", wueste), schnee=("0e1c4c 142a64 1e3e80 2c5a9c 4480b8 78b4d8 d4e6f6", schnee),
    pilz=("1c2660 26367a 34508e 447a9e 5aaaa8 8cdcb0 123048", pilz), vulkan=("4a1420 64181e 8a241c b83a1c e8621e ff8a2a ffa83c", vulkan), grusel=("170e2c 1f1238 2c1a4c 3c2464 4e3078 5c3a80", grusel), gewitter=("131a34 1a2444 243258 32446e 46608e 5a7aa8", gewitter),
    tiefsee=("2fa8c4 2494b8 1c7ea8 176894 12527c 0f4068", tiefsee), ruinen=("8a241a a8301a c84420 e25e26 f27e30 ffa044", ruinen), void=("07030f 0b0518 10081f 170b2c 1f0f3a", void))
for name, (farben, fn) in W.items():
    b0 = verlauf(farben, 70); p = farben.split(); bilder = {}
    for art, v in (("s", False), ("v", True)): b = b0.copy(); fn(b, v); b[:3] = c(p[0]); b[-3:] = c(p[-1]); bilder[art] = b
    o = np.zeros((N, N, 3)) + c(p[0]); 
    if name in ("void", "grusel"): r = np.random.default_rng(8); q = r.integers(4, N - 4, (260 if name == "void" else 50, 2)); o[q[:, 0], q[:, 1]] = c("e8d0ff")
    bilder["o"] = o; bilder["u"] = np.zeros((8, 8, 3)) + c(p[-1])
    for art, b in bilder.items(): Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).resize((1024, 1024) if art in "sv" else (512, 512), 0).save(f"{AUS}/h_{name}_{art}.png", optimize=True)
S = Image.new("RGB", (256 * len(W), 512))
for i, n in enumerate(W):
    for j, a in enumerate("vs"): S.paste(Image.open(f"{AUS}/h_{n}_{a}.png").resize((256, 256)), (i * 256, j * 256))
S.save(f"{AUS}/himmel.png")
