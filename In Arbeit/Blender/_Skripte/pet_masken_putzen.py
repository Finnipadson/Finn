"""pet_masken_putzen.py - verbessert die Umrissmasken der Konzeptblaetter (_scan/*.npz): Bodenschatten und Lichtsaum weg, helle Loecher zu.
Aufruf im Ordner Pets: python ../../_Skripte/pet_masken_putzen.py <world> <row> [views] [--saum T] [--frei T] [--loch N] [--hoehe .36] [--boden 30] [--fuell v:x0,z0,x1,z1,...]   (fuell = Vieleck in Maskenpixeln, z von unten)"""
import numpy as np, sys
from PIL import Image, ImageDraw
def label(m):
    L = np.zeros(m.shape, int); n = 0; h, w = m.shape
    for z, x in zip(*np.nonzero(m)):
        if L[z, x]: continue
        n += 1; st = [(z, x)]; L[z, x] = n
        while st:
            a, b = st.pop()
            for c, d in ((a+1, b), (a-1, b), (a, b+1), (a, b-1)):
                if 0 <= c < h and 0 <= d < w and m[c, d] and not L[c, d]: L[c, d] = n; st.append((c, d))
    return L, np.bincount(L.ravel(), minlength=n + 1)
def putz(rgb, m, saum, boden=30, schatten=.16, frei=0, loch=12, hoehe=.36):
    r = rgb.astype(float); r = r / 255 if r.max() > 1.01 else r; h, w = m.shape; mx, mn = r.max(2), r.min(2); sat = (mx - mn) / np.maximum(mx, .01)
    n = m.copy(); z = h - 1 - np.arange(h)[:, None] * np.ones((1, w)); n &= ~((z < boden) & (mn > .7) & (sat < schatten))   # Schatten: hell und farblos, nur unten
    if saum: bg = np.median(np.concatenate([r[:4].reshape(-1, 3), r[:, :3].reshape(-1, 3)]), 0); hell = np.abs(r - bg).max(2) < saum; aus = ~n; \
        [aus.__ior__(hell & (np.roll(aus, 1, 0) | np.roll(aus, -1, 0) | np.roll(aus, 1, 1) | np.roll(aus, -1, 1))) for _ in range(5)]; n = ~aus & m
    if frei:                                                                      # Hintergrund zwischen den Beinen (nur bunte Tiere)
        bg = np.median(np.concatenate([r[:4].reshape(-1, 3), r[:, :3].reshape(-1, 3)]), 0); q = n & (np.abs(r - bg).max(2) < frei) & (z < h * hoehe); L, c = label(q); c[0] = 0; n &= ~np.isin(L, np.nonzero(c > 40)[0])
    L, c = label(n); c[0] = 0; n = np.isin(L, np.nonzero(c > 25)[0]); L, c = label(~n); return n | np.isin(L, np.nonzero(c < loch)[0]) & ~n
if __name__ == "__main__":
    a = sys.argv[1:]; w, row = a[0], a[1]; V = a[2].split(",") if len(a) > 2 and not a[2].startswith("--") else ["front", "side", "back"]; saum = float(a[a.index("--saum") + 1]) if "--saum" in a else 0
    num = lambda k, s: type(s)(a[a.index(k) + 1]) if k in a else s; D = dict(np.load(f"_scan/{w}.npz"))
    for v in V:
        k = f"{row}_{v}_m"
        if k not in D: continue
        m = D[k].astype(bool); h = m.shape[0]
        for i, t in enumerate(a):
            if t == "--fuell" and a[i + 1].startswith(v + ":"):
                p = [float(q) for q in a[i + 1].split(":")[1].split(",")]; im = Image.fromarray(m.astype("uint8") * 255); ImageDraw.Draw(im).polygon([(x, h - z) for x, z in zip(p[::2], p[1::2])], fill=255); m = np.array(im) > 0
        n = putz(D[f"{row}_{v}_rgb"], m, saum, frei=num("--frei", 0.0), loch=num("--loch", 12), hoehe=num("--hoehe", .36), boden=num("--boden", 30)); print(w, v, m.sum(), "->", n.sum()); D[k] = n.astype(D[k].dtype)
    np.savez_compressed(f"_scan/{w}.npz", **D)
