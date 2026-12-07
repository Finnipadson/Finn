# Bubble Safari Pets: Ansichten-Blatt (4 Tiere x FRONT/SIDE/BACK/TOP) -> Masken + Farben je Ansicht.
# System-Python (numpy + Pillow). Aufruf: python voxel_pets_scan.py <blatt.webp> <ausgabe.npz> [debug.png]
# Ergebnis je Tier r (0..3) und Ansicht v: Bildausschnitt (rgb), Maske (fg), Bodenzeile.
import sys, numpy as np
from PIL import Image

VIEWS = ("front", "side", "back", "top")

def load(path):
    return np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0

def bg_color(a):
    edge = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    return np.median(edge, 0)

def fg_raw(a, bg, tol=0.085):
    d = np.sqrt(((a - bg) ** 2).sum(-1))
    return d > tol

def runs(prof, thr, min_gap):
    """Bereiche mit prof > thr, Luecken < min_gap werden geschlossen."""
    on = prof > thr; out = []; i = 0; n = len(on)
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]: j += 1
            if out and i - out[-1][1] < min_gap: out[-1] = (out[-1][0], j)
            else: out.append((i, j))
            i = j
        else: i += 1
    return out

NROWS, LEFT = 4, 232        # 3-Zeilen-Blaetter (seltene Tiere): NROWS=3, LEFT=185 (Drachenfluegel ragt in die Namensspalte)

def grid(a, fg):
    """Zeilen/Spalten-Grenzen: Minimum des (geglaetteten) Profils nahe der Vorlagen-Position (Blaetter folgen alle derselben Vorlage)."""
    H, W = fg.shape
    body = fg.copy(); body[:58] = False; body[:, :LEFT] = False        # Spalten-Ueberschriften + Namen weg
    def cuts(prof, guesses, win):
        k = np.ones(9) / 9; p = np.convolve(prof.astype(float), k, "same"); out = []
        for g in guesses:
            g0, g1 = int(g - win), int(g + win); out.append(g0 + int(np.argmin(p[g0:g1])))
        return out
    ry = cuts(body.sum(1), (H * 0.29, H * 0.515, H * 0.73) if NROWS == 4 else (H * 0.36, H * 0.635), H * 0.06)
    cx = cuts(body.sum(0), (W * 0.335, W * 0.555, W * 0.765), W * 0.05)
    rows = list(zip([58] + ry, ry + [H - 4])); cols = list(zip([LEFT] + cx, cx + [W - 4]))
    return rows, cols

def components(m):
    """4er-Nachbarschaft, Label-Bild (numpy, ohne scipy)."""
    H, W = m.shape; lab = np.zeros((H, W), np.int32); n = 0
    ys, xs = np.nonzero(m)
    for y0, x0 in zip(ys, xs):
        if lab[y0, x0]: continue
        n += 1; st = [(y0, x0)]; lab[y0, x0] = n
        while st:
            y, x = st.pop()
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < H and 0 <= xx < W and m[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n; st.append((yy, xx))
    return lab, n

def fill_holes(m):
    lab, n = components(~m)
    H, W = m.shape; border = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1])
    out = m.copy()
    for i in range(1, n + 1):
        if i not in border: out[lab == i] = True
    return out

def cell_mask(c, bg):
    """Maske eines Zellenbildes: alles was vom Hintergrund abweicht, ohne den grauen Kontaktschatten."""
    d = np.sqrt(((c - bg) ** 2).sum(-1))
    mx, mn = c.max(-1), c.min(-1); sat = (mx - mn) / np.maximum(mx, 1e-3)
    m = (d > 0.085) | (mx > bg.max() + 0.025) | ((sat > 0.04) & (d > 0.03))   # weisse/cremefarbene Teile sind heller oder waermer als der Grund
    # Kontaktschatten: neutrales Grau, nicht dunkel, unten in der Zelle
    H = c.shape[0]
    shadow = (sat < 0.07) & (mx > 0.38) & (mx < 0.93)
    rows = np.arange(H)[:, None] * np.ones((1, c.shape[1]))
    # Bodenzeile = unterste Zeile mit kraeftigen (nicht-Schatten) Pixeln
    strong = m & ~shadow
    ys = np.nonzero(strong.sum(1) > 2)[0]
    ground = ys.max() if len(ys) else H - 1
    m &= ~(shadow & (rows > ground - 6))
    m[ground + 1:] = False
    lab, n = components(m)
    if n:
        sizes = np.bincount(lab.ravel()); sizes[0] = 0
        big = sizes.max()
        keep = [i for i in range(1, n + 1) if sizes[i] > max(40, big * 0.004)]
        m = np.isin(lab, keep)
    m = fill_holes(m)
    return m, ground

def scan(path):
    a = load(path); bg = bg_color(a); fg = fg_raw(a, bg)
    rows, cols = grid(a, fg)
    assert len(rows) == NROWS and len(cols) == 4, ("Raster", rows, cols)
    out = {"bg": bg}
    for r, (y0, y1) in enumerate(rows):
        for v, (x0, x1) in enumerate(cols):
            Y0, Y1, X0, X1 = y0, y1, x0, x1
            c = a[Y0:Y1, X0:X1]; m, g = cell_mask(c, bg)
            ys, xs = np.nonzero(m)
            yb0, yb1, xb0, xb1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            out[f"{r}_{VIEWS[v]}_rgb"] = c[yb0:yb1, xb0:xb1]
            out[f"{r}_{VIEWS[v]}_m"] = m[yb0:yb1, xb0:xb1]
            out[f"{r}_{VIEWS[v]}_box"] = np.array([X0 + xb0, Y0 + yb0, X0 + xb1, Y0 + yb1])
    return a, out

if __name__ == "__main__":
    if "--rows3" in sys.argv: sys.argv.remove("--rows3"); NROWS, LEFT = 3, 185
    src, dst = sys.argv[1], sys.argv[2]
    a, out = scan(src)
    np.savez_compressed(dst, **out)
    if len(sys.argv) > 3:
        dbg = a.copy()
        for r in range(NROWS):
            for v in VIEWS:
                x0, y0, x1, y1 = out[f"{r}_{v}_box"]; m = out[f"{r}_{v}_m"]
                sub = dbg[y0:y1, x0:x1]; sub[~m] = sub[~m] * 0.4 + np.array([1, 0.2, 0.2]) * 0.6
                dbg[y0:y1, x0:x1] = sub
                dbg[y0, x0:x1] = dbg[y1 - 1, x0:x1] = (0, 0.6, 0); dbg[y0:y1, x0] = dbg[y0:y1, x1 - 1] = (0, 0.6, 0)
                print(r, v, "box", out[f"{r}_{v}_box"].tolist())
        Image.fromarray((dbg * 255).astype(np.uint8)).save(sys.argv[3])
