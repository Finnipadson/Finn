"""Masken von Blaettern mit hellem lila Grund (Void-Pets): Grund + Bodenschatten = hell und schwach gesaettigt, vom Rand oder als groessere Insel; nur das groesste Stueck bleibt.
python pet_masken_hell.py <tier> ...   (nach pet_scan_einzel.py; Umgebung: SAT = Saettigungsgrenze unten, NUR = groesstes Stueck 1/0)"""
import sys, os, numpy as np
from pet_masken_putzen import label
D_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "BubbleSafari", "Pets", "_scan"); SAT = float(os.environ.get("SAT", ".34"))
for t in sys.argv[1:]:
    D = dict(np.load(f"{D_}/{t}.npz"))
    for v in ("front", "side", "back", "top", "q34"):
        r = D[f"0_{v}_rgb"].astype(float); h = r.shape[0]; mx, mn = r.max(-1), r.min(-1); sat = (mx - mn) / np.maximum(mx, .01); z = h - np.arange(h)[:, None] * np.ones((1, r.shape[1]))
        hell = ((mx > .9) & (sat < .115)) | ((z < 26) & (mx > .6) & (sat < SAT) & (mn > .42)); hell &= ~D.get(f"0_{v}_fest", np.zeros_like(hell)); L, c = label(hell); c[0] = 0
        rand = set(np.unique(np.concatenate([L[0], L[-1], L[:, 0], L[:, -1]]))) - {0}; aus = np.isin(L, list(rand)); gross = np.isin(L, np.nonzero(c > 45)[0]); n = ~(aus | gross)
        L, c = label(n); c[0] = 0; n = L == c.argmax(); L, c = label(~n); c[0] = 0; n |= np.isin(L, np.nonzero(c < 14)[0])
        ys, xs = np.nonzero(n); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; b = D[f"0_{v}_box"]; print(t, v, D[f"0_{v}_m"].sum(), "->", n.sum(), (x1 - x0, y1 - y0))
        D[f"0_{v}_rgb"] = D[f"0_{v}_rgb"][y0:y1, x0:x1]; D[f"0_{v}_m"] = n[y0:y1, x0:x1]; D[f"0_{v}_box"] = np.array([b[0] + x0, b[1] + y0, b[0] + x1, b[1] + y1])
    np.savez_compressed(f"{D_}/{t}.npz", **D)
