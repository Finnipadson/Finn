"""Masken von Blaettern mit blaeulich-weissem Grund neu putzen: alles Helle mit Blaustich ist Grund oder Schatten. python pet_masken_blau.py <tier> ..."""
import sys, os, numpy as np
from pet_masken_putzen import label
HELL = float(os.environ.get("HELL", ".5"))                                        # dunkelblaue Tiere: HELL=.74, sonst fallen helle Kanten heraus
D_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "BubbleSafari", "Pets", "_scan")
for t in sys.argv[1:]:
    D = dict(np.load(f"{D_}/{t}.npz"))
    for v in ("front", "side", "back", "top", "q34"):
        r, m = D[f"0_{v}_rgb"].astype(float), D[f"0_{v}_m"].astype(bool); q = (r[..., 2] > r[..., 0] + .008) & (r.min(-1) > np.where(r.shape[0] - np.arange(r.shape[0])[:, None] < 30, .5, HELL)) & (abs(r[..., 1] - r[..., 0]) < .06)
        L, c = label(q); c[0] = 0; n = m & ~np.isin(L, np.nonzero(c > 12)[0]); L, c = label(n); c[0] = 0; n = np.isin(L, np.nonzero(c > 60)[0])
        ys, xs = np.nonzero(n); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; b = D[f"0_{v}_box"]
        print(t, v, m.sum(), "->", n.sum(), (x1 - x0, y1 - y0)); D[f"0_{v}_rgb"] = D[f"0_{v}_rgb"][y0:y1, x0:x1]; D[f"0_{v}_m"] = n[y0:y1, x0:x1]; D[f"0_{v}_box"] = np.array([b[0] + x0, b[1] + y0, b[0] + x1, b[1] + y1])
    np.savez_compressed(f"{D_}/{t}.npz", **D)
