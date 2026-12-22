"""Bubble Safari: gemalte Seiten der Schlucht (3 Stufen, beide Seiten, z 0..6660), passend zu wiese_boden.py / welten_boden.py. 1 Pixel = 0.5 Einheiten.
Bild je Seite und 200 Laenge = Abwicklung von oben nach unten: Decke3, Kante3, Wand3, Decke2, Kante2, Wand2, Decke1, Kante1, Wand1 (Streifen mit 2 Rand gegen Ausbluten, ZEILEN).
Laengs ebenfalls 2 Rand: Bild = 204 x 150 Einheiten. Links (x<0) wird gespiegelt gespeichert (Betrachter sieht z nach links laufen).
Ausgabe welten_seiten/{l,r}_NN.png, ende.png (Schlucht-Ende), tropfen.txt (Farbe der haengenden Tropfen je 10 Laenge), uebersicht_*.png"""
import os
import numpy as np
from PIL import Image
AUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "welten_seiten")
LEN, HOCH = 6660, 81
L, H = LEN * 2, HOCH * 2
Z = (np.arange(L) + .5) / 2; Y = HOCH - (np.arange(H) + .5) / 2
def c(h): return np.array([int(h[k:k + 2], 16) for k in (0, 2, 4)], float)
def pal(s): return np.array([c(k) for k in s.split()])
def rausch(gz, gy, seed, h=H):
    r = np.random.default_rng(seed); nz, ny = gz * 2, gy * 2
    g = r.uniform(-1, 1, (int(h / ny) + 3, int(L / nz) + 3))
    a, b = np.arange(h) / ny, np.arange(L) / nz
    i, j = a.astype(int), b.astype(int); u, v = a - i, b - j
    u, v = (u * u * (3 - 2 * u))[:, None], (v * v * (3 - 2 * v))[None, :]
    G = lambda p, q: g[np.ix_(i + p, j + q)]
    return (G(0, 0) * (1 - v) + G(0, 1) * v) * (1 - u) + (G(1, 0) * (1 - v) + G(1, 1) * v) * u
yy = np.repeat(Y[:, None], L, 1); zz = np.repeat(Z[None], H, 0)
stufe = np.minimum(yy // 27, 2).astype(int); hl = yy - stufe * 27          # Hoehe in der Stufe 0..27
class Seite:
    def __init__(s, n):
        s.n, S = n, 100 * n
        s.R = np.random.default_rng(70 + n)
        s.bild = np.zeros((H, L, 3)); s.oben = np.zeros((3, 42, L, 3))    # Decke 36 Zeilen (Wand->Schlucht) + Kante 6 Zeilen
        s.g90, s.g30, s.g12, s.g5 = rausch(90, 30, S + 1), rausch(30, 14, S + 2), rausch(12, 7, S + 3), rausch(4, 3, S + 4)
        s.lang = rausch(55, 200, S + 5); s.korn = s.R.uniform(-1, 1, (H, L))
        s.grob = np.repeat(np.repeat(s.R.uniform(-1, 1, (H // 2, L // 2)), 2, 0), 2, 1)
        s.zw = zz + s.g30 * 16 + s.g12 * 8 + s.g5 * 4
        s.k3 = [rausch(40, 9, S + 10 + k, 42) for k in range(3)]; s.k5 = [rausch(7, 5, S + 20 + k, 42) for k in range(3)]
        s.kk = [s.R.uniform(-1, 1, (42, L)) for _ in range(3)]
    def sek(s, a, b):                                                       # Ausschnitt mit Maske, Grenzen ausgefranst
        i, j = max(0, (a - 45) * 2), min(L, (b + 45) * 2); q = (slice(None), slice(i, j))
        s.q = q; s.m = ((s.zw[q] >= a) | (a <= 0)) & ((s.zw[q] < b) | (b >= LEN)); return q
    def male(s, m, f, st=1.0):                                              # Maske im aktuellen Abschnitt
        m = m & s.m; t = s.bild[s.q]; f = c(f) if isinstance(f, str) else f
        f = f[m] if getattr(f, "ndim", 1) == 3 else f
        t[m] = t[m] * (1 - st) + f * st
    def ton(s, p, h=None):
        q = s.q; h = s.g30[q] * .7 + s.g12[q] * .5 + s.g5[q] * .3 + s.grob[q] * .15 if h is None else h
        return p[np.clip(np.floor((h + .9) / 1.8 * len(p)), 0, len(p) - 1).astype(int)]
    def schichten(s, a, b, farben, dick, welle, fuge, seed, licht=.16, fst=1.0, neig=.0):   # gewellte Erdschichten, nie gleich
        q = s.sek(a, b); r = np.random.default_rng(seed); p = pal(farben)
        v = (yy[q] + s.g90[q] * welle + s.g30[q] * welle * .45 + s.g12[q] * 1.1 + zz[q] * neig) / dick
        i = np.floor(v).astype(int); i -= i.min(); dk = r.uniform(.0, .55, i.max() + 3)
        k = np.floor(v + 40 + dk[i] * 0).astype(int); k -= k.min(); f = r.permutation(np.arange(k.max() + 3) * 7 % len(p))
        s.male(np.ones_like(s.m), p[f[k] % len(p)])
        s.male(s.g12[q] + s.grob[q] * .5 > .72, s.bild[q] * 1.09); s.male(s.g12[q] + s.grob[q] * .5 < -.75, s.bild[q] * .91)
        unten = np.vstack([k[1:] != k[:-1], np.zeros((1, k.shape[1]), bool)]); drunter = np.vstack([np.zeros((1, k.shape[1]), bool), unten[:-1]])
        s.male(drunter, np.clip(s.bild[q] * (1 + licht), 0, 255)); s.male(unten, fuge, fst)
        return k, v - np.floor(v)
    def bloecke(s, a, b, farben, hoehe, breit, fuge, seed, luecke=0.):      # Mauerwerk, je Stufe eigene Reihen
        q = s.sek(a, b); r = np.random.default_rng(seed); p = pal(farben)
        reihe = np.floor(yy[q] / hoehe).astype(int); vs = r.uniform(0, breit, 60)[reihe]
        u = (zz[q] + vs) / breit; i = np.floor(u).astype(int); T = r.uniform(0, 1, (60, i.max() + 2)); w = T[reihe, i]
        fz, fy = (u - i) * breit, yy[q] - reihe * hoehe
        s.male(s.m, p[(w * len(p)).astype(int)]); s.male(s.g5[q] + s.grob[q] * .6 > .8, s.bild[q] * .92)
        s.male((fy > hoehe - 1) | (fz < 1), np.clip(s.bild[q] * 1.13, 0, 255)); s.male(fz > breit - 1, s.bild[q] * .85)
        s.male((fy < .5) | (fz < .5), fuge); return w, fz, fy
    def zellen(s, a, b, gr, seed, verz=3, streck=1.0):
        q = s.sek(a, b); r = np.random.default_rng(seed); G = r.uniform(0, 1, (40, int(LEN * 1.1 / gr) + 9, 3))
        pz, py = (zz[q] + s.g12[q] * verz) / streck, yy[q] + s.g5[q] * verz * .6 + 9
        gi, gj = np.floor(py / gr).astype(int) + 2, np.floor(pz / gr).astype(int) + 2
        d1 = np.full(pz.shape, 1e9); d2 = d1.copy(); w = d1 * 0; lage = d1 * 0
        for aa in (-1, 0, 1):
            for bb in (-1, 0, 1):
                h = G[np.clip(gi + aa, 0, 39), np.clip(gj + bb, 0, G.shape[1] - 1)]
                cz, cy = (gj + bb - 2 + .12 + .76 * h[..., 0]) * gr, (gi + aa - 2 + .12 + .76 * h[..., 1]) * gr
                d = np.hypot(pz - cz, py - cy); m = d < d1
                d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1); w = np.where(m, h[..., 2], w); lage = np.where(m, (py - cy) * .8 - (pz - cz) * .5, lage)
        return d2 - d1, w, lage
    # ---- Einzelstuecke in lokalen Fenstern ----
    def fen(s, z, y, rz, ry):
        i0, i1 = max(0, int((HOCH - y - ry) * 2)), min(H, int((HOCH - y + ry) * 2) + 1); j0, j1 = max(0, int((z - rz) * 2)), min(L, int((z + rz) * 2) + 1)
        w = s.bild[i0:i1, j0:j1]; return w, zz[i0:i1, j0:j1] - z, yy[i0:i1, j0:j1] - y, s.g5[i0:i1, j0:j1]
    def stein(s, z, y, rz, ry, p):
        w, a, b, n = s.fen(z, y, rz + 2, ry + 2); d = np.hypot(a / rz, b / ry) + n * .16; p = pal(p)
        w[d < 1 + 1.0 / ry] = p[0]; m = d < 1; w[m] = p[1]; w[m & (b - a * .3 > ry * .15)] = p[2]; w[m & (b - a * .3 > ry * .62)] = p[3]
    def ranke(s, z, y, lang, p, bl=None):
        p = pal(p); x = z; r = s.R; t = 0.
        while t < lang:
            x += r.choice([-.5, 0, 0, .5]); w, a, b, _ = s.fen(x, y - t, 2, 1.4)
            w[(np.abs(a) < .5) & (np.abs(b) < .6)] = p[0]
            if r.random() < .42:
                q = r.choice([-1, 1]); w[(np.abs(a - q * .9) < .8) & (np.abs(b) < .55)] = p[r.integers(1, len(p))]
            if bl is not None and r.random() < .1:
                f = c(r.choice(bl)); w[(np.abs(a) + np.abs(b) < 1.1)] = f; w[(np.abs(a) < .3) & (np.abs(b) < .3)] = c("ffe36b")
            t += .8
    def wurzel(s, z, y, lang, dick, farbe, rand, st=1.0, zweige=2, richt=-1, unruh=.5):
        r = s.R; x, h, dx, t = z, y, r.uniform(-.4, .4), 0.
        pkt = []
        while t < lang:
            dx = np.clip(dx + r.uniform(-unruh, unruh) * .5, -1.1, 1.1); x += dx * .5; h += richt * .5; t += .5; pkt.append((x, h, dick * (1 - t / lang) + .3))
            if zweige and r.random() < zweige / (lang * 2) and t > 2: s.wurzel(x, h, (lang - t) * .7, dick * (1 - t / lang) * .7, farbe, rand, st, zweige - 1, richt, unruh)
        for f, e in ((rand, .5), (farbe, 0)):
            if f is None: continue
            f = c(f)
            for x, h, d in pkt[::2]:
                w, a, b, _ = s.fen(x, h, d + 1.5, d + 1.5); m = np.hypot(a, b) < d + e; w[m] = w[m] * (1 - st) + f * st
    def konsole(s, z, y, r, p):                                               # Baumpilz an der Wand
        p = pal(p); w, a, b, _ = s.fen(z, y, r + 1.5, r + 1); d = np.hypot(a / r, b / (r * .62))
        w[(d < 1.18) & (b > -1.0)] = p[0]; w[(d < 1) & (b >= 0)] = p[1]; w[(d < 1) & (b > r * .36)] = p[2]
        w[(np.abs(a) < r * .92) & (b < 0) & (b > -1.0)] = c("f3e6cf"); w[(np.abs(a) < r * .92) & (b < 0) & (b > -1) & (np.floor(a * 2) % 3 == 0)] = c("cdb594")
        for q, u, e in ((-.45, .22, .09), (.3, .33, .12), (.62, .12, .07), (-.08, .12, .08)):
            w[(np.abs(a - q * r) < max(.5, e * r)) & (np.abs(b - u * r) < max(.4, e * r * .8))] = c("fff6ea")
    def tuer(s, z, y, r, holz, licht="ffdc6e"):
        p = pal(holz); w, a, b, _ = s.fen(z, y + r, r + 6, r + 2); d = np.hypot(a, np.maximum(b, 0)); e = np.abs(a)
        w[(d < r + 1.2) & (b > -r)] = p[0]; m = (d < r) & (b > -r); w[m] = p[1]; w[m & (np.floor((a + 40) / 1.5) % 2 == 0)] = p[2]
        w[m & (np.floor((a + 40) * 2) % 3 == 0)] = p[1] * .8; w[(np.hypot(a, b - r * .25) < r * .36)] = p[0]; w[(np.hypot(a, b - r * .25) < r * .26)] = c(licht)
        w[(np.hypot(a - r * .6, b + r * .35) < .6)] = c("ffd23c")
        w[(np.abs(a - r - 3.6) < 1.6) & (np.abs(b) < 1.7)] = p[0]; w[(np.abs(a - r - 3.6) < 1.1) & (np.abs(b) < 1.2)] = c(licht)
    def hoehle(s, z, y, rz, ry, tief, rand, licht=None, augen=None):
        w, a, b, n = s.fen(z, y + ry * .2, rz + 3, ry * 1.3 + 2); b = b + ry * .2; d = np.hypot(a / rz, np.maximum(b, 0) / ry) + n * .1
        g = b > 0; w[(d < 1 + 1.5 / ry) & g] = c(rand); p = pal(tief)
        for k in range(len(p)): w[(d < 1 - k * .2) & g] = p[k]
        if augen:
            for q in (-1, 1): w[(np.abs(a - q * rz * .2) < .8) & (np.abs(b - ry * .45) < .6)] = c(augen)
    def ammonit(s, z, y, r, p):
        p = pal(p); w, a, b, _ = s.fen(z, y, r + 1, r + 1); d, t = np.hypot(a, b), np.arctan2(b, a) / (2 * np.pi)
        w[d < r + .6] = p[0]; sp = (d / r * 2.6 - t) % 1; m = d < r; w[m] = p[1]; w[m & (sp < .28)] = p[0]; w[m & (sp > .72)] = p[2]
        w[m & (np.floor((t + d * .02) * 26) % 4 == 0) & (d > r * .3)] = p[0] * .5 + p[1] * .5
    def geode(s, z, y, rz, ry, p):
        w, a, b, n = s.fen(z, y, rz + 2, ry + 2); d = np.hypot(a / rz, b / ry) + n * .13 + .05 * np.sin(np.arctan2(b, a) * 9); p = pal(p)
        for k, e in enumerate((1.15, 1, .84, .68, .5, .28)): w[d < e] = p[min(k, len(p) - 1)]
        w[(d < .62) & (np.floor(np.arctan2(b, a) * 5) % 2 == 0) & (d > .28)] *= .86
    def kristall(s, z, y, hoch, breit, neig, p):
        p = pal(p); w, a, b, _ = s.fen(z, y + hoch / 2, breit + hoch * abs(neig) + 2, hoch / 2 + 1); b = b + hoch / 2; a = a - b * neig
        f = np.where(b < hoch * .72, 1, np.clip((hoch - b) / (hoch * .28), 0, 1)) * breit / 2; m = (np.abs(a) < f) & (b > 0)
        w[(np.abs(a) < f + .5) & (b > -.3) & (b < hoch + .5)] = p[0]; w[m] = p[1]; w[m & (a < -f * .15)] = p[2]; w[m & (np.abs(a + f * .35) < .4) & (b > hoch * .2)] = p[3]
    def rechteck(s, z0, z1, y0, y1, farbe, st=1.0):
        w, a, b, _ = s.fen((z0 + z1) / 2, (y0 + y1) / 2, (z1 - z0) / 2 + 1, (y1 - y0) / 2 + 1); m = (np.abs(a) < (z1 - z0) / 2) & (np.abs(b) < (y1 - y0) / 2)
        f = c(farbe) if isinstance(farbe, str) else farbe; w[m] = w[m] * (1 - st) + f * st
    def scheibe(s, z, y, r, ringe, strahl=None):
        w, a, b, _ = s.fen(z, y, r + 1, r + 1); d, t = np.hypot(a, b), np.arctan2(b, a)
        for e, f in ringe: w[d < r * e] = c(f)
        if strahl: e0, e1, n, f = strahl; w[(d > r * e0) & (d < r * (e0 + (e1 - e0) * (1 - np.abs((t / np.pi / 2 * n) % 1 - .5) * 2)))] = c(f)
    def bitmap(s, z, y, zeilen, farben, gr=.5):
        for i, r in enumerate(reversed(zeilen)):
            for j, k in enumerate(r):
                if k in farben: s.rechteck(z + j * gr, z + (j + 1) * gr, y + i * gr, y + (i + 1) * gr, farben[k])
    def rune(s, z, y, gr, farbe):
        g = s.R.random((5, 2)) < .55; g[2, 0] = True; m = s.R.random(5) < .6; m[s.R.integers(5)] = True
        for i in range(5):
            for j, v in enumerate((g[i, 0], g[i, 1], m[i], g[i, 1], g[i, 0])):
                if v: s.rechteck(z + (j - 2.5) * gr, z + (j - 1.5) * gr, y + i * gr, y + (i + 1) * gr, farbe)
    def zapfen(s, a, b, k, p, dicht, lang):                                  # Eiszapfen unter der Kante der Stufe k
        p = pal(p); z = a
        while z < b:
            l, br = s.R.uniform(*lang), s.R.uniform(.7, 1.9); w, u, v, _ = s.fen(z, 27 * k + 27 - l / 2, br + 1, l / 2 + .5); v = l / 2 - v; f = br * (1 - v / l)
            w[(np.abs(u) < f + .5) & (v > 0)] = p[0]; w[(np.abs(u) < f) & (v > 0)] = p[1]; w[(np.abs(u + f * .4) < .4) & (v > 0) & (v < l * .7)] = p[2]; z += s.R.uniform(*dicht)
    def orte(s, a, b, abst, start=0, stufen=(0, 1, 2)):                      # verteilte Plaetze je Stufe, nie im Takt
        for k in stufen:
            z = a + s.R.uniform(0, abst) + start
            while z < b: yield k, z; z += abst * s.R.uniform(.55, 1.6)
    def boden(s, k): return 27 * k + (3 if k else 0)
FUSS = lambda s, f, h, st=1.0: s.male(hl[s.q] - np.where(stufe[s.q] > 0, 3, 0) < h + s.g5[s.q] * 1.6 + s.g12[s.q] * 1.4, f, st)
KOPF = lambda s, f, h, st=1.0: s.male(27 - hl[s.q] < h + s.g5[s.q] * 2.4 + s.g12[s.q] * 1.8, f, st)
GRUEN = "2f8a34 3fae3c 5fcb46"
BLUETEN = ["ff7ab4", "ffffff", "ffd23c", "b28cff", "7cc8ff"]
def wiese(s, S):
    s.schichten(0, 610, "8f5a33 74452a 9b6a3e 7d4b2b a87547", 6.6, 6, "5e371d", S + 1)
    q = s.sek(118, 268); s.male(s.g30[q] > .1, s.bild[q] * [1.06, 1.0, .88])
    for k, z in s.orte(30, 595, 26): s.stein(z, s.boden(k) + s.R.uniform(3, 20), *(s.R.uniform(1.4, 3.4) * np.array([1.25, .9])), "4a3626 8b8276 a89f92 cfc8bb")
    for k, z in s.orte(40, 595, 44): s.wurzel(z, 27 * k + 27, s.R.uniform(7, 15), .7, "c08a54", "4f2f1a")
    for k, z in s.orte(24, 600, 13): 
        for d in range(s.R.integers(1, 4)): s.ranke(z + d * 1.7, 27 * k + 27, s.R.uniform(4, 15), GRUEN, BLUETEN)
    for k, z in s.orte(130, 262, 12, 0): s.ranke(z, 27 * k + 27, s.R.uniform(9, 21), GRUEN, BLUETEN[:3])
    for k, z in s.orte(70, 590, 150, 20, (0, 1)): s.hoehle(z, s.boden(k), 4.2, 5, "3b2213 2a170c", "c79460", augen="ffffff")
    for k, z in s.orte(60, 590, 170, 60): s.ammonit(z, s.boden(k) + 11, 3.6, "5a3b22 d9bb8a f1dcb2")
    for z in ((372, 505) if s.n else (340, 452)): s.tuer(z, 0, 4.6, "4a2c18 c9462f e2603f" if s.n else "4a2c18 2f7fc0 4a9be0")
    s.sek(0, 612); FUSS(s, s.ton(pal("2f8a34 3fae3c 4fbf42")), 1.6)
def pilzwald(s, S):
    s.schichten(600, 1125, "6b4334 573329 7c5040 4a2c28 865c44", 7.4, 7, "331d1c", S + 1)
    for k, z in s.orte(610, 1110, 17): s.wurzel(z, 27 * k + 27, s.R.uniform(10, 24), 1.15, "a07a56", "2f1b18", zweige=3)
    q = s.sek(600, 1125); s.male(s.g30[q] * .8 + s.g5[q] * .5 + s.grob[q] * .2 > .52, s.ton(pal("2f7a58 3a9468 50ad78")))
    KOPF(s, s.ton(pal("2f7a58 3a9468 50ad78")), 2.2); FUSS(s, s.ton(pal("286a50 338460")), 1.4)
    rot, lila, br = "5a1418 d2282d f0504a", "3a1d66 8646d8 a970f0", "5b3517 c98238 e6a657"
    for k, z in s.orte(640, 1115, 21):
        y = s.boden(k) + s.R.uniform(5, 12); p = [rot, lila, br][s.R.integers(3)]
        for d in range(s.R.integers(2, 4)): s.konsole(z + (d % 2) * 4.5, y + d * 4, s.R.uniform(2.6, 4.6) - d * .5, p)
    for k, z in s.orte(700, 1100, 120, 0): s.tuer(z, s.boden(k), 4.4, "2c1810 7a4a2a 96603a")
    for k, z in s.orte(680, 1110, 130, 30): s.hoehle(z, s.boden(k), 4.5, 5.5, "1c1016 120a10", "9a7350", augen="ffe066")
    e, w, l = s.zellen(1125, 1410, 15, S + 2, 4, 1.4); q = s.q
    s.male(s.m, s.ton(pal("231a66 2b2280 372c9c 4236b4"), w * 1.4 - .75 + l * .04)); s.male(e < .9, "160f45"); s.male((e > .9) & (e < 1.6) & (l > 0), "5a4ed0")
    for k, z in s.orte(1125, 1385, 13):
        a = s.R.uniform(14, 25); st = s.R.bit_generator.state; s.wurzel(z, s.boden(k), a, 1.0, "2a62e0", None, .55, 2, 1, .8); s.R.bit_generator.state = st; s.wurzel(z, s.boden(k), a, .35, "4df0ff", None, 1, 2, 1, .8)
    for k, z in s.orte(1130, 1390, 26): s.konsole(z, s.boden(k) + s.R.uniform(5, 18), s.R.uniform(2.4, 4.2), ["2a1a70 38c8f0 8af4ff", "3a1470 e060e0 ff9af0"][s.R.integers(2)])
def sumpf(s, S):
    s.schichten(1400, 1550, "5c4a2e 4b3d28 6a5836 574c30", 7, 6, "33291b", S + 1); q = s.q
    s.male(s.g30[q] * .8 + s.g5[q] * .5 + s.grob[q] * .2 > .3, s.ton(pal("55702f 678438 7c9a44")))
    e, w, l = s.zellen(1545, 2072, 9.5, S + 2, 2.5, 1.5); q = s.q
    s.male(s.m, s.ton(pal("46564a 52645a 5f7365 6e8371"), w * 1.5 - .8)); s.male(l > 2.2, np.clip(s.bild[q] * 1.13, 0, 255)); s.male(e < .9, "2b3830")
    s.male(s.g30[q] * .8 + s.g5[q] * .5 + s.grob[q] * .2 > .42, s.ton(pal("4d7a35 5f9440 78ad4c")))
    unten = yy[q] < 5.5 + s.g12[q] * 1.5; s.male(unten, s.bild[q] * [.55, .75, .78]); s.male((np.abs(yy[q] - 5.5 - s.g12[q] * 1.5) < .5), "a8d8a0"); s.male((yy[q] < 1.6 + s.g12[q]), "3f9c94")
    for k, z in s.orte(1410, 2070, 34): s.wurzel(z, 27 * k + 27, s.R.uniform(16, 26), 1.7, "75583a", "2a1f15", zweige=3)
    for k, z in s.orte(1405, 2290, 7):
        for d in range(s.R.integers(1, 4)): s.ranke(z + d * 1.5, 27 * k + 27, s.R.uniform(4, 18), "4f7232 66903c 86b04c")
    for k, z in s.orte(1440, 2050, 95): s.hoehle(z, s.boden(k) + (6 if k == 0 else 0), 5, 6, "1c2620 111914", "8a9a6a", augen="c8ff5a")
    s.bloecke(2072, 2285, "8c9488 9ba396 7d867c a8b0a2", 6.75, 13, "4b5248", S + 3); q = s.q
    fy = hl[q]
    s.male((fy > 18.2) & (fy < 23.4), "3a7f86"); s.male(((fy > 17.6) & (fy < 18.6)) | ((fy > 23) & (fy < 24)), "e2b53e")
    s.male((fy > 18.6) & (fy < 23) & (np.floor(zz[q] / 2 + np.abs(fy - 20.8) * .5).astype(int) % 4 == 0), "57c4c4")
    s.male(s.g30[q] * .8 + s.g5[q] * .5 + s.grob[q] * .2 > .45, s.ton(pal("4d7a35 5f9440 78ad4c")))
    for j, z in enumerate(np.arange(2098, 2275, 44) + (0 if s.n else 21)): gesicht(s, z, s.boden(j % 2), j)
    e, w, l = s.zellen(2285, 2420, 7.5, S + 4, 2); s.male(s.m, s.ton(pal("8c7448 a08652 b4985f"), w * 1.5 - .8)); s.male(e < .8, "5a482c")
def gesicht(s, z, y, j):                                                     # Steinmaske im Tempel
    s.rechteck(z - 8, z + 8, y, y + 17.5, "4b5248"); s.rechteck(z - 7.5, z + 7.5, y, y + 17, "a8b0a2"); s.rechteck(z - 7.5, z + 7.5, y + 15.5, y + 17, "c6cdbf")
    s.rechteck(z - 6.5, z + 6.5, y + 11.5, y + 13, "6d766c")
    for q in (-1, 1): s.rechteck(z + q * 4 - 2, z + q * 4 + 2, y + 8.5, y + 11.5, "2c3a38"); s.rechteck(z + q * 4 - 1.2, z + q * 4 + 1.2, y + 9, y + 11, ["55f0e0", "ffd84a"][j % 2])
    s.rechteck(z - 1.5, z + 1.5, y + 5.5, y + 11.5, "8c9488"); s.rechteck(z - 5, z + 5, y + 1.5, y + 4.5, "2c3a38")
    for d in range(-4, 5, 2): s.rechteck(z + d - .7, z + d + .7, y + 3, y + 4.5, "d8dccb")
KAKTUS = ["..KKK..", ".KGGHK.", ".KGGHK.", "KKGGHKK", "KGGGHGK", ".KGGHK.", ".KGGHK.", ".KKKKK."]
def wueste(s, S):
    e, w, l = s.zellen(2400, 2615, 8.5, S + 1, 2, 1.3); s.male(s.m, s.ton(pal("d08a4c dd9a58 e8ac68 c67c42"), w * 1.5 - .8)); s.male(l > 2, np.clip(s.bild[s.q] * 1.07, 0, 255)); s.male(e < .8, "8a4d28")
    s.schichten(2605, 2995, "e0a35c edbd78 d58a48 f2cd90 c97a40 e8b068", 5.2, 9, "b0662f", S + 2, .07, .8, .018)
    for k, z in s.orte(2620, 2980, 80): s.hoehle(z, s.boden(k) + s.R.uniform(0, 5), s.R.uniform(5, 9), s.R.uniform(5, 9), "a85c30 7e3f22 5c2c1a", "f6dba4")
    for k, z in s.orte(2420, 2980, 120, 30): s.ammonit(z, s.boden(k) + s.R.uniform(8, 15), s.R.uniform(3, 4.6), "9a5a30 f3d9a4 fff0cc")
    s.bloecke(2990, 3350, "dcae68 e7bd7a d2a05a ecc888", 5.4, 11, "a8743c", S + 3); q = s.q; fy = hl[q]
    s.male(fy > 23.5, "2aa8b0"); s.male((fy > 23.5) & (np.floor(zz[q] / 2.5).astype(int) % 2 == 0), "e8523a"); s.male((np.abs(fy - 23.4) < .5) | (fy > 26.2), "ffd24e")
    j = 0
    for k in (0, 1, 2):
        for z in np.arange(3006 + (k * 17 + s.n * 9) % 23, 3338, 23):
            y = s.boden(k); o = 27 * k + 23
            s.rechteck(z - 2.8, z + 2.8, y, o, "a8743c"); s.rechteck(z - 2.3, z + 2.3, y, o, "f0d296"); s.rechteck(z + 1, z + 2.3, y, o, "d2a862")
            for h in (y + 1, o - 2): s.rechteck(z - 3.6, z + 3.6, h - 1, h + 1.2, "a8743c"); s.rechteck(z - 3.1, z + 3.1, h - .5, h + .8, "ffd24e")
            m = z + 11.5; t = (j * 5 + s.n * 2 + k) % 4; j += 1
            if t == 0: s.scheibe(m, y + 11, 6.2, ((1, "b5652c"), (.92, "2aa8b0"), (.44, "e8523a"), (.36, "fff0a0")), (.44, .9, 12, "ffd24e"))
            elif t == 1:
                s.rechteck(m - 5, m + 5, y, y + 16, "a8743c"); s.rechteck(m - 4, m + 4, y, y + 15, "6e3d22"); s.rechteck(m - 3, m + 3, y, y + 14, "472414"); s.rechteck(m - 5.5, m + 5.5, y + 16, y + 17.5, "ffd24e")
            else:
                for a in range(3):
                    for b in range(3): s.rune(m - 5 + a * 5, y + 2 + b * 5.6, .85, ["a65a2a", "2a8f98", "c4452f"][(a + b + t) % 3])
    q = s.sek(2990, 3350); s.male(s.g30[q] * .9 + s.g5[q] * .4 < -.72, s.ton(pal("e0a35c edbd78 d58a48")))
    s.schichten(3345, 3610, "c4502e d9693a a83c28 e88a50 b8452c f0a868", 4.8, 8, "7a2a1e", S + 4, .1, .9, -.03)
    for k, z in s.orte(3360, 3575, 55): s.hoehle(z, s.boden(k), s.R.uniform(5, 10), s.R.uniform(8, 14), "8a3020 5e1e18 3c1212", "ffb878")
    q = s.sek(3350, 3610); st = np.clip((zz[q] - 3480) / 120, 0, 1); s.male((27 - hl[q] < st * 9 + s.g12[q] * 3 * st + s.g5[q] * 2 - 1), "f4f8ff")
    for z in (2437, 2700, 2860): s.bitmap(z + s.n * 50, 2, KAKTUS, {"K": "2a6b2e", "G": "3fae46", "H": "6cd664"}, 1)
MAMMUT = ["......dddd..............", ".....dbbbbdddddd........", "....dbbbbbbbbbbbddd.....", "...dbbwbbbbbbbbbbbbd....", "...dbbbbbbbbbbbbbbbbd...", "..dbbbbbbbbbbbbbbbbbbd..", "..dbbbbbbbbbbbbbbbbbbd..", ".dbbdwbbbbbbbbbbbbbbbd..", ".dbd.wwbbbbbbbbbbbbbbd..", ".dbd..wwbbbbbbbbbbbbd...", "dbd...dwwbbbdddbbbbbd...", "dbd..wwwdbbd...dbbdbd...", "dbbdwww.dbbd...dbbdbbd..", ".ddd....dddd...dddddddd."]
def schnee(s, S):
    s.schichten(3600, 3905, "7d92b4 6c81a6 8fa3c2 5f7399", 7.5, 7, "465a80", S + 1); q = s.q
    v = (yy[q] + s.g30[q] * 6 + s.g12[q] * 2) % 13.5; s.male(v < 2.6 + s.g12[q] * 2, "f4f8ff"); s.male(np.abs(v - 2.6 - s.g12[q] * 2) < .45, "b9cbe8")
    s.schichten(3900, 4175, "dfe9f8 cbdaf0 eef4fd b7cae8 d5e2f5", 5, 9, "a3b8dc", S + 2, .03, .9, .03)
    for k, z in s.orte(3620, 4160, 32): s.stein(z, s.boden(k) + s.R.uniform(3, 18), *(s.R.uniform(1.6, 4) * np.array([1.4, .8])), "44567a 6f83a8 8ea2c4 f8fbff")
    for k, z in s.orte(3650, 4160, 120): s.hoehle(z, s.boden(k), 6, 7.5, "41557f 2c3c62 1e2a4a", "ffffff", augen="ffe066")
    q = s.sek(4172, 4480); v = s.lang[q] * 6 + zz[q] * .33 + s.g12[q] * 1.1 + s.g5[q] * .5; f = v % 3
    s.male(s.m, s.ton(pal("6fc4ee 8ad5f6 a6e2fb 5cb4e4"), s.g30[q] * .9 + s.g12[q] * .5)); s.male(f < .55, "3f9ad8"); s.male((f > .55) & (f < 1.1), "d8f5ff"); s.male((f > 2.3) & (s.grob[q] > .1), "b8eafc"); FUSS(s, "f4f8ff", 2.5)
    for z in ((4215, 4345) if s.n else (4265, 4420)):
        for d, f in ((15, "2f86c8"), (14, "7fd2f6"), (12.5, "9fe0fa")): s.scheibe(z, 13, d * .86, ((1, f),))
        s.bitmap(z - 9.6, 5.5, MAMMUT if s.n else [r[::-1] for r in MAMMUT], {"d": "3a3450", "b": "6b5a6e", "w": "e8f0f4"}, .8)
        w, a, b, _ = s.fen(z, 13, 12, 12); w[(np.hypot(a, b) < 12) & (np.floor((a - b) / 1.0) % 9 == 0)] = c("d8f5ff")
    s.schichten(4478, 4785, "56688e 647799 4a5a80 7487a8", 8, 7, "33426a", S + 3); q = s.q
    v = (yy[q] + s.g30[q] * 7 + s.g12[q] * 2) % 16; s.male(v < 2 + s.g12[q] * 2, "f4f8ff"); s.male(np.abs(v - 2 - s.g12[q] * 2) < .45, "a9bfe2")
    for k, z in s.orte(4500, 4770, 60): s.hoehle(z, s.boden(k), 7, 11, "3f8fd0 2f6cb4 23509a 183a7c", "e8fbff")
    for k, z in s.orte(4490, 4775, 24): s.kristall(z, s.boden(k), s.R.uniform(5, 11), s.R.uniform(2, 3.4), s.R.uniform(-.3, .3), "2a6fb0 7fd2f6 b8ecfd ffffff")
    e, w, l = s.zellen(4785, 5010, 17, S + 4, 4); s.male(s.m, s.ton(pal("8cc8f0 a8daf8 c2e8fc dcf4ff"), w * 1.4 - .75 + l * .05)); s.male(e < 1.1, "2f78d0"); s.male((e >= 1.1) & (e < 1.8), "f4fcff")
    for k in range(3):
        s.zapfen(3640, 4170, k, "8fb0dc cfe2f8 ffffff", (3, 26), (2, 7)); s.zapfen(4172, 4780, k, "3f8fd0 a6e2fb f0fcff", (2, 9), (3, 12)); s.zapfen(4785, 4985, k, "2f78d0 c2e8fc ffffff", (3, 16), (3, 9))
    s.sek(3600, 5000); KOPF(s, "f7faff", 1.5)
ERZ = ["ffd23c", "4df0ff", "ff6ad0"]
def kristall(s, S):
    e, w, l = s.zellen(5000, 5300, 14, S + 1, 4, 1.2); q = s.q
    s.male(s.m, s.ton(pal("2e2668 382f7c 453a92 5347a6"), w * 1.4 - .75 + l * .05)); s.male(e < 1.2, "1b1548"); g = (s.g30[q] > .05); s.male((e < 1.2) & g, "2a7ae8"); s.male((e < .6) & g, "4df0ff")
    s.schichten(5295, 5635, "2b2464 362d78 231d54 41368a", 8, 8, "15103c", S + 2)
    for k, z in s.orte(5310, 5620, 40): s.geode(z, s.boden(k) + s.R.uniform(7, 16), s.R.uniform(4, 7.5), s.R.uniform(3.5, 6), ["130e38 6b5a8c 8a3fe0 b06cff e0b0ff ffffff", "130e38 6b5a8c 1f7fe0 38c8ff a0f4ff ffffff", "130e38 6b5a8c c0308c ff5ac0 ffb0e6 ffffff"][s.R.integers(3)])
    for z in ((5395, 5530) if s.n else (5345, 5470, 5590)):                 # leuchtende Wasserfaelle, unten ein Becken
        for k in range(3):
            w, a, b, n = s.fen(z + (k - 1) * 3, 27 * k + 13.5, 12, 13.6); a = a + n * .6; br = 4.6 - k * .7
            w[np.abs(a) < br + 2.4] = w[np.abs(a) < br + 2.4] * .5 + c("3a5cff") * .5; w[np.abs(a) < br] = c("22d4ff"); w[np.abs(a) < br - 1.2] = c("00b4ff")
            w[(np.abs(a) < br - .6) & (np.floor(a * 1.6 + 50) % 3 == 0) & (np.sin(b * .8 + np.floor(a * 1.6) * 2.1) > .1)] = c("c8fbff"); u = b + 13.5 - (3 if k else 0); w[(np.abs(a) < br + 2.4 - u * .6) & (u < 3)] = c("eaffff")
    s.schichten(5630, 5985, "5f5290 6d60a0 52467e 7a6cb0", 8.5, 6, "352c5c", S + 3)
    for k, z in s.orte(5640, 5975, 9):
        y = s.boden(k) + s.R.uniform(4, 19); f = ERZ[s.R.integers(3)]
        for _ in range(s.R.integers(3, 7)): a, b = z + s.R.uniform(-3, 3), y + s.R.uniform(-2, 2); s.rechteck(a - 1.2, a + 1.2, b - 1, b + 1, "2a2250"); s.rechteck(a - .7, a + .7, b - .5, b + .5, f)
    for k in range(3):
        z = 5648 + s.R.uniform(0, 14)
        while z < 5972:
            y, o, nb = s.boden(k), 27 * k + 27, s.R.uniform(24, 38)
            if s.R.random() < .4 and z + nb < 5975: s.hoehle(z + nb / 2, y, 7.5, 13, "2c2450 1c1638 100c24", "3a3064")
            s.rechteck(z, z + nb, o - 5.5, o - 2, "3a1f10"); s.rechteck(z, z + nb, o - 5, o - 2.5, "9a5c2e"); s.rechteck(z, z + nb, o - 3.3, o - 2.5, "b87440")
            for u in (z, z + nb): s.rechteck(u - 1.7, u + 1.7, y, o - 1.5, "3a1f10"); s.rechteck(u - 1.2, u + 1.2, y, o - 2, "9a5c2e"); s.rechteck(u - 1.2, u - .4, y, o - 2, "b87440")
            m = z + nb / 2; w, a, b, _ = s.fen(m, o - 9, 9, 9); d = np.hypot(a, b); w[d < 7] = w[d < 7] * .72 + c("ffc040") * .28; w[d < 4.5] = w[d < 4.5] * .7 + c("ffd870") * .3
            s.rechteck(m - .25, m + .25, o - 7.5, o - 5.5, "3a1f10"); s.rechteck(m - 1.6, m + 1.6, o - 11, o - 7.2, "3a1f10"); s.rechteck(m - 1.1, m + 1.1, o - 10.5, o - 7.8, "ffe88a"); z += nb + s.R.uniform(6, 26)
    e, w, l = s.zellen(5980, 6295, 11, S + 4, 1); q = s.q
    s.male(s.m, pal("4a3cc0 6a4ae0 8a50e8 b45af0 3a7cf0 38b8f4 e070e0")[np.clip((w * .6 + (s.g90[q] + 1) * .2) * 7, 0, 6).astype(int)]); s.male(l > 1.5, s.bild[q] * .8 + 51); s.male(l < -2, s.bild[q] * .82); s.male(e < .8, "1c1450"); s.male((e >= .8) & (e < 1.3) & (l > 0), "f0e4ff")
    s.bloecke(6290, LEN, "352c70 3f3584 2c245e 493e96", 6.75, 12, "171240", S + 5); q = s.q; fy = hl[q]
    s.male((fy > 17.8) & (fy < 24), "1c1650"); s.male((np.abs(fy - 17.6) < .6) | (np.abs(fy - 24) < .6), "ffcf3c")
    for k in range(3):
        for z in np.arange(6312, 6618, 8.5): s.rune(z, 27 * k + 18.9, .85, "4df0ff")
        for z in np.arange(6325 + k * 14 + s.n * 10, 6610, 46):
            y = s.boden(k); s.rechteck(z - 6, z + 6, y, y + 15, "171240"); s.rechteck(z - 5, z + 5, y, y + 14, "100c30"); s.geode(z, y + 8, 3.6, 4.6, "ffcf3c c08a1c 7a3ce0 a870ff e0b8ff ffffff")
    q = s.sek(6290, LEN); h = hl[q] - np.where(stufe[q] > 0, 3, 0) - 2.2 - s.g30[q] * 4 - s.g12[q] * 2.5
    s.male(h < 0, s.ton(pal("d09a1c f0bc28 ffd848"), s.grob[q] * .9)); s.male((h < 0) & (s.korn[q] > .75), "fff4b0"); s.male((h < 0) & (s.korn[q] < -.8), "96640e"); s.male(np.abs(h) < .4, "96640e")
    for k, z in s.orte(5010, 6280, 38): 
        p = ["1b1548 b45af0 d89aff ffffff", "1b1548 2ab8f0 8aecff ffffff", "1b1548 e050b8 ff96dc ffffff"][s.R.integers(3)]
        for d in (-1, 0, 1): s.kristall(z + d * 2.6, s.boden(k), s.R.uniform(4, 10) - abs(d) * 2, 2.6, d * .22, p)
# ---- Decken (Oberseite der Stufen) + Kante; Farben an den Boden angelehnt ----
DECKE = [(0, 120, "3fb03a 4cbf40 5fcf4a 72da58"), (120, 265, "4cbf40 5fcf4a 86d95e 52c25a"), (265, 440, "34a83c 48bb44 5fcf4a"), (440, 600, "2fa455 3fb45c 54c468"),
    (600, 900, "2f8a5e 3a9c68 4cb07a"), (900, 1125, "3f9c68 57b482 6cc492"), (1125, 1400, "2b2280 372c9c 4a3cc0"), (1400, 1550, "647e36 7a9644 8eab50"), (1550, 2070, "567c38 6a9444 82ac50"),
    (2070, 2285, "7a8c5c 8fa068 6a8a48"), (2285, 2410, "9c8650 b09a60 c4ae70"), (2410, 2610, "dca060 e6b070 d49454"), (2610, 2995, "e8bc74 f0cc88 e0ae64"), (2995, 3345, "e2b870 eccb8c d6a85c"),
    (3345, 3520, "d06a3c dc8048 c0542f"), (3520, 3600, "e8c0a8 f4f0f4 d88a60"), (3600, 4170, "e8f0fb f4f8ff d8e4f6"), (4170, 4480, "bfe8fb dcf4ff a4dcf8"), (4480, 4785, "dfe9f8 f0f6ff c8d8ee"), (4785, 5000, "c2e4fa e0f4ff a8d6f6"),
    (5000, 5300, "463b92 5548a8 3a307e"), (5300, 5635, "3c3488 4a409c 2f2870"), (5635, 5985, "6d60a0 7c6eb2 5f5290"), (5985, 6290, "6a4ae0 8a5cf0 5a7cf4"), (6290, 6660, "4a3e98 e0b030 5a4cb0 ffd040")]
def decken(s):
    f = np.zeros((3, L // 20, 3))
    for k in range(3):
        for a, b, p in DECKE:
            p = pal(p); i, j = max(0, a * 2 - 60), min(L, b * 2 + 60); z = Z[i:j] + s.k3[k][:, i:j] * 14 + s.k5[k][:, i:j] * 6
            m = ((z >= a) | (a == 0)) & ((z < b) | (b == LEN)); h = s.k3[k][:, i:j] * .8 + s.k5[k][:, i:j] * .6 + s.kk[k][:, i:j] * .14
            t = p[np.clip(np.floor((h + .9) / 1.8 * len(p)), 0, len(p) - 1).astype(int)]; s.oben[k][:, i:j][m] = t[m]
            r = s.kk[k][:, i:j]; s.oben[k][:, i:j][m & (r > .975)] = np.clip(p[-1] * 1.12, 0, 255); s.oben[k][:, i:j][m & (r < -.975)] = p.min(0) * .78
            f[k, a // 10:b // 10] = p.mean(0) if len(p) < 4 else p[0] if a > 6000 else p[:3].mean(0)
        o = s.oben[k]; o[:4] *= .86; o[34:36] = np.clip(o[34:36] * 1.06 + 6, 0, 255); o[39:41] *= .9; o[41] *= .78
    return f
def ende():                                                                  # Schlucht-Ende 100 x 84: Drachenhoehle mit Toren aus Gold und Runen
    e = Seite(5); e.zw = zz; e.bloecke(0, 200, "352c70 3f3584 2c245e 493e96", 6.75, 12, "171240", 9); e.m[:] = True
    w, a, b, n = e.fen(50, 30, 52, 62)
    for r, f in ((37, "171240"), (36, "c08a1c"), (34.5, "ffcf3c"), (32.5, "a8741a"), (31.5, "171240"), (28, "1a1238"), (24, "120c28"), (19, "0a0718")):
        d = np.hypot(a, np.maximum(b + 2, 0)) + (n * 1.2 if r < 31 else 0); w[d < r] = c(f)
    for t in np.linspace(-.05, np.pi + .05, 15): e.rune(50 + 34.2 * np.cos(t), 27 + 34.2 * np.sin(t), .7, "4df0ff")
    for q in (-1, 1):                                                        # Drachenaugen + Nuestern in der Dunkelheit
        w, a, b, _ = e.fen(50 + q * 9, 34, 9, 7); a = a * q; m = (np.abs(b - a * .35) < 3.2 - np.abs(a) * .55)
        d = np.hypot(a, b) + _ * .8
        for r in (7, 5.6, 4.2): w[d < r] = w[d < r] * .9 + c("ff5a20") * .1
        w[m] = c("ff7a1c"); w[m & (np.abs(b - a * .35) < 1.8 - np.abs(a) * .3)] = c("ffd84a"); w[m & (np.abs(a) < .8)] = c("200808")
        w, a, b, _ = e.fen(50 + q * 3.4, 22, 3, 2.5); w[(np.hypot(a / 1.6, b) < 1.1)] = c("ff5a20")
    for d in range(-12, 13, 4): e.kristall(50 + d, 17.5, 3.4 - abs(d) * .08, 2.4, 0, "0a0718 cfc4e8 f0e8ff ffffff")
    for z in (6, 94): e.geode(z, 58, 5, 7, "ffcf3c c08a1c 7a3ce0 a870ff e0b8ff ffffff"); e.geode(z, 30, 4, 6, "ffcf3c c08a1c 1f7fe0 38c8ff a0f4ff ffffff")
    h = yy[:, :200] - 5 - np.abs(Z[:200] - 50) * .12 - e.g30[:, :200] * 3 - e.g12[:, :200] * 2; o = e.bild[:, :200]; g = e.grob[:, :200]; m = h < 0
    o[m] = pal("d09a1c f0bc28 ffd848")[np.clip((g[m] + 1) * 1.5, 0, 2).astype(int)]; o[m & (e.korn[:, :200] > .75)] = c("fff4b0"); o[m & (e.korn[:, :200] < -.8)] = c("96640e"); o[np.abs(h) < .4] = c("96640e")
    return o
RAND = 2                                                                     # Einheiten Rand um jeden Streifen
if __name__ == "__main__":
    os.makedirs(AUS, exist_ok=True); tropfen = []
    for n, name in enumerate("lr"):
        s = Seite(n)
        for k, welt in enumerate((wiese, pilzwald, sumpf, wueste, schnee, kristall)): welt(s, 1000 * (n + 1) + 100 * k)
        tropfen.append(decken(s))
        zeilen, start = [], {}; s.bild = np.clip(s.bild, 0, 255); s.oben = np.clip(s.oben, 0, 255)
        for k in (2, 1, 0):                                                  # Decke+Kante zusammen, dann Wand
            w = s.bild[(2 - k) * 54:(2 - k) * 54 + 54]
            for art, t in (("decke", s.oben[k]), ("wand", w)):
                start[art, k] = (sum(len(z) for z in zeilen) + RAND * 2) / 2
                zeilen += [np.repeat(t[:1], RAND * 2, 0), t, np.repeat(t[-1:], RAND * 2, 0)]
        A = np.concatenate(zeilen); hoehe = len(A) / 2
        pad = np.concatenate([np.repeat(A[:, :1], 4, 1), A, np.repeat(A[:, -1:], 404, 1)], 1)
        for i in range(34):
            t = pad[:, i * 400:i * 400 + 408]; t = t[:, ::-1] if name == "l" else t
            im = Image.fromarray(t.astype(np.uint8)); im.resize((im.width * 2, im.height * 2), 0).save(f"{AUS}/{name}_{i:02d}.png")
        if n == 0: print("Bildhoehe", hoehe, "Streifen", start)
        for i, (a, b) in enumerate(((0, 1400), (1400, 2400), (2400, 3600), (3600, 5000), (5000, 6620))):
            t = [A[:, z * 2:z * 2 + 800] for z in range(a, b, 400)]; t = [np.pad(x, ((0, 12), (0, 800 - x.shape[1]), (0, 0))) for x in t]
            Image.fromarray(np.concatenate(t).astype(np.uint8)).save(f"{AUS}/uebersicht_{name}{i + 1}.png")
    open(f"{AUS}/tropfen.txt", "w").write("|".join(",".join("%02x%02x%02x" % tuple(int(v) for v in f) for f in ((tropfen[0] + tropfen[1]) / 2)[k]) for k in range(3)))
    im = Image.fromarray(np.clip(ende(), 0, 255).astype(np.uint8)); im.resize((1000, 810), 0).save(f"{AUS}/ende.png")
