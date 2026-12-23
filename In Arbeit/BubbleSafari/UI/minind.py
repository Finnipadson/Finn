"""Kleiner Ersatz fuer scipy.ndimage (nur numpy + Pillow): genau das, was shop_icons.py braucht."""
import numpy as np
from PIL import Image, ImageFilter
def label(m):
    h, w = m.shape; lab = np.zeros((h, w), int); n = 0
    for y0, x0 in zip(*np.nonzero(m)):
        if lab[y0, x0]: continue
        n += 1; lab[y0, x0] = n; st = [(y0, x0)]
        while st:
            y, x = st.pop()
            for b, a in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= b < h and 0 <= a < w and m[b, a] and not lab[b, a]: lab[b, a] = n; st.append((b, a))
    return lab, n
def sum(m, lab, idx): return np.bincount(lab.ravel(), m.ravel().astype(float), lab.max() + 1)[list(idx)]
def _f(m, f, k):
    im = Image.fromarray((np.pad(m, k + 1) * 255).astype("uint8")).filter(f(2 * k + 1)); return (np.asarray(im) > 127)[k + 1:-k - 1, k + 1:-k - 1]
def binary_erosion(m, iterations=1): return _f(m, ImageFilter.MinFilter, iterations)
def binary_opening(m, iterations=1): return _f(_f(m, ImageFilter.MinFilter, iterations), ImageFilter.MaxFilter, iterations)
def binary_fill_holes(m):
    p = np.pad(~m, 1, constant_values=True); lab, _ = label(p); return (lab != lab[0, 0])[1:-1, 1:-1]
def gaussian_filter(a, s): return np.asarray(Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(s))) / 255
