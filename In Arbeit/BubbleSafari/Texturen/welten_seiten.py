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
    def sek(s, a, b):                                                       # Ausschnitt; die Grenzen blendet alles() weich
        i, j = max(0, (a - 45) * 2), min(L, (b + 45) * 2); q = (slice(None), slice(i, j))
        s.q = q; s.m = np.ones(zz[q].shape, bool); return q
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
ROT, LILA, BRAUN = "5a1418 d2282d f0504a", "3a1d66 8646d8 a970f0", "5b3517 c98238 e6a657"
def pilzwald(s, S):                                                          # vorn Wurzeln, nach hinten immer mehr Pilze, Moos und Tueren (Pilzdorf)
    s.schichten(540, 1470, "6b4334 573329 7c5040 4a2c28 865c44", 7.4, 7, "331d1c", S + 1); q = s.q; v = np.clip((zz[q] - 850) / 250, 0, 1)
    for k, z in s.orte(560, 1450, 19): s.wurzel(z, 27 * k + 27, s.R.uniform(10, 24), 1.15, "a07a56", "2f1b18", zweige=3)
    s.sek(540, 1470); s.male(s.g30[q] * .8 + s.g5[q] * .5 + s.grob[q] * .2 > .56 - v * .28, s.ton(pal("2f7a58 3a9468 50ad78")))
    KOPF(s, s.ton(pal("2f7a58 3a9468 50ad78")), 2.2); FUSS(s, s.ton(pal("286a50 338460")), 1.4)
    for a, b, abst, g in ((600, 960, 30, 1), (940, 1440, 17, 1.35)):
        for k, z in s.orte(a, b, abst):
            y = s.boden(k) + s.R.uniform(5, 12); p = [ROT, LILA, BRAUN][s.R.integers(3)]
            for d in range(s.R.integers(2, 4)): s.konsole(z + (d % 2) * 4.5 * g, y + d * 4, s.R.uniform(2.6, 4.4) * g - d * .5, p)
    for k, z in s.orte(960, 1420, 75): s.tuer(z, s.boden(k), 4.4, ["2c1810 7a4a2a 96603a", "4a1418 b8323a d84a4a", "2e1a52 6f45b8 8a5cd8"][s.R.integers(3)])
    for k, z in s.orte(640, 1420, 130, 30): s.hoehle(z, s.boden(k), 4.5, 5.5, "1c1016 120a10", "9a7350", augen="ffe066")
def sumpf(s, S):
    e, w, l = s.zellen(1340, 2130, 9.5, S + 2, 2.5, 1.5); q = s.q
    s.male(s.m, s.ton(pal("46564a 52645a 5f7365 6e8371"), w * 1.5 - .8)); s.male(l > 2.2, np.clip(s.bild[q] * 1.13, 0, 255)); s.male(e < .9, "2b3830")
    s.male(s.g30[q] * .8 + s.g5[q] * .5 + s.grob[q] * .2 > .42, s.ton(pal("4d7a35 5f9440 78ad4c")))
    h = 5.5 * np.clip((zz[q] - 1430) / 60, 0, 1) * np.clip((2075 - zz[q]) / 60, 0, 1) + s.g12[q] * 1.5 * (zz[q] > 1435) - .4                       # Wasserlinie laeuft sanft aus
    s.male(yy[q] < h, s.bild[q] * [.55, .75, .78]); s.male((np.abs(yy[q] - h) < .5) & (h > .5), "a8d8a0"); s.male(yy[q] < h - 4, "3f9c94")
    for k, z in s.orte(1360, 2110, 34): s.wurzel(z, 27 * k + 27, s.R.uniform(16, 26), 1.7, "75583a", "2a1f15", zweige=3)
    ranken(s, 1350, 2125); 
    for k, z in s.orte(1440, 2050, 95): s.hoehle(z, s.boden(k) + (6 if k == 0 else 0), 5, 6, "1c2620 111914", "8a9a6a", augen="c8ff5a")
def ranken(s, a, b):
    for k, z in s.orte(a, b, 7):
        for d in range(s.R.integers(1, 4)): s.ranke(z + d * 1.5, 27 * k + 27, s.R.uniform(4, 18), "4f7232 66903c 86b04c")
def tempel(s, S):
    s.bloecke(2010, 2470, "8c9488 9ba396 7d867c a8b0a2", 6.75, 13, "4b5248", S + 3); q = s.q
    fy = hl[q]
    s.male((fy > 18.2) & (fy < 23.4), "3a7f86"); s.male(((fy > 17.6) & (fy < 18.6)) | ((fy > 23) & (fy < 24)), "e2b53e")
    s.male((fy > 18.6) & (fy < 23) & (np.floor(zz[q] / 2 + np.abs(fy - 20.8) * .5).astype(int) % 4 == 0), "57c4c4")
    v = np.clip((zz[q] - 2060) / 140, 0, 1); s.male(s.g30[q] * .8 + s.g5[q] * .5 + s.grob[q] * .2 > -.1 + v * .55, s.ton(pal("4d7a35 5f9440 78ad4c")))   # vorn fast zugewachsen
    ranken(s, 2020, 2330)
    for j, z in enumerate(np.arange(2130, 2400, 44) + (0 if s.n else 21)): gesicht(s, z, s.boden(j % 2), j)
def gesicht(s, z, y, j):                                                     # Steinmaske im Tempel
    s.rechteck(z - 8, z + 8, y, y + 17.5, "4b5248"); s.rechteck(z - 7.5, z + 7.5, y, y + 17, "a8b0a2"); s.rechteck(z - 7.5, z + 7.5, y + 15.5, y + 17, "c6cdbf")
    s.rechteck(z - 6.5, z + 6.5, y + 11.5, y + 13, "6d766c")
    for q in (-1, 1): s.rechteck(z + q * 4 - 2, z + q * 4 + 2, y + 8.5, y + 11.5, "2c3a38"); s.rechteck(z + q * 4 - 1.2, z + q * 4 + 1.2, y + 9, y + 11, ["55f0e0", "ffd84a"][j % 2])
    s.rechteck(z - 1.5, z + 1.5, y + 5.5, y + 11.5, "8c9488"); s.rechteck(z - 5, z + 5, y + 1.5, y + 4.5, "2c3a38")
    for d in range(-4, 5, 2): s.rechteck(z + d - .7, z + d + .7, y + 3, y + 4.5, "d8dccb")
KAKTUS = ["..KKK..", ".KGGHK.", ".KGGHK.", "KKGGHKK", "KGGGHGK", ".KGGHK.", ".KGGHK.", ".KKKKK."]
def wueste(s, S):
    s.schichten(2330, 3110, "e0a35c edbd78 d58a48 f2cd90 c97a40 e8b068", 5.2, 9, "b0662f", S + 2, .07, .8, .018)
    for k, z in s.orte(2430, 3060, 80): s.hoehle(z, s.boden(k) + s.R.uniform(0, 5), s.R.uniform(5, 9), s.R.uniform(5, 9), "a85c30 7e3f22 5c2c1a", "f6dba4")
    for k, z in s.orte(2420, 3040, 120, 30): s.ammonit(z, s.boden(k) + s.R.uniform(8, 15), s.R.uniform(3, 4.6), "9a5a30 f3d9a4 fff0cc")
    for z in (2437, 2590, 2700, 2860): s.bitmap(z + s.n * 50, 2, KAKTUS, {"K": "2a6b2e", "G": "3fae46", "H": "6cd664"}, 1)
def strasse(s, S):
    s.bloecke(2950, 3670, "dcae68 e7bd7a d2a05a ecc888", 5.4, 11, "a8743c", S + 3); q = s.q; fy = hl[q]
    s.male(fy > 23.5, "2aa8b0"); s.male((fy > 23.5) & (np.floor(zz[q] / 2.5).astype(int) % 2 == 0), "e8523a"); s.male((np.abs(fy - 23.4) < .5) | (fy > 26.2), "ffd24e")
    j = 0
    for k in (0, 1, 2):
        for z in np.arange(2975 + (k * 17 + s.n * 9) % 23, 3650, 23):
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
    q = s.sek(2950, 3670); v = np.clip((zz[q] - 2990) / 150, 0, 1); s.male(s.g30[q] * .9 + s.g5[q] * .4 < .2 - v * .92, s.ton(pal("e0a35c edbd78 d58a48")))   # vorn noch halb unter Sand
    st = np.clip((zz[q] - 3480) / 130, 0, 1); s.male(27 - hl[q] < st * 9 + s.g12[q] * 3 * st + s.g5[q] * 2 - 1.2 * (st > 0) - 3 * (st <= 0), "f4f8ff")
MAMMUT = ["......dddd..............", ".....dbbbbdddddd........", "....dbbbbbbbbbbbddd.....", "...dbbwbbbbbbbbbbbbd....", "...dbbbbbbbbbbbbbbbbd...", "..dbbbbbbbbbbbbbbbbbbd..", "..dbbbbbbbbbbbbbbbbbbd..", ".dbbdwbbbbbbbbbbbbbbbd..", ".dbd.wwbbbbbbbbbbbbbbd..", ".dbd..wwbbbbbbbbbbbbd...", "dbd...dwwbbbdddbbbbbd...", "dbd..wwwdbbd...dbbdbd...", "dbbdwww.dbbd...dbbdbbd..", ".ddd....dddd...dddddddd."]
def schnee(s, S):
    s.schichten(3530, 4370, "7d92b4 6c81a6 8fa3c2 5f7399", 7.5, 7, "465a80", S + 1); q = s.q; g = np.clip((zz[q] - 4000) / 250, 0, 1)
    v = (yy[q] + s.g30[q] * 6 + s.g12[q] * 2) % 13.5 - 2.6 - s.g12[q] * 2 - g * 3; s.male(v < 0, "f4f8ff"); s.male(np.abs(v) < .45, "b9cbe8")
    for k, z in s.orte(3620, 4330, 32): s.stein(z, s.boden(k) + s.R.uniform(3, 18), *(s.R.uniform(1.6, 4) * np.array([1.4, .8])), "44567a 6f83a8 8ea2c4 f8fbff")
    for k, z in s.orte(3650, 4180, 95): s.hoehle(z, s.boden(k), 6, 7.5, "41557f 2c3c62 1e2a4a", "ffffff", augen="ffe066")
    for k in range(3): s.zapfen(3620, 4000, k, "8fb0dc cfe2f8 ffffff", (3, 26), (2, 7)); s.zapfen(4000, 4340, k, "5f9fdc b8e4fa ffffff", (2, 12), (3, 10))
    s.sek(3530, 4370); KOPF(s, "f7faff", 1.5)
def eis(s, S):
    q = s.sek(4150, 5080); v = s.lang[q] * 6 + zz[q] * .33 + s.g12[q] * 1.1 + s.g5[q] * .5; f = v % 3
    s.male(s.m, s.ton(pal("6fc4ee 8ad5f6 a6e2fb 5cb4e4"), s.g30[q] * .9 + s.g12[q] * .5)); s.male(f < .55, "3f9ad8", .75); s.male((f > .55) & (f < 1.1), "d8f5ff", .8); s.male((f > 2.3) & (s.grob[q] > .1), "b8eafc"); FUSS(s, "f4f8ff", 2.5)
    for k, z in s.orte(4300, 4960, 90): s.hoehle(z, s.boden(k), 7, 11, "3f8fd0 2f6cb4 23509a 183a7c", "e8fbff")
    for k, z in s.orte(4290, 4990, 26): s.kristall(z, s.boden(k), s.R.uniform(5, 11), s.R.uniform(2, 3.4), s.R.uniform(-.3, .3), "2a6fb0 7fd2f6 b8ecfd ffffff")
    for z in ((4345, 4590, 4850) if s.n else (4440, 4715, 4925)):
        for d, f in ((15, "2f86c8"), (14, "7fd2f6"), (12.5, "9fe0fa")): s.scheibe(z, 13, d * .86, ((1, f),))
        s.bitmap(z - 9.6, 5.5, MAMMUT if s.n else [r[::-1] for r in MAMMUT], {"d": "3a3450", "b": "6b5a6e", "w": "e8f0f4"}, .8)
        w, a, b, _ = s.fen(z, 13, 12, 12); w[(np.hypot(a, b) < 12) & (np.floor((a - b) / 1.0) % 9 == 0)] = c("d8f5ff")
    for k in range(3): s.zapfen(4180, 5060, k, "3f8fd0 a6e2fb f0fcff", (2, 11), (3, 12))
    s.sek(4150, 5080); KOPF(s, "f7faff", 1.5)
def kristall(s, S):
    e, w, l = s.zellen(4930, 6120, 14, S + 1, 4, 1.2); q = s.q
    s.male(s.m, s.ton(pal("2e2668 382f7c 453a92 5347a6"), w * 1.4 - .75 + l * .05)); s.male(e < 1.2, "1b1548"); g = (s.g30[q] > .05); s.male((e < 1.2) & g, "2a7ae8"); s.male((e < .6) & g, "4df0ff")
    for k, z in s.orte(5060, 6060, 48): s.geode(z, s.boden(k) + s.R.uniform(9, 17), s.R.uniform(4, 7), s.R.uniform(3.5, 6), ["130e38 6b5a8c 8a3fe0 b06cff e0b0ff ffffff", "130e38 6b5a8c 1f7fe0 38c8ff a0f4ff ffffff", "130e38 6b5a8c c0308c ff5ac0 ffb0e6 ffffff"][s.R.integers(3)])
    for z in ((5180, 5395, 5640, 5860) if s.n else (5105, 5290, 5530, 5750)): # leuchtende Wasserfaelle, unten ein Becken
        for k in range(3):
            w, a, b, n = s.fen(z + (k - 1) * 3, 27 * k + 13.5, 12, 13.6); a = a + n * .6; br = 4.6 - k * .7
            w[np.abs(a) < br + 2.4] = w[np.abs(a) < br + 2.4] * .5 + c("3a5cff") * .5; w[np.abs(a) < br] = c("22d4ff"); w[np.abs(a) < br - 1.2] = c("00b4ff")
            w[(np.abs(a) < br - .6) & (np.floor(a * 1.6 + 50) % 3 == 0) & (np.sin(b * .8 + np.floor(a * 1.6) * 2.1) > .1)] = c("c8fbff"); u = b + 13.5 - (3 if k else 0); w[(np.abs(a) < br + 2.4 - u * .6) & (u < 3)] = c("eaffff")
    kristalle(s, 5030, 6090)
def schatz(s, S):
    s.bloecke(5880, LEN, "352c70 3f3584 2c245e 493e96", 6.75, 12, "171240", S + 5); q = s.q; fy = hl[q]
    s.male((fy > 17.8) & (fy < 24), "1c1650"); s.male((np.abs(fy - 17.6) < .6) | (np.abs(fy - 24) < .6), "ffcf3c")
    for k in range(3):
        for z in np.arange(5890, 6618, 8.5): s.rune(z, 27 * k + 18.9, .85, "4df0ff")
        for z in np.arange(6000 + k * 14 + s.n * 10, 6610, 46):
            y = s.boden(k); s.rechteck(z - 6, z + 6, y, y + 15, "171240"); s.rechteck(z - 5, z + 5, y, y + 14, "100c30"); s.geode(z, y + 8, 3.6, 4.6, "ffcf3c c08a1c 7a3ce0 a870ff e0b8ff ffffff")
    q = s.sek(5880, LEN); h = hl[q] - np.where(stufe[q] > 0, 3, 0) + 5 - 8 * np.clip((zz[q] - 5980) / 330, 0, 1) - s.g30[q] * 4 - s.g12[q] * 2.5
    s.male(h < 0, s.ton(pal("d09a1c f0bc28 ffd848"), s.grob[q] * .9)); s.male((h < 0) & (s.korn[q] > .75), "fff4b0"); s.male((h < 0) & (s.korn[q] < -.8), "96640e"); s.male(np.abs(h) < .4, "96640e")
    kristalle(s, 5900, 6260)
def kristalle(s, a, b):
    for k, z in s.orte(a, b, 38):
        p = ["1b1548 b45af0 d89aff ffffff", "1b1548 2ab8f0 8aecff ffffff", "1b1548 e050b8 ff96dc ffffff"][s.R.integers(3)]
        for d in (-1, 0, 1): s.kristall(z + d * 2.6, s.boden(k), s.R.uniform(4, 10) - abs(d) * 2, 2.6, d * .22, p)
# ---- Reihenfolge: Beginn, Malfunktion, Breite der Ueberblendung ----
DESIGNS = [(0, wiese, 0), (600, pilzwald, 90), (1400, sumpf, 90), (2075, tempel, 110), (2400, wueste, 90), (3020, strasse, 120), (3600, schnee, 90), (4265, eis, 130), (5000, kristall, 90), (5990, schatz, 150)]
def misch(d, von, breite): return np.round(np.clip((d - von) / breite + .5, 0, 1) * 7)[..., None] / 7      # 7 Stufen, Grenzen in Flecken
def alles(s, basis):
    fertig = None
    for i, (von, fn, br) in enumerate(DESIGNS):
        s.bild = np.zeros((H, L, 3)); fn(s, basis + 100 * i)
        if fertig is None: fertig = s.bild; continue
        a0 = (von - br - 30) * 2; q = np.s_[:, a0:]; a = misch(zz[q] + s.g30[q] * 14 + s.g12[q] * 9 + s.g5[q] * 5, von, br); fertig[q] = fertig[q] * (1 - a) + s.bild[q] * a
    s.bild = fertig
# ---- Decken (Oberseite der Stufen) + Kante; Farben an den Boden angelehnt ----
DECKE = [(0, "3fb03a 4cbf40 5fcf4a 72da58"), (330, "34a83c 48bb44 5fcf4a"), (600, "2f8a5e 3a9c68 4cb07a"), (1000, "3f9c68 57b482 6cc492"), (1400, "567c38 6a9444 82ac50"), (2075, "7a8c5c 8fa068 6a8a48"),
    (2400, "e4b66c f0cc88 dca45a"), (3020, "e2b870 eccb8c d6a85c"), (3600, "e8f0fb f4f8ff d8e4f6"), (4265, "bfe8fb dcf4ff a4dcf8"), (5000, "463b92 5548a8 3a307e"), (6060, "4a3e98 e0b030 5a4cb0 ffd040")]
def decken(s):
    f = np.zeros((3, L // 20, 3))
    for k in range(3):
        h = s.k3[k] * .8 + s.k5[k] * .6 + s.kk[k] * .14; r = s.kk[k]; o = s.oben[k]
        for von, p in DECKE:
            p = pal(p); t = p[np.clip(np.floor((h + .9) / 1.8 * len(p)), 0, len(p) - 1).astype(int)]
            t[r > .975] = np.clip(p[-1] * 1.12, 0, 255); t[r < -.975] = p.min(0) * .78
            a = misch(Z[None] + s.k3[k] * 18 + s.k5[k] * 8, von, 130) if von else 1.; o[:] = o * (1 - a) + t * a
        f[k] = o[28:36, :L // 20 * 20].reshape(8, L // 20, 20, 3).mean((0, 2)); f[k, 610:] = pal("4a3e98")[0]
        o[:4] *= .86; o[34:36] = np.clip(o[34:36] * 1.06 + 6, 0, 255); o[39:41] *= .9; o[41] *= .78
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
        alles(s, 1000 * (n + 1))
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
