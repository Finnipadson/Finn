# python pet_scan_wueste_selten.py -> _scan/{karakal,panzerskorpion,sphinxkatze}.npz : Ansichten aus den Detailblaettern (weisser Grund) ausschneiden
import os, numpy as np
from PIL import Image
def label(m):
    L = np.zeros(m.shape, int); n, S = 0, [0]
    for y, x in zip(*np.where(m)):
        if L[y, x]: continue
        n += 1; q = [(y, x)]; L[y, x] = n; c = 0
        while q:
            a, b = q.pop(); c += 1
            for i, j in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= i < m.shape[0] and 0 <= j < m.shape[1] and m[i, j] and not L[i, j]: L[i, j] = n; q.append((i, j))
        S.append(c)
    return L, np.array(S)
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); K = os.path.join(R, "BubbleSafari", "Konzepte"); D = os.path.join(R, "Blender", "BubbleSafari", "Pets", "_scan")
B = {"karakal": {"front": (70, 4, 284, 298), "side": (292, 4, 730, 298), "back": (764, 4, 972, 298)}, "panzerskorpion": {"front": (66, 2, 318, 316), "side": (328, 4, 706, 312), "back": (746, 2, 1048, 314)}, "sphinxkatze": {"front": (2, 14, 326, 296), "side": (326, 8, 694, 296), "back": (708, 10, 1044, 298)}}
for n, V in B.items():
    im = np.asarray(Image.open(os.path.join(K, f"detailblatt-{n}.webp")).convert("RGB"), np.float32) / 255; out = {"bg": np.ones(3, np.float32)}
    for v, (x0, y0, x1, y1) in V.items():
        c = im[y0:y1, x0:x1].copy()
        if v == "front": c[185:, :{"sphinxkatze": 68, "karakal": 7, "panzerskorpion": 6}[n]] = 1                                       # Roblox-Figur daneben weg
        m = (1 - c.min(2)) > .09; L, s = label(m); m = m & (s[L] > 60); L, s = label(~m); m = m | ((s[L] < 70) & (L > 0))
        ys, xs = np.where(m); a, b, u, w = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; out |= {f"0_{v}_rgb": c[a:b, u:w], f"0_{v}_m": m[a:b, u:w], f"0_{v}_box": np.array((x0 + u, y0 + a, x0 + w, y0 + b))}; print(n, v, w - u, b - a)
    np.savez_compressed(os.path.join(D, n + ".npz"), **out)
