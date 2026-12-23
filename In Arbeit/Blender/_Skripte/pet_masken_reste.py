"""pet_masken_reste.py <tier> [...] - nur das groesste Stueck behalten, Schattenreste unten weg, Loecher in Krallen/Hufen (unterste 40 px, < 160 px gross) schliessen."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from pet_masken_putzen import label
for t in sys.argv[1:]:
    D = dict(np.load(f"_scan/{t}.npz"))
    for v in ("front", "side", "back", "top"):
        k = f"0_{v}_m"; m = D[k].astype(bool); r = D[f"0_{v}_rgb"]; h, w = m.shape; z = h - 1 - np.arange(h)[:, None] * np.ones((1, w), int); a = m.sum()
        mx, mn = r.max(2), r.min(2)
        if v != "top": m &= ~((z < 26) & (mn > .62) & (mx - mn < .07) & (np.abs(np.gradient(r.mean(2))[0]) < .05))
        e = m.copy(); e[1:-1, 1:-1] = m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]          # duenne Schattenstege loesen
        L, c = label(e); c[0] = 0; g = L == c.argmax(); n = g.copy()
        for _ in range(2): n[1:] |= n[:-1].copy() ; n[:-1] |= n[1:].copy(); n[:, 1:] |= n[:, :-1].copy(); n[:, :-1] |= n[:, 1:].copy()
        n &= m; L, c = label(~n); 
        for i in range(1, len(c)):
            q = L == i
            if c[i] < 14 or (v != "top" and c[i] < 170 and z[q].max() < 42 and not (q[:, 0].any() or q[:, -1].any() or q[-1].any())) or (v == "top" and c[i] < 60): n |= q
        ys, xs = np.nonzero(n); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; b = D[f"0_{v}_box"]
        D[k] = n[y0:y1, x0:x1]; D[f"0_{v}_rgb"] = r[y0:y1, x0:x1]; D[f"0_{v}_box"] = np.array([b[0] + x0, b[1] + y0, b[0] + x1, b[1] + y1]); print(t, v, a, "->", n.sum(), x1 - x0, "x", y1 - y0)
    np.savez_compressed(f"_scan/{t}.npz", **D)
