"""Bubble Safari: gemalter Boden der Welten 7-12, Welt-z 6620..12620, hier z = Welt-z - 6620. Werkzeuge aus welten_boden.py, 1 Pixel = 0.5 Einheiten.
Anfang = gespiegeltes Ende der Kristallhoehle, blendet in den Vulkan. Ausgabe neue_welten/b_NN.png (je 200 lang), boden_*.png (Uebersicht), nass.txt (Lava/Wasser im 4er-Raster, dort keine Deko)."""
import os
import numpy as np
from PIL import Image
ORT = os.path.dirname(os.path.abspath(__file__)); AUS = os.path.join(ORT, "neue_welten"); os.makedirs(AUS, exist_ok=True)
src = open(os.path.join(ORT, "welten_boden.py"), encoding="utf8").read().replace("Z0, Z1, W = 520, 6620, 200", "Z0, Z1, W = 0, 6000, 200")
a, b = src.index("# ---- Belegung ----"), src.index("bild = np.zeros((L, W, 3))\ndef male")
exec(compile(src[:a] + src[b:src.index("PILZWASSER = []")], "welten_boden", "exec"))
def wegx(z):
    return 12 * np.sin(z / 47 + 1.1) + 5 * np.sin(z / 19)
dw = linie(wegx); wx = wegx(Z)[:, None]; NASS = np.zeros((L, W), bool)
class Teil:                                                                   # malt nur z a..b; danach wird mit der naechsten Welt gemischt
    pass
def nass(f, wo=0):
    global NASS_T; NASS_T |= f > wo
def risse(gr, seed, breit, glut, kern, wo, verz=4):
    e, w, l = zellen(gr, seed, verz); g = n34 + n13 * .3 > wo
    male((e < breit * 2.4) & g, glut, .4); male((e < breit) & g, glut); male((e < breit * .45) & g, kern)
def platten(gr, seed, p, fuge, breit, verz=3):
    e, w, l = zellen(gr, seed, verz); q = pal(p); male(np.ones((L, W), bool), q[np.clip((w * len(q)).astype(int), 0, len(q) - 1)])
    male(l > gr * .22, np.clip(bild * 1.13, 0, 255)); male(l < -gr * .26, bild * .86); male(korn > .97, np.clip(bild * 1.2, 0, 255)); male(korn < -.97, bild * .75); male(e < breit, fuge); return e, w
def pflaster(gr, versatz, p, fuge, m, dick=.07):
    gz = np.floor(zz / gr); u = (xx + versatz * gr * (gz % 2)) / gr; gx = np.floor(u); fz, fx = zz / gr - gz, u - gx
    zf = np.modf(np.abs(np.sin(gz * 12.98 + gx * 78.23)) * 43758.5)[0]; q = pal(p); fu = (np.minimum(fz, 1 - fz) < dick) | (np.minimum(fx, 1 - fx) < dick)
    male(m, fuge); male(m & ~fu, q[(zf * len(q) * .999).astype(int)]); male(m & ~fu & ((fz < dick * 2.2) | (fx < dick * 2.2)), np.clip(bild * 1.16, 0, 255)); return zf, fu
def kreise(orte, ringe, heil=-.8, strahl=None):                               # runde Zeichen im Boden
    for zm, gr_ in orte:
        i, j = max(0, int((zm - 40) * 2)), min(L, int((zm + 40) * 2)); q = np.s_[i:j]; x = wegx(np.array([float(zm)]))[0] * .5
        d = np.hypot(xx[q] - x, zz[q] - zm) / gr_; w = np.arctan2(zz[q] - zm, xx[q] - x) / 6.2832 + .5; ok = n4[q] + korn[q] * .3 > heil; b = bild[q]
        for r1, r2, f, k in ringe:
            m = (d >= r1) & (d < r2) & ok
            if k: m &= (w * k) % 1 < .5
            b[m] = c(f)
        if strahl: r, tief, n, f = strahl; b[(d < r - tief * np.abs(((w * n) % 1) - .5) * 2) & ok] = c(f)
def zeichen(m, n, seed, zeilen, farbe, gr=2):
    def g(i, j, r):
        for a, z in enumerate(reversed(zeilen)):
            for b, k in enumerate(z):
                if k == "x" and i + (a + 1) * gr < L and j + (b + 1) * gr < W: bild[i + a * gr:i + (a + 1) * gr, j + b * gr:j + (b + 1) * gr] = c(farbe)
    punkte(m, n, seed, g)
def bereich(a, b): return (zw >= a) & (zw < b)
KN = ["xx....xx", "xxxxxxxx", "xx....xx"]
def fluss(fn, br): return br - linie(fn) - n5 * 1.1

# ===== 7 Vulkan =====
def vulkan():
    platten(9, 11, "2e2830 3a323c 463c48 332b35", "17131a", .9)
    risse(17, 12, 1.0, "ff5a14", "ffd24a", .12)
    v = glatt(430, 540, zw)
    f = fluss(lambda z: 30 * np.sin(z / 58 + 2.2), 8.5) * v - 9 * (1 - v); f = np.maximum(f, fluss(lambda z: -27 + 9 * np.sin(z / 33), 6) - 16 * (1 - v)); f = np.maximum(f, feld([(28, 300, 11), (-30, 170, 9), (-24, 620, 17), (26, 760, 18), (-20, 880, 15)], 3))
    f = np.minimum(f, dw - 4.5 - n5); f = f - 16 * glatt(840, 950, zz); nass(f)
    male((f > -3.4) & (f <= 0), ton(pal("1d181f 2a222a"), n4)); male((f > -1.2) & (f <= 0), "a82a0c")
    for t, h in ((0, "e8480e"), (1.1, "ff7a18"), (3, "ffa42a"), (5.4, "ffcc4a")): male(f > t + n5 * (t > 1), h)
    e, _, _ = zellen(6, 13, 4); male((f > 1.6) & (e < .7), "ffe98a"); male((f > 2.4) & (rausch(6, 14) > .55), "8a2408")
    m = (dw + rand < 4.2); male(m & (f < 0), ton(pal("4a424c 564c58 635866"), n4 * .7 + grob * .5)); male((np.abs(dw + rand - 4.3) < .5) & (f < 0), "17131a")
    zeichen((f < -4) & (dw > 7), 26, 15, KN, "d8c4a4")
# ===== 8 Gruselwald =====
def grusel():
    male(np.ones((L, W), bool), ton(pal("2a2632 332c38 3a3a30 45482e 525a34"))); male(korn > .985, "7a8a48"); male(korn < -.985, "1a1622")
    v = glatt(1440, 1560, zw)
    erdweg(zz > -1, "3a2a2c 463436 523f3e 5e4a46", "221a24", 5.2)
    f = np.maximum((rausch(15, 21) + n13 * .4) * 9 - 6.2, feld([(wegx(np.array([float(z)]))[0], z, 7) for z in (1090, 1210, 1330, 1620, 1790)], 3)); nass(f)
    wasser(f, "3c5a4a 2e6a4c 34905a 4ac46a", pal("241c26 2e2430"), 1.8, "c8ffa0")
    for z in (1210, 1620):                                                    # Mond spiegelt sich in der Pfuetze
        i, j = px(z, wegx(np.array([float(z)]))[0]); scheibe(i, j, 8, lambda s, d, y, x: (bild[s].__setitem__((d < 7), c("d8ff9a")), bild[s].__setitem__((d < 7) & (np.floor(y / 2) % 4 == 3), c("4ac46a"))))
    r0 = np.random.default_rng(22)                                            # Graeber mit Erdhuegel
    for z in range(1010, 1440, 23):
        for sx in (-1, 1):
            if r0.random() < .75:
                x = sx * r0.uniform(20, 40); q = (np.abs(xx - x) < 3 + n5 * .4) & (np.abs(zz - z) < 6 + n5 * .6); male(q, "1c1620"); q = (np.abs(xx - x) < 2.4) & (np.abs(zz - z) < 5.4); male(q, ton(pal("4a3634 5a443e"), n4)); male((np.abs(xx - x) < .5) & (np.abs(zz - z) < 3.4), "8c8494"); male((np.abs(xx - x) < 1.6) & (np.abs(zz - z - 1.4) < .5), "8c8494")
    m = v > .5; k_ = np.floor((xx + n13 * 9 + 12 * np.sin(zz / 37)) / 5); f_ = (xx + n13 * 9 + 12 * np.sin(zz / 37)) / 5 - k_
    male(m & (f_ < .13) & (dw > 6) & (f < -1), "17101a"); male(m & (f_ > .13) & (f_ < .4) & (dw > 6) & (f < -1), "4a3a40", .7)   # Riesenwurzeln
    punkte(m & (f < -2) & (dw > 6.5), 300, 23, lambda i, j, r: scheibe(i, j, 5, lambda s, d, y, x: (bild[s].__setitem__(d <= 4, bild[s][d <= 4] * .6 + c("3fd048") * .4), bild[s].__setitem__(d <= 2.6, c("1c6a30")), bild[s].__setitem__(d <= 2, c("6cf060")), bild[s].__setitem__(d <= .8, c("eaffd0")))))
    for z in (1690, 1880): kreise([(z, .8)], ((17, 18.4, "6ef03c", 0), (12.5, 13.3, "6ef03c", 0), (13.6, 16.4, "6ef03c", 11), (0, 3, "6ef03c", 0)), -.5)
    zeichen((f < -3) & (dw > 7), 40, 24, KN, "b8b0a4")
# ===== 9 Gewitter =====
def gewitter():
    e, w = platten(8, 31, "36425f 414e6e 4c5a7c 2e3854", "1a2138", .8)
    male(n13 + n5 * .5 > .7, ton(pal("3c5a4a 4a6e54"), n4), .8)
    f = (rausch(14, 32) + n13 * .4) * 10 - 5; f = np.minimum(f, 6); nass(f, 3.5)
    male(f > 0, "4a74b4", .65); male(f > 1.4, "5f96dc", .7); male((f > .8) & (np.sin(zz * 1.1 + n5 * 3) > .9), "cfe6ff"); male((f > 2) & (rausch(5, 33) > .6), "ffe45a", .7)
    v = glatt(2430, 2550, zw); m = (v > .3 + n13 * .25) & (dw < 17 + n13 * 5)
    pflaster(6, .5, "4c5878 5a6688 424d6b 667396", "1a2138", m)
    male(m & (np.abs(dw - 9) < .7), "ffc828"); s_ = np.abs(((zz / 5) % 2) - 1) * 4 - 2; male(m & (np.abs(dw - 12.2 + s_ * .5) < .55), "ffe45a")
    for t in range(2030, 2960, 46):                                           # Blitznarben im Boden
        r = np.random.default_rng(t); x, z, a = r.uniform(-34, 34), float(t), r.uniform(0, 6.28)
        for k in range(26):
            a += r.uniform(-.8, .8); x += np.cos(a) * 1.0; z += np.sin(a) * 1.0
            scheibe(*px(z, np.clip(x, -47, 47)), 3, lambda s, d, y, x_: (bild[s].__setitem__(d <= 2.4, bild[s][d <= 2.4] * .4 + c("e09a10") * .6), bild[s].__setitem__(d <= 1, c("fff2a0"))))
    kreise([(2620, 1), (2740, .8), (2870, 1)], ((0, 22, "222a4a", 0), (20.6, 22, "ffc828", 0), (15, 15.8, "ffe45a", 0), (16.4, 20, "ffc828", 18)), -.7)
    for z in (2620, 2740, 2870): x = wegx(np.array([float(z)]))[0] * .5; i, j = px(z - 9, x - 6); Z_ = np.zeros((L, W), bool); Z_[i, j] = True; zeichen(Z_, 1, 1, ["..xxx.", ".xxx..", ".xxxx.", "xxxxx.", "..xxx.", "..xx..", ".xx...", ".x...."], "ffe45a", 4)
# ===== 10 Tiefsee =====
def tiefsee():
    male(np.ones((L, W), bool), ton(pal("5a7c84 6a8c8e 7c9c98 90aca0 a4bcaa"))); male(np.sin((zz * .8 + xx * .3 + n34 * 12 + n13 * 8) / 1.6) > .78, "527480", .55)
    male(np.abs(np.sin(xx * .19 + n34 * 5) + np.sin(zz * .19 + n13 * 5)) < .11, "d4f4ec", .5)                # Lichtnetz
    male(korn > .985, "e0f0dc"); male(korn < -.985, "3a5c68")
    v = glatt(3430, 3550, zw); male(v + n13 * .25 > .6, bild * np.array([.5, .62, .78]))
    f = np.where(zz > 3400, fluss(lambda z: 24 * np.sin(z / 61), 7) * v - 9 * (1 - v), -9); f = f - 14 * glatt(3830, 3935, zz); nass(f)
    male((f > -2) & (f <= 0), "0e2c44"); wasser(f, "0c3a5c 0a5c86 0a8cb4 1fd0dc", None, 0, "c8ffff")
    m = (dw < 8 + n13 * 4) & (v > .4 + n5 * .2) & (f < -1); pflaster(5, .5, "2c6a80 377a90 235a72 448a9c", "0c2c44", m); male(m & (np.abs(dw - 6.4) < .5), "2ee6e0")
    def kor(i, j, r):
        g = r.uniform(4, 8); h = [("5a1040", "ff4fa0"), ("0a4a5a", "2ee6e0"), ("3a1470", "a85cff"), ("6a1c14", "ff7a4a")][r.integers(4)]
        def q(s, d, y, x): t = np.arctan2(y, x); k = np.abs(np.sin(t * 3.5 + g)) * .5 + .5; bild[s][d <= g * k + 1] = c(h[0]); bild[s][d <= g * k] = c(h[1]); bild[s][d <= g * .25] = c("fff0fa")
        scheibe(i, j, 10, q)
    punkte((f < -3) & (dw > 9), 330, 42, kor)
    def stern(i, j, r):
        h = c(["ff6a3c", "ffd23c"][r.integers(2)]); g = 5
        def q(s, d, y, x): k = np.abs(((np.arctan2(y, x) / 6.2832 * 5) % 1) - .5) * 2; bild[s][d <= 1.6 + (g - 1.6) * (1 - k)] = h
        scheibe(i, j, 6, q)
    punkte((f < -3) & (dw > 5), 60, 43, stern)
    kreise([(3620, .9), (3790, 1)], ((0, 20, "0e2c4e", 0), (18.6, 20, "2ee6e0", 0), (13, 18, "1f7a94", 10), (12, 13, "2ee6e0", 0), (0, 5, "7cf6ff", 0)), -.6, (12, 6, 8, "38b0c4"))
# ===== 11 Ruinen =====
def ruinen():
    male(np.ones((L, W), bool), ton(pal("b8682c c67838 d2884a dc985a e4a86a"))); male(korn > .985, "f4c88c"); male(korn < -.985, "8a481c"); male(np.sin((zz * .7 + xx * .5 + n34 * 14 + n13 * 7) / 1.9) > .7, "b4642c", .5)
    v = glatt(4430, 4560, zw); st = dw < 8 + n13 * 3; zf, fu = pflaster(5, .5, "a86030 b87038 985428 c47c42", "5a2c14", st & (n13 + n5 * .4 < .7)); male(st & fu & (n34 > .3), "ffb52a")
    m = v + n13 * .3 > .55; zf, fu = pflaster(9, 0, "8c4a26 9c562c a86234 7c4022", "3a180c", m & (n34 * .5 + n13 * .6 < .55), .05)
    male(m & ~fu & (zf > .86) & (n34 * .5 + n13 * .6 < .55), "c8862a"); d = np.abs(zz % 9 - 4.5) + np.abs(xx % 9 - 4.5); male(m & (zf > .86) & (d < 2.6) & (n34 * .5 + n13 * .6 < .55), "ffd24a")
    male(m & (rausch(18, 51) + n13 * .5 > .75), "1e0c08"); male(m & (rausch(18, 51) + n13 * .5 > .75) & (rausch(18, 51) + n13 * .5 < .8), "e85a10")
    kreise([(4060, .7), (4180, .6), (4300, .8), (4420, .6), (4640, 1), (4790, 1), (4910, .8)], ((0, 22, "7c3f20", 0), (20.6, 22, "ffb52a", 0), (19.4, 20.2, "ffe27a", 0), (14.4, 15.4, "ffb52a", 0), (15.8, 19, "ffc83c", 15)), -.75, (13, 6, 10, "ffc83c"))
    for z in (4060, 4180, 4300, 4420, 4640, 4790, 4910): kreise([(z, .7)], ((0, 5, "7c3f20", 0), (0, 3.6, "fff0a8", 0)))
    zeichen((dw > 10), 34, 52, KN, "e8d4b0")
# ===== 12 Void =====
def void():
    zf, fu = pflaster(8, 0, "231a36 2d2244 1c1430 382a54", "0c0716", np.ones((L, W), bool), .05); g = n34 * .6 + n13 * .5
    male(fu & (g > .05), "7a22d0"); male(fu & (g > .3), "c87cff"); male((zf > .93) & ~fu, "5a1ea8"); d = np.maximum(np.abs(zz % 8 - 4), np.abs(xx % 8 - 4)); male((zf > .93) & (np.abs(d - 2) < .5), "d89aff")
    v = glatt(5420, 5600, zw) * 1.2; loch = np.abs(xx) * .018 + zf * .75 + n34 * .35 < v * .98 - .12; loch &= (dw > 6) & (zz < 5960)
    male(loch, ton(pal("07030f 0e0620 1c0c3c 34146a"), n34 * .6 + n13 * .7)); male(loch & (korn > .982), "ffffff"); male(loch & (korn < -.987), "d08aff")
    r1 = np.roll(loch, 2, 0) & ~loch | np.roll(loch, -2, 0) & ~loch | np.roll(loch, 2, 1) & ~loch | np.roll(loch, -2, 1) & ~loch; male(r1, "a02cff")
    nass(np.where(loch, 1., -1.)); risse(26, 62, .8, "a02cff", "f4dcff", .1)
    kreise([(5130, .9), (5330, 1), (5560, 1), (5740, .9), (5900, 1.1)], ((0, 21, "100820", 0), (19.4, 21, "a02cff", 0), (19.9, 20.5, "f0c8ff", 0), (14, 15, "a02cff", 0), (15.6, 18.8, "c87cff", 13), (0, 6, "a02cff", 0), (0, 4.6, "05020c", 0)), -.8)

lagen = []; nk = []
for fn, von in ((vulkan, 0), (grusel, 1000), (gewitter, 2000), (tiefsee, 3000), (ruinen, 4000), (void, 5000)):
    bild = np.zeros((L, W, 3)); NASS_T = np.zeros((L, W), bool); fn(); lagen.append((von, bild)); NASS |= NASS_T & (zz >= von) & (zz < von + 1000); print(fn.__name__, flush=True)
gr = rausch(9, 200) * 20 + n4 * 7 + grob * 2; bild = lagen[0][1]
for von, b in lagen[1:]: a = np.round(np.clip((zz + gr - von) / 80 + .5, 0, 1) * 6)[..., None] / 6; bild = bild * (1 - a) + b * a
bild = np.clip(bild, 0, 255)
alt = np.concatenate([np.asarray(Image.open(f"{ORT}/welten_boden/b_{k}.png").convert("RGB"))[::3, ::3] for k in (65, 66)]).astype(float)[-120:][::-1]
a = np.round(np.clip((zz[:120] + gr[:120] * .5 - 30) / 30 + .5, 0, 1) * 6)[..., None] / 6; a[:4] = 0; a[-4:] = 1; bild[:120] = alt * (1 - a) + bild[:120] * a; NASS[:80] = False
bild = bild.astype(np.uint8)
for k in range(30): Image.fromarray(bild[k * 400:k * 400 + 400]).resize((500, 1000), Image.NEAREST).save(f"{AUS}/b_{k:02d}.png", optimize=True)
for w in range(2): Image.fromarray(np.concatenate([np.rot90(bild[(w * 3 + k) * 2000:(w * 3 + k + 1) * 2000]) for k in range(3)])).save(f"{AUS}/boden_{w + 1}.png")
open(f"{AUS}/nass.txt", "w").write(",".join("%x" % sum(1 << b for b in range(25) if NASS[i:i + 8, b * 8:b * 8 + 8].mean() > .3) for i in range(0, L, 8)))
