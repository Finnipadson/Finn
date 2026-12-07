# Einzel-Konzeptblatt (ein Tier: FRONT | SIDE | BACK | 3/4 oben, TOP VIEW als Kasten) -> _scan/<welt>.npz (Zeile 0), wie voxel_pets_scan.py.
# python pet_scan_einzel.py <blatt.webp> <welt> <skala> front=x0,y0,x1,y1 side=... back=... top=... [q34=...]
#   skala: Blatt wird vorher verkleinert, damit das Tier so gross wird wie die anderen Pets (Koordinaten = Pixel des verkleinerten Blatts).
#   Boxen in Pixeln des ORIGINAL-Blatts. Schreibt zusaetzlich _scan/<welt>_debug.png.
import sys, os, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voxel_pets_scan as vs
src, world, sc = sys.argv[1], sys.argv[2], float(sys.argv[3])
GAPZ = {"front": 42, "side": 60, "back": 55}                       # daylight under the belly / between the legs: flood from the ground up to z px
args = [a for a in sys.argv[4:] if not a.startswith("gapz")]
for a in sys.argv[4:]:
    if a.startswith("gapz"): v, z = a[5:].split(":"); GAPZ[v] = int(z)
boxes = {k: [int(v) for v in b.split(",")] for k, b in (a.split("=") for a in args)}
def open_gaps(c, m, zmax):
    near = np.sqrt(((c - bg) ** 2).sum(-1)) < 0.075; ys = np.nonzero(m.any(1))[0]; g = ys.max()
    band = near & m; band[: g - zmax] = False
    lab, n = vs.components(band); sz = np.bincount(lab.ravel()); keep = [i for i in range(1, n + 1) if sz[i] >= 40]
    return m & ~np.isin(lab, keep)
im = Image.open(src).convert("RGB"); a0 = np.asarray(im).astype(np.float32) / 255; bg = vs.bg_color(a0)
a = np.asarray(im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)).astype(np.float32) / 255
out = {"bg": bg}; dbg = a.copy()
for v, (x0, y0, x1, y1) in boxes.items():
    X0, Y0, X1, Y1 = (round(t * sc) for t in (x0, y0, x1, y1)); c = a[Y0:Y1, X0:X1]; m, g = vs.cell_mask(c, bg)
    if v in GAPZ: m = open_gaps(c, m, GAPZ[v])
    ys, xs = np.nonzero(m); yb0, yb1, xb0, xb1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    out[f"0_{v}_rgb"] = c[yb0:yb1, xb0:xb1]; out[f"0_{v}_m"] = m[yb0:yb1, xb0:xb1]; out[f"0_{v}_box"] = np.array([X0 + xb0, Y0 + yb0, X0 + xb1, Y0 + yb1])
    sub = dbg[Y0:Y1, X0:X1]; sub[~m] = sub[~m] * 0.4 + np.array([1, 0.2, 0.2]) * 0.6
    print(v, "box", out[f"0_{v}_box"].tolist(), "size", xb1 - xb0, "x", yb1 - yb0)
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "BubbleSafari", "Pets", "_scan")
np.savez_compressed(os.path.join(d, f"{world}.npz"), **out)
Image.fromarray((dbg * 255).astype(np.uint8)).save(os.path.join(d, f"{world}_debug.png"))
