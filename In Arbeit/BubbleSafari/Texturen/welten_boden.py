"""Bubble Safari: durchgehender Boden von z 520 bis 6620 (Pilzwald, Sumpf, Wueste, Schnee, Kristall), 1 Pixel = 0.5 Einheiten.
Jede Welt hat 3-5 eigene Abschnitte, Weltgrenzen loesen sich weich ineinander auf. Wasser weicht den vorhandenen Pflanzen aus (belegung.txt aus Studio).
Ausgabe welten_boden/b_<z/100>.png (je 100 lang) + wiese_boden/boden_6.png (Ende der Wiese, blendet in den Pilzwald). Vorher wiese_boden.py laufen lassen."""
import numpy as np
from PIL import Image
Z0, Z1, W = 520, 6620, 200
L = (Z1 - Z0) * 2
R = np.random.default_rng(9)
X = (np.arange(W) + .5) / 2 - 50; Z = Z0 + (np.arange(L) + .5) / 2
xx, zz = np.meshgrid(X, Z)
def c(h): return np.array([int(h[k:k + 2], 16) for k in (0, 2, 4)], float)
def pal(s): return np.array([c(k) for k in s.split()])
def glatt(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rausch(gr, seed):
    r = np.random.default_rng(seed); n = gr * 2
    g = r.uniform(-1, 1, (int(L / n) + 3, int(W / n) + 3))
    a, b = np.arange(L) / n, np.arange(W) / n
    i, j = a.astype(int), b.astype(int); u, v = a - i, b - j
    u, v = (u * u * (3 - 2 * u))[:, None], (v * v * (3 - 2 * v))[None, :]
    G = lambda p, q: g[np.ix_(i + p, j + q)]
    return (G(0, 0) * (1 - v) + G(0, 1) * v) * (1 - u) + (G(1, 0) * (1 - v) + G(1, 1) * v) * u
korn = R.uniform(-1, 1, (L, W))
grob = np.repeat(np.repeat(R.uniform(-1, 1, (L // 2, W // 2)), 2, 0), 2, 1)
n34, n13, n5, n4 = rausch(34, 1), rausch(13, 2), rausch(5, 3), rausch(4, 4)
warp = rausch(12, 5) * 22 + n5 * 5                       # verschiebt alle Abschnittsgrenzen
zw = zz + warp
def ab(a, b): return (zw >= a) & (zw < b)
def ton(p, h=None):
    h = (n34 * .8 + n13 * .5 + n5 * .25 + grob * .13) if h is None else h
    return p[np.clip(np.floor((h + .85) / 1.7 * len(p)), 0, len(p) - 1).astype(int)]
def zellen(gr, seed, verzerr=0):                          # unregelmaessige Zellen: Randabstand, Zellwert, Lage zur Mitte
    px, pz = xx + rausch(7, seed + 50) * verzerr, zz + rausch(7, seed + 51) * verzerr
    r = np.random.default_rng(seed); H = r.uniform(0, 1, (int((Z1 - Z0) / gr) + 8, int(100 / gr) + 8, 3))
    gi, gj = np.floor((pz - Z0) / gr).astype(int) + 3, np.floor((px + 50) / gr).astype(int) + 3
    d1 = np.full((L, W), 1e9); d2 = d1.copy(); w = np.zeros((L, W)); lage = np.zeros((L, W))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            h = H[np.clip(gi + a, 0, H.shape[0] - 1), np.clip(gj + b, 0, H.shape[1] - 1)]
            cx, cz = (gj + b - 3 + .15 + .7 * h[..., 0]) * gr - 50, (gi + a - 3 + .15 + .7 * h[..., 1]) * gr + Z0
            d = np.hypot(px - cx, pz - cz); m = d < d1
            d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1); w = np.where(m, h[..., 2], w)
            lage = np.where(m, (px - cx) * .6 + (pz - cz) * .8, lage)
    return d2 - d1, w, lage
def wegx(z):                                              # laeuft exakt aus der Wiese weiter
    x = 13 * np.sin(z / 41 + .4) + 5 * np.sin(z / 17)
    for m, amp, br in ((842, -26, 34), (2920, -8, 40)): x = x + amp * np.exp(-((z - m) / br) ** 2)
    for a, b in ((1560, 2060), (3000, 3340), (5600, 5980)): t = glatt(a - 60, a, z) * (1 - glatt(b, b + 60, z)); x = x * (1 - t) + 9 * np.sin(z / 62) * t
    return x
def linie(f): fx = f(Z); return np.abs(xx - fx[:, None]) / np.sqrt(1 + np.gradient(fx, Z)[:, None] ** 2)
dw = linie(wegx); wx = wegx(Z)[:, None]
rand = n5 * 1.3 + grob * .5
# ---- Belegung ----
bel, fl = open("Texturen/welten_boden/belegung.txt").read().split("\n")
occ = np.zeros((L, W), bool)
for k, h in enumerate(bel.split(",")):
    v = int(h, 16); i = (600 - Z0) * 2 + k * 8
    for b in range(25):
        if v >> b & 1: occ[i + 4, b * 8 + 4] = True
def abstand(o, n=24):                                     # Abstand in Einheiten bis hoechstens n/2
    g = np.where(o, 0., n * n)
    for ax in (1, 0):
        h = g.copy()
        for k in range(1, n + 1):
            a, b = [slice(None)] * 2, [slice(None)] * 2; a[ax], b[ax] = slice(k, None), slice(None, -k); a, b = tuple(a), tuple(b)
            h[a] = np.minimum(h[a], g[b] + k * k); h[b] = np.minimum(h[b], g[a] + k * k)
        g = h
    return np.sqrt(g) / 2
docc = abstand(occ) - 3.1 + rausch(6, 61) * 1.1 + n5 * .5            # runde, unregelmaessige Inseln
flach = [(q[0], *map(int, q[1:])) for q in (s.split(",") for s in fl.split(";"))]
bild = np.zeros((L, W, 3))
def male(m, farbe, st=1.0):
    f = farbe if isinstance(farbe, np.ndarray) else c(farbe)
    f = f[m] if f.ndim == 3 else f
    bild[m] = bild[m] * (1 - st) + f * st
def feld(discs, wob=2.2):
    f = np.full((L, W), -1e9)
    for x, z, r in discs: 
        a, b = max(0, int((z - r - 40 - Z0) * 2)), min(L, int((z + r + 40 - Z0) * 2))
        if b > a: f[a:b] = np.maximum(f[a:b], r - np.hypot(xx[a:b] - x, zz[a:b] - z))
    return f + rausch(8, 60) * wob + n5 * .7
def wasser(f, farben, ufer=None, ufb=3.0, glanz="ffffff"):  # farben: Rand, flach, mittel, tief
    if ufer is not None:
        m = (f > -ufb) & (f <= 0); male(m, ton(ufer, n4 * .8 + grob * .4))
    p = pal(farben)
    for k, t in enumerate((0, 1, 2.6, 4.6)): male(f > t, p[k])
    lg = rausch(9, 41) * .6 + np.sin(f * 1.7 + rausch(11, 42) * 5) * .5
    male((f > 1.6) & (lg > .78), glanz, .75)
def punkte(mask, n, seed, fn):                            # zufaellige Stellen in einer Maske
    r = np.random.default_rng(seed); ii, jj = np.nonzero(mask)
    if len(ii):
        for q in r.integers(0, len(ii), n): fn(ii[q], jj[q], r)
def scheibe(i, j, r, fn):
    a, b, e, f = max(0, i - r), min(L, i + r + 1), max(0, j - r), min(W, j + r + 1)
    y, x = np.mgrid[a:b, e:f]; d = np.hypot(y - i, x - j); fn(np.s_[a:b, e:f], d, y - i, x - j)
def kappe(farbe, r):                                       # Pilzhut von oben
    def f(i, j, rr):
        def g(s, d, y, x):
            b = bild[s]; f1 = c(farbe)
            b[(d <= r + .8)] = f1 * .55; b[d <= r - .3] = f1; b[(d <= r - .3) & (x + y < -r * .55)] = np.minimum(255, f1 * 1.18)
            for dy, dx in ((0, 0), (-.55, .3), (.45, -.5), (.35, .55), (-.4, -.55)): b[np.hypot(y - dy * r, x - dx * r) < max(.8, r * .2)] = c("fff4e2")
        scheibe(i, j, int(r + 2), g)
    return f
def px(z, x): return int((z - Z0) * 2), int((x + 50) * 2)
def erdweg(m, p, saum, breite=4.6):
    male(m & (dw + rand < breite + 1), saum, .55); q = m & (dw + rand < breite)
    male(q, ton(pal(p), n4 * .7 + grob * .5)); return q
PILZWASSER = []

# ================= PILZWALD 600-1400 =================
def pilzwald():
    male(np.ones((L, W), bool), ton(pal("245a48 2c6a52 357a5c 42905f 58a56c")))
    male((n13 + n5 * .5 > .75), "6d5a3a", .45)             # Laub
    male((korn > .985) & (n34 > -.2), "d98a3c"); male(korn < -.988, "8fe0a8")
    # 3: leuchtendes Pilzgeflecht
    dunkel = ab(1130, 1500); male(dunkel, ton(pal("2a2458 342c6a 40367e 4e4292")))
    ad = np.minimum(np.abs(rausch(15, 70) + n5 * .12), np.abs(rausch(11, 71) + n5 * .1))
    male(dunkel & (ad < .085), "2f7fb0", .7); male(dunkel & (ad < .04), "4fe3f0")
    punkte(dunkel, 260, 72, lambda i, j, r: scheibe(i, j, 3, lambda s, d, y, x: (bild[s].__setitem__(d <= 2.6, c("3a9cc8")), bild[s].__setitem__(d <= 1.5, c("b4fbff")))))
    # Weg: Erde bis 900, dann Pilzhuete als Trittsteine
    erdweg(~dunkel & (zw < 900), "7a5434 8a603c 9a6e46 aa7c52", "3f5a34")
    # Bach laeuft aus der Wiese in den Teich
    bx = lambda z: (37 + 3.5 * np.sin(z / 13)) * (1 - glatt(735, 830, z)) + 16 * glatt(735, 830, z)
    f = np.where(zz < 830, 5.2 + 1.6 * np.sin(zz / 29) - linie(bx) - n5, -1e9)
    f = np.maximum(f, feld([(14, 842, 23), (20, 862, 14), (4, 826, 12)] + [(x, z, w / 2 + 1.5) for k, x, z, w, _ in flach if k == "W" and z < 1130]))
    PILZWASSER.append(f)
    wasser(f, "7fe6e4 3cc3d2 1f9dbb 147a9e", pal("4f8f62 6aa870 86bd7c"), 2.6)
    punkte((f > 3) & (zz > 640), 26, 73, lambda i, j, r: scheibe(i, j, 4, lambda s, d, y, x: (bild[s].__setitem__((d <= 3.6) & ~((np.abs(y) < x)), c("3f9f58")), bild[s].__setitem__(d <= 1.2, c("ff9fd0")))))
    # 2: Hexenringe
    r0 = np.random.default_rng(74)
    for z in range(905, 1130, 34):
        x, r = r0.uniform(-20, 20), r0.uniform(8, 13)
        d = np.hypot(xx - x, zz - z) + n5 * .8; male((d < r - 1.5) & (f < -2), "7cc47a", .55); male((np.abs(d - r) < 1.4) & (f < -2), "1d4a3c", .6)
        for q in range(int(r * 2.1)):
            w = q / int(r * 2.1) * 6.283; i, j = px(z + np.sin(w) * r, x + np.cos(w) * r)
            kappe(["e8443c", "e8443c", "f0a040", "a45be0"][r0.integers(0, 4)], r0.uniform(1.6, 2.6))(i, j, r0)
    for z in np.arange(904, 1140, 8.2):
        i, j = px(z, wegx(np.array([z]))[0]); kappe(["e8443c", "a45be0", "e8443c", "f08a3c"][int(z) % 4], r0.uniform(5.6, 7.4))(i, j, r0)
    punkte(dunkel & (zw < 1420), 46, 75, lambda i, j, r: kappe(["45d8ea", "9a6cf0", "e86cc8"][r.integers(0, 3)], r.uniform(2, 4.4))(i, j, r))

# ================= SUMPF 1400-2400 =================
def sumpf():
    male(np.ones((L, W), bool), ton(pal("4e5c2a 5c6c31 6c7d3a 7e9045 93a453")))
    male(n13 - n5 * .5 > .5, ton(pal("5c4a2b 6b5733 7b653d"), n4), .8)
    male(korn > .985, "b9c768"); male(korn < -.985, "3c4520")
    trocken = zw > 2270
    # 3: versunkener Tempel
    gz, gx = np.floor(zz / 6.5), np.floor((xx + 3.25 * (np.floor(zz / 6.5) % 2)) / 6.5)
    fz, fx = zz / 6.5 - gz, (xx + 3.25 * (gz % 2)) / 6.5 - gx
    zf = np.modf(np.sin(gz * 12.98 + gx * 78.23) * 43758.5)[0] % 1
    tempel = ab(2045, 2272) & (np.abs(xx) < 34 + n13 * 14) & (zf + n13 * .55 > .22)
    fuge = (np.minimum(fz, 1 - fz) < .07) | (np.minimum(fx, 1 - fx) < .07)
    st = pal("8b9080 989c8a a5a894 7f8874")[(zf * 3.99).astype(int)]
    male(tempel, "47522c"); male(tempel & ~fuge, st)
    male(tempel & ~fuge & ((fz < .16) | (fx < .16)), "c0c2ab", .6); male(tempel & ~fuge & (n4 + n5 * .5 > .5), "6b8a45", .7)
    d = np.hypot(xx, zz - 2160); w = np.arctan2(zz - 2160, xx)
    heil = n4 * .7 + korn * .25 > -.72
    for r1, r2, f1, f2, k in ((0, 5, "f0c548", "f0c548", 1), (5, 11, "2f8f86", "e9dcae", 16), (11, 13, "f0c548", "d9a732", 40), (13, 21, "7d4f86", "3aa79a", 12), (21, 23.5, "f0c548", "8c5a28", 60)):
        m = (d >= r1) & (d < r2) & heil; male(m, "5a5f4a"); s = (np.floor((w / 6.2832 + .5) * k) % 2 == 0)
        innen = (d >= r1 + .5) if r1 else (d >= 0); male(m & innen & s, f1); male(m & innen & ~s, f2)
    # Wasser: Tuempel, dann weiter See
    see = glatt(1610, 1690, zw) * (1 - glatt(1985, 2060, zw))
    f = (rausch(20, 80) + n13 * .35) * 13 - 6.5 + see * 11
    f = np.maximum(f, feld([(x, z, w / 2) for k, x, z, w, _ in flach if k == "W" and 1400 < z < 2400]))
    f = np.where((zw < 1400) | trocken, -9, f); f = np.where(np.hypot(xx, zz - 2160) < 26, -9, f)
    f = np.where((zz > 2045) & (zz < 2272), np.minimum(f, np.abs(xx) - 22 + n5 * 2), f)
    wasser(f, "a3b45e 6f9a62 4d8262 3a6c5c", pal("55482a 66552f 776438"), 2.0, "9fce9a")
    male((f > 1.5) & (rausch(6, 81) + korn * .55 > .55), "8fc84a"); male((f > 1.5) & (rausch(6, 81) + korn * .5 > .85), "b6e062")
    def blatt(i, j, r):
        q, bl = r.uniform(3, 5.2), r.random() < .4
        def g(s, d, y, x):
            b = bild[s]; m = (d <= q) & ~((np.abs(y) < x * .5)); b[m] = c("4f9a3e"); b[m & (d <= q - 1.2)] = c("68b84c")
            if bl: b[d <= 1.8] = c("ff8fc4"); b[d <= .8] = c("ffe27a")
        scheibe(i, j, 6, g)
    punkte((f > 3) & (dw > 7), 170, 82, blatt)
    # 2: Holzsteg
    steg = (zz > 1545 + n5 * 2) & (zz < 2060) & (dw < 4.6)
    schatten = (zz > 1545) & (zz < 2060) & (np.abs(xx - wx - 1.4) < 4.8); male(schatten & (f > 0), "24473f", .6)
    k = np.floor(zz / 2.5); fb = pal("8a5e36 9a6a3e aa7848 7c5230 b48452")[((np.sin(k * 91.7) * 9999) % 5).astype(int)]
    fehlt = (np.sin(k * 37.1) * 777) % 1 < .045
    male(steg & ~fehlt, fb); male(steg & ~fehlt & (zz / 2.5 - k < .2), "4b321d"); male(steg & ~fehlt & (korn > .86), "6b472a"); male(steg & (np.abs(dw - 3.6) < .3) & ~fehlt, "5a3d24")
    erdweg((zz <= 1547), "5e4a2b 6c5633 7a633c 88704a", "46522a", 4.2)
    # 4: trockener, rissiger Schlamm
    e, w2, _ = zellen(9, 83, 2)
    male(trocken, ton(pal("8a6b40 9a7a4b a98957 b89862")) * (.93 + .14 * w2[..., None])); male(trocken & (e < .8), "5e4528"); male(trocken & (e >= .8) & (e < 1.5), "c8aa74", .5)

# ================= WUESTE 2400-3600 =================
def wueste():
    male(np.ones((L, W), bool), ton(pal("cf9f58 d8aa64 dfb571 e6c181 edcd92")))
    male(korn > .985, "f6e2b4"); male(korn < -.985, "a97b42")
    e, w2, _ = zellen(9, 83, 2); m = zw < 2560                # gleiche Risse wie im Sumpfende
    male(m & (e < .7), "a87c48"); male(m & (e >= .7) & (e < 1.4), "efd3a0", .5)
    # 2: Duenenwellen mit Fussspuren
    wel = np.sin((zz * .9 + xx * .35 + n34 * 16 + n13 * 7) / 1.9); st = glatt(2600, 2660, zw) * (1 - glatt(2850, 2890, zw)) + glatt(3560, 3500, zw) * 0
    male((st > .5) & (wel > .35), "c8964f", .75); male((st > .5) & (wel < -.55), "f6dca6", .8)
    for k, z in enumerate(np.arange(2600, 2860, 5)):
        i, j = px(z, wegx(np.array([z]))[0] + (1.6 if k % 2 else -1.6)); bild[i:i + 4, j:j + 3] = c("a87c42"); bild[i + 4:i + 6, j:j + 3] = c("b88a4e")
    # 5: rote Felsschichten
    rot = ab(3345, 3700); h = (n34 * .75 + n13 * .22 + zz / 42 + xx / 160) * 4
    male(rot, pal("b4532f c4643a d17a4a dd935e c86e42")[np.floor(h).astype(int) % 5]); male(rot & (h % 1 < .13), "86361f"); male(rot & (h % 1 > .86), "eeb482", .7)
    # 4: alte Strasse mit Sonnenscheiben
    str_ = (zz > 2985 + n5 * 5) & (zz < 3365 + n5 * 6); dv = 1.0 * (n13 + n5 * .4 < .62)
    v = (xx - wx) / 5; gz = np.floor(zz / 5); gx = np.floor(v); fz, fx = zz / 5 - gz, v - gx
    zf = np.modf(np.sin(gz * 12.98 + gx * 78.23) * 43758.5)[0] % 1; m = str_ & (dw < 10) & (dv > 0)
    male(str_ & (dw < 12.5) & (dv > 0), "a5783f"); fu = (np.minimum(fz, 1 - fz) < .08) | (np.minimum(fx, 1 - fx) < .08)
    male(m & ~fu, pal("d9b679 cfa968 e2c48b c79f5e")[(zf * 3.99).astype(int)]); male(m & ~fu & ((fz < .18) | (fx < .18)), "f0d8a4", .7)
    b = str_ & (dv > 0) & (dw >= 10) & (dw < 12.2); z4 = (np.floor(zz / 2) % 4).astype(int); male(b, pal("2f9c98 e8b83c c8502e e8b83c")[z4])
    for z in (3050, 3130, 3210, 3290):
        x = wegx(np.array([float(z)]))[0]; d = np.hypot(xx - x, zz - z); w = np.arctan2(zz - z, xx - x); ok = n4 + korn * .3 > -.85
        male((d < 13) & ok, "8f6434"); male((d < 12.3) & ok, "2f9c98"); male((d < 10.6 - 3.4 * np.abs(((w / 6.2832 * 12) % 1) - .5) * 2) & ok, "f2c23e"); male((d < 5.6) & ok, "c8502e"); male((d < 4.6) & ok, "f7d766")
    # 1+3: Oasen
    disc = [(x, z, w / 2 + 2) for k, x, z, w, _ in flach if k == "W" and 2400 < z < 3600] + [(4, 2918, 19), (-12, 2932, 13), (18, 2905, 10)]
    f0 = feld(disc, 3); g = f0 + n13 * 4
    male(g > -13, ton(pal("a8b65a b6bf66"), n4), .75); male(g > -10, ton(pal("4f9f3c 5fb246 74c454 8ad464")))
    gm = (g > -10) & (f0 < -3)
    for fr in ("ff7fb4", "ffffff", "ffd84a"): punkte(gm, 150, sum(map(ord, fr)), lambda i, j, r: scheibe(i, j, 1, lambda s, d, y, x: (bild[s].__setitem__(d <= 1, c(fr)), bild[s].__setitem__(d < .5, c("ffb02e")))))
    wasser(np.minimum(f0, docc - 1), "9df2e6 52dcd6 2bbfd0 1a9fc2", pal("d2b276 dfc48a ead6a2"), 2.8)

# ================= SCHNEE 3600-5000 =================
def schnee():
    male(np.ones((L, W), bool), ton(pal("bccfe6 cadaee d7e4f3 e2ecf7 ecf3fa")))
    male(korn > .985, "ffffff"); male(korn < -.985, "a3bcdc")
    # 1: Fels und gefrorenes Gras schauen durch
    m = (zw < 3830) & (n13 + n5 * .6 + grob * .2 > .12 + glatt(3640, 3830, zw) * .7)
    male(m, ton(pal("6f7f78 7d8d80 8c9b88 9fae98"), n4 + grob * .3)); male(m & (n4 > .45), "8a6a55", .7); male(m & (korn > .9), "c9d8d4")
    # 2: Windwellen, Schlittenspur, Pfoten
    wel = np.sin((zz * .55 + xx * .8 + n34 * 20 + n13 * 8) / 2.6); w = ab(3830, 4140)
    male(w & (wel > .55), "a9c2e0", .7); male(w & (wel < -.7), "f8fbff")
    s = (zz > 3780) & (zz < 4180); male(s & (np.abs(dw - 2.6) < .8), "8fadd2"); male(s & (np.abs(dw - 2.6) < .35), "7296c2")
    def pfote(i, j):
        if 4 < i < L - 6 and 3 < j < W - 5: bild[i:i + 3, j:j + 3] = c("8aa9d0"); bild[i + 4, j:j + 3:2] = c("8aa9d0"); bild[i + 3, j - 1:j + 4:4] = c("8aa9d0")
    for k, z in enumerate(np.arange(3800, 4170, 5.5)): pfote(*px(z, 17 * np.sin(z / 33) + (1.5 if k % 2 else -1.5) + 4))
    # 4: Steinpfad + gefrorener Bach
    e, w2, _ = zellen(4.6, 90, .6); p = ab(4490, 4770) & (dw + rand < 6.2); male(p, "93a6bf"); male(p & (e > .7), pal("7c8798 8a95a6 99a4b4 a9b3c1")[(w2 * 3.99).astype(int)]); male(p & (e > .7) & (n4 + n5 > .45), "e8f0f9")
    fb = 5.5 - linie(lambda z: 34 * np.sin((z - 4500) / 48)) + n5 * 1.2; fb = np.where(ab(4500, 4760), fb, -9)
    # 3: grosser zugefrorener See
    f = np.maximum(feld([(0, 4210, 40), (6, 4270, 46), (-8, 4335, 44), (4, 4400, 40)] + [(x, z, max(5, w / 2)) for k, x, z, w, _ in flach if k == "E" and w > 0], 5), fb)
    f = np.minimum(f, docc - 1.2 + n5 * .6)
    male((f > -2.6) & (f <= 0), "f7fbff"); male((f > -1) & (f <= 0), "9fbddd")
    for t, h in ((0, "b5e4f5"), (1.2, "8ed0ec"), (4, "6dbce2"), (9, "57a9d6")): male(f > t + n5 * (t > 2) * 2, h)
    e1, _, _ = zellen(24, 91, 5); e2, _, _ = zellen(10, 92, 3)
    male((f > .5) & (e2 < .55) & (n13 > .05), "a9e0f5"); male((f > .5) & (e1 < .8), "e6f9ff"); male((f > .5) & (e1 >= .8) & (e1 < 1.5), "4a98c8", .6)
    male((f > 1) & (n13 + n5 * .5 + grob * .2 > .85), "e8f2fb"); punkte(f > 4, 260, 93, lambda i, j, r: scheibe(i, j, 2, lambda s, d, y, x: bild[s].__setitem__((d <= 1.9) & (d > .9), c("c4ecfa"))))
    # 5: Gletscher mit Spalten
    gl = ab(4775, 5100); e, w2, lage = zellen(15, 94, 3)
    male(gl, pal("7fb6e4 93c4ec a8d2f2 bfe0f8 8cb2ea")[(w2 * 4.99).astype(int)]); male(gl & (lage > 2.2), "d8eefc", .5)
    male(gl & (e < 3) , "e9f6ff"); male(gl & (e < 1.7), "3f7fc4"); male(gl & (e < .9), "244f9a")

# ================= KRISTALLHOEHLE 5000-6620 =================
def kristall():
    male(np.ones((L, W), bool), ton(pal("2b2654 352f66 403978 4c448a 5b529c")))
    male(korn > .988, "9fe8f4"); male(korn < -.985, "1d1940"); male((korn > .975) & (korn < .981), "d79cf2")
    # 1: Felsplatten mit Leuchtfugen
    e, w2, lage = zellen(13, 100, 3); m = zw < 5310
    male(m, pal("3a336e 443c80 4f4690 5b52a0")[(w2 * 3.99).astype(int)]); male(m & (lage > 2.6), "7369b8", .4); male(m & (e < 1.7), "221d4a")
    male(m & (e < .8) & (n13 > -.1), "3fd4e8"); male(m & (e >= .8) & (e < 1.7) & (n13 > -.1), "2a6fa0", .7)
    # 2: leuchtender Hoehlenfluss
    f = np.where(ab(5290, 5630), 6.5 + 2 * np.sin(zz / 23) - linie(lambda z: 22 * np.sin((z - 5300) / 36)) - n5, -9)
    f = np.maximum(f, feld([(0, 5470, 25), (-12, 5490, 16), (14, 5450, 14)])); f = np.where((zz > 5270) & (zz < 5650), np.minimum(f, docc - 1), -9)
    male((f > -6) & (f <= 0), "2f5fa0", .45); wasser(f, "a8fff6 4cecec 1fc0dc 1690c4", pal("4a4a9c 5a5cb4"), 2.2)
    punkte(ab(5300, 5620) & (f < -4), 120, 101, lambda i, j, r: scheibe(i, j, 2, lambda s, d, y, x: (bild[s].__setitem__(d <= 2, c("2f86b8")), bild[s].__setitem__(d <= 1, c("9af6ff")))))
    # 3: Mine mit Gleisen
    mine = ab(5625, 5970); male(mine, ton(pal("4a3f62 574a70 64567e 72628c")))
    male(mine & (korn > .93), "8a7aa4"); male(mine & (korn < -.95), "33294a")
    def gleis(fx, a, b):
        d = linie(fx); g = (zz > a) & (zz < b); male(g & (d + rand * .5 < 7), ton(pal("5e5048 6c5c50 7a695a"), korn * .8)); q = zz % 3.6
        male(g & (d < 5.2) & (q < 1.6), "7a4e2c"); male(g & (d < 5.2) & (q < .5), "a06a3c"); male(g & (np.abs(d - 3.2) < .85), "3a3a4a"); male(g & (np.abs(d - 3.2) < .5), "c4cede")
    gleis(lambda z: wegx(z) + 24 * glatt(5700, 5800, z) * (1 - glatt(5860, 5950, z)), 5690, 5955); gleis(wegx, 5640, 5985)
    def erz(i, j, r):
        q = r.uniform(1.4, 2.8); h = ["f5c33b", "f5c33b", "5fe0f0", "e070e8"][r.integers(0, 4)]
        scheibe(i, j, 4, lambda s, d, y, x: (bild[s].__setitem__(np.abs(y) + np.abs(x) <= q + 1, c("2c2342")), bild[s].__setitem__(np.abs(y) + np.abs(x) <= q, c(h)), bild[s].__setitem__((np.abs(y) + np.abs(x) <= q) & (y + x < -.5), np.minimum(255, c(h) * 1.2 + 20))))
    punkte(mine & (dw > 9), 170, 102, erz)
    # 4: Kristallmosaik
    e, w2, lage = zellen(8, 103, 1.5); m = ab(5970, 6290); p = pal("6a3fc0 8a4fd8 b45fe0 e070d0 4f6fe0 3fa0e8 48d0e8")
    k = np.clip(w2 * .55 + (rausch(26, 104) + 1) * .28, 0, .999); fa = p[(k * 7).astype(int)]
    male(m, fa); male(m & (lage < -1), fa * .74); male(m & (lage > 1.8), np.minimum(255, fa * 1.2 + 18)); male(m & (e < 1.1), "2a1f5c"); male(m & (e >= 1.1) & (e < 1.6) & (lage > 0), "f0e4ff", .8)
    # 5: Drachenhort: Muenzen, Edelsteine, Runenkreis
    hort = zw > 6285; dicht = glatt(6285, 6420, zw) * .3 + n34 * .35 + n13 * .55 + n5 * .15
    male(hort & (dicht > .35), ton(pal("a87420 c08a28 d49e34"), n4 + grob * .4), .9)
    def muenze(i, j, r):
        scheibe(i, j, 3, lambda s, d, y, x: (bild[s].__setitem__(d <= 2.9, c("8f5c14")), bild[s].__setitem__(d <= 2.3, c("f2bd32")), bild[s].__setitem__((d <= 2.3) & (y + x < -1), c("ffe47c")), bild[s].__setitem__(d < .8, c("c98a1e"))))
    punkte(hort & (dicht > .3), 3600, 105, muenze); punkte(hort, 420, 106, muenze); punkte(hort & (dicht > .1), 130, 107, erz)
    d = np.hypot(xx, zz - 6500); w = (np.arctan2(zz - 6500, xx) / 6.2832 + .5)
    male(d < 27, ton(pal("241d4c 2c2458 352c66"))); male((np.abs(d - 26) < 1.2) | (np.abs(d - 19) < .7), "3fe0f0"); male((np.abs(d - 26) < .4), "d8ffff")
    q = (w * 16) % 1; k = np.floor(w * 16); y = (d - 19.8) / 5
    ru = (np.abs(q - .5) < .07) | ((np.abs(y - .25 - (k % 3) * .22) < .09) & (np.abs(q - .5) < .24)) | ((k % 2 == 0) & (np.abs(q - .3 - y * .4) < .06))
    male((d > 20.4) & (d < 24.4) & ru, "8ff6ff")
    stern = 17 - 9.5 * np.abs(((w * 8) % 1) - .5) * 2; male(d < stern, "7a4fd8"); male((d < stern) & (((w * 8) % 1) < .5), "a878f0"); male(d < 5, "3fe0f0"); male(d < 3, "e8ffff")

lagen = []
for fn, von in ((pilzwald, 0), (sumpf, 1400), (wueste, 2400), (schnee, 3600), (kristall, 5000)):
    bild = np.zeros((L, W, 3)); fn(); lagen.append((von, bild)); print(fn.__name__, flush=True)
# ---- Weltgrenzen weich aufloesen (grobe Flecken, +-30) ----
gr = rausch(9, 200) * 20 + n4 * 7 + grob * 2
bild = lagen[0][1]
for von, b in lagen[1:]: m = zz + gr > von; bild[m] = b[m]
bild = np.clip(bild, 0, 255).astype(np.uint8)
# Ende der Wiese (z 520-600): Wiese -> Pilzwald; ganz am Rand ist alles Pilzwald
w6 = np.asarray(Image.open("Texturen/wiese_boden/boden_6_wiese.png").convert("RGB").resize((200, 200), Image.NEAREST)).copy()
m = (zz[:160] + np.clip(gr[:160], -22, 22) > 572) ; w6[40:][m] = bild[:160][m]
Image.fromarray(w6).resize((1000, 1000), Image.NEAREST).save("Texturen/wiese_boden/boden_6.png")
for z in range(600, Z1, 100):
    s = bild[(z - Z0) * 2:(min(z + 100, Z1) - Z0) * 2]
    Image.fromarray(s).resize((600, s.shape[0] * 3), Image.NEAREST).save(f"Texturen/welten_boden/b_{z // 100:02d}.png", optimize=True)
for k, (a, b) in enumerate(((520, 1400), (1400, 2400), (2400, 3600), (3600, 5000), (5000, 6620))):
    Image.fromarray(np.rot90(bild[(a - Z0) * 2:(b - Z0) * 2])).save(f"Texturen/welten_boden/uebersicht_{k + 1}.png")
# Wasser im Pilzwald (z 600..1140, 4er-Raster, Bit = Spalte): dort nimmt WeltenBoden.lua Pflanzen weg
f = PILZWASSER[0][160:160 + 540 * 2]; z = []
for i in range(0, f.shape[0], 8): z.append("%x" % sum(1 << b for b in range(25) if (f[i:i + 8, b * 8:b * 8 + 8] > -1).mean() > .4))
open("Texturen/welten_boden/pilzwasser.txt", "w").write(",".join(z))
