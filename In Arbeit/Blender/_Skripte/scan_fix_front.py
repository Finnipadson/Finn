# scan_fix_front.py <welt> <zeile> <pixel> [save]: schneidet die FRONT-Zelle einer Zeile neu aus, Kasten um <pixel> nach links erweitert
# (der Raster-Scanner setzt die Spaltengrenze global; breite Fluegel ragen dann ueber den linken Rand und werden abgeschnitten).
# Ohne "save" nur Vorschau _scan/fix_<welt>_<zeile>.png; mit "save" werden die Schluessel im npz ersetzt.
import sys, os, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voxel_pets_scan as vs
world, row, grow = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); save = len(sys.argv) > 4
HERE = os.path.dirname(os.path.abspath(__file__))
npz = os.path.join(HERE, "..", "BubbleSafari", "Pets", "_scan", f"{world}.npz")
src = os.path.join(HERE, "..", "..", "BubbleSafari", "Konzepte", f"ansichten-{world}.webp")
S = dict(np.load(npz)); a = vs.load(src); bg = S["bg"]
x0, y0, x1, y1 = S[f"{row}_front_box"]; side_x0 = S[f"{row}_side_box"][0]
X0, X1, Y0, Y1 = max(0, x0 - grow), min(x1 + 30, side_x0 - 5), max(0, y0 - 25), min(a.shape[0], y1 + 25)
c = a[Y0:Y1, X0:X1]; m, g = vs.cell_mask(c, bg)
lab, n = vs.components(m); sizes = np.bincount(lab.ravel()); sizes[0] = 0; m = lab == sizes.argmax()   # nur die Figur, keine Beschriftung
m = vs.fill_holes(m); ys, xs = np.nonzero(m)
yb0, yb1, xb0, xb1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
print(world, row, "alt", (x1 - x0, y1 - y0), "neu", (xb1 - xb0, yb1 - yb0), "Rand links", m[:, xb0].sum(), "Kastenrand", xb0)
prev = (c * 255).astype(np.uint8).copy(); prev[~m] = prev[~m] // 3
Image.fromarray(prev).save(os.path.join(HERE, "..", "BubbleSafari", "Pets", "_scan", f"fix_{world}_{row}.png"))
if save:
    S[f"{row}_front_rgb"] = c[yb0:yb1, xb0:xb1]; S[f"{row}_front_m"] = m[yb0:yb1, xb0:xb1]
    S[f"{row}_front_box"] = np.array([X0 + xb0, Y0 + yb0, X0 + xb1, Y0 + yb1]); np.savez_compressed(npz, **S); print("gespeichert")
